# Datei-Version: 1.00 (2026-12-27) - test_copynleds.py
# ----------------------------------------------------------------------------------------------
# Name:           test_copynleds.py
# Path:           test_copynleds.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  CopyNLEDs/CopyNLEDsEx dürfen leds[] weder beim Schreiben noch beim Lesen verlassen
# ----------------------------------------------------------------------------------------------
"""Startet die echte Arbeitsmappe ohne Oberflaeche und laesst den Code-Generator Zeilen mit CopyNLEDs verarbeiten.
Das Blatt hat keine eigenen LEDs, deshalb ist NUM_LEDS = 20 (Mindestzahl des Generators): gueltig sind die LEDs 0 bis 19."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
sys.path.insert(0, ROOT)
os.chdir(ROOT)


class CopyNLEDsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import ExcelAPI.XLA_Application as P01
        import proggen.M02_Public as M02
        import proggen.M06_Write_Header as M06
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        from vb2py.vbfunctions import vbObjectInitialize
        cls.P01, cls.M02, cls.M06, cls.M20, cls.M25 = P01, M02, M06, M20, M25
        cls.array = staticmethod(lambda: vbObjectInitialize((M02.LED_CHANNELS - 1,), int))

    def setUp(self):
        self.messages = []
        original = self.P01.MsgBox
        self.P01.MsgBox = lambda text, *a, **k: self.messages.append(text) or 1
        self.addCleanup(setattr, self.P01, "MsgBox", original)
        self.ws = next(s for s in self.wb.sheets if s.Name == "DCC")
        del self.ws.tksheet.data[3:]
        self.ws.Activate()
        self.M25.Col_from_Sheet = ""
        self.M25.Make_sure_that_Col_Variables_match(self.ws)

    def generate(self, *macros):
        """Je Makro eine aktive Zeile (ab Zeile 4) ohne Adresse; liefert die Fehlertexte des Generators als Liste."""
        ts = self.ws.tksheet
        for macro in macros:
            row = [""] * len(ts.data[0])
            row[self.M02.Enable_Col - 1] = chr(self.M02.Hook_CHAR)
            row[self.M25.Config__Col - 1] = macro
            ts.data.append(row)
        self.assertTrue(self.M06.Init_HeaderFile_Generation())
        self.assertTrue(self.M06.ProcessSheet(self.ws.Name, True, 0, self.array(), self.array()), self.messages)
        for macro in macros:                                        # die Zeilen wurden wirklich verarbeitet
            self.assertIn(macro.split("(")[0], self.M06.ConfigTxt)
        return [line for line in self.M06.ErrorText.split("\r") if line]

    def test_gueltige_grenzfaelle(self):
        self.assertEqual(self.generate(
            "CopyNLEDs(10, 10, SI_1, 0)",                           # Ziel 10..19
            "CopyNLEDs(20, 0, SI_1, 19)",                           # alle LEDs, Quelle ist die letzte
            "CopyNLEDs(-10, 0, SI_1, 10)",                          # Quelle 10..19
            "CopyNLEDs(1, 19, SI_1, 19)",
            "CopyNLEDs(0, 5, SI_1, 0)",
            "CopyNLEDs(5, #LED+15, SI_1, #LED)",
            "CopyNLEDsEx(3, 17, SI_1, -2, 2)",                      # Quelle 2 - 2 = 0
            "CopyNLEDs(2, 0, SI_1, 0) // CopyNLEDs(50, 0, SI_1, 0)",
        ), [])

    def test_ziel_ueber_das_ende(self):
        errors = self.generate("CopyNLEDs(11, 10, SI_1, 0)")
        self.assertEqual(len(errors), 1, errors)
        for part in ("CopyNLEDs", " 4 ", "10", "20", "19"):         # Zeile 4, LEDs 10 bis 20, vorhanden bis 19
            self.assertIn(part, errors[0])

    def test_negative_anzahl_prueft_ziel_und_quelle(self):
        errors = self.generate("CopyNLEDs(-10, 0, SI_1, 11)", "CopyNLEDs(-3, 18, SI_1, 0)")
        self.assertEqual(len(errors), 2, errors)
        self.assertIn("11", errors[0])                              # Quelle 11 bis 20
        self.assertIn("18", errors[1])                              # Ziel 18 bis 20

    def test_positive_anzahl_liest_nur_eine_led(self):
        self.assertEqual(self.generate("CopyNLEDs(10, 0, SI_1, 19)"), [])

    def test_quelle_ausserhalb(self):
        errors = self.generate("CopyNLEDs(2, 0, SI_1, 20)", "CopyNLEDsEx(2, 0, SI_1, -1, 0)")
        self.assertEqual(len(errors), 2, errors)

    def test_anzahl_passt_nicht_in_int8(self):
        errors = self.generate("CopyNLEDs(128, 0, SI_1, 0)", "CopyNLEDs(-128, 0, SI_1, 0)")
        self.assertEqual(len(errors), 2, errors)

    def test_mehrzeiliges_makro(self):
        errors = self.generate("CopyNLEDs(1, 0, SI_1, 0)\nCopyNLEDs(5, 16, SI_1, 0)")
        self.assertEqual(len(errors), 1, errors)

    def test_meldung_auf_englisch(self):
        import proggen.M09_Language as M09
        original = M09.Get_ExcelLanguage
        M09.Get_ExcelLanguage = lambda: 1
        self.addCleanup(setattr, M09, "Get_ExcelLanguage", original)
        errors = self.generate("CopyNLEDs(11, 10, SI_1, 0)", "CopyNLEDs(2, 0, SI_1, 20)", "CopyNLEDs(128, 0, SI_1, 0)")
        self.assertEqual([e.split(":")[0] for e in errors], ["Error"] * 3, errors)

    def test_header_wird_nicht_erzeugt(self):
        self.assertEqual(len(self.generate("CopyNLEDs(11, 10, SI_1, 0)")), 1)
        self.assertFalse(self.M06.Write_Header_File_and_Upload_to_Arduino(CreateFilesOnly=True, LEDsInUse=self.M06.LEDs_per_Channel))
        self.assertEqual(len(self.messages), 1, self.messages)
        self.assertIn("CopyNLEDs", self.messages[0])


if __name__ == "__main__":
    unittest.main()
