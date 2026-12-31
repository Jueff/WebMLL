# Datei-Version: 1.01 (2026-12-30) - test_randmux_not_same.py
# ----------------------------------------------------------------------------------------------
# Name:           test_randmux_not_same.py
# Path:           test_randmux_not_same.py
# Version:        1.01
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  RandMux mit RF_NOT_SAME: keine Endlosschleife, richtiger Kanal, Klammer im Makro (Issue 319)
#   1.01  2026-12-30  Ordner LEDs_AutoConfig entfernt (nichts benutzt ihn). Zeilen mit '# v1.01'
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echte Funktion Set_Dest_RandMux aus RandFunc.cpp und das Makro _CHECK_MODE_RF_NOT_SAME aus
MobaLedLib.h und prüft alle Zufallswerte. Ohne C++-Übersetzer werden die Tests übersprungen.
Nicht geprüft: das Zeitverhalten von Proc_RandMux und der Lauf auf der Hardware."""
import os
import re
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "libraries", "MobaLedLib", "src")
HEADERS = [os.path.join(SRC, "MobaLedLib.h")]  # v1.01
CXX = CI.find_compiler()

RF_SEQ, RF_NOT_SAME = 2, 8
CHANNELS = 32
ENDLOS = 3  # Rückgabewert des Testprogramms, wenn die Auswahl nicht endet

# Nachbildung: je Eingabezeile ein Aufruf "DstVar1 DstVarN Mode Zufallswert Maske_der_eingeschalteten_Kanäle",
# Ausgabe ist die Maske danach. random8() rechnet wie FastLED und zählt den Zufallswert bei jedem Aufruf weiter.
HARNESS = """#include <cstdint>
#include <cstdio>
#include <cstdlib>
typedef uint8_t inch_t;
%(defines)s
%(inp_is_on)s
#define P_RANDMUX_DSTVAR1 0
#define P_RANDMUX_DSTVARN 1
#define pgm_read_inch(p) (*(p))
#define Dprintf(...)
static uint8_t raw, calls;
static uint8_t random8(uint8_t lim)
{
  if (++calls > 250) exit(%(endlos)d);
  return (uint8_t)((raw++ * lim) >> 8);
}
struct MobaLedLib_C
{
  const uint8_t *cp;
  uint32_t on;
  uint8_t Get_Input(inch_t ch)          { return (on >> ch) & 1 ? INP_ON : INP_OFF; }
  void Set_Input(inch_t ch, uint8_t v)  { if (v) on |= 1UL << ch; else on &= ~(1UL << ch); }
  void Set_Dest_RandMux(uint8_t Act, uint8_t Mode);
};
%(function)s
int main()
{
  unsigned first, last, mode, r;
  unsigned long on;
  while (scanf("%%u %%u %%u %%u %%lu", &first, &last, &mode, &r, &on) == 5)
    {
    uint8_t cfg[2] = { (uint8_t)first, (uint8_t)last };
    MobaLedLib_C mll = { cfg, (uint32_t)on };
    raw = (uint8_t)r; calls = 0;
    mll.Set_Dest_RandMux(255, (uint8_t)mode);
    printf("%%lu\\n", (unsigned long)mll.on);
    }
  return 0;
}
"""


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read().replace("\r\n", "\n")


def define(text, name):
    found = re.search(r"^[ \t]*#define[ \t]+%s\b.*$" % name, text, re.M)
    assert found, name + " nicht gefunden"
    return found.group(0)


def harness():
    header = read(HEADERS[0])
    inp_is_on = re.search(r"^inline bool Inp_Is_On\(.*?^\s*\}", header, re.M | re.S)
    function = re.search(r"^void MobaLedLib_C::Set_Dest_RandMux\(.*?^\}", read(os.path.join(SRC, "RandFunc.cpp")),
                         re.M | re.S)
    assert inp_is_on and function, "Funktion nicht gefunden"
    names = ("RF_SEQ", "RF_NOT_SAME", "INP_OFF", "INP_ON", "INP_TURNED_ON")
    return HARNESS % {"defines": "\n".join(define(header, n) for n in names), "inp_is_on": inp_is_on.group(0),
                      "function": function.group(0), "endlos": ENDLOS}


def compile_and_run(source, stdin=""):
    with tempfile.TemporaryDirectory(prefix="test_randmux_") as tmp:
        src, exe = os.path.join(tmp, "test.cpp"), os.path.join(tmp, "test.exe")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(source)
        env = dict(os.environ, PATH=os.path.dirname(CXX) + os.pathsep + os.environ.get("PATH", ""))
        proc = subprocess.run([CXX, src, "-o", exe], capture_output=True, text=True, errors="replace", env=env)
        assert proc.returncode == 0, proc.stderr
        return subprocess.run([exe], input=stdin, capture_output=True, text=True, env=env, timeout=30)


def bits(*channels):
    return sum(1 << c for c in channels)


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestRandMux(unittest.TestCase):
    def draw(self, first, last, mode, on):
        """Für alle 256 Zufallswerte den gewählten Kanal bestimmen. Ergebnis: Liste der Kanäle."""
        lines = "".join("%d %d %d %d %d\n" % (first, last, mode, r, on) for r in range(256))
        proc = compile_and_run(self.source, lines)
        self.assertNotEqual(proc.returncode, ENDLOS, "Auswahl endet nicht: %d..%d, Kanäle %#x" % (first, last, on))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        outputs = bits(*range(first, last + 1))
        result = []
        for line in proc.stdout.split():
            new = int(line)
            self.assertEqual(new & ~outputs, on & ~outputs, "fremde Kanäle verändert")
            selected = [c for c in range(first, last + 1) if new >> c & 1]
            self.assertEqual(len(selected), 1, "genau ein Ausgang muss an sein")
            result.append(selected[0])
        self.assertEqual(len(result), 256)
        return result

    @classmethod
    def setUpClass(cls):
        cls.source = harness()

    def test_keine_endlosschleife_bei_eingeschalteten_kanaelen_1_bis_4(self):
        others = bits(1, 2, 3, 4)
        for count in (2, 3, 5):
            first, last = 10, 10 + count - 1
            for active in [None] + list(range(first + 1, last + 1)):
                on = others | (bits(active) if active else 0)
                with self.subTest(count=count, active=active):
                    self.draw(first, last, RF_NOT_SAME, on)

    def test_nie_zweimal_derselbe_ausgang(self):
        for first in (0, 1, 10):
            for count in (3, 4, 5, 8):
                last = first + count - 1
                for active in range(first + 1, last + 1):
                    with self.subTest(first=first, count=count, active=active):
                        result = self.draw(first, last, RF_NOT_SAME, bits(active))
                        others = [c for c in range(first + 1, last + 1) if c != active]
                        self.assertEqual(sorted(set(result)), others)
                        hits = [result.count(c) for c in others]  # gleichmäßig verteilt
                        self.assertLessEqual(max(hits) - min(hits), 1, hits)

    def test_zwei_ausgaenge(self):  # nur ein wählbarer Ausgang, er bleibt an
        self.assertEqual(set(self.draw(10, 11, RF_NOT_SAME, bits(11))), {11})

    def test_ohne_vorherige_auswahl(self):  # alle aus oder nur der Ausgang für "Eingang aus"
        for on in (0, bits(10)):
            with self.subTest(on=on):
                self.assertEqual(set(self.draw(10, 14, RF_NOT_SAME, on)), {11, 12, 13, 14})

    def test_ohne_not_same_unveraendert(self):
        result = self.draw(10, 14, 0, bits(12))
        self.assertEqual(result, [11 + ((r * 4) >> 8) for r in range(256)])

    def test_rf_seq_unveraendert(self):
        for active, expected in ((None, 11), (10, 11), (11, 12), (13, 14), (14, 11)):
            with self.subTest(active=active):
                on = bits(active) if active else 0
                self.assertEqual(set(self.draw(10, 14, RF_SEQ, on)), {expected})


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestMakro(unittest.TestCase):
    def test_rf_slow_bleibt_erhalten(self):
        rf_slow = 1
        for path in HEADERS:
            text = read(path)
            names = ("RF_SLOW", "RF_SEQ", "RF_NOT_SAME", "_CHECK_MODE_RF_NOT_SAME")
            source = "#include <cstdio>\n" + "\n".join(define(text, n) for n in names) + "\nint main() {\n"
            expected = []
            # wie im Makro RandMux: _CHECK_MODE_RF_NOT_SAME(...) | _RAND_MODE2(...)
            for mode in (0, RF_SEQ, RF_NOT_SAME, RF_NOT_SAME | RF_SEQ):
                for last in (10, 11, 14):
                    for slow in (0, rf_slow):
                        source += ('printf("%%d\\n", (unsigned char)(_CHECK_MODE_RF_NOT_SAME(%d, 10, %d) | %d));\n'
                                   % (mode, last, slow))
                        expected.append((mode & ~RF_NOT_SAME if last == 10 else mode) | slow)
            proc = compile_and_run(source + "return 0; }\n")
            with self.subTest(path=os.path.relpath(path, HERE)):
                self.assertEqual([int(v) for v in proc.stdout.split()], expected)


if __name__ == "__main__":
    unittest.main()
