# Datei-Version: 1.01 (2026-12-29) - test_codereview_aufraeumen.py
# ----------------------------------------------------------------------------------------------
# Name:           test_codereview_aufraeumen.py
# Path:           test_codereview_aufraeumen.py
# Version:        1.01
# Last Update:    2026-12-29
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-29  Issue 454: alle Bibliotheken der platformio.ini mit festem Stand (Version 7.09). Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu (Version 7.08): Issues 454, 459, 460
# ----------------------------------------------------------------------------------------------
"""Eine Zuordnung von der Platine zur PlatformIO-Umgebung, feste Version von NmraDcc, ParseJSONFile ohne Datei."""
import os
import re
import tempfile
import unittest
from unittest import mock

import proggen.M02_Public as M02
import proggen.M08_ARDUINO as M08
import proggen.M33_WebApi as M33

HERE = os.path.dirname(os.path.abspath(__file__))


class Boards(unittest.TestCase):
    BOARDS = {"BOARD_NANO_OLD": "nano_old", "BOARD_NANO_FULL": "nano_full", "BOARD_NANO_NEW": "nano_new", "BOARD_UNO_NORM": "nano_new",
              "BOARD_ESP32": "esp32", "BOARD_PICO": "pico", "BOARD_ESP32S3": "esp32s3", "BOARD_ESP32S3_USB": "esp32s3usb"}

    def test_every_board_has_an_environment(self):
        """Eine neue Platine in M02_Public muss hier und in PIO_Environment dazukommen"""
        self.assertEqual({n for n in dir(M02) if n.startswith("BOARD_") and str(getattr(M02, n)).startswith("--board ")}, set(self.BOARDS))
        with open(M08.__file__, encoding="utf-8") as fh:
            sections = set(re.findall(r"\[env:(\w+)\]", fh.read()))
        with mock.patch.object(M02, "S3_Enabled", lambda: True):
            for name, env in self.BOARDS.items():
                self.assertEqual(M08.PIO_Environment(getattr(M02, name)), env)
                self.assertIn(env, sections)

    def test_both_ways_use_the_same_environment(self):
        used = []
        with mock.patch.object(M02, "S3_Enabled", lambda: True), mock.patch.object(M08, "Ensure_Git", lambda env: True), mock.patch.object(M08, "Pico_Udev_Ok", lambda: True), \
                mock.patch.object(M08, "Pico_Use_Mbed", lambda: False), mock.patch.object(M08, "__Create_PIO_Build_cmd", lambda env, *a, **k: used.append(env) or "pio"):
            for name in self.BOARDS:
                self.assertNotEqual(M08.Create_PIO_Build_cmd("res", "COM3", getattr(M02, name), "x.ino", "Left", "/tmp/", ""), "")
        self.assertEqual(used, list(self.BOARDS.values()))

    def test_unknown_board_is_reported(self):
        shown = []
        with mock.patch.object(M08.P01, "MsgBox", lambda text, *a: shown.append(text)), mock.patch.object(M08.M09, "Get_Language_Str", lambda t: t), \
                mock.patch.object(M08, "Find_PIO", lambda: "/x/pio"), mock.patch.object(M08, "PIO_Add_To_Path", lambda p: None), \
                mock.patch.object(M08, "__Create_PIO_Build_cmd") as build:
            self.assertEqual(M08.Create_PIO_Build_cmd("res", "COM3", "--board arduino:avr:mega", "x.ino", "Left", "/tmp/", ""), "")
            self.assertIsNone(M08.PIO_Nano_Setup("--board arduino:avr:mega"))
        build.assert_not_called()
        self.assertEqual(len(shown), 2)
        self.assertIn("arduino:avr:mega", shown[0])
        self.assertEqual(M08.PIO_Environment(""), "nano_new")                                    # keine Platine gewählt: wie bisher


class Rest(unittest.TestCase):
    def test_libraries_have_a_fixed_version(self):  # v1.01
        for lib in (M08.WIFIMANAGER_LIB, M08.LOCONET2_LIB, M08.ANALOGSCANNER_LIB):  # v1.01
            self.assertRegex(lib, r"^\w+=https://github\.com/\w+/\w+/archive/[0-9a-f]{40}\.zip$")  # v1.01
        with open(os.path.join(HERE, "proggen", "M08_ARDUINO.py"), encoding="utf-8") as fh:
            code = [line for line in fh if "VBFiles.writeText" in line and not line.lstrip().startswith("#")]  # v1.01
        self.assertEqual([line for line in code if "https://github.com" in line and re.search(r"WiFiManager|LocoNet2|AnalogScanner", line)], [])  # v1.01
        self.assertEqual([sum(name in line for line in code) for name in ("WIFIMANAGER_LIB", "LOCONET2_LIB", "ANALOGSCANNER_LIB")], [2, 2, 3])  # v1.01
        lines = [line for line in code if "'    NmraDcc" in line]  # v1.01
        self.assertEqual(len(lines), 2)
        self.assertTrue(all("NmraDcc@' + NMRADCC_VERSION" in line for line in lines))

    def test_parse_json_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "a.json")
            self.assertEqual(M33.ParseJSONFile(path), {})
            for content, result in (("{broken", {}), ('{"a": 1}', {"a": 1})):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(content)
                self.assertEqual(M33.ParseJSONFile(path), result)


if __name__ == "__main__":
    unittest.main()
