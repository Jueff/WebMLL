# Datei-Version: 1.00 (2026-12-30) - test_random_fastled.py
# ----------------------------------------------------------------------------------------------
# Name:           test_random_fastled.py
# Path:           test_random_fastled.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  random8/random16 auf Pico und im Simulator rechnen wie FastLED, auch bei min > max
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echten Funktionen random8/random16 aus PicoFastLED.cpp und FastLEDStub.cpp und prüft ihren Wertebereich.
Ohne C++-Übersetzer werden die Tests übersprungen. Nicht geprüft: der Lauf auf der Hardware."""
import os
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = [os.path.join(HERE, "libraries", "MobaLedLib", "src", "PicoFastLED.cpp"),
           os.path.join(HERE, "simulator_linux", "Arduino-stub", "FastLEDStub.cpp")]
CXX = CI.find_compiler()

# Nachbildung: random(max) liefert wie Arduino 0..max-1, hier der Reihe nach. Je Eingabezeile "Bits low lim",
# Ausgabe sind alle vorkommenden Ergebnisse. Die Argumente kommen als int, wie bei den Aufrufen in der Bibliothek.
HARNESS = """#include <cstdint>
#include <cstdio>
#include <set>
static long counter;
long random(long max) { return max <= 0 ? 0 : counter++ %% max; }
long random(long min, long max) { return min >= max ? min : min + random(max - min); }
%(declarations)s
%(functions)s
int main()
{
  int bits, low, lim;
  while (scanf("%%d %%d %%d", &bits, &low, &lim) == 3)
    {
    std::set<unsigned> found;
    counter = 0;
    for (long i = 0; i < 65536; i++)
        found.insert(bits == 8 ? random8(low, lim) : random16(low, lim));
    for (unsigned v : found) printf("%%u ", v);
    printf("\\n");
    }
  return 0;
}
"""


def expected(bits, low, lim):
    """FastLED: delta = lim - low in 8/16 Bit, Ergebnis low + (0..delta-1), ebenfalls in 8/16 Bit."""
    mask = (1 << bits) - 1
    delta = (lim - low) & mask
    return sorted({(low + i) & mask for i in range(delta)} or {low & mask})


CASES = [(8, 25, 40), (8, 25, 25), (8, 240, 10), (8, 10, 0), (8, 0, 255),
         (8, 1, 256), (8, 100, 256),  # Max_T/MaxCnt = 255: auf AVR wird 256 zu 0
         (16, 100, 200), (16, 500, 500), (16, 65000, 100), (16, 1, 65536)]


@unittest.skipUnless(CXX, "kein C++-Übersetzer")
class TestRandom(unittest.TestCase):
    def check(self, source):
        with open(source, encoding="utf-8") as fh:
            text = fh.read()
        functions = text[text.index("uint8_t random8()"):text.index("void cleanup_R1()")]
        with open(source[:-4] + ".h", encoding="utf-8") as fh:
            declarations = "".join(line for line in fh if line.startswith(("uint8_t random8", "uint16_t random16")))
        functions = functions.replace("return random();", "return counter++;")  # Pico: random() ohne Grenze
        with tempfile.TemporaryDirectory() as tmp:
            cpp = os.path.join(tmp, "t.cpp")
            exe = os.path.join(tmp, "t.exe")
            with open(cpp, "w", encoding="utf-8") as fh:
                fh.write(HARNESS % {"declarations": declarations, "functions": functions})
            env = dict(os.environ, PATH=os.path.dirname(CXX) + os.pathsep + os.environ.get("PATH", ""))
            build = subprocess.run([CXX, "-std=c++11", "-static", cpp, "-o", exe], capture_output=True, text=True, env=env)
            self.assertEqual(build.returncode, 0, build.stderr)
            lines = "".join("%d %d %d\n" % case for case in CASES)
            out = subprocess.run([exe], input=lines, capture_output=True, text=True, check=True).stdout.splitlines()
        self.assertEqual(len(out), len(CASES))
        for case, line in zip(CASES, out):
            with self.subTest(source=os.path.basename(source), bits=case[0], low=case[1], lim=case[2]):
                self.assertEqual([int(v) for v in line.split()], expected(*case))

    def test_pico(self):
        self.check(SOURCES[0])

    def test_simulator(self):
        self.check(SOURCES[1])


if __name__ == "__main__":
    unittest.main()
