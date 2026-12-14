# Datei-Version: 1.01 (2026-12-14) - test_fast_paths.py
# ----------------------------------------------------------------------------------------------
# Name:           test_fast_paths.py
# Path:           test_fast_paths.py
# Version:        1.01
# Last Update:    2026-12-14
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-11  Makrosuche: DMX512 und ESP32-Erweiterung werden ueber den ganzen Text gefunden (Version 6.21)
#   1.01  2026-12-14  test_esp32_extension: Zeilenenden vor dem Umwandeln in \r\n vereinheitlichen (Issue 168, Windows)
# ----------------------------------------------------------------------------------------------
"""Tests fuer fast_paths.make_fast_find mit den echten Zeilen aus csv/Lib_Macros.csv"""
import csv
import unittest
from pathlib import Path

import fast_paths

ROOT = Path(__file__).resolve().parent
FIRST_ROW, MACRO_COL, FIND_COL = 1, 15, 16


class _TkSheet:
    version = 1

    def __init__(self, rows):
        self.rows = rows

    def get_data(self, r, c):
        row = self.rows[r]
        return row[c] if c < len(row) else ""


class _Sheet:
    def __init__(self, rows):
        self.tksheet = _TkSheet(rows)


class FastFindTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "csv" / "Lib_Macros.csv").open(encoding="utf-8-sig", newline="") as f:
            cls.rows = [r for r in csv.reader(f, delimiter=";")]
        sheet = _Sheet(cls.rows)
        cls.find = staticmethod(fast_paths.make_fast_find(lambda: sheet, FIRST_ROW, FIND_COL, lambda _sh: len(cls.rows), MACRO_COL))

    def row_of(self, find_name):
        return next(i + 1 for i, r in enumerate(self.rows) if len(r) > FIND_COL - 1 and r[FIND_COL - 1] == find_name)

    def test_dmx512(self):
        self.assertEqual(self.find("// Use_DMX512()"), self.row_of("// Use_DMX512()"))

    def test_esp32_extension(self):
        row = self.row_of("ESP_Extentions")
        text = self.rows[row - 1][MACRO_COL - 1]
        self.assertEqual(self.find(text), row)
        # self.assertEqual(self.find(text.replace("\n", "\r\n")), row)  # Zeilenenden aus der Tabelle  # v1.01 (entfallen)
        self.assertEqual(self.find(text.replace("\r\n", "\n").replace("\n", "\r\n")), row)  # v1.01: Zeilenenden aus der Tabelle; vorher vereinheitlichen, die CSV kann schon \r\n enthalten (Issue 168)

    def test_normal_macro_unchanged(self):
        self.assertEqual(self.find("Const(#LED, C_ALL, SI_1, 0, 255)"), self.row_of("Const("))

    def test_unknown_pattern_not_found(self):
        self.assertEqual(self.find("PatternT1(#LED, 28, SI_1, 1, 0, 255, 0, 0, 1 Sec, 1)"), 0)


if __name__ == "__main__":
    unittest.main()
