# Datei-Version: 1.01 (2026-12-25) - test_autoconnect_busy.py
# ----------------------------------------------------------------------------------------------
# Name:           test_autoconnect_busy.py
# Path:           test_autoconnect_busy.py
# Version:        1.01
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-25  Version 6.70 (Issue 234): Funktion aus _web/web_logic.py laden, webmobaledlib.py benutzt sie nicht mehr selbst. Zeilen mit '# v1.01'
#   1.00  2026-12-14  Neu: Der automatische Verbindungsaufbau beim Start verbindet nicht, solange ein Vorgang (Kompilieren, Hochladen) läuft (webmobaledlib autoconnect_wait_idle)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_autoconnect_busy.py

Benutzt die echte Funktion _web.web_logic.autoconnect_wait_idle (das Warten in startup_autoconnect). Nicht geprüft: der Ablauf von startup_autoconnect selbst
(steckt in der Oberfläche) und echte Hardware."""
import asyncio
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from _web import web_logic as W  # noqa: E402  # v1.01


class AutoconnectBusy(unittest.TestCase):
    def test_idle_returns_at_once(self):
        self.assertTrue(asyncio.run(W.autoconnect_wait_idle({"busy": False}, wait=1.0, step=0.01)))

    def test_busy_for_whole_time_returns_false(self):
        # der Build läuft länger als die Wartezeit: nicht verbinden
        self.assertFalse(asyncio.run(W.autoconnect_wait_idle({"busy": True}, wait=0.1, step=0.01)))

    def test_busy_ends_during_wait_returns_true(self):
        async def run():
            st = {"busy": True}
            asyncio.get_running_loop().call_later(0.05, st.__setitem__, "busy", False)
            return await W.autoconnect_wait_idle(st, wait=1.0, step=0.01)
        self.assertTrue(asyncio.run(run()))


if __name__ == "__main__":
    unittest.main()
