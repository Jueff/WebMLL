# Datei-Version: 1.14 (2026-12-28) - test_hardware_type.py
# ----------------------------------------------------------------------------------------------
# Name:           test_hardware_type.py
# Path:           test_hardware_type.py
# Version:        1.14
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.14  2026-12-28  Issue 290: CH340, CH341 und FTDI als möglicher ESP32 (Zusammenführung mit main). Zeilen mit '# v1.14'
#   1.13  2026-12-25  eine antwortende LichtMaschine steht als LichtMaschine in der Liste, gleich welche Hardware (select_com_port 1.67). Zeilen mit '# v1.13'
#   1.12  2026-12-25  Die Chip-Prüfung fragt zuerst die Firmware (web_serial 1.50): in den Tests zu esptool ohne Antwort. Zeilen mit '# v1.12'
#   1.11  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.10  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.09  2026-12-23  test_device_groups_from_json: die Gruppe einer LichtMaschine ist die Gruppe ihrer Plattform (platforms.group, Uno gehoert zu AM328; web_form_options 1.101). Zeilen mit '# v1.09'
#   1.08  2026-12-21  Geräteauswahl (web_form_comport 1.63): Regel b: Geräte anderer Hardware stehen mit 'Unbekannte Ports anzeigen' in ihrer Gruppe (wählbar mit allowDeviceKeyChange), die Gruppe des Blatts zuerst. Zeilen mit '# v1.08'
#   1.07  2026-12-21  Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp: die Ordner werden beim Beenden und beim nächsten Start gelöscht (Zeilen mit # v1.07)
#   1.06  2026-12-17  test_no_chip_check_when_the_s3_setting_is_off: der CH343 erscheint beim Blatt Nano nicht mehr (headless_usb_detect 1.06, Pull Request 206). Zeilen mit '# v1.06'
#   1.05  2026-12-16  Geräteauswahl: mit 'Unbekannte Ports anzeigen' erscheinen auch die Geräte anderer Typen (web_form_comport 1.60); die Erwartung in test_unknown_ports_with_checkbox ist angepasst. Zeilen mit '# v1.05'
#   1.04  2026-12-14  LichtMaschine Pro mit ESP32-S3: die Geraeteauswahl stellt bei OK die Build-Optionen nach dem Chip des Anschlusses ein (web_form_comport 1.58), der Anwender waehlt nur LichtMaschine Pro. Zeilen mit '# v1.04'
#   1.03  2026-12-14  test_summary_has_devices_and_no_variants: Zusammenfassung auf Deutsch (use_language(0)), sonst haengt das Ergebnis von der eingestellten Sprache ab (Issue 168). Zeilen mit '# v1.03'
#   1.02  2026-12-14  Wechsel des Haupttyps: die Geraeteauswahl erscheint ohne Rueckfrage (web_form_options 1.96). Zeilen mit '# v1.02'; Texte der Rueckfrage aus der Pruefung der Uebersetzungen entfernt
#   1.01  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.00  2026-11-27  Neu: Haupttyp der Lichtmaschine in den Hardware Optionen (web_form_options 1.80) und Geraeteauswahl nur mit Geraeten des eingestellten Typs (web_form_comport 1.52)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_hardware_type.py

Benutzt die echte Arbeitsmappe (HeadlessAppController, wie test_pico_device_dialog.py) und die echten Formulare F00.Select_COM_Port_UserForm und F00.UserForm_Options.
Ersetzt werden nur die Anschlussliste des Rechners, die Ident-Befehle, die Abfragen ueber die Anschluesse und die Rueckfrage (MsgBox). Es wird kein Anschluss geoeffnet.
Nicht geprueft: Oberflaeche (NiceGUI, Auswahlfeld), echte Hardware."""
import os
import sys
import json
import tempfile
import unittest
import unittest.mock  # v1.12
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir  # v1.07
#os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")  # v1.07 (entfallen)
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")  # v1.07
sys.path.insert(0, ROOT)
os.chdir(ROOT)


def port(device, vid, desc, pid=0x0001, serial=""):
    return SimpleNamespace(device=device, description=desc, hwid="USB VID:PID=%04X:%04X" % (vid, pid), vid=vid, pid=pid, serial_number=serial)


PORTS = [port("COM3", 0x1A86, "USB-SERIAL CH340 (COM3)", 0x7523),                 # Nano oder Uno (CH340)
         port("COM4", 0x10C4, "Silicon Labs CP210x USB to UART Bridge (COM4)", 0xEA60),  # ESP32
         port("COM5", 0x2E8A, "USB Serial Device (COM5)", 0x000A, "E661"),         # Pico
         port("COM6", 0x2E8A, "USB Serial Device (COM6)", 0x000A, "E662"),         # Pico, im Test als Servo-Modul erkannt
         port("COM7", 0x2341, "Arduino Uno (COM7)", 0x0043),                        # Uno mit 16U2 (gilt auch als Nano-artig)
         port("COM8", 0x1234, "Mystery Device (COM8)", 0x0001)]                    # keinem Typ zuzuordnen


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.F00_mainbuttons as F00
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        import ExcelAPI.XLA_Application as P01
        cls.F00, cls.M02, cls.M25, cls.M07, cls.M07New, cls.P01 = F00, M02, M25, M07, M07New, P01
        M25.Make_sure_that_Col_Variables_match()

    def set_buildopt(self, text):
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL] = text

    def buildopt(self):
        return str(self.P01.Cells(self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL).Value or "")


class DeviceListTests(Base):
    def setUp(self):
        self.saved_buildopt = self.buildopt()
        self.form = self.F00.Select_COM_Port_UserForm
        self.original = self.M07.portlist.comports
        self.M07.portlist.comports = lambda include_links=False: list(PORTS)
        self.saved = (self.M07New.Ident_Send_Keepalive, self.M07New._Ident_Post)
        self.M07New.Ident_Send_Keepalive = lambda *a, **k: None
        self.M07New._Ident_Post = lambda *a, **k: None
        self.form._info_refresh = lambda *a, **k: None                        # keine Abfrage ueber die Anschluesse
        self.form._info, self.form._boot, self.form._boot_busy = {}, {}, set()
        self.form._rows, self.form._sel_dev, self.form._prev_devs, self.form._old_comport = [], None, None, None
        self.form._stored_port = ""
        self.form._show_unknown = False
        self.form._fw_platform, self.form._sel_user = "", False
        self.form._fw_mode = False

    def tearDown(self):
        self.M07.portlist.comports = self.original
        self.M07New.Ident_Send_Keepalive, self.M07New._Ident_Post = self.saved
        self.M07.SERVO_PORTS.pop("COM6", None)
        del self.form._info_refresh
        self.set_buildopt(self.saved_buildopt)

    def devs(self):
        self.form._compute_new()
        return [(r["typ"], r["dev"]) for r in self.form._rows]

    def test_classic_shows_only_nano_like_ports(self):
        self.set_buildopt(self.M02.BOARD_NANO_NEW)
        self.assertEqual(self.devs(), [("Classic", "COM3"), ("Classic", "COM7")])   # kein ESP32, kein Pico, keine andere Gruppe

    def test_s3_port_is_a_pro_and_sets_the_chip(self):  # v1.04
        s3 = port("COM24", 0x303A, "Serielles USB-Gerät (COM24)", 0x1001)  # v1.04: ESP32-S3 am nativen USB
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [s3]  # v1.04
        self.set_buildopt(self.M02.BOARD_ESP32)  # v1.04
        self.assertEqual(self.devs(), [("Pro", "COM3"), ("Pro", "COM4"), ("Pro", "COM24")])  # v1.14: COM3 (CH340) möglich  # v1.04: beides ist eine LichtMaschine Pro
        self.form._sel_dev = "COM4"  # v1.04
        self.assertFalse(self.form._apply_esp32_chip())  # v1.04: klassischer ESP32 auf klassischem ESP32: nichts zu tun
        self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32)  # v1.04
        self.form._sel_dev = "COM24"  # v1.04
        self.assertTrue(self.form._apply_esp32_chip())  # v1.04
        self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32S3_USB)  # v1.04: nativer USB-Anschluss: Serial ueber USB
        self.assertEqual(self.devs(), [("Pro", "COM3"), ("Pro", "COM4"), ("Pro", "COM24")])  # v1.14  # v1.04: auch mit den Build Optionen des S3 bleibt es eine LichtMaschine Pro
        self.form._sel_dev = "COM24"  # v1.04: devs() waehlt wegen der Sperre einen anderen Anschluss vor
        self.assertFalse(self.form._apply_esp32_chip())  # v1.04: schon richtig
        self.form._sel_dev = "COM4"  # v1.04
        self.assertTrue(self.form._apply_esp32_chip())  # v1.04: zurueck auf den klassischen ESP32 (CP210x)
        self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32)  # v1.04

    def test_type_column_shows_esp32_s3(self):  # v1.04: die Spalte Typ der Geraeteauswahl
        s3 = port("COM24", 0x303A, "Serielles USB-Gerät (COM24)", 0x1001)  # v1.04
        bridge = port("COM25", 0x1A86, "USB-Enhanced-SERIAL CH343 (COM25)", 0x55D3)  # v1.04
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [s3, bridge]  # v1.04
        self.set_buildopt(self.M02.BOARD_ESP32)  # v1.04
        self.form._info["COM3"] = (0, {"kind": "nano", "ver": "3.6.0"}, 1)  # v1.14: am CH340 antwortet ein Nano: nicht in der Liste
        for dev in ("COM4", "COM24", "COM25"):  # v1.04: die Firmware hat geantwortet (Plattform ESP32)
            self.form._info[dev] = (0, {"platform": "ESP32", "ver": "6.30"}, 1)  # v1.04
        self.devs()  # v1.04
        shown = {r["dev"]: r["shown"] for r in self.form._rows}  # v1.04
        # self.assertEqual(shown, {"COM4": "ESP32", "COM24": "ESP32-S3 (gesperrt)", "COM25": "ESP32"})  # v1.13 (entfallen)
        self.assertEqual(shown, {"COM4": "LichtMaschine", "COM24": "LichtMaschine (S3, gesperrt)", "COM25": "LichtMaschine"})  # v1.13: COM24: nativer USB (303A) = S3, gesperrt
        sel = {r["dev"]: self.form._is_selectable(r) for r in self.form._rows}  # v1.04
        self.assertEqual(sel, {"COM4": True, "COM24": False, "COM25": True})  # v1.04: der USB-Stecker des ESP32-S3 ist nicht waehlbar
        hints = {r["dev"]: r.get("block_hint", "") for r in self.form._rows}  # v1.04
        self.assertEqual([d for d, h in hints.items() if h], ["COM24"])  # v1.04: nur die gesperrte Zeile hat den Hinweis
        self.assertIn("anderen USB-Stecker", hints["COM24"])  # v1.04
        self.assertIn("anderen USB-Stecker", hints["COM24"])  # v1.04
        self.form._info["COM25"] = (0, {"platform": "ESP32S3", "ver": "6.32"}, 1)  # v1.04: neue Firmware meldet ~MLLINFO ... platform=ESP32S3
        self.form._info["COM4"] = (0, {"platform": "ESP32", "ver": "6.32"}, 1)  # v1.04
        self.devs()  # v1.04
        shown = {r["dev"]: r["shown"] for r in self.form._rows}  # v1.04
        # self.assertEqual(shown, {"COM4": "ESP32", "COM24": "ESP32-S3 (gesperrt)", "COM25": "ESP32-S3"})  # v1.13 (entfallen)
        self.assertEqual(shown, {"COM4": "LichtMaschine", "COM24": "LichtMaschine (S3, gesperrt)", "COM25": "LichtMaschine (S3)"})  # v1.13: COM24 bleibt gesperrt
        self.form._sel_dev = "COM25"  # v1.04
        self.assertTrue(self.form._apply_esp32_chip())  # v1.04: platform=ESP32S3 ueber die Bruecke: S3 am UART-Anschluss
        self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32S3)  # v1.04

    def test_esptool_check_once_after_port_change(self):  # v1.04: nach einem Wechsel des Anschlusses liest esptool den Chip einmal
        import headless.headless_usb_detect as UD
        from headless import headless_esp32_ota as OTA
        import proggen.M28_Diverse as M28
        bridge = port("COM25", 0x1A86, "USB-Enhanced-SERIAL CH343 (COM25)", 0x55D3)  # v1.04: die USB-Kennung sagt ESP32-S3 (UART), es kann aber auch ein klassischer ESP32 sein
        s3 = port("COM24", 0x303A, "Serielles USB-Gerät (COM24)", 0x1001)  # v1.04
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [bridge, s3]  # v1.04
        UD.VERIFIED.clear()  # v1.04
        import proggen.M07_COM_Port_New as M07New  # v1.12
        firmware = unittest.mock.patch.object(M07New, "Query_ESP32_Chip", return_value="")  # v1.12: die Firmware antwortet nicht, kein Zugriff auf einen echten Anschluss
        firmware.start()  # v1.12
        self.addCleanup(firmware.stop)  # v1.12
        calls = []  # v1.04
        saved = OTA.detect_chip, M28.Is_PlatformIO  # v1.04
        OTA.detect_chip = lambda dev, report, pio=None, timeout=25: (calls.append(dev), "ESP32")[1]  # v1.04: esptool sagt: klassischer ESP32
        M28.Is_PlatformIO = lambda *a, **k: False  # v1.04
        try:  # v1.04
            self.set_buildopt(self.M02.BOARD_ESP32S3)  # v1.04: das Blatt steht (nach der USB-Kennung) auf dem S3
            self.form._stored_port = "COM4"  # v1.04: vorher war ein anderer Anschluss eingetragen
            self.devs()  # v1.04
            self.form._sel_dev = "COM25"  # v1.04
            row = self.form._row("COM25")  # v1.04
            self.assertTrue(self.form._needs_chip_check(row))  # v1.04: Wechsel auf COM25
            self.assertTrue(self.form._verify_esp32_chip("COM25"))  # v1.04
            self.assertEqual(calls, ["COM25"])  # v1.04
            self.assertFalse(self.form._needs_chip_check(row))  # v1.04: einmal je Anschluss und Programmlauf
            self.assertTrue(self.form._apply_esp32_chip())  # v1.04
            self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32)  # v1.04: esptool hat die USB-Kennung korrigiert
            self.assertEqual(UD.chip_for_device("COM25", comports=self.M07.portlist.comports), "ESP32")  # v1.04
            self.devs()  # v1.04
            self.assertEqual({r["dev"]: r["shown"] for r in self.form._rows}["COM25"], "ESP32")  # v1.04: die Anzeige folgt dem bestaetigten Chip (hier ohne Firmware-Antwort)
            self.form._stored_port = "COM25"  # v1.04
            UD.VERIFIED.clear()  # v1.04
            self.assertFalse(self.form._needs_chip_check(row))  # v1.04: derselbe Anschluss wie vorher: kein Wechsel
            self.form._stored_port = "COM4"  # v1.04
            self.form._sel_dev = "COM24"  # v1.04
            self.assertFalse(self.form._needs_chip_check(self.form._row("COM24")))  # v1.04: gesperrter USB-Stecker
            self.form._fw_mode = True  # v1.04
            self.form._sel_dev = "COM25"  # v1.04
            self.assertFalse(self.form._needs_chip_check(row))  # v1.04: Firmware-Auswahl
            self.form._fw_mode = False  # v1.04
            self.form._sel_dev = "COM3"  # v1.04
            self.assertTrue(self.form._needs_chip_check(self.form._row("COM3")))  # v1.14: der Anwender wählt den CH340 im Blatt ESP32: esptool prüft den Chip
        finally:  # v1.04
            OTA.detect_chip, M28.Is_PlatformIO = saved  # v1.04
            UD.VERIFIED.clear()  # v1.04
            self.form._stored_port = ""  # v1.04

    def test_no_esptool_when_firmware_reports_the_chip(self):  # v1.04: ~MLLINFO platform= ersetzt die esptool-Pruefung (schneller, ohne Reset); ohne Antwort bleibt esptool der Fallback
        import headless.headless_usb_detect as UD
        bridge = port("COM25", 0x1A86, "USB-Enhanced-SERIAL CH343 (COM25)", 0x55D3)  # v1.04
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [bridge]  # v1.04
        UD.VERIFIED.clear()  # v1.04
        try:  # v1.04
            self.set_buildopt(self.M02.BOARD_ESP32)  # v1.04
            self.form._stored_port = "COM4"  # v1.04
            self.devs()  # v1.04
            self.form._sel_dev = "COM25"  # v1.04
            row = self.form._row("COM25")  # v1.04
            self.assertTrue(self.form._needs_chip_check(row))  # v1.04: noch keine Antwort der Firmware: esptool
            self.form._info["COM25"] = (0, {"platform": "ESP32S3", "ver": "6.36"}, 1)  # v1.04
            self.assertFalse(self.form._needs_chip_check(row))  # v1.04: die Firmware hat den Chip gemeldet
            self.assertEqual(UD.VERIFIED.get("COM25"), "ESP32S3")  # v1.04
            UD.VERIFIED.clear()  # v1.04
            self.form._info["COM25"] = (0, {"platform": "ESP32", "ver": "6.36"}, 1)  # v1.04
            self.assertFalse(self.form._needs_chip_check(row))  # v1.04
            self.assertEqual(UD.VERIFIED.get("COM25"), "ESP32")  # v1.04
            UD.VERIFIED.clear()  # v1.04
            self.form._info["COM25"] = (0, {"platform": "PICO", "ver": "6.36"}, 1)  # v1.04: andere Plattform: keine Aussage zum ESP32-Chip
            self.assertTrue(self.form._needs_chip_check(row))  # v1.04
            self.assertNotIn("COM25", UD.VERIFIED)  # v1.04
        finally:  # v1.04
            UD.VERIFIED.clear()  # v1.04
            self.form._stored_port = ""  # v1.04
            self.form._info.pop("COM25", None)  # v1.04

    def test_no_chip_check_when_the_s3_setting_is_off(self):  # v1.04
        import headless.headless_usb_detect as UD
        bridge = port("COM25", 0x1A86, "USB-Enhanced-SERIAL CH343 (COM25)", 0x55D3)  # v1.04
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [bridge]  # v1.04
        saved = UD.S3_PROVIDER  # v1.04
        try:  # v1.04
            UD.S3_PROVIDER = lambda: False  # v1.04: Einstellung ESP32-S3 Unterstuetzung aus
            self.set_buildopt(self.M02.BOARD_ESP32)  # v1.04
            self.form._stored_port = "COM4"  # v1.04
            self.devs()  # v1.04
            self.form._sel_dev = "COM25"  # v1.04
            self.assertFalse(self.form._needs_chip_check(self.form._row("COM25")) if self.form._row("COM25") else False)  # v1.04: keine Pruefung ohne die Einstellung
            self.assertNotIn("COM25", {r["dev"] for r in self.form._rows})  # v1.04: beim Blatt LichtMaschine Pro gehoert der CH343 ohne die Einstellung nicht mehr dazu
            self.assertFalse(any(r.get("block_hint") for r in self.form._rows))  # v1.04: keine gesperrte Zeile
            self.set_buildopt(self.M02.BOARD_NANO_NEW)  # v1.04
            rows = {r["dev"]: r for r in (self.devs() and self.form._rows)}  # v1.04
            # self.assertEqual(rows["COM25"]["typ"], "Classic")  # v1.04: der CH343 gilt ohne die Einstellung wieder als Nano (wie bis 6.31)  # v1.06 (entfallen)
            self.assertNotIn("COM25", rows)  # v1.06: der CH343 ist auch ohne die Einstellung kein Nano (headless_usb_detect 1.06), er steht nicht beim Blatt Nano
        finally:  # v1.04
            UD.S3_PROVIDER = saved  # v1.04
            self.form._stored_port = ""  # v1.04

    def test_firmware_platform_esp32s3_is_not_shown_or_applied_when_off(self):  # v1.04
        import headless.headless_usb_detect as UD
        bridge = port("COM25", 0x1A86, "USB-Enhanced-SERIAL CH343 (COM25)", 0x55D3)  # v1.04
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [bridge]  # v1.04
        saved = UD.S3_PROVIDER  # v1.04
        try:  # v1.04
            self.set_buildopt(self.M02.BOARD_ESP32)  # v1.04
            self.form._info["COM4"] = (0, {"platform": "ESP32S3", "ver": "6.32"}, 1)  # v1.04: eine Firmware, die platform=ESP32S3 meldet (am CP210x)
            UD.S3_PROVIDER = lambda: False  # v1.04: Einstellung aus
            self.devs()  # v1.04
            # self.assertEqual({r["dev"]: r["shown"] for r in self.form._rows}["COM4"], "ESP32")  # v1.13 (entfallen)
            self.assertEqual({r["dev"]: r["shown"] for r in self.form._rows}["COM4"], "LichtMaschine")  # v1.13
            self.form._sel_dev = "COM4"  # v1.04
            self.form._apply_esp32_chip()  # v1.04
            self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32)  # v1.04: keine S3-Build-Option
            UD.S3_PROVIDER = lambda: True  # v1.04: Einstellung an
            self.devs()  # v1.04
            # self.assertEqual({r["dev"]: r["shown"] for r in self.form._rows}["COM4"], "ESP32-S3")  # v1.13 (entfallen)
            self.assertEqual({r["dev"]: r["shown"] for r in self.form._rows}["COM4"], "LichtMaschine (S3)")  # v1.13
        finally:  # v1.04
            UD.S3_PROVIDER = saved  # v1.04

    def test_esptool_failure_keeps_usb_id(self):  # v1.04
        import headless.headless_usb_detect as UD
        from headless import headless_esp32_ota as OTA
        import proggen.M28_Diverse as M28
        bridge = port("COM25", 0x1A86, "USB-Enhanced-SERIAL CH343 (COM25)", 0x55D3)  # v1.04
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [bridge]  # v1.04
        UD.VERIFIED.clear()  # v1.04
        import proggen.M07_COM_Port_New as M07New  # v1.12
        firmware = unittest.mock.patch.object(M07New, "Query_ESP32_Chip", return_value="")  # v1.12: die Firmware antwortet nicht, kein Zugriff auf einen echten Anschluss
        firmware.start()  # v1.12
        self.addCleanup(firmware.stop)  # v1.12
        saved = OTA.detect_chip, M28.Is_PlatformIO  # v1.04
        OTA.detect_chip = lambda dev, report, pio=None, timeout=25: ""  # v1.04: esptool findet den Chip nicht
        M28.Is_PlatformIO = lambda *a, **k: False  # v1.04
        try:  # v1.04
            self.assertFalse(self.form._verify_esp32_chip("COM25"))  # v1.04
            self.assertEqual(UD.chip_for_device("COM25", comports=self.M07.portlist.comports), "ESP32S3")  # v1.04: es gilt weiter die USB-Kennung
            OTA.detect_chip = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom"))  # v1.04
            self.assertFalse(self.form._verify_esp32_chip("COM25"))  # v1.04: auch ein Fehler im Hintergrund ist kein Abbruch
        finally:  # v1.04
            OTA.detect_chip, M28.Is_PlatformIO = saved  # v1.04
            UD.VERIFIED.clear()  # v1.04

    def test_ch343_uart_port_is_the_s3(self):  # v1.04
        bridge = port("COM25", 0x1A86, "USB-Enhanced-SERIAL CH343 (COM25)", 0x55D3)  # v1.04: UART-Anschluss des ESP32-S3-DevKits (USB-Kennung 1A86:55D3)
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [bridge]  # v1.04
        self.set_buildopt(self.M02.BOARD_ESP32)  # v1.04
        self.assertIn(("Pro", "COM25"), self.devs())  # v1.04: eine LichtMaschine Pro
        self.form._sel_dev = "COM25"  # v1.04
        self.assertTrue(self.form._apply_esp32_chip())  # v1.04
        self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32S3)  # v1.04: UART-Anschluss: Serial ueber UART (nicht die USB-Variante)
        self.assertFalse(self.M02.Is_ESP32S3_USB(self.buildopt()))  # v1.04

    def test_unknown_chip_keeps_the_setting(self):  # v1.04
        self.M07.portlist.comports = lambda include_links=False: list(PORTS)  # v1.04
        self.set_buildopt(self.M02.BOARD_ESP32S3)  # v1.04
        self.devs()  # v1.04
        self.form._sel_dev = "COM3"  # v1.04: CH340 (Nano): Chip unbekannt, kein Pro-Eintrag
        self.assertFalse(self.form._apply_esp32_chip())  # v1.04
        self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32S3)  # v1.04

    def test_pro_shows_only_esp32(self):
        self.set_buildopt(self.M02.BOARD_ESP32)
        self.assertEqual(self.devs(), [("Pro", "COM3"), ("Pro", "COM4")])  # v1.14: der CH340 (COM3) ist ein möglicher ESP32

    def test_pico_shows_other_mobaledlib_devices_in_own_group(self):
        self.set_buildopt(self.M02.BOARD_PICO)
        self.M07.SERVO_PORTS["COM6"] = "Servo"
        self.assertEqual(self.devs(), [("Pico", "COM5"), ("Servo", "COM6")])         # 'Andere MobaLedLib Geraete' als eigene Gruppe nach den Pico-Geraeten
        self.assertTrue(self.form._is_selectable(self.form._row("COM6")))           # waehlbar (5.66) ...
        self.assertTrue(self.form._needs_confirm(self.form._row("COM6")))           # ... mit Sicherheitsabfrage bei OK
        self.assertFalse(self.form._needs_confirm(self.form._row("COM5")))
        self.assertEqual(self.form._sel_dev, "COM5")                                 # vorgewaehlt bleibt der Pico

    def test_other_device_is_never_selected_automatically(self):
        self.set_buildopt(self.M02.BOARD_PICO)
        self.M07.SERVO_PORTS["COM6"] = "Servo"
        ports = list(PORTS)
        self.M07.portlist.comports = lambda include_links=False: [p for p in ports if p.device not in ("COM5", "COM6")]
        self.devs()
        self.M07.portlist.comports = lambda include_links=False: [p for p in ports if p.device != "COM5"]   # Servo-Modul neu angesteckt
        self.devs()
        self.assertIsNone(self.form._sel_dev)                                        # nicht von selbst gewaehlt
        self.form._sel_dev = "COM6"                                                  # Klick des Anwenders
        self.devs()
        self.assertEqual(self.form._sel_dev, "COM6")

    def test_other_mobaledlib_devices_not_for_classic_and_pro(self):
        self.M07.SERVO_PORTS["COM6"] = "Servo"
        for board in (self.M02.BOARD_NANO_NEW, self.M02.BOARD_ESP32):
            self.set_buildopt(board)
            self.assertNotIn("Servo", [t for t, _d in self.devs()])

    def test_answering_nano_is_shown_as_lichtmaschine(self):  # v1.13
        self.set_buildopt(self.M02.BOARD_NANO_NEW)  # v1.13
        self.form._info["COM3"] = (0, {"kind": "nano"}, 1)  # v1.13: LEDs_AutoProg hat geantwortet
        self.devs()  # v1.13
        self.assertEqual(self.form._row("COM3")["shown"], "LichtMaschine")  # v1.13
        self.form._boot["COM3"] = self.M02.BOARD_NANO_OLD  # v1.13
        self.devs()  # v1.13
        self.assertEqual(self.form._row("COM3")["shown"], "LichtMaschine alt")  # v1.13

    def test_uno_lists_classic_ports_shown_as_uno(self):
        self.set_buildopt(self.M02.BOARD_UNO_NORM)
        self.assertTrue(self.form._sheet_is_uno())
        self.form._info["COM3"] = (0, {"kind": "nano"}, 1)                            # LEDs_AutoProg hat geantwortet
        self.form._boot["COM3"] = self.M02.BOARD_NANO_NEW                             # der Bootloader eines Uno sieht aus wie Nano neu
        self.assertEqual(self.devs(), [("Classic", "COM3"), ("Classic", "COM7")])
        self.assertEqual(self.form._row("COM3")["shown"], "Uno")

    def test_uno_uses_uno_rules(self):
        ftdi = port("COM9", 0x0403, "USB Serial Port (COM9)", 0x6001)                # Nano Original (FTDI): nur Set AM328
        self.M07.portlist.comports = lambda include_links=False: list(PORTS) + [ftdi]
        self.set_buildopt(self.M02.BOARD_UNO_NORM)
        from test_usb_detect import uno_set_exists
        if uno_set_exists():
            self.assertEqual([d for _t, d in self.devs()], ["COM3", "COM7"])       # Uno: CH340 und 16U2 (Set Uno), kein FTDI-Nano
        else:
            self.assertEqual([d for _t, d in self.devs()], ["COM3", "COM7", "COM9"])   # Set des Uno fehlt in der Datei: keine Einschraenkung
        self.set_buildopt(self.M02.BOARD_NANO_NEW)
        self.assertEqual([d for _t, d in self.devs()], ["COM3", "COM7", "COM9"])   # Classic: Set AM328
        self.set_buildopt(self.M02.BOARD_UNO_NORM)
        self.form._stored_port = "COM9"                                              # im Blatt gespeicherter Anschluss bleibt sichtbar
        self.assertIn("COM9", [d for _t, d in self.devs()])

    def test_uno_keeps_board_on_ok(self):
        self.set_buildopt(self.M02.BOARD_UNO_NORM)
        self.devs()
        self.form._sel_dev = "COM3"
        self.form._boot["COM3"] = self.M02.BOARD_NANO_NEW
        self.form._apply_nano_bootloader()
        self.assertIn(self.M02.BOARD_UNO_NORM, self.buildopt())                       # bleibt Uno
        self.assertNotIn(self.M02.BOARD_NANO_NEW, self.buildopt())

    def test_nano_bootloader_still_applied_for_classic(self):
        self.set_buildopt(self.M02.BOARD_NANO_NEW)
        self.assertFalse(self.form._sheet_is_uno())
        self.devs()
        self.form._sel_dev = "COM3"
        self.form._boot["COM3"] = self.M02.BOARD_NANO_OLD
        self.form._apply_nano_bootloader()
        self.assertIn(self.M02.BOARD_NANO_OLD, self.buildopt())

    def test_image_follows_sheet_device(self):
        opts = dict(getattr(self.P01.ActiveSheet, "esp32_options", None) or {})
        try:
            self.set_buildopt(self.M02.BOARD_UNO_NORM)
            self.P01.ActiveSheet.esp32_options = {}
            self.devs()
            self.assertEqual(self.form._board_view()["image"], "")                    # Uno ohne eigenes Bild: leere Flaeche (nicht das Bild der Classic)
            self.set_buildopt(self.M02.BOARD_NANO_NEW)
            self.assertTrue(self.form._board_view()["image"].lower().endswith("led_image.png"))
            self.set_buildopt(self.M02.BOARD_PICO)
            self.P01.ActiveSheet.esp32_options = {"device": "MoLLi"}
            self.devs()
            self.form._sel_dev = "COM5"
            self.assertTrue(self.form._board_view()["image"].lower().endswith("molli_image.png"))
            self.M07.SERVO_PORTS["COM6"] = "Servo"
            self.devs()
            self.form._sel_dev = "COM6"
            self.assertEqual(self.form._board_view()["image"], "")                    # anderes Geraet ohne Plattformbild (noch keine Antwort auf ~MLLINFO)
        finally:
            self.P01.ActiveSheet.esp32_options = opts

    def test_unknown_ports_with_checkbox(self):
        self.set_buildopt(self.M02.BOARD_ESP32)
        self.form._show_unknown = True
        # v1.05: mit 'Unbekannte Ports anzeigen' kommen die Geraete anderer Typen und die unbekannten Anschluesse dazu
        # self.assertEqual(self.devs(), [("Classic", "COM3"), ("Classic", "COM7"), ("Pro", "COM4"), ("Pico", "COM5"), ("Pico", "COM6"), ("unbekannt", "COM8")])  # v1.08 (entfallen)
        # self.assertEqual(self.devs(), [("Pro", "COM4")])  # v1.08  # v1.08 (entfallen)
        self.assertEqual(self.devs(), [("Pro", "COM3"), ("Pro", "COM4"), ("Classic", "COM7"), ("Pico", "COM5"), ("Pico", "COM6"), ("unbekannt", "COM8")])  # v1.08: Regel b: Geraete anderer Hardware in ihrer Gruppe, die Gruppe des Blatts zuerst, Anschluesse ohne Regel in 'unbekannt'
        rows = {r["dev"]: r for r in self.form._rows}
        self.assertTrue(all(rows[d]["rekey"] and self.form._is_selectable(rows[d]) for d in ("COM7", "COM5", "COM6")))  # v1.14: COM3 (CH340) ist ein möglicher ESP32  # v1.08: allowDeviceKeyChange (LichtMaschine): OK fragt nach dem Geraet
        self.assertTrue(self.form._is_selectable(rows["COM8"]) and not rows["COM8"]["rekey"])  # v1.08

    def test_stored_unknown_port_counts_as_sheet_type(self):
        self.set_buildopt(self.M02.BOARD_PICO)
        self.form._stored_port = "COM8"
        self.assertIn(("Pico", "COM8"), self.devs())
        self.assertEqual(self.form._sel_dev, "COM8")

    def test_firmware_mode_unchanged(self):
        self.set_buildopt(self.M02.BOARD_NANO_NEW)
        self.form._fw_mode = True
        try:
            self.M07.SERVO_PORTS["COM6"] = "Servo"
            self.assertEqual([d for _t, d in self.devs()], ["COM5", "COM6"])          # Firmware-Auswahl: Pico-Geraete und Servo-Module wie bisher
        finally:
            self.form._fw_mode = False


class MainTypeTests(Base):
    def setUp(self):
        self.saved_buildopt = self.buildopt()
        self.saved_port = self.P01.Cells(self.M02.SH_VARS_ROW, self.M25.COMPort_COL).Value
        self.saved_opts = dict(getattr(self.P01.ActiveSheet, "esp32_options", None) or {})
        self.P01.ActiveSheet.esp32_options = {}
        from _web.forms import options as WO
        self.WO = WO
        WO._LAST_NANO.clear()
        self.opt = self.F00.UserForm_Options
        self.opt._web_prepare()
        self.questions = []
        self.detects = []
        self.saved_msgbox = self.P01.MsgBox
        self.P01.MsgBox = lambda text, *a, **k: (self.questions.append(text), self.answer)[1]
        self.answer = 7                                                              # vbNo
        name = "_" + type(self.opt).__name__ + "__Detect_LED_Port_Button_Click"
        self.detect_name = name
        setattr(self.opt, name, lambda: self.detects.append(self.buildopt()))

    def tearDown(self):
        self.P01.MsgBox = self.saved_msgbox
        delattr(self.opt, self.detect_name)
        self.set_buildopt(self.saved_buildopt)
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = self.saved_port
        self.P01.ActiveSheet.esp32_options = self.saved_opts

    def port_cell(self):
        return str(self.P01.Cells(self.M02.SH_VARS_ROW, self.M25.COMPort_COL).Value).strip()

    def test_device_groups_from_json(self):
        groups = self.WO.device_groups()
        import json
        with open(os.path.join(ROOT, "csv", "Lichtmaschinen_prop.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        plat_names = {p["platform"]: p["name"] for p in data["platforms"]}
        plat_prio = {plat_names.get(p["platform"], p["platform"]): p.get("sortPriority", 0) for p in data["platforms"]}
        data["devices"] = [d for d in data["devices"] if d.get("type", "lichtmaschine") == "lichtmaschine"]  # v1.08: nur LichtMaschinen stehen im Menü
        plat_group = {p["platform"]: (p.get("group") or p["platform"]) for p in data["platforms"]}  # v1.09
        dev_prio = {d["key"]: d.get("sortPriority", 0) for d in data["devices"]}
        names = [g for g, _items in groups]
        self.assertEqual(names, sorted(names, key=lambda n: (-plat_prio.get(n, 0), n.lower())))   # Gruppen: hoechste sortPriority zuerst, dann Name
        for _g, items in groups:
            self.assertEqual(items, sorted(items, key=lambda d: (-dev_prio.get(d[0], 0), d[1].lower())))   # Eintraege ebenso
        for d in data["devices"]:                                                     # jedes Geraet steht unter dem Namen seiner Plattform
            # group = plat_names.get(d["platform"], d["platform"])  # v1.09 (entfallen)
            grp = plat_group.get(d["platform"], d["platform"])  # v1.09: Gruppe der Plattform (Uno -> AM328)
            group = plat_names.get(grp, grp)  # v1.09
            self.assertIn(d["key"], [k for g, items in groups if g == group for k, _n, _m in items])
        unos = [d for d in data["devices"] if str(d.get("board", "")).lower() == "uno"]
        if unos:                                                                      # Uno steht in devices: kein zusaetzlicher Eintrag
            self.assertNotIn(self.WO.UNO_DEVICE, [d for _g, items in groups for d in items])
            self.assertEqual(self.WO.device_entry(groups, unos[0]["key"])[2], "Uno")
        else:
            am328 = plat_names.get("AM328", "AM328")
            self.assertIn(self.WO.UNO_DEVICE, dict(groups)[am328])                    # kein Uno in devices: Eintrag Arduino Uno

    def test_sort_priority(self):
#        tmp = tempfile.mkdtemp(prefix="mll_sort_")  # v1.07 (entfallen)
        tmp = headless_tempdir.new_folder("mll_sort_")  # v1.07
        os.makedirs(os.path.join(tmp, "csv"))
        data = {"devices": [{"key": "A", "name": "Alpha", "platform": "AM328", "board": "Nano"},
                            {"key": "B", "name": "Beta", "platform": "AM328", "board": "Nano", "sortPriority": 20},
                            {"key": "C", "name": "Gamma", "platform": "AM328", "board": "Uno", "sortPriority": 20},
                            {"key": "P", "name": "Pro", "platform": "ESP32", "board": "ESP32"},
                            {"key": "Z", "name": "Zero", "platform": "PICO", "board": "Pico"}],
                "platforms": [{"platform": "ESP32", "name": "ESP32", "sortPriority": 50}, {"platform": "PICO", "name": "Raspberry Pico", "sortPriority": 40},
                              {"platform": "AM328", "name": "ATMega", "sortPriority": 30}]}
        with open(os.path.join(tmp, "csv", "Lichtmaschinen_prop.json"), "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        try:
            groups = self.WO.device_groups(tmp)
        finally:
            from _web import web_startpage as SP
            SP.load_machines(ROOT)                                                   # globale Liste wieder aus der echten Datei
        self.assertEqual([g for g, _i in groups], ["ESP32", "Raspberry Pico", "ATMega"])   # 50, 40, 30
        self.assertEqual([k for k, _n, _m in dict(groups)["ATMega"]], ["B", "C", "A"])     # 20 Beta, 20 Gamma (Name), 0 Alpha

    def test_sheet_device(self):
        groups = [("ATMega", [("Classic", "LichtMaschine Classic", "Classic"), ("Mini", "LichtMaschine Mini", "Classic"), ("Uno", "Arduino Uno", "Uno")]),  # v1.08
                  ("ESP32", [("Pro", "LichtMaschine Pro", "Pro")])]  # v1.08
        self.assertEqual(self.WO.sheet_device(groups, "Classic", None)[0], "Classic")
        self.assertEqual(self.WO.sheet_device(groups, "Classic", "Mini")[0], "Mini")  # gespeicherter key passt zum Haupttyp
        self.assertEqual(self.WO.sheet_device(groups, "Pro", "Mini")[0], "Pro")       # passt nicht: erster Eintrag des Haupttyps
        self.assertIsNone(self.WO.sheet_device(groups, "Pico", None))

    def test_default_device_per_platform(self):
        groups = [("ATMega", [("Classic", "LichtMaschine Classic", "Classic"), ("Mini", "LichtMaschine Mini", "Classic"), ("Uno", "Arduino Uno", "Uno")]),  # v1.08
                  ("Raspberry Pico", [("MoLLi", "LichtMaschine MoLLi", "Pico"), ("PicoZero", "LichtMaschine Pico Zero", "Pico")])]  # v1.08
        defaults = ["Classic", "PicoZero"]
        self.assertEqual(self.WO.sheet_device(groups, "Pico", None)[0], "MoLLi")             # ohne Vorgabe: erster Eintrag
        self.assertEqual(self.WO.sheet_device(groups, "Pico", None, defaults)[0], "PicoZero")  # Vorgabe der Plattform
        self.assertEqual(self.WO.sheet_device(groups, "Pico", "MoLLi", defaults)[0], "MoLLi")  # im Blatt gespeichert: hat Vorrang
        self.assertEqual(self.WO.sheet_device(groups, "Uno", None, defaults)[0], "Uno")        # Vorgabe Classic passt nicht zum Haupttyp Uno
        self.assertEqual(self.WO.sheet_device(groups, "Classic", "PicoZero", defaults)[0], "Classic")

    def test_defaults_from_json(self):
        import json
        with open(os.path.join(ROOT, "csv", "Lichtmaschinen_prop.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        wanted = [p["defaultDevice"] for p in data["platforms"] if p.get("defaultDevice")]
        self.assertEqual(self.WO.default_devices(), wanted)
        self.assertIn("PicoZero", wanted)
        self.assertIn("Classic", wanted)
        self.set_buildopt(self.M02.BOARD_PICO)                                         # Blatt ohne gespeicherte Lichtmaschine
        self.assertEqual(self.opt._web_device()[0], "PicoZero")
        self.set_buildopt(self.M02.BOARD_NANO_NEW)
        self.assertEqual(self.opt._web_device()[0], "Classic")

    def test_main_type_of(self):
        M02, f = self.M02, self.WO.main_type_of
        self.assertEqual(f(M02.HT_ESP32, M02.BOARD_ESP32, M02), "Pro")
        self.assertEqual(f(M02.HT_PICO, M02.BOARD_PICO, M02), "Pico")
        self.assertEqual(f(M02.HT_AM328, M02.BOARD_UNO_NORM, M02), "Uno")
        self.assertEqual(f(M02.HT_AM328, M02.BOARD_NANO_OLD, M02), "Classic")
        self.assertEqual(f(M02.HT_AM328, None, M02), "Classic")

    def test_change_resets_port_and_asks(self):
        self.set_buildopt(self.M02.BOARD_NANO_FULL)
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = "COM3"
        self.assertEqual(self.opt._web_main_type(), "Classic")
        self.assertTrue(self.opt._web_change_main_type("Pro"))
        self.assertEqual(self.buildopt(), self.M02.BOARD_ESP32)
        self.assertEqual(self.port_cell(), "")                                        # COM Port zurueckgesetzt
        # self.assertEqual(len(self.questions), 1)                                      # Rueckfrage zur Suche  # v1.02 (entfallen)
        # self.assertIn("LichtMaschine Pro", self.questions[0])                          # Name aus devices  # v1.08  # v1.02 (entfallen)
        # self.assertEqual(self.detects, [])                                            # Nein: keine Suche  # v1.02 (entfallen)
        self.assertEqual(self.questions, [])                                          # v1.02: keine Rueckfrage
        self.assertEqual(self.detects, [self.M02.BOARD_ESP32])                        # v1.02: die Geraeteauswahl erscheint sofort
        self.assertEqual(self.opt.boardlist[self.opt.rb_res["_L"].get()], self.M02.BOARD_ESP32)  # Auswahl des Formulars folgt
        self.assertEqual(self.P01.ActiveSheet.esp32_options.get("device"), "Pro")    # key im Blatt

    def test_change_with_search(self):
        self.set_buildopt(self.M02.BOARD_ESP32)
        # self.answer = 6                                                              # vbYes  # v1.02 (entfallen)
        self.assertTrue(self.opt._web_change_main_type("MoLLi"))
        self.assertEqual(self.detects, [self.M02.BOARD_PICO])                         # Geraeteauswahl mit dem neuen Typ
        self.assertEqual(self.opt._web_device()[0], "MoLLi")                          # das Menue zeigt die gewaehlte Lichtmaschine

    def test_classic_to_uno_resets_port(self):
        self.set_buildopt(self.M02.BOARD_NANO_OLD)
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = "COM3"
        self.assertTrue(self.opt._web_change_main_type("Uno"))
        self.assertIn(self.M02.BOARD_UNO_NORM, self.buildopt())
        self.assertEqual(self.port_cell(), "")
        self.assertTrue(self.opt._web_change_main_type("Classic"))                    # zurueck: die zuletzt benutzte Nano-Variante
        self.assertIn(self.M02.BOARD_NANO_OLD, self.buildopt())

    def test_same_main_type_keeps_port(self):
        self.set_buildopt(self.M02.BOARD_NANO_NEW)
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = "COM3"
        self.assertFalse(self.opt._web_change_main_type("Mini"))                      # Classic -> Mini: gleiche Hardware
        self.assertEqual(self.port_cell(), "COM3")
        self.assertEqual(self.questions, [])
        self.assertEqual(self.opt._web_device()[0], "Mini")                           # trotzdem gemerkt
        self.assertFalse(self.opt._web_change_main_type("gibt es nicht"))

    def test_summary_follows_selected_device(self):
        import proggen.M02a_Public as M02a
        self.set_buildopt(self.M02.BOARD_PICO)
        self.P01.ActiveSheet.esp32_options = {"device": "PicoZero"}
        zero = self.opt._board_summary(M02a)
        self.P01.ActiveSheet.esp32_options = {"device": "MoLLi"}
        molli = self.opt._board_summary(M02a)
        self.assertTrue(zero["image"].lower().endswith("pico_image.png"), zero["image"])
        self.assertTrue(molli["image"].lower().endswith("molli_image.png"), molli["image"])   # gleiche Plattform, anderes Bild
        self.set_buildopt(self.M02.BOARD_NANO_NEW)
        self.P01.ActiveSheet.esp32_options = {"device": "Classic"}
        classic = self.opt._board_summary(M02a)
        self.P01.ActiveSheet.esp32_options = {"device": "Mini"}
        mini = self.opt._board_summary(M02a)
        self.assertIn("Selectrix", classic["protocols"])
        self.assertEqual(mini["protocols"], {})                                       # Mini: kein Protokoll -> keine Protokollauswahl
        self.assertEqual(mini["protocol_hint"], "")
        self.assertFalse(self.opt._web_has_protocol())                                # -> kein DCC/Selectrix/LNet Arduino
        self.P01.ActiveSheet.esp32_options = {"device": "Classic"}
        self.assertTrue(self.opt._web_has_protocol())
        self.assertTrue(mini["image"].lower().endswith("mini_image.png"), mini["image"])

    def test_summary_without_image_is_empty(self):
        import proggen.M02a_Public as M02a
        from _web import web_startpage as SP
        self.set_buildopt(self.M02.BOARD_PICO)
        self.P01.ActiveSheet.esp32_options = {"device": "MoLLi"}
        m = SP.machine_by_key("MoLLi")
        saved = m["image"]
        try:
            m["image"] = "gibt_es_nicht.png"                                         # Bilddatei fehlt
            SP_load = SP.load_machines
            SP.load_machines = lambda base_dir: SP.MACHINES                          # Eintrag nicht neu aus der Datei lesen
            try:
                self.assertEqual(self.opt._board_summary(M02a)["image"], "")         # leere Flaeche
            finally:
                SP.load_machines = SP_load
        finally:
            m["image"] = saved

    def test_summary_has_devices_and_no_variants(self):
        import proggen.M02a_Public as M02a
        self.set_buildopt(self.M02.BOARD_UNO_NORM)
        # sm = self.opt._board_summary(M02a)  # v1.03 (entfallen)
        from _web import web_i18n as I  # v1.03
        with I.use_language(0):                                                      # v1.03: Texte auf Deutsch, unabhaengig von der zuletzt eingestellten Sprache (Issue 168)
            sm = self.opt._board_summary(M02a)  # v1.03
        self.assertEqual((sm["device"], sm["main_type"]), ("Uno", "Uno"))
        self.assertTrue(sm["device_groups"])
        self.assertIsNone(sm["variants"])
        self.assertEqual(sm["line"], "(keine Schnittstelle gewählt)")                 # kein Port im Blatt
        self.assertEqual(sm["hw_label"], "Gerät:")


class TranslationTests(unittest.TestCase):
    TEXTS = ["Anderes MobaLedLib Gerät verwenden?", "Ja, verwenden",
             "An %1 ist nicht {name} angeschlossen, sondern ein anderes MobaLedLib Gerät (%2).\nDiese Hardware ist für {name} möglicherweise ungeeignet. Das Programm für {name} kann die Firmware des Geräts überschreiben.\n\nSoll dieses Gerät wirklich als {name} verwendet werden?",  # v1.08
             "Gerät", "keine Schnittstelle gewählt", "an {port}"]  # v1.02: die Texte der Rueckfrage nach dem Typwechsel entfallen (web_form_options 1.96)

    def test_all_languages(self):
        from _web import web_i18n as I
        for n in range(1, 7):
            with I.use_language(n):                                                  # Kontextmanager des echten Uebersetzers
                for t in self.TEXTS:
                    out = I.tr(t, port="COM3", typ="Uno", name="Pro")
                    self.assertNotEqual(out, t.format(port="COM3", typ="Uno", name="Pro"), "Sprache %d: %s" % (n, t))
                    self.assertTrue(("COM3" in out) if "{port}" in t else True)
                    self.assertTrue(("Uno" in out) if "{typ}" in t else True)
                    self.assertTrue(("Pro" in out) if "{name}" in t else True)
        with I.use_language(0):
            self.assertEqual(I.tr("an {port}", port="COM3"), "an COM3")               # Deutsch unveraendert


if __name__ == "__main__":
    unittest.main(verbosity=2)
