# Datei-Version: 1.00 (2026-12-29) - test_pico_start_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pico_start_firmware.py
# Path:           test_pico_start_firmware.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Neu: picotool aus den Paketen von PlatformIO (headless_pico 1.12), Wartefenster der Start-Firmware bis zum Neustart des Pico (M07_COM_Port_New 1.58)
# ----------------------------------------------------------------------------------------------
"""Start-Firmware des Pico: picotool finden und Wartefenster, ohne Pico und ohne Oberfläche"""
import contextlib
import os
import tempfile
import unittest
from unittest import mock

import headless.headless_pico as HP
import proggen.M07_COM_Port_New as M07
from _web import web_dialogs as wd


class PicotoolSearchTest(unittest.TestCase):
    def _find(self, root, packages):
        name = "picotool.exe" if HP.platform.system() == "Windows" else "picotool"
        for parts in packages:
            os.makedirs(os.path.join(root, *parts))
            open(os.path.join(root, *parts, name), "wb").close()
        with mock.patch.object(HP, "picotool_search_dirs", return_value=[os.path.join(root, "Arduino15")]), \
             mock.patch.object(HP, "platformio_packages_dir", return_value=os.path.join(root, "packages")):
            found = HP.picotool_exe()
        return os.path.relpath(os.path.dirname(found), root) if found else ""

    def test_platformio_package_without_arduino(self):
        with tempfile.TemporaryDirectory() as root:
            got = self._find(root, [("packages", "tool-picotool-rp2040-earlephilhower")])
        self.assertEqual(got, os.path.join("packages", "tool-picotool-rp2040-earlephilhower"))

    def test_arduino_package_comes_first(self):
        arduino = ("Arduino15", "packages", "rp2040", "tools", "pqt-picotool", "4.0.0")
        with tempfile.TemporaryDirectory() as root:
            got = self._find(root, [arduino, ("packages", "tool-picotool-rp2040-earlephilhower")])
        self.assertEqual(got, os.path.join(*arduino))

    def test_nothing_found(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(self._find(root, []), "")


class WaitWindowTest(unittest.TestCase):
    def test_window_stays_until_pico_port_is_back(self):
        events = []
        answers = iter([["COM3"], ["COM3"], ["COM3"], ["COM3", "COM12"]])  # COM3: ein anderer Pico

        def ports():
            events.append("Suche")
            return next(answers)

        @contextlib.contextmanager
        def window(text, title=""):
            events.append("auf")
            yield None
            events.append("zu")

        with mock.patch.object(M07.M08, "AskBootPico", True), mock.patch.object(M07.M30, "enum_disk_drives", return_value=(["D:"], ["RPI-RP2"], 1)), \
             mock.patch.object(M07.P01, "MsgBox", return_value=M07.vbYes), mock.patch.object(wd, "busy_window", window), \
             mock.patch.object(M07.M08, "GetWorkbookPath", return_value="."), mock.patch.object(M07.M09, "Get_Language_Str", side_effect=lambda text, *a: text), \
             mock.patch.object(HP, "flash_uf2", side_effect=lambda *a, **k: events.append("geschrieben")), \
             mock.patch.object(HP, "find_pico_serial_ports", ports), mock.patch("time.sleep"):
            M07.Test_IsPicoInBootMode()
        self.assertEqual(events, ["auf", "Suche", "geschrieben", "Suche", "Suche", "Suche", "zu"])


if __name__ == "__main__":
    unittest.main()
