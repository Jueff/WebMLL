# Datei-Version: 1.01 (2026-12-31) - test_mainboard_pin_alias.py
# ----------------------------------------------------------------------------------------------
# Name:           test_mainboard_pin_alias.py
# Path:           test_mainboard_pin_alias.py
# Version:        1.01
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-31  Pico: GPIO16 mit Mainboard_LED verdrängt den Kanal der RGB-LED für die Identifikation (M06 1.53)
#   1.00  2026-12-28  Neu: Mainboard_LED mit Pin-Alias (zum Beispiel KEY80_P1) oder auf ESP32 und Pico GPIO17 auf Nano, ESP32, ESP32-S3 und Pico
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_mainboard_pin_alias.py   (keine Hardware nötig)

Benutzt die echten Funktionen und die echte Tabelle csv/Platform_Parameters.csv: Auflösung je Plattform, Prüfung im Makro-Dialog, erzeugte Kopfdatei mit und ohne schnelles
Update, Konfigurationsdatei (nur mit AVR-Werkzeugen), schon anders benutzte Pins. Nicht geprüft: Firmware auf echter Hardware."""
import os
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
os.environ.setdefault("MLL_DATA_DIR", tempfile.mkdtemp(prefix="mll_test_alias_"))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import headless.headless_dyn_config as DC                       # noqa: E402

GPIO = {"ESP32": {"KEY80_P1": "17", "KEY80_P2": "12", "KEY80_P5": "5", "KEY80_P8": "4", "KEY80_P10": "33"},
        "ESP32S3": {"KEY80_P1": "17", "KEY80_P2": "14", "KEY80_P5": "10", "KEY80_P8": "42", "KEY80_P12": "5"},
        "PICO": {"KEY80_P1": "22", "KEY80_P2": "10", "KEY80_P5": "26", "KEY80_P7": "21"},
        "NANO_NEW": {"KEY80_P1": "2", "KEY80_P2": "7", "KEY80_P5": "10", "KEY80_P8": "A1", "KEY80_P12": "A5"}}


class AliasTests(unittest.TestCase):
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
        import proggen.M06_Write_Header_SW as M06SW
        import proggen.M08_ARDUINO as M08
        import proggen.M25_Columns as M25
        import proggen.M30_Tools as M30
        import proggen.M42_Dyn_Config as M42
        cls.P01, cls.M02, cls.M06, cls.M06SW, cls.M08, cls.M25, cls.M30, cls.M42 = P01, M02, M06, M06SW, M08, M25, M30, M42

    def setUp(self):
        self.messages = []
        patcher = mock.patch.object(self.P01, "MsgBox", lambda text, *a, **k: self.messages.append(str(text)) or 1)
        patcher.start()
        self.addCleanup(patcher.stop)

    def select(self, board, page="DCC"):
        self.P01.ActiveWorkbook.Sheets(page).Select()
        self.M25.Make_sure_that_Col_Variables_match()
        self.P01.CellDict[self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL] = getattr(self.M02, "BOARD_" + board)
        self.M30.Clear_Platform_Parameter_Cache()

    def generate(self, board, macros, fast=False):
        """Kopfdatei mit den Makrozeilen erzeugen: (Ergebnis, Text der Kopfdatei, Ordner)"""
        out = tempfile.mkdtemp(prefix="mll_alias_")
        self.addCleanup(shutil.rmtree, out, True)
        for name in ("LEDs_AutoProg", "libraries", "Boards"):
            shutil.copytree(os.path.join(ROOT, name), os.path.join(out, name), ignore=shutil.ignore_patterns("__pycache__", ".pio"))
        header = os.path.join(out, "LEDs_AutoProg", "LEDs_AutoProg.h")
        if os.path.isfile(header):
            os.remove(header)
        self.select(board)
        self.M42.Set_Option(fast)
        rows = range(self.M02.FirstDat_Row, self.M02.FirstDat_Row + len(macros))
        try:
            for row, macro in zip(rows, macros):
                self.P01.CellDict[row, self.M02.Enable_Col] = "x"
                self.P01.CellDict[row, self.M25.Config__Col] = macro
            with mock.patch.object(self.M08, "GetWorkbookPath", lambda: out):
                ok = self.M06.Create_HeaderFile(False, HeaderOnly=True, DynamicConfig=fast)
        finally:
            for row in rows:
                self.P01.CellDict[row, self.M02.Enable_Col] = ""
                self.P01.CellDict[row, self.M25.Config__Col] = ""
        text = ""
        if os.path.isfile(header):
            with open(header, encoding="utf-8", errors="replace") as f:
                text = f.read()
        return ok, text, out

    def test_alias_je_plattform(self):
        for board, pins in GPIO.items():
            self.select(board)
            for alias, pin in pins.items():
                self.assertEqual(self.M06SW.Alias_To_Output_Pin(alias), pin, (board, alias))
                self.assertEqual(self.M06SW.Alias_To_Output_Pin(alias.lower()), pin, (board, alias))

    def test_keine_ausgaenge(self):
        for board, alias in (("ESP32", "KEY80_P9"), ("ESP32", "KEY80_P12"), ("ESP32", "LDR"), ("PICO", "KEY80_P8"), ("NANO_NEW", "LDR"), ("ESP32", "UNBEKANNT"), ("ESP32", "")):
            self.select(board)
            self.assertEqual(self.M06SW.Alias_To_Output_Pin(alias), "", (board, alias))

    def test_can_belegt_spi(self):
        self.select("ESP32", "CAN")
        self.assertEqual(self.M06SW.Alias_To_Output_Pin("KEY80_P5"), "")
        self.assertEqual(self.M06SW.Alias_To_Output_Pin("KEY80_P1"), "17")

    def test_gpio_schreibweise(self):
        for board, pin in (("ESP32", "17"), ("ESP32S3", "17"), ("PICO", "22")):
            self.select(board)
            self.assertEqual(self.M06SW.Alias_To_Output_Pin("GPIO" + pin), pin, board)
            self.assertEqual(self.M06SW.Alias_To_Output_Pin("gpio" + pin), pin, board)
        for board, name in (("ESP32", "GPIO34"), ("ESP32", "GPIO6"), ("ESP32", "GPIO99"), ("ESP32", "GPIO"), ("NANO_NEW", "GPIO2")):
            self.select(board)
            self.assertEqual(self.M06SW.Alias_To_Output_Pin(name), "", (board, name))
        ok, text, _out = self.generate("ESP32", ["Mainboard_LED(GPIO17, SI_1)", "Mainboard_LED(5, SI_1)"])
        self.assertTrue(ok, self.messages)
        self.assertIn("X(17, Mainboard_LED_GPIO17)", text)
        self.assertRegex(text, r"#define Mainboard_LED5\s+SI_1")

    def test_dialog(self):
        from _web.forms.macro_params import UserForm_Other
        form = mock.MagicMock()
        form.MAX_PAR_CNT = 14
        form.ParName = ["MB_LED"]
        form.TypA = lambda i: "MB_LED"

        def accepted(value):
            self.messages.clear()
            form.ParamVar = {"MB_LED": mock.Mock(get=lambda: value)}
            UserForm_Other.Check_Par_with_ErrMsg(form, 1, value)
            return not self.messages
        self.select("ESP32")
        for value in ("0", "16", "D2", "A5", "KEY80_P1", "key80_p1"):
            self.assertTrue(accepted(value), (value, self.messages))
        for value in ("17", "D6", "P1", "KEY80_P12", "D2 D3"):
            self.assertFalse(accepted(value), value)
        self.assertIn("KEY80_P1", self.messages[0])

    def test_kopfdatei_ohne_schnelles_update(self):
        for board, pins in GPIO.items():
            ok, text, _out = self.generate(board, ["Mainboard_LED(KEY80_P1, SI_1)", "Mainboard_LED(KEY80_P2, SI_1)"])
            self.assertTrue(ok, (board, self.messages))
            if board == "NANO_NEW":
                self.assertRegex(text, r"#define Mainboard_LED0\s+SI_1")
                self.assertRegex(text, r"#define Mainboard_LED7\s+SI_1")
                self.assertNotIn("MLL_MB_PINS", text)
            else:
                p1, p2 = pins["KEY80_P1"], pins["KEY80_P2"]
                self.assertRegex(text, r"#define Mainboard_LED_GPIO%s\s+SI_1" % p1)
                self.assertIn("#define MLL_MB_PINS(X) X(%s, Mainboard_LED_GPIO%s) X(%s, Mainboard_LED_GPIO%s)" % (p1, p1, p2, p2), text)

    def test_bisherige_eingaben_unveraendert(self):
        ok, text, _out = self.generate("ESP32", ["Mainboard_LED(1, SI_1)", "Mainboard_LED(D2, SI_1)"])
        self.assertTrue(ok, self.messages)
        self.assertRegex(text, r"#define Mainboard_LED1\s+SI_1")
        self.assertRegex(text, r"#define Mainboard_LED0\s+SI_1")
        self.assertNotIn("MLL_MB_PINS", text)

    def test_pico_gpio16_geht_vor(self):
        ok, text, _out = self.generate("PICO", ["Mainboard_LED(1, SI_1)"])
        self.assertTrue(ok, self.messages)
        self.assertIn("addLeds<NEOPIXEL, 16>", text)
        self.assertIn("#define MLL_IDENT_LED_OFFSETS", text)
        self.assertRegex(text, r"#define MLL_LED_BUS_PINS 0, 16\b")
        ok, text, _out = self.generate("PICO", ["Mainboard_LED(GPIO16, SI_1)"])
        self.assertTrue(ok, self.messages)
        self.assertEqual(self.messages, [])
        self.assertIn("X(16, Mainboard_LED_GPIO16)", text)
        self.assertNotIn("addLeds<NEOPIXEL, 16>", text)
        self.assertNotIn("MLL_IDENT_LED_OFFSETS", text)
        self.assertRegex(text, r"#define MLL_LED_BUS_PINS 0\b(?!,)")

    @unittest.skipUnless(DC.find_avr_tools([], []), "keine AVR-Werkzeuge gefunden")
    def test_schnelles_update_konfigurationsdatei(self):
        for board in ("ESP32", "ESP32S3", "PICO"):
            packed = []
            real = DC.pack_params
            with mock.patch.object(DC, "pack_params", lambda p: packed.append(p) or real(p)):
                ok, text, out = self.generate(board, ["Mainboard_LED(1, SI_1)", "Mainboard_LED(KEY80_P1, SI_1)"], fast=True)
            self.assertTrue(ok, (board, self.messages))
            self.assertTrue(os.path.isfile(os.path.join(out, "Configuration", "dyn", "mllcfg.bin")), (board, self.messages))
            entries = [e[:2] for e in packed[-1]["mainboard"]]
            self.assertEqual(entries, [(13 if board == "PICO" else 255, 1), (int(GPIO[board]["KEY80_P1"]), 1)], board)
            firmware = re.sub(r"(?s)//MLLDYN_BEGIN.*?//MLLDYN_END", "", text)
            self.assertNotIn("MLL_MB_PINS", firmware)

    def test_ungueltiger_alias(self):
        ok, _text, _out = self.generate("ESP32", ["Mainboard_LED(KEY80_P12, SI_1)"])
        self.assertFalse(ok)
        self.assertTrue(any("KEY80_P12" in m for m in self.messages), self.messages)

    def test_pin_schon_benutzt(self):
        self.select("ESP32")
        SW = self.M06SW
        base = dict(SwitchA_InpCnt=0, SwitchB_InpCnt=0, SwitchC_InpCnt=0, SwitchD_InpCnt=0, SwitchD_InpLst="12 26 25", RST_Pin_Number="33", CLK_Pin_Number="15", Read_LDR=False,
                    Serial_PinLst="", DMX_LedChan=-1, LED_PINNr_List="27 32 16", Get_LED_Controller_List=lambda: [(0, "27", 0, 20)])

        def free(pin, **changes):
            with mock.patch.multiple(SW, **dict(base, **changes)):
                return SW.Check_Mainboard_LED_Pins({pin: "KEY80_TEST"})
        self.assertTrue(free("12"))
        self.assertFalse(free("12", SwitchD_InpCnt=1))
        self.assertTrue(free("33"))
        self.assertFalse(free("33", SwitchB_InpCnt=1))
        self.assertTrue(free("32"))                                            # LED Kanal 1 ohne LEDs
        self.assertFalse(free("32", DMX_LedChan=1))
        self.assertFalse(free("27"))
        self.assertFalse(free("17", Serial_PinLst="17 "))
        self.assertIn("KEY80_TEST", self.messages[-1])

    def test_uebersetzung(self):
        import proggen.M09_Language as M09
        with mock.patch.object(M09, "Get_ExcelLanguage", lambda *a: 1):
            self.assertEqual(M09.Get_Language_Str("Pin-Alias (zum Beispiel KEY80_P1) oder auf ESP32 und Pico GPIO17"), "pin alias (for example KEY80_P1) or GPIO17 on ESP32 and Pico")


if __name__ == "__main__":
    unittest.main()
