# Datei-Version: 1.00 (2026-12-19) - test_minimal_header.py
# Author: Jürgen Winkler
# Prüft, dass der Header der Erst-Firmware die LED-Kette mit showColor löscht und nie mit clearLeds
# (FastLED 3.10 überschreibt mit clearLeds(256) Speicher hinter leds[]).
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import headless.headless_esp32_ota as OTA


class MinimalHeaderTest(unittest.TestCase):
    def test_kein_clearLeds(self):
        self.assertNotIn("clearLeds", OTA.minimal_header())

    def test_showColor_je_Controller(self):
        text = OTA.minimal_header()
        self.assertIn("controller0.showColor(CRGB(0, 0, 0), 256, 0);", text)
        self.assertNotIn("{created}", text)


if __name__ == "__main__":
    unittest.main()
