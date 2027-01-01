# Datei-Version: 1.00 (2027-01-01) - test_codeql_737.py
# ----------------------------------------------------------------------------------------------
# Name:           test_codeql_737.py
# Path:           test_codeql_737.py
# Version:        1.00
# Last Update:    2027-01-01
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2027-01-01  Neu (Version 7.37): Bildpfade in Mappen, CodeQL-Meldungen 1 und 2
# ----------------------------------------------------------------------------------------------
"""Bildpfade aus geladenen Mappen liefern nur Bilddateien aus. Schleife des LED-Tests (Test_Buttons.cpp) mit mehr als 256 LEDs, übersetzt mit g++."""
import os
import subprocess
import tempfile
import unittest
from types import SimpleNamespace as NS
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
_DATA = tempfile.TemporaryDirectory(prefix="mll_test_")
os.environ.setdefault("MLL_DATA_DIR", _DATA.name)

import simulator_linux.compiler_install as CI  # noqa: E402
from _web import web_pattgen  # noqa: E402

SRC = os.path.join(HERE, "libraries", "MobaLedLib", "src")
CXX = CI.find_compiler()


class PictureTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        patcher = mock.patch.dict(web_pattgen.PICTURE_URLS, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def file(self, name):
        path = os.path.join(self.folder.name, name)
        with open(path, "wb") as fh:
            fh.write(b"inhalt")
        return path

    def test_only_pictures_are_served(self):
        from fastapi.testclient import TestClient
        from nicegui import app
        before = len(app.routes)
        for name in ("web_password.json", "geheim.txt", "ohne_endung", "bild.svg", "bild.png.txt"):
            self.assertIsNone(web_pattgen.picture_url(self.file(name)), name)
        self.assertEqual(len(app.routes), before)
        url = web_pattgen.picture_url(self.file("Bild.PNG"))
        self.assertEqual(TestClient(app).get(url).content, b"inhalt")

    def test_link_to_another_file_is_refused(self):
        link = os.path.join(self.folder.name, "bild.png")
        try:
            os.symlink(self.file("geheim.txt"), link)
        except OSError:
            self.skipTest("keine Verknüpfungen erlaubt")
        self.assertIsNone(web_pattgen.picture_url(link))

    def test_all_example_pictures_are_allowed(self):
        names = [n for _f, _d, files in os.walk(os.path.join(HERE, "Pattern_Config_Examples")) for n in files if n.lower().endswith((".png", ".jpg"))]
        self.assertTrue(names)
        self.assertTrue(all(os.path.splitext(n)[1].lower() in web_pattgen.PICTURE_TYPES for n in names))

    def test_sheet_skips_foreign_files(self):
        import inspect
        code = inspect.getsource(web_pattgen)
        self.assertEqual(code.count('"url": picture_url('), 0)          # None darf nicht als Adresse beim Browser ankommen


@unittest.skipUnless(CXX, "kein C++-Übersetzer")
class LedTestLoop(unittest.TestCase):
    def test_all_leds_with_more_than_256(self):
        with open(os.path.join(SRC, "Test_Buttons.cpp"), encoding="utf-8") as fh:
            source = fh.read()
        start = source.index("void MobaLedLib_C::Set_one_Test_Outp")
        code = source[start:source.index("//-----------------------------\nvoid MobaLedLib_C::Speed_Test")]
        with open(os.path.join(SRC, "MobaLedLib.h"), encoding="utf-8") as fh:
            declared = [line for line in fh if "Set_one_Test_Outp(" in line or "Set_Test_Outp(" in line]
        program = ("#include <cstdint>\n#include <cstdio>\n#include <initializer_list>\nstruct CRGB { uint8_t r, g, b; };\nenum { TM_DISABLED, TM_LED_TEST, TM_INP_TEST };\n"
                   "static uint8_t LED_Test_Mode = 0, Inp_Test_Mode = 0;\n"
                   "struct MobaLedLib_C { CRGB leds[700] = {}; uint16_t Num_Leds = 0; int TestMode = TM_LED_TEST; int inputs = 0; void Set_Input(uint8_t, uint8_t) { inputs++; }\n"
                   + "".join(declared) + "};\n" + code +
                   "int main() { for (int n : {20, 256, 257, 600}) { MobaLedLib_C m; m.Num_Leds = n; uint8_t ch = 254; m.Set_Test_Outp(ch); int on = 0;"
                   " for (auto &l : m.leds) on += l.r == 127; printf(\"%d \", on); }"
                   " MobaLedLib_C m; m.TestMode = TM_INP_TEST; uint8_t ch = 254; m.Set_Test_Outp(ch); printf(\"%d\", m.inputs); }\n")
        with tempfile.TemporaryDirectory() as folder:
            cpp, exe = os.path.join(folder, "t.cpp"), os.path.join(folder, "t.exe")
            with open(cpp, "w", encoding="utf-8") as fh:
                fh.write(program)
            subprocess.run([CXX, "-std=c++11", "-o", exe, cpp], check=True, capture_output=True, timeout=120)
            out = subprocess.run([exe], capture_output=True, text=True, timeout=10).stdout       # alter Code: endlos, Zeitgrenze
        self.assertEqual(out.split(), ["19", "255", "256", "599", "255"])                       # die letzte LED gehört wie bisher nicht dazu


if __name__ == "__main__":
    unittest.main()
