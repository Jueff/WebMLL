# Datei-Version: 1.00 (2026-12-14) - test_led_nr_inaktiv.py
# Name: test_led_nr_inaktiv.py
# Path: test_led_nr_inaktiv.py
# Version: 1.00
# Last Update: 2026-12-14
# Author: Jürgen Winkler
# Licence: LGPL V2.1
# History of Change:
#   1.00  2026-12-14  Test: Clear_LED_Nr_Columns leert die LED-Nummer einer inaktiven Zeile (Forum 1349)
"""Die LED-Nummer einer inaktiven Zeile muss leer werden.

Die Zellen werden wie in ExcelAPI.XLA_Application nachgebildet: P01.Cells liefert bei jedem Aufruf ein
neues Objekt, ein dort gesetztes Attribut Formula aendert den Zellwert nicht.
"""
import unittest
from unittest.mock import patch

from proggen import M20_PageEvents_a_Functions as M20


class _Cell:
    def __init__(self, store, key):
        self._store = store
        self._key = key
        self.Formula = ""

    @property
    def Value(self):
        return self._store.get(self._key, "")

    @Value.setter
    def Value(self, value):
        self._store[self._key] = value


class _P01:
    def __init__(self):
        self.store = {}

    def Cells(self, r, c):
        return _Cell(self.store, (r, c))


class ClearLedNrTests(unittest.TestCase):
    def test_inaktive_zeile_wird_geleert(self):
        p01 = _P01()
        col = M20.M25.LED_Nr__Col
        p01.store[(7, col)] = "7"
        p01.store[(8, col)] = "8"
        with patch.object(M20, "P01", p01):
            M20.Clear_LED_Nr_Columns(7)
        self.assertEqual(p01.store[(7, col)], "")
        self.assertEqual(p01.store[(8, col)], "8")

    def test_except_col_bleibt(self):
        p01 = _P01()
        col = M20.M25.LED_Nr__Col
        p01.store[(7, col)] = "7"
        with patch.object(M20, "P01", p01):
            M20.Clear_LED_Nr_Columns(7, col)
        self.assertEqual(p01.store[(7, col)], "7")


if __name__ == "__main__":
    unittest.main()
