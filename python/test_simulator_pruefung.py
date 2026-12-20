# Datei-Version: 1.00 (2026-12-19) - test_simulator_pruefung.py
# Tests fuer M39 1.17: Testtasten ohne Simulator loesen keinen Build-Check und kein Laden der DLL aus.
# Die echten Funktionen IsSimulatorActive, SendToSimulator und loaddll werden aufgerufen, nur Build und ctypes sind ersetzt.
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proggen.M39_Simulator as M39
import proggen.M38_Extensions as M38


class TestSimulatorPruefung(unittest.TestCase):
    def setUp(self):
        self._saved = (M39.MobaLedLibWrapper, M39.IsLEDWindowVisible, M39._loaded_dll, M39._last_build_fail)
        self.addCleanup(self._restore)
        M39.MobaLedLibWrapper = None
        M39.IsLEDWindowVisible = None
        M39._loaded_dll = None
        M39._last_build_fail = None

    def _restore(self):
        (M39.MobaLedLibWrapper, M39.IsLEDWindowVisible, M39._loaded_dll, M39._last_build_fail) = self._saved

    def test_ohne_geladene_dll_kein_build_check(self):
        with mock.patch.object(M39, "IsSimualtorAvailable") as avail, mock.patch.object(M39, "_build_simulator") as build:
            self.assertFalse(M39.IsSimulatorActive())
            self.assertFalse(M39.SendToSimulator(21, 1))
        avail.assert_not_called()
        build.assert_not_called()

    def test_fenster_offen_und_zu(self):
        M39.MobaLedLibWrapper = object()
        M39.IsLEDWindowVisible = lambda: True
        self.assertTrue(M39.IsSimulatorActive())
        M39.IsLEDWindowVisible = lambda: False
        self.assertFalse(M39.IsSimulatorActive())

    def test_loaddll_laedt_geladene_dll_nicht_erneut(self):
        M39.MobaLedLibWrapper = object()
        M39._loaded_dll = "x/y.dll"
        with mock.patch.object(M39, "_linux", return_value=False), \
             mock.patch.object(M39.F00, "is_64bit", return_value=True), \
             mock.patch.object(M39.ctypes, "CDLL") as cdll, \
             mock.patch.object(M39, "_win_own_dll") as own:
            M39.loaddll("x/y.dll")
        cdll.assert_not_called()
        own.assert_not_called()  # uebergebene Bibliothek wird nicht erneut ermittelt

    def test_build_meldung_nur_einmal(self):
        err = M39.BS.BuildError("nicht gebaut")
        with mock.patch.object(M39.PG, "ThisWorkbook", mock.Mock(Path="x")), \
             mock.patch.object(M39.BS, "build", side_effect=err), \
             mock.patch.object(M39, "_sheet_name", return_value=None), \
             mock.patch.object(M39, "_compiler", return_value=None), \
             mock.patch.object(M38, "Write_Simulator_Extensions_File", return_value={"problems": [], "ctors": [], "dirs": []}), \
             mock.patch.object(M39.os.path, "isfile", return_value=True), \
             mock.patch.object(M39.Debug, "Print") as prn:
            for _ in range(3):
                self.assertIsNone(M39._build_simulator())
        self.assertEqual([c for c in prn.call_args_list if "fehlgeschlagen" in str(c)].__len__(), 1)


if __name__ == "__main__":
    unittest.main()
