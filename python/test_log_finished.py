# Datei-Version: 1.00 (2026-11-30) - test_log_finished.py
# ----------------------------------------------------------------------------------------------
# Name:           test_log_finished.py
# Path:           test_log_finished.py
# Version:        1.00
# Last Update:    2026-11-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-11-30  Neu (Version 5.74): nach dem Ende eines Befehls sind im Log-Fenster Vorgang abbrechen gesperrt und Schließen aktiv, ohne die Wartezeit von set_running (web_log 1.17)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_log_finished.py

Prüft WebLog.set_running und WebLog.mark_finished mit Ersatzobjekten für die Knöpfe (ohne Browser)."""
import os
import sys
import time
import unittest
from unittest.mock import MagicMock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
for _m in ("nicegui", "nicegui.ui", "nicegui.run"):
    sys.modules.setdefault(_m, MagicMock())

from _web import web_log  # noqa: E402


def make_log(running=True):
    log = web_log.WebLog.__new__(web_log.WebLog)
    log._running = running
    log._idle_polls = 0
    log._last_activity = time.monotonic()
    log._btn_cancel = MagicMock()
    log._btn_close = MagicMock()
    return log


class TestMarkFinished(unittest.TestCase):
    def test_ohne_mark_finished_wartet_set_running(self):
        log = make_log()
        log.set_running(False)  # Ausgabe vor Kurzem: der Vorgang gilt noch als laufend
        self.assertTrue(log._running)

    def test_mark_finished_schaltet_beim_naechsten_takt_um(self):
        log = make_log()
        log.mark_finished()
        log.set_running(False)
        self.assertFalse(log._running)
        log._btn_cancel.set_enabled.assert_called_with(False)
        log._btn_close.set_enabled.assert_called_with(True)

    def test_neuer_lauf_wird_wieder_erkannt(self):
        log = make_log(running=False)
        log.mark_finished()
        log.set_running(True)
        self.assertTrue(log._running)


if __name__ == "__main__":
    unittest.main()
