# Datei-Version: 1.01 (2026-12-28) - test_viewswitch.py
# ----------------------------------------------------------------------------------------------
# Name:           test_viewswitch.py
# Path:           test_viewswitch.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.01'
#   1.00  2026-12-05  Neu (Version 6.07): ein Ansicht-Knopf, Reihenfolge Tabelle -> Grafik -> Beides, Tooltip mit allen Ansichten, Texte in Web_Languages.csv
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_viewswitch.py"""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from _web import web_viewswitch as V  # noqa: E402


class ViewSwitchTexts(unittest.TestCase):
    def test_order(self):
        self.assertEqual(V.next_view("Tabelle"), "Grafik")
        self.assertEqual(V.next_view("Grafik"), "Beides")
        self.assertEqual(V.next_view("Beides"), "Tabelle")
        self.assertEqual(V.next_view("xyz"), "Tabelle")

    def test_tooltip(self):
        tip = V.tooltip_text("Grafik")
        first, second = tip.split("\n")
        self.assertEqual(first, "Ansichten der Reihe nach: Tabelle → Grafik (aktiv) → Beides → von vorn")
        self.assertTrue(second.startswith("Klick: Beides."))

    def test_tooltip_translated_labels(self):
        tip = V.tooltip_text("Beides", {"Tabelle": "Table", "Grafik": "Graphic", "Beides": "Both"})
        self.assertIn("Table → Graphic → Both (aktiv)", tip)
        self.assertIn("Klick: Table.", tip)

    def test_texts_in_languages(self):
        # with open(os.path.join(ROOT, "csv", "Web_Languages.csv"), encoding="utf-8-sig", newline="") as f:  # v1.01 (entfallen)
            # rows = {row[0]: row for row in csv.reader(f, delimiter=";") if row}  # v1.01 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.01
        rows = {row[0]: row for row in catalog_rows()}  # v1.01
        for text in (V.TIP_VIEWS, V.TIP_ACTIVE, V.TIP_CLICK):
            self.assertIn(text, rows)
            self.assertEqual(len(rows[text]), 7)
            for cell in rows[text]:
                for name in ("{views}", "{view}"):
                    self.assertEqual(name in cell, name in text, cell)


if __name__ == "__main__":
    unittest.main()
