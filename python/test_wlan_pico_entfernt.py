# Datei-Version: 1.00 (2026-12-27) - test_wlan_pico_entfernt.py
# ----------------------------------------------------------------------------------------------
# Name:           test_wlan_pico_entfernt.py
# Path:           test_wlan_pico_entfernt.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu (Issue 332): alte Dateien mit dem WLAN-Pico laden, Anschlussliste ohne zeroconf
# ----------------------------------------------------------------------------------------------
"""Der WLAN-Pico ist entfallen (Issue 332): Alte Dateien mit WLAN=Yes in den Build Optionen oder einem Anschluss 'IP:...' lassen sich laden, die Blätter stehen danach
auf dem normalen Pico, und es kommt genau ein Hinweis. ESP32 bleiben unverändert."""
import json
import os
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
DATA = os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")


class WlanPicoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import userdata
        from headless.headless_app_controller import HeadlessAppController
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.page = HeadlessProgGeneratorPage(ctrl)
        import ExcelAPI.XLA_Application as P01
        import proggen.M02_Public as M02
        import proggen.M07_COM_Port as M07
        import proggen.M18_Save_Load as M18
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        cls.P01, cls.M02, cls.M07, cls.M18, cls.M25, cls.M28 = P01, M02, M07, M18, M25, M28
        cls.wb = cls.page.workbook
        cls.OLD = M02.BOARD_PICO + ",WLAN=Yes"

    def setUp(self):
        self.wb.Sheets("DCC").Select()
        self.M25.Make_sure_that_Col_Variables_match(self.P01.ActiveSheet)

    def cells(self, name="DCC"):
        sheet = self.wb.Sheets(name)
        self.M25.Make_sure_that_Col_Variables_match(sheet)
        return sheet.Cells(self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL), sheet.Cells(self.M02.SH_VARS_ROW, self.M25.COMPort_COL)

    def fill(self, board, port):
        opt, com = self.cells()
        opt.Value, com.Value = board, port

    def values(self):
        opt, com = self.cells()
        return str(opt.Value), str(com.Value)

    def test_workbook_with_wlan_pico(self):
        self.fill(self.OLD, "IP:192.168.1.5")
        path = os.path.join(DATA, "alt.json")
        self.wb.SaveWorkbook(path)
        with open(path, encoding="utf-8") as handle:
            self.assertIn("WLAN=Yes", handle.read())
        self.fill(self.M02.BOARD_NANO_NEW, "COM3")
        with mock.patch.object(self.P01, "MsgBox") as box:
            self.wb.Load(filename=path)
        self.assertEqual(self.values(), (self.M02.BOARD_PICO, "COM?"))
        box.assert_called_once()
        self.assertIn("DCC", box.call_args[0][0])
        self.assertEqual(self.P01.ActiveSheet.Name, "DCC")

    def test_pgf_with_wlan_pico(self):
        self.fill(self.OLD, "COM7")
        path = os.path.join(DATA, "alt.MLL_pgf")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Head:\tProgram_Generator configuration file\tV1.0\nSheet:\tDCC\tDCC\nBoard\t" + self.OLD + "\nLine:\tAct\t\t\t\t\tTest\t\t\tRGB_Heartbeat(#LED)\t0\t1\t0\t0\t0\n")
        with mock.patch.object(self.P01, "MsgBox") as box:
            self.assertTrue(self.M18.Read_PGF(path, ToActiveSheet=True))
        self.assertEqual(self.values(), (self.M02.BOARD_PICO, "COM7"))
        box.assert_called_once()

    def test_other_boards_stay(self):
        for board, port in ((self.M02.BOARD_ESP32, "COM4"), (self.M02.BOARD_PICO, "COM5"), (self.M02.BOARD_NANO_NEW, "COM?")):
            self.fill(board, port)
            with mock.patch.object(self.P01, "MsgBox") as box:
                self.assertEqual(self.M28.Replace_WLAN_Pico(self.wb.sheets), [])
            box.assert_not_called()
            self.assertEqual(self.values(), (board, port))

    def test_port_list_without_zeroconf(self):
        """Auch mit WLAN=Yes im Blatt kommt die Liste von den USB-Anschlüssen, nie der Anschluss 'Fehler'"""
        self.fill(self.OLD, "COM5")
        with mock.patch.object(self.M07.HP, "list_ports", return_value=[]):
            self.assertEqual(self.M07.EnumComPorts(True, [])[0], [])

    def test_options_open_with_pico(self):
        """Das Fenster Hardware Optionen kennt den WLAN-Pico nicht mehr, die ESP32-S3 behalten ihre Werte"""
        import proggen.F00_mainbuttons as F00
        form = F00.UserForm_Options
        self.assertNotIn("PICO_WLAN_L", form.radiobuttons)
        for name, entry in form.radiobuttons.items():
            self.assertEqual(form.boardlist[entry["value"]], entry["board"], name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
