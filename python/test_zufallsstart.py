# Datei-Version: 1.00 (2026-12-26) - test_zufallsstart.py
# ----------------------------------------------------------------------------------------------
# Name:           test_zufallsstart.py
# Path:           test_zufallsstart.py
# Version:        1.00
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Startwert des Zufallsgenerators in MobaLedLib.cpp für Nano, ESP32, Pico und Simulator (Issue 336)
# ----------------------------------------------------------------------------------------------
"""Übersetzt den echten Abschnitt mit dem Startwert aus MobaLedLib.cpp je Plattform mit nachgebildeten
Chip-Funktionen und prüft, welche Startwerte gesetzt werden. Ohne C++-Übersetzer werden die Tests übersprungen.
Nicht geprüft: der Hardware-Zufall der Chips selbst und das Übersetzen mit den echten Cores."""
import os
import re
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "libraries", "MobaLedLib", "src", "MobaLedLib.cpp")
CXX = CI.find_compiler()

# Nachbildung: jeder Aufruf wird ausgegeben, HW ist der Hardware-Zufallswert, random_seed der Wert aus dem RAM des Nano
STUB = """#include <cstdint>
#include <cstdio>
#define HW %(hw)s
static uint32_t random_seed = 77;
static uint32_t stub_random() { return 4711; }
static void stub_srandom(uint32_t s) { printf("srandom %%lu\\n", (unsigned long)s); }
static void randomSeed(uint32_t s) { printf("randomSeed %%lu\\n", (unsigned long)s); }
static void random16_set_seed(uint16_t s) { printf("random16_set_seed %%lu\\n", (unsigned long)s); }
static uint32_t esp_random() { return HW; }
struct { uint32_t hwrand32() { return HW; } } rp2040;
#define random stub_random
#define srandom stub_srandom
int main()
{
%(block)s
  (void)random_seed; (void)&stub_random; (void)&stub_srandom; (void)&randomSeed; (void)&random16_set_seed; (void)&esp_random;
  return 0;
}
"""


def seed_block():
    """Abschnitt im Konstruktor von '#ifdef RAMEND' bis zum zugehörigen '#endif'."""
    with open(SOURCE, encoding="utf-8") as fh:
        text = fh.read()
    found = re.search(r"// Initialize the random numbers.*?\n(#ifdef RAMEND.*?\n#endif)", text, re.S)
    assert found, "Abschnitt mit dem Startwert nicht gefunden"
    return found.group(1)


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestZufallsstart(unittest.TestCase):
    def run_block(self, define, hw="0x12345678u"):
        with tempfile.TemporaryDirectory(prefix="test_zufall_") as tmp:
            src, exe = os.path.join(tmp, "seed.cpp"), os.path.join(tmp, "seed.exe")
            with open(src, "w", encoding="utf-8") as fh:
                fh.write(STUB % {"hw": hw, "block": seed_block()})
            env = dict(os.environ, PATH=os.path.dirname(CXX) + os.pathsep + os.environ.get("PATH", ""))
            cmd = [CXX, src, "-o", exe] + (["-D" + define] if define else [])
            proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace", env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return subprocess.run([exe], capture_output=True, text=True, check=True, env=env).stdout.splitlines()

    def test_esp32(self):
        self.assertEqual(self.run_block("ESP32"), ["random16_set_seed %d" % 0x5678])

    def test_pico(self):
        self.assertEqual(self.run_block("ARDUINO_RASPBERRY_PI_PICO"),
                         ["randomSeed %d" % 0x12345678, "srandom %d" % 0x12345678])

    def test_pico_null(self):  # randomSeed(0) wird vom RP2040-Core ignoriert
        self.assertEqual(self.run_block("ARDUINO_RASPBERRY_PI_PICO", "0u"), ["randomSeed 1", "srandom 0"])

    def test_nano_unveraendert(self):
        self.assertEqual(self.run_block("RAMEND=0x8FF"), ["srandom 77", "random16_set_seed 4711"])

    def test_simulator_unveraendert(self):
        self.assertEqual(self.run_block(None), [])


if __name__ == "__main__":
    unittest.main()
