# Datei-Version: 1.00 (2026-12-29) - test_esp32_linux_verbinden.py
# ----------------------------------------------------------------------------------------------
# Name:           test_esp32_linux_verbinden.py
# Path:           test_esp32_linux_verbinden.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Neu: Verbinden mit einem ESP32, der beim Öffnen des Anschlusses neu startet (Version 7.14)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_esp32_linux_verbinden.py  (braucht pyserial)

Nachbau einer LichtMaschine Pro am Raspberry Pi nach dem Protokoll eines Testers (7.02): Linux schaltet beim open() DTR und RTS kurz ein, der ESP32 startet neu, meldet sich mit dem Boot-ROM und
der Startmeldung und beantwortet Anfragen erst nach 2,1 bis 2,5 s. Was er vorher empfängt, geht verloren. Bis 7.13 gab das Verbinden nach 2 s auf, die Geräteauswahl nach 1,5 s."""
import os
import sys
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import serial_transport as T  # noqa: E402
from _web import web_serial  # noqa: E402
import proggen.M07_COM_Port_New as N  # noqa: E402

BOOT = (b"ets Jul 29 2019 12:21:46\r\n\r\nrst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\nconfigsip: 0, SPIWP:0xee\r\n"
        b"mode:DIO, clock div:2\r\nload:0x3fff0030,len:1184\r\nentry 0x400805e4\r\n")
BANNER = b"LEDs_AutoProg Ver 3: ESP32 3.6.0 29.12.26 14:58\r\n"
ANSWER = b"#?LEDs_AutoProg Ver 3: ESP32 3.6.0 29.12.26 14:58,66,3,2,2,2,2,2,15\r\n"
INFO = b"~MLLINFO type=LICHTMASCHINE platform=PRO hw=ESP32 ver=7.14\r\n"


class Esp32Port:
    """ESP32, der mit dem Anlegen des Objekts (= Öffnen) neu startet. ready: Sekunden bis zur ersten Antwort, None: er antwortet nie; boot: ob er sich mit dem Boot-ROM meldet"""
    portstr = port = "/dev/ttyUSB0"
    dtr = rts = cts = dsr = ri = cd = False

    def __init__(self, ready=2.45, boot=BOOT + BANNER):
        self.is_open, self.write_timeout, self.t0 = True, None, time.monotonic()
        self.ready, self.boot, self.rx = ready, boot, bytearray()

    @property
    def in_waiting(self):
        if self.boot:
            self.rx += self.boot
            self.boot = b""
        return len(self.rx)

    def read(self, n=1):
        if not self.in_waiting:
            time.sleep(0.01)
        out = bytes(self.rx[:n])
        del self.rx[:n]
        return out

    def write(self, data):
        if self.ready is not None and time.monotonic() - self.t0 >= self.ready:
            if b"#?" in bytes(data):
                self.rx += ANSWER
            if b"~MLLINFO" in bytes(data):
                self.rx += INFO
        return len(data)

    def flush(self):
        pass

    def reset_input_buffer(self):
        self.rx.clear()

    def close(self):
        self.is_open = False


class Ctl(web_serial.SerialMixin):
    def __init__(self, port, dtr_on=False):
        self._serial_init()
        self.port_obj, self.dtr_on, self.maxled = port, dtr_on, 20

    def getConfigData(self, key):
        return ""

    def set_connectstatusmessage(self, text, fg="black"):
        pass

    def _open_serial(self, serial_module, port):
        self._dtr_on_open = self.dtr_on
        return self.port_obj

    def set_maxLEDcnt(self, n):
        self.maxled = n

    def get_maxLEDcnt(self):
        return self.maxled


class ConnectTests(unittest.TestCase):
    def handshake(self, port, platform, dtr_on=False):
        ctl = Ctl(port, dtr_on)
        with mock.patch.object(T.sys, "platform", platform):
            t0 = time.monotonic()
            status, _err = ctl._open_and_handshake("/dev/ttyUSB0")
            dt = time.monotonic() - t0
        ctl._stop_reader()
        return status, dt

    def test_esp32_starting_on_open_connects(self):
        status, dt = self.handshake(Esp32Port(), "linux")
        self.assertEqual(status, "ok")
        self.assertLess(dt, 3.5)

    def test_boot_message_extends_the_wait_on_windows(self):
        self.assertEqual(self.handshake(Esp32Port(), "win32")[0], "ok")

    def test_silent_device_ends(self):
        for platform, dtr_on, low, high in (("win32", False, 1.8, 3.2), ("linux", False, 3.8, 5.0), ("linux", True, 1.8, 3.2)):       # Pico (DTR an) startet nicht neu
            with self.subTest(platform=platform, dtr_on=dtr_on):
                status, dt = self.handshake(Esp32Port(ready=None, boot=b""), platform, dtr_on)
                self.assertEqual(status, "read_error")
                self.assertGreater(dt, low)
                self.assertLess(dt, high)

    def test_endless_boot_messages_do_not_extend_again(self):
        port = Esp32Port(ready=None)
        port.write = lambda data: port.rx.extend(BOOT) or len(data)                      # Absturzschleife: immer neue Bootmeldungen
        status, dt = self.handshake(port, "win32")
        self.assertEqual(status, "read_error")
        self.assertLess(dt, 5.0)


class DeviceDialogTests(unittest.TestCase):
    def ask(self, port, board="esp32", first=True, timeout=1.2):
        t0 = time.monotonic()
        return N._Ask(port, "~MLLINFO", "~MLLINFO ", timeout, [], board, first), time.monotonic() - t0

    def test_esp32_starting_on_open_is_recognized(self):
        for first in (True, False):
            with self.subTest(first=first):
                answer, _dt = self.ask(Esp32Port(), first=first)
                self.assertEqual((answer or {}).get("type"), "LICHTMASCHINE")

    def test_wait_is_unchanged_without_boot_message(self):
        self.assertLess(self.ask(Esp32Port(ready=None, boot=b""))[1], 2.0)
        self.assertLess(self.ask(Esp32Port(ready=None), board="nano")[1], 2.0)

    def test_crash_loop_ends(self):
        port = Esp32Port(ready=None)
        port.write = lambda data: port.rx.extend(BOOT) or len(data)
        answer, dt = self.ask(port)
        self.assertIsNone(answer)
        self.assertLess(dt, 5.0)


class RuleTests(unittest.TestCase):
    def test_boot_seen(self):
        for raw in (BOOT, BANNER, BOOT[60:], b"load:0x40078000,len:13232\r\n"):
            self.assertTrue(T.boot_seen(raw), raw)
        for raw in (b"", ANSWER, INFO, b"starting Arduino OTA\r\n" * 5, b"512.53\r\n5V Netzteil angeschlossen\r\n"):
            self.assertFalse(T.boot_seen(raw), raw)

    def test_resets_on_open(self):
        self.assertTrue(T.resets_on_open(False, "linux") and T.resets_on_open(False, "darwin"))
        self.assertFalse(T.resets_on_open(True, "linux") or T.resets_on_open(False, "win32"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
