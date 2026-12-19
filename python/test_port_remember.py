# Datei-Version: 1.00 (2026-12-18) - test_port_remember.py
# ----------------------------------------------------------------------------------------------
# Name:           test_port_remember.py
# Path:           test_port_remember.py
# Version:        1.00
# Last Update:    2026-12-18
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-18  Neu: serportname folgt dem offenen USB-Anschluss (web_serial 1.46, _remember_port); Meldungen nennen den offenen Anschluss (webmobaledlib 6.45, _open_portname)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_port_remember.py

Benutzt die echten Funktionen von _web/web_serial.py (SerialMixin) mit dem Ersatz-Anschluss und dem kleinen Controller aus test_single_connection.py.
Fehlerbild (Log 2026-12-18): nach dem Hochladen auf COM25 stand in der Meldung 'verbunden (COM7)', weil serportname auf dem früheren Gerät blieb.
Nicht geprüft: echte Hardware, Oberfläche (die Meldung selbst, webmobaledlib._open_portname liest nur ARDUINO_current_portname)."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import test_single_connection as T  # noqa: E402  (setzt auch das Ersatzmodul serial)


class PortRemember(unittest.TestCase):
    def test_connect_to_other_port_updates_serportname(self):
        ctl = T.fresh()                                   # serportname beginnt mit COM7
        self.assertTrue(ctl.connect(port="COM25", wlan=False))
        self.assertEqual(ctl.ARDUINO_current_portname, "COM25")
        self.assertEqual(ctl.getConfigData("serportname"), "COM25")
        ctl.disconnect()

    def test_silent_connect_updates_serportname(self):
        ctl = T.fresh()
        self.assertTrue(ctl.connect_silent(port="COM16", wlan=False))
        self.assertEqual(ctl.getConfigData("serportname"), "COM16")
        ctl.disconnect()

    def test_reused_connection_updates_serportname(self):
        ctl = T.fresh()
        self.assertTrue(ctl.connect(port="COM8", wlan=False))
        ctl.setConfigData("serportname", "COM3")          # von anderer Stelle überschrieben
        self.assertTrue(ctl.connect(port="COM8", wlan=False))   # schon offen: wiederverwendet
        self.assertEqual(ctl.getConfigData("serportname"), "COM8")
        ctl.disconnect()

    def test_failed_verify_restores_previous_value(self):
        ctl = T.fresh()
        self.assertFalse(ctl.connect_silent(port="COM16", wlan=False, verify=lambda: False))
        self.assertFalse(ctl.is_connection_open())
        self.assertEqual(ctl.getConfigData("serportname"), "COM7")   # nicht das abgelehnte Gerät

    def test_passed_verify_keeps_new_value(self):
        ctl = T.fresh()
        self.assertTrue(ctl.connect_silent(port="COM16", wlan=False, verify=lambda: True))
        self.assertEqual(ctl.getConfigData("serportname"), "COM16")
        ctl.disconnect()

    def test_unusable_names_are_not_stored(self):
        ctl = T.fresh()
        for bad in ("", None, "NO DEVICE", "COM?", "IP:192.168.0.5"):
            ctl._remember_port(bad)
            self.assertEqual(ctl.getConfigData("serportname"), "COM7", bad)

    def test_no_config_methods_do_not_break_connect(self):
        ctl = T.fresh()
        ctl.setConfigData = None                           # _remember_port darf das Verbinden nie stören
        self.assertTrue(ctl.connect(port="COM9", wlan=False))
        ctl.disconnect()


if __name__ == "__main__":
    unittest.main()
