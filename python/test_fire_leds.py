# Datei-Version: 1.00 (2026-12-27) - test_fire_leds.py
# ----------------------------------------------------------------------------------------------
# Name:           test_fire_leds.py
# Path:           test_fire_leds.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu (Version 6.83, Issue 321): Fire() erreicht alle LEDs und greift nur auf das eigene Feld zu
# ----------------------------------------------------------------------------------------------
"""Übersetzt die Schleifen aus Proc_Fire (MobaLedLib.cpp) mit g++ und rechnet Feuer mit 1 bis 30 LEDs. Ohne g++ wird der Test übersprungen.
Nicht geprüft: das Aussehen an echten LEDs.

Aufruf: python test_fire_leds.py"""
import os
import re
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
CXX = CI.find_compiler()

HARNESS = """#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
using std::min;
static uint8_t random8()                        { return rand() >> 7; }
static uint8_t random8(uint8_t lim)             { return (random8() * lim) >> 8; }
static uint8_t random8(uint8_t lo, uint8_t hi)  { return lo + random8(hi - lo); }
static uint8_t qsub8(uint8_t a, uint8_t b)      { return a > b ? a - b : 0; }
static uint8_t qadd8(uint8_t a, uint8_t b)      { return a + b > 255 ? 255 : a + b; }
%(defines)s
#define GUARD 300
int main()
{
  const int counts[] = { 1, 2, 3, 8, 9, 30 };
  for (int LED_cnt_i : counts)
    {
    uint8_t LED_cnt = LED_cnt_i, mem[2 * GUARD + 256], hot[256] = { 0 };
    memset(mem, 0xAA, sizeof(mem));
    uint8_t *heat = mem + GUARD;
    memset(heat, 0, LED_cnt);
    srand(1);
    for (int n = 0; n < 20000; n++)
      {
%(body)s
      for (int i = 0; i < LED_cnt; i++) hot[i] = std::max(hot[i], heat[i]);
      }
    for (int i = 0; i < (int)sizeof(mem); i++)
      if ((i < GUARD || i >= GUARD + LED_cnt) && mem[i] != 0xAA) { printf("%%d: fremder Speicher\\n", LED_cnt_i); return 1; }
    printf("%%d", LED_cnt_i);
    for (int i = 0; i < LED_cnt; i++) printf(" %%d", hot[i]);
    printf("\\n");
    }
  return 0;
}
"""


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestFire(unittest.TestCase):
    def test_alle_leds_und_kein_fremder_speicher(self):
        with open(os.path.join(HERE, "libraries", "MobaLedLib", "src", "MobaLedLib.cpp"), encoding="utf-8") as fh:
            text = fh.read()
        body = re.search(r"// Step 1\.  Cool down every cell.*?(?=\n\s*\}\n\s*else \{ // Turned off)", text, re.S).group(0)
        self.assertIn("heat[k - 1]", body)
        defines = "\n".join(re.search(r"^#define %s\s+\d+" % n, text, re.M).group(0) for n in ("COOLING", "SPARKING"))
        with tempfile.TemporaryDirectory(prefix="test_fire_") as tmp:
            src, exe = os.path.join(tmp, "fire.cpp"), os.path.join(tmp, "fire.exe")
            with open(src, "w", encoding="utf-8") as fh:
                fh.write(HARNESS % {"defines": defines, "body": body})
            env = dict(os.environ, PATH=os.path.dirname(CXX) + os.pathsep + os.environ.get("PATH", ""))
            build = subprocess.run([CXX, src, "-o", exe], capture_output=True, text=True, errors="replace", env=env)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([exe], capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(run.returncode, 0, run.stdout)
        for line in run.stdout.splitlines():
            count, *hot = [int(v) for v in line.split()]
            self.assertEqual(len(hot), count)
            self.assertGreater(min(hot), 0, "dunkle LEDs bei %d LEDs: %s" % (count, hot))


if __name__ == "__main__":
    unittest.main()
