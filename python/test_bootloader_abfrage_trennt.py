# Datei-Version: 1.00 (2026-12-25) - test_bootloader_abfrage_trennt.py
# ----------------------------------------------------------------------------------------------
# Name:           test_bootloader_abfrage_trennt.py
# Path:           test_bootloader_abfrage_trennt.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu: die Bootloader-Abfrage beendet den Empfangsthread, bevor sie die offene Verbindung schließt (keine falsche Meldung 'Verbindung verloren').
# ----------------------------------------------------------------------------------------------
"""M07_COM_Port._DetectArduino_once bei offener Verbindung: der echte SerialMixin mit nachgebildeten Anschlüssen aus test_single_connection.
Das read() eines geschlossenen Anschlusses wirft hier wie unter Windows eine Ausnahme. Nicht geprüft: echte Hardware."""
import threading
import time
import unittest
from unittest import mock

import test_single_connection as SC  # trägt das nachgebildete Modul serial ein, deshalb vor M07

import proggen.M07_COM_Port as M07
import mlpyproggen.Prog_Generator as PG


class WindowsSerial(SC.FakeSerial):
    def read(self, n=1):
        data = super().read(n)
        if not self.is_open:
            raise OSError("GetOverlappedResult failed")
        return data


class DetectWithOpenConnectionTests(unittest.TestCase):
    def test_reader_is_stopped_before_the_port_is_closed(self):
        ctl = SC.fresh()
        with mock.patch.object(SC.fake_serial, "Serial", WindowsSerial):
            ctl.connect(port="COM7", wlan=False)
            self.assertTrue(ctl.is_connection_open())
            time.sleep(0.05)  # der Empfangsthread sitzt in read()
            lost = []
            ctl._connection_lost = lost.append
            old = PG.global_controller
            PG.global_controller = ctl
            try:
                with mock.patch.object(M07, "serial", SC.fake_serial), mock.patch.object(M07, "Detect_Bootloader_Enabled", lambda: False), mock.patch.object(M07.time, "sleep"):
                    result = M07._DetectArduino_once("COM7", 115200)
            finally:
                PG.global_controller = old
            time.sleep(0.05)
        self.assertEqual(result[0], 1)
        self.assertEqual(lost, [], "Empfangsthread meldet 'Verbindung verloren'")
        self.assertFalse(ctl.is_connection_open())
        self.assertFalse([t for t in threading.enumerate() if t.name == "serial-reconnect"])
        self.assertEqual(SC.WORLD.open_ports, set())


if __name__ == "__main__":
    unittest.main()
