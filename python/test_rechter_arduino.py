# Datei-Version: 1.01 (2026-12-31) - test_rechter_arduino.py
# ----------------------------------------------------------------------------------------------
# Name:           test_rechter_arduino.py
# Path:           test_rechter_arduino.py
# Version:        1.01
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-31  Issue 535, 6.7: rechter Arduino DCC 1.63. Zeilen mit '# v1.01'
#   1.00  2026-12-26  Neu: Firmware-Version des rechten Arduino abfragen, bewerten, Aktualisieren anbieten
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_rechter_arduino.py

Benutzt die echten Funktionen (web_serial, serial_transport, headless_right_arduino, M08_ARDUINO mit der echten Arbeitsmappe, _web/main/connection.py) und die ausgelieferten Hex-Dateien.
Ersetzt werden der serielle Anschluss (Ersatz aus test_single_connection.py, hier mit LichtMaschine und rechtem Arduino), der Dialog und das Hochladen selbst.
Nicht geprüft: echte Hardware, Browser."""
import asyncio
import os
import re
import sys
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from headless import headless_tempdir  # noqa: E402
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")

import test_single_connection as TSC  # noqa: E402  Ersatzanschluss und kleinster Controller
import serial_transport as ST  # noqa: E402
from headless import headless_right_arduino as RA  # noqa: E402

FIRMWARE = os.path.join(ROOT, "libraries", "MobaLedLib", "firmware")
HEX = {"DCC": "23_A.DCC_Interface", "SX": "23_A.Selectrix_Interface", "LN": "23_A.LNet_Interface"}
NANO = b"#?LEDs_AutoProg Ver 3: AM328(DE) 3.5.0-L3 26.12.26 09:22,26\r\n"


class Nano(TSC.FakeSerial):
    """LichtMaschine (Nano) mit rechtem Arduino: right = seine Meldung oder b'' (alte Firmware oder keiner), led_new = LichtMaschine gibt '!' Zeilen weiter,
    deaf = so viele Breaks überhört er. log: gesendete Zeichen und Breaks in ihrer Reihenfolge."""
    # right, led_new, deaf, start = b"!DCC 1.62", True, 0, NANO  # v1.01 (entfallen)
    right, led_new, deaf, start = b"!DCC 1.63", True, 0, NANO  # v1.01
    log, breaks = [], 0
    _break = False

    def write(self, data):
        type(self).log.append(bytes(data))
        self._line = getattr(self, "_line", b"") + bytes(data)
        if b"#?" in self._line:
            self._line = b""
            self._buf.extend(self.start)
        if self._line.endswith(b"\n"):
            m = re.search(rb"![^\n]{8}\n$", self._line)
            if m and self.led_new:
                self._buf.extend(m[0].strip() + b"\r\n")
            self._line = b""
        return len(data)

    @property
    def break_condition(self):
        return self._break

    @break_condition.setter
    def break_condition(self, on):
        cls = type(self)
        cls.log.append("break an" if on else "break aus")
        if self._break and not on:
            cls.breaks += 1
            if self.right and self.led_new and cls.breaks > self.deaf:
                self._buf.extend(self.right + b"\r\n")
        self._break = on


class Query(unittest.TestCase):
    def setUp(self):
        Nano.log, Nano.breaks = [], 0
        TSC.WORLD.__init__()
        # for name, value in (("right", b"!DCC 1.62"), ("led_new", True), ("deaf", 0), ("start", NANO)):  # v1.01 (entfallen)
        for name, value in (("right", b"!DCC 1.63"), ("led_new", True), ("deaf", 0), ("start", NANO)):  # v1.01
            setattr(Nano, name, value)
        p = mock.patch.object(TSC.fake_serial, "Serial", Nano)
        p.start()
        self.addCleanup(p.stop)
        self.c = TSC.Ctl()
        self.addCleanup(self.c.disconnect)

    def test_version_is_read_once_per_port(self):
        self.assertTrue(self.c.connect(port="COM7"))
        # self.assertEqual(self.c.right_arduino, RA.Found(RA.VERSION, "DCC", "1.62"))  # v1.01 (entfallen)
        self.assertEqual(self.c.right_arduino, RA.Found(RA.VERSION, "DCC", "1.63"))  # v1.01
        # self.assertEqual(self.c.take_right_arduino().text, "DCC 1.62")  # v1.01 (entfallen)
        self.assertEqual(self.c.take_right_arduino().text, "DCC 1.63")  # v1.01
        self.assertIsNone(self.c.take_right_arduino())
        self.assertEqual(Nano.breaks, 1)
        self.c.disconnect()
        self.assertTrue(self.c.connect(port="COM7"))
        self.assertEqual(Nano.breaks, 1)                          # bekannt, nicht noch einmal gefragt
        # self.assertEqual(self.c.right_arduino.text, "DCC 1.62")  # v1.01 (entfallen)
        self.assertEqual(self.c.right_arduino.text, "DCC 1.63")  # v1.01
        self.assertIsNone(self.c.take_right_arduino())
        self.c.disconnect()
        self.c.forget_right_arduino()
        self.c.connect(port="COM7")
        self.assertEqual(Nano.breaks, 2)

    def test_other_protocols(self):
        for line, typ in ((b"!SX  1.60", "SX"), (b"!LN  1.30", "LN")):
            Nano.right = line
            self.c.forget_right_arduino()
            self.c.connect(port="COM7")
            self.assertEqual(self.c.right_arduino.type, typ)
            self.c.disconnect()

    def test_missed_break_is_repeated(self):
        Nano.deaf = 2                                             # die Zentrale schickt gerade viele Befehle
        self.c.connect(port="COM7")
        # self.assertEqual((Nano.breaks, self.c.right_arduino.text), (3, "DCC 1.62"))  # v1.01 (entfallen)
        self.assertEqual((Nano.breaks, self.c.right_arduino.text), (3, "DCC 1.63"))  # v1.01

    def test_old_right_arduino_gives_no_answer(self):
        Nano.right = b""
        self.assertTrue(self.c.connect(port="COM7"))              # die Verbindung selbst bleibt gut
        self.assertTrue(self.c.is_connection_open())
        self.assertEqual(self.c.take_right_arduino().state, RA.NO_ANSWER)
        self.assertEqual(Nano.breaks, RA.BREAK_TRIES)

    def test_old_led_firmware_is_not_blamed_on_the_right_one(self):
        Nano.led_new = False
        self.c.connect(port="COM7")
        self.assertEqual(self.c.take_right_arduino().state, RA.LED_OLD)
        self.assertEqual(Nano.breaks, 0)
        self.c.disconnect()
        Nano.led_new = True                                       # die LichtMaschine wurde neu programmiert: jetzt wird gefragt
        self.c.connect(port="COM7")
        # self.assertEqual(self.c.take_right_arduino().text, "DCC 1.62")  # v1.01 (entfallen)
        self.assertEqual(self.c.take_right_arduino().text, "DCC 1.63")  # v1.01

    def test_other_boards_and_monitor_are_not_asked(self):
        for start in (b"#?LEDs_AutoProg Ver 3: PICO 3.5.0-L3 26.11.26 09:22,26\r\n", b"#?LEDs_AutoProg Ver 3: ESP32 3.5.0-L3 26.11.26 09:22,26\r\n"):
            Nano.start = start
            self.c.connect(port="COM7")
            self.assertIsNone(self.c.take_right_arduino())
            self.c.disconnect()
        Nano.start = NANO
        self.assertTrue(self.c.connect_monitor("COM7"))
        self.assertIsNone(self.c.take_right_arduino())
        self.assertFalse([x for x in Nano.log if isinstance(x, str) or b"!" in x])

    def test_can_is_not_asked_until_the_protocol_changes(self):
        needed = [False]                                          # Blatt CAN
        self.c.right_arduino_wanted = lambda: needed[0]
        self.c.connect(port="COM7")
        self.assertEqual((Nano.breaks, self.c.right_arduino, self.c.take_right_arduino()), (0, None, None))
        self.assertFalse([x for x in Nano.log if isinstance(x, bytes) and b"!" in x])
        needed[0] = True                                          # in den Optionen auf DCC umgestellt
        self.c.recheck_right_arduino()
        self.assertTrue(self.c.right_arduino_recheck)
        self.c.query_right_arduino_again()
        # self.assertEqual(self.c.take_right_arduino().text, "DCC 1.62")  # v1.01 (entfallen)
        self.assertEqual(self.c.take_right_arduino().text, "DCC 1.63")  # v1.01
        needed[0] = False                                         # und zurück auf CAN
        self.c.recheck_right_arduino()
        self.c.query_right_arduino_again()
        self.assertEqual((Nano.breaks, self.c.right_arduino, self.c.take_right_arduino()), (1, None, None))

    def test_recheck_without_connection_waits_for_the_next_one(self):
        self.c.connect(port="COM7")
        self.c.disconnect()
        self.c.recheck_right_arduino()
        self.c.query_right_arduino_again()
        self.assertEqual(Nano.breaks, 1)
        self.c.connect(port="COM7")
        self.assertEqual(Nano.breaks, 2)

    def test_nothing_is_sent_during_break(self):
        self.c.connect(port="COM7")
        self.c.send_break(0.03, 0.02)
        self.c.send_to_ARDUINO("@ 319 00 01\n")
        self.c._wait_sent(3)
        for i, entry in enumerate(Nano.log):
            if entry == "break an":
                self.assertEqual(Nano.log[i + 1], "break aus")

    def test_line_is_released_after_an_error(self):
        port = Nano()
        port.is_open = True

        def broken(_):
            raise OSError("weg")
        with self.assertRaises(OSError):
            ST.write_item(ST.TxItem(port, "", break_time=0.05), sleep=broken)
        self.assertFalse(port.break_condition)


class HexFiles(unittest.TestCase):
    def test_every_shipped_file_has_its_version(self):
        for typ, name in HEX.items():
            plain = RA.hex_version(os.path.join(FIRMWARE, name + ".hex"))
            self.assertIsNotNone(plain, name)
            self.assertEqual(plain.type, typ)

    def test_dcc_file_matches_its_source(self):
        with open(os.path.join(ROOT, "libraries", "MobaLedLib", "examples", HEX["DCC"], HEX["DCC"] + ".ino"), encoding="latin-1") as f:
            source = re.search(r'#define SKETCH_VERSION "([\d.]+)"', f.read())[1]
        self.assertEqual(RA.hex_version(os.path.join(FIRMWARE, HEX["DCC"] + ".hex")).version, source)

    def test_file_without_version(self):
        self.assertIsNone(RA.hex_version(os.path.join(FIRMWARE, "03.ArduinoISP.hex")))
        self.assertIsNone(RA.hex_version(os.path.join(FIRMWARE, "gibt_es_nicht.hex")))

    def test_rate(self):
        # want = RA.Found(RA.VERSION, "DCC", "1.62")  # v1.01 (entfallen)
        want = RA.Found(RA.VERSION, "DCC", "1.63")  # v1.01
        # for typ, ver, result in (("DCC", "1.62", RA.OK), ("DCC", "1.61", RA.OUTDATED), ("DCC", "2.00", RA.OK), ("SX", "1.62", RA.WRONG_TYPE)):  # v1.01 (entfallen)
        for typ, ver, result in (("DCC", "1.63", RA.OK), ("DCC", "1.61", RA.OUTDATED), ("DCC", "2.00", RA.OK), ("SX", "1.63", RA.WRONG_TYPE)):  # v1.01
            self.assertEqual(RA.rate(RA.Found(RA.VERSION, typ, ver), want), result)
        # for line in ("!DCC 1.6", "x!DCC 1.62", "!CAN 1.00", RA.PROBE, "", None):  # v1.01 (entfallen)
        for line in ("!DCC 1.6", "x!DCC 1.63", "!CAN 1.00", RA.PROBE, "", None):  # v1.01
            self.assertIsNone(RA.parse_line(line))


class Workbook(unittest.TestCase):
    """Bewertung und Aktualisieren mit der echten Arbeitsmappe"""
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        cls.ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        cls.ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(cls.ctrl).workbook
        import proggen.M02_Public as M02
        import proggen.M08_ARDUINO as M08
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as P01
        cls.M02, cls.M08, cls.M25, cls.M28, cls.P01 = M02, M08, M25, M28, P01

    def setUp(self):
        p = mock.patch.object(self.M28, "Is_PlatformIO", lambda: True)
        p.start()
        self.addCleanup(p.stop)

    def sheet(self, page, address="", active="*"):
        ws = next(w for w in self.wb.sheets if w.Name == page)
        ws.Activate()
        self.M25.Make_sure_that_Col_Variables_match()
        self.assertEqual(self.M25.Page_ID, page)
        from proggen import M30_Tools as M30
        for r in range(self.M02.FirstDat_Row, M30.LastUsedRow() + 2):
            self.P01.CellDict[r, self.M25.Get_Address_Col()] = ""
        self.P01.Application.EnableEvents = False                 # sonst öffnet eine neue DCC Adresse den Dialog für den Typ und wird ohne Browser wieder gelöscht
        self.addCleanup(setattr, self.P01.Application, "EnableEvents", True)
        self.P01.CellDict[self.M02.FirstDat_Row, self.M02.Enable_Col] = active
        self.P01.CellDict[self.M02.FirstDat_Row, self.M25.Get_Address_Col()] = address

    def expected(self, typ):
        return RA.hex_version(os.path.join(FIRMWARE, HEX[typ] + ".hex"))

    def test_rating_for_each_sheet(self):
        for page, typ in RA.TYPES.items():
            self.sheet(page, "5")
            want = self.expected(typ)._replace(mode="A" if typ == "DCC" else "")  # DCC: Variante wie eingestellt, Vorgabe GEN_AUTOMATIC
            self.assertIsNone(self.M08.Right_Arduino_Problem(want), page)
            if typ == "DCC":
                self.assertIn("Automatisch", self.M08.Right_Arduino_Problem(want._replace(mode="N"))[1])
            key, text = self.M08.Right_Arduino_Problem(want._replace(version="0.90"))
            self.assertIn(want.version, text)
            self.assertIn("0.90", text)
            other = "SX" if typ != "SX" else "DCC"
            self.assertIn(RA.page_of(other), self.M08.Right_Arduino_Problem(self.expected(other))[1])
            self.assertIn(want.version, self.M08.Right_Arduino_Problem(RA.Found(RA.NO_ANSWER))[1])
            self.assertEqual(self.M08.Right_Arduino_Problem(RA.Found(RA.LED_OLD))[0], RA.LED_OLD)

    def test_no_answer_without_addresses_is_fine(self):
        for address, active in (("", "*"), ("5", ""), ("Taster D1", "*")):
            self.sheet("DCC", address, active)
            self.assertIsNone(self.M08.Right_Arduino_Problem(RA.Found(RA.NO_ANSWER)), (address, active))
        self.assertIsNotNone(self.M08.Right_Arduino_Problem(RA.Found(RA.VERSION, "SX", "1.60")))   # falsches Programm: der Arduino ist da

    def test_can_and_arduino_ide_are_not_checked(self):
        self.sheet("CAN", "5")
        self.assertIsNone(self.M08.Right_Arduino_Problem(RA.Found(RA.NO_ANSWER)))
        self.sheet("DCC", "5")
        with mock.patch.object(self.M28, "Is_PlatformIO", lambda: False):
            self.assertIsNone(self.M08.Right_Arduino_Problem(RA.Found(RA.NO_ANSWER)))

    def offer(self, pressed, upload=True, left="COM21", right="COM16", cable=True):
        """(Ergebnis, Aufrufe des Dialogs, Aufrufe des Hochladens)"""
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPort_COL] = left
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.COMPrtR_COL] = right
        dialogs, uploads = [], []

        def show(*args, **_):
            dialogs.append(args)
            return (pressed if len(dialogs) == 1 else 3 if cable else 2), ""

        def compile_(ino, col, opt, src, **kw):
            uploads.append((ino, col, kw.get("HexFile", "")))
            return upload
        F00 = self.M08.F00
        with mock.patch.object(F00, "Select_COM_Port_UserForm", types.SimpleNamespace(ShowDialog=show), create=True), \
                mock.patch.object(F00, "UserForm_ConfirmLicense", types.SimpleNamespace(ShowForm=lambda: True), create=True), \
                mock.patch.object(self.M08, "Compile_and_Upload_Prog_to_Arduino", compile_), \
                mock.patch.object(self.M08.M07, "Force_Port_Dialog", lambda col: None), \
                mock.patch("headless.headless_ports.is_present", lambda port: True):
            return self.M08.Offer_Right_Arduino_Update("Grund"), dialogs, uploads

    def test_sheet_without_right_arduino_is_not_ignored(self):
        self.sheet("DCC", "5")
        with mock.patch.object(self.M08.M30, "Get_Current_Platform_Bool", lambda name, *a: False):  # ESP32, Pico
            result, dialogs, uploads = self.offer(3)
        self.assertEqual((result, dialogs, uploads), ("not_needed", [], []))

    def test_ignore_uploads_nothing(self):
        self.sheet("DCC", "5")
        result, dialogs, uploads = self.offer(3)
        self.assertEqual((result, len(dialogs), uploads), ("ignored", 1, []))
        self.assertTrue(dialogs[0][2].startswith("Grund\n\n"))
        self.assertEqual(dialogs[0][4], "I Installieren; ; G Ignorieren")

    def test_closing_the_dialog_is_ignore(self):
        self.sheet("DCC", "5")
        self.assertEqual(self.offer(2)[0], "ignored")             # kein EndProg (Meldung 'Makro wurde beendet')

    def test_install_uses_the_existing_upload(self):
        for page, typ in RA.TYPES.items():
            self.sheet(page, "5")
            result, dialogs, uploads = self.offer(1)
            self.assertEqual((result, len(dialogs)), ("ok", 2))        # Angebot, dann der Hinweis zum USB-Kabel
            self.assertIn("USB-Kabel an den rechten Arduino", dialogs[1][2])
            self.assertEqual(uploads[0][1], self.M25.COMPrtR_COL)
            self.assertEqual(os.path.basename(uploads[0][2]), HEX[typ] + (".AUTOMATIC" if typ == "DCC" else "") + ".hex")  # DCC: Variante nach der Einstellung, Vorgabe GEN_AUTOMATIC
        self.assertEqual(self.offer(1, upload=False)[0], "failed")
        self.assertEqual(len(self.offer(1, right="COM21")[1]), 3)  # nur ein USB-Kabel: Hinweis zum Umstecken

    def test_cancel_at_the_cable_hint_uploads_nothing(self):
        self.sheet("DCC", "5")
        result, dialogs, uploads = self.offer(1, cable=False)
        self.assertEqual((result, len(dialogs), uploads), ("failed", 2, []))

    def test_version_line_in_the_options(self):
        import mlpyproggen.Prog_Generator as PG
        from _web.forms import options
        # for found, open_, part in ((RA.Found(RA.VERSION, "DCC", "1.62"), True, "DCC 1.62"), (RA.Found(RA.VERSION, "DCC", "1.62"), False, "unbekannt"),  # v1.01 (entfallen)
        for found, open_, part in ((RA.Found(RA.VERSION, "DCC", "1.63"), True, "DCC 1.63"), (RA.Found(RA.VERSION, "DCC", "1.63"), False, "unbekannt"),  # v1.01
                                   (RA.Found(RA.NO_ANSWER), True, "keine Antwort"), (RA.Found(RA.LED_OLD), True, "neu übertragen"), (None, True, "unbekannt")):
            ctrl = types.SimpleNamespace(right_arduino=found, is_connection_open=lambda open_=open_: open_)
            with mock.patch.object(PG, "global_controller", ctrl):
                self.assertIn(part, options.right_arduino_version_text())

    def test_release_mode_in_the_version_line(self):
        # self.assertEqual(RA.parse_line("!DCCA1.62"), RA.Found(RA.VERSION, "DCC", "1.62", "A"))  # v1.01 (entfallen)
        self.assertEqual(RA.parse_line("!DCCA1.63"), RA.Found(RA.VERSION, "DCC", "1.63", "A"))  # v1.01
        self.assertEqual(RA.parse_line("!SX  1.60"), RA.Found(RA.VERSION, "SX", "1.60", ""))
        # expected = RA.Found(RA.VERSION, "DCC", "1.62")  # v1.01 (entfallen)
        expected = RA.Found(RA.VERSION, "DCC", "1.63")  # v1.01
        for mode, wanted, rating in (("A", "A", RA.OK), ("O", "A", RA.WRONG_MODE), ("", "A", RA.WRONG_MODE), ("", "", RA.OK)):
            # self.assertEqual(RA.rate(RA.Found(RA.VERSION, "DCC", "1.62", mode), expected, wanted), rating, (mode, wanted))  # v1.01 (entfallen)
            self.assertEqual(RA.rate(RA.Found(RA.VERSION, "DCC", "1.63", mode), expected, wanted), rating, (mode, wanted))  # v1.01
        for value, mode in RA.RELEASE_MODES.items():
            name = self.M02.InoName_DCC.replace(".ino", self.M28.BUTTON_RELEASE_SUFFIX[value] + ".ino")
            with open(self.M08.Right_Arduino_Hex(name), encoding="ascii") as f:
                data = b"".join(bytes.fromhex(line.strip()[9:-2]) for line in f if line[7:9] == "00")
            # self.assertIn(("!DCC%s1.62\n" % mode).encode(), data, name)  # v1.01 (entfallen)
            self.assertIn(("!DCC%s1.63\n" % mode).encode(), data, name)  # v1.01

    def test_button_release_variant(self):
        M28, M25 = self.M28, self.M25
        stored = {}
        ctrl = types.SimpleNamespace(getConfigData=stored.get, setConfigData=stored.__setitem__, SaveConfigData=lambda: None)
        with mock.patch.object(M28, "_settings_controller", lambda: ctrl):
            with mock.patch.object(M25, "Page_ID", "DCC"):
                self.assertEqual(M28.Get_Button_Release_Option(), 2)          # Vorgabe GEN_AUTOMATIC
                for value in (1, 2, 3):
                    M28.Set_Button_Release_Option(value)
                    self.assertEqual(M28.Get_Button_Release_Option(), value)
                    name = self.M02.InoName_DCC.replace(".ino", M28.BUTTON_RELEASE_SUFFIX[value] + ".ino")
                    self.assertTrue(os.path.isfile(self.M08.Right_Arduino_Hex(name)), name)
            for page in ("Selectrix", "LNet"):
                with mock.patch.object(M25, "Page_ID", page):
                    self.assertEqual(M28.Get_Button_Release_Option(), 0)

    def test_old_question_is_unchanged(self):
        self.sheet("DCC", "5")
        seen = []
        with mock.patch.object(self.M08.F00, "Select_COM_Port_UserForm", types.SimpleNamespace(ShowDialog=lambda *a, **k: seen.append(a) or (3, "")), create=True):
            self.assertFalse(self.M08.Ask_To_Upload_the_Right_Arduino_Prog("Default_Button"))
        self.assertIn("rechten DCC Arduinos", seen[0][2])
        self.assertIn("Selectrix, LNet", seen[0][2])
        self.assertEqual(seen[0][4], "I Installieren; A Abbrechen; J Ja")

    def test_options_protocol_change_requests_the_check(self):
        import mlpyproggen.Prog_Generator as PG
        from _web.forms import options
        self.sheet("DCC")
        form = types.SimpleNamespace(_web_recheck_right_arduino=lambda: options.CUserForm_Options._web_recheck_right_arduino(form), _web_lnet_license=lambda: self.license)
        change = lambda old, new: options.CUserForm_Options._web_set_protocol(form, old, {"protocol": new})  # noqa: E731
        calls = []
        with mock.patch.object(PG, "global_controller", types.SimpleNamespace(recheck_right_arduino=lambda reconnect=None: calls.append(str(self.P01.Cells(self.M02.SH_VARS_ROW, self.M02.PAGE_ID_COL))))):
            self.license = False
            change("DCC", "LNet")                                 # Lizenz abgelehnt: nichts geändert, keine Prüfung
            self.assertEqual(calls, [])
            self.license = True
            change("DCC", "LNet")
            change("LNet", "CAN")
            change("CAN", "DCC")
            change("DCC", "Selectrix")                            # mit Umrechnung der Spalten
            change("Selectrix", "DCC")
        self.assertEqual(calls, ["LNet", "CAN", "DCC", "Selectrix", "DCC"])

    def test_translations(self):
        from _web import web_i18n
        self.sheet("DCC", "5")
        german = self.M08.Right_Arduino_Problem(RA.Found(RA.NO_ANSWER))[1]
        for n in range(1, 7):
            with web_i18n.use_language(n):
                text = self.M08.Right_Arduino_Problem(RA.Found(RA.NO_ANSWER))[1]
            self.assertNotEqual(text, german)
            # self.assertIn("1.62", text)  # v1.01 (entfallen)
            self.assertIn("1.63", text)  # v1.01
            self.assertIn("DCC", text)


class Page(unittest.TestCase):
    """Ablauf in der Oberfläche: _web/main/connection.py mit Ersatz für Seite, Meldung und M08"""
    def setUp(self):
        from _web.main import connection
        self.cfg, self.notes, self.restored, self.offers = {}, [], [], []
        self.open = True
        self.found, self.forgot = [], 0
        # self.answer, self.problem = "ignored", ("DCC 1.61 -> DCC 1.62", "veraltet")  # v1.01 (entfallen)
        self.answer, self.problem = "ignored", ("DCC 1.61 -> DCC 1.63", "veraltet")  # v1.01

        def forget():
            self.forgot += 1

        def run_command(func, label):
            async def run():
                func()
            return run
        self.stored = {}                                          # Inhalt der Datei
        self.queries = 0

        def again():
            self.queries += 1
            self.found.append(RA.Found(RA.NO_ANSWER))
        ctrl = types.SimpleNamespace(right_arduino_recheck=False, direct_mode_active=False, query_right_arduino_again=again, take_right_arduino=lambda: self.found.pop() if self.found else None, getConfigData=self.cfg.get, setConfigData=self.cfg.__setitem__,
                                     SaveConfigData=lambda: self.stored.update(self.cfg), forget_right_arduino=forget, is_connection_open=lambda: self.open)
        self.transfers = 0

        async def transfer_setup():
            self.transfers += 1
        self.page = types.SimpleNamespace(ctrl=ctrl, state={"busy": False, "ws": object()}, commands=types.SimpleNamespace(run_command=run_command), upload=types.SimpleNamespace(transfer_setup=transfer_setup))
        self.conn = connection.Connection(self.page)
        self.conn._open_connection = lambda: {"target": "COM21"}

        async def restore(before):
            self.restored.append(before)
        self.conn.restore_connection = restore

        async def io_bound(func, *args):
            return func(*args)

        async def no_wait(_):
            return None
        self.timers = []
        m08 = types.ModuleType("proggen.M08_ARDUINO")
        m08.Right_Arduino_Problem = lambda found: self.problem
        m08.Offer_Right_Arduino_Update = self.offer
        import proggen
        for p in (mock.patch.object(connection.ui, "timer", lambda _t, func, once: self.timers.append(func)), mock.patch.object(connection.ui, "notify", lambda text, **k: self.notes.append(text)),
                  mock.patch.object(connection.run, "io_bound", io_bound),
                  mock.patch.object(connection, "asyncio", types.SimpleNamespace(sleep=no_wait)),
                  mock.patch.dict(sys.modules, {"proggen.M08_ARDUINO": m08}), mock.patch.object(proggen, "M08_ARDUINO", m08, create=True)):
            p.start()
            self.addCleanup(p.stop)

    def offer(self, text):
        self.offers.append(text)
        if self.answer != "ignored":
            self.open = False                                     # das Hochladen trennt die Verbindung
        return self.answer

    def tick(self, state=RA.NO_ANSWER):
        self.found.append(RA.Found(state))
        self.conn.check_right_arduino()
        while self.timers:
            asyncio.run(self.timers.pop()())

    def test_ignored_is_remembered_until_something_changes(self):
        self.tick()
        self.assertEqual((self.offers, self.restored, self.open), (["veraltet"], [], True))
        # self.assertEqual(self.stored, {"RightArduinoIgnored": "DCC 1.61 -> DCC 1.62"})  # sofort in der Datei  # v1.01 (entfallen)
        self.assertEqual(self.stored, {"RightArduinoIgnored": "DCC 1.61 -> DCC 1.63"})  # sofort in der Datei  # v1.01
        self.conn.right_arduino_asked.clear()                     # nächster Programmstart
        self.tick()
        self.assertEqual(len(self.offers), 1)
        # self.problem = ("DCC 1.61 -> DCC 1.63", "neuer")  # v1.01 (entfallen)
        self.problem = ("DCC 1.61 -> DCC 1.64", "neuer")  # v1.01
        self.tick()
        self.assertEqual(self.offers, ["veraltet", "neuer"])

    def test_not_asked_means_not_ignored(self):
        self.answer = "not_needed"                                # das Blatt braucht keinen rechten Arduino, es kam keine Frage
        self.open = True
        self.tick()
        self.assertEqual((len(self.offers), self.stored, self.cfg, self.conn.right_arduino_asked), (1, {}, {}, set()))

    def test_only_the_active_window_takes_the_result(self):
        from _web import web_active_window as active
        active._windows.clear()
        self.addCleanup(active._windows.clear)
        mine, other = (types.SimpleNamespace(id=name, has_socket_connection=True) for name in ("mine", "other"))
        active.register(mine)
        active.register(other)
        self.page.client = mine
        active.touch(other)
        self.page.ctrl.right_arduino_recheck = True
        self.found.append(RA.Found(RA.NO_ANSWER))
        self.conn.check_right_arduino()
        self.assertEqual((len(self.found), self.timers, self.page.ctrl.right_arduino_recheck), (1, [], True))
        self.page.ctrl.right_arduino_recheck = False
        active.touch(mine)
        self.conn.check_right_arduino()
        self.assertEqual((len(self.found), len(self.timers)), (0, 1))

    def test_after_upload_reconnect_and_check_again(self):
        self.answer = "ok"
        self.tick()
        self.assertEqual((self.forgot, self.transfers, self.restored), (1, 1, [{"target": "COM21"}]))  # danach die LichtMaschine
        self.tick()                                               # immer noch derselbe Befund: nur ein Hinweis, keine Schleife
        self.assertEqual((len(self.offers), self.notes), (1, ["veraltet"]))

    def test_protocol_change_asks_again_even_if_ignored(self):
        self.tick()
        self.assertEqual(len(self.offers), 1)
        self.page.ctrl.right_arduino_recheck = True
        for _ in range(2):                                        # erster Takt: abfragen, zweiter Takt: bewerten
            self.conn.check_right_arduino()
            while self.timers:
                asyncio.run(self.timers.pop()())
        self.assertEqual((self.queries, len(self.offers)), (1, 2))

    def test_reconnects_after_the_upload_from_the_options(self):
        self.open = False                                         # die Geräteauswahl hat getrennt
        self.page.ctrl.right_arduino_recheck, self.page.ctrl.right_arduino_reconnect = True, "COM21"
        self.conn.check_right_arduino()
        with mock.patch("asyncio.sleep", new=mock.AsyncMock()):
            asyncio.run(self.timers.pop()())
        self.assertEqual((self.restored, self.queries, self.page.ctrl.right_arduino_reconnect), ([{"target": "COM21"}], 0, None))

    def test_protocol_change_waits_for_direct_mode(self):
        self.page.ctrl.right_arduino_recheck = self.page.ctrl.direct_mode_active = True
        self.conn.check_right_arduino()
        self.assertEqual((self.timers, self.page.ctrl.right_arduino_recheck), ([], True))

    def test_which_sheets_need_a_right_arduino(self):
        for page, wanted in (("DCC", True), ("Selectrix", True), ("LNet", True), ("CAN", False), ("None", False)):
            self.page.state["ws"] = types.SimpleNamespace(Cells=lambda r, c, page=page: types.SimpleNamespace(Value=page))
            self.assertEqual(self.conn.right_arduino_wanted(), wanted, page)

    def test_failed_upload_reconnects(self):
        self.answer = "failed"
        self.tick()
        self.assertEqual((self.forgot, self.transfers, len(self.restored), self.cfg), (0, 0, 1, {}))
        self.assertEqual(self.stored, self.cfg)                   # sofort gespeichert

    def test_led_old_is_one_hint(self):
        self.problem = (RA.LED_OLD, "zuerst die LichtMaschine")
        self.tick(RA.LED_OLD)
        self.tick(RA.LED_OLD)
        self.assertEqual((self.offers, self.notes), ([], ["zuerst die LichtMaschine"]))

    def test_everything_fine(self):
        self.problem = None
        self.tick()
        self.assertEqual((self.offers, self.notes, self.conn.right_arduino_running), ([], [], False))

    def test_waits_while_busy(self):
        self.page.state["busy"] = True
        self.found.append(RA.Found(RA.NO_ANSWER))
        self.conn.check_right_arduino()
        self.assertEqual((len(self.found), self.timers), (1, []))


if __name__ == "__main__":
    unittest.main()
