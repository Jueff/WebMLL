# Datei-Version: 1.00 (2026-12-27) - test_attiny_gbm_filter.py
# Author: Jürgen Winkler
# Prüft die CAN Filter Defines der ATTiny GBM Rückmelder in der Kopfdatei (bis 4 Module: Hardware Filter ATTINY_GBM_FILTER1..4, mehr: Software Filter).
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proggen.M06_Write_Header as M06
import proggen.M06_Write_Header_SW as M06SW


class AttinyGbmFilterTest(unittest.TestCase):
    def setUp(self):
        saved = (M06SW.USE_ATTiny_CAN_GBM, M06SW.ATTINY_GBM_CHECK_ERROR, M06SW.ATTINY_GBM_SW_Filter)
        self.addCleanup(lambda: (setattr(M06SW, "USE_ATTiny_CAN_GBM", saved[0]), setattr(M06SW, "ATTINY_GBM_CHECK_ERROR", saved[1]),
                                 setattr(M06SW, "ATTINY_GBM_SW_Filter", saved[2])))
        M06SW.USE_ATTiny_CAN_GBM = True
        M06SW.ATTINY_GBM_CHECK_ERROR = False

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


if __name__ == "__main__":
    unittest.main()
