# Datei-Version: 1.01 (2026-12-28) - test_speicherwerte_dyn.py
# ----------------------------------------------------------------------------------------------
# Name:           test_speicherwerte_dyn.py
# Path:           test_speicherwerte_dyn.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Dasselbe für die Tabelle der externen Adressen (M06_Write_Header 1.45)
#   1.00  2026-12-28  Konfiguration getrennt von der Firmware: die Signatur ist mit und ohne Speicherwerte gleich (M06_Write_Header 1.44)
# ----------------------------------------------------------------------------------------------
"""Konfiguration getrennt von der Firmware: der erste Speicherwert und die erste Adresse dürfen die Signatur nicht ändern (sonst wird statt des schnellen Updates das ganze Programm gebaut).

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


ADDRESSES = "           { 1    + S_ONOFF,   1 },\r\n"


def generated_addresses(rows, dyn, page="DCC", s3=False):
    out = []
    with mock.patch.object(M06.VBFiles, "writeText", lambda fp, *parts: out.append("".join(parts))), \
            mock.patch.object(M06, "Ext_AddrTxt", rows), \
            mock.patch.object(M06.M25, "Page_ID", page), \
            mock.patch.object(M06.M02, "Is_ESP32S3", return_value=s3), \
            mock.patch.object(M06.P01, "Cells"), \
            mock.patch.object(M06.M28, "Get_String_Config_Var", return_value="0"), \
            mock.patch.object(M06.P01, "val", float):
        M06._Write_Ext_Addr_Table(None, dyn)
    return "\n".join(out)


def header(rows, addresses=""):
    return "\n".join([
        "#include <Arduino.h>", "#include <MobaLedLib.h>", "#define MLL_DYNAMIC_CONFIG", "#define ENABLE_STORE_STATUS()",
        DC.MARK_BEGIN, '#define MLL_P_START_MSG "mini"', '#define MLL_P_LEDS_PER_CHANNEL ",5"', "#define MLL_P_CHANNEL_LEDS 5,0,0,0,0,0,0,0,0,0",
        "#define MLL_P_CONTROLLER_COUNT 1", "#define MLL_P_CONTROLLER_CONFIG 27,0,0,5", DC.MARK_END,
        "const uint8_t Config[] __attribute__ ((section (\".MLLLedConfig\"))) = {1, 2, 3};",
        "__attribute__((used, section(\".MLLRamSize\"))) const uint16_t MLL_ConfigRamSize = 1;",
        generated_addresses(addresses, True), generated(rows, True), ""])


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


class TestAdressen(unittest.TestCase):
    def test_gleich_mit_und_ohne_adressen(self):
        self.assertEqual(DC.normalize_header(header("")), DC.normalize_header(header("", ADDRESSES)))
        firmware = DC.normalize_header(header(""))
        for name in ("#define USE_EXT_ADDR", "#define USE_RS232_OR_SPI_AS_INPUT", "Ext_Addr_T;"):
            self.assertIn(name, firmware)
        self.assertNotIn("Ext_Addr[]", firmware)

    def test_can_beim_esp32s3_nur_mit_adressen(self):
        self.assertEqual(generated_addresses("", True, "CAN", s3=True), "")
        self.assertIn("#define USE_CAN_AS_INPUT", generated_addresses("", True, "CAN"))
        self.assertIn("#define USE_CAN_AS_INPUT", generated_addresses(ADDRESSES, True, "CAN", s3=True))

    def test_ohne_konfigurationsdatei_wie_bisher(self):
        self.assertEqual(generated_addresses("", False), "")
        self.assertIn("const PROGMEM Ext_Addr_T Ext_Addr[] =", generated_addresses(ADDRESSES, False))


@unittest.skipUnless(TOOLS, "keine AVR-Werkzeuge gefunden")
class TestKonfigurationsdatei(unittest.TestCase):
    def store_length(self, rows, addresses="", field=6):
        with tempfile.TemporaryDirectory() as t:
            sketch = os.path.join(t, "LEDs_AutoProg")
            os.makedirs(sketch)
            text = header(rows, addresses).replace("COUNTER_ID 0", "0")
            with open(os.path.join(sketch, DC.HEADER_FILE), "w", encoding="utf-8") as fh:
                fh.write(text.replace("#include <MobaLedLib.h>", "#include <MobaLedLib.h>\n#include <IntDefs.h>"))
            blob = DC.build_blob(sketch, LIB_SRC, TOOLS, os.path.join(t, "work"), "0123456789abcdef")
        return DC.BLOB_HEADER.unpack(blob[:DC.BLOB_HEADER.size])[field]

    def test_leere_tabelle(self):
        self.assertEqual(self.store_length(""), 0)

    def test_zwei_eintraege(self):
        self.assertEqual(self.store_length(ROWS), 6)  # je Eintrag 3 Byte (Typ, Kanal 16 Bit)


    def test_adresstabelle(self):
        self.assertEqual(self.store_length("", "", field=5), 0)
        self.assertEqual(self.store_length("", ADDRESSES, field=5), 3)  # je Adresse 3 Byte


if __name__ == "__main__":
    unittest.main()
