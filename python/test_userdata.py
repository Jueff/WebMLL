# Datei-Version: 1.00 (2026-12-11) - test_userdata.py
# ----------------------------------------------------------------------------------------------
# Name:           test_userdata.py
# Path:           test_userdata.py
# Version:        1.00
# Last Update:    2026-12-11
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-11  Datenordner nicht beschreibbar: Ersatzordner und Meldung statt Absturz (Version 6.21)
# ----------------------------------------------------------------------------------------------
import os
import tempfile
import unittest
from unittest import mock

import userdata


class DataDirTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        userdata._cache.clear()

    def tearDown(self):
        userdata._cache.clear()
        self.tmp.cleanup()

    def test_writable_folder(self):
        folder = os.path.join(self.tmp.name, "daten")
        with mock.patch.dict(os.environ, {"MLL_DATA_DIR": folder}):
            self.assertEqual(userdata.data_dir(), folder)
            self.assertIsNone(userdata.problem())
            self.assertEqual(os.listdir(folder), [])          # keine Probedatei zurueckgelassen

    def test_not_writable_uses_fallback_and_reports(self):
        folder = os.path.join(self.tmp.name, "gesperrt")
        denied = PermissionError(13, "Permission denied")
        with mock.patch.dict(os.environ, {"MLL_DATA_DIR": folder}), \
                mock.patch.object(userdata, "_write_error", side_effect=lambda f: denied if f == folder else None), \
                mock.patch.object(userdata, "_repair_rights", return_value=False):
            used = userdata.data_dir()
            self.assertNotEqual(used, folder)
            problem = userdata.problem()
            self.assertEqual(problem["folder"], folder)
            self.assertEqual(problem["fallback"], used)

    def test_repair_succeeds(self):
        folder = os.path.join(self.tmp.name, "repariert")
        calls = []

        def write_error(f):
            calls.append(f)
            return PermissionError(13, "Permission denied") if len(calls) == 1 else None
        with mock.patch.dict(os.environ, {"MLL_DATA_DIR": folder}), \
                mock.patch.object(userdata, "_write_error", side_effect=write_error), \
                mock.patch.object(userdata, "_repair_rights", return_value=True):
            self.assertEqual(userdata.data_dir(), folder)
            self.assertIsNone(userdata.problem())


if __name__ == "__main__":
    unittest.main()
