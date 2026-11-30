# Datei-Version: 1.00 (2026-11-30) - test_pio_core_dir.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pio_core_dir.py
# Path:           test_pio_core_dir.py
# Version:        1.00
# Last Update:    2026-11-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-11-30  Neu: Kernordner von PlatformIO (headless_pio_cache.core_dir) wie in PlatformIO selbst; platformio_packages und find_avr_tools benutzen ihn
# ----------------------------------------------------------------------------------------------
"""Tests für den Kernordner von PlatformIO (Windows: C:\\.platformio, wenn vorhanden)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import headless.headless_pio_cache as HC  # noqa: E402


class CoreDirTest(unittest.TestCase):
    def test_env_has_priority(self):
        got = HC.core_dir(env={"PLATFORMIO_CORE_DIR": "D:\\pio"}, home="C:\\Users\\Jürgen", windows=True, isdir=lambda p: True)
        self.assertEqual(got, os.path.abspath("D:\\pio"))

    def test_windows_drive_folder_wins_when_present(self):
        seen = []
        got = HC.core_dir(env={}, home="C:\\Users\\Jürgen", windows=True, isdir=lambda p: seen.append(p) or True)
        self.assertEqual(got, "C:\\.platformio")
        self.assertEqual(seen, ["C:\\.platformio"])

    def test_windows_without_drive_folder_uses_home(self):
        got = HC.core_dir(env={}, home="C:\\Users\\Jürgen", windows=True, isdir=lambda p: False)
        self.assertEqual(got, os.path.join("C:\\Users\\Jürgen", ".platformio"))

    def test_not_windows_ignores_drive_folder(self):
        got = HC.core_dir(env={}, home="/home/pi", windows=False, isdir=lambda p: True)
        self.assertEqual(got, os.path.join("/home/pi", ".platformio"))

    def test_empty_env_value_is_ignored(self):
        got = HC.core_dir(env={"PLATFORMIO_CORE_DIR": "  "}, home="/home/pi", windows=False)
        self.assertEqual(got, os.path.join("/home/pi", ".platformio"))


class UsersTest(unittest.TestCase):
    def test_platformio_packages_uses_core_dir(self):
        import headless.headless_esp32_ota as ota
        with mock.patch.object(HC, "core_dir", return_value=os.path.join("X:", os.sep, "core")):
            self.assertEqual(ota.platformio_packages(), Path(os.path.join("X:", os.sep, "core")) / "packages")

    def test_esptool_found_in_core_dir(self):
        import headless.headless_esp32_ota as ota
        with tempfile.TemporaryDirectory() as core:
            script = Path(core) / "packages" / "tool-esptoolpy" / "esptool.py"
            script.parent.mkdir(parents=True)
            script.write_text("")
            with mock.patch.object(HC, "core_dir", return_value=core):
                _core, tool = ota._esptool_tools(pio=os.path.join(core, "pio.exe"))
            self.assertEqual(tool[-1], str(script))

    def test_find_avr_tools_uses_core_dir(self):
        import headless.headless_dyn_config as DC
        calls = []
        with mock.patch.object(HC, "core_dir", side_effect=lambda **kw: calls.append(kw) or "X:\\core"), \
             mock.patch.dict(os.environ, {"MLL_AVR_BIN": "", "MLL_AVR_PLATFORM": ""}), \
             mock.patch("shutil.which", return_value=None):
            DC.find_avr_tools()
        self.assertEqual(calls, [{"home": os.path.expanduser("~")}])


if __name__ == "__main__":
    unittest.main()
