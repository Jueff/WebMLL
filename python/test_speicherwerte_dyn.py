# Datei-Version: 1.00 (2026-12-28) - test_speicherwerte_dyn.py
# ----------------------------------------------------------------------------------------------
# Name:           test_speicherwerte_dyn.py
# Path:           test_speicherwerte_dyn.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Konfiguration getrennt von der Firmware: die Signatur ist mit und ohne Speicherwerte gleich (M06_Write_Header 1.44)
# ----------------------------------------------------------------------------------------------
"""Konfiguration getrennt von der Firmware: der erste Speicherwert darf die Signatur nicht ändern (sonst wird statt des schnellen Updates das ganze Programm gebaut).

Aufruf: python -m pytest test_speicherwerte_dyn.py

Erzeugt den Block mit dem echten Generator (M06_Write_Header) und baut daraus die Konfigurationsdatei (build_blob).
Ohne AVR-Werkzeuge wird dieser Teil übersprungen. Nicht geprüft werden: PlatformIO-Lauf und echtes Gerät."""
import os
import struct
import tempfile
import unittest
from unittest import mock

import headless.headless_dyn_config as DC
import proggen.M06_Write_Header as M06

HERE = os.path.dirname(os.path.abspath(__file__))
LIB_SRC = os.path.join(HERE, "libraries", "MobaLedLib", "src")
TOOLS = DC.find_avr_tools()
ROWS = ("           { IS_TOGGLE + 1 , 300                 },\r\n"
        "           { IS_COUNTER    , COUNTER_ID 0        },\r\n")


def generated(rows, dyn):
    out = []
    with mock.patch.object(M06.VBFiles, "writeText", lambda fp, *parts: out.append("".join(parts))), \
            mock.patch.object(M06, "Store_ValuesTxt", rows):
        M06._Write_Store_Values(None, dyn)
    return "".join(out)


def header(rows):
    return "\n".join([
        "#include <Arduino.h>", "#include <MobaLedLib.h>", "#define MLL_DYNAMIC_CONFIG", "#define ENABLE_STORE_STATUS()",
        DC.MARK_BEGIN, '#define MLL_P_START_MSG "mini"', '#define MLL_P_LEDS_PER_CHANNEL ",5"', "#define MLL_P_CHANNEL_LEDS 5,0,0,0,0,0,0,0,0,0",
        "#define MLL_P_CONTROLLER_COUNT 1", "#define MLL_P_CONTROLLER_CONFIG 27,0,0,5", DC.MARK_END,
        "const uint8_t Config[] __attribute__ ((section (\".MLLLedConfig\"))) = {1, 2, 3};",
        "__attribute__((used, section(\".MLLRamSize\"))) const uint16_t MLL_ConfigRamSize = 1;",
        generated(rows, True), ""])


class TestSignatur(unittest.TestCase):
    def signature(self, text):
        with tempfile.TemporaryDirectory() as t:
            return DC.compute_signature(text, t, os.path.join(t, DC.HEADER_FILE), t, os.path.join(t, "platformio.ini"), "esp32")

    def test_gleich_mit_und_ohne_speicherwerte(self):
        self.assertEqual(DC.normalize_header(header("")), DC.normalize_header(header(ROWS)))
        self.assertEqual(self.signature(header("")), self.signature(header(ROWS)))

    def test_typen_und_konstanten_immer_vorhanden(self):
        for rows in ("", ROWS):
            firmware = DC.normalize_header(generated(rows, True))
            for name in ("HandleValue_t", "InCnt_MSK", "IS_COUNTER", "IS_PULSE", "IS_TOGGLE", "Store_Channel_T"):
                self.assertIn(name, firmware)
            self.assertNotIn("ENABLE_STORE_STATUS", firmware)  # kein #undef: die Einstellung des Blattes gilt
            self.assertNotIn("Store_Values", firmware)
            self.assertNotIn("MLL_HAS_STORE_VALUES", firmware)

    def test_tabelle_nur_mit_eintraegen(self):
        self.assertNotIn("Store_Values[]", generated("", True))
        self.assertNotIn("MLL_HAS_STORE_VALUES", generated("", True))
        self.assertIn("Store_Values[]", generated(ROWS, True))
        self.assertIn("#define MLL_HAS_STORE_VALUES", generated(ROWS, True))

    def test_ohne_konfigurationsdatei_wie_bisher(self):
        empty = generated("", False)
        self.assertIn("#undef ENABLE_STORE_STATUS", empty)
        self.assertNotIn("Store_Channel_T", empty)
        full = generated(ROWS, False)
        self.assertIn("const PROGMEM Store_Channel_T Store_Values[] =", full)
        self.assertNotIn("#undef ENABLE_STORE_STATUS", full)
        self.assertNotIn(DC.MARK_BEGIN, full)


@unittest.skipUnless(TOOLS, "keine AVR-Werkzeuge gefunden")
class TestKonfigurationsdatei(unittest.TestCase):
    def store_length(self, rows):
        with tempfile.TemporaryDirectory() as t:
            sketch = os.path.join(t, "LEDs_AutoProg")
            os.makedirs(sketch)
            text = header(rows).replace("COUNTER_ID 0", "0")
            with open(os.path.join(sketch, DC.HEADER_FILE), "w", encoding="utf-8") as fh:
                fh.write(text.replace("#include <MobaLedLib.h>", "#include <MobaLedLib.h>\n#include <IntDefs.h>"))
            blob = DC.build_blob(sketch, LIB_SRC, TOOLS, os.path.join(t, "work"), "0123456789abcdef")
        return DC.BLOB_HEADER.unpack(blob[:DC.BLOB_HEADER.size])[6]

    def test_leere_tabelle(self):
        self.assertEqual(self.store_length(""), 0)

    def test_zwei_eintraege(self):
        self.assertEqual(self.store_length(ROWS), 6)  # je Eintrag 3 Byte (Typ, Kanal 16 Bit)


if __name__ == "__main__":
    unittest.main()
