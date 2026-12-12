# Datei-Version: 1.00 (2026-12-12) - test_sheet_tabs_hide.py
# ----------------------------------------------------------------------------------------------
# Name:           test_sheet_tabs_hide.py
# Path:           test_sheet_tabs_hide.py
# Version:        1.00
# Last Update:    2026-12-12
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-12  Neu: Tabelle verstecken zaehlt nur regulaere Reiter (Fehlermeldung: Config und Languages tauchten auf), web_sheet_tabs 1.07
# ----------------------------------------------------------------------------------------------
"""Tests fuer can_hide und next_after_hide (web_sheet_tabs 1.07)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _web import web_sheet_tabs as WT  # noqa: E402


class HideTest(unittest.TestCase):
    def test_last_tab_cannot_be_hidden(self):
        self.assertFalse(WT.can_hide(["DCC"], "DCC"))
        self.assertTrue(WT.can_hide(["DCC", "GS"], "GS"))

    def test_system_sheet_shown_as_active(self):
        # Config steht nur als aktives Blatt da: Verlassen erlaubt, wenn ein regulaerer Reiter da ist
        self.assertTrue(WT.can_hide(["DCC"], "Config"))
        self.assertEqual(WT.next_after_hide(["DCC", "GS"], "Config"), "DCC")

    def test_next_is_right_neighbour_then_left(self):
        shown = ["DCC", "Landmaschinen", "GS", "STW (2)"]
        self.assertEqual(WT.next_after_hide(shown, "Landmaschinen"), "GS")
        self.assertEqual(WT.next_after_hide(shown, "STW (2)"), "GS")
        self.assertEqual(WT.next_after_hide(["DCC", "STW (2)"], "STW (2)"), "DCC")

    def test_never_a_system_sheet(self):
        # Reihenfolge der Arbeitsmappe: Kopien hinter den Systemblaettern; Nachfolger nur aus den regulaeren Reitern
        self.assertEqual(WT.next_after_hide(["DCC", "GS"], "GS"), "DCC")
        self.assertIsNone(WT.next_after_hide(["GS"], "GS"))


if __name__ == "__main__":
    unittest.main()
