# Datei-Version: 1.03 (2026-12-25) - test_chip_lock.py
# ----------------------------------------------------------------------------------------------
# Name:           test_chip_lock.py
# Path:           test_chip_lock.py
# Version:        1.03
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-16  Neu: Chip-Prüfung mit esptool nur wenn nötig (Verbinden ohne Info, web_serial.chip_check_needed/verify_esp32_chip) und unter PORT_ACCESS_LOCK (serial_transport.locked_call), dieselbe Sperre wie Ident und Verbinden
#   1.01  2026-12-21  Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp: die Ordner werden beim Beenden und beim nächsten Start gelöscht (Zeilen mit # v1.01)
#   1.02  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.03  2026-12-25  verify_esp32_chip fragt zuerst die Firmware (web_serial 1.50): hier ohne Antwort, damit esptool geprüft wird. Zeilen mit '# v1.03'
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_chip_lock.py

Benutzt die echten Funktionen serial_transport.locked_call, web_serial.chip_check_needed, web_serial.verify_esp32_chip und den Ablauf von connect() mit einem Gerät, das nicht antwortet.
Nicht geprüft: esptool selbst, die Geräteauswahl in der Oberfläche und echte Hardware (ESP32-S3 an einem Anschluss)."""
import os
import sys
import tempfile
import threading
import unittest
import unittest.mock  # v1.03

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir  # v1.01
#os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")  # v1.01 (entfallen)
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")  # v1.01
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import serial_transport as T  # noqa: E402
from test_monitor_connect import FakeSerial  # noqa: E402  (nur das Testgerät, nicht die Tests)


class ChipLock(unittest.TestCase):
    def test_runs_with_lock_held_and_returns_result(self):
        seen = {}

        def func(a, b=0):
            seen["owned"] = T.PORT_ACCESS_LOCK._is_owned()
            return a + b

        self.assertEqual(T.locked_call(func, 2, b=3), 5)
        self.assertTrue(seen["owned"])
        self.assertFalse(T.PORT_ACCESS_LOCK._is_owned())

    def test_other_thread_waits_during_call(self):
        result = {}

        def other():
            got = T.PORT_ACCESS_LOCK.acquire(timeout=0.3)
            result["got"] = got
            if got:
                T.PORT_ACCESS_LOCK.release()

        def func():
            t = threading.Thread(target=other)
            t.start()
            t.join()

        T.locked_call(func)
        self.assertFalse(result["got"], "zweiter Zugriff hätte während des Aufrufs warten müssen")

    def test_lock_released_after_exception(self):
        def boom():
            raise ValueError("Testfehler")

        with self.assertRaises(ValueError):
            T.locked_call(boom)
        self.assertFalse(T.PORT_ACCESS_LOCK._is_owned())
        result = {}

        def other():
            result["got"] = T.PORT_ACCESS_LOCK.acquire(timeout=1)
            if result["got"]:
                T.PORT_ACCESS_LOCK.release()

        t = threading.Thread(target=other)
        t.start()
        t.join()
        self.assertTrue(result["got"], "Sperre nach einem Fehler nicht freigegeben")

    def test_web_serial_uses_the_same_lock(self):
        from _web import web_serial
        self.assertIs(web_serial.PORT_ACCESS_LOCK, T.PORT_ACCESS_LOCK)


class ChipCheck(unittest.TestCase):
    """chip_check_needed (wann prüft esptool?) und verify_esp32_chip (unter der Sperre, nur einmal je Anschluss)"""

    def setUp(self):
        from _web import web_serial as WS
        from headless import headless_usb_detect as UD
        from headless import headless_esp32_ota as OTA
        import proggen.M28_Diverse as M28
        from serial.tools import list_ports
        self.WS, self.UD, self.OTA, self.M28, self.lp = WS, UD, OTA, M28, list_ports
        self.saved = (list_ports.comports, WS.port_type, UD.chip_for_device, UD.S3_PROVIDER, OTA.detect_chip, M28.Is_PlatformIO)

        class P:
            device = "COM25"

        list_ports.comports = lambda include_links=False: [P()]
        WS.port_type = lambda p: "ESP32"
        UD.chip_for_device = lambda d, *a, **k: ""
        UD.S3_PROVIDER = None
        M28.Is_PlatformIO = lambda: False
        import proggen.M07_COM_Port_New as M07New  # v1.03
        firmware = unittest.mock.patch.object(M07New, "Query_ESP32_Chip", return_value="")  # v1.03: kein Zugriff auf einen echten Anschluss
        firmware.start()  # v1.03
        self.addCleanup(firmware.stop)  # v1.03
        WS._CHIP_CHECKED.clear()
        UD.VERIFIED.clear()

    def tearDown(self):
        (self.lp.comports, self.WS.port_type, self.UD.chip_for_device, self.UD.S3_PROVIDER, self.OTA.detect_chip, self.M28.Is_PlatformIO) = self.saved
        self.WS._CHIP_CHECKED.clear()
        self.UD.VERIFIED.clear()

    def test_needed_for_an_esp32_port_without_confirmed_chip(self):
        self.assertTrue(self.WS.chip_check_needed("COM25"))

    def test_not_needed_in_the_other_cases(self):
        WS, UD = self.WS, self.UD
        self.assertFalse(WS.chip_check_needed("IP:192.168.1.5"))                     # WLAN
        self.assertFalse(WS.chip_check_needed(""))
        self.assertFalse(WS.chip_check_needed("COM99"))                              # Anschluss nicht in der Liste
        WS.port_type = lambda p: "Nano/Uno"
        self.assertFalse(WS.chip_check_needed("COM25"))                              # kein ESP32 (zum Beispiel ein neuer Nano)
        WS.port_type = lambda p: "ESP32"
        UD.chip_for_device = lambda d, *a, **k: "ESP32S3_USB"
        self.assertFalse(WS.chip_check_needed("COM25"))                              # USB-Stecker des ESP32-S3: gesperrt
        UD.chip_for_device = lambda d, *a, **k: ""
        UD.S3_PROVIDER = lambda: False
        self.assertFalse(WS.chip_check_needed("COM25"))                              # Einstellung ESP32-S3 Unterstützung aus
        UD.S3_PROVIDER = None
        UD.set_verified_chip("COM25", "ESP32")
        self.assertFalse(WS.chip_check_needed("COM25"))                              # schon bestätigt

    def test_verify_runs_under_the_lock_and_remembers_the_chip(self):
        seen = {}

        def detect(dev, report, pio=None):
            seen["owned"] = T.PORT_ACCESS_LOCK._is_owned()
            seen["dev"] = dev
            return "ESP32S3"

        self.OTA.detect_chip = detect
        self.assertTrue(self.WS.verify_esp32_chip("COM25"))
        self.assertTrue(seen["owned"])
        self.assertEqual(seen["dev"], "COM25")
        self.assertEqual(self.UD.VERIFIED.get("COM25"), "ESP32S3")
        self.assertFalse(self.WS.chip_check_needed("COM25"))

    def test_verify_without_result_is_not_repeated(self):
        calls = []
        self.OTA.detect_chip = lambda dev, report, pio=None: calls.append(dev) or ""
        self.assertFalse(self.WS.verify_esp32_chip("COM25"))
        self.assertNotIn("COM25", self.UD.VERIFIED)
        self.assertFalse(self.WS.chip_check_needed("COM25"))                         # einmalig, auch ohne Ergebnis
        self.assertEqual(calls, ["COM25"])


class ConnectChipCheck(unittest.TestCase):
    """connect(): nur im Ablauf der Geräteauswahl (chip_check): Info bleibt aus -> einmalig esptool; Info kommt oder kein chip_check -> kein esptool"""

    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        cls.ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        cls.ctrl.create_excel_application()

    def setUp(self):
        from _web import web_serial as WS
        import time
        c = self.ctrl
        self.WS, self.time = WS, time
        self.fake = FakeSerial()
        self.messages, self.sent, self.verified = [], [], []
        self.saved = (c._open_serial, c._start_reader, c._msg, c.send_to_ARDUINO, c.send_to_ARDUINO_init_buffer, c._wait_sent, WS.chip_check_needed, WS.verify_esp32_chip, time.sleep)
        c._open_serial = lambda serial, port: self.fake
        c._start_reader = lambda: None
        c._msg = lambda text, title="", *a, **k: self.messages.append((title, text)) or 6
        c.send_to_ARDUINO = lambda text, *a, **k: self.sent.append(text)
        c.send_to_ARDUINO_init_buffer = lambda *a, **k: None
        c._wait_sent = lambda *a, **k: None
        WS.verify_esp32_chip = lambda dev: self.verified.append((dev, T.PORT_ACCESS_LOCK._is_owned())) or True
        orig_sleep = time.sleep
        time.sleep = lambda s: orig_sleep(min(s, 0.001))                              # den Handshake nicht in Echtzeit abwarten
        c.arduino = None
        c.ARDUINO_current_portname = ""
        c.chip_check = False

    def tearDown(self):
        c, WS = self.ctrl, self.WS
        (c._open_serial, c._start_reader, c._msg, c.send_to_ARDUINO, c.send_to_ARDUINO_init_buffer, c._wait_sent, WS.chip_check_needed, WS.verify_esp32_chip, self.time.sleep) = self.saved
        c.arduino = None
        c.ARDUINO_current_portname = ""
        c.chip_check = False

    def test_no_info_runs_esptool_once_when_needed(self):
        self.WS.chip_check_needed = lambda port: True
        self.ctrl.chip_check = True
        self.assertFalse(self.ctrl.connect("COM79"))                                 # das Gerät antwortet nie
        self.assertEqual([v[0] for v in self.verified], ["COM79"])
        self.assertTrue(any("Falsche oder keine Antwort" in m[1] for m in self.messages))   # der Dialog bleibt für den Anwender

    def test_no_info_without_need_does_not_run_esptool(self):
        self.WS.chip_check_needed = lambda port: False
        self.ctrl.chip_check = True
        self.assertFalse(self.ctrl.connect("COM79"))
        self.assertEqual(self.verified, [])

    def test_no_info_without_chip_check_flag_does_not_run_esptool(self):
        self.WS.chip_check_needed = lambda port: True                                 # Knopf, Start-Autoconnect, Reiterwechsel: kein chip_check
        self.assertFalse(self.ctrl.connect("COM79"))
        self.assertEqual(self.verified, [])

    def test_connect_silent_sets_the_flag_only_for_the_call(self):
        self.WS.chip_check_needed = lambda port: True
        self.assertFalse(self.ctrl.connect_silent(port="COM79", wlan=False))          # ohne chip_check
        self.assertEqual(self.verified, [])
        self.assertFalse(self.ctrl.connect_silent(port="COM79", wlan=False, chip_check=True))
        self.assertEqual([v[0] for v in self.verified], ["COM79"])
        self.assertFalse(self.ctrl.chip_check)                                        # danach wieder aus

    def test_info_ok_does_not_run_esptool(self):
        self.WS.chip_check_needed = lambda port: True
        self.ctrl.chip_check = True
        self.fake.reply = b"#?LEDs_AutoProg V3.5 Nano\r\n"
        self.ctrl.connect("COM78")
        self.assertEqual(self.verified, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
