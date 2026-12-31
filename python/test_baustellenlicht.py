# Datei-Version: 1.01 (2026-12-31) - test_baustellenlicht.py
# ----------------------------------------------------------------------------------------------
# Name:           test_baustellenlicht.py
# Path:           test_baustellenlicht.py
# Version:        1.01
# Last Update:    2026-12-31
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-31  Version 7.32: Frage 'Überlappende Kanäle' bei zwei gleichen Zeilen hintereinander
#   1.00  2026-12-31  Neu (Version 7.31): Baustellenlicht 3-15x, die Zahl der LEDs steht im Makronamen (ConstrWarnLight12)
# ----------------------------------------------------------------------------------------------
"""Baustellenlicht 3-15x: Anlegen, wieder Öffnen, Makrotext von Hand eintragen und Duplizieren, mit der echten Arbeitsmappe ohne Oberfläche."""
import os
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from headless import headless_macro_edit as macro_edit

TEXT12 = "ConstrWarnLight12(#LED, #InCh, 60, 255, 100 ms, 500 ms)"
FLASH5 = "ConstrWarnLightFlash5(#LED, #InCh, 7, 200, 100 ms, 50 ms, 1 Sek)"


class MakrotextTest(unittest.TestCase):
    def test_name_in_lib_macros(self):
        for n in range(3, 16):
            for flash in ("", "Flash"):
                self.assertEqual(macro_edit.library_name(f"ConstrWarnLight{flash}{n}"), "ConstrWarnLight")
        for name in ("ConstrWarnLight", "ConstrWarnLight2", "ConstrWarnLight16", "ConstrWarnLight120", "ConstrWarnLightRGB6", "Servo2", "Sound_Seq12"):
            self.assertEqual(macro_edit.library_name(name), name)

    def test_aufruf_wie_in_lib_macros(self):
        self.assertEqual(macro_edit.library_call(TEXT12), "ConstrWarnLight(#LED, #InCh, 12, 60, 255, 100 ms, 0 ms, 500 ms)")
        self.assertEqual(macro_edit.library_call(FLASH5), "ConstrWarnLight(#LED, #InCh, 5, 7, 200, 100 ms, 50 ms, 1 Sek)")

    def test_andere_texte_bleiben(self):
        for text in ("", "Const(#LED, C1, #InCh, 0, 255)", "ConstrWarnLight12(", "ConstrWarnLight12(#LED, #InCh)", "// Next_LED(3)"):
            self.assertEqual(macro_edit.library_call(text), text)


class TabelleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        from headless.headless_proggen import HeadlessProgGeneratorPage
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook

    def setUp(self):
        import ExcelAPI.XLA_Application as P01
        import fast_paths
        import proggen.M02_Public as M02
        import proggen.M09_Select_Macro as M09SM
        import proggen.M25_Columns as M25
        from _web.main import editing
        self.P01, self.M02, self.M09SM, self.M25 = P01, M02, M09SM, M25
        self.slow_find = M09SM.Find_Macro_in_Lib_Macros_Sheet
        patcher = mock.patch.object(M09SM, "Find_Macro_in_Lib_Macros_Sheet", self.slow_find)      # install() ersetzt die Suche, danach zurück
        patcher.start()
        self.addCleanup(patcher.stop)
        fast_paths.install()
        self.ws = next(s for s in self.wb.sheets if s.Name == "DCC")
        del self.ws.tksheet.data[3:]
        self.ws.tksheet.data.extend([[""] * len(self.ws.tksheet.data[0]) for _ in range(10)])
        self.ws.Activate()
        M25.Col_from_Sheet = ""
        M25.Make_sure_that_Col_Variables_match(self.ws)
        self.lib_row = self.slow_find("ConstrWarnLight(")
        self.area = editing.Editing(SimpleNamespace(wb=self.wb))

    def cell(self, row, col):
        return str(self.ws.tksheet.data[row - 1][col - 1])

    def select(self, row, **kwargs):
        col = self.M25.Config__Col - 1
        self.ws.tksheet.set_selection(**(kwargs or {"cells": {(row - 1, col)}}), current=(row - 1, col), type_="cell")

    def edit(self, row, **changes):
        """Öffnet die Zeile wie der Doppelklick auf das Makro, ändert die Parameter und bestätigt. Rückgabe: (vorgewählte Zeile in Lib_Macros, Parameter beim Öffnen)."""
        from _web.forms import macro_params, macro_tree
        shown = {}

        def dialog(fn, *args, default=None):
            if fn is macro_tree._tree_async:
                shown["row"] = args[2]
                return self.lib_row                                         # Ok im Makrobaum
            self.assertIs(fn, macro_params._other_async)
            spec = args[0]
            values = {p["key"]: p["value"] for p in spec["params"]}
            shown["values"], shown["channel"] = dict(values), spec["channel"]["value"]
            return "ok", {"params": {**values, **changes}, "option": spec["led_initial"], "channel": changes.get("channel", spec["channel"]["value"])}

        self.select(row)
        with mock.patch("_web.web_dialogs.call_in_loop", dialog), mock.patch.object(self.P01, "MsgBox", lambda *a, **k: self.fail(a)):
            macro_tree._state["last_nr"] = 0
            self.M09SM.SelectMacros()
        return shown

    def test_beide_suchen_finden_das_makro(self):
        self.assertGreater(self.lib_row, 0)
        for find in (self.slow_find, self.M09SM.Find_Macro_in_Lib_Macros_Sheet):
            for text in ("ConstrWarnLight12(", TEXT12, FLASH5):
                self.assertEqual(find(text), self.lib_row)
            self.assertNotIn(find("ConstrWarnLightRGB6("), (0, self.lib_row))
            self.assertEqual(find("ConstrWarnLight16("), 0)

    def test_anlegen_und_wieder_oeffnen(self):
        self.edit(4, LEDcnt="12", MinBrightness="60", channel="3")
        self.assertEqual(self.cell(4, self.M25.Config__Col), TEXT12)
        self.assertEqual(self.cell(4, self.M25.LEDs____Col), "C1-12")
        shown = self.edit(4)
        self.assertEqual(shown["row"], self.lib_row)
        self.assertEqual(shown["values"], {"LEDcnt": "12", "MinBrightness": "60", "MaxBrightness": "255", "OnT": "100 ms", "WaitT": "0 ms", "WaitE": "500 ms"})
        self.assertEqual(shown["channel"], "3")
        self.assertEqual(self.cell(4, self.M25.Config__Col), TEXT12)          # nur Ok: nichts ändert sich
        self.edit(4, LEDcnt="5", WaitT="50 ms")
        self.assertEqual(self.cell(4, self.M25.Config__Col), "ConstrWarnLightFlash5(#LED, #InCh, 60, 255, 100 ms, 50 ms, 500 ms)")
        self.assertEqual(self.edit(4)["values"]["WaitT"], "50 ms")

    def test_doppelklick_auf_das_symbol(self):
        from _web.forms import macro_tree
        self.assertEqual(macro_tree.macro_result_for_text(TEXT12), f"ConstrWarnLight,{self.lib_row}")

    def test_makrotext_von_hand(self):
        self.area.validate_macro_text(self.ws, TEXT12)
        self.area.validate_macro_text(self.ws, FLASH5)
        for text in ("ConstrWarnLight12(#LED, #InCh, 60)", FLASH5.replace("Flash", "")):
            with self.assertRaises(macro_edit.MacroSyntaxError):
                self.area.validate_macro_text(self.ws, text)
        for text, leds in ((TEXT12, "C1-12"), (FLASH5, "C1-5")):
            self.assertEqual(self.area.macro_field_values(self.ws, text), (self.lib_row, {"leds": leds, "incnt": 1, "locinch": 0}))

    def test_duplizieren_behaelt_die_adresse(self):
        import proggen.M23_Add_Move_Del_Row as M23
        self.ws.tksheet.data[3][self.M25.DCC_or_CAN_Add_Col - 1] = "101"
        self.ws.tksheet.data[3][self.M25.Inp_Typ_Col - 1] = "AnAus"
        self.edit(4, LEDcnt="12", MinBrightness="60")
        self.select(4, rows={3})
        self.P01.ActiveCell()
        M23.Proc_Copy_Row()
        for col in (self.M25.DCC_or_CAN_Add_Col, self.M25.Inp_Typ_Col, self.M25.LanName_Col, self.M25.Config__Col, self.M25.LEDs____Col, self.M25.InCnt___Col):
            self.assertEqual(self.cell(5, col), self.cell(4, col))
        self.assertEqual(self.cell(5, self.M25.DCC_or_CAN_Add_Col), "101")
        self.assertEqual(int(self.cell(5, self.M25.LED_Nr__Col)) - int(self.cell(4, self.M25.LED_Nr__Col)), 4)    # 12 einzelne LEDs sind 4 WS2811

    def test_zwei_baustellenlichter_ohne_frage(self):
        """Harold: Beim Bearbeiten des zweiten kam 'Überlappende Kanäle entdeckt', obwohl es eigene LEDs hat. edit() scheitert bei jeder Meldung."""
        import proggen.M02_Public as M02
        for row in (4, 5):
            self.ws.tksheet.data[row - 1][M02.Enable_Col - 1] = chr(M02.Hook_CHAR)
            self.edit(row, LEDcnt="12")
        self.edit(5, WaitT="2 Sek", MinBrightness="101")
        self.assertIn("ConstrWarnLightFlash12(", self.cell(5, self.M25.Config__Col))
        self.assertEqual([self.cell(r, self.M25.LEDs____Col) for r in (4, 5)], ["C1-12", "C1-12"])
        self.assertEqual(int(self.cell(5, self.M25.LED_Nr__Col)) - int(self.cell(4, self.M25.LED_Nr__Col)), 4)

    def test_frage_bei_bis_zu_drei_kanaelen(self):
        """Neue Zeile: fragen, 'Ja' schreibt '^'. Beim Bearbeiten bleibt die Antwort ohne neue Frage stehen."""
        import proggen.M02_Public as M02
        for row in (4, 5, 6):
            self.ws.tksheet.data[row - 1][M02.Enable_Col - 1] = chr(M02.Hook_CHAR)
        self.edit(4, LEDcnt="3")
        for row, answer, leds in ((5, "vbYes", "^ C1-3"), (6, "vbNo", "C1-3")):
            asked = []
            import vb2py.vbconstants as C
            with mock.patch.object(self, "fail", lambda a: asked.append(a) or getattr(C, answer)):
                self.edit(row, LEDcnt="3")
            self.assertEqual(len(asked), 1)
            self.assertEqual(self.cell(row, self.M25.LEDs____Col), leds)
            self.edit(row, MinBrightness="60")
            self.assertEqual(self.cell(row, self.M25.LEDs____Col), leds)
        numbers = [int(self.cell(r, self.M25.LED_Nr__Col)) for r in (4, 5, 6)]
        self.assertEqual((numbers[1] - numbers[0], numbers[2] - numbers[0]), (0, 1))

    def test_generator(self):
        """Mit und ohne Pause: ohne Fehler und Rückfragen, Adresse als Eingang, die LED-Nummer der zweiten Zeile um 4 weiter."""
        import proggen.M02_Public as M02
        import proggen.M06_Write_Header as M06
        from vb2py.vbfunctions import vbObjectInitialize
        for row, address, leds, changes in ((4, "101", "12", {}), (5, "102", "5", {"WaitT": "50 ms"})):
            data = self.ws.tksheet.data[row - 1]
            data[M02.Enable_Col - 1] = chr(M02.Hook_CHAR)
            data[self.M25.DCC_or_CAN_Add_Col - 1] = address
            data[self.M25.Inp_Typ_Col - 1] = "AnAus"
            self.edit(row, LEDcnt=leds, **changes)
        messages = []
        channels = lambda: vbObjectInitialize((M02.LED_CHANNELS - 1,), int)
        with mock.patch.object(self.P01, "MsgBox", lambda text, *a, **k: messages.append(text) or 1):
            self.assertTrue(M06.Init_HeaderFile_Generation())
            self.assertTrue(M06.ProcessSheet(self.ws.Name, True, 0, channels(), channels()), messages)
        self.assertEqual((messages, M06.ErrorText), ([], ""))
        text = "".join(M06.ConfigTxt.split())
        self.assertIn("ConstrWarnLight12(1,0,", text)
        self.assertIn("ConstrWarnLightFlash5(5,1,", text)          # LED 0 ist die LED auf dem Mainboard


if __name__ == "__main__":
    unittest.main()
