# Datei-Version: 1.00 (2026-12-29) - test_reconnect_quiet.py
# ----------------------------------------------------------------------------------------------
# Name:           test_reconnect_quiet.py
# Path:           test_reconnect_quiet.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Neu: Issue 531: die automatische Neuverbindung (_reconnect_watch) setzt quiet nur unter _conn_lock und nimmt es danach zurück. Zeilen mit '# v1.00'
# ----------------------------------------------------------------------------------------------
"""Automatische Neuverbindung setzt quiet nur unter der Verbindungssperre.

Prüft mit dem echten SerialMixin ohne Gerät:
  * während des Neuverbindens ist quiet True, und der Aufrufer hält _conn_lock,
  * ein Anwender, der _conn_lock hält, sieht quiet nicht verändert (der Hintergrundthread wartet),
  * danach ist quiet wieder False."""

import threading
import time
import unittest

from _web import web_serial  # noqa: E402


def make_ctl():
    class Ctl(web_serial.SerialMixin):
        def __init__(self):
            self._serial_init()

        def getConfigData(self, key):
            return ""

        def set_connectstatusmessage(self, text, fg="black"):
            pass
    ctl = Ctl()
    ctl.reconnect_interval = 0
    ctl.reconnect_settle = 0
    ctl._port_present = lambda port: True
    return ctl


class ReconnectQuietTests(unittest.TestCase):

    def test_quiet_set_while_holding_conn_lock(self):
        ctl = make_ctl()
        seen = {}

        def fake_connect_silent(port=None, **kwargs):
            seen["quiet"] = ctl.quiet
            seen["locked"] = ctl._conn_lock._is_owned()
            return True
        ctl.connect_silent = fake_connect_silent
        ctl.lost_port = "COMTEST"
        ctl._reconnect_watch("COMTEST", False)
        self.assertTrue(seen["quiet"], "quiet ist beim Neuverbinden nicht gesetzt")
        self.assertTrue(seen["locked"], "quiet wurde ohne _conn_lock gesetzt")
        self.assertFalse(ctl.quiet, "quiet bleibt nach dem Neuverbinden gesetzt")

    def test_waits_for_user_holding_conn_lock(self):
        ctl = make_ctl()
        seen = {}

        def fake_connect_silent(port=None, **kwargs):
            seen["quiet_when_called"] = ctl.quiet
            return True
        ctl.connect_silent = fake_connect_silent
        ctl.lost_port = "COMTEST"
        holding = threading.Event()
        release = threading.Event()

        def user_action():
            with ctl._conn_lock:                            # der Anwender verbindet gerade
                holding.set()
                release.wait(2.0)
        t_user = threading.Thread(target=user_action, daemon=True)
        t_user.start()
        holding.wait(2.0)
        t_watch = threading.Thread(target=ctl._reconnect_watch, args=("COMTEST", False), daemon=True)
        t_watch.start()
        time.sleep(0.3)
        self.assertFalse(ctl.quiet, "quiet wurde gesetzt, während der Anwender die Sperre hält")
        self.assertNotIn("quiet_when_called", seen)
        release.set()
        t_user.join(2.0)
        t_watch.join(5.0)
        self.assertFalse(t_watch.is_alive())
        self.assertTrue(seen.get("quiet_when_called"), "Neuverbinden lief nicht nach dem Freigeben der Sperre")
        self.assertFalse(ctl.quiet)


if __name__ == "__main__":
    unittest.main()
