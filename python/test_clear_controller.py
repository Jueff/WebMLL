# Datei-Version: 1.00 (2026-12-16) - test_clear_controller.py
# ----------------------------------------------------------------------------------------------
# Name:           test_clear_controller.py
# Path:           test_clear_controller.py
# Version:        1.00
# Last Update:    2026-12-16
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-16  Neu: Die LED Kette wird beim Start nur noch mit showColor gelöscht (MLL_CLEAR_CONTROLLER, alle Plattformen, beide Modi), nie mit clearLeds:
#                     FastLED 3.10 löscht mit clearLeds(256) 256 Einträge des Datenfelds leds[] und überschreibt dahinter liegende Variablen
#                     (ESP32-S3: Absturz in NmraDcc::init nach der Startmeldung).
#
# Aufruf: python -m unittest test_clear_controller

import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("MLL_HEADLESS", "1")

import proggen.M06_Write_Header_SW as SW  # noqa: E402

AUFRUF = re.compile(r"(\.|->)\s*clearLeds\s*\(")      # ein Aufruf controller.clearLeds( oder Ctrl->clearLeds(


def aktive_zeilen(pfad):
    """Zeilen einer Quelldatei ohne reine Kommentarzeilen (# in Python, // in C)."""
    with open(os.path.join(HERE, pfad), encoding="utf-8") as f:
        return [z for z in f.read().splitlines() if not z.lstrip().startswith(("#", "//"))]


class ClearControllerTests(unittest.TestCase):

    def _macros(self):
        fd, path = tempfile.mkstemp(suffix=".h")
        os.close(fd)
        try:
            SW.VBFiles.openFile(91, path, "w")
            SW.Write_Clear_Ctrl_Macros(91)
            SW.VBFiles.closeFile(91)
            with open(path, encoding="utf-8") as f:
                return f.read().replace("\r\n", "\n")
        finally:
            os.remove(path)

    def test_kette_wird_mit_showcolor_geloescht(self):
        text = self._macros()
        self.assertIn("#define MLL_CLEAR_CONTROLLER(c) (c)->showColor(CRGB(0, 0, 0), MLL_CLEAR_LED_CNT, 0)", text)

    def test_ohne_plattformunterscheidung_und_ohne_clearleds(self):
        text = self._macros()
        self.assertNotIn("#if defined(ESP32)", text)
        self.assertNotIn("ARDUINO_ARCH_RP2040", text)
        self.assertNotIn("MLL_HAS_SHOWCOLOR", text)
        code = [z for z in text.splitlines() if not z.lstrip().startswith("//")]
        self.assertEqual([z for z in code if "clearLeds" in z], [])

    def test_anzahl_der_geloeschten_leds(self):
        self.assertRegex(self._macros(), r"#if defined\(LONG_LED_ADDR\)\n  #define MLL_CLEAR_LED_CNT 1000\n#else\n  #define MLL_CLEAR_LED_CNT 256\n#endif")

    def test_generator_schreibt_keinen_clearleds_aufruf(self):
        aktiv = [z for z in aktive_zeilen(os.path.join("proggen", "M06_Write_Header_SW.py")) if AUFRUF.search(z)]
        self.assertEqual(aktiv, [])

    def test_klassische_kopfdatei_benutzt_das_makro(self):
        aktiv = aktive_zeilen(os.path.join("proggen", "M06_Write_Header_SW.py"))
        self.assertTrue(any("MLL_CLEAR_CONTROLLER(&controller" in z for z in aktiv))
        self.assertTrue(any("Write_Clear_Ctrl_Macros(fp)" in z for z in aktiv))

    def test_sketch_ruft_clearleds_nicht_mehr_auf(self):
        aktiv = aktive_zeilen(os.path.join("LEDs_AutoProg", "LEDs_AutoProg.ino"))
        self.assertEqual([z for z in aktiv if AUFRUF.search(z)], [])
        self.assertTrue(any("showColor(CRGB(0, 0, 0), 256, 0)" in z for z in aktiv))


if __name__ == "__main__":
    unittest.main()
