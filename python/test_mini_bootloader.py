# Datei-Version: 1.01 (2026-12-26) - test_mini_bootloader.py
# ----------------------------------------------------------------------------------------------
# Name:           test_mini_bootloader.py
# Path:           test_mini_bootloader.py
# Version:        1.01
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-26  Issue 328 (M08_ARDUINO 1.65): die Funktion bekommt den Typ des Geräts am Anschluss statt der Beschreibung. Zeilen mit '# v1.01'
#   1.00  2026-12-20  Neu: Bootloader beim Hochladen (M08_ARDUINO 1.58): Nano (Classic, Mini) und Uno werden auf den erkannten Bootloader gestellt. Zeilen mit '# v1.00'
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_mini_bootloader.py

Holt die echten Funktionen aus proggen/M08_ARDUINO.py (mit ast) und fuehrt sie mit Ersatz-Konstanten aus,
wie test_build_upload_failure.py. Es wird kein Anschluss geoeffnet, nichts kompiliert und nichts hochgeladen.
Geprueft: Entscheidung, ob der Bootloader geprueft wird, und welche Board-Option die Erkennung liefert.
Nicht geprueft: der Ablauf im Hochladen selbst, echte Hardware (Mini, Nano), Oberflaeche."""
import ast
import os
import re
import sys
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
M08_PATH = os.path.join(ROOT, "proggen", "M08_ARDUINO.py")

NANO_OLD = '--board arduino:avr:nano:cpu=atmega328old'
NANO_NEW = '--board arduino:avr:nano:cpu=atmega328'
NANO_FULL = '--board arduino:avr:nano:cpu=atmega328fullmem'
UNO = '--board arduino:avr:uno'

FUNCTIONS = ("_Board_Option_of", "Nano_Bootloader_Check_Needed", "Get_New_Board_Type")


def load_functions():
    with open(M08_PATH, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    wanted = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS]
    found = {node.name for node in wanted}
    if found != set(FUNCTIONS):
        raise RuntimeError("Funktionen fehlen in M08_ARDUINO.py: %s" % sorted(set(FUNCTIONS) - found))
    ns = {
        "re": re,
        "M02": SimpleNamespace(HT_AM328="AM328", HT_ESP32="ESP32", HT_PICO="PICO",
                               BOARD_NANO_OLD=NANO_OLD, BOARD_NANO_NEW=NANO_NEW,
                               BOARD_NANO_FULL=NANO_FULL, BOARD_UNO_NORM=UNO, BOARD_ESP32="--board esp32"),
    }
    module = ast.Module(body=wanted, type_ignores=[])
    exec(compile(module, M08_PATH, "exec"), ns)
    return ns


class NanoBootloaderCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = load_functions()

    # def check(self, board_typ, build_opt, port_text="USB-SERIAL CH340 (COM3)"):  # v1.01 (entfallen)
    def check(self, board_typ, build_opt, port_typ="Nano"):  # v1.01
        return self.ns["Nano_Bootloader_Check_Needed"](board_typ, build_opt, port_typ)  # v1.01

    def test_mini_with_old_variant_is_checked(self):
        # Der Fehlerfall: Mini, Build-Option aus einer frueheren Classic-Einstellung (alt)
        self.assertTrue(self.check("AM328", NANO_OLD))

    def test_new_and_full_variants_are_checked(self):
        self.assertTrue(self.check("AM328", NANO_NEW))
        self.assertTrue(self.check("AM328", NANO_FULL))

    def test_uno_is_not_checked(self):
        # Ein Uno bleibt immer ein Uno
        self.assertFalse(self.check("AM328", UNO))

    def test_esp32_and_pico_are_not_checked(self):
        self.assertFalse(self.check("ESP32", NANO_OLD))
        self.assertFalse(self.check("PICO", NANO_NEW))

    def test_esp32_at_port_is_not_checked(self):  # v1.01
        self.assertFalse(self.check("AM328", NANO_OLD, "ESP32"))  # v1.01

    def test_no_board_option_is_not_checked(self):
        self.assertFalse(self.check("AM328", ""))

    def test_board_option_with_prefix_text(self):
        self.assertTrue(self.check("AM328", "'" + NANO_OLD + " 'AutoDet"))

    def test_detection_115200_with_standard_firmware_gives_new(self):
        # Protokoll: Firmware 4.4, Signatur 0x1E950F, 115200 Baud -> neuer Bootloader
        self.assertEqual(self.ns["Get_New_Board_Type"]("4.4", 0x1E950F), NANO_NEW)

    def test_detection_optiboot_108_gives_full(self):
        self.assertEqual(self.ns["Get_New_Board_Type"]("108.1", 0x1E950F), NANO_FULL)


if __name__ == "__main__":
    unittest.main()
