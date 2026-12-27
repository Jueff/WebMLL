# Datei-Version: 1.00 (2026-12-27) - test_web_languages.py
# ----------------------------------------------------------------------------------------------
# Name:           test_web_languages.py
# Path:           test_web_languages.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu (Version 6.83, Issue 331): Vollständigkeit der Übersetzungen in Web_Languages.csv
# ----------------------------------------------------------------------------------------------
"""Prüft csv/Web_Languages.csv: BOM, 7 gefüllte Spalten, keine doppelten Texte, gleiche Platzhalter in allen Sprachen.

Aufruf: python test_web_languages.py"""
import csv
import os
import re
import unittest

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv", "Web_Languages.csv")
PLACEHOLDER = re.compile(r"\{[A-Za-z_]\w*[^{}]*\}")


class TestWebLanguages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(FILE, encoding="utf-8-sig", newline="") as fh:
            cls.rows = [r for r in csv.reader(fh, delimiter=";") if r]

    def test_bom(self):
        with open(FILE, "rb") as fh:
            self.assertEqual(fh.read(3), b"\xef\xbb\xbf")

    def test_spalten(self):
        self.assertEqual([r[0][:60] for r in self.rows if len(r) != 7], [])

    def test_alle_sprachen_gefuellt(self):
        self.assertEqual([r[0][:60] for r in self.rows if not all(c.strip() for c in r)], [])

    def test_keine_doppelten_texte(self):
        seen, double = set(), []
        for row in self.rows:
            if row[0] in seen:
                double.append(row[0][:60])
            seen.add(row[0])
        self.assertEqual(double, [])

    def test_platzhalter(self):
        wrong = [r[0][:60] for r in self.rows if any(set(PLACEHOLDER.findall(c)) != set(PLACEHOLDER.findall(r[0])) for c in r[1:])]
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
