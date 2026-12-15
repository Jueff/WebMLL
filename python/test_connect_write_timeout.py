# Datei-Version: 1.01 (2026-12-14) - test_connect_write_timeout.py
# ----------------------------------------------------------------------------------------------
# Name:           test_connect_write_timeout.py
# Path:           test_connect_write_timeout.py
# Version:        1.01
# Last Update:    2026-12-14
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-14  Geräteauswahl (M07_COM_Port_New 1.33): hängendes flush() und close() halten die Sperre nicht ewig
#   1.00  2026-12-14  Neu: Verbinden hängt nicht, wenn write() oder flush() des Treibers nie beendet wird (web_serial 1.41)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_connect_write_timeout.py  (braucht pyserial)

Benutzt die echte Funktion SerialMixin._open_and_handshake aus _web/web_serial.py. Ersetzt wird nur der Anschluss: ein Nachbau, dessen write() blockiert, bis write_timeout
abläuft (dann SerialTimeoutException wie in pyserial) oder bei write_timeout None nie endet, und dessen flush() nie endet.
Geprüft wird:
  * blockiertes write(): Verbinden endet nach wenigen Sekunden mit 'dropped', der Anschluss ist geschlossen, das Protokoll nennt den Grund,
  * flush() ohne Ende: das Verbinden wartet nur die Frist ab und läuft weiter,
  * funktionierender Anschluss: Verbinden gelingt, das Zeitlimit für Schreiben ist danach wieder wie vorher (None),
  * Geräteauswahl (_Send, _Limited): flush() ohne Ende kehrt nach der Frist zurück,
  * die Sperren sind danach frei (PORT_ACCESS_LOCK, _conn_lock)."""
import os
import sys
import threading
import time
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import serial  # noqa: E402

from _web import web_serial  # noqa: E402

LOGGER = "_web.web_serial"
STARTMSG = b"#?LEDs_AutoProg Ver 3: 1 Test\r\n"


class BlockingPort:
    """Anschluss, dessen write() blockiert (Treiber nimmt keine Daten an), wie der ESP32-S3 am nativen USB."""
    portstr = "COM24"
    dtr = False
    rts = False
    cts = dsr = ri = cd = False

    def __init__(self, block_write=True, block_flush=False, answer=False):
        self.is_open = True
        self.write_timeout = None
        self.block_write, self.block_flush, self.answer = block_write, block_flush, answer
        self._buf = bytearray()
        self._closed = threading.Event()

    @property
    def in_waiting(self):
        if not self.is_open:
            raise serial.PortNotOpenError()
        return len(self._buf)

    def read(self, n=1):
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def write(self, data):
        if not self.is_open:
            raise serial.PortNotOpenError()
        if self.block_write:
            if self.write_timeout is None:
                self._closed.wait(30)                       # ohne Zeitlimit hängt es (der Test gibt nach 30 s auf)
            else:
                self._closed.wait(self.write_timeout)
                raise serial.SerialTimeoutException("Write timeout")
        if self.answer and b"#?" in bytes(data):
            self._buf.extend(STARTMSG)
        return len(data)

    def flush(self):
        if self.block_flush:
            self._closed.wait(30)
        # end

    def reset_input_buffer(self):
        self._buf.clear()

    def close(self):
        self.is_open = False
        self._closed.set()


class Ctl(web_serial.SerialMixin):
    def __init__(self, port):
        self._serial_init()
        self.dtr_override = False
        self.cfg = {}
        self.port_obj = port
        self.maxled = 20

    def getConfigData(self, key):
        return self.cfg.get(key, "")

    def set_connectstatusmessage(self, text, fg="black"):
        pass

    def _open_serial(self, serial_module, port):
        return self.port_obj

    def set_maxLEDcnt(self, n):
        self.maxled = n

    def get_maxLEDcnt(self):
        return self.maxled

    def led_off(self):
        pass


class WriteTimeoutTests(unittest.TestCase):
    def check_locks_free(self, ctl):
        self.assertTrue(web_serial.PORT_ACCESS_LOCK.acquire(timeout=1))
        web_serial.PORT_ACCESS_LOCK.release()
        self.assertTrue(ctl._conn_lock.acquire(timeout=1))
        ctl._conn_lock.release()

    def test_blocked_write_ends_connect(self):
        port = BlockingPort(block_write=True)
        ctl = Ctl(port)
        ctl.connect_write_timeout = 0.5
        t0 = time.monotonic()
        with self.assertLogs(LOGGER, level="INFO") as cm:
            status, _err = ctl._open_and_handshake("COM24")
        dauer = time.monotonic() - t0
        text = "\n".join(cm.output)
        self.assertEqual(status, "dropped")
        self.assertLess(dauer, 5.0)
        self.assertFalse(port.is_open)
        self.assertTrue("SerialTimeoutException" in text or "Schreibfehler zum Arduino" in text, text)
        self.assertFalse(ctl.connecting)
        self.check_locks_free(ctl)

    def test_blocked_write_through_connect(self):
        port = BlockingPort(block_write=True)
        ctl = Ctl(port)
        ctl.connect_write_timeout = 0.5
        ctl.quiet = True
        t0 = time.monotonic()
        ok = ctl.connect(port="COM24", wlan=False)
        self.assertFalse(ok)
        self.assertLess(time.monotonic() - t0, 6.0)
        self.assertIsNone(ctl.arduino)
        self.assertFalse(port.is_open)
        self.check_locks_free(ctl)

    def test_endless_flush_does_not_block(self):
        port = BlockingPort(block_write=False, block_flush=True, answer=True)
        ctl = Ctl(port)
        ctl.connect_write_timeout = 0.5
        t0 = time.monotonic()
        with self.assertLogs(LOGGER, level="INFO") as cm:
            status, _err = ctl._open_and_handshake("COM24")
            ctl.disconnect()
        self.assertEqual(status, "ok")
        self.assertLess(time.monotonic() - t0, 5.0)
        self.assertIn("flush() nach 0.5 s nicht beendet", "\n".join(cm.output))
        port._closed.set()

    def test_working_port_unchanged(self):
        port = BlockingPort(block_write=False, answer=True)
        ctl = Ctl(port)
        seen = []
        orig = port.write

        def write(data):
            seen.append(port.write_timeout)
            return orig(data)
        port.write = write
        status, _err = ctl._open_and_handshake("COM24")
        self.assertEqual(status, "ok")
        self.assertTrue(ctl.is_connection_open())
        self.assertEqual(seen[0], ctl.connect_write_timeout)    # während des Verbindens gilt das Zeitlimit
        self.assertIsNone(port.write_timeout)                   # danach wie vorher
        ctl.disconnect()
        self.check_locks_free(ctl)


class DeviceDialogTests(unittest.TestCase):
    def test_endless_flush_and_close_return(self):
        from proggen import M07_COM_Port_New as M07
        port = BlockingPort(block_write=False, block_flush=True)
        port.close = lambda: port._closed.wait(30)
        t0 = time.monotonic()
        with self.assertLogs("proggen.M07_COM_Port_New", level="INFO") as cm:
            M07._Limited(port.flush, 0.3)
            M07._Limited(port.close, 0.3)
        self.assertLess(time.monotonic() - t0, 3.0)
        self.assertEqual(len(cm.output), 2)
        port._closed.set()


if __name__ == "__main__":
    unittest.main(verbosity=2)
