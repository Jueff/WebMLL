# Datei-Version: 1.00 (2026-12-14) - test_typwarnung_unbekannt.py
# ----------------------------------------------------------------------------------------------
# Name:           test_typwarnung_unbekannt.py
# Path:           test_typwarnung_unbekannt.py
# Version:        1.00
# Last Update:    2026-12-14
# Author:         Jürgen Winkler
# History of Change:
# V1.00 14.12.2026 Jürgen Winkler - neu: Typ-Warnung nach dem Verbinden nur bei bekanntem, abweichendem Typ
# ----------------------------------------------------------------------------------------------
"""Die gelbe Typ-Warnung (webmobaledlib.after_connect, _connected_type_ok) vergleicht serial_transport.connected_type_from_startmessage mit dem Blatt-Typ.
Eine ESP32-Firmware ohne Konfiguration meldet 'LEDs_AutoProg: no configuration,0' (Version 2, kein Typ): das ist 'unbekannt' und darf nicht warnen."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serial_transport as ST  # noqa: E402


def warnt(startmeldung, blatt):
    """Wie after_connect: Warnung, wenn der Typ aus der Startmeldung bekannt ist und vom Blatt abweicht."""
    return ST.type_mismatch(ST.connected_type_from_startmessage(startmeldung), blatt)


class TestTypWarnung(unittest.TestCase):
    def test_ohne_typ_keine_warnung(self):
        for meldung in ("LEDs_AutoProg: no configuration,0", "LEDs_AutoProg Ver 2: 12", "", None):
            for blatt in ("ESP32", "Pico", "Nano"):
                self.assertFalse(warnt(meldung, blatt), (meldung, blatt))

    def test_typ_passt(self):
        self.assertFalse(warnt("LEDs_AutoProg Ver 3: ESP32 3.6.0 ...", "ESP32"))
        self.assertFalse(warnt("LEDs_AutoProg Ver 3: PICO 3.6.0 ...", "Pico"))
        self.assertFalse(warnt("LEDs_AutoProg Ver 3: AM328 3.6.0 ...", "Nano"))

    def test_typ_weicht_ab(self):
        self.assertTrue(warnt("LEDs_AutoProg Ver 3: AM328 3.6.0 ...", "ESP32"))
        self.assertTrue(warnt("LEDs_AutoProg Ver 3: ESP32 3.6.0 ...", "Nano"))
        self.assertTrue(warnt("LEDs_AutoProg Ver 3: PICO 3.6.0 ...", "ESP32"))

    def test_blatt_ohne_typ(self):
        self.assertFalse(warnt("LEDs_AutoProg Ver 3: AM328 3.6.0 ...", ""))


if __name__ == "__main__":
    unittest.main()
