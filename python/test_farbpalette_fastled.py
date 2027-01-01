# Datei-Version: 1.00 (2027-01-01) - test_farbpalette_fastled.py
# ----------------------------------------------------------------------------------------------
# Name:           test_farbpalette_fastled.py
# Path:           test_farbpalette_fastled.py
# Version:        1.00
# Last Update:    2027-01-01
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2027-01-01  ColorFromPalette auf Pico und im Simulator liest die Palette mit 4 Byte je Eintrag (Issue 589)
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echte Funktion ColorFromPalette und die Palette HeatColors_p aus PicoFastLED.cpp und FastLEDStub.cpp
und vergleicht alle 256 Farbwerte mit der Rechnung von FastLED (Feuer, Kamin). Ohne C++-Übersetzer werden die Tests
übersprungen. Nicht geprüft: der Lauf auf der Hardware."""
import os
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = [os.path.join(HERE, "libraries", "MobaLedLib", "src", "PicoFastLED.cpp"),
           os.path.join(HERE, "simulator_linux", "Arduino-stub", "FastLEDStub.cpp")]
CXX = CI.find_compiler()

# Nachbildung der Typen aus PicoFastLED.h / FastLEDStub.h, nur so weit, wie ColorFromPalette sie braucht.
# Je Eingabezeile "Index Helligkeit Überblendung", Ausgabe "R G B".
HARNESS = """#include <cstdint>
#include <cstdio>
#define FL_PROGMEM
typedef uint8_t fract8;
typedef uint32_t TProgmemRGBPalette16[16];
typedef enum { NOBLEND=0, LINEARBLEND=1 } TBlendType;
struct CRGB {
  union { uint8_t r; uint8_t red; };
  union { uint8_t g; uint8_t green; };
  union { uint8_t b; uint8_t blue; };
  CRGB(uint8_t ir, uint8_t ig, uint8_t ib) : r(ir), g(ig), b(ib) {}
};
%(functions)s
int main()
{
  int index, brightness, blend;
  while (scanf("%%d %%d %%d", &index, &brightness, &blend) == 3)
    {
    CRGB c = ColorFromPalette(HeatColors_p, index, brightness, blend ? LINEARBLEND : NOBLEND);
    printf("%%u %%u %%u\\n", c.r, c.g, c.b);
    }
  return 0;
}
"""

HEAT = [0x000000,
        0x330000, 0x660000, 0x990000, 0xCC0000, 0xFF0000,
        0xFF3300, 0xFF6600, 0xFF9900, 0xFFCC00, 0xFFFF00,
        0xFFFF33, 0xFFFF66, 0xFFFF99, 0xFFFFCC, 0xFFFFFF]


def scale8(i, scale):
    """scale8_LEAVING_R1_DIRTY ohne FASTLED_SCALE8_FIXED."""
    return (i * scale) >> 8


def expected(index, brightness, blend):
    """FastLED ColorFromPalette für TProgmemRGBPalette16: Eintrag als 0xRRGGBB, Überblendung zum nächsten Eintrag."""
    hi4, lo4 = index >> 4, index & 0x0F
    rgb = [(HEAT[hi4] >> s) & 0xFF for s in (16, 8, 0)]
    if lo4 and blend:
        rgb2 = [(HEAT[(hi4 + 1) % 16] >> s) & 0xFF for s in (16, 8, 0)]
        f2 = lo4 << 4
        f1 = 255 - f2
        rgb = [(scale8(a, f1) + scale8(b, f2)) & 0xFF for a, b in zip(rgb, rgb2)]
    if brightness != 255:
        if brightness:
            rgb = [scale8(v, brightness + 1) + 1 if v else 0 for v in rgb]
        else:
            rgb = [0, 0, 0]
    return rgb


CASES = [(i, br, bl) for bl in (0, 1) for br in (255, 128, 0) for i in range(256)]


def function_text(text, start):
    """Schneidet eine Funktion ab ihrer Kopfzeile bis zur schließenden Klammer am Zeilenanfang aus."""
    begin = text.index(start)
    return text[begin:text.index("\n}\n", begin) + 3]


@unittest.skipUnless(CXX, "kein C++-Übersetzer")
class TestColorFromPalette(unittest.TestCase):
    def check(self, source):
        with open(source, encoding="utf-8") as fh:
            text = fh.read().replace("\r\n", "\n")
        functions = "".join(function_text(text, start) for start in
                            ("void cleanup_R1()", "uint8_t scale8_LEAVING_R1_DIRTY(", "inline uint8_t lsrX4(",
                             "CRGB ColorFromPalette("))
        begin = text.index("extern const TProgmemRGBPalette16 HeatColors_p")
        functions += text[begin:text.index("};", begin) + 2] + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            cpp = os.path.join(tmp, "t.cpp")
            exe = os.path.join(tmp, "t.exe")
            with open(cpp, "w", encoding="utf-8") as fh:
                fh.write(HARNESS % {"functions": functions})
            env = dict(os.environ, PATH=os.path.dirname(CXX) + os.pathsep + os.environ.get("PATH", ""))
            build = subprocess.run([CXX, "-std=c++11", "-static", cpp, "-o", exe], capture_output=True, text=True, env=env)
            self.assertEqual(build.returncode, 0, build.stderr)
            lines = "".join("%d %d %d\n" % case for case in CASES)
            out = subprocess.run([exe], input=lines, capture_output=True, text=True, check=True).stdout.splitlines()
        self.assertEqual(len(out), len(CASES))
        result = {case: [int(v) for v in line.split()] for case, line in zip(CASES, out)}
        # Beispiele aus Issue 589: Eintrag 7 ist Orange, Eintrag 15 ist Weiß
        self.assertEqual(result[(0x70, 255, 0)], [255, 102, 0])
        self.assertEqual(result[(0xF0, 255, 0)], [255, 255, 255])
        for case in CASES:
            with self.subTest(source=os.path.basename(source), index=case[0], brightness=case[1], blend=case[2]):
                self.assertEqual(result[case], expected(*case))

    def test_pico(self):
        self.check(SOURCES[0])

    def test_simulator(self):
        self.check(SOURCES[1])


if __name__ == "__main__":
    unittest.main()
