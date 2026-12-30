# Datei-Version: 1.01 (2026-12-30) - test_hsv_heartbeat_color.py
# ----------------------------------------------------------------------------------------------
# Name:           test_hsv_heartbeat_color.py
# Path:           test_hsv_heartbeat_color.py
# Version:        1.01
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-11-30  Neu (Version 5.72, Issue 94): RGB_Heartbeat_Color und RGB_Heartbeat_Color_Switch dürfen Val0 und Val1 des Farbton-Musters nicht gleich setzen
#   1.01  2026-12-30  Ordner LEDs_AutoConfig entfernt (nichts benutzt ihn). Zeilen mit '# v1.01'
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_hsv_heartbeat_color.py

AnalogPattern.cpp ersetzt Val1 durch ~Val0, wenn Val0 == Val1. Beim Farbton-Muster von RGB_Heartbeat_Color
(Val0 = Val1 = Color) zeigte die LED deshalb 255 - Color statt Color (95 = Grün wurde 160 = Blau).
Der Test liest die Makros aus beiden Dateien und rechnet die Regel der Bibliothek nach."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
FILES = ["libraries/MobaLedLib/src/MobaLedLib.h", "Define_substitutes.txt"]  # v1.01
PAT = re.compile(r"APatternT1\(LED,224,(?:SI_1|InCh),1,([^,]+),([^,]+),0,PM_HSV")


def firmware_hue(val0, val1, color):
    """Farbton, den die Firmware für das Muster mit einem Zustand (Bit 1 = Val_Max) setzt (AnalogPattern.cpp)."""
    v0, v1 = (color if val0 == "Color" else int(val0)), (color if val1 == "Color" else int(val1))
    if v0 == v1:
        v1 = ~v0 & 0xFF
    return v1


class TestHeartbeatColor(unittest.TestCase):
    def test_makros(self):
        for name in FILES:
            with open(os.path.join(ROOT, name), encoding="utf-8", errors="replace") as f:
                found = PAT.findall(f.read())
            self.assertTrue(found, name)
            for val0, val1 in found:
                for color in range(256):
                    hue = firmware_hue(val0.strip(), val1.strip(), color)
                    # Bei Color 0 ist Farbton 255 erlaubt (ebenfalls Rot), sonst muss der Wert stimmen
                    self.assertEqual(hue, color if color else 255, f"{name}: Color {color}")

    def test_alter_fehler(self):
        self.assertEqual(firmware_hue("Color", "Color", 95), 160)


if __name__ == "__main__":
    unittest.main()
