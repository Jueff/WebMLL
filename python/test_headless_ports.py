# Datei-Version: 1.02 (2026-12-28) - test_headless_ports.py
# ----------------------------------------------------------------------------------------------
# Name:           test_headless_ports.py
# Path:           test_headless_ports.py
# Version:        1.02
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Pull Request 407 (Testwerkzeug Fake-Geräte): die Anschlüsse liest serial_transport.list_com_ports (mit den com0com-Anschlüssen der Fakes). Zeilen mit '# v1.02'
#   1.01  2026-12-27  Issue 334: den Chip innerhalb der nachgebildeten Anschlussliste bestätigen. Zeilen mit '# v1.01'
#   1.00  2026-12-26  Neu (Issue 328): gemeinsame Anschlussliste und Einordnung (headless_ports 1.00) und die Hüllen darüber
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_headless_ports.py

Benutzt die echten Funktionen von headless/headless_ports.py und die Hüllen Classify_Port, port_type, _classify_group und Device_Type_Of_Port. Ersetzt wird nur
serial.tools.list_ports.comports. Es wird kein Anschluss geöffnet. Nicht geprüft: echte Hardware."""
import os
import re
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from headless import headless_ports as HP  # noqa: E402
from headless import headless_usb_detect as UD  # noqa: E402


def port(device, vid=None, pid=None, description="n/a", hwid=None):
    hwid = hwid if hwid is not None else ("USB VID:PID=%04X:%04X" % (vid, pid) if vid is not None else "n/a")
    return SimpleNamespace(device=device, vid=vid, pid=pid, description=description, hwid=hwid, manufacturer="", product="", serial_number="", location="")


CH340 = port("COM3", 0x1A86, 0x7523, "USB-SERIAL CH340 (COM3)")
CP2102 = port("COM4", 0x10C4, 0xEA60, "Silicon Labs CP210x USB to UART Bridge (COM4)")
FTDI = port("COM5", 0x0403, 0x6001, "USB Serial Port (COM5)")
PICO = port("COM6", 0x2E8A, 0x000A, "Serielles USB-Gerät (COM6)")
S3 = port("COM7", 0x303A, 0x1001, "Serielles USB-Gerät (COM7)")
SERVO = port("COM8", 0x2E8A, 0x000A, "Serielles USB-Gerät (COM8)")
UNKNOWN = port("COM9", 0x9999, 0x0001, "Irgendwas")
TTYS0 = port("/dev/ttyS0")
ALL = [CH340, CP2102, FTDI, PICO, S3, SERVO, UNKNOWN, TTYS0]


def patched(ports):
    return mock.patch("serial.tools.list_ports.comports", side_effect=lambda include_links=False: list(ports))


class ListTests(unittest.TestCase):
    def setUp(self):
        HP._state["failed"] = False
        self.addCleanup(HP._state.update, failed=False)

    def test_empty_tty_is_skipped_on_linux_only(self):
        with patched(ALL):
            with mock.patch.object(HP.os, "name", "posix"):
                self.assertNotIn(TTYS0, HP.list_ports())
                self.assertIn(TTYS0, HP.list_ports(skip_empty_ttys=False))
                self.assertTrue(HP.is_present("/dev/ttyS0"))                    # ausdrücklich genannt: wird gefunden
            with mock.patch.object(HP.os, "name", "nt"):
                self.assertIn(TTYS0, HP.list_ports())

    def test_real_ttys_stays(self):
        real = port("/dev/ttyS1", hwid="PNP0501")
        with patched([real]), mock.patch.object(HP.os, "name", "posix"):
            self.assertEqual(HP.list_ports(), [real])

    def test_find_port_ignores_case(self):
        with patched(ALL):
            self.assertIs(HP.find_port("com4"), CP2102)
            self.assertIsNone(HP.find_port("COM99"))
            for empty in ("", None, " "):
                self.assertFalse(HP.is_present(empty))

    def test_error_gives_empty_list_and_one_warning(self):
        with mock.patch("serial.tools.list_ports.comports", side_effect=OSError("kaputt")):
            with self.assertLogs(HP.logger, "DEBUG") as log:
                self.assertEqual([HP.list_ports(), HP.list_ports()], [[], []])
                self.assertFalse(HP.is_present("COM3"))
        self.assertEqual([r.levelname for r in log.records], ["WARNING", "DEBUG", "DEBUG"])


class ClassifyTests(unittest.TestCase):
    """Alle Hüllen melden für denselben Anschluss dasselbe Gerät"""

    @classmethod
    def setUpClass(cls):
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        import proggen.M08_ARDUINO as M08
        from _web import web_serial
        from _web.forms import select_com_port
        cls.M07, cls.M07New, cls.M08, cls.WS, cls.SEL = M07, M07New, M08, web_serial, select_com_port

    def setUp(self):
        for d in (self.M07.SERVO_PORTS, self.M07New.OTHER_TYPES, UD.VERIFIED):
            p = mock.patch.dict(d, clear=True)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.object(UD, "S3_PROVIDER", None)                          # Einstellung ESP32-S3 Unterstützung an
        p.start()
        self.addCleanup(p.stop)

    def names(self, cp):
        with patched(ALL):
            form = self.SEL.CSelect_COM_Port_UserForm
            return self.M07.Classify_Port(cp), self.WS.port_type(cp), form._classify_group(None, cp), self.M08.Device_Type_Of_Port(cp.device)

    def test_same_device_in_every_wrapper(self):
        nano, esp, pico = ("Nano", "Nano/Uno", "Classic", "Nano"), ("ESP32", "ESP32", "Pro", "ESP32"), ("Pico", "Pico", "Pico", "Pico")
        for cp, want in ((CH340, nano), (FTDI, nano), (CP2102, esp), (S3, esp), (PICO, pico),
                         (UNKNOWN, ("", "", "unbekannt", "")), (TTYS0, ("", "", "unbekannt", ""))):
            with self.subTest(cp.device):
                self.assertEqual(self.names(cp), want)

    def test_other_device_in_every_wrapper(self):
        want = ("Servo", "PICOSERVO", "Servo", "Servo")
        self.M07New.OTHER_TYPES["COM8"] = "PICOSERVO"                           # nur ein Merker: trotzdem überall dasselbe
        self.assertEqual(self.names(SERVO), want)
        self.M07New.OTHER_TYPES.clear()
        self.M07.SERVO_PORTS["COM8"] = "1.0"
        self.assertEqual(self.names(SERVO), want)
        self.assertEqual(self.names(PICO)[0], "Pico")                           # ein anderer Pico bleibt ein Pico

    def test_identity_keeps_platform(self):
        self.M07New.OTHER_TYPES["com8"] = "PICOSERVO"
        found = HP.classify(SERVO)
        self.assertEqual((found.identity, found.platform), ("PICOSERVO", "PICO"))

    def test_chip(self):
        self.assertEqual([HP.classify(p).chip for p in (CP2102, S3, CH340)], ["ESP32", "ESP32S3_USB", ""])
        with patched(ALL):                                                      # v1.01: die USB-Daten werden mit dem Chip gemerkt
            UD.set_verified_chip("COM3", "ESP32")                                   # ESP32 hinter einem CH340, mit esptool bestätigt
        self.assertEqual(HP.classify(CH340).chip, "ESP32")
        self.assertEqual(self.names(CH340)[3], "ESP32")

    def test_weak_rules_only_on_request(self):
        weak = port("COM10", 0x9999, 0x0002, "USB Serial Port (COM10)")
        self.assertEqual((HP.classify(weak).platform, HP.classify(weak, weak=True).platform), ("", "AM328"))


class SinglePlaceTests(unittest.TestCase):
    def test_only_one_module_reads_the_ports(self):
        """comports() steht nur in headless_ports; Ausnahme: pi_check.py (eigenständige Prüfung der Installation, meldet den Fehler von pyserial selbst)"""
        found = []
        for folder in ("", "_web", "headless", "proggen", "mlpyproggen", "pattgen", "ExcelAPI"):
            for base, dirs, files in os.walk(os.path.join(ROOT, folder)):
                dirs[:] = [] if not folder else [d for d in dirs if d != "__pycache__"]
                for name in files:
                    if name.endswith(".py") and not name.startswith("test_"):
                        with open(os.path.join(base, name), encoding="utf-8", errors="replace") as fh:
                            if any(re.search(r"(list_ports|portlist|_?lp|modul)\.comports\(", line.split("#")[0]) for line in fh):
                                found.append(os.path.relpath(os.path.join(base, name), ROOT).replace(os.sep, "/"))
        self.assertEqual(sorted(found), ["pi_check.py", "serial_transport.py"])  # v1.02: Testwerkzeug: headless_ports liest über serial_transport.list_com_ports


if __name__ == "__main__":
    unittest.main()
