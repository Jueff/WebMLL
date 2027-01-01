# Datei-Version: 1.02 (2027-01-01) - test_geraetefehler.py
# ----------------------------------------------------------------------------------------------
# Name:           test_geraetefehler.py
# Path:           test_geraetefehler.py
# Version:        1.02
# Last Update:    2027-01-01
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2027-01-01  Hinweis auf den CH340-Treiber, Meldung beim Hochladen, gemerkter Fehler von DetectArduino. Zeilen mit '# v1.02'
#   1.01  2026-12-30  Läuft auch unter Linux (Module vor dem Umstellen von os.name laden)
#   1.00  2026-12-29  Neu (Issue 500): Meldet ein Gerät unter Windows einen Fehler, gilt der Anschluss nicht als von einem anderen Programm benutzt
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_geraetefehler.py

Geprüft werden die Auswertung der Windows-Fehlernummer (serial_transport), die Merker der Geräteauswahl (M07_COM_Port_New), Liste, Meldung und Zahl der Abfragen in der Geräteauswahl, die Meldung
beim Verbinden und das Warten auf den Pico. Ersetzt sind die Anschlussliste und das Öffnen; es wird kein Anschluss geöffnet. Nicht geprüft: Browser, echte Geräte."""
import os
import sys
import time
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from headless import headless_tempdir  # noqa: E402
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
import serial_transport as ST  # noqa: E402

NANO = types.SimpleNamespace(device="COM7", description="USB-SERIAL CH340 (COM7)", hwid="USB VID:PID=1A86:7523", vid=0x1A86, pid=0x7523, serial_number="", manufacturer="", product="")
LOG = "Cannot configure port, something went wrong. Original message: PermissionError(13, 'A device attached to the system is not functioning.', None, 31)"  # aus Issue 500


def pyserial_error(number, name="PermissionError", code=13):
    """Wie pyserial: der ursprüngliche Fehler steht nur im Text"""
    return OSError("could not open port 'COM7': %s(%d, 'Text, mit (Klammer), None, 5', None, %d)" % (name, code, number))


class KindTests(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(ST.os, "name", "nt")
        p.start()
        self.addCleanup(p.stop)

    def test_nummern(self):
        for number, kind in ((5, "busy"), (32, "busy"), (33, "busy"), (170, "busy"), (21, "device"), (22, "device"), (31, "device")):
            with self.subTest(number=number):
                self.assertEqual(ST.open_error_kind(pyserial_error(number)), kind)
                self.assertEqual(ST.windows_error_number(pyserial_error(number)), number)
        self.assertEqual(ST.open_error_kind(OSError(LOG)), "device")
        self.assertEqual(ST.open_error_kind(pyserial_error(121, "OSError", 22)), "device")
        self.assertEqual(ST.open_error_kind(pyserial_error(2, "FileNotFoundError", 2)), "missing")

    def test_ohne_nummer_wie_bisher(self):
        self.assertEqual([ST.open_error_kind(e) for e in (PermissionError(13, "Zugriff verweigert"), OSError("Access is denied"), OSError("x"))], ["busy", "busy", "other"])
        self.assertEqual(ST.windows_error_number(PermissionError(13, "Zugriff verweigert")), 0)

    @unittest.skipUnless(sys.platform == "win32", "nur unter Windows")
    def test_echte_windows_fehler(self):
        import ctypes
        for number, kind in ((5, "busy"), (31, "device"), (32, "busy")):
            error = ctypes.WinError(number)
            self.assertIsInstance(error, PermissionError)
            self.assertEqual([ST.open_error_kind(e) for e in (error, OSError("could not open port 'COM7': %r" % error), OSError(str(error)))], [kind] * 3)


class DialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import ExcelAPI.XLA_Application as P01
        import proggen.F00_mainbuttons as F00
        import proggen.M02_Public as M02
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        import proggen.M25_Columns as M25
        cls.F00, cls.M02, cls.M07, cls.M07New, cls.M25, cls.P01 = F00, M02, M07, M07New, M25, P01
        M25.Make_sure_that_Col_Variables_match()

    def patch(self, target, name, value):
        p = mock.patch.object(target, name, value)
        p.start()
        self.addCleanup(p.stop)

    def setUp(self):
        self.patch(ST.os, "name", "nt")
        self.patch(self.M07.portlist, "comports", lambda include_links=False: [NANO])
        self.addCleanup(self.M07New._Port_Opened, "COM7")
        for column, value in ((self.M25.BUILDOP_COL, self.M02.BOARD_NANO_NEW), (self.M25.COMPort_COL, "")):
            self.addCleanup(self.P01.CellDict.__setitem__, (self.M02.SH_VARS_ROW, column), str(self.P01.Cells(self.M02.SH_VARS_ROW, column).Value or ""))
            self.P01.CellDict[self.M02.SH_VARS_ROW, column] = value
        f = self.form = self.F00.Select_COM_Port_UserForm
        f._info_busy, f._ui, f.IsActive, f._info_queue, f._info_thread = set(), None, False, [], None
        f._info, f._boot, f._boot_busy, f._rows, f._sel_dev, f._prev_devs, f._old_comport = {}, {}, set(), [], None, None, None
        f._stored_port, f._show_unknown, f._fw_platform, f._sel_user, f._fw_mode = "", False, "", False, False

    def fail_open(self, number):
        self.M07New._Note_Open_Error("COM7", pyserial_error(number))

    def row(self, attempts=1, age=0):
        """Zeile der Liste nach attempts Abfragen ohne Antwort, die letzte vor age Sekunden; self.queue: neue Abfragen"""
        self.form._info = {"COM7": (time.monotonic() - age, None, attempts)}
        self.form._info_busy, self.form._info_queue = set(), []
        with mock.patch.object(self.form, "_info_thread", mock.Mock(is_alive=lambda: True)):  # keine Abfrage starten
            self.form._compute_new()
        return next(r for r in self.form._rows if r["dev"] == "COM7")

    def test_merker(self):
        N = self.M07New
        for number, expected in ((31, (False, 31)), (5, (True, None)), (22, (False, 22))):
            self.fail_open(number)
            self.assertEqual(("COM7" in N.BLOCKED_PORTS, N.DEVICE_ERROR_PORTS.get("COM7")), expected)
            self.assertIn("COM7", N.No_Access_Ports())
        N._Port_Opened("COM7")
        self.assertNotIn("COM7", N.No_Access_Ports())

    def test_liste_und_meldung(self):
        self.fail_open(31)
        self.assertEqual(self.row()["shown"], "Gerätefehler")
        self.assertEqual(self.form._info_version("COM7"), "")
        self.form._sel_dev = "COM7"
        text = self.form._blocked_text()
        self.assertIn("COM7", text)
        self.assertIn("31", text)
        self.assertNotIn("anderen Programm", text)
        self.fail_open(5)
        self.assertEqual(self.row()["shown"], "blockiert")
        self.assertIn("anderen Programm", self.form._blocked_text())

    def test_hoechstens_drei_abfragen(self):
        for number, attempts, asked in ((31, 2, True), (31, 3, False), (5, 3, True)):
            with self.subTest(number=number, attempts=attempts):
                self.fail_open(number)
                self.row(attempts, age=60)
                self.assertEqual("COM7" in self.form._info_busy, asked)


class ConnectTests(unittest.TestCase):
    def message(self, error):
        from _web import web_serial

        class Ctl(web_serial.SerialMixin):
            MacroDef, messages = None, []

            def getConfigData(self, _key):
                return ""

            def setConfigData(self, _key, _value):
                pass

            def set_connectstatusmessage(self, _text, fg="black"):
                pass

            def _open_serial(self, _module, _port):
                raise error

            def _msg(self, text, _title, _kind=16):
                self.messages.append(text)
                return 7
        ctl = Ctl()
        ctl._serial_init()
        import proggen.M07_COM_Port_New  # noqa: F401  # v1.01: vor dem Umstellen von os.name laden (Arbeitsmappe, pyserial), sonst scheitert der Test unter Linux
        import serial.tools.list_ports  # noqa: F401  # v1.01
        with mock.patch.object(ST.os, "name", "nt"), mock.patch("serial.tools.list_ports.comports", lambda include_links=False: [NANO]):
            self.assertFalse(ctl._connect("COM7"))
        self.assertEqual(len(ctl.messages), 1)
        return ctl.messages[0]

    def test_verbinden(self):
        text = self.message(OSError(LOG))
        self.assertIn("Windows-Fehler 31", text)
        self.assertNotIn("anderes Programm", text)
        self.assertIn("Vorheriger Treiber", text)  # v1.02: NANO ist ein CH340
        self.assertIn("anderes Programm", self.message(pyserial_error(5)))


class DriverTests(unittest.TestCase):  # v1.02
    """CH340 und Windows-Fehler 31: Treiber nennen; belegt (5) bleibt bei der bisherigen Meldung"""
    setUpClass = DialogTests.__dict__["setUpClass"]
    patch = DialogTests.patch

    def setUp(self):
        import proggen.M02a_Public as M02a
        import proggen.M07_COM_Port_New  # noqa: F401
        import proggen.M08_ARDUINO as M08
        from headless import headless_ports
        self.M08, self.HP = M08, headless_ports
        self.patch(ST.os, "name", "nt")
        self.patch(self.M07.portlist, "comports", lambda include_links=False: [NANO])
        self.patch(self.M07, "DETECT_RETRY_PAUSE", 0)
        self.patch(self.M07, "REOPEN_PAUSE_WIN", 0)
        self.patch(self.M07New, "Bootloader_From_Startmessage", lambda _port: None)
        self.patch(M02a, "Get_BoardTyp", lambda: "AM328")

    def test_hinweis_nur_bei_ch340_und_31(self):
        text = self.HP.device_error_text
        self.assertIn("Vorheriger Treiber", text("COM7", 31))
        self.assertIn("Vorheriger Treiber", text("COM7", 31, "1A86:7523"))
        for number, usb in ((22, "1A86:7523"), (31, "10C4:EA60"), (31, "1A86:55D4"), (31, "")):
            with self.subTest(number=number, usb=usb):
                self.assertNotIn("CH340", text("COM7", number, usb))
        self.assertNotIn("CH340", text("COM9", 31))               # Anschluss nicht in der Liste

    def upload_message(self, *errors):
        """Prüfung vor dem Hochladen, das Öffnen scheitert der Reihe nach mit errors (der letzte bleibt); liefert die Meldung"""
        queue = list(errors)

        def fail(*_a, **_k):
            raise queue.pop(0) if len(queue) > 1 else queue[0]
        row, column = self.M02.SH_VARS_ROW, self.M25.COMPort_COL
        for col, value in ((column, "COM7"), (self.M25.BUILDOP_COL, self.M02.BOARD_NANO_NEW)):
            self.addCleanup(self.P01.CellDict.__setitem__, (row, col), str(self.P01.Cells(row, col).Value or ""))
            self.P01.CellDict[row, col] = value
        with mock.patch.object(ST, "open_prepared", fail), mock.patch.object(self.P01, "MsgBoxLabelled", create=True, return_value=2) as box, \
                mock.patch.object(self.M08.PG.global_controller, "execute_upload", True, create=True):
            self.assertFalse(self.M08.Check_If_Arduino_could_be_programmed_and_set_Board_type(column, self.M25.BUILDOP_COL, "", 0)[0])
        box.assert_called_once()
        return box.call_args.args[0]

    def test_hochladen(self):
        text = self.upload_message(OSError(LOG))
        self.assertIn("Windows-Fehler 31", text)
        self.assertIn("Vorheriger Treiber", text)
        self.assertNotIn("anderen Programm", text)
        text = self.upload_message(pyserial_error(5))
        self.assertIn("anderen Programm", text)
        self.assertNotIn("CH340", text)

    def test_der_letzte_fehler_gilt(self):
        self.assertIn("anderen Programm", self.upload_message(OSError(LOG), pyserial_error(5)))
        self.assertIsNotNone(self.M07.Get_Last_Open_Error())
        with mock.patch.object(self.M07, "DetectArduino", return_value=(1, 0)):
            self.M07.Get_Arduino_Baudrate("COM7", 115200, 0, "")
        self.assertIsNone(self.M07.Get_Last_Open_Error())


class PicoTests(unittest.TestCase):
    def test_auf_das_laufwerk_warten(self):
        from headless import headless_pico
        with mock.patch.object(ST.os, "name", "nt"):
            headless_pico._raise_if_no_access(pyserial_error(31), "COM7")
            with self.assertRaises(RuntimeError):
                headless_pico._raise_if_no_access(pyserial_error(5), "COM7")


class TranslationTests(unittest.TestCase):
    def test_alle_sprachen(self):
        from _web import web_i18n
        from headless import headless_ports
        with web_i18n.use_language(0):
            german = headless_ports.device_error_text("COM7", 31)
        for n in range(1, 7):
            with web_i18n.use_language(n):
                text = headless_ports.device_error_text("COM7", 31)
                self.assertNotEqual(text, german)
                self.assertIn("COM7", text)
                hint = headless_ports.driver_hint("COM7", 31, "1A86:7523")  # v1.02
                self.assertIn("3.7", hint)  # v1.02
                self.assertNotIn("Wahrscheinlich", hint)  # v1.02
                self.assertNotEqual(web_i18n.tr("Gerätefehler"), "Gerätefehler")


if __name__ == "__main__":
    unittest.main()
