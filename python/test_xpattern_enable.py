# Datei-Version: 1.00 (2026-12-26) - test_xpattern_enable.py
# ----------------------------------------------------------------------------------------------
# Name:           test_xpattern_enable.py
# Path:           test_xpattern_enable.py
# Version:        1.00
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  XPattern mit ausgeschaltetem Enable darf den RAM der folgenden Funktionen nicht verschieben (Issue 320)
# ----------------------------------------------------------------------------------------------
"""Baut die echte Bibliothek als Simulator und vergleicht dasselbe Muster vor und nach einem XPatternTE.
Ohne C++-Übersetzer werden die Tests übersprungen."""
import ctypes
import os
import tempfile
import time
import unittest

import simulator_linux.build_simulator as BS
import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
CXX = CI.find_compiler()
ENABLE = 100
REF_LED, NEXT_LED, NEXT_X_LED, REF_X_LED = 20, 21, 22, 23

# Die Konfiguration entsteht aus den echten Makros. Vor und nach dem geprüften Muster stehen gleiche Funktionen.
CONFIG = """#include <MobaLedLib.h>
#define NUM_LEDS 256
void SimExtensionsSetup(MobaLedLib_C&) {}
void SimExtensionsLoop(MobaLedLib_C&) {}
#define TESTED(LED)   PatternT2(LED, 128, SI_1, 1, 0, 255, 0, 0, 30 ms, 50 ms, 5)
#define TESTED_X(LED) XPatternT2(LED, 128, SI_1, 1, 0, 255, 0, 0, 40 ms, 60 ms, 5)
#define CONFIG(Name, Macro) static const unsigned char Name[] = { \\
  TESTED(%d) TESTED_X(%d) \\
  Macro(0, 0, SI_1, %d, 12, 10, 200, 0, 0, 100 ms, 0x55, 0xA5, 0xAA) \\
  TESTED(%d) TESTED_X(%d) \\
  EndCfg };
CONFIG(CfgX, XPatternTE1)
CONFIG(CfgA, APatternTE1)
extern "C" __attribute__((visibility("default"))) const unsigned char* TestConfig(int x, int* len)
{ *len = x ? sizeof(CfgX) : sizeof(CfgA); return x ? CfgX : CfgA; }
"""


def build():
    tmp = tempfile.mkdtemp(prefix="test_xpattern_")
    ext_file = os.path.join(tmp, "sim_extensions.cpp")
    with open(ext_file, "w", encoding="utf-8") as fh:
        fh.write(CONFIG % (REF_LED, REF_X_LED, ENABLE, NEXT_LED, NEXT_X_LED))
    sim = os.path.join(HERE, "simulator_linux")
    path = BS.build(os.path.join(HERE, "libraries", "MobaLedLib", "src"), os.path.join(sim, "Arduino-stub"),
                    os.path.join(sim, "wrapper_linux.cpp"), ext_file, [], os.path.join(tmp, "out"), cxx=CXX)
    dll = ctypes.CDLL(path)
    dll.TestConfig.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
    dll.TestConfig.restype = ctypes.c_void_p
    dll.Create.argtypes = [ctypes.c_void_p, ctypes.c_int]
    dll.Create.restype = ctypes.c_void_p
    dll.SetInput.argtypes = [ctypes.c_ubyte, ctypes.c_ubyte]
    dll.GetLedColor.argtypes = [ctypes.c_ubyte]
    return dll


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestEnable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dll = build()

    def _run(self, xpattern):
        dll = self.dll
        length = ctypes.c_int()
        config = dll.TestConfig(xpattern, ctypes.byref(length))
        dll.Create(config, length)
        errors, steps, ref_values, x_values = 0, 0, set(), set()
        for phase in range(8):  # Enable mehrfach umschalten, beginnend mit aus
            dll.SetInput(ENABLE, phase & 1)
            end = time.monotonic() + 0.4
            while time.monotonic() < end:
                dll.Update()
                steps += 1
                ref_values.add(dll.GetLedColor(REF_LED))
                if phase & 1:
                    x_values.add(dll.GetLedColor(0))
                if (dll.GetLedColor(NEXT_LED) != dll.GetLedColor(REF_LED)
                        or dll.GetLedColor(NEXT_X_LED) != dll.GetLedColor(REF_X_LED)):
                    errors += 1
                time.sleep(0.001)
        self.assertGreater(len(ref_values), 1, "das Vergleichsmuster läuft nicht")
        self.assertGreater(len(x_values), 2, "das Muster mit Enable blendet nicht")
        self.assertEqual(errors, 0, "%d von %d Schritten: das folgende Muster weicht ab" % (errors, steps))

    def test_xpattern(self):
        self._run(1)

    def test_apattern(self):  # reserviert keine zusätzlichen Bytes, war nie betroffen
        self._run(0)


if __name__ == "__main__":
    unittest.main()
