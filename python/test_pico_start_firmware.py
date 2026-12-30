# Datei-Version: 1.01 (2026-12-30) - test_pico_start_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pico_start_firmware.py
# Path:           test_pico_start_firmware.py
# Version:        1.01
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-30  Ersatzweg über das Laufwerk, wenn picotool fehlt oder den Pico nicht erreicht (headless_pico 1.14)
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


class DriveFallbackTest(unittest.TestCase):  # v1.01
    """flash_uf2: picotool zuerst, sonst Kopieren auf das Laufwerk RPI-RP2"""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.drive = os.path.join(folder.name, "RPI-RP2")
        os.makedirs(self.drive)
        self.uf2 = os.path.join(folder.name, "x.uf2")
        with open(self.uf2, "wb") as f:
            f.write(b"UF2")
        self.copied = os.path.join(self.drive, "x.uf2")

    def flash(self, exe="picotool", code=0, output="", error=None):
        def run(command, write, timeout=None):
            write(output)
            if error:
                raise error
            return code
        with mock.patch.object(HP, "enter_boot_mode", return_value=self.drive), mock.patch.object(HP, "picotool_exe", return_value=exe), \
             mock.patch("headless.headless_process.run", run):
            return HP.flash_uf2(self.uf2)

    def test_picotool_does_not_touch_the_drive(self):
        self.assertEqual(self.flash(), "")
        self.assertFalse(os.path.exists(self.copied))

    def test_without_picotool_the_file_is_copied(self):
        self.assertEqual(self.flash(exe=""), self.drive)
        self.assertTrue(os.path.exists(self.copied))

    def test_without_driver_the_file_is_copied(self):
        self.flash(code=1, output="No accessible RP2040 devices in BOOTSEL mode were found.\n")
        self.assertTrue(os.path.exists(self.copied))

    def test_cancel_does_not_copy(self):
        with self.assertRaises(RuntimeError):
            self.flash(error=ValueError("abgebrochen"))
        self.assertFalse(os.path.exists(self.copied))

    def test_blocked_drive_names_both_reasons(self):
        with mock.patch.object(HP, "copy_to_drive", side_effect=PermissionError("schreibgeschützt")), self.assertRaises(RuntimeError) as caught:
            self.flash(code=1, output="No accessible devices\n")
        self.assertIn("No accessible devices", str(caught.exception))
        self.assertIn("schreibgeschützt", str(caught.exception))

    def test_vanished_drive_is_not_a_success(self):
        os.rmdir(self.drive)
        with self.assertRaises(RuntimeError):
            self.flash(code=1, output="Fehler\n")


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
