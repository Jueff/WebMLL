# Datei-Version: 1.00 (2026-12-13) - test_pio_umlaut.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pio_umlaut.py
# Path:           test_pio_umlaut.py
# Version:        1.00
# Last Update:    2026-12-13
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-13  Neu: Benutzerprofil mit Umlaut (ü). GetShortPath liefert die 8.3-Form, PIO_SAC_Shim schreibt pio.cmd nur mit ASCII-Pfad (M08_ARDUINO 1.48, Issue 151)
# ----------------------------------------------------------------------------------------------
"""Tests fuer Pfade mit Umlaut unter Windows (M08_ARDUINO 1.48). Die echten Funktionen werden importiert.
Laeuft nur unter Windows; unter anderen Systemen werden die Tests uebersprungen.
Nicht geprueft: ein echter Upload mit Hardware."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

WINDOWS = sys.platform == "win32"


@unittest.skipUnless(WINDOWS, "Windows-Pfade mit Umlaut")
class UmlautShortPathTests(unittest.TestCase):
    def setUp(self):
        import proggen.M08_ARDUINO as M08
        self.M08 = M08

    def test_folder_with_umlaut_gets_ascii_short_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "Jürgen")
            os.makedirs(folder)
            short = self.M08.GetShortPath(folder)
            if not short.isascii():
                self.skipTest("kein 8.3-Name auf diesem Laufwerk")
            self.assertTrue(os.path.isdir(short))
            self.assertNotEqual(short, folder)

    def test_file_gets_short_name_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "Jürgen")
            os.makedirs(folder)
            name = os.path.join(folder, "python.exe")
            open(name, "w").close()
            short = self.M08.GetShortPath(name)
            if not short.isascii():
                self.skipTest("kein 8.3-Name auf diesem Laufwerk")
            self.assertTrue(os.path.isfile(short))

    def test_missing_path_stays_unchanged(self):
        path = os.path.join(tempfile.gettempdir(), "gibt_es_nicht_12345", "x")
        self.assertEqual(self.M08._Short_Path_API(path), path)

    def test_shim_with_umlaut_profile_is_ascii_and_points_to_python(self):
        with tempfile.TemporaryDirectory() as tmp:
            scripts = os.path.join(tmp, "Jürgen", "penv", "Scripts")
            os.makedirs(scripts)
            os.makedirs(os.path.join(tmp, "Jürgen", "penv", "Lib", "site-packages", "platformio"))
            for name in ("pio.exe", "python.exe"):
                open(os.path.join(scripts, name), "w").close()
            pio = os.path.join(scripts, "pio.exe")
            if not self.M08.GetShortPath(scripts).isascii():
                self.skipTest("kein 8.3-Name auf diesem Laufwerk")
            shim = self.M08.PIO_SAC_Shim(pio)
            self.assertTrue(shim.endswith(os.path.join("mll_bin", "pio.cmd")))
            with open(shim, encoding="ascii", newline="") as fh:
                text = fh.read()                                   # ascii: wirft bei Umlaut einen Fehler
            self.assertNotIn("?", text)
            self.assertIn("python.exe\" -m platformio %*", text)
            self.assertTrue(os.path.isfile(text.split('"')[1]))    # der eingetragene Pfad existiert


if __name__ == "__main__":
    unittest.main()
