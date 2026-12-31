# Datei-Version: 1.00 (2026-12-31) - test_simulator_speicher.py
# ----------------------------------------------------------------------------------------------
# Name:           test_simulator_speicher.py
# Path:           test_simulator_speicher.py
# Version:        1.00
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-31  Issue 535: CreateEx gibt die vorige Konfiguration frei, Update_LED2Var bleibt im LED-Feld
# ----------------------------------------------------------------------------------------------
# Die Prüfungen am Quelltext laufen immer. Die Prüfungen an der gebauten Bibliothek brauchen g++.
import ctypes
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import simulator_linux.build_simulator as BS
import simulator_linux.compiler_install as CI
from headless import headless_tempdir

HERE = os.path.dirname(os.path.abspath(__file__))
WRAPPER = os.path.join(HERE, "simulator_linux", "wrapper_linux.cpp")
CXX = CI.find_compiler()

# Zählt die mit malloc belegten und noch nicht freigegebenen Blöcke des Wrappers
COUNTER = """#include <cstdlib>
#include <cstring>
#include <mutex>
static int testBlocks = 0;
static void* test_malloc(size_t n) { testBlocks++; return std::malloc(n); }
static void test_free(void* p) { if (p != NULL) testBlocks--; std::free(p); }
extern "C" __attribute__((visibility("default"))) int TestBlocks() { return testBlocks; }
#define malloc(n) test_malloc(n)
#define free(p) test_free(p)
"""

EXTENSIONS = """#include <MobaLedLib.h>
void SimExtensionsSetup(MobaLedLib_C&) {}
void SimExtensionsLoop(MobaLedLib_C&) {}
"""

END_CFG = bytes([0])  # nur die Endekennung (TYPE_END), keine Makros
T_EQUAL = 0
VAR = 100


def read_wrapper():
    with open(WRAPPER, encoding="utf-8") as fh:
        return fh.read()


def function_body(text, head):
    start = text.index(head)
    return text[start:text.index("\n}", start)]


class TestQuelltext(unittest.TestCase):
    def test_old_config_is_freed_after_delete(self):
        for head in ("CreateSampleConfig()", "CreateEx(unsigned char*"):
            body = function_body(read_wrapper(), head)
            self.assertIn("free(myConfig);", body, head)
            self.assertLess(body.index("delete pMobaLedLib"), body.index("free(myConfig);"), head)

    def test_led2var_index_is_checked(self):
        body = function_body(read_wrapper(), "static void Update_LED2Var()")
        self.assertTrue(re.search(r"if \(Index >= NUM_LEDS \* sizeof\(CRGB\)\) continue;", body))


def build():
    tmp = headless_tempdir.new_folder("test_sim_speicher_")
    wrapper = os.path.join(tmp, "wrapper_linux.cpp")
    with open(wrapper, "w", encoding="utf-8") as fh:
        fh.write(COUNTER + read_wrapper())
    ext_file = os.path.join(tmp, "sim_extensions.cpp")
    with open(ext_file, "w", encoding="utf-8") as fh:
        fh.write(EXTENSIONS)
    sim = os.path.join(HERE, "simulator_linux")
    path = BS.build(os.path.join(HERE, "libraries", "MobaLedLib", "src"), os.path.join(sim, "Arduino-stub"),
                    wrapper, ext_file, [], os.path.join(tmp, "out"), cxx=CXX)
    dll = ctypes.CDLL(path)
    dll.CreateEx.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
    dll.CreateEx.restype = ctypes.c_void_p
    dll.CreateSampleConfig.restype = ctypes.c_void_p
    dll.SetInput.argtypes = [ctypes.c_ubyte, ctypes.c_ubyte]
    dll.GetInput.argtypes = [ctypes.c_ubyte]
    dll.GetInput.restype = ctypes.c_ubyte
    return dll


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestBibliothek(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dll = build()

    def create(self, led2var=b""):
        self.dll.CreateEx(END_CFG, len(END_CFG), led2var, len(led2var))

    def test_no_growth(self):
        self.create()
        blocks = self.dll.TestBlocks()
        for _ in range(50):
            self.create()
        self.assertEqual(self.dll.TestBlocks(), blocks)
        self.dll.CreateSampleConfig()
        self.assertEqual(self.dll.TestBlocks(), blocks - 1)  # nur noch die LED2Var-Kopie

    def _var_after_update(self, led_nr, offset):
        # Eintrag "Variable = (LED-Wert == 0)": setzt die Variable, wenn er ausgewertet wird
        self.create(bytes([VAR, led_nr, (offset << 3) | T_EQUAL, 0]))
        self.dll.SetInput(VAR, 0)
        self.dll.Update()
        return self.dll.GetInput(VAR) & 1

    def test_last_byte_of_array_is_read(self):
        self.assertEqual(self._var_after_update(255, 2), 1)

    def test_entry_behind_array_is_skipped(self):
        for offset in (3, 31):
            self.create(bytes([VAR, 255, (offset << 3) | T_EQUAL, 0]))
            for start in (0, 1):  # die Variable bleibt, wie sie ist, egal was hinter dem Feld steht
                self.dll.SetInput(VAR, start)
                self.dll.Update()
                self.assertEqual(self.dll.GetInput(VAR) & 1, start, offset)


if __name__ == "__main__":
    unittest.main()
