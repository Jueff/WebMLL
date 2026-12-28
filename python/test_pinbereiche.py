# Datei-Version: 1.02 (2026-12-28) - test_pinbereiche.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pinbereiche.py
# Path:           test_pinbereiche.py
# Version:        1.02
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Plattform-Parameter kommen aus der CSV-Datei statt aus dem Blatt (M30_Tools 1.06). Zeilen mit '# v1.02'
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
        rows = {"A_Pins": ["A_Pins", "", "14-19", "1-2 4-18 21", " 26 27 "], "LedCount": ["LedCount", "", "1-3", "4-5", "6-7"]}  # v1.02: Inhalt der CSV-Datei statt des Blatts
        with mock.patch.object(M30, "_Csv_Platform_Rows", {"header": header, "rows": rows}), mock.patch.object(M30, "PlatformParams", {}), \
                mock.patch.object(M30, "Csv_Platform_Value", side_effect=M30.Csv_Platform_Value) as value:  # v1.02
            self.assertEqual(M30.Get_Platform_String("AM328", "A_Pins"), "14 15 16 17 18 19")
            self.assertEqual(M30.Get_Platform_String("ESP32", "A_Pins").strip(), "1 2 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 21")
            self.assertEqual(M30.Get_Platform_String("PICO", "A_Pins"), " 26 27 ")
            self.assertEqual(M30.Get_Platform_String("AM328", "LedCount"), "1-3")
            before = value.call_count  # v1.02
            for _ in range(5):                                 # fehlt in der Tabelle: nur beim ersten Mal suchen (sonst bei jedem Senden, Farb Test langsam)
                self.assertEqual(M30.Get_Platform_String("AM328", "TxRepeat", True, True), "")
            self.assertEqual(value.call_count, before + 1)  # v1.02
            with mock.patch.object(M30, "Show_Missing_Platform_Parameter_Error") as show:
                self.assertEqual(M30.Get_Platform_String("AM328", "TxRepeat"), "")
            show.assert_called_once_with("AM328", "TxRepeat")


if __name__ == "__main__":
    unittest.main()
