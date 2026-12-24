# Datei-Version: 1.01 (2026-12-24) - test_monitor_reset.py
# ----------------------------------------------------------------------------------------------
# Name:           test_monitor_reset.py
# Path:           test_monitor_reset.py
# Version:        1.01
# Last Update:    2026-12-24
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.00  2026-12-21  Neu: Reset auslösen im Serial Monitor (web_serial 1.47, reset_kind, reset_device)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_monitor_reset.py

Prüft mit einem gefälschten Anschluss, dass reset_device Nano/Uno mit DTR-Puls und ESP32 mit RTS-Puls zurücksetzt, den Anschluss offen lässt, DTR und RTS danach aus hat
und bei Pico, WLAN und ohne Verbindung nichts sendet."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")
sys.path.insert(0, ROOT)
os.chdir(ROOT)


class FakeSerial:
    """Merkt sich jede Änderung von DTR und RTS (Name, Wert)."""
    def __init__(self, port="COM90"):
        self.portstr, self.is_open, self.closed = port, True, False
        self.events = []
        self._dtr = self._rts = False

    @property
    def dtr(self):
        return self._dtr

    @dtr.setter
    def dtr(self, v):
        self._dtr = v
        self.events.append(("dtr", v))

    @property
    def rts(self):
        return self._rts

    @rts.setter
    def rts(self, v):
        self._rts = v
        self.events.append(("rts", v))

    @property
    def cts(self):
        return False

    dsr = ri = cd = cts

    def close(self):
        self.closed = True


class MonitorResetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        cls.ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        cls.ctrl.create_excel_application()

    def setUp(self):
        import serial.tools.list_ports as lp
        self.lp, self.saved_comports = lp, lp.comports
        self.ctrl.ARDUINO_IP = False
        self.ctrl.ARDUINO_startmessage = ""
        self.ser = FakeSerial()
        self.ctrl.arduino = self.ser
        self.ctrl.clear_tx_queue = lambda: setattr(self, "cleared", True)
        self.cleared = False

    def tearDown(self):
        self.lp.comports = self.saved_comports
        self.ctrl.arduino = None
        del self.ctrl.clear_tx_queue

    def _port(self, vid, pid, desc):
        self.lp.comports = lambda *a, **k: [SimpleNamespace(device="COM90", vid=vid, pid=pid, description=desc, hwid="USB VID:PID=%04X:%04X" % (vid, pid))]

    def test_nano_gets_a_dtr_pulse_and_stays_open(self):
        self._port(0x1A86, 0x7523, "USB-SERIAL CH340 (COM90)")
        self.assertEqual(self.ctrl.reset_kind(), "nano")
        self.assertTrue(self.ctrl.reset_device())
        self.assertIn(("dtr", True), self.ser.events)
        self.assertLess(self.ser.events.index(("dtr", True)), self.ser.events.index(("dtr", False)))
        self.assertEqual((self.ser.dtr, self.ser.rts), (False, False))           # wie nach dem Öffnen
        self.assertTrue(self.ser.is_open and not self.ser.closed)                 # Anschluss bleibt offen
        self.assertTrue(self.cleared)                                             # Sendewarteschlange geleert

    def test_esp32_gets_an_rts_pulse_with_dtr_off(self):
        self._port(0x10C4, 0xEA60, "Silicon Labs CP210x USB to UART Bridge (COM90)")
        self.assertEqual(self.ctrl.reset_kind(), "esp32")
        self.assertTrue(self.ctrl.reset_device())
        self.assertNotIn(("dtr", True), self.ser.events)                          # DTR an würde GPIO0 ziehen (Download-Modus)
        self.assertLess(self.ser.events.index(("rts", True)), self.ser.events.index(("rts", False)))
        self.assertEqual((self.ser.dtr, self.ser.rts), (False, False))            # RTS aus: kein gehaltener Reset (Issue 129)
        self.assertTrue(self.ser.is_open and not self.ser.closed)

    def test_pico_wlan_and_no_connection_are_not_resettable(self):
        self._port(0x2E8A, 0x000A, "USB Serial Device (COM90)")
        self.assertEqual(self.ctrl.reset_kind(), "")
        self.assertFalse(self.ctrl.reset_device())
        self.assertEqual(self.ser.events, [])
        self._port(0x1A86, 0x7523, "USB-SERIAL CH340 (COM90)")
        self.ctrl.ARDUINO_IP = True
        self.assertEqual(self.ctrl.reset_kind(), "")
        self.ctrl.ARDUINO_IP = False
        self.ctrl.arduino = None
        self.assertEqual(self.ctrl.reset_kind(), "")
        self.assertFalse(self.ctrl.reset_device())

    def test_unknown_port_uses_the_start_message(self):
        self._port(0x9999, 0x0001, "Unbekannt (COM90)")
        self.ctrl.ARDUINO_startmessage = "LEDs_AutoProg Ver 3: ESP32 3.6.0 21.12.26 21:40"
        self.assertEqual(self.ctrl.reset_kind(), "esp32")

    def test_pulse_error_returns_false(self):
        self._port(0x1A86, 0x7523, "USB-SERIAL CH340 (COM90)")
        class Broken(FakeSerial):
            @FakeSerial.dtr.setter
            def dtr(self, v):
                raise OSError("weg")
        self.ctrl.arduino = Broken()
        self.assertFalse(self.ctrl.reset_device())


if __name__ == "__main__":
    unittest.main()
