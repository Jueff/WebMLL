# Datei-Version: 1.00 (2026-12-15) - test_pinlisten.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pinlisten.py
# Path:           test_pinlisten.py
# Version:        1.00
# Last Update:    2026-12-15
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-15  Neu: Pin-Listen der Plattformparameter brauchen keine Leerzeichen am Anfang und Ende (M06_Write_Header_SW 1.20)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_pinlisten.py   (keine Hardware nötig)

Prüft mit den echten Funktionen Pin_In_List und Set_PinNrLst_if_Matching aus proggen/M06_Write_Header_SW.py, dass die Pin-Listen aus csv/Platform_Parameters.csv
mit und ohne Leerzeichen am Anfang und Ende gleich behandelt werden (SPI_Pins, A_Pins, I_Pins, O_Pins, OV_Pins, Pu_Pins), und dass die Datei den Hinweis nicht mehr enthält."""
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import proggen.M06_Write_Header_SW as M06            # noqa: E402
import proggen.M30_Tools as M30                      # noqa: E402
import proggen.M25_Columns as M25                    # noqa: E402


class PinInListTests(unittest.TestCase):
    def test_with_and_without_blanks(self):
        for lst in (" 2 3 A0 ", "2 3 A0", "  2   3 A0", "2 3 A0 ", " 2 3 A0"):
            for pin in ("2", "3", "A0", 2):
                self.assertTrue(M06.Pin_In_List(lst, pin), (lst, pin))
            for pin in ("1", "4", "A", "0", "A1", ""):
                self.assertFalse(M06.Pin_In_List(lst, pin), (lst, pin))

    def test_whole_entries_only(self):
        self.assertFalse(M06.Pin_In_List("10 11 12", "1"))
        self.assertFalse(M06.Pin_In_List("10 11 12", "0"))
        self.assertTrue(M06.Pin_In_List("10 11 12", "12"))
        self.assertFalse(M06.Pin_In_List("A10", "A1"))

    def test_empty_list(self):
        self.assertFalse(M06.Pin_In_List("", "2"))
        self.assertFalse(M06.Pin_In_List(None, "2"))


class SetPinNrLstTests(unittest.TestCase):
    def _call(self, platform, line, name="Switch_Pins(", pintyp="I", maxcnt=10):
        def get(par, empty=False, silent=False):
            return platform[par]
        with mock.patch.object(M30, "Get_Current_Platform_String", get), mock.patch.object(M30, "AliasToPin", lambda p: p), \
                mock.patch.object(M25, "Page_ID", "Schalter", create=True), mock.patch.object(M06.P01, "MsgBox", lambda *a, **k: 0), \
                mock.patch.object(M06.M09, "Get_Language_Str", lambda t, *a, **k: t), mock.patch.object(M06, "_Board_Hint", lambda pin, typ: ""):
            ok, dest = M06.Set_PinNrLst_if_Matching(line, name, "", pintyp, maxcnt)
        return ok, dest

    def test_same_result_with_and_without_blanks(self):
        for blanks in (True, False):
            def wrap(s):
                return " %s " % s if blanks else s
            platform = {"SPI_Pins": wrap("10 11 12"), "I_Pins": wrap("2 3 4 5 A0 A1")}
            self.assertEqual(self._call(platform, "Switch_Pins(2 A1)"), (True, "2 A1"), blanks)
            self.assertEqual(self._call(platform, "Switch_Pins(10 12)"), (True, "10 12"), blanks)    # SPI Pins gelten mit
            ok, dest = self._call(platform, "Switch_Pins(2 9)")                                      # 9 ist nicht gültig
            self.assertEqual((ok, dest), (False, ""), blanks)

    def test_no_spi_pins(self):
        platform = {"SPI_Pins": "", "I_Pins": "2 3"}
        self.assertEqual(self._call(platform, "Switch_Pins(3)"), (True, "3"))


class CsvTests(unittest.TestCase):
    def test_hint_removed_from_file(self):
        text = open(os.path.join(HERE, "csv", "Platform_Parameters.csv"), encoding="utf-8-sig").read()
        self.assertNotIn("leading & trailing blanks", text)

    def test_real_lists_work_without_blanks(self):
        import csv
        with open(os.path.join(HERE, "csv", "Platform_Parameters.csv"), encoding="utf-8-sig", newline="") as f:
            rows = {r[0]: r for r in csv.reader(f, delimiter=";") if r}
        for name in ("A_Pins", "I_Pins", "O_Pins", "OV_Pins", "Pu_Pins"):
            for col in (2, 3, 4):
                stripped = rows[name][col].strip()
                for pin in stripped.split():
                    self.assertTrue(M06.Pin_In_List(stripped, pin), (name, col, pin))


if __name__ == "__main__":
    unittest.main(verbosity=2)
