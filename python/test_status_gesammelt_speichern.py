# Datei-Version: 1.00 (2026-12-27) - test_status_gesammelt_speichern.py
# ----------------------------------------------------------------------------------------------
# Name:           test_status_gesammelt_speichern.py
# Path:           test_status_gesammelt_speichern.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Zustände auf ESP32/Pico gesammelt in den Flash schreiben, Nano schreibt nur geänderte Bytes (Issue 324)
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echte persistence.h mit g++ (wie für ESP32, Pico und Nano) gegen ein nachgebildetes EEPROM und eine
nachgebildete Uhr und zählt die Schreibvorgänge. Ohne C++-Übersetzer wird dieser Teil übersprungen."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
CXX = CI.find_compiler()

# begin() liest wie die Bibliothek neu aus dem Flash: nicht geschriebene Änderungen gehen verloren.
EEPROM_H = r'''
#pragma once
#include <cstring>
struct EEPROMClass
{
  uint8_t flash[1024], ram[1024]; int commits;
  bool begin(size_t) { memcpy(ram, flash, sizeof(ram)); return true; }
  uint8_t read(int a) { return ram[a]; }
  void write(int a, uint8_t d) { ram[a] = d; }
  bool commit() { memcpy(flash, ram, sizeof(ram)); commits++; return true; }
};
static EEPROMClass EEPROM;
'''

PRE = r'''
#include <cstdint>
#include <cstddef>
#include <cstdio>
#include <initializer_list>
static uint32_t now_ms;
static uint32_t millis() { return now_ms; }
static int errors = 0;
#define CHECK(cond) do { if (!(cond)) { errors++; printf("FEHLER Zeile %d: %s\n", __LINE__, #cond); } } while (0)
'''

MAIN_FLASH = r'''
struct Serial_T { void println(const char*) {} } Serial;
#include "persistence.h"
static void Run(uint32_t ms) { for (uint32_t i = 0; i < ms; i += 10) { now_ms += 10; persistence_loop(); } }
static void Scenario(uint32_t start)
{
  now_ms = start; EEPROM.commits = 0;
  PERSISTENCE_SETUP(EEPROM_SIZE);
  Run(20000);
  CHECK(EEPROM.commits == 0);                                   // ohne Änderung kein Schreiben
  uint8_t v = EEPROM.read(100) + 1;
  PERSISTENCE_WRITE(100, v);                                    // einzelne Änderung: nach 2 s
  CHECK(PERSISTENCE_READ(100) == v);
  Run(1900); CHECK(EEPROM.commits == 0);
  Run(200);  CHECK(EEPROM.commits == 1 && EEPROM.flash[100] == v);
  PERSISTENCE_WRITE(100, v);                                    // gleicher Wert
  Run(20000); CHECK(EEPROM.commits == 1);

  for (uint32_t step : { 100u, 1000u, 3000u, 7000u })           // dauernd wechselnder Ausgang: höchstens einmal je 10 s
      {
      Run(20000); EEPROM.commits = 0;
      for (uint32_t t = 0; t < 100000; t += step) { PERSISTENCE_WRITE(100, EEPROM.read(100) ^ 1); Run(step); }
      CHECK(EEPROM.commits >= 7 && EEPROM.commits <= 11);
      Run(10000);
      CHECK(EEPROM.flash[100] == EEPROM.ram[100]);              // der letzte Stand ist spätestens nach 10 s gespeichert
      }

  for (int a = 0; a < EEPROM_SIZE; a++) PERSISTENCE_WRITE(a, 0x55);
  Run(20000); EEPROM.commits = 0;                               // CLEAR_STORE_STATUS
  for (int a = 0; a < EEPROM_SIZE; a++) PERSISTENCE_WRITE(a, 0);
  persistence_flush();
  CHECK(EEPROM.commits == 1);
  for (int a = 0; a < EEPROM_SIZE; a++) CHECK(EEPROM.flash[a] == 0);
  persistence_flush(); CHECK(EEPROM.commits == 1);

  PERSISTENCE_WRITE(100, 77);                                   // erneutes begin() verliert nichts
  PERSISTENCE_SETUP(EEPROM_SIZE);
  CHECK(PERSISTENCE_READ(100) == 77 && EEPROM.commits == 2);
  Run(20000); CHECK(EEPROM.commits == 2);
}
int main()
{
  Scenario(0);
  Scenario(0xFFFFFFFFu - 60000u);                               // Überlauf von millis()
  printf("%d Fehler\n", errors);
  return errors != 0;
}
'''

MAIN_NANO = r'''
static uint8_t cells[1024]; static int writes;
static void eeprom_busy_wait() {}
static uint8_t eeprom_read_byte(const uint8_t *a) { return cells[(uintptr_t)a]; }
static void eeprom_update_byte(uint8_t *a, uint8_t d) { if (cells[(uintptr_t)a] != d) { cells[(uintptr_t)a] = d; writes++; } }
#include "persistence.h"
int main()
{
  PERSISTENCE_WRITE(100, 5); CHECK(cells[100] == 5 && writes == 1 && PERSISTENCE_READ(100) == 5);  // sofort
  PERSISTENCE_WRITE(100, 5); CHECK(writes == 1);
  persistence_loop(); persistence_flush(); CHECK(writes == 1);
  printf("%d Fehler\n", errors);
  return errors != 0;
}
'''


def read(name):
    with open(os.path.join(HERE, "LEDs_AutoProg", name), encoding="utf-8") as fh:
        return fh.read()


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestSchreibvorgaenge(unittest.TestCase):
    def _run(self, main, defines):
        folder = tempfile.mkdtemp(prefix="mll_persist_")
        try:
            for name, text in (("t.cpp", PRE + main), ("EEPROM.h", EEPROM_H), ("persistence.h", read("persistence.h"))):
                with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
                    fh.write(text)
            env = dict(os.environ, PATH=os.path.dirname(CXX) + os.pathsep + os.environ.get("PATH", ""))
            r = subprocess.run([CXX, "-O1", "-std=gnu++11"] + defines + ["t.cpp", "-o", "t.exe"], cwd=folder, env=env,
                               capture_output=True, text=True, errors="replace", timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr[-4000:])
            r = subprocess.run([os.path.join(folder, "t.exe")], cwd=folder, env=env, capture_output=True, text=True, errors="replace", timeout=60)
            self.assertEqual(r.returncode, 0, r.stdout[-4000:] + r.stderr)
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_esp32(self):
        self._run(MAIN_FLASH, ["-DESP32"])

    def test_pico(self):
        self._run(MAIN_FLASH, ["-DARDUINO_RASPBERRY_PI_PICO"])

    def test_nano(self):
        self._run(MAIN_NANO, [])


class TestAufrufe(unittest.TestCase):
    def test_vor_jedem_neustart_wird_geschrieben(self):
        for name in ("MLLDynConfig.h", "MLLAdminCommunication.h", "ESP32Extensions.h"):
            lines = [re.sub(r"//.*", "", line).strip() for line in read(name).splitlines()]
            restarts = [i for i, line in enumerate(lines) if re.search(r"\b(ESP|rp2040)\.restart\(\)", line)]
            self.assertTrue(restarts, name)
            for i in restarts:
                self.assertEqual(lines[i - 1], "persistence_flush();", "%s Zeile %d" % (name, i + 1))

    def test_hauptschleife(self):
        ino = read("LEDs_AutoProg.ino")
        self.assertRegex(ino, r"void MLLMainLoop\(\)\{\s*persistence_loop\(\);")


if __name__ == "__main__":
    unittest.main()
