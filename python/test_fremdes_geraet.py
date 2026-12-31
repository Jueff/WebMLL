# Datei-Version: 1.01 (2026-12-29) - test_fremdes_geraet.py
# ----------------------------------------------------------------------------------------------
# Name:           test_fremdes_geraet.py
# Path:           test_fremdes_geraet.py
# Version:        1.01
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-29  Prüfschritte im Log-Fenster vor dem Hochladen, sie bleiben beim Kompilieren stehen
#   1.00  2026-12-29  Neu (Issue 501): Rückfrage, bevor die LichtMaschine ein anderes MobaLedLib-Gerät an einem Nano- oder Pico-Anschluss überschreibt
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_fremdes_geraet.py

Startet die echte Arbeitsmappe ohne Oberfläche (wie test_port_type_check.py) und prüft Check_If_Arduino_could_be_programmed_and_set_Board_type, Compile_and_Upload_Prog_to_Arduino und
headless_firmware_identity. Ersetzt sind die Abfrage am Anschluss, die Bootloader-Abfrage und die Dialoge. Nicht geprüft: echte Geräte, die Dialoge im Browser."""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from headless import headless_firmware_identity as identity  # noqa: E402

LM = {"ver": "3.5.0", "board": "AM328", "text": "LEDs_AutoProg Ver 3: ..."}
SVP = {"type": "SICHERUNGSVERTEILER", "platform": "SVP", "ver": "1.01", "hw": "AM328(DE)"}
YES, NO, CANCEL = 6, 7, 2                                       # anderes Gerät wählen, überschreiben, abbrechen
PICO = "--board rp2040:rp2040:rpipico"


class ForeignDeviceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.M02_Public as M02
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        import proggen.M08_ARDUINO as M08
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        cls.ctrl, cls.M02, cls.M07, cls.M07New, cls.M08, cls.M25, cls.M28 = ctrl, M02, M07, M07New, M08, M25, M28
        cls.ws = next(s for s in cls.wb.sheets if M28.Is_Data_Sheet(s))

    def patch(self, target, name, new):
        p = mock.patch.object(target, name, new)
        p.start()
        self.addCleanup(p.stop)
        return new

    def setUp(self):
        self.ws.Activate()
        self.M25.Col_from_Sheet = ""
        self.M25.Make_sure_that_Col_Variables_match(self.ws)
        self.row, self.col, self.build = self.M02.SH_VARS_ROW, self.M25.COMPort_COL, self.M25.BUILDOP_COL
        for column in (self.col, self.build, self.M25.COMPrtR_COL):
            self.addCleanup(self.ws.CellDict.__setitem__, (self.row, column), str(self.ws.Cells(self.row, column).Value or ""))
        self.ctrl.execute_upload = True
        self.nanos, self.infos = {}, {}                         # Anschluss -> Antwort
        self.nano_query = self.patch(self.M07New, "Query_Nano_Device", mock.Mock(side_effect=lambda port, **_k: self.nanos.get(port, (None, None))))
        self.info_query = self.patch(self.M07New, "Query_Info", mock.Mock(side_effect=lambda port, *_a, **_k: (None, self.infos.get(port))))
        self.patch(self.M07, "Check_USB_Port_with_Dialog", mock.Mock(side_effect=self.choose))
        self.patch(self.M07, "Check_If_Port_is_Available_And_Get_Name", lambda port, *_a: str(port))
        self.real_baud = self.M07.Get_Arduino_Baudrate
        self.baud = self.patch(self.M07, "Get_Arduino_Baudrate", mock.Mock(return_value=115200))
        self.change = self.patch(self.M28, "Change_Board_Typ", mock.Mock())
        self.patch(self.M08, "Nano_Bootloader_Check_Needed", lambda *_a: True)
        self.patch(self.M08, "Device_Type_Of_Port", lambda _port: "Nano")
        self.patch(self.M07, "REOPEN_PAUSE_WIN", 0)
        self.patch(self.M08.P01, "MsgBox", mock.Mock(return_value=1))
        self.ask = self.patch(self.M08.P01, "MsgBoxLabelled", mock.Mock(side_effect=AssertionError("unerwartete Rückfrage")))
        self.chosen = None                                      # Anschluss, den der Anwender in der Geräteauswahl wählt; None: abgebrochen
        self.sheet("COM6", self.M02.BOARD_NANO_OLD)

    def sheet(self, port, board):
        self.ws.CellDict[self.row, self.col] = port
        self.ws.CellDict[self.row, self.build] = board

    def choose(self, column):
        """Wie Check_USB_Port_with_Dialog: ein gültiger Anschluss bleibt, bei einem Hinweis (*COM6) erscheint die Geräteauswahl"""
        if not str(self.ws.Cells(self.row, column).Value).startswith("*"):
            return True
        self.M07._FORCE_DIALOG.discard(column)
        if self.chosen is None:
            return False
        self.ws.CellDict[self.row, column] = self.chosen
        return True

    def answer(self, *values):
        self.ask.side_effect = list(values)

    def run_check(self, column=None, **options):
        options.setdefault("AskForeign", True)
        return self.M08.Check_If_Arduino_could_be_programmed_and_set_Board_type(column or self.col, self.build, "", 0, **options)[0]

    # ---- Nano
    def test_sicherungsverteiler_abbrechen(self):
        self.nanos["COM6"] = (None, SVP)
        self.answer(CANCEL)
        self.assertFalse(self.run_check())
        self.assertIn("COM6", self.ask.call_args.args[0])
        self.assertIn("Sicherungsverteiler", self.ask.call_args.args[0])
        self.change.assert_not_called()                         # das Board des Blatts bleibt
        self.baud.assert_not_called()

    def test_ueberschreiben_gilt_nur_einmal(self):
        self.nanos["COM6"] = (None, SVP)
        self.answer(NO, CANCEL)
        self.assertTrue(self.run_check())
        self.change.assert_called_once()
        self.assertFalse(self.run_check())
        self.assertEqual(self.ask.call_count, 2)

    def test_anderes_geraet_waehlen(self):
        self.nanos.update(COM6=(None, SVP), COM7=(LM, None))
        self.answer(YES)
        self.chosen = "COM7"
        self.assertTrue(self.run_check())
        self.assertEqual(self.ws.Cells(self.row, self.col).Value, "COM7")
        self.assertEqual(self.baud.call_args.args[0], "COM7")

    def test_anderes_geraet_waehlen_und_abbrechen(self):
        self.nanos["COM6"] = (None, SVP)
        self.answer(YES)
        self.assertFalse(self.run_check())
        self.baud.assert_not_called()

    def test_ohne_browser_wird_nichts_ueberschrieben(self):
        from _web import web_dialogs
        self.nanos["COM6"] = (None, SVP)
        self.patch(self.M08.P01, "MsgBoxLabelled", web_dialogs.web_msgbox_labelled)
        self.assertFalse(self.run_check())

    def test_lichtmaschine_ohne_rueckfrage(self):
        self.nanos["COM6"] = (LM, None)
        self.assertTrue(self.run_check())
        self.assertEqual(self.nano_query.call_count, 1)

    def test_ohne_antwort_zweimal_fragen_dann_weiter(self):
        self.assertTrue(self.run_check())
        self.assertEqual(self.nano_query.call_count, 2)

    def test_antwort_erst_beim_zweiten_mal(self):
        self.nano_query.side_effect = [(None, None), (None, SVP)]
        self.answer(CANCEL)
        self.assertFalse(self.run_check())

    def test_aktive_verbindung(self):
        """Serial Monitor am Sicherungsverteiler: Query_Nano_Device kennt über die Verbindung nur die LichtMaschine"""
        self.patch(self.M07New, "_Main_Connection", lambda _port: (object(), object()))
        self.infos["COM6"] = SVP
        self.answer(CANCEL)
        self.assertFalse(self.run_check())

    # ---- Pico
    def test_pico(self):
        self.sheet("COM9", PICO)
        self.assertEqual(self.M08.M02a.Get_BoardTyp(), self.M02.HT_PICO)
        self.infos["COM9"] = {"type": "PICOSERVO", "platform": "PICO", "ver": "1.0"}
        self.answer(CANCEL)
        self.assertFalse(self.run_check())
        self.assertIn("Servo", self.ask.call_args.args[0])
        self.nano_query.assert_not_called()
        self.infos["COM9"] = {"type": "LICHTMASCHINE", "platform": "PICO", "ver": "3.5"}
        self.assertTrue(self.run_check())
        self.assertEqual(self.ask.call_count, 1)

    # ---- Bestätigung aus der Geräteauswahl
    def test_bestaetigt_in_der_geraeteauswahl(self):
        self.addCleanup(self.M07New._FOREIGN_CONFIRMED.pop, "COM6", None)
        self.nanos["COM6"] = (None, SVP)
        self.M07New.Set_Foreign_Confirmed("COM6", True)
        self.assertTrue(self.run_check())
        self.M07New.Foreign_Upload_Done("COM6")                  # hochgeladen: die Bestätigung ist verbraucht
        self.answer(CANCEL)
        self.assertFalse(self.run_check())

    def test_lichtmaschine_verbraucht_die_bestaetigung(self):
        self.addCleanup(self.M07New._FOREIGN_CONFIRMED.pop, "COM6", None)
        self.M07New.Set_Foreign_Confirmed("COM6", True)
        self.nanos["COM6"] = (LM, None)
        self.assertEqual(identity.foreign_device("COM6", "nano"), "")
        self.nanos["COM6"] = (None, SVP)                         # Kabel getauscht
        self.assertEqual(identity.foreign_device("COM6", "nano"), "SICHERUNGSVERTEILER")

    # ---- nicht betroffene Wege
    def test_keine_abfrage(self):
        self.nanos["COM6"] = (None, SVP)
        self.ws.CellDict[self.row, self.M25.COMPrtR_COL] = "COM6"
        self.assertTrue(self.run_check(CreateFilesOnly=True))
        self.assertTrue(self.run_check(column=self.M25.COMPrtR_COL))  # rechter Arduino: immer mit Geräteauswahl
        self.assertTrue(self.run_check(AskForeign=False))        # nur Board erkennen, kein Hochladen
        self.sheet("COM6", self.M02.BOARD_ESP32)
        self.assertTrue(self.run_check())                        # ESP32: ensure_target
        self.nano_query.assert_not_called()

    # ---- Prüfschritte im Log-Fenster
    def log_lines(self):
        page = mock.Mock()
        self.patch(self.ctrl, "getFramebyName", lambda _name: page)
        return lambda: "".join(c.args[0] for c in page.add_text_to_textwindow.call_args_list)

    def test_unbekanntes_geraet_zeigt_die_schritte(self):
        log = self.log_lines()
        self.patch(self.M07, "Get_Arduino_Baudrate", self.real_baud)
        self.patch(self.M07New, "Bootloader_From_Startmessage", lambda _port: None)
        self.patch(self.M07, "DetectArduino", lambda *_a, **_k: (0, None))
        self.answer(CANCEL)                                     # Bootloader nicht erkannt: Suchen, Weiter oder Abbrechen
        self.assertFalse(self.run_check())
        text = log()
        steps = ["COM6 wird nach seinem Typ gefragt", "noch einmal gefragt", "meldet keinen Typ", "Bootloader wird geprüft", "115200 Baud angesprochen (Versuch 1 von 2)",
                 "57600 Baud angesprochen (Versuch 2 von 2)", "Bootloader antwortet nicht"]
        places = [text.find(s) for s in steps]
        self.assertNotIn(-1, places, text)
        self.assertEqual(places, sorted(places), text)

    def web_log(self):
        """Echtes Log-Fenster (ohne Browser); liefert es und eine Funktion für seinen Text"""
        from _web.web_log import WebLog
        log = WebLog(self.ctrl)
        self.patch(self.ctrl, "getFramebyName", lambda _name: log)
        self.addCleanup(setattr, self.M08.PG.dialog_parent, "prepared_run", None)
        return log, lambda: "\n".join("".join(c for c, _style in row.cells) for row in log._screen.rows)

    def upload(self):
        """Hochladen bis zum Start des Kompilierens; der Befehl selbst läuft nicht"""
        self.patch(self.M08, "Check_Required_Libs_and_Install_missing", lambda: None)
        self.patch(self.M08, "Create_PIO_Build_cmd", lambda *_a: "pio run")
        self.patch(self.M08, "Create_ARDUINO_IDE_Cmd", lambda *_a: "pio run")
        self.patch(self.M08, "Create_Cmd_file", lambda *_a: "pio run")
        self.patch(self.M08, "SafeChDriveAndDir", lambda *_a: None)
        self.patch(self.M08.M39, "UpdateSimulatorIfNeeded", lambda *_a: True)
        self.patch(self.M08.PG.dialog_parent, "execute_shell_cmd", lambda *_a, **_k: 0)
        self.patch(self.ctrl, "showFramebyName", lambda _name: None)
        folder = os.path.join(ROOT, "LEDs_AutoProg") + "/"
        return self.M08.Compile_and_Upload_Prog_to_Arduino("LEDs_AutoProg.ino", self.col, self.build, folder)

    def test_schritte_bleiben_beim_kompilieren_stehen(self):
        log, text = self.web_log()
        self.nanos["COM6"] = (LM, None)
        self.patch(sys.modules["proggen.F00_mainbuttons"], "Arduino_Button_Click", self.upload)
        log.add_text_to_textwindow("AlterLauf\n")
        self.M08.PG.dialog_parent.upload_to_ARDUINO_Button_click()  # wie Setup übertragen
        shown = text()
        self.assertNotIn("AlterLauf", shown)
        places = [shown.find(s) for s in ("Vorbereitung des Programms", "nach seinem Typ gefragt", "Prüfung ist beendet", "Prog_Generator")]
        self.assertNotIn(-1, places, shown)
        self.assertEqual(places, sorted(places), shown)

    def test_naechstes_hochladen_leert_das_fenster(self):
        """Ohne den Knopf (rechter Arduino, danach LichtMaschine) beginnt jedes Hochladen mit leerem Fenster"""
        log, text = self.web_log()
        self.nanos["COM6"] = (LM, None)
        log.add_text_to_textwindow("AlterLauf\n")
        self.upload()
        self.assertNotIn("AlterLauf", text())
        self.assertEqual(text().count("nach seinem Typ gefragt"), 1)
        self.upload()
        self.assertEqual(text().count("nach seinem Typ gefragt"), 1)

    def test_neustart_mit_anderem_board_leert_nicht(self):
        log, text = self.web_log()
        log.add_text_to_textwindow("ErsterTeil\n")
        self.patch(self.M08, "_Board_Restart_Running", True)
        self.M08.Begin_Upload_Log()
        self.assertIn("ErsterTeil", text())

    def test_ohne_hochladen_keine_schritte(self):
        log = self.log_lines()
        self.assertTrue(self.run_check(AskForeign=False))
        self.assertIsNone(self.baud.call_args.kwargs["report"])
        self.assertEqual(log(), "")

    def test_schritte_uebersetzt(self):
        import re
        from _web.web_i18n import catalog_rows
        catalog = {r[0] for r in catalog_rows()}
        texts = []
        for name in ("proggen/M07_COM_Port.py", "proggen/M08_ARDUINO.py", "headless/headless_firmware_identity.py"):
            with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
                texts += re.findall(r"(?:\breport|_Check_Step)\('([^']+)'", fh.read())
        self.assertGreaterEqual(len(texts), 9)
        self.assertEqual([t for t in texts if t not in catalog], [])

    # ---- der ganze Weg
    def test_hochladen_bricht_vor_dem_uebersetzen_ab(self):
        self.nanos["COM6"] = (None, SVP)
        self.answer(CANCEL)
        self.patch(self.M08, "Check_Required_Libs_and_Install_missing", lambda: None)
        restart = self.patch(self.M08, "Board_Changed_Restart", mock.Mock(side_effect=AssertionError("Hochladen läuft weiter")))
        self.assertFalse(self.M08.Compile_and_Upload_Prog_to_Arduino("LEDs_AutoProg.ino", self.col, self.build, ROOT))
        self.assertEqual(self.ask.call_count, 1)
        restart.assert_not_called()

    def test_texte_uebersetzt(self):
        from _web.web_i18n import catalog_rows
        self.nanos["COM6"] = (None, SVP)
        used = []
        self.patch(sys.modules["_web.web_i18n"], "tr", lambda text, **_k: used.append(text) or text)
        self.answer(CANCEL)
        self.run_check()
        catalog = {r[0] for r in catalog_rows()}
        self.assertEqual([t for t in used if t not in catalog], [])
        self.assertGreaterEqual(len(used), 5)


if __name__ == "__main__":
    unittest.main()
