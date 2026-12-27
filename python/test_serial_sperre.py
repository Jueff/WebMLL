# Datei-Version: 1.01 (2026-12-26) - test_serial_sperre.py
# ----------------------------------------------------------------------------------------------
# Name:           test_serial_sperre.py
# Path:           test_serial_sperre.py
# Version:        1.01
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Neu: prüft release_for_detect (Erkennung gibt den Anschluss frei: Empfang beendet, Senden abgewartet, geschlossen) mit dem echten SerialMixin ohne Hardware;
#                     Issue 333: kein Schließen, solange ein Thread liest oder schreibt (Schreibfehler, Verbinden, Erkennung, Beenden)
#   1.01  2026-12-26  Uno am USB: der Treiber beendet ein wartendes read() nie (StuckReadPort). Zeilen mit '# v1.01'
# ----------------------------------------------------------------------------------------------
"""Erkennung eines Anschlusses (M07.DetectArduino) schließt die Hauptverbindung über release_for_detect.

Prüft mit dem echten SerialMixin (_web/web_serial.py), ohne Gerät:
  * der Empfangsthread endet, bevor der Anschluss geschlossen wird,
  * danach ist die Verbindung getrennt (arduino None, Anschluss zu),
  * release_for_detect wartet nicht auf _conn_lock (die Erkennung hält PORT_ACCESS_LOCK; die Reihenfolge der Sperren darf nicht umgekehrt werden),
  * Issue 333: kein Weg schließt den Anschluss, solange der Empfangs- oder Sendethread darauf arbeitet; ein hängendes Schreiben wird abgebrochen;
    hängt der Thread weiter, schließt erst sein Ende den Anschluss; beim Beenden bleibt ein Anschluss offen, der gerade verbunden oder erkannt wird."""

import sys
import threading
import time
import unittest

import proggen.M07_COM_Port as M07  # noqa: E402
from _web import web_serial  # noqa: E402
from headless import headless_shutdown  # noqa: E402
from serial_transport import PORT_ACCESS_LOCK  # noqa: E402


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

        def set_connectstatusmessage(self, text, fg="black"):
            pass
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


class StuckReadPort(BlockingPort):  # v1.01
    """Wie der Uno am Treiber usbser: ein read() ohne Daten endet nie, auch nicht durch cancel_read"""

    def __init__(self, data=b""):
        super().__init__()
        self.data = bytearray(data)
        self.unplugged = False
        self.never = threading.Event()

    @property
    def in_waiting(self):
        if self.unplugged or not self.is_open:
            raise OSError("ClearCommError failed")
        return len(self.data)

    def read(self, size=1):
        self.reading = True
        if not self.data:
            self.never.wait()
        out = bytes(self.data[:size])
        del self.data[:size]
        self.reading = False
        return out


class StuckReadTests(unittest.TestCase):  # v1.01

    def start(self, data=b""):
        port = StuckReadPort(data)
        ctl = make_ctl(port)
        ctl.poll_read = True                              # wie unter Windows
        ctl._start_reader()
        time.sleep(0.1)
        return port, ctl

    def test_detection_frees_port(self):
        port, ctl = self.start()
        start = time.time()
        ctl.release_for_detect()
        self.assertFalse(port.is_open, "Anschluss bleibt belegt")
        self.assertFalse(port.closed_while_reading)
        self.assertLess(time.time() - start, 1.0)

    def test_disconnect_frees_port(self):
        port, ctl = self.start()
        port.write = lambda data: len(data)
        port.flush = lambda: None
        ctl.disconnect()
        self.assertFalse(port.is_open, "Anschluss bleibt belegt")
        self.assertFalse(port.closed_while_reading)

    def test_lines_and_binary_messages(self):
        port, ctl = self.start(b"Hallo\r\n" + bytes([0xD0, 2, 0x11, 255 ^ 0xD0 ^ 2 ^ 0x11]) + b"Ende\r\n")
        ctl.release_for_detect()
        lines = [text for _when, text in ctl.queue.lines_since(0)[1]]
        self.assertEqual(lines, ["Hallo\r\n", 'JSON:{"RMBUS": "11"}', "Ende\r\n"])

    def test_unplugged_is_reported(self):
        port, ctl = self.start()
        lost = []
        ctl._connection_lost = lost.append
        port.unplugged = True
        ctl._rx_thread.join(1)
        self.assertEqual(lost, [port])


class WritingPort(BlockingPort):
    """write() dauert write_time Sekunden; cancel_write bricht es ab, außer cancel_works ist False (Treiber hängt)"""

    def __init__(self, write_time=0.3, cancel_works=True):
        super().__init__()
        self.write_time, self.cancel_works = write_time, cancel_works
        self.in_write = threading.Event()
        self.cancel = threading.Event()
        self.writing = self.closed_while_writing = False
        self.written = []

    def write(self, data):
        self.writing = True
        self.in_write.set()
        self.cancel.wait(self.write_time)
        self.written.append(bytes(data))
        self.writing = False

    def cancel_write(self):
        if self.cancel_works:
            self.cancel.set()

    def close(self):
        self.closed_while_writing = self.closed_while_writing or self.writing
        super().close()


class NeverCloseInUseTests(unittest.TestCase):

    def busy(self, **kw):
        """Verbindung, deren Empfangsthread liest und deren Sendethread gerade schreibt"""
        port = WritingPort(**kw)
        ctl = make_ctl(port)
        ctl._start_reader()
        ctl._ensure_tx_thread()
        ctl._tx_queue.put(web_serial.TxItem(port, "A"))
        ctl._tx_queue.put(web_serial.TxItem(port, "B"))
        self.assertTrue(port.in_write.wait(2))
        return port, ctl

    def check_closed(self, port):
        self.assertFalse(port.is_open)
        self.assertFalse(port.closed_while_reading, "geschlossen, während der Empfangsthread las")
        self.assertFalse(port.closed_while_writing, "geschlossen, während der Sendethread schrieb")

    def test_close_after_error_waits_for_writer(self):
        port, ctl = self.busy()
        ctl.close_arduino_connection_after_write_error(expected_port=port)
        self.check_closed(port)
        time.sleep(0.1)
        self.assertEqual(port.written, [b"A"], "wartende Nachrichten dürfen nicht mehr auf den geschlossenen Anschluss gehen")

    def test_exit_waits_for_reader_and_writer(self):
        port, ctl = self.busy()
        self.assertEqual(headless_shutdown.force_close_serial(ctl, ctl), 1)
        self.check_closed(port)
        self.assertIsNone(ctl.arduino)

    def test_hanging_write_is_cancelled(self):
        port, ctl = self.busy(write_time=30)
        ctl.close_grace = 0.2
        start = time.monotonic()
        ctl._stop_reader()
        ctl._close_serial(port, "Test")
        self.check_closed(port)
        self.assertLess(time.monotonic() - start, 3)

    def test_stuck_driver_closes_only_after_write_ends(self):
        port, ctl = self.busy(write_time=1.5, cancel_works=False)
        ctl.close_grace = ctl.close_abort = 0.2
        ctl._stop_reader()
        self.assertFalse(ctl.close_when_idle(port, port.close))
        self.assertTrue(port.is_open)
        end = time.monotonic() + 5
        while port.is_open and time.monotonic() < end:
            time.sleep(0.02)
        self.check_closed(port)

    def test_write_error_in_sender_closes_without_deadlock(self):
        port = WritingPort()
        ctl = make_ctl(port)
        ctl._start_reader()

        def fail(data):
            raise OSError("weg")
        port.write = fail
        ctl._ensure_tx_thread()
        ctl._tx_queue.put(web_serial.TxItem(port, "A"))
        end = time.monotonic() + 3
        while ctl.arduino is not None and time.monotonic() < end:
            time.sleep(0.02)
        self.check_closed(port)

    def test_sender_does_not_close_during_handshake(self):
        port = WritingPort()
        ctl = make_ctl(port)
        ctl.connecting = True
        with ctl._conn_lock:                              # der Verbindungsaufbau hält die Sperre
            t = threading.Thread(target=ctl.close_arduino_connection_after_write_error, args=(port, 0.1))
            t.start()
            t.join(3)
            self.assertTrue(port.is_open, "der Sendethread schloss den Anschluss unter dem Verbindungsaufbau")

    def test_handshake_without_answer_waits_for_writer(self):
        port = WritingPort(write_time=0.05)
        port.in_waiting = 0
        port.flush = lambda: None
        ctl = make_ctl(port)
        ctl._open_serial = lambda serial, name: port
        self.assertEqual(ctl._open_and_handshake("COMTEST")[0], "read_error")
        self.check_closed(port)
        self.assertTrue(b"".join(port.written).endswith(b"#X\r\n"), "die letzte Nachricht wird vor dem Schließen gesendet")

    def test_handshake_ends_after_write_error_in_sender(self):
        port = WritingPort(write_time=0.0)
        port.in_waiting = 0
        port.flush = lambda: None
        ctl = make_ctl(port)

        def fail(data):
            raise OSError("weg")
        port.write = fail
        ctl._open_serial = lambda serial, name: port
        start = time.monotonic()
        self.assertEqual(ctl._open_and_handshake("COMTEST")[0], "dropped")
        self.assertLess(time.monotonic() - start, 4)
        self.check_closed(port)

    def test_exit_leaves_port_in_foreign_use(self):
        port = BlockingPort()
        ctl = make_ctl(port)
        holding, done = threading.Event(), threading.Event()

        def detect():
            with PORT_ACCESS_LOCK:
                holding.set()
                done.wait(5)
        t = threading.Thread(target=detect, daemon=True)
        t.start()
        holding.wait(2)
        self.assertFalse(ctl.close_for_exit(timeout=0.1))
        self.assertTrue(port.is_open)
        done.set()
        t.join(2)
        self.assertTrue(ctl.close_for_exit(timeout=1))
        self.assertFalse(port.is_open)

    def test_detection_end_waits_for_writer(self):
        port, ctl = self.busy()
        ctl._stop_reader()
        old = M07.PG.global_controller
        M07.PG.global_controller = ctl
        try:
            M07._Close_Quiet(port)
        finally:
            M07.PG.global_controller = old
        self.check_closed(port)

    def test_exit_without_controller_method(self):
        class Plain:
            arduino = BlockingPort()
        self.assertEqual(headless_shutdown.force_close_serial(Plain(), None), 1)
        self.assertFalse(Plain.arduino.is_open)


if __name__ == "__main__":
    unittest.main(verbosity=2)
