# Datei-Version: 1.02 (2026-12-25) - test_minimal_header.py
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


    def test_antwort_auf_mllinfo(self):  # v1.01: die Erst-Firmware meldet sich als LichtMaschine (MLL_IDENTIFY schaltet ~MLLINFO ein)
        text = OTA.minimal_header("6.52")
        self.assertIn('#define MLL_FW_VERSION "6.52"', text)
        self.assertIn("#define MLL_IDENTIFY", text)
        self.assertNotIn("{version}", text)
        self.assertLess(text.index("#define MLL_IDENTIFY"), text.index("#define NUM_LEDS"))
        self.assertIn('#define MLL_FW_VERSION "unknown"', OTA.minimal_header())
        h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "LEDs_AutoProg", "MLLAdminCommunication.h"), encoding="utf-8").read()
        # self.assertIn('"~MLLINFO type=LICHTMASCHINE platform=" MLL_PLATFORM " ver=%s", MLL_FW_VERSION', h)  # v1.02 (entfallen)
        self.assertIn('"~MLLINFO type=LICHTMASCHINE platform=" MLL_PLATFORM MLL_HW_INFO " ver=%s", MLL_FW_VERSION', h)  # v1.02


    def test_status_leds_fuer_mllident(self):  # v1.01: echte LEDs: Pixel 1 auf LED Kanal 7, MLL_STATUS_LED_OFFSET zeigt darauf
        text = OTA.minimal_header("6.52")
        self.assertIn("#define MLL_STATUS_LED_OFFSET 1", text)
        self.assertIn("#define NUM_LEDS 2", text)
        self.assertIn('#define LEDS_PER_CHANNEL ",1,0,0,0,0,0,0,1"', text)
        self.assertIn("FastLED.addLeds<NEOPIXEL, MLL_STATUS_LED_PIN>(leds+  1, 1)", text)
        self.assertIn("#define MLL_STATUS_LED_PIN 0 ", text)
        self.assertIn("#define MLL_STATUS_LED_PIN 13 ", text)
        self.assertLess(text.index("#define MLL_STATUS_LED_PIN 0 "), text.index("SETUP_FASTLED"))


if __name__ == "__main__":
    unittest.main()
