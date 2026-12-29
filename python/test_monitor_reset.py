# Datei-Version: 1.04 (2026-12-29) - test_monitor_reset.py
# ----------------------------------------------------------------------------------------------
# Name:           test_monitor_reset.py
# Path:           test_monitor_reset.py
# Version:        1.04
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-29  Reset-Test: reset.uf2 über picotool (headless_pico.flash_uf2) statt Kopieren. Zeilen mit '# v1.04'
#   1.03  2026-12-27  Issue 356: Temp-Ordner ueber headless_tempdir.new_folder, er wird beim Beenden geloescht
#   1.02  2026-12-26  Pico: ~MLLRESET, ohne Bestätigung Neustart über den Bootmodus (web_serial 1.50, headless_pico_reset). Zeilen mit '# v1.02'
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.00  2026-12-21  Neu: Reset auslösen im Serial Monitor (web_serial 1.47, reset_kind, reset_device)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_monitor_reset.py

Prüft mit einem gefälschten Anschluss, dass reset_device Nano/Uno mit DTR-Puls und ESP32 mit RTS-Puls zurücksetzt, den Anschluss offen lässt, DTR und RTS danach aus hat
den Pico über ~MLLRESET oder über den Bootmodus neu startet und bei WLAN und ohne Verbindung nichts sendet."""
import os
import struct  # v1.02
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock  # v1.02

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
sys.path.insert(0, ROOT)
from headless import headless_tempdir  # noqa: E402
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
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

    def _reset_pico(self, answer, drive=None):  # v1.02
        """reset_device am Pico; answer = Antwort der Firmware auf ~MLLRESET (None: keine)"""
        self._port(0x2E8A, 0x000A, "USB Serial Device (COM90)")
        sent = []

        def send(text, **_kw):
            sent.append(text)
            if answer:
                self.ctrl.queue.put(answer)
        with mock.patch.object(self.ctrl, "send_to_ARDUINO", send), mock.patch.object(self.ctrl, "pico_reset_wait", 0.1), \
                mock.patch.object(self.ctrl, "_start_reconnect_watch") as watch, \
                mock.patch("headless.headless_pico_reset.reset_over_drive", side_effect=drive) as over_drive:
            self.assertEqual(self.ctrl.reset_kind(), "pico")
            ok = self.ctrl.reset_device()
        self.assertEqual(sent, ["~MLLRESET\n"])
        self.assertTrue(self.ser.closed)                                          # der Anschluss verschwindet: schließen und neu verbinden
        self.assertEqual((self.ctrl.lost_port, watch.call_args.args[0]), ("COM90", "COM90"))
        self.assertEqual(self.ser.events.count(("dtr", False)), 0)                # keine Pulse
        return ok, over_drive

    def test_pico_command_is_confirmed(self):  # v1.02
        ok, over_drive = self._reset_pico("~MLLRESET OK\r\n")
        self.assertTrue(ok)
        over_drive.assert_not_called()

    def test_pico_with_older_firmware_uses_boot_mode(self):  # v1.02
        for answer in ("~MLLERR cmd\r\n", None):
            self.ctrl.arduino = self.ser = FakeSerial()
            ok, over_drive = self._reset_pico(answer)
            self.assertTrue(ok)
            over_drive.assert_called_once_with("COM90")

    def test_pico_boot_mode_error_is_shown(self):  # v1.02
        seq = self.ctrl.queue.lines_since(0)[0]
        ok, _ = self._reset_pico(None, drive=RuntimeError("kein Laufwerk"))
        self.assertFalse(ok)
        self.assertTrue(any("kein Laufwerk" in text for _t, text in self.ctrl.queue.lines_since(seq)[1]))

    def test_pico_is_not_reset_during_config_transfer(self):  # v1.02
        self._port(0x2E8A, 0x000A, "USB Serial Device (COM90)")
        self.ctrl.cfg_lines = object()
        try:
            self.assertFalse(self.ctrl.reset_device())
        finally:
            self.ctrl.cfg_lines = None
        self.assertFalse(self.ser.closed)

    def test_reset_uf2_only_targets_ram(self):  # v1.02
        from headless import headless_pico_reset as R
        data = R.build_uf2()
        self.assertEqual(len(data), 512)
        m0, m1, flags, addr, size, number, count, family = struct.unpack("<8I", data[:32])
        self.assertEqual((m0, m1, struct.unpack("<I", data[-4:])[0]), (0x0A324655, 0x9E5D5157, 0x0AB16F30))
        self.assertEqual((flags, addr, size, number, count, family), (0x2000, 0x20000000, 256, 0, 1, 0xE48BFF56))
        self.assertEqual(data[32:32 + len(R.RESET_CODE)], R.RESET_CODE)

    def test_reset_over_drive_uses_picotool_flash(self):  # v1.04
        from headless import headless_pico_reset as R
        seen = {}

        def fake_flash(path, serial_port=None, wait_s=0, log=None):
            seen["path"] = path
            seen["port"] = serial_port
            with open(path, "rb") as f:
                seen["data"] = f.read()
            return ""
        with mock.patch.object(R.headless_pico, "find_boot_drives", return_value=[]), \
                mock.patch.object(R.headless_pico, "flash_uf2", side_effect=fake_flash) as flash:
            R.reset_over_drive("COM90")
            flash.assert_called_once()
        self.assertEqual(seen["port"], "COM90")
        self.assertEqual(seen["data"], R.build_uf2())
        self.assertEqual(os.path.basename(seen["path"]), "reset.uf2")

    def test_reset_over_drive_refuses_a_second_pico(self):  # v1.02
        from headless import headless_pico_reset as R
        with mock.patch.object(R.headless_pico, "find_boot_drives", return_value=["E:\\"]), mock.patch.object(R.headless_pico, "enter_boot_mode") as boot:
            self.assertRaises(RuntimeError, R.reset_over_drive, "COM90")
            boot.assert_not_called()

    def test_wlan_and_no_connection_are_not_resettable(self):  # v1.02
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
