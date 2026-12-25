# Datei-Version: 1.01 (2026-12-25) - test_pinbereiche.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pinbereiche.py
# Path:           test_pinbereiche.py
# Version:        1.01
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-25  Fehlender Parameter: mit Silent nur einmal im Blatt suchen, ohne Silent kommt die Fehlermeldung (M30_Tools 1.05)
#   1.00  2026-12-15  Neu: Pin-Bereiche x-y in den Pin-Listen (*_Pins) der Plattformparameter (M30_Tools 1.04)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_pinbereiche.py   (keine Hardware nötig)

Prüft mit den echten Funktionen M30.Expand_Pin_Ranges und M30.Get_Platform_String, dass ein Bereich wie 1-3 in den Pin-Listen
aufgelöst wird (alle Plattformen), andere Parameter und Namen wie A0 unverändert bleiben."""
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import proggen.M30_Tools as M30                      # noqa: E402


class ExpandTests(unittest.TestCase):
    def test_ranges(self):
        E = M30.Expand_Pin_Ranges
        self.assertEqual(E("A_Pins", "1-3 7 10-12"), "1 2 3 7 10 11 12")
        self.assertEqual(E("A_Pins", " 1-2 4-18 21 "), " 1 2 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 21 ")
        self.assertEqual(E("I_Pins", "5-3"), "5 4 3")
        self.assertEqual(E("O_Pins", "7-7"), "7")

    def test_unchanged(self):
        E = M30.Expand_Pin_Ranges
        self.assertEqual(E("A_Pins", " 2 3 A0 A1 "), " 2 3 A0 A1 ")
        self.assertEqual(E("A_Pins", "A0-A3 V"), "A0-A3 V")
        self.assertEqual(E("LedCount", "1-3"), "1-3")        # kein *_Pins-Parameter
        self.assertEqual(E("A_Pins", ""), "")
        self.assertEqual(E("A_Pins", 5), 5)


class GetPlatformStringTests(unittest.TestCase):
    def test_get_platform_string_expands(self):
        header = ["Settings Name", "Comment", "AM328", "ESP32", "PICO"]
        rows = [[""] * 5, [""] * 5, header,
                ["A_Pins", "", "14-19", "1-2 4-18 21", " 26 27 "],
                ["LedCount", "", "1-3", "4-5", "6-7"]]

        class Hit:
            def __init__(self, row, col):
                self.Row, self.Column = row, col

        class Rng:
            def __init__(self, kind):
                self.kind = kind

            def Find(self, **kw):
                what = kw["What"]
                if self.kind == "col":
                    return Hit(3, header.index(what) + 1) if what in header else None
                for i, r in enumerate(rows):
                    if i >= 3 and r[0] == what:
                        return Hit(i + 1, 1)
                return None

        class Sheet:
            def Cells(self, r, c):
                return rows[r - 1][c - 1] if r <= len(rows) and c <= 5 else ""

            def Range(self, a, b):
                return Rng(self._kind())  # Aufrufe wechseln: erst Plattformzeile, dann Parameterspalte

            def _kind(self):
                self.n = getattr(self, "n", 0) + 1
                return "col" if self.n % 2 == 1 else "row"

        wb = mock.Mock()
        wb.Sheets.return_value = Sheet()
        with mock.patch.object(M30.PG, "ThisWorkbook", wb), mock.patch.object(M30, "PlatformParams", {}), \
                mock.patch.object(M30, "LastUsedRowIn", lambda s: len(rows)):
            self.assertEqual(M30.Get_Platform_String("AM328", "A_Pins"), "14 15 16 17 18 19")
            self.assertEqual(M30.Get_Platform_String("ESP32", "A_Pins").strip(), "1 2 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 21")
            self.assertEqual(M30.Get_Platform_String("PICO", "A_Pins"), " 26 27 ")
            self.assertEqual(M30.Get_Platform_String("AM328", "LedCount"), "1-3")
            before = wb.Sheets.call_count
            for _ in range(5):                                 # fehlt im Blatt: nur beim ersten Mal suchen (sonst bei jedem Senden, Farb Test langsam)
                self.assertEqual(M30.Get_Platform_String("AM328", "TxRepeat", True, True), "")
            self.assertEqual(wb.Sheets.call_count, before + 1)
            with mock.patch.object(M30, "Show_Missing_Platform_Parameter_Error") as show:
                self.assertEqual(M30.Get_Platform_String("AM328", "TxRepeat"), "")
            show.assert_called_once_with("AM328", "TxRepeat")


if __name__ == "__main__":
    unittest.main()
