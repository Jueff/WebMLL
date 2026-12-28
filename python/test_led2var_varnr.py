# Datei-Version: 1.00 (2026-12-27) - test_led2var_varnr.py
# ----------------------------------------------------------------------------------------------
# Name:           test_led2var_varnr.py
# Path:           test_led2var_varnr.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  LED_to_Var mit Variablen über 255 auf ESP32 und Pico, Nano und Simulator weiter 8 Bit
# ----------------------------------------------------------------------------------------------
"""Aufruf: python -m unittest test_led2var_varnr

Erzeugt LED2Var_Tab mit dem echten Generator (M06_Write_Header_LED2Var) und baut daraus die Konfigurationsdatei (build_blob).
Ohne AVR-Werkzeuge werden die Übersetzungs-Teile übersprungen. Nicht geprüft werden: PlatformIO-Lauf und echtes Gerät."""
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:  # das echte pyserial, damit die Module aus proggen importierbar sind; sonst ein Ersatz
    import serial  # noqa: E402,F401
except ImportError:
    sys.modules["serial"] = mock.MagicMock()

import headless.headless_dyn_config as DC  # noqa: E402
import proggen.M06_Write_Header_LED2Var as M06LED  # noqa: E402

LIB_SRC = os.path.join(HERE, "libraries", "MobaLedLib", "src")
TOOLS = DC.find_avr_tools()
VAR_NR = 300  # passt nicht in 8 Bit (300 & 0xFF = 44)


def generated_table():
    """Die Zeilen, die der Generator für eine Zeile LED_to_Var mit der Variable MyVar schreibt"""
    out = []
    M06LED.LED2Var_Tab = "        { MyVar, 7, (1 << 3) | T_GREATER_THAN, 29 },\r\n"
    with mock.patch.object(M06LED.VBFiles, "writeText", lambda fp, *parts: out.append("".join(parts))), \
            mock.patch.object(M06LED.M42, "Active", lambda: True):
        M06LED.Write_Header_File_LED2Var(None)
    return "".join(out)


def mini_header():
    return "\n".join([
        "#include <Arduino.h>", "#include <MobaLedLib.h>", "#define MLL_DYNAMIC_CONFIG", "#define MyVar %d" % VAR_NR,
        DC.MARK_BEGIN, '#define MLL_P_START_MSG "mini"', '#define MLL_P_LEDS_PER_CHANNEL ",5"', "#define MLL_P_CHANNEL_LEDS 5,0,0,0,0,0,0,0,0,0",
        "#define MLL_P_CONTROLLER_COUNT 1", "#define MLL_P_CONTROLLER_CONFIG 27,0,0,5", DC.MARK_END,
        "const uint8_t Config[] __attribute__ ((section (\".MLLLedConfig\"))) = {1, 2, 3};",
        "__attribute__((used, section(\".MLLRamSize\"))) const uint16_t MLL_ConfigRamSize = 1;",
        generated_table(), ""])


class TestLed2VarVarNr(unittest.TestCase):
    def test_generator_schreibt_inch_t(self):
        text = generated_table()
        self.assertRegex(text, r"inch_t\s+Var_Nr;")
        self.assertNotRegex(text, r"uint8_t\s+Var_Nr;")

    def test_sketch_liest_mit_inch_breite(self):
        with open(os.path.join(HERE, "LEDs_AutoProg", "LEDs_AutoProg.ino"), encoding="utf-8") as fh:
            ino = fh.read()
        self.assertRegex(ino, r"inch_t\s+Var_Nr\s*=\s*pgm_read_inch\(&p->Var_Nr\);")

    def test_format_der_konfigurationsdatei(self):
        with open(os.path.join(HERE, "LEDs_AutoProg", "MLLDynConfig.h"), encoding="utf-8") as fh:
            firmware = [line for line in fh if line.startswith("#define MLL_CFG_VERSION")]
        self.assertEqual(int(firmware[0].split()[2]), DC.BLOB_VERSION)
        self.assertGreaterEqual(DC.BLOB_VERSION, 11)  # 9 hatte 8 Bit je Variable, 10 gehört zu den Argumenten der Extensions

    @unittest.skipUnless(TOOLS, "keine AVR-Werkzeuge gefunden")
    def test_konfigurationsdatei_esp32_pico(self):
        with tempfile.TemporaryDirectory() as t:
            sketch = os.path.join(t, "LEDs_AutoProg")
            os.makedirs(sketch)
            with open(os.path.join(sketch, DC.HEADER_FILE), "w", encoding="utf-8") as fh:
                fh.write(mini_header())
            blob = DC.build_blob(sketch, LIB_SRC, TOOLS, os.path.join(t, "work"), "0123456789abcdef")
        head = DC.BLOB_HEADER.unpack(blob[:DC.BLOB_HEADER.size])
        config, ext, store, l2v_len = head[4:8]
        pos = DC.BLOB_HEADER.size + config + ext + store
        self.assertEqual(l2v_len, 6)  # Variable 16 Bit, LED 16 Bit, Offset/Typ, Wert
        self.assertEqual(struct.unpack("<HHBB", blob[pos:pos + l2v_len]), (VAR_NR, 7, (1 << 3) | 3, 29))

    @unittest.skipUnless(TOOLS, "keine AVR-Werkzeuge gefunden")
    def test_nano_und_simulator_bleiben_bei_4_byte(self):
        """Nano und Simulator (LEDs_AutoProg.h ohne LONG_INP_ADDR): wrapper_linux.cpp erwartet 4 Byte je Eintrag"""
        table = generated_table()
        typedef = table[table.index("typedef struct"):table.index("LED2Var_Tab_T;") + len("LED2Var_Tab_T;")]
        source = "#define CONFIG_ONLY\n#include <Arduino.h>\n#include <MobaLedLib.h>\n%s\nstatic_assert(sizeof(LED2Var_Tab_T) == 4, \"LED2Var_Tab_T\");\n" % typedef
        with tempfile.TemporaryDirectory() as t:
            cpp = os.path.join(t, "nano.cpp")
            with open(cpp, "w", encoding="utf-8") as fh:
                fh.write(source)
            gxx = os.path.join(DC.short_path(TOOLS["bin"]), "avr-g++")
            plat = DC.short_path(TOOLS["plat"])
            res = subprocess.run([gxx, "-fsyntax-only", "-std=gnu++11", "-mmcu=atmega328p", "-DF_CPU=16000000L", "-DARDUINO=10813", "-DARDUINO_ARCH_AVR",
                                  "-I" + os.path.join(plat, "cores", "arduino"), "-I" + os.path.join(plat, "variants", "eightanaloginputs"),
                                  "-I" + DC.short_path(LIB_SRC), DC.short_path(cpp)], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)


if __name__ == "__main__":
    unittest.main()
