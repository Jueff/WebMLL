# Datei-Version: 1.02 (2026-12-24) - test_hue_led.py
# ----------------------------------------------------------------------------------------------
# Name:           test_hue_led.py
# Path:           test_hue_led.py
# Version:        1.02
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.01  2026-12-03  Version 6.05: Die Schluessel werden gegen die Parameternamen in csv/Lib_Macros.csv geprueft (6.04 nutzte falsche Namen)
#   1.00  2026-12-03  Neu (Version 6.04): Farbbalken fuer Min_Hue und Max_Hue (Set_CandleTab) und der Befehl 'An LED zeigen'
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_hue_led.py"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from _web.forms import macro_params as W  # noqa: E402


class HueLed(unittest.TestCase):
    def test_keys(self):
        for key in ("HSVColor", "MinHue", "MaxHue"):
            self.assertIn(key, W.HUE_KEYS)
        self.assertNotIn("ChgHue", W.HUE_KEYS)  # ChgHue ist eine Wahrscheinlichkeit

    def test_keys_in_lib_macros(self):
        """Die Namen muessen als Parameter in den Makrozeilen von Lib_Macros.csv stehen"""
        with open(os.path.join(ROOT, "csv", "Lib_Macros.csv"), encoding="utf-8-sig") as f:
            text = f.read()
        for key in W.HUE_KEYS:
            self.assertRegex(text, r"[(,]\s*" + key + r"\s*[,)]")

    def test_message_v2(self):
        msg = W.hue_led_message(25)
        r, g, b = (int(c * W.HUE_LED_LEVEL) for c in W.hsv_rainbow(25))
        self.assertEqual(msg, "#L {:04x} {:02x} {:02x} {:02x} {:03x}\n".format(0, r, g, b, 1))

    def test_message_v1_offset(self):
        self.assertTrue(W.hue_led_message(171, 1, 16).startswith("#L0010 "))

    def test_orange_is_reddish(self):
        r, g, b = W.hsv_rainbow(25)
        self.assertTrue(r > g > b)


if __name__ == "__main__":
    unittest.main()
