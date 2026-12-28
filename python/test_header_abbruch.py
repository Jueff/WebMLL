# Datei-Version: 1.00 (2026-12-27) - test_header_abbruch.py
# ----------------------------------------------------------------------------------------------
# Name:           test_header_abbruch.py
# Path:           test_header_abbruch.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu (Issue 381): nach einer Fehlermeldung beim Erzeugen der Kopfdatei wird nicht hochgeladen
# ----------------------------------------------------------------------------------------------
"""Aufruf: python -m pytest test_header_abbruch.py

Echter Generator (headless, wie test_firmware_build.py), ersetzt sind nur Meldungsfenster und Hochladen.
Nicht geprueft: Oberflaeche, Hardware."""
import os
import tempfile
import unittest
from unittest.mock import patch

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
os.environ.setdefault("MLL_DATA_DIR", tempfile.mkdtemp(prefix="mll_test_abbruch_"))


class HeaderAbbruchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._cwd = os.getcwd()
        os.chdir(ROOT)
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        HeadlessProgGeneratorPage(ctrl)
        import ExcelAPI.XLA_Application as P01
        import proggen.M02_Public as M02
        import proggen.M06_Write_Header as M06
        import proggen.M08_ARDUINO as M08
        import proggen.M09_Language as M09
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        import proggen.M30_Tools as M30
        cls.P01, cls.M02, cls.M06, cls.M08, cls.M20, cls.M25, cls.M28, cls.M30, cls.M09 = P01, M02, M06, M08, M20, M25, M28, M30, M09

    @classmethod
    def tearDownClass(cls):
        os.chdir(cls._cwd)

    def setUp(self):
        out = tempfile.mkdtemp(prefix="mll_abbruch_")
        os.mkdir(os.path.join(out, "LEDs_AutoProg"))
        self.header = os.path.join(out, self.M02.Ino_Dir_LED, self.M02.Include_FileName)
        with open(self.header, "w") as f:
            f.write("alt")
        self.P01.ActiveWorkbook.Sheets("DCC").Select()
        self.M25.Make_sure_that_Col_Variables_match()
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL] = self.M02.BOARD_NANO_NEW
        self.M30.Clear_Platform_Parameter_Cache()
        self.messages = []
        self.times = {}
        config_var = self.M28.Get_String_Config_Var
        for target, name, new in (
                (self.M08, "GetWorkbookPath", lambda: out),
                (self.P01, "MsgBox", lambda text, *a, **k: self.messages.append(text) or 1),
                (self.M28, "Get_String_Config_Var", lambda n: self.times[n] if n in self.times else config_var(n))):
            p = patch.object(target, name, new)
            p.start()
            self.addCleanup(p.stop)
        for target, name in ((self.M08, "Compile_and_Upload_LED_Prog_to_Arduino"), (self.M20, "ResetTestButtons")):
            p = patch.object(target, name)
            setattr(self, "upload" if target is self.M08 else "reset", p.start())
            self.addCleanup(p.stop)

    def cell(self, col, value):
        """Zelle der ersten Datenzeile setzen; ohne Aenderungsereignis, das Adresse und Typ sonst wieder leert"""
        quiet = patch.object(type(self.P01.ActiveSheet), "Synch_Evt_SheetChange", lambda *a: None)
        quiet.start()
        self.addCleanup(quiet.stop)
        key = (self.M02.FirstDat_Row, col)
        old = self.P01.CellDict[key].Value
        self.P01.CellDict[key] = value
        self.addCleanup(self.P01.CellDict.__setitem__, key, old)

    def generate(self):
        return self.M06.Create_HeaderFile(True)

    def header_text(self):
        with open(self.header, errors="replace") as f:
            return f.read()

    def test_ohne_fehler_wird_hochgeladen(self):
        self.assertTrue(self.generate(), self.messages)
        self.upload.assert_called_once()

    def test_haus_zeiten(self):
        for times in ({"MinTime_House": "100", "MaxTime_House": "50"}, {"MinTime_House": "", "MaxTime_House": "0"},
                      {"MinTime_House": "200", "MaxTime_House": ""}):
            with self.subTest(times=times):
                self.times, self.messages[:] = times, []
                self.assertFalse(self.generate())
                self.assertIn("Minimale Zeit", "".join(self.messages))
                self.assertEqual(self.header_text(), "alt")
                self.upload.assert_not_called()

    def test_zu_viele_eingangskanaele(self):
        real = self.M30.Get_Current_Platform_Int
        with patch.object(self.M30, "Get_Current_Platform_Int", lambda n: -2 if n == "MaxInput" else real(n)):
            self.assertFalse(self.generate())
        self.assertEqual(len(self.messages), 1, self.messages)
        self.assertNotEqual(self.header_text(), "alt")  # die Pruefung kommt gewollt erst nach dem Schreiben
        self.upload.assert_not_called()

    def test_ungueltiger_incnt(self):
        self.cell(self.M02.Enable_Col, "x")
        self.cell(self.M25.Config__Col, "// Test")
        self.cell(self.M25.DCC_or_CAN_Add_Col, "1")
        self.cell(self.M25.Inp_Typ_Col, "AnAus")
        self.cell(self.M25.InCnt___Col, 200)
        self.assertFalse(self.generate())
        self.assertIn("InCnt", "".join(self.messages))
        self.upload.assert_not_called()


    def test_store_ein_aus_zu_viele_eingaenge_nano(self):
        # Issue 443: Nano speichert je Ein/Aus-Zeile nur 8 Eingaenge (Platform_Parameters MaxStoreOnOffInputs)
        self.cell(self.M02.Enable_Col, "x")
        self.cell(self.M25.Config__Col, "// Test")
        self.cell(self.M25.DCC_or_CAN_Add_Col, "1")
        self.cell(self.M25.Inp_Typ_Col, "AnAus")
        self.cell(self.M25.InCnt___Col, 12)
        with patch.object(self.M06, "Check_And_Get_Store_Status", lambda *a: self.M02.SST_S_ONOFF):
            self.assertFalse(self.generate())
        self.assertIn("Ein/Aus-Eing", "".join(self.messages))
        self.upload.assert_not_called()


if __name__ == "__main__":
    unittest.main()
