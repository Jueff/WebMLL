# Datei-Version: 1.00 (2026-12-29) - test_simulator_dll_fehlt.py
# Tests fuer M39 1.21 (Issue 526): Fehlt die Simulator-Bibliothek oder laedt sie nicht, beendet das Programm nicht mehr.
# loaddll gibt False zurueck, OpenSimulator meldet es, IsSimualtorAvailable liefert False. Nur ctypes und Meldungen sind ersetzt.
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proggen.M39_Simulator as M39


class TestSimulatorDllFehlt(unittest.TestCase):
    def setUp(self):
        self._saved = (M39.MobaLedLibWrapper, M39._loaded_dll)
        self.addCleanup(self._restore)
        M39.MobaLedLibWrapper = None
        M39._loaded_dll = None

    def _restore(self):
        (M39.MobaLedLibWrapper, M39._loaded_dll) = self._saved

    def test_loaddll_ohne_dll_kein_programmende(self):
        log = os.path.join(tempfile.gettempdir(), "mll_issue526_test.log")
        with mock.patch.object(M39, "_linux", return_value=False), \
             mock.patch.object(M39.F00, "is_64bit", return_value=True), \
             mock.patch.object(M39.PG, "ThisWorkbook", mock.Mock(Path="kein_ordner")), \
             mock.patch.object(M39.userdata, "log_file", return_value=log), \
             mock.patch.object(M39.ctypes, "CDLL", side_effect=OSError("DLL fehlt")), \
             mock.patch.object(M39.Debug, "Print"):
            # Vorher: sys.exit() in loaddll. Jetzt: False, kein SystemExit
            self.assertFalse(M39.loaddll(None))
        self.assertIsNone(M39.MobaLedLibWrapper)

    def test_open_simulator_meldet_statt_zu_beenden(self):
        with mock.patch.object(M39, "loaddll", return_value=False), \
             mock.patch.object(M39, "IsSimualtorAvailable") as avail, \
             mock.patch.object(M39.P01, "MsgBox") as msg, \
             mock.patch.object(M39.M09, "Get_Language_Str", side_effect=lambda text: text):
            M39.OpenSimulator()
        avail.assert_not_called()
        msg.assert_called_once()

    def test_is_available_ohne_geladene_dll_ist_false(self):
        with mock.patch.object(M39, "_linux", return_value=False), \
             mock.patch.object(M39.P01, "checkplatform", return_value=True), \
             mock.patch.object(M39, "_win_own_dll", return_value="eigene.dll"), \
             mock.patch.object(M39, "loaddll", return_value=False) as load:
            self.assertFalse(M39.IsSimualtorAvailable())
        load.assert_called_once_with("eigene.dll")


if __name__ == "__main__":
    unittest.main()
