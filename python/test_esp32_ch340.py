# Datei-Version: 1.02 (2026-12-29) - test_esp32_ch340.py
# ----------------------------------------------------------------------------------------------
# Name:           test_esp32_ch340.py
# Path:           test_esp32_ch340.py
# Version:        1.02
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-29  Das Wartefenster wartet nicht auf die Oberfläche. Zeilen mit '# v1.02'
#   1.01  2026-12-28  Die Einstellung steht im Blatt. Zeilen mit '# v1.01'
#   1.00  2026-12-26  Neu (Issue 290): ESP32 mit CH340, CH341, FTDI oder CH9102: mögliche Plattformen, Geräteauswahl, Typprüfung vor dem Hochladen, Chip-Prüfung, Meldung 'Hochladen fehlgeschlagen'
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_esp32_ch340.py
Benutzt die echte Arbeitsmappe, die echten Regeln (csv/Lichtmaschinen_prop.json) und die echten Funktionen. Ersetzt sind die Anschlussliste, die Antworten der Geräte und die Meldungen.
Es wird kein Anschluss geöffnet. Nicht geprüft: Oberfläche und echte Hardware."""
import contextlib
import logging
import os
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from headless import headless_tempdir  # noqa: E402
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
from headless import headless_usb_detect as UD  # noqa: E402


def port(device, vid, pid, desc):
    return SimpleNamespace(device=device, description="%s (%s)" % (desc, device), hwid="USB VID:PID=%04X:%04X" % (vid, pid), vid=vid, pid=pid, serial_number="", manufacturer="", product="")


CH340 = port("COM3", 0x1A86, 0x7523, "USB-SERIAL CH340")
CP210X = port("COM4", 0x10C4, 0xEA60, "Silicon Labs CP210x USB to UART Bridge")
PICO = port("COM5", 0x2E8A, 0x000A, "USB Serial Device")
FTDI = port("COM6", 0x0403, 0x6001, "USB Serial Port")
UNO = port("COM7", 0x2341, 0x0043, "Arduino Uno")
CH9102 = port("COM8", 0x1A86, 0x55D4, "USB-Enhanced-SERIAL CH9102")
CH343 = port("COM9", 0x1A86, 0x55D3, "USB-Enhanced-SERIAL CH343")
NANO_ANSWER = {"kind": "nano", "ver": "3.6.0", "board": "Nano", "date": ""}
ESP_ANSWER = {"ver": "6.77", "platform": "ESP32"}


class PossiblePlatforms(unittest.TestCase):
    def setUp(self):
        self.saved = UD.S3_PROVIDER

    def tearDown(self):
        UD.S3_PROVIDER = self.saved

    def test_usb_chips(self):
        for rules in (None, UD.normalize_rules(UD.DEFAULT_RULES)):                    # Datei und eingebaute Regeln
            for p, want in ((CH340, ["AM328", "ESP32"]), (FTDI, ["AM328", "ESP32"]), (CP210X, ["ESP32"]), (PICO, ["PICO"]), (UNO, ["AM328"]), (CH9102, ["ESP32", "AM328"]), (CH343, ["ESP32"])):
                self.assertEqual(UD.possible_platforms(p, rules=rules), want, p.description)

    def test_suggestion_is_unchanged(self):
        self.assertEqual([UD.platform_for_port(p) for p in (CH340, FTDI, CP210X, PICO, UNO)], ["AM328", "AM328", "ESP32", "PICO", "AM328"])

    def test_ch343_without_s3_setting_stays_unknown(self):
        UD.S3_PROVIDER = lambda: False
        self.assertEqual(UD.possible_platforms(CH343), [])
        self.assertEqual(UD.possible_platforms(CH9102), ["ESP32", "AM328"])             # hängt nicht an der Einstellung


class SettingOff(unittest.TestCase):  # v1.12: Einstellung 'ESP32 mit CH340 oder FTDI' aus
    def setUp(self):
        self.saved = UD.BRIDGE_PROVIDER
        UD.BRIDGE_PROVIDER = lambda: False

    def tearDown(self):
        UD.BRIDGE_PROVIDER = self.saved

    def test_usb_chips_as_before(self):
        for rules in (None, UD.normalize_rules(UD.DEFAULT_RULES)):
            for p, want in ((CH340, ["AM328"]), (FTDI, ["AM328"]), (CH9102, ["AM328"]), (CP210X, ["ESP32"]), (PICO, ["PICO"])):
                self.assertEqual(UD.possible_platforms(p, rules=rules), want, p.description)
                self.assertEqual(UD.platforms_for_port(p, rules=rules), want, p.description)

    def test_setting_is_stored_in_the_sheet_and_off_by_default(self):
        from headless import headless_sheet_settings as HSS
        for options, want in ((None, False), ({}, False), ({"usb_serial": False}, False), ({"usb_serial": True}, True)):
            self.assertEqual(HSS.usb_serial_detection(mock.Mock(esp32_options=options)), want, options)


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
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        import proggen.M08_ARDUINO as M08
        import proggen.M25_Columns as M25
        import ExcelAPI.XLA_Application as P01
        cls.F00, cls.M02, cls.M07, cls.M07New, cls.M08, cls.M25, cls.P01 = F00, M02, M07, M07New, M08, M25, P01
        M25.Make_sure_that_Col_Variables_match()

    def setUp(self):
        self.old = [str(self.P01.Cells(self.M02.SH_VARS_ROW, c).Value or "") for c in (self.M25.BUILDOP_COL, self.M25.COMPort_COL)]
        self.ports = [CH340, CP210X, PICO, FTDI, UNO]
        self.msgs = []
        for target, name, value in ((self.M07.portlist, "comports", lambda include_links=False: list(self.ports)),
                                    (self.M07New, "Ident_Send_Keepalive", lambda *a, **k: None), (self.M07New, "_Ident_Post", lambda *a, **k: None),
                                    (self.P01, "MsgBox", lambda text, *a, **k: self.msgs.append(str(text)) or 0)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        UD.VERIFIED.clear()
        self.M07._PORT_TYPE_CACHE.clear()

    def tearDown(self):
        self.sheet(*self.old)
        UD.VERIFIED.clear()
        self.M07._PORT_TYPE_CACHE.clear()

    def sheet(self, board, com):
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL] = board
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = com


class DeviceList(Base):
    def setUp(self):
        super().setUp()
        f = self.form = self.F00.Select_COM_Port_UserForm
        f._info_refresh = lambda *a, **k: None
        self.addCleanup(lambda: f.__dict__.pop("_info_refresh", None))
        f._info_busy, f._ui, f.IsActive = set(), None, False
        f._info, f._boot, f._boot_busy, f._rows, f._sel_dev, f._prev_devs, f._old_comport = {}, {}, set(), [], None, None, None
        f._stored_port, f._show_unknown, f._fw_platform, f._sel_user, f._fw_mode = "", False, "", False, False

    def rows(self, board, info=None):
        self.sheet(board, "")
        self.form._info = {d: (0, i, 1) for d, i in (info or {}).items()}
        self.form._compute_new()
        return {r["dev"]: r for r in self.form._rows}

    def test_esp32_sheet_lists_ch340_and_ftdi_as_not_confirmed(self):
        rows = self.rows(self.M02.BOARD_ESP32)
        self.assertEqual(set(rows), {"COM3", "COM4", "COM6"})                           # Uno (2341) und Pico nicht
        for d in ("COM3", "COM6"):
            self.assertEqual((rows[d]["typ"], rows[d]["shown"], rows[d]["unsure"], rows[d]["hw"]), ("Pro", "Nano oder ESP32 (nicht bestätigt)", True, "ESP32"))
            self.assertTrue(self.form._is_selectable(rows[d]))
            self.assertFalse(self.form._is_other_type(rows[d]) or self.form._needs_confirm(rows[d]))
        self.assertEqual(self.form._sel_dev, "COM4")                                    # vorgewählt ist der CP210x

    def test_unsure_port_is_only_selected_by_click_or_when_stored(self):
        self.ports = [CH340]
        self.rows(self.M02.BOARD_ESP32)
        self.assertIsNone(self.form._sel_dev)
        self.form._sel_dev = "COM3"                                                    # Klick
        self.form._compute_new()
        self.assertEqual(self.form._sel_dev, "COM3")
        self.form._sel_dev, self.form._stored_port = None, "COM3"
        self.form._compute_new()
        self.assertEqual(self.form._sel_dev, "COM3")

    def test_plugged_in_unsure_port_is_not_selected(self):
        self.ports = [PICO]
        self.rows(self.M02.BOARD_ESP32)
        self.ports = [PICO, CH340]
        self.form._compute_new()
        self.assertIsNone(self.form._sel_dev)

    def test_esp32_answering_the_nano_query_stays_an_esp32(self):
        import proggen.M07_COM_Port_New as M07New
        reply = ({"ver": "3.6.0", "board": "ESP32", "date": "", "text": ""}, None)
        self.rows(self.M02.BOARD_ESP32)
        with mock.patch.object(M07New, "Query_Nano_Device", return_value=reply):
            self.form._info_one("COM3", "nano")
        self.form._compute_new()
        row = {r["dev"]: r for r in self.form._rows}["COM3"]
        self.assertEqual((row["typ"], row["unsure"], row["hw"]), ("Pro", False, "ESP32"))

    def test_failed_chip_check_asks_only_at_ch340_or_ftdi(self):
        self.rows(self.M02.BOARD_ESP32)
        self.assertTrue(self.form._no_esp32_found({"dev": "COM3"}, False))
        self.assertFalse(self.form._no_esp32_found({"dev": "COM3"}, True))
        self.assertFalse(self.form._no_esp32_found({"dev": "COM4"}, False))

    def test_stored_unsure_port_is_checked_too(self):
        self.rows(self.M02.BOARD_ESP32)
        f = self.form
        for dev, unsure, want in (("COM3", True, True), ("COM4", False, False)):
            f._sel_dev = f._stored_port = dev
            self.assertEqual(f._needs_chip_check({"dev": dev, "typ": "Pro", "unsure": unsure}), want, dev)

    @contextlib.contextmanager
    def window(self, order):
        """Wartefenster ohne Oberfläche: order sammelt Öffnen und Schließen"""
        from _web import web_dialogs as WD
        with mock.patch.object(WD, "bridge_usable", return_value=True), mock.patch.object(WD, "show_busy", side_effect=lambda *a: order.append("show") or "h"), \
             mock.patch.object(WD, "hide_busy", side_effect=lambda h: order.append("hide " + h)):
            yield

    def test_chip_check_runs_under_a_modal_window(self):
        from _web import web_serial as WS, web_dialogs as WD
        import proggen.M07_COM_Port_New as M07New, proggen.M28_Diverse as M28, serial_transport as ST
        from headless import headless_usb_detect as UD
        order = []
        check = lambda *a, **k: order.append("check") or "ESP32"
        with self.window(order), mock.patch.object(M07New, "Query_ESP32_Chip", side_effect=check, create=True), \
             mock.patch.object(ST, "locked_call", side_effect=check), mock.patch.object(M28, "Is_PlatformIO", return_value=False), mock.patch.object(UD, "set_verified_chip"), \
             mock.patch.object(M07New, "Query_Nano_Bootloader", return_value=None):
            self.assertTrue(WS.verify_esp32_chip("COM3"))
        self.assertEqual(order, ["show", "check", "hide h"])
        WS._CHIP_CHECKED.discard("COM3")

    def test_window_does_not_wait_for_a_blocked_page(self):  # v1.02
        """Die Prüfung läuft auch unter der Verbindungssperre. Wartet die Oberfläche gerade darauf, darf das Wartefenster die Prüfung nicht aufhalten."""
        import asyncio
        import threading
        from _web import web_dialogs as WD
        loop, done = asyncio.new_event_loop(), threading.Event()  # läuft nicht: wie eine Oberfläche, die auf eine Sperre wartet
        bridge = WD.set_bridge(loop, mock.MagicMock())

        def work():
            with WD.busy_window("Text", "Titel"):
                pass
            done.set()

        try:
            threading.Thread(target=WD.in_own_context(work), daemon=True).start()
            self.assertTrue(done.wait(5), "busy_window wartet auf die Oberfläche")
        finally:
            WD.clear_bridge(bridge)
            loop.run_until_complete(asyncio.sleep(0.05))
            loop.close()

    def test_nano_bootloader_is_asked_before_esptool(self):
        from _web import web_serial as WS
        import proggen.M07_COM_Port_New as M07New, serial_transport as ST
        with mock.patch.object(M07New, "Query_ESP32_Chip", return_value="", create=True), mock.patch.object(M07New, "Query_Nano_Bootloader", return_value="nano") as ask, \
             mock.patch.object(ST, "locked_call") as esptool:
            self.assertFalse(WS.verify_esp32_chip("COM3"))
        ask.assert_called_once_with("COM3")
        esptool.assert_not_called()
        from headless import headless_usb_detect as UD
        self.addCleanup(UD.set_verified_chip, "COM3", "")
        UD.set_verified_chip("COM3", "AM328")  # die Abfrage ist hier ersetzt: sie trägt den Typ sonst selbst ein
        self.assertTrue(UD.is_nano("COM3"))
        self.rows(self.M02.BOARD_ESP32)
        self.assertNotIn("COM3", self.rows(self.M02.BOARD_ESP32))
        self.assertEqual(self.rows(self.M02.BOARD_NANO_NEW)["COM3"]["shown"], "Nano")
        WS._CHIP_CHECKED.discard("COM3")

    def test_nano_check_after_ok_runs_under_a_modal_window(self):
        from _web import web_dialogs as WD
        import proggen.M07_COM_Port_New as M07New
        order = []
        with self.window(order), mock.patch.object(M07New, "Query_Nano_Bootloader", side_effect=lambda d: order.append("check")):
            self.form._check_bootloader("COM3")
        self.assertEqual(order, ["show", "check", "hide h"])

    def test_bootloader_answer_stores_the_type(self):
        import proggen.M07_COM_Port_New as M07New, proggen.M07_COM_Port as M07
        from headless import headless_usb_detect as UD
        self.addCleanup(UD.set_verified_chip, "COM3", "")
        with mock.patch.object(M07, "Get_Arduino_Baudrate", return_value=115200), mock.patch.object(M07, "Get_Last_Detect_Info", return_value=("", 0x1E950F)), \
             mock.patch.object(M07New, "_Main_Connection", return_value=(None, None)):
            self.assertTrue(M07New.Query_Nano_Bootloader("COM3"))
        self.assertTrue(UD.is_nano("COM3"))

    def test_detected_esp32_is_stored_and_no_nano_anymore(self):
        from headless import headless_usb_detect as UD
        self.addCleanup(UD.set_verified_chip, "COM3", "")
        UD.set_verified_chip("COM3", "ESP32")
        self.assertNotIn("COM3", self.rows(self.M02.BOARD_NANO_NEW))
        row = self.rows(self.M02.BOARD_ESP32)["COM3"]
        self.assertEqual((row["shown"], row["unsure"]), ("ESP32", False))
        UD.set_verified_chip("COM3", "ESP32", assumed=True)  # nur vom Anwender bestätigt: die Plattform bleibt offen
        self.assertEqual(UD.detected_platform("COM3"), "")
        self.assertIn("COM3", self.rows(self.M02.BOARD_NANO_NEW))

    def test_firmware_answer_decides(self):
        rows = self.rows(self.M02.BOARD_ESP32, {"COM3": NANO_ANSWER, "COM6": ESP_ANSWER})
        self.assertEqual(set(rows), {"COM4", "COM6"})                                   # der Nano am CH340 ist weg
        self.assertEqual((rows["COM6"]["shown"], rows["COM6"]["unsure"]), ("LichtMaschine", False))
        rows = self.rows(self.M02.BOARD_NANO_NEW, {"COM3": NANO_ANSWER, "COM6": ESP_ANSWER})
        self.assertEqual(set(rows), {"COM3", "COM7"})                                   # der ESP32 am FTDI ist weg
        self.assertEqual((rows["COM3"]["shown"], rows["COM3"]["typ"]), ("LichtMaschine", "Classic"))

    def test_nano_sheet_still_selects_the_ch340(self):
        self.ports = [CH340]
        rows = self.rows(self.M02.BOARD_NANO_NEW)
        self.assertEqual((rows["COM3"]["typ"], rows["COM3"]["unsure"], self.form._sel_dev), ("Classic", False, "COM3"))

    def test_confirmed_chip_is_shown(self):
        UD.set_verified_chip("COM3", "ESP32")
        self.assertEqual(self.rows(self.M02.BOARD_ESP32)["COM3"]["shown"], "ESP32")

    def test_chip_check_at_ok_only_for_the_esp32_sheet(self):
        rows = self.rows(self.M02.BOARD_ESP32)
        self.form._sel_dev = "COM3"
        self.assertTrue(self.form._needs_chip_check(rows["COM3"]))
        self.assertFalse(self.form._needs_bootloader(rows["COM3"]))
        rows = self.rows(self.M02.BOARD_NANO_NEW)
        self.form._sel_dev = "COM3"
        self.assertFalse(self.form._needs_chip_check(rows["COM3"]))

    def test_type_question_offers_both_platforms(self):
        self.form._show_unknown = True
        rows = self.rows(self.M02.BOARD_PICO)
        self.assertTrue(self.form._is_other_type(rows["COM3"]))
        self.assertLessEqual({"Classic", "Pro"}, {m for _k, _n, m in self.form._type_options("COM3")})
        self.assertNotIn("Pro", {m for _k, _n, m in self.form._type_options("COM7")})
        self.form._info = {"COM3": (0, NANO_ANSWER, 1)}
        self.assertNotIn("Pro", {m for _k, _n, m in self.form._type_options("COM3")})

    def test_silent_port_is_asked_both_ways(self):
        self.rows(self.M02.BOARD_ESP32)
        calls = []
        with mock.patch.object(self.M07New, "Query_Info", lambda dev, board, with_cfg=True, first=False: calls.append((dev, board)) or (None, None)), \
             mock.patch.object(self.M07New, "Query_Nano_Device", lambda dev, first=False: calls.append((dev, "nano")) or ({"ver": "3.6.0"} if dev == "COM3" else None, None)):
            for dev, board in (("COM3", "esp32"), ("COM4", "esp32"), ("COM6", "nano")):
                self.form._info_one(dev, board)
        self.assertEqual(calls, [("COM3", "esp32"), ("COM3", "nano"), ("COM4", "esp32"), ("COM6", "nano"), ("COM6", "esp32")])
        self.assertEqual(self.form._info["COM3"][1]["kind"], "nano")

    def test_blocked_port_is_asked_once(self):
        self.rows(self.M02.BOARD_ESP32)
        calls = []
        with mock.patch.object(self.M07New, "BLOCKED_PORTS", {"COM3"}), mock.patch.object(self.M07New, "Query_Info", lambda *a, **k: calls.append(a) or (None, None)):
            self.form._info_one("COM3", "esp32")
        self.assertEqual(len(calls), 1)


class SheetChecks(Base):
    def test_port_type_for(self):
        F = self.M07.Port_Type_For
        self.assertEqual([F(CH340, t) for t in ("Nano", "ESP32", "Pico")], ["Nano", "ESP32", "Nano"])
        self.assertEqual([F(CP210X, t) for t in ("Nano", "ESP32")], ["ESP32", "ESP32"])
        with mock.patch.dict(self.M07.SERVO_PORTS, {"COM3": "1"}):
            self.assertEqual(F(CH340, "ESP32"), "Servo")

    def test_port_of_the_sheet_is_accepted_without_dialog(self):
        for board, want in ((self.M02.BOARD_ESP32, 0), (self.M02.BOARD_NANO_NEW, 0), (self.M02.BOARD_PICO, 1)):
            self.sheet(board, "COM3")
            self.wb.ActiveSheet._port_type_checked = set()
            with mock.patch.object(self.M07New, "USB_Port_Dialog", return_value=False) as dialog:
                self.assertEqual(self.M07.Check_Port_Type_Once(self.M25.COMPort_COL), not want)
            self.assertEqual(dialog.call_count, want, board)
        self.wb.ActiveSheet._port_type_checked = set()

    def test_upload_check_finds_the_port(self):
        self.assertTrue(self.M07.Check_If_Port_is_Available("COM3", self.M02.HT_ESP32))
        self.assertFalse(self.M07.Check_If_Port_is_Available("COM7", self.M02.HT_ESP32))
        self.assertFalse(self.M07.Check_If_Port_is_Available("COM3", self.M02.HT_PICO))

    def test_missing_port_is_not_replaced_by_an_unsure_one(self):
        self.ports = [CH340]
        self.sheet(self.M02.BOARD_ESP32, "COM99")
        self.assertEqual(self.M07.Ensure_Existing_USB_Port(self.M25.COMPort_COL), "")

    def test_type_lock_before_upload(self):
        self.ports.append(CH9102)
        for board, com, ok in ((self.M02.BOARD_ESP32, "COM3", True), (self.M02.BOARD_NANO_NEW, "COM3", True), (self.M02.BOARD_NANO_NEW, "COM8", True), (self.M02.BOARD_ESP32, "COM8", True),
                               (self.M02.BOARD_NANO_NEW, "COM4", False), (self.M02.BOARD_PICO, "COM3", False)):
            self.sheet(board, com)
            self.assertEqual(self.M08.Check_Device_Type_For_Sheet(), ok, (board, com))

    def test_upload_failed_names_possible_esp32(self):
        output = "Serial port COM4\nConnecting....\nA fatal error occurred: Failed to connect to ESP32: No serial data received.\n"
        text = self.M08.ESP32_Connect_Hints(output)
        self.assertIn("COM3, COM6", text)
        self.assertIn("nicht bestätigt", text)
        self.assertNotIn("Weiterer ESP32", text)
        self.assertNotIn("COM7", text)
        self.assertNotIn("#1#", text)

    def test_chip_check_needs_an_esp32_sheet(self):
        from _web import web_serial as WS
        from serial.tools import list_ports
        with mock.patch.object(list_ports, "comports", lambda include_links=False: list(self.ports)), mock.patch.object(WS, "_CHIP_CHECKED", set()), mock.patch.object(UD, "S3_PROVIDER", None):
            for board, want in ((self.M02.BOARD_ESP32, [True, True, False]), (self.M02.BOARD_NANO_NEW, [False, True, False])):
                self.sheet(board, "")
                self.assertEqual([WS.chip_check_needed(d) for d in ("COM3", "COM4", "COM7")], want, board)

    def test_search_takes_only_the_own_unsure_port(self):
        from _web.main.connection import __dict__ as names
        from serial.tools import list_ports
        cls = next(c for c in names.values() if isinstance(c, type) and hasattr(c, "_search_lichtmaschine"))
        search = lambda own, want: cls._search_lichtmaschine(mock.MagicMock(), own, "", want)
        with mock.patch.object(list_ports, "comports", lambda include_links=False: [CH340, PICO]):
            self.assertEqual(search("COM3", "ESP32"), ("COM3", "ESP32"))
            self.assertIsNone(search("", "ESP32"))
            self.assertEqual(search("", "Nano"), ("COM3", "Nano"))


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    unittest.main()
