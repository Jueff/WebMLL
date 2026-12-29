# Datei-Version: 1.00 (2026-12-29) - test_connect_monitor_sperre.py
# ----------------------------------------------------------------------------------------------
# Name:           test_connect_monitor_sperre.py
# Path:           test_connect_monitor_sperre.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Neu: Issue 531: connect_monitor ruft _fail_connect unter der Verbindungssperre auf. Zeilen mit '# v1.00'
# ----------------------------------------------------------------------------------------------
"""connect_monitor (Serial Monitor) setzt beim Fehlschlag den Zustand unter _conn_lock zurück.

Prüft mit dem echten SerialMixin ohne Gerät:
  * _fail_connect läuft, während der Aufrufer _conn_lock hält,
  * der Rückgabewert bleibt False, und die Meldung zum Öffnen erscheint (als Ersatz gestubbt)."""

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
    return Ctl()


class ConnectMonitorLockTests(unittest.TestCase):

    def test_fail_connect_runs_under_conn_lock(self):
        ctl = make_ctl()
        seen = {}
        msgs = []

        def fake_handshake(port):
            return "open_error", "Zugriff verweigert"

        def fake_fail_connect():
            seen["locked"] = ctl._conn_lock._is_owned()
            return False
        ctl._open_and_handshake = fake_handshake
        ctl._fail_connect = fake_fail_connect
        ctl._monitor_dtr = lambda port: None
        ctl._msg = lambda text, title, kind=16: msgs.append(text)
        self.assertFalse(ctl.connect_monitor("COMTEST"))
        self.assertTrue(seen.get("locked"), "_fail_connect lief ohne _conn_lock")
        self.assertEqual(len(msgs), 1, "Meldung zum Öffnen fehlt")

    def test_ok_keeps_connection(self):
        ctl = make_ctl()
        ctl._open_and_handshake = lambda port: ("ok", "")
        ctl._monitor_dtr = lambda port: None
        called = []
        ctl._fail_connect = lambda: called.append(True) or False
        self.assertTrue(ctl.connect_monitor("COMTEST"))
        self.assertEqual(called, [], "_fail_connect lief trotz Erfolg")


if __name__ == "__main__":
    unittest.main()
