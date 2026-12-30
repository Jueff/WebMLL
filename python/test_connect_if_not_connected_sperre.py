# Datei-Version: 1.00 (2026-12-29) - test_connect_if_not_connected_sperre.py
# ----------------------------------------------------------------------------------------------
# Name:           test_connect_if_not_connected_sperre.py
# Path:           test_connect_if_not_connected_sperre.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Neu: Issue 531: connect_if_not_connected hält _conn_lock nicht während connect (und damit während der Fehlerdialoge). Zeilen mit '# v1.00'
# ----------------------------------------------------------------------------------------------
"""connect_if_not_connected prüft unter _conn_lock, verbindet aber außerhalb davon.

Prüft mit dem echten SerialMixin ohne Gerät:
  * ist keine Verbindung offen, läuft connect ohne _conn_lock (Dialoge blockieren die Sperre nicht),
  * ist eine Verbindung offen, wird connect nicht aufgerufen und True geliefert."""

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


class ConnectIfNotConnectedTests(unittest.TestCase):

    def test_connect_runs_without_conn_lock(self):
        ctl = make_ctl()
        seen = {}

        def fake_connect(port=None, wlan=None):
            seen["locked"] = ctl._conn_lock._is_owned()
            return True
        ctl.connect = fake_connect
        self.assertTrue(ctl.connect_if_not_connected("COMTEST"))
        self.assertIn("locked", seen, "connect wurde nicht aufgerufen")
        self.assertFalse(seen["locked"], "connect lief unter _conn_lock (Dialoge würden die Sperre halten)")

    def test_open_connection_is_reused(self):
        ctl = make_ctl()
        ctl.arduino = object()
        ctl.is_connection_open = lambda: True
        called = []
        ctl.connect = lambda port=None, wlan=None: called.append(True) or True
        self.assertTrue(ctl.connect_if_not_connected("COMTEST"))
        self.assertEqual(called, [], "connect wurde trotz offener Verbindung aufgerufen")


if __name__ == "__main__":
    unittest.main()
