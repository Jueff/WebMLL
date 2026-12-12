# Datei-Version: 1.00 (2026-12-12) - test_win_console.py
# ----------------------------------------------------------------------------------------------
# Name:           test_win_console.py
# Path:           test_win_console.py
# Version:        1.00
# Last Update:    2026-12-12
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-12  Neu: Tests fuer win_console 1.00 (Start unter Windows ohne Konsolenfenster, webmobaledlib 6.26)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_win_console.py

Prueft die Teile von win_console, die nicht von Windows abhaengen: Einstellung lesen, python.exe fuer Unterprozesse, Protokolldatei."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import win_console as WC  # noqa: E402


class SettingTests(unittest.TestCase):
    def write(self, folder, name, data):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
            json.dump(data, fh)

    def test_default_off(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertFalse(WC.console_wanted(folder))

    def test_config_file(self):
        with tempfile.TemporaryDirectory() as folder:
            self.write(folder, "MobaLedTest_config.json", {"ShowConsoleWindow": 1})
            self.assertTrue(WC.console_wanted(folder))
            self.write(folder, "MobaLedTest_config.json", {"ShowConsoleWindow": ""})
            self.assertFalse(WC.console_wanted(folder))

    def test_param_file_first(self):
        with tempfile.TemporaryDirectory() as folder:
            self.write(folder, "MobaLedTest_config.json", {"ShowConsoleWindow": True})
            self.write(folder, "MobaLedTest_param.json", {"ShowConsoleWindow": "0"})
            self.assertFalse(WC.console_wanted(folder))

    def test_broken_file(self):
        with tempfile.TemporaryDirectory() as folder:
            with open(os.path.join(folder, "MobaLedTest_config.json"), "w", encoding="utf-8") as fh:
                fh.write("{kaputt")
            self.assertFalse(WC.console_wanted(folder))


class ChildPythonTests(unittest.TestCase):
    def test_pythonw_to_python(self):
        with tempfile.TemporaryDirectory() as folder:
            pyw = os.path.join(folder, "pythonw.exe")
            open(os.path.join(folder, "python.exe"), "w").close()
            self.assertEqual(WC.child_python(pyw), os.path.join(folder, "python.exe"))

    def test_without_python_exe(self):
        with tempfile.TemporaryDirectory() as folder:
            pyw = os.path.join(folder, "pythonw.exe")
            self.assertEqual(WC.child_python(pyw), pyw)

    def test_python_unchanged(self):
        self.assertEqual(WC.child_python("/usr/bin/python3"), "/usr/bin/python3")


class LogTests(unittest.TestCase):
    def test_log_rotates(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, WC.LOG_NAME)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("x" * 20)
            with mock.patch.object(WC, "LOG_MAX", 10):
                fh, got = WC.open_log(folder)
                fh.close()
            self.assertEqual(got, path)
            self.assertTrue(os.path.isfile(path + ".1"))
            with open(path, encoding="utf-8") as fh:
                self.assertIn("Start ohne Konsolenfenster", fh.read())


class SetupTests(unittest.TestCase):
    def test_nothing_with_console(self):
        with mock.patch.object(WC, "has_console", return_value=True), mock.patch.object(WC.os, "name", "nt"):
            state = WC.setup(lambda: "unbenutzt", ["x"])
        self.assertFalse(state["windowless"])
        self.assertFalse(WC.message("Test"))

    def test_windowless_redirects_output(self):
        saved = (sys.stdout, sys.stderr, sys.executable, dict(WC.STATE))
        try:
            with tempfile.TemporaryDirectory() as folder:
                sys.stdout = sys.stderr = None
                with mock.patch.object(WC, "has_console", return_value=False), mock.patch.object(WC.os, "name", "nt"):
                    state = WC.setup(lambda: folder, ["webmobaledlib.py", "--open-if-running"])
                self.assertTrue(state["windowless"])
                self.assertTrue(state["starter"])
                self.assertEqual(state["log"], os.path.join(folder, WC.LOG_NAME))
                print("Ausgabe", file=sys.stdout)
                sys.stdout.close()
                with open(state["log"], encoding="utf-8") as fh:
                    self.assertIn("Ausgabe", fh.read())
        finally:
            sys.stdout, sys.stderr, sys.executable = saved[:3]
            WC.STATE.clear()
            WC.STATE.update(saved[3])


if __name__ == "__main__":
    unittest.main()
