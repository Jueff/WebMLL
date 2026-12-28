# Datei-Version: 1.00 (2026-12-28) - test_led_bereiche.py
# ----------------------------------------------------------------------------------------------
# Name:           test_led_bereiche.py
# Path:           test_led_bereiche.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Alle Makros, die auf leds[] zugreifen, müssen innerhalb von leds[] bleiben (je Makrofamilie)
# ----------------------------------------------------------------------------------------------
"""Startet die echte Arbeitsmappe ohne Oberflaeche und laesst den Code-Generator Zeilen mit LED Makros verarbeiten.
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


class LEDBereicheTest(unittest.TestCase):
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
        import proggen.M06_LED_Range as M06R
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        from vb2py.vbfunctions import vbObjectInitialize
        cls.P01, cls.M02, cls.M06, cls.M06R, cls.M20, cls.M25 = P01, M02, M06, M06R, M20, M25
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

    def generate(self, *macros, led_nr="", leds=""):
        """Je Makro eine aktive Zeile (ab Zeile 4) ohne Adresse; liefert die Fehlertexte des Generators als Liste.
        led_nr und leds füllen die Spalten "Start LedNr" und "LEDs" jeder Zeile."""
        ts = self.ws.tksheet
        for macro in macros:
            row = [""] * len(ts.data[0])
            row[self.M02.Enable_Col - 1] = chr(self.M02.Hook_CHAR)
            row[self.M25.Config__Col - 1] = macro
            row[self.M25.LED_Nr__Col - 1] = led_nr
            row[self.M25.LEDs____Col - 1] = leds
            ts.data.append(row)
        self.assertTrue(self.M06.Init_HeaderFile_Generation())
        self.leds_in_use = self.array()
        self.assertTrue(self.M06.ProcessSheet(self.ws.Name, True, 0, self.array(), self.leds_in_use), self.messages)
        for macro in macros:                                        # die Zeilen wurden wirklich verarbeitet
            self.assertIn(macro.split("\n")[-1].split("(")[0], self.M06.ConfigTxt)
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

    def check_family(self, ok, too_far):
        """ok: Makros, die höchstens bis LED 19 reichen; too_far: je ein Fehler."""
        self.assertEqual(self.generate(*ok), [])
        self.setUp()
        errors = self.generate(*too_far)
        self.assertEqual(len(errors), len(too_far), errors)
        for macro, error in zip(too_far, errors):
            self.assertIn(macro.split("(")[0], error)

    def test_const(self):
        self.check_family(
            ["Const(19, C_ALL, SI_1, 0, 255)", "Const(19, C3, SI_1, 0, 255)", "ConstRGB(19, SI_1, 0,0,0, 1,1,1)"],
            ["Const(20, C1, SI_1, 0, 255)", "ConstRGB(20, SI_1, 0,0,0, 1,1,1)"])

    def test_welding(self):
        self.check_family(
            ["Welding(19, SI_1)", "WeldingCont(19, SI_1)", "RandWelding(19, SI_1, 3, 1 Sec, 2 Sec, 1 Sec, 2 Sec)"],
            ["Welding(20, SI_1)", "WeldingCont(20, SI_1)", "RandWelding(20, SI_1, 3, 1 Sec, 2 Sec, 1 Sec, 2 Sec)"])

    def test_fire(self):
        self.check_family(["Fire(16, SI_1, 4, 200)"], ["Fire(17, SI_1, 4, 200)"])

    def test_house(self):
        self.check_family(
            ["House(17, SI_1, 1, 2, ROOM_DARK, ROOM_BRIGHT, ROOM_DARK)",
             "House(19, SI_1, 1, 2, ROOM_DARK, SKIP_ROOM, SKIP_ROOM)",
             "HouseT(18, SI_1, 1, 2, 10, 20, ROOM_DARK, ROOM_TV0)",
             "GasLights(19, SI_1, GAS_LIGHT1, GAS_LIGHT2, GAS_LIGHT3)",
             "GasLights(18, SI_1, GAS_LIGHT1, GAS_LIGHT2, GAS_LIGHT3, GAS_LIGHT1)",
             "House_Inv(19, SI_1, 1, 2, SINGLE_LED1, SINGLE_LED2, SINGLE_LED3)"],
            ["House(18, SI_1, 1, 2, ROOM_DARK, ROOM_BRIGHT, ROOM_DARK)",
             "HouseT(19, SI_1, 1, 2, 10, 20, ROOM_DARK, ROOM_TV0)",
             "GasLights(19, SI_1, GAS_LIGHT1, GAS_LIGHT2, GAS_LIGHT3, GAS_LIGHT1)",
             "HouseT_Inv(19, SI_1, 1, 2, 10, 20, SINGLE_LED3, SINGLE_LED1)"])

    def test_pattern(self):
        self.check_family(
            ["PatternT1(17, 4, SI_1, 9, 0, 255, 0, 0, 1 Sec, 1)",                      # 9 Kanäle = LED 17..19
             "PatternT1(19, _NStru(C_ALL,4,1), SI_1, _Cx2LedCnt(C_ALL), 0, 255, 0, 0, 1 Sec, 1)",
             "APatternTE1(18, 28, SI_1, SI_1, 6, 0, 255, 0, 0, 1 Sec, 1)",
             "XPatternT1(19, 12, SI_1, 3, 0, 255, 0, 0, 1 Sec, 1)"],
            ["PatternT1(17, 1, SI_1, 9, 0, 255, 0, 0, 1 Sec, 1)",                      # ab grün: ein Kanal in LED 20
             "PatternT3(19, 4, SI_1, 4, 0, 255, 0, 0, 1, 1, 1, 1)",
             "APatternTE1(19, 28, SI_1, SI_1, 6, 0, 255, 0, 0, 1 Sec, 1)",
             "XPatternT1(19, 12, SI_1, 4, 0, 255, 0, 0, 1 Sec, 1)"])

    def test_zusammengesetzte_makros(self):
        """Ohne eigene Regel je Makro. Direkt geprüft, weil Signale und Herzstücke im Blatt eine Adresse verlangen."""
        def errors(call):
            return self.M06R.Check(call, call, "", 0, 20)
        for call in ("RGB_Ring(8, SI_1, 100, 100)", "AmpelX(18, SI_1)", "ConstrWarnLight9(17, SI_1, 0, 255, 1, 1)", "Andreaskreuz(19, C1, SI_1)",
                     "Blinker(19, C3, SI_1, 1 Sec)", "Servo2(19, SI_1, C3, 1, 2, 3)", "Herz_BiRelais_V1_CD(18, SI_1, 1)",
                     "DepSignal4(18, SI_1, 128)", "MP3_CMD(19, SI_1, 1)", "Sound_Seq1(19, SI_1)", "Flash(19, C1, SI_1, 3, 1 Sec, 2 Sec)",
                     "PushButton_w_LED_0_2(19, C3, SI_1, 3, 0, 0, 0, 0, 0)"):
            self.assertEqual(errors(call), [], call)
        for call in ("RGB_Ring(9, SI_1, 100, 100)", "AmpelX(19, SI_1)", "ConstrWarnLight9(18, SI_1, 0, 255, 1, 1)", "Andreaskreuz(19, C3, SI_1)",
                     "Blinker(20, C1, SI_1, 1 Sec)", "Servo2(20, SI_1, C1, 1, 2, 3)", "Herz_BiRelais_V1_CD(19, SI_1, 1)",
                     "DepSignal4(19, SI_1, 128)", "MP3_CMD(20, SI_1, 1)", "Sound_Seq1(20, SI_1)", "Flash(20, C1, SI_1, 3, 1 Sec, 2 Sec)",
                     "PushButton_w_LED_0_2(20, C1, SI_1, 3, 0, 0, 0, 0, 0)"):
            found = errors(call)
            self.assertEqual(len(found), 1, (call, found))                  # ein Fehler je Makro, auch wenn es aus mehreren besteht
            self.assertEqual(found[0][1], call.split("(")[0])
        self.assertEqual(self.generate("RGB_Ring(8, SI_1, 100, 100)", "AmpelX(18, SI_1)"), [])
        self.setUp()
        self.assertEqual(len(self.generate("RGB_Ring(9, SI_1, 100, 100)", "AmpelX(19, SI_1)")), 2)

    def test_copyled(self):
        self.check_family(
            ["CopyLED(19, SI_1, 19)", "CopyLEDEx(0, SI_1, 17, 2)"],
            ["CopyLED(20, SI_1, 0)", "CopyLED(0, SI_1, 20)", "CopyLEDEx(0, SI_1, 18, 2)"])

    def test_eigener_name_fuer_die_led(self):
        self.assertEqual(self.generate("Name_LED_Number(Ende, 1)\nFire(Ende, SI_1, 1, 200)", led_nr="19"), [])
        self.setUp()
        errors = self.generate("Name_LED_Number(Ende, 1)\nFire(Ende, SI_1, 2, 200)", led_nr="19")
        self.assertEqual(len(errors), 1, errors)

    def test_led_to_var(self):
        self.assertEqual(self.generate("LED_to_Var(10, 2, >, 0)", led_nr="19"), [])
        self.setUp()
        self.assertEqual(self.generate("LED_to_Var(10, -57, >, 0)", led_nr="19"), [])      # LED 19 - 19 = 0
        for offset, led in (("3", "20"), ("-58", "-1")):
            self.setUp()
            errors = self.generate("LED_to_Var(10, %s, >, 0)" % offset, led_nr="19")
            self.assertEqual(len(errors), 1, errors)
            self.assertIn(" %s " % led, errors[0])
        self.setUp()
        self.assertEqual(len(self.generate("LED_to_Var(10, 0, >, 0)", led_nr="20")), 1)

    def test_soundkanal_hat_keine_leds(self):
        self.assertEqual(self.M06R.Check("SOUND_CHANNEL_PAUSE(99, SI_1)", "", "", 99, 20), [])

    def test_alle_makros_der_bibliothek_sind_aufloesbar(self):
        """Jedes Makro der Auswahlliste mit LEDs muss bei LED 100 einen Zugriff ab LED 100 ergeben."""
        import csv
        macros = self.M06R.Library_Macros()
        with open(os.path.join(ROOT, "csv", "Lib_Macros.csv"), encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f, delimiter=";"))
        head = next(i for i, r in enumerate(rows) if r and r[0] == "Typ")
        leds_col, macro_col = rows[head].index("LEDs or LED Channel"), rows[head].index("Macro")
        unresolved = []
        checked = 0
        for row in rows[head + 1:]:
            if len(row) <= macro_col or row[leds_col] in ("", "S"):
                continue
            name = row[macro_col].split("(")[0].strip()
            if name not in macros or macros[name][0] is None:
                continue                                                    # Dialog-Makros (ConstrWarnLight, Multiplexer), Kommentare
            values = {"LED": "100", "B_LED": "100", "SrcLED": "0", "Cx": "C1", "Single_Cx": "C1", "B_LED_Cx": "C1", "...": "ROOM_DARK"}
            call = "%s(%s)" % (name, ", ".join(values.get(p, "1") for p in macros[name][0]))
            found = self.M06R.Check(call, call, "", 100, 0)
            checked += 1
            if not found or min(f[2] for f in found if f[0] == "write") != 100:
                unresolved.append(name)
        self.assertGreater(checked, 150)
        self.assertEqual(unresolved, [])

    def test_include_zaehlt_alle_leds_einer_zeile(self):
        """LEDsInUse versetzt die LEDs eingebundener Blätter: C1-9 sind 3 RGB LEDs. Davor liegt die LED der Vorlagenzeile (RGB_Heartbeat)."""
        self.assertEqual(self.generate("ConstrWarnLight9(#LED, SI_1, 0, 255, 1, 1)", led_nr="1", leds="C1-9"), [])
        self.assertEqual(self.leds_in_use[0], 4)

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
