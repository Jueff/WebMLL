# Datei-Version: 1.00 (2026-12-16) - test_simulator_hinweis.py
# Tests fuer den Hinweis "Extensions laufen im Simulator nicht" in M39_Simulator._win_own_dll (M39 1.16): Log und Dialog nur bei Setup simulieren
# (Knopf, _sim_override == 3), nicht bei der Pruefung beim Start und bei AnAus. Die echte Funktion wird aufgerufen, nur der Bau und die Ausgaben sind ersetzt.
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proggen.M39_Simulator as M39


class TestFallbackNotice(unittest.TestCase):
    def setUp(self):
        self._saved = (M39._sim_override, M39._sim_has_ext, M39._sim_problem, M39._sim_warning, M39._fallback_notified)
        self.addCleanup(self._restore)
        M39._sim_has_ext = True
        M39._sim_problem = "g++ fehlt"
        M39._sim_warning = ""
        M39._fallback_notified = False
        for target, kwargs in ((M39.M09, dict(name="Get_Language_Str", side_effect=lambda text, *a, **k: text)),
                               (M39, dict(name="_build_simulator", return_value=None)),
                               (M39, dict(name="_Log"))):
            patcher = mock.patch.object(target, kwargs.pop("name"), **kwargs)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(M39.P01, "MsgBox")
        self.box = patcher.start()
        self.addCleanup(patcher.stop)

    def _restore(self):
        (M39._sim_override, M39._sim_has_ext, M39._sim_problem, M39._sim_warning, M39._fallback_notified) = self._saved

    def test_setup_simulieren_shows_dialog_every_time(self):
        M39._sim_override = 3
        M39._win_own_dll()
        M39._win_own_dll()  # auch nach dem ersten Hinweis: bei Setup simulieren immer
        self.assertEqual(self.box.call_count, 2)
        self.assertTrue(M39._fallback_notified)
        self.assertIn("g++ fehlt", self.box.call_args[0][0])

    def test_other_callers_show_no_dialog_and_no_log(self):
        for override in (0, 1, 2):
            M39._sim_override = override
            M39._fallback_notified = False
            M39._win_own_dll()
            self.box.assert_not_called()
            self.assertFalse(M39._fallback_notified)  # das Hinweisfenster zaehlt nicht als gezeigt
        M39._Log.assert_not_called()
        self.assertIn("g++ fehlt", M39._sim_warning)  # UploadToSimulator meldet ihn bei laufendem Simulator im Log

    def test_no_notice_without_extensions(self):
        M39._sim_override = 3
        M39._sim_has_ext = False
        M39._win_own_dll()
        self.box.assert_not_called()


if __name__ == "__main__":
    unittest.main()
