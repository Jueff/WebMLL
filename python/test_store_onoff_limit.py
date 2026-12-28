# ----------------------------------------------------------------------------------------------
# Name:           test_store_onoff_limit.py
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Issue 443: Platform_Parameters MaxStoreOnOffInputs (Nano 8, ESP32/Pico ohne Grenze)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_store_onoff_limit.py   (keine Hardware nötig)

Der Nano speichert je Ein/Aus-Zeile mit 'Status speichern' nur ein Byte (8 Eingänge). Der Generator
(proggen/M06_Write_Header.py) meldet dafür einen Fehler, wenn die Plattform-Grenze überschritten wird.
Die Grenze steht in csv/Platform_Parameters.csv (Parameter MaxStoreOnOffInputs, 0 = keine Grenze).
Nicht geprüft: die Fehlermeldung im Browser-Dialog, ein erzeugter Header, Hardware."""
import csv
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import proggen.M30_Tools as M30  # noqa: E402


def read_row():
    with open(os.path.join(HERE, "csv", "Platform_Parameters.csv"), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f, delimiter=";"))
    return next(r for r in rows if r and r[0] == "MaxStoreOnOffInputs")


class TestStoreOnOffLimit(unittest.TestCase):
    def test_csv_werte(self):
        row = read_row()
        self.assertEqual(row[2], "8", "AM328 (Nano): ein Byte je Zeile, 8 Eingänge")
        self.assertEqual(row[3], "8", "ESP32: wie Nano, Speicher sparen")
        self.assertEqual(row[4], "8", "PICO: wie Nano, Speicher sparen")

    def test_getter_je_plattform(self):
        self.assertEqual(M30.Get_Platform_Int("AM328", "MaxStoreOnOffInputs", True), 8)
        self.assertEqual(M30.Get_Platform_Int("ESP32", "MaxStoreOnOffInputs", True), 8)
        self.assertEqual(M30.Get_Platform_Int("PICO", "MaxStoreOnOffInputs", True), 8)

    def test_aktuelle_plattform_nano(self):
        with mock.patch.object(M30.M02a, "Get_PlatformKey", return_value="AM328"):
            self.assertEqual(M30.Get_Store_OnOff_Limit(), 8)

    def test_aktuelle_plattform_esp32(self):
        with mock.patch.object(M30.M02a, "Get_PlatformKey", return_value="ESP32"):
            self.assertEqual(M30.Get_Store_OnOff_Limit(), 8)


if __name__ == "__main__":
    unittest.main()
