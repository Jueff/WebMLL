# Datei-Version: 1.00 (2026-12-27) - test_attiny_gbm_filter.py
# Author: Jürgen Winkler
# Prüft die Rückmelder Adressen 'RM Modul.Port' (Get_RM_Addr, Blattzeile) und die CAN Filter Defines der ATTiny GBM Rückmelder in der Kopfdatei (bis 4 Module: Hardware Filter ATTINY_GBM_FILTER1..4, mehr: Software Filter).
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proggen.M06_Write_Header as M06
import proggen.M06_Write_Header_SW as M06SW


class Zelle(str):
    """Zellinhalt, wie ein Text vergleichbar und mit .Value"""
    Value = property(str)


class AttinyGbmFilterTest(unittest.TestCase):
    def setUp(self):
        saved = (M06SW.USE_ATTiny_CAN_GBM, M06SW.ATTINY_GBM_CHECK_ERROR, M06SW.ATTINY_GBM_SW_Filter)
        self.addCleanup(lambda: (setattr(M06SW, "USE_ATTiny_CAN_GBM", saved[0]), setattr(M06SW, "ATTINY_GBM_CHECK_ERROR", saved[1]),
                                 setattr(M06SW, "ATTINY_GBM_SW_Filter", saved[2])))
        M06SW.USE_ATTiny_CAN_GBM = True
        M06SW.ATTINY_GBM_CHECK_ERROR = False
        patcher = mock.patch.object(M06.M09, "Get_Language_Str", side_effect=lambda text, *args: text)  # ohne geladene Arbeitsmappe
        patcher.start()
        self.addCleanup(patcher.stop)

    def header(self, modules):
        M06SW.ATTINY_GBM_SW_Filter = "".join("0x%02X, " % m for m in modules)  # Aufbau wie in Get_RM_Addr
        with tempfile.TemporaryDirectory() as folder:
            name = os.path.join(folder, "header.h")
            M06.VBFiles.openFile(99, name, "w")
            try:
                M06.Write_ATTINY_GBM_H_if_used(99)
            finally:
                M06.VBFiles.closeFile(99)
            with open(name) as handle:
                return handle.read()

    def filter_lines(self, text):
        return [line for line in text.splitlines() if line.startswith("#define ATTINY_GBM_FILTER")]

    def test_ein_modul(self):
        self.assertEqual(self.filter_lines(self.header([0])), ["#define ATTINY_GBM_FILTER1 0x300"])

    def test_vier_module_fortlaufend_nummeriert(self):
        text = self.header([0, 1, 0x2A, 0xFF])
        self.assertEqual(self.filter_lines(text), ["#define ATTINY_GBM_FILTER1 0x300", "#define ATTINY_GBM_FILTER2 0x301",
                                                   "#define ATTINY_GBM_FILTER3 0x32A", "#define ATTINY_GBM_FILTER4 0x3FF"])
        self.assertIn("#define Is_in_ATTINY_GBM_SW_Filter(x) 1", text)
        self.assertNotIn("#define ATTINY_GBM_SW_FILTER", text)

    def test_fuenf_module_software_filter(self):
        text = self.header([0, 1, 2, 3, 4])
        self.assertIn("#define ATTINY_GBM_SW_FILTER", text)
        self.assertIn("#define ATTINY_GBM_FILTER_BUFF1   0x0300", text)
        self.assertIn("0x00, 0x01, 0x02, 0x03, 0x04, ", text)
        self.assertNotIn("#define ATTINY_GBM_FILTER1", text)

    def test_check_error_ohne_filter(self):
        M06SW.ATTINY_GBM_CHECK_ERROR = True
        text = self.header([])
        self.assertIn("#define ATTINY_GBM_CHECK_ERROR", text)
        self.assertEqual(self.filter_lines(text), [])
        self.assertNotIn("Is_in_ATTINY_GBM_SW_Filter", text)

    def test_ohne_attiny_gbm_keine_ausgabe(self):
        M06SW.USE_ATTiny_CAN_GBM = False
        self.assertEqual(self.header([0]), "")

    def rm_addr(self, text):
        M06SW.ATTINY_GBM_SW_Filter = ""
        with mock.patch.object(M06, "Add_to_Err") as error, mock.patch.object(M06.P01, "Cells"):
            return M06.Get_RM_Addr(text, 4), error.called

    def test_rm_adresse(self):
        self.assertEqual(self.rm_addr("RM 300.1"), (1, False))
        self.assertEqual(M06SW.ATTINY_GBM_SW_Filter, "0x00, ")
        self.assertFalse(M06SW.ATTINY_GBM_CHECK_ERROR)
        self.assertEqual(self.rm_addr("RM 3ff.f"), (0xFFF, False))

    def test_port_ab_8_prueft_fehlerflags(self):
        self.assertEqual(self.rm_addr("RM 301.8"), (0x18, False))
        self.assertTrue(M06SW.ATTINY_GBM_CHECK_ERROR)

    def test_ungueltige_rm_adresse_meldet_fehler(self):
        for text in ("RM ", "RM 300", "RM 300.", "RM .1", "RM 300.1.2", "RM 30.01", "RM 30x.1", "RM 300.g", "RM 300.0", "RM 200.1", "RM 400.1"):
            with self.subTest(text=text):
                self.assertEqual(self.rm_addr(text), (-1, True))
                self.assertEqual(M06SW.ATTINY_GBM_SW_Filter, "")

    def test_modul_nur_einmal_im_filter(self):
        with mock.patch.object(M06.P01, "Cells"):
            for text in ("RM 300.1", "RM 300.2", "RM 301.1"):
                M06.Get_RM_Addr(text, 4)
        self.assertEqual(M06SW.ATTINY_GBM_SW_Filter, "0x00, 0x01, ")

    def test_blattzeile_bis_kopfdatei(self):
        col = M06.M25
        patcher = mock.patch.multiple(col, create=True, Page_ID="DCC", DCC_or_CAN_Add_Col=4, Inp_Typ_Col=5, InCnt___Col=13, Config__Col=12, LEDs____Col=11, LED_Nr__Col=14, LED_Cha_Col=15)  # Spalten eines DCC Blattes
        patcher.start()
        self.addCleanup(patcher.stop)
        cells = {M06.M02.Enable_Col: "x", col.DCC_or_CAN_Add_Col: "RM 300.1", col.InCnt___Col: "2", col.LED_Cha_Col: "", col.LEDs____Col: "1",
                 col.LED_Nr__Col: "", col.Config__Col: "// Test"}
        cell = lambda row, column: Zelle(cells[column]) if column == col.InCnt___Col else cells.get(column, "")
        names = ("Ext_AddrTxt", "InChTxt", "ConfigTxt", "ErrorText", "Store_ValuesTxt", "Store_Val_Written", "AddrComment")
        with mock.patch.multiple(M06, create=True, Channel=0, LEDNr=0, CurrentCounterId=0, Previous_LEDChannel=0, Start_LED_Channel=[0] * 10, **{n: "" for n in names}), \
                mock.patch.object(M06.P01, "Cells", cell), mock.patch.object(M06.P01, "Rows"), mock.patch.object(M06.P01, "set_statusmessage"), \
                mock.patch.object(M06, "Get_Description", return_value="Test"), mock.patch.object(M06, "Generate_Config_Line", return_value=""), \
                mock.patch.object(M06, "GetMacroStoreType", return_value=M06.M02.MST_None):
            M06.P01.Rows.return_value.EntireRow.Hidden = False
            self.assertTrue(M06.ProcessLine(4, False, 0, [0] * 10, [0] * 10, [0] * 10))
            self.assertEqual(M06.ErrorText, "")
            self.assertIn("O_RET_MSG", M06.Ext_AddrTxt)
            self.assertIn("INCH_DCC_300_1_RET_MSG", M06.InChTxt)


if __name__ == "__main__":
    unittest.main()
