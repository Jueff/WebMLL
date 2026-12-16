# Datei-Version: 1.00 (2026-12-26) - test_serial_sperre.py
# ----------------------------------------------------------------------------------------------
# Name:           test_serial_sperre.py
# Path:           test_serial_sperre.py
# Version:        1.00
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Neu: prüft release_for_detect (Erkennung gibt den Anschluss frei: Empfang beendet, Senden abgewartet, geschlossen) mit dem echten SerialMixin ohne Hardware
# ----------------------------------------------------------------------------------------------
"""Erkennung eines Anschlusses (M07.DetectArduino) schließt die Hauptverbindung über release_for_detect.

Prüft mit dem echten SerialMixin (_web/web_serial.py), ohne Gerät:
  * der Empfangsthread endet, bevor der Anschluss geschlossen wird,
  * danach ist die Verbindung getrennt (arduino None, Anschluss zu),
  * release_for_detect wartet nicht auf _conn_lock (die Erkennung hält PORT_ACCESS_LOCK; die Reihenfolge der Sperren darf nicht umgekehrt werden)."""

import sys
import threading
import time
import unittest

from _web import web_serial  # noqa: E402


class BlockingPort:
    """read(1) wartet wie pyserial mit Zeitlimit, bis cancel_read gerufen wird oder der Anschluss geschlossen ist"""
    portstr = "COMTEST"
    dtr = None
    rts = None

    def __init__(self):
        self.is_open = True
        self.wake = threading.Event()
        self.closed_while_reading = False
        self.reading = False

    def read(self, size=1):
        self.reading = True
        self.wake.wait(0.5)
        self.wake.clear()
        self.reading = False
        return b""

    def cancel_read(self):
        self.wake.set()

    def close(self):
        if self.reading:
            self.closed_while_reading = True
        self.is_open = False


def make_ctl(port):
    class Ctl(web_serial.SerialMixin):
        def __init__(self):
            self._serial_init()

        def getConfigData(self, key):
            return ""

        def _board_needs_dtr(self):
            return False
    ctl = Ctl()
    ctl.arduino = port
    return ctl


class ReleaseForDetectTests(unittest.TestCase):

    def test_reader_ends_before_port_closes(self):
        port = BlockingPort()
        ctl = make_ctl(port)
        ctl._start_reader()
        time.sleep(0.1)                                   # der Empfangsthread sitzt im read()
        ctl.release_for_detect()
        self.assertFalse(port.closed_while_reading, "Anschluss wurde geschlossen, während der Empfangsthread las")
        self.assertIsNone(ctl._rx_thread)
        self.assertFalse(port.is_open)
        self.assertIsNone(ctl.arduino)
        self.assertEqual(ctl.ARDUINO_current_portname, "")

    def test_works_without_reader(self):
        port = BlockingPort()
        ctl = make_ctl(port)
        ctl.release_for_detect()                          # kein Empfangsthread gestartet
        self.assertFalse(port.is_open)
        self.assertIsNone(ctl.arduino)

    def test_does_not_wait_for_conn_lock(self):
        port = BlockingPort()
        ctl = make_ctl(port)
        holding = threading.Event()
        done = threading.Event()

        def hold_conn_lock():
            with ctl._conn_lock:
                holding.set()
                done.wait(5)

        t = threading.Thread(target=hold_conn_lock, daemon=True)
        t.start()
        holding.wait(2)
        start = time.time()
        ctl.release_for_detect()
        elapsed = time.time() - start
        done.set()
        t.join(2)
        self.assertLess(elapsed, 2.0, "release_for_detect wartet auf _conn_lock")
        self.assertFalse(port.is_open)


if __name__ == "__main__":
    unittest.main(verbosity=2)
