# Datei-Version: 1.00 (2026-12-29) - test_sound_include.py
# ----------------------------------------------------------------------------------------------
# Name:           test_sound_include.py
# Path:           test_sound_include.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Issue 530: Sound-Kanaele, die im Hauptblatt definiert sind, bleiben bei include(...) erhalten
# ----------------------------------------------------------------------------------------------
"""Startet die echte Arbeitsmappe ohne Oberflaeche. Ein Sound-Kanal wird im Hauptblatt definiert, das Blatt wird
danach per include(...) eingebunden (ProcessSheet mit firstSheet=False). Der Kanal muss danach noch bekannt sein."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
sys.path.insert(0, ROOT)
os.chdir(ROOT)


class SoundIncludeTest(unittest.TestCase):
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
        import proggen.M06_Write_Header_Sound as M06Sound
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        from vb2py.vbfunctions import vbObjectInitialize
        cls.P01, cls.M02, cls.M06, cls.M06Sound, cls.M20, cls.M25 = P01, M02, M06, M06Sound, M20, M25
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

    def set_rows(self, macros, led_nr=""):
        """Ersetzt die Datenzeilen (ab Zeile 4) durch je eine aktive Zeile pro Makro."""
        ts = self.ws.tksheet
        del ts.data[3:]
        for macro in macros:
            row = [""] * len(ts.data[0])
            row[self.M02.Enable_Col - 1] = chr(self.M02.Hook_CHAR)
            row[self.M25.Config__Col - 1] = macro
            row[self.M25.LED_Nr__Col - 1] = led_nr
            ts.data.append(row)

    def test_sound_kanal_bleibt_nach_include(self):
        self.set_rows(["SOUND_CHANNEL_DEFINITON(4, JQ6500)"], led_nr="5")
        self.assertTrue(self.M06.Init_HeaderFile_Generation())
        self.assertTrue(self.M06.ProcessSheet(self.ws.Name, True, 0, self.array(), self.array()), self.messages)
        self.assertEqual(self.M06Sound.SoundLines.Count, 1, self.messages)

        # eingebundenes Blatt ohne eigene Sound-Zeilen (firstSheet=False)
        self.set_rows([])
        self.assertTrue(self.M06.ProcessSheet(self.ws.Name, False, 0, self.array(), self.array()), self.messages)
        self.assertEqual(self.M06Sound.SoundLines.Count, 1, "Sound-Kanal ist nach include(...) verloren")

    def test_init_mit_firstsheet_false_behaelt_kanaele(self):
        self.assertTrue(self.M06Sound.Init_HeaderFile_Generation_Sound(True))
        self.M06Sound.SoundLines.Add(7, ("4", "JQ6500SoundPlayer"))
        self.assertTrue(self.M06Sound.Init_HeaderFile_Generation_Sound(False))
        self.assertEqual(self.M06Sound.SoundLines.Count, 1)
        self.assertTrue(self.M06Sound.Init_HeaderFile_Generation_Sound(True))
        self.assertEqual(self.M06Sound.SoundLines.Count, 0)


if __name__ == "__main__":
    unittest.main()
