# Datei-Version: 1.10 (2026-12-30) - test_esp32s3.py
# ----------------------------------------------------------------------------------------------
# Name:           test_esp32s3.py
# Path:           test_esp32s3.py
# Version:        1.10
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.10  2026-12-30  Version 7.26 (Issue 538): EspSoftwareSerial mit fester Version. Zeilen mit '# v1.10'
#   1.09  2026-12-28  NmraDcc mit fester Version (Issue 454). Zeilen mit '# v1.09'
#   1.08  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.08'
#   1.07  2026-12-25  Firmware meldet platform=PRO und die Hardware in hw= (MLLAdminCommunication.h 1.05). Zeilen mit '# v1.07'
#   1.06  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.05  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.04  2026-12-21  Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp: die Ordner werden beim Beenden und beim nächsten Start gelöscht (Zeilen mit # v1.04)
#   1.03  2026-12-18  FastLED-Eintraege mit Besitzer (fastled/FastLED@=...); ESP32-S3 erwartet FastLED 3.9.13 (M02 1.08). Zeilen mit '# v1.03'
#   1.02  2026-12-17  Erwartung angepasst: der CH343 (1A86:55D3) ist auch ohne die Einstellung ESP32-S3 kein Nano (headless_usb_detect 1.06, Pull Request 206). Zeilen mit '# v1.02'
#   1.01  2026-12-16  MllReplyLine mit Format und Varargs (MLLAdminCommunication.h 1.02), WLAN-Antworten ueber MllReplyLine (ESP32WifiUsb.h, ESP32DeviceConnection.h): Tests fuer die Antwortzeilen
#   1.00  2026-12-14  Neu: LichtMaschine Pro S3 (ESP32-S3) als Untertyp von Pro: Build-Option, Plattformschluessel und Spalte ESP32S3 in Platform_Parameters, PlatformIO-Umgebung esp32s3,
#                     Chip ESP32S3 aus der USB-Kennung 303A (die LichtMaschine bleibt LichtMaschine Pro)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_esp32s3.py

Benutzt die echte Arbeitsmappe (HeadlessAppController, wie test_hardware_type.py) und die echten Funktionen. Es wird kein Anschluss geoeffnet und nichts kompiliert.
Nicht geprueft: Build mit PlatformIO, Hochladen, Oberflaeche (NiceGUI), echte Hardware (ESP32-S3)."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir  # v1.04
#os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")  # v1.04 (entfallen)
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")  # v1.04
sys.path.insert(0, ROOT)
os.chdir(ROOT)

NOT_FREE = {0, 3, 19, 20, 43, 44, 45, 46} | set(range(22, 38))   # Strapping (0, 3, 45, 46), USB (19, 20), UART0 (43, 44: Serial ueber CH343), nicht vorhanden (22 bis 25), Flash/PSRAM (26 bis 37, Octal-PSRAM-Module); 38 und 48 (Onboard-LED v1.1 und v1.0) sind erlaubt
PIN_PARAMS = ("SPI_Pins", "A_Pins", "I_Pins", "O_Pins", "OV_Pins", "Pu_Pins", "LED_Pins", "LDR_Pin", "SwitchA_Pins", "SwitchB_Pins", "SwitchC_Pins", "SwitchD_Pins", "CLK_Pin", "RST_Pin")


def port(device, vid, desc, pid):
    return SimpleNamespace(device=device, description=desc, hwid="USB VID:PID=%04X:%04X" % (vid, pid), vid=vid, pid=pid, serial_number="")


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.M02_Public as M02
        import proggen.M02a_Public as M02a
        import proggen.M25_Columns as M25
        import proggen.M30_Tools as M30
        import proggen.M08_ARDUINO as M08
        import ExcelAPI.XLA_Application as P01
        cls.M02, cls.M02a, cls.M25, cls.M30, cls.M08, cls.P01 = M02, M02a, M25, M30, M08, P01

    def set_board(self, board):
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL] = board
        self.M30.Clear_Platform_Parameter_Cache()


class BoardAndPlatformTests(Base):
    def test_s3_is_pro_but_has_own_platform_key(self):
        self.set_board(self.M02.BOARD_ESP32S3)
        self.assertEqual(self.M02a.Get_BoardTyp(), self.M02.HT_ESP32)          # alle Pro-Regeln gelten weiter
        self.assertEqual(self.M02a.Get_PlatformKey(), "ESP32S3")
        self.set_board(self.M02.BOARD_ESP32)
        self.assertEqual(self.M02a.Get_PlatformKey(), self.M02.HT_ESP32)
        self.set_board(self.M02.BOARD_PICO)
        self.assertEqual(self.M02a.Get_PlatformKey(), self.M02.HT_PICO)

    def test_usb_and_uart_variants(self):
        M02 = self.M02
        self.assertTrue(M02.Is_ESP32S3(M02.BOARD_ESP32S3_USB) and M02.Is_ESP32S3_USB(M02.BOARD_ESP32S3_USB))
        self.assertTrue(M02.Is_ESP32S3(M02.BOARD_ESP32S3) and not M02.Is_ESP32S3_USB(M02.BOARD_ESP32S3))
        self.assertFalse(M02.Is_ESP32S3_USB(M02.BOARD_ESP32))
        self.assertTrue(M02.Same_ESP32_Option(M02.BOARD_ESP32, M02.BOARD_ESP32))
        self.assertFalse(M02.Same_ESP32_Option(M02.BOARD_ESP32S3, M02.BOARD_ESP32S3_USB))                 # BOARD_ESP32S3 ist der Anfang der USB-Variante: nicht gleich
        self.assertFalse(M02.Same_ESP32_Option(M02.BOARD_ESP32, M02.BOARD_ESP32S3))
        self.assertFalse(M02.Same_ESP32_Option(M02.BOARD_NANO_NEW, M02.BOARD_ESP32))
        self.set_board(M02.BOARD_ESP32S3_USB)
        self.assertEqual(self.M02a.Get_PlatformKey(), "ESP32S3")                                           # beide Varianten: Spalte ESP32S3
        self.assertEqual(self.M30.Get_Current_Platform_String("LDR_Pin"), "1")

    def test_esp32s3_uses_chip_argument_for_esptool(self):
        import inspect
        from headless import headless_esp32_ota as OTA
        self.assertEqual(inspect.signature(OTA.erase_filesystem).parameters["chip"].default, "esp32")      # klassischer ESP32 wie bisher

    def test_s3_option_is_not_the_esp32_option(self):
        from _web.forms import options as WFO
        self.assertNotIn(self.M02.BOARD_ESP32, self.M02.BOARD_ESP32S3)
        self.assertNotIn(self.M02.BOARD_ESP32S3, self.M02.BOARD_ESP32)
        self.assertTrue(self.M02.Is_ESP32S3(self.M02.BOARD_ESP32S3))
        self.assertFalse(self.M02.Is_ESP32S3(self.M02.BOARD_ESP32))

    def test_platform_parameters_come_from_the_s3_column(self):
        self.set_board(self.M02.BOARD_ESP32)
        esp = {n: self.M30.Get_Current_Platform_String(n) for n in PIN_PARAMS}
        self.set_board(self.M02.BOARD_ESP32S3)
        s3 = {n: self.M30.Get_Current_Platform_String(n) for n in PIN_PARAMS}
        self.assertEqual(esp["LDR_Pin"], "35")
        self.assertEqual(s3["LDR_Pin"], "1")
        self.assertNotEqual(esp["LED_Pins"], s3["LED_Pins"])
        self.assertTrue(self.M30.Get_Current_Platform_Bool("UseHardwareHandshake"))      # wie ESP32 (Senderegeln)
        self.assertEqual(self.M30.Get_Current_Platform_Int("MaxLed"), 16384)
        self.assertFalse(self.M30.Get_Current_Platform_Bool("SupportsCAN"))                # CAN-Treiber (ESP32SJA1000) nur fuer den klassischen ESP32
        self.set_board(self.M02.BOARD_ESP32)
        self.assertTrue(self.M30.Get_Current_Platform_Bool("SupportsCAN"))
        self.set_board(self.M02.BOARD_ESP32S3)
        self.assertEqual(self.M30.Get_Current_Platform_String("PIN_ALIAS_LED2"), "39")
        self.assertEqual(self.M30.Get_Current_Platform_String("PIN_ALIAS_SV3_P2"), "18")  # Verweis =PIN_ALIAS_LED0 wird in der Spalte ESP32S3 aufgeloest

    def test_test_pins_are_free_on_the_s3(self):
        self.set_board(self.M02.BOARD_ESP32S3)
        for name in PIN_PARAMS:
            pins = [int(p) for p in self.M30.Get_Current_Platform_String(name).split() if p.isdigit()]
            self.assertTrue(pins, name)
            self.assertFalse(set(pins) & NOT_FREE, (name, sorted(set(pins) & NOT_FREE)))
        for name in ("I_Pins", "O_Pins", "OV_Pins", "Pu_Pins"):
            self.assertIn(" 48 ", self.M30.Get_Current_Platform_String(name), name)              # Onboard-WS2812 an GPIO48 (DevKitC-1 v1.0) darf benutzt werden
            self.assertIn(" 38 ", self.M30.Get_Current_Platform_String(name), name)              # und an GPIO38 (v1.1)
            self.assertEqual({int(p) for p in self.M30.Get_Current_Platform_String(name).split() if p.isdigit()},
                             {1, 2} | set(range(4, 19)) | {21, 38, 39, 40, 41, 42, 47, 48}, name)  # alle Pins der Stiftleisten ausser Strapping, USB, UART0 und Octal-Flash/PSRAM
        analog = [int(p) for p in self.M30.Get_Current_Platform_String("A_Pins").split()]
        self.assertTrue(all(1 <= p <= 10 for p in analog), analog)                       # ADC1


class PlatformIOTests(Base):
    def test_environment_by_build_option(self):
        self.assertEqual(self.M08.PIO_Environment(self.M02.BOARD_ESP32S3), "esp32s3")
        self.assertEqual(self.M08.PIO_Environment(self.M02.BOARD_ESP32S3_USB), "esp32s3usb")                 # Serial am nativen USB
        self.assertEqual(self.M08.PIO_Environment(self.M02.BOARD_ESP32), "esp32")
        self.assertEqual(self.M08.PIO_Environment(self.M02.BOARD_PICO), "pico")
        self.assertEqual(self.M08.PIO_Environment(self.M02.BOARD_NANO_NEW), "nano_new")

    def test_platformio_ini_has_s3_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "LEDs_AutoProg")
            os.makedirs(src)
            self.M08.Write_PIO_Project("esp32s3", src + os.sep)
            ini = open(os.path.join(tmp, "platformio.ini"), encoding="utf-8").read()
        self.assertIn("[env:esp32s3]", ini)
        self.assertIn("extends = env:esp32", ini)
        self.assertIn("Board = esp32-s3-devkitc-1", ini)
        self.assertIn("-DARDUINO_USB_CDC_ON_BOOT=0", ini)                                                # UART-Anschluss
        self.assertIn("[env:esp32s3usb]", ini)
        self.assertIn("extends = env:esp32s3", ini)
        self.assertIn("-DARDUINO_USB_CDC_ON_BOOT=1", ini)                                                # nativer USB-Anschluss
        self.assertIn("[env:esp32]", ini)                                               # der klassische ESP32 bleibt unveraendert
        import configparser
        cfg = configparser.ConfigParser(interpolation=None, strict=False)
        cfg.read_string(ini)
        deps = lambda sec, key="lib_deps": [l.strip() for l in cfg[sec][key].splitlines() if l.strip()]
        self.assertIn("fastled/FastLED@=3.9.13", deps("env"))  # v1.03                                          # alle anderen Umgebungen: wie bisher
        s3 = deps("env:esp32s3")
        self.assertEqual(self.M02.FASTLED_VERSION_ESP32S3, "3.9.13")  # v1.03
        self.assertEqual([d for d in s3 if d.startswith("fastled/FastLED")], ["fastled/FastLED@=3.9.13"])  # v1.03      # genau eine FastLED-Angabe, die aktuelle
        # for needed in ("NmraDcc", "EspSoftwareSerial@^8.1.0"):  # v1.09 (entfallen)
        # for needed in ("NmraDcc@2.0.17", "EspSoftwareSerial@^8.1.0"):  # v1.09  # v1.10 (entfallen)
        for needed in ("NmraDcc@2.0.17", "EspSoftwareSerial@8.2.0"):  # v1.10
            self.assertIn(needed, s3)
        self.assertTrue(any(d.startswith("MobaLedLib=") for d in s3))
        self.assertTrue(any(d.startswith("WiFiManager=") for d in s3) and any(d.startswith("LocoNet2=") for d in s3))
        self.assertNotIn("lib_deps", cfg["env:esp32s3usb"])                                      # esp32s3usb erbt die Liste von esp32s3
        self.assertIn("Board = esp32dev", ini)


class FirmwareSourceTests(unittest.TestCase):
    """Die Firmware (C++) laesst sich hier nicht uebersetzen: Pruefung des Quelltextes. Nicht geprueft: Build und Lauf an der Hardware."""

    @staticmethod
    def read(name):
        with open(os.path.join(ROOT, "LEDs_AutoProg", name), encoding="utf-8") as fh:
            return fh.read()

    def test_platform_esp32s3_in_info_reply(self):
        h = self.read("MLLAdminCommunication.h")
        self.assertIn("CONFIG_IDF_TARGET_ESP32S3", h)
        # self.assertIn('#define MLL_PLATFORM "ESP32S3"', h)  # v1.07 (entfallen)
        # self.assertIn('#define MLL_PLATFORM "ESP32"', h)  # v1.07 (entfallen)
        self.assertIn('#define MLL_PLATFORM "PRO"', h)  # v1.07
        self.assertIn('#define MLL_HW_INFO " hw=ESP32S3"', h)  # v1.07
        self.assertIn('#define MLL_HW_INFO " hw=ESP32"', h)  # v1.07
        self.assertIn('#define MLL_HW_INFO " hw=RP2040"', h)  # v1.07
        # self.assertIn('MllReplyLine(port, "~MLLINFO type=LICHTMASCHINE platform=" MLL_PLATFORM " ver=%s", MLL_FW_VERSION);', h)  # v1.07 (entfallen)
        self.assertIn('MllReplyLine(port, "~MLLINFO type=LICHTMASCHINE platform=" MLL_PLATFORM MLL_HW_INFO " ver=%s", MLL_FW_VERSION);', h)  # v1.07
        self.assertLess(h.index('#include "sdkconfig.h"'), h.index("#if defined(CONFIG_IDF_TARGET_ESP32S3)"))          # erst einbinden, dann abfragen

    def test_replies_are_single_write_with_flush(self):
        h = self.read("MLLAdminCommunication.h")
        helper = h[h.index("static void MllReplyLine"):h.index("static void MllCommunicationError")]
        self.assertEqual(helper.count("port.write("), 1)
        self.assertIn("port.flush();", helper)
        self.assertIn('Buf[n++] = \'\\r\';', helper)
        d = self.read("MLLDynConfig.h")
        body = d[d.index("static void MllCfgProcessLine(Stream &port, char *Line) // v1.03"):]
        self.assertNotIn('port.println(F("~MLLCFG', body)                                          # keine stueckweisen Antworten mehr
        self.assertNotIn('port.print(F("~MLLCFG', body)
        for reply in ('MllReplyLine(port, "~MLLCFG INFO proto=2', 'MllReplyLine(port, "~MLLCFG READY");', 'MllReplyLine(port, "~MLLCFG ACK %lu", (unsigned long)mllRxPos);'):
            self.assertIn(reply, body)
        self.assertNotIn("printf(", body)                                                              # v1.09: die Aufrufer bauen keine Puffer mehr
        self.assertEqual(body.count('MllReplyLine(port, "~MLLCFG OK");'), 2)                         # END und ABORT
        self.assertIn('"~MLLCFG ACK %lu"', body)
        err = h[h.index("static void MllCommunicationError"):h.index("#include \"MLLDynConfig.h\"")]
        self.assertIn('MllReplyLine(port, "~MLLERR %s", (const char *)Reason);', err)
        self.assertNotIn("snprintf", err)
        self.assertIn("static void MllReplyLine(Stream &port, const char *Fmt, ...)", h)              # Format und Varargs wie dprintf

    def test_hwcdc_tx_timeout_for_s3_usb(self):
        ino = self.read("LEDs_AutoProg.ino")
        i = ino.index("Serial.setTxTimeoutMs(1000);")
        guard = ino[ino.rindex("#if", 0, i):i]
        self.assertIn("ARDUINO_USB_CDC_ON_BOOT", guard)                                           # nur mit Serial am USB
        self.assertIn("ARDUINO_USB_MODE", guard)                                                  # und nur beim HWCDC (USB-Serial/JTAG)
        self.assertGreater(i, ino.index("Serial.begin(SERIAL_BAUD);"))                           # nach Serial.begin
        self.assertEqual([l for l in ino.splitlines() if l.strip().startswith("Serial.setTxTimeoutMs")], ["  Serial.setTxTimeoutMs(1000);  // v6.36: auf den Rechner warten statt nach 100 ms Teile der Antwort zu verwerfen"])

    def test_no_serial0_in_sketch(self):
        ino = self.read("LEDs_AutoProg.ino")
        self.assertNotIn("Serial0", ino)                                                                 # kein zweiter Empfangsweg: beim ESP32-S3 gilt genau ein Anschluss
        self.assertNotIn("MLL_ADMIN_ON_UART0", ino)

    def test_reply_helper_defined_before_use(self):
        h = self.read("MLLAdminCommunication.h")
        self.assertLess(h.index("static void MllReplyLine"), h.index("static void MllCommunicationError"))
        self.assertLess(h.index("static void MllCommunicationError"), h.index('#include "MLLDynConfig.h"'))

    def test_wifi_usb_replies_are_single_lines(self):
        w = self.read("ESP32WifiUsb.h")
        for part in ("Serial.print", "Serial.println", "Serial.printf"):
            self.assertNotIn(part, w)                                                                 # v1.01: jede Antwort ein write mit flush
        for reply in ('MllReplyLine(Serial, "!MLLWIFI NET %d %s"', 'MllReplyLine(Serial, "%s", count < 0',
                      'MllReplyLine(Serial, "!MLLWIFI ERROR Eingabe");', 'MllReplyLine(Serial, "!MLLWIFI IP %s"',
                      'MllReplyLine(Serial, "!MLLWIFI ERROR Keine WLAN-Verbindung");'):
            self.assertIn(reply, w)
        self.assertIn('"!MLLWIFI DONE"', w)                                                           # Zeichenfolgen unveraendert

    def test_device_connection_replies_are_single_lines(self):
        d = self.read("ESP32DeviceConnection.h")
        self.assertNotIn(".println(", d)                                                              # v1.01
        self.assertIn('MllReplyLine(mllDeviceClient, "%s", mllDeviceNonce);', d)
        self.assertIn('MllReplyLine(mllDeviceClient, "OK");', d)


class S3SwitchTests(Base):
    """Einstellung 'ESP32-S3 Unterstützung (experimentell)': ohne Haken (Vorgabe) gibt es keine ESP32-S3-Funktionen, die Erkennung verhaelt sich wie vor dem ESP32-S3."""

    def setUp(self):
        import headless.headless_usb_detect as UD
        self.UD = UD
        self.saved = UD.S3_PROVIDER
        self.on = [False]
        UD.S3_PROVIDER = lambda: self.on[0]
        UD.VERIFIED.clear()

    def tearDown(self):
        self.UD.S3_PROVIDER = self.saved
        self.UD.VERIFIED.clear()

    def port(self, device, vid, pid, desc="x"):
        from types import SimpleNamespace
        return SimpleNamespace(device=device, description=desc, manufacturer="", product="", vid=vid, pid=pid, hwid="USB VID:PID=%04X:%04X" % (vid, pid))

    def test_default_without_provider_is_on_for_headless_and_tests(self):
        self.UD.S3_PROVIDER = None
        self.assertTrue(self.UD.s3_enabled())
        self.UD.S3_PROVIDER = lambda: (_ for _ in ()).throw(RuntimeError("boom"))
        self.assertFalse(self.UD.s3_enabled())                                                           # Fehler: sicher aus

    def test_detection_without_the_setting_is_like_before_the_s3(self):
        UD = self.UD
        s3 = self.port("COM24", 0x303A, 0x1001, "Serielles USB-Gerät (COM24)")
        ch343 = self.port("COM25", 0x1A86, 0x55D3, "USB-Enhanced-SERIAL CH343 (COM25)")
        cp = self.port("COM4", 0x10C4, 0xEA60, "Silicon Labs CP210x USB to UART Bridge (COM4)")
        self.on[0] = True
        self.assertEqual(UD.rule_sets_for_port(s3, weak=True), ["ESP32"])
        self.assertEqual(UD.rule_sets_for_port(ch343), ["ESP32"])
        self.assertEqual((UD.chip_for_port(s3), UD.chip_for_port(ch343)), ("ESP32S3_USB", "ESP32S3"))
        self.on[0] = False
        self.assertEqual(UD.rule_sets_for_port(s3, weak=True), ["Uno", "AM328"])                       # nur ein schwacher Treffer, wie bis 6.31
        self.assertEqual(UD.rule_sets_for_port(s3), [])
        # self.assertEqual(UD.rule_sets_for_port(ch343), ["Uno", "AM328"])                                # der CH343 gilt wieder als Nano  # v1.02 (entfallen)
        self.assertEqual(UD.rule_sets_for_port(ch343), [])  # v1.02: der CH343 ist auch ohne die Einstellung kein Nano (headless_usb_detect 1.06)
        self.assertEqual((UD.chip_for_port(s3), UD.chip_for_port(ch343)), ("", ""))                     # keine S3-Chips
        self.assertEqual(UD.rule_sets_for_port(cp), ["ESP32"])                                          # der klassische ESP32 bleibt
        self.assertEqual(UD.chip_for_port(cp), "ESP32")
        # self.assertEqual(UD.platforms_for_port(ch343), ["AM328"])  # v1.02 (entfallen)
        self.assertEqual(UD.platforms_for_port(ch343), [])  # v1.02

    def test_built_in_rules_follow_the_setting_too(self):
        UD = self.UD
        rules = UD.normalize_rules(UD.DEFAULT_RULES)
        ch343 = self.port("COM25", 0x1A86, 0x55D3)
        self.on[0] = False
        # self.assertEqual(UD.rule_sets_for_port(ch343, rules=rules), ["AM328"])  # v1.02 (entfallen)
        self.assertEqual(UD.rule_sets_for_port(ch343, rules=rules), [])  # v1.02: auch die eingebauten Regeln: der CH343 ist kein Nano
        self.on[0] = True
        self.assertEqual(UD.rule_sets_for_port(ch343, rules=rules), ["ESP32"])

    def test_verified_chip_is_ignored_when_off(self):
        UD = self.UD
        ch343 = self.port("COM25", 0x1A86, 0x55D3)
        comports = lambda include_links=False: [ch343]
        self.on[0] = True
        UD.set_verified_chip("COM25", "ESP32")
        self.assertEqual(UD.chip_for_device("COM25", comports=comports), "ESP32")
        self.on[0] = False
        self.assertEqual(UD.chip_for_device("COM25", comports=comports), "")

    def test_build_options_follow_the_setting(self):
        M02 = self.M02
        self.on[0] = True
        self.assertTrue(M02.Is_ESP32S3(M02.BOARD_ESP32S3) and M02.Is_ESP32S3_USB(M02.BOARD_ESP32S3_USB))
        self.set_board(M02.BOARD_ESP32S3)
        self.assertEqual(self.M02a.Get_PlatformKey(), "ESP32S3")
        self.assertEqual(self.M08.PIO_Environment(M02.BOARD_ESP32S3), "esp32s3")
        self.on[0] = False
        self.assertFalse(M02.Is_ESP32S3(M02.BOARD_ESP32S3) or M02.Is_ESP32S3_USB(M02.BOARD_ESP32S3_USB))
        self.set_board(M02.BOARD_ESP32S3)
        self.assertEqual(self.M02a.Get_PlatformKey(), "ESP32")                                           # eine S3-Option gilt wie der klassische ESP32
        self.assertEqual(self.M02a.Get_BoardTyp(), M02.HT_ESP32)
        self.assertEqual(self.M08.PIO_Environment(M02.BOARD_ESP32S3), "esp32")
        self.assertEqual(self.M08.PIO_Environment(M02.BOARD_ESP32S3_USB), "esp32")
        self.assertEqual(self.M08.PIO_Environment(M02.BOARD_ESP32), "esp32")

    def test_upload_resets_an_s3_option_and_never_blocks_when_off(self):
        from types import SimpleNamespace
        import proggen.M07_COM_Port as M07
        M02 = self.M02
        ports = [self.port("COM24", 0x303A, 0x1001), self.port("COM25", 0x1A86, 0x55D3)]
        saved_ports, saved_cell, saved_box = M07.portlist.comports, self.P01.Cells(M02.SH_VARS_ROW, self.M25.COMPort_COL).Value, self.P01.MsgBox
        boxes = []
        self.P01.MsgBox = lambda text, *a, **k: (boxes.append(str(text)), 1)[1]
        M07.portlist.comports = lambda include_links=False: ports
        try:
            self.on[0] = False
            self.set_board(M02.BOARD_ESP32S3)
            self.P01.CellDict[M02.SH_VARS_ROW, self.M25.COMPort_COL] = 24
            self.assertFalse(self.M08.Block_ESP32S3_USB())                                               # keine Sperre ohne die Einstellung
            self.M08.Adapt_ESP32_Chip_To_Port()
            self.assertEqual(str(self.P01.Cells(M02.SH_VARS_ROW, self.M25.BUILDOP_COL).Value), M02.BOARD_ESP32)  # zurueck auf den klassischen ESP32
            self.assertEqual(boxes, [])
            self.on[0] = True
            self.assertTrue(self.M08.Block_ESP32S3_USB())                                                # mit der Einstellung gesperrt
        finally:
            M07.portlist.comports = saved_ports
            self.P01.MsgBox = saved_box
            self.P01.CellDict[M02.SH_VARS_ROW, self.M25.COMPort_COL] = saved_cell

    def test_connect_is_not_blocked_when_off(self):
        from serial.tools import list_ports
        from _web import web_serial as WS
        saved = list_ports.comports
        list_ports.comports = lambda include_links=False: [self.port("COM24", 0x303A, 0x1001), self.port("COM25", 0x1A86, 0x55D3)]
        try:
            self.on[0] = True
            self.assertTrue(WS.SerialMixin._s3_usb_blocked("COM24"))
            self.on[0] = False
            self.assertFalse(WS.SerialMixin._s3_usb_blocked("COM24"))
            self.assertEqual(WS.SerialMixin._s3_cable_hint("COM25"), "")
        finally:
            list_ports.comports = saved

    def test_setting_in_the_special_settings(self):
        from types import SimpleNamespace
        from _web import web_tabs as WT
        d, after = WT.PARAM_ADDITIONS["ESP32S3Support"]
        self.assertEqual(d["Input Text"], "ESP32-S3 Unterstützung (experimentell)")
        self.assertEqual(d["Type"], "Checkbutton")
        self.assertEqual(d["Default"], "")                                                               # Vorgabe: aus
        self.assertEqual(WT.ESP32S3_PARAM, "ESP32S3Support")
        for stored, want in ((None, False), ("", False), ("False", False), ("0", False), (False, False), ("True", True), ("1", True), (True, True), ("ja", True)):
            ctrl = SimpleNamespace(getConfigData=lambda name, v=stored: v)
            self.assertEqual(WT.is_esp32s3_support(ctrl), want, stored)
        def boom(name):
            raise RuntimeError("x")
        self.assertFalse(WT.is_esp32s3_support(SimpleNamespace(getConfigData=boom)))
        import csv as _csv
        # with open(os.path.join(ROOT, "csv", "Web_Languages.csv"), encoding="utf-8-sig", newline="") as fh:  # v1.08 (entfallen)
            # rows = {r[0]: r for r in _csv.reader(fh, delimiter=";") if r}  # v1.08 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.08
        rows = {r[0]: r for r in catalog_rows()}  # v1.08
        for key in (d["Input Text"], d["Hint"]):
            self.assertEqual(len(rows[key]), 7, key[:40])
            self.assertTrue(all(c.strip() for c in rows[key]))

    def test_platformio_ini_without_the_setting_has_nothing_of_the_s3(self):
        import tempfile
        out = {}
        for state in (False, True):
            self.on[0] = state
            with tempfile.TemporaryDirectory() as tmp:
                src = os.path.join(tmp, "LEDs_AutoProg")
                os.makedirs(src)
                self.M08.Write_PIO_Project("esp32", src + os.sep)
                with open(os.path.join(tmp, "platformio.ini"), encoding="utf-8") as fh:
                    out[state] = fh.read()
        off = out[False]
        for word in ("esp32s3", "esp32-s3", "3.10.10", "CDC_ON_BOOT"):
            self.assertNotIn(word, off, word)
        for kept in ("[env:esp32]", "[env:pico]", "[env:nano_new]", "fastled/FastLED@=3.9.13"):  # v1.03
            self.assertIn(kept, off, kept)
        self.assertIn("[env:esp32s3]", out[True])                                                       # mit der Einstellung: wie vorher

    def test_provider_is_wired_in_webmobaledlib(self):
        src = open(os.path.join(ROOT, "webmobaledlib.py"), encoding="utf-8").read()
        i = src.index("_UDs.S3_PROVIDER = lambda: _wts.is_esp32s3_support(ctrl)")
        self.assertIn("web_tabs as _wts", src[i - 300:i])


class ParentPlatformTests(Base):
    """Zeile Parent in Platform_Parameters.csv: eine leere Zelle gilt als der Wert der Eltern-Plattform, nur abweichende Werte stehen in der Spalte."""

    def csv_rows(self):
        import csv
        with open(os.path.join(ROOT, "csv", "Platform_Parameters.csv"), encoding="utf-8-sig", newline="") as fh:
            rows = [r for r in csv.reader(fh, delimiter=";") if r and r[0]]
        header = next(r for r in rows if r[0] == "Settings Name")
        return header, {r[0]: r for r in rows if r[0] != "Settings Name"}

    def test_s3_has_esp32_as_parent_and_only_the_differences(self):
        header, rows = self.csv_rows()
        col, esp = header.index("ESP32S3"), header.index("ESP32")
        self.assertEqual(rows["Parent"][col], "ESP32")
        self.assertEqual(rows["Parent"][esp].strip(), "")
        self.assertEqual(rows["Parent"][header.index("PICO")].strip(), "")
        for name, rec in rows.items():                                                                    # nichts steht doppelt in der Spalte
            if name != "Parent" and len(rec) > col and rec[col].strip():
                self.assertNotEqual(rec[col].strip(), rec[esp].strip(), name)
        for name in ("MaxLed", "UseHardwareHandshake", "SupportsDCC", "PIN_ALIAS_BUTTONS_K", "TxRepeat", "SerialBaudrate"):
            if name in rows:                                                                              # TxRepeat usw. nur, wenn die Zeile schon da ist
                self.assertEqual(rows[name][col].strip(), "", name)                                       # gleich wie ESP32: leer
        for name in ("LED_Pins", "SupportsCAN", "PIN_ALIAS_LED0"):
            self.assertNotEqual(rows[name][col].strip(), "", name)                                        # anders als ESP32: eigener Wert

    def test_empty_cells_use_the_parent_value(self):
        for name in ("MaxLed", "MaxInput", "UseHardwareHandshake", "SupportsDCC", "TxRepeat", "ConnectMaxTries"):
            self.assertEqual(self.M30.Csv_Platform_Value("ESP32S3", name), self.M30.Csv_Platform_Value("ESP32", name), name)
        self.assertEqual(self.M30.Csv_Platform_Value("ESP32S3", "MaxLed").strip(), "16384")
        self.assertNotEqual(self.M30.Csv_Platform_Value("ESP32S3", "LED_Pins"), self.M30.Csv_Platform_Value("ESP32", "LED_Pins"))
        self.assertEqual(self.M30.Csv_Platform_Value("ESP32S3", "SupportsCAN").strip(), "false")
        self.assertIsNone(self.M30.Csv_Platform_Value("ESP32S3", "GibtEsNicht"))
        self.assertIsNone(self.M30.Csv_Platform_Value("GibtEsNicht", "MaxLed"))
        self.assertEqual(self.M30.Csv_Platform_Value("AM328", "SupportsDCC").strip(), "true")             # Plattformen ohne Parent: unveraendert

    def test_reference_is_resolved_for_the_asked_platform(self):
        # PIN_ALIAS_BUTTONS_K ist in ESP32S3 leer, in ESP32 =PIN_ALIAS_BUTTONS: gilt der Wert der ESP32S3 (4), nicht der des ESP32 (34)
        self.assertEqual(self.M30.Get_Platform_String("ESP32S3", "PIN_ALIAS_BUTTONS_K"), "4")
        self.assertEqual(self.M30.Get_Platform_String("ESP32", "PIN_ALIAS_BUTTONS_K"), "34")
        self.assertEqual(self.M30.Get_Platform_String("ESP32S3", "PIN_ALIAS_KEY80_P9"), "4")
        self.assertEqual(self.M30.Get_Platform_String("ESP32S3", "PIN_ALIAS_LDR"), "1")
        self.assertEqual(self.M30.Get_Platform_String("ESP32", "PIN_ALIAS_LDR"), "35")
        self.assertEqual(self.M30.Get_Platform_String("ESP32S3", "PIN_ALIAS_LED8"), "17")               # LED8 ist gleich: kommt vom Parent
        self.assertEqual(self.M30.Get_Platform_Int("ESP32S3", "MaxLed"), 16384)
        self.assertTrue(self.M30.Get_Platform_Bool("ESP32S3", "UseHardwareHandshake"))
        self.assertFalse(self.M30.Get_Platform_Bool("ESP32S3", "SupportsCAN"))

    def test_same_values_as_with_a_full_column(self):
        header, rows = self.csv_rows()
        col, esp = header.index("ESP32S3"), header.index("ESP32")
        for name, rec in rows.items():
            if name == "Parent" or len(rec) <= esp:
                continue
            own = rec[col].strip() if len(rec) > col else ""
            want = own or rec[esp].strip()
            if want.startswith("="):                                                                        # Verweise: in der gefragten Plattform aufloesen
                continue
            self.assertEqual(self.M30.Csv_Platform_Value("ESP32S3", name).strip(), self.M30.Expand_Pin_Ranges(name, want).strip(), name)

    def test_chain_loop_and_empty_parent(self):
        M30 = self.M30
        M30.Csv_Platform_Value("ESP32S3", "MaxLed")                                                        # Tabelle laden
        saved = dict(M30._Csv_Platform_Rows)
        try:
            M30._Csv_Platform_Rows["header"] = ["Settings Name", "Comment", "A", "B", "C"]
            M30._Csv_Platform_Rows["rows"] = {"Parent": ["Parent", "", "", "A", "B"], "X": ["X", "", "wert", "", ""], "Y": ["Y", "", "", "", ""]}
            self.assertEqual(M30.Csv_Platform_Value("C", "X"), "wert")                                     # zwei Stufen: C -> B -> A
            self.assertEqual(M30.Csv_Platform_Value("B", "X"), "wert")
            self.assertEqual(M30.Csv_Platform_Value("C", "Y"), "")                                          # nirgends ein Wert: leer
            M30._Csv_Platform_Rows["rows"]["Parent"] = ["Parent", "", "C", "A", "B"]                         # Schleife A -> C -> B -> A
            self.assertEqual(M30.Csv_Platform_Value("A", "Y"), "")                                          # endet, haengt nicht
            self.assertEqual(M30.Csv_Platform_Value("B", "X"), "wert")
            del M30._Csv_Platform_Rows["rows"]["Parent"]                                                    # ohne Zeile Parent: wie bisher
            self.assertEqual(M30.Csv_Platform_Value("C", "X"), "")
        finally:
            M30._Csv_Platform_Rows.clear()
            M30._Csv_Platform_Rows.update(saved)


class PinRangeTests(Base):
    """Pin-Listen in Platform_Parameters.csv duerfen Bereiche x-y enthalten: ' 1-3 7 ' ergibt ' 1 2 3 7 '."""

    def test_expand(self):
        E = self.M30.Expand_Pin_Ranges
        self.assertEqual(E("A_Pins", " 1-3 7 10-12 "), " 1 2 3 7 10 11 12 ")
        self.assertEqual(E("I_Pins", "1-10 14 18 22-23"), "1 2 3 4 5 6 7 8 9 10 14 18 22 23")           # ohne Leerzeichen am Rand: wie eingegeben
        self.assertEqual(E("OV_Pins", " 4-5 V "), " 4 5 V ")                                             # V bleibt
        self.assertEqual(E("I_Pins", " A0 A1 2-3 "), " A0 A1 2 3 ")                                       # Namen bleiben
        self.assertEqual(E("LED_Pins", "5-3"), "5 4 3")                                                   # abwaerts
        self.assertEqual(E("LED_Pins", " 7-7 "), " 7 ")                                                   # ein Pin
        self.assertEqual(E("A_Pins", " 1 2 3 "), " 1 2 3 ")                                               # ohne Bereich unveraendert
        self.assertEqual(E("A_Pins", ""), "")
        self.assertEqual(E("Comment", "1-3"), "1-3")                                                      # nur Parameter *_Pins
        self.assertEqual(E("A_Pins", " 1-3-5 x-y "), " 1-3-5 x-y ")                                       # kein gueltiger Bereich: unveraendert

    def test_s3_lists_use_ranges_and_give_the_same_pins(self):
        with open(os.path.join(ROOT, "csv", "Platform_Parameters.csv"), encoding="utf-8-sig", newline="") as fh:
            import csv as _csv
            rows = {r[0]: r for r in _csv.reader(fh, delimiter=";") if r}
        col = next(r for r in rows.values() if r[0] == "Settings Name").index("ESP32S3")
        for name in ("A_Pins", "I_Pins", "O_Pins", "OV_Pins", "Pu_Pins"):
            self.assertIn("-", rows[name][col], name)                                                     # in der Datei als Bereich
        self.assertEqual(self.M30.Csv_Platform_Value("ESP32S3", "A_Pins"), " 1 2 4 5 6 7 8 9 10 ")
        self.assertEqual(self.M30.Get_Platform_String("ESP32S3", "OV_Pins"), " 1 2 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 21 38 39 40 41 42 47 48 V ")
        self.assertEqual(self.M30.Get_Platform_String("ESP32S3", "SPI_Pins"), " 10 13 11 ")
        self.assertEqual(self.M30.Get_Platform_String("ESP32", "I_Pins"), self.M30.Get_Platform_String("ESP32", "I_Pins"))


class EsptoolChipCheckTests(unittest.TestCase):
    """Chip eines Anschlusses mit esptool (chip_id): Auswertung der Ausgabe, Aufruf und Vorrang vor der USB-Kennung."""

    def setUp(self):
        import headless.headless_usb_detect as UD
        self.UD = UD
        UD.VERIFIED.clear()

    def tearDown(self):
        self.UD.VERIFIED.clear()

    def test_chip_from_esptool_output(self):
        from headless import headless_esp32_ota as OTA
        f = OTA.chip_from_esptool_output
        self.assertEqual(f("esptool.py v4.5.1\nSerial port COM24\nConnecting...\nChip is ESP32-S3 (revision v0.2)\nFeatures: WiFi, BLE\nCrystal is 40MHz\n"), "ESP32S3")
        self.assertEqual(f("Detecting chip type... ESP32-S3\n"), "ESP32S3")
        for name in ("ESP32-D0WDQ6 (revision v1.0)", "ESP32-D0WD-V3 (revision v3.0)", "ESP32-PICO-D4 (revision v1.1)", "ESP32-U4WDH (revision v3.0)", "ESP32 (revision v1.0)"):
            self.assertEqual(f("Chip is " + name), "ESP32", name)                                     # klassischer ESP32 in allen Bauformen
        for text in ("Chip is ESP32-C3 (QFN32) (revision v0.4)", "Chip is ESP32-S2", "Chip is ESP32-C6", "A fatal error occurred: Failed to connect to ESP32: No serial data received.", "", None):
            self.assertEqual(f(text), "", text)

    def test_detect_chip_runs_esptool_chip_id(self):
        from types import SimpleNamespace
        from headless import headless_esp32_ota as OTA
        calls = []
        saved_run, saved_tools = OTA.subprocess.run, OTA._esptool_tools
        OTA._esptool_tools = lambda pio=None: (None, ["python", "esptool.py"])
        OTA.subprocess.run = lambda cmd, **kw: (calls.append((cmd, kw)), SimpleNamespace(stdout="Chip is ESP32-S3 (revision v0.2)\n", stderr=""))[1]
        try:
            self.assertEqual(OTA.detect_chip("com25", lambda t: None), "ESP32S3")
            cmd, kw = calls[0]
            self.assertEqual(cmd[-1], "chip_id")
            self.assertEqual(cmd[cmd.index("--port") + 1], "COM25")
            self.assertEqual(cmd[cmd.index("--chip") + 1], "auto")                                       # esptool bestimmt den Chip selbst
            self.assertIn("--connect-attempts", cmd)
            self.assertLessEqual(kw["timeout"], 30)
            self.assertEqual(OTA.detect_chip("kein Anschluss", lambda t: None), "")                       # ungueltiger Name: esptool wird nicht gestartet
            self.assertEqual(len(calls), 1)
            OTA.subprocess.run = lambda cmd, **kw: SimpleNamespace(stdout="", stderr="A fatal error occurred: Could not open COM25, the port doesn't exist")
            reports = []
            self.assertEqual(OTA.detect_chip("COM25", reports.append), "")                                # Fehler: nichts bestaetigt, der Text geht ins Protokoll
            self.assertTrue(reports and "port doesn't exist" in reports[0])
            def boom(cmd, **kw):
                raise OTA.subprocess.TimeoutExpired(cmd, 25)
            OTA.subprocess.run = boom
            self.assertEqual(OTA.detect_chip("COM25", lambda t: None), "")                                # Zeitueberschreitung
        finally:
            OTA.subprocess.run, OTA._esptool_tools = saved_run, saved_tools

    def test_verified_chip_wins_over_usb_id_except_native_usb(self):
        from types import SimpleNamespace
        UD = self.UD
        ports = [SimpleNamespace(device=d, description="x", manufacturer="", product="", vid=v, pid=p, hwid="USB VID:PID=%04X:%04X" % (v, p)) for d, v, p in
                 (("COM25", 0x1A86, 0x55D3), ("COM24", 0x303A, 0x1001), ("COM4", 0x10C4, 0xEA60))]
        comports = lambda include_links=False: ports
        self.assertEqual(UD.chip_for_device("COM25", comports=comports), "ESP32S3")                      # nur die USB-Kennung (CH343)
        UD.set_verified_chip("com25", "ESP32")                                                           # esptool: ein klassischer ESP32 hinter der CH343
        self.assertEqual(UD.chip_for_device("COM25", comports=comports), "ESP32")
        UD.set_verified_chip("COM24", "ESP32S3")
        self.assertEqual(UD.chip_for_device("COM24", comports=comports), "ESP32S3_USB")                  # der native USB-Stecker bleibt gesperrt
        UD.set_verified_chip("COM4", "ESP32S3")
        self.assertEqual(UD.chip_for_device("COM4", comports=comports), "ESP32S3")                       # S3 hinter einer CP210x-Bruecke
        UD.set_verified_chip("COM25", "")                                                                # leer loescht den Eintrag
        self.assertEqual(UD.chip_for_device("COM25", comports=comports), "ESP32S3")


class OtherUsbConnectorHintTests(unittest.TestCase):
    """Keine Antwort beim Verbinden an einem ESP32-S3: der Hinweis nennt den anderen USB-Stecker des Boards (web_serial _s3_cable_hint)."""

    def hint(self, port, ports):
        from types import SimpleNamespace
        from serial.tools import list_ports
        from _web import web_serial as WS
        from _web import web_i18n as I
        saved = list_ports.comports
        list_ports.comports = lambda include_links=False: [SimpleNamespace(device=d, description="x", manufacturer="", product="", vid=v, pid=p, hwid="USB VID:PID=%04X:%04X" % (v, p)) for d, v, p in ports]
        try:
            with I.use_language(0):
                return WS.SerialMixin._s3_cable_hint(port)
        finally:
            list_ports.comports = saved

    PORTS = [("COM4", 0x10C4, 0xEA60), ("COM24", 0x303A, 0x1001), ("COM25", 0x1A86, 0x55D3), ("COM3", 0x1A86, 0x7523)]

    def test_uart_connector_points_to_reupload(self):
        text = self.hint("COM25", self.PORTS)
        self.assertIn("anderen USB-Stecker", text)
        self.assertIn("neu hochladen", text)

    def test_usb_connector_has_no_hint_it_is_blocked(self):
        from _web import web_serial as WS
        self.assertEqual(self.hint("COM24", self.PORTS), "")
        from serial.tools import list_ports
        from types import SimpleNamespace
        saved = list_ports.comports
        list_ports.comports = lambda include_links=False: [SimpleNamespace(device=d, description="x", manufacturer="", product="", vid=v, pid=p, hwid="USB VID:PID=%04X:%04X" % (v, p)) for d, v, p in self.PORTS]
        try:
            self.assertTrue(WS.SerialMixin._s3_usb_blocked("COM24"))
            for port in ("COM25", "COM4", "COM3", "COM99"):
                self.assertFalse(WS.SerialMixin._s3_usb_blocked(port), port)
        finally:
            list_ports.comports = saved

    def test_other_devices_get_no_hint(self):
        for port in ("COM4", "COM3", "COM99"):                                    # ESP32 (CP210x), Nano (CH340), Anschluss nicht vorhanden
            self.assertEqual(self.hint(port, self.PORTS), "", port)

    def test_texts_in_languages_csv(self):
        # with open(os.path.join(ROOT, "csv", "Web_Languages.csv"), encoding="utf-8-sig", newline="") as fh:  # v1.08 (entfallen)
            # import csv  # v1.08 (entfallen)
            # rows = {r[0]: r for r in csv.reader(fh, delimiter=";") if r}  # v1.08 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.08
        rows = {r[0]: r for r in catalog_rows()}  # v1.08
        for key in ("Der ESP32-S3 ist über den USB-Stecker (#1#) verbunden. Am USB-Stecker gehen Daten verloren, Hochladen und Verbinden sind dort gesperrt. Bitte den anderen USB-Stecker des Boards verwenden und den Port neu wählen.",
                    "ESP32-S3: USB-Stecker",
                    "ESP32-S3 (gesperrt)",
                    "Bitte den anderen USB-Stecker des Boards verwenden.",
                    "Der ESP32-S3 antwortet nicht. Auf dem Board läuft vielleicht noch eine Firmware für den anderen USB-Stecker. Bitte die Firmware über diesen Stecker neu hochladen."):
            self.assertEqual(len(rows[key]), 7)
            self.assertTrue(all(c.strip() for c in rows[key]))


class AdaptAtUploadTests(Base):
    def run_adapt(self, buildopt, port_cell, ports):
        from types import SimpleNamespace
        import proggen.M07_COM_Port as M07
        saved_ports, saved_cell = M07.portlist.comports, self.P01.Cells(self.M02.SH_VARS_ROW, self.M25.COMPort_COL).Value
        saved_box = self.P01.MsgBox
        self.boxes = []
        self.P01.MsgBox = lambda text, *a, **k: (self.boxes.append(str(text)), 1)[1]                     # keine echte Meldung im Test
        M07.portlist.comports = lambda include_links=False: [SimpleNamespace(device=d, description="x", manufacturer="", product="", vid=v, pid=p, hwid="USB VID:PID=%04X:%04X" % (v, p)) for d, v, p in ports]
        try:
            self.set_board(buildopt)
            self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = port_cell
            changed = self.M08.Adapt_ESP32_Chip_To_Port()
            return changed, str(self.P01.Cells(self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL).Value)
        finally:
            M07.portlist.comports = saved_ports
            self.P01.MsgBox = saved_box
            self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = saved_cell

    PORTS = [("COM4", 0x10C4, 0xEA60), ("COM24", 0x303A, 0x1001), ("COM25", 0x1A86, 0x55D3), ("COM3", 0x1A86, 0x7523)]

    def test_usb_port_selects_usb_variant(self):
        M02 = self.M02
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32, 24, self.PORTS), (True, M02.BOARD_ESP32S3_USB))      # Zahl im Blatt wie bei der Port-Auswahl
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32S3_USB, 24, self.PORTS), (False, M02.BOARD_ESP32S3_USB))   # schon richtig
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32S3, "*24", self.PORTS), (True, M02.BOARD_ESP32S3_USB))   # '*' = belegt

    def run_block(self, buildopt, port_cell, ports):
        from types import SimpleNamespace
        import proggen.M07_COM_Port as M07
        saved_ports, saved_cell, saved_box = M07.portlist.comports, self.P01.Cells(self.M02.SH_VARS_ROW, self.M25.COMPort_COL).Value, self.P01.MsgBox
        self.boxes = []
        self.P01.MsgBox = lambda text, *a, **k: (self.boxes.append(str(text)), 1)[1]
        M07.portlist.comports = lambda include_links=False: [SimpleNamespace(device=d, description="x", manufacturer="", product="", vid=v, pid=p, hwid="USB VID:PID=%04X:%04X" % (v, p)) for d, v, p in ports]
        try:
            self.set_board(buildopt)
            self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = port_cell
            return self.M08.Block_ESP32S3_USB()
        finally:
            M07.portlist.comports = saved_ports
            self.P01.MsgBox = saved_box
            self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = saved_cell

    def test_usb_connector_blocks_upload_every_time(self):
        M02 = self.M02
        for _ in range(2):                                                                               # nicht nur einmal je Programmlauf
            self.assertTrue(self.run_block(M02.BOARD_ESP32, 24, self.PORTS))
            self.assertEqual(len(self.boxes), 1)                                                         # jedes Mal eine Meldung
        self.assertIn("COM24", self.boxes[0])
        self.assertIn("gesperrt", self.boxes[0])
        self.assertIn("anderen USB-Stecker", self.boxes[0])
        self.assertIn("anderen USB-Stecker", self.boxes[0])
        self.assertTrue(self.run_block(M02.BOARD_ESP32S3_USB, "*24", self.PORTS))                        # '*' = belegt

    def test_uart_connector_and_other_boards_are_not_blocked(self):
        M02 = self.M02
        for buildopt, cell in ((M02.BOARD_ESP32, 25), (M02.BOARD_ESP32S3, 25), (M02.BOARD_ESP32, 4), (M02.BOARD_ESP32S3, 3), (M02.BOARD_PICO, 24), (M02.BOARD_NANO_NEW, 24), (M02.BOARD_ESP32, "IP:192.168.0.5"), (M02.BOARD_ESP32, 99)):
            self.assertFalse(self.run_block(buildopt, cell, self.PORTS), (buildopt, cell))
            self.assertEqual(self.boxes, [], (buildopt, cell))

    def test_m06_checks_the_block_before_the_header(self):
        src = open(os.path.join(ROOT, "proggen", "M06_Write_Header.py"), encoding="utf-8").read()
        i = src.index("if M08.Block_ESP32S3_USB():")
        self.assertIn("return False", src[i:i + 300])
        self.assertLess(i, src.index("M08.Adapt_ESP32_Chip_To_Port()"))                                  # erst sperren, dann die Build-Optionen anpassen
        self.assertLess(i, src.index("MaxLed = M30.Get_Current_Platform_Int('MaxLed')"))

    def test_uart_bridge_selects_uart_variant(self):
        M02 = self.M02
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32S3_USB, 25, self.PORTS), (True, M02.BOARD_ESP32S3))
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32, 25, self.PORTS), (True, M02.BOARD_ESP32S3))

    def test_cp210x_selects_classic_esp32(self):
        M02 = self.M02
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32S3, 4, self.PORTS), (True, M02.BOARD_ESP32))
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32, 4, self.PORTS), (False, M02.BOARD_ESP32))

    def test_unknown_chip_wlan_and_other_boards_stay(self):
        M02 = self.M02
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32S3_USB, 3, self.PORTS), (False, M02.BOARD_ESP32S3_USB))   # CH340: Chip unbekannt
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32S3_USB, "IP:192.168.0.5", self.PORTS), (False, M02.BOARD_ESP32S3_USB))
        self.assertEqual(self.run_adapt(M02.BOARD_ESP32S3_USB, 99, self.PORTS), (False, M02.BOARD_ESP32S3_USB))  # Anschluss nicht vorhanden
        self.assertEqual(self.run_adapt(M02.BOARD_PICO, 24, self.PORTS), (False, M02.BOARD_PICO))              # kein ESP32 im Blatt
        self.assertEqual(self.run_adapt(M02.BOARD_NANO_NEW, 24, self.PORTS), (False, M02.BOARD_NANO_NEW))


class DeviceAndDetectionTests(Base):
    def test_no_extra_device_the_s3_is_a_pro(self):
        from _web.forms import options as WFO
        keys = [k for _g, items in WFO.device_groups() for k, _n, _m in items]
        self.assertNotIn("ProS3", keys)                                                  # der Anwender waehlt nur LichtMaschine Pro
        self.assertEqual(sorted(WFO.BOARD_MAIN_TYPE), ["esp32", "nano", "pico", "uno"])

    def test_usb_303a_is_a_pro_with_chip_s3(self):
        import headless.headless_usb_detect as UD
        s3 = port("COM24", 0x303A, "Serielles USB-Gerät (COM24)", 0x1001)
        self.assertEqual(UD.rule_sets_for_port(s3, weak=True), ["ESP32"])
        self.assertEqual(UD.devices_for_port(s3, weak=True), ["Pro"])
        self.assertEqual(UD.platforms_for_port(s3, weak=True), ["ESP32"])
        self.assertEqual(UD.chip_for_port(s3), "ESP32S3_USB")
        esp = port("COM4", 0x10C4, "Silicon Labs CP210x USB to UART Bridge (COM4)", 0xEA60)
        self.assertEqual((UD.devices_for_port(esp), UD.chip_for_port(esp)), (["Pro"], "ESP32"))
        ch340 = port("COM3", 0x1A86, "USB-SERIAL CH340 (COM3)", 0x7523)
        self.assertNotIn("Pro", UD.devices_for_port(ch340, weak=True))
        self.assertEqual(UD.chip_for_port(ch340), "")                                     # USB-UART-Bruecke: Chip unbekannt, Einstellung bleibt


if __name__ == "__main__":
    unittest.main(verbosity=2)
