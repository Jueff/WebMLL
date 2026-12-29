# Datei-Version: 1.00 (2026-12-29) - test_reset_konfiguration.py
# ----------------------------------------------------------------------------------------------
# Name:           test_reset_konfiguration.py
# Path:           test_reset_konfiguration.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Neu: Issue 531: Reset im Serial Monitor während der Konfigurationsübertragung wird abgelehnt (Nano/ESP32 über DTR/RTS, vorher nur Pico). Zeilen mit '# v1.00'
# ----------------------------------------------------------------------------------------------
"""reset_device lehnt den Reset ab, solange die Konfiguration übertragen wird (cfg_lines gesetzt).

Prüft mit dem echten SerialMixin ohne Gerät: bei Nano und ESP32 wird kein Puls gesendet,
ohne Übertragung wird der Puls gesendet."""

import queue
import unittest
from unittest import mock

from _web import web_serial  # noqa: E402


def make_ctl(kind):
    class Ctl(web_serial.SerialMixin):
        def __init__(self):
            self._serial_init()

        def getConfigData(self, key):
            return ""

        def set_connectstatusmessage(self, text, fg="black"):
            pass

        def reset_kind(self):
            return kind
    ctl = Ctl()
    ctl.arduino = mock.Mock(portstr="COMTEST")
    return ctl


class ResetWaehrendKonfigTests(unittest.TestCase):

    def _run(self, kind, cfg):
        ctl = make_ctl(kind)
        ctl.cfg_lines = cfg
        with mock.patch.object(web_serial, "pulse_nano_reset") as nano, \
             mock.patch.object(web_serial, "pulse_esp32_reset") as esp, \
             mock.patch.object(web_serial, "lines_off"), \
             mock.patch.object(web_serial, "signal_text", return_value=""):
            result = ctl.reset_device()
        return result, nano.called, esp.called

    def test_nano_reset_refused_during_transfer(self):
        result, nano, esp = self._run("nano", queue.Queue())
        self.assertFalse(result)
        self.assertFalse(nano, "Nano-Puls während der Konfigurationsübertragung gesendet")

    def test_esp32_reset_refused_during_transfer(self):
        result, nano, esp = self._run("esp32", queue.Queue())
        self.assertFalse(result)
        self.assertFalse(esp, "ESP32-Puls während der Konfigurationsübertragung gesendet")

    def test_reset_allowed_without_transfer(self):
        result, nano, esp = self._run("nano", None)
        self.assertTrue(result)
        self.assertTrue(nano)


if __name__ == "__main__":
    unittest.main()
