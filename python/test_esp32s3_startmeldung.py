"""Test: Startmeldung des ESP32-S3 ('LEDs_AutoProg Ver 3: ESP32S3 ...') wird als eigener Typ erkannt, ESP32 und Pico unverändert.
Nutzt die echten Funktionen aus serial_transport.py (keine Nachbildung)."""
import unittest

import serial_transport as ST


class Esp32S3Startmeldung(unittest.TestCase):

    def test_s3_typ_aus_startmeldung(self):
        msg = "LEDs_AutoProg Ver 3: ESP32S3 6.37 Dec 16 2026 10:00:00,8 8 8"
        self.assertEqual(ST.connected_type_from_startmessage(msg), ST.BOARD_ESP32S3)

    def test_esp32_und_pico_unveraendert(self):
        self.assertEqual(ST.connected_type_from_startmessage("LEDs_AutoProg Ver 3: ESP32 6.37 Dec 16 2026,8"), ST.BOARD_ESP32)
        self.assertEqual(ST.connected_type_from_startmessage("LEDs_AutoProg Ver 3: PICO 6.37 Dec 16 2026,8"), ST.BOARD_PICO)
        self.assertEqual(ST.connected_type_from_startmessage("LEDs_AutoProg Ver 3: AM328 6.37 Dec 16 2026,8"), ST.BOARD_NANO)

    def test_ver2_ohne_typ(self):
        self.assertEqual(ST.connected_type_from_startmessage("LEDs_AutoProg Ver 2: ESP32S3"), "")

    def test_s3_und_blatt_esp32_keine_abweichung(self):
        # Das Blatt kennt beim S3 nur den Typ ESP32 (Get_BoardTyp liefert HT_ESP32): kein Hinweis
        self.assertFalse(ST.type_mismatch(ST.BOARD_ESP32S3, "ESP32"))
        self.assertFalse(ST.type_mismatch(ST.BOARD_ESP32S3, "ESP32S3"))

    def test_s3_und_blatt_nano_oder_pico_abweichung(self):
        self.assertTrue(ST.type_mismatch(ST.BOARD_ESP32S3, "Nano"))
        self.assertTrue(ST.type_mismatch(ST.BOARD_ESP32S3, "Pico"))

    def test_policy_fuer_s3_ohne_nano_und_pico(self):
        p = ST.policy_for_board_name(ST.BOARD_ESP32S3)
        self.assertFalse(p.nano)
        self.assertFalse(p.pico)


if __name__ == "__main__":
    unittest.main()
