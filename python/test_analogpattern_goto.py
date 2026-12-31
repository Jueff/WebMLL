# Datei-Version: 1.00 (2026-12-31) - test_analogpattern_goto.py
# ----------------------------------------------------------------------------------------------
# Name:           test_analogpattern_goto.py
# Path:           test_analogpattern_goto.py
# Version:        1.00
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-31  Neu, Issue 535: Goto ohne passende Startmarke und PingPong mit vielen Zuständen
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echte AnalogPattern.cpp mit Ersatzklassen und führt sie aus. Jeder Zugriff auf den Flash außerhalb der
Musterdaten wird gezählt. Ohne C++-Übersetzer (g++, sonst die Umgebungsvariable CXX) wird der Test übersprungen."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
CXX = os.environ.get("CXX") or CI.find_compiler() or shutil.which("g++")
SRC = os.path.join("libraries", "MobaLedLib", "src")


def text(name):
    with open(os.path.join(HERE, SRC, name), encoding="latin-1") as fh:
        return fh.read()


def defines(source, pattern):
    return "".join(line + "\n" for line in source.splitlines() if re.match(r"#define\s+(%s)\s" % pattern, line))


def function(source, name):
    start = source.index("inline", source.rindex("\n//---", 0, source.index(name + "(")))
    return source[start:source.index("\n}", start) + 3]


def stub_header():
    intdefs, lib = text("IntDefs.h"), text("MobaLedLib.h")
    data = re.search(r"typedef struct\s*\{[^}]*\}\s*__attribute__ \(\(packed\)\) AnalogPatternData_T;", intdefs).group(0)
    return r'''
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
#define ADD_LED_OFFSET  0
#define ADD_INCH_OFFSET 0
#define P_INPCHANEL_W_CM 2
#define USE_XFADE
#define SI_LocalVar 250
typedef uint8_t inch_t;
typedef uint8_t ledNr_t;
''' + defines(intdefs, r"P_PATERN_\w+|PT_INACTIVE|SHIFT_FF|MIN_M|MAX_M") + defines(lib, r"PM_\w+|PF_\w+|_PF_XFADE|INP_\w+") + data + "\n" \
        + "".join(function(lib, name) for name in ("Inp_Changed_or_InitOff", "Invert_Inp", "Inp_Is_On", "Inp_Is_TurnedOff_or_InitOff")) + r'''
static std::vector<uint8_t> flash;
static int outside = 0;
static uint8_t rd(const void *p) {
  const uint8_t *b = (const uint8_t*)p;
  if (b < flash.data() || b >= flash.data() + flash.size()) { outside++; return 0x01; }
  return *b;
}
#define pgm_read_byte_near(p)  rd(p)
#define pgm_read_word_near(p)  ((uint16_t)(rd(p) | (rd((const uint8_t*)(p) + 1) << 8)))
#define pgm_read_dword_near(p) ((uint32_t)pgm_read_word_near(p) | ((uint32_t)pgm_read_word_near((const uint8_t*)(p) + 2) << 16))
#define pgm_read_inch    pgm_read_byte_near
#define pgm_read_led_nr  pgm_read_byte_near
#define CALCULATE_t4w    uint16_t t4w = (t >> 4) & 0xFFFF;
#define Dprintf(...)
#define max(a, b) ((a) > (b) ? (a) : (b))
static uint8_t mod8(uint8_t a, uint8_t m) { return a % m; }
static uint8_t ease8InOutApprox(uint8_t v) { return v; }
struct CRGB { uint8_t r, g, b; void setHSV(uint8_t, uint8_t, uint8_t) {} };
struct HSV_T { uint8_t Hue, Sat, Val; };
struct ControlVar_t { uint8_t Val, Changed; };
struct MobaLedLib_C {
  const uint8_t *cp; uint8_t *rp; uint32_t t = 0, t4w = 0; CRGB *leds; bool Initialize = true;
  HSV_T *HSV_p = nullptr; ControlVar_t *ActualVar_p = nullptr;
  uint8_t in = INP_ON, enable = INP_ON;
  uint8_t Get_Input(uint8_t ch) { return ch == 1 ? in : enable; }
  void Proc_AnalogPattern(uint8_t TimeCnt, bool AnalogMode);
  void IncCP_Pattern(uint8_t TimeCnt);
};
'''


# Ein LED-Kanal, 8 Bit je Zustand, Zustand i zeigt die Helligkeit i+1, danach im Goto Modus die Sprungtabelle
MAIN = r'''
#include "AnalogPattern.cpp"
#include <cstdlib>

static int errors = 0;
#define CHECK(cond, ...) do { if (!(cond)) { errors++; printf("Zeile %d: ", __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)
static const uint16_t DURATION = 100;

struct Pattern {
  MobaLedLib_C lib; CRGB led[2]; uint8_t ram[16]; ControlVar_t var; bool analog;
  Pattern(int states, uint8_t mode, std::vector<uint8_t> gototab, bool analogMode = false) : analog(analogMode) {
    bool isgoto = !gototab.empty();
    uint16_t cnt = states + (int)gototab.size();
    flash = {0, 7 << 2, (uint8_t)(isgoto ? SI_LocalVar : 1), 2, 1, 0, 255, 0, mode, DURATION & 255, DURATION >> 8, (uint8_t)cnt, (uint8_t)(cnt >> 8)};
    for (int i = 0; i < states; i++) flash.push_back(i + 1);
    flash.insert(flash.end(), gototab.begin(), gototab.end());
    flash.shrink_to_fit();
    memset(led, 0, sizeof(led)); memset(ram, 0, sizeof(ram)); var = {0, 0}; outside = 0;
    led[0].r = 77;
    lib.cp = flash.data(); lib.leds = led; if (isgoto) lib.ActualVar_p = &var;
  }
  uint8_t run(uint16_t after = DURATION) {
    lib.t += after; lib.rp = ram;
    lib.Proc_AnalogPattern(1, analog);
    lib.Initialize = false; var.Changed = 0;
    return led[0].r;
  }
  uint8_t set(uint8_t val) { var.Val = val; var.Changed = 1; return run(); }
  uint8_t state() { return ((AnalogPatternData_T*)ram)->State; }
};

// Sechs Zustände: Startmarken bei 0 und 3, am Ende jeder Gruppe ein Sprung zur Positionsmarke der Gruppe
static const std::vector<uint8_t> GOTO6 = {START_BIT | POS_M_BIT, 0, 1, START_BIT | POS_M_BIT, 0, 2};

static void goto_unknown_at_start(bool analog) {
  Pattern p(6, PM_NORMAL, GOTO6, analog);
  p.var = {9, 1};
  CHECK(p.run() == 77, "LED geändert: %d", p.led[0].r);
  for (int i = 0; i < 5; i++) CHECK(p.run() == 77, "LED geändert: %d", p.led[0].r);
  CHECK(p.state() == PT_INACTIVE, "Zustand %d", p.state());
  CHECK(outside == 0, "%d Zugriffe neben den Musterdaten (analog %d)", outside, analog);
  p.set(2);  // zweite Startmarke: das Muster läuft wieder
  for (int i = 0; i < 4; i++) { uint8_t v = p.run(); CHECK(v >= (analog ? 3 : 4) && v <= 6, "Wert %d (analog %d)", v, analog); }  // analog: blendet vom Zustand davor
  CHECK(outside == 0, "%d Zugriffe neben den Musterdaten", outside);
}

static void goto_unknown_while_running(bool analog) {
  Pattern p(6, PM_NORMAL, GOTO6, analog);
  p.run(); p.run(); p.run();
  uint8_t before = p.led[0].r;
  CHECK(p.set(3) == before, "LED geändert: %d statt %d", p.led[0].r, before);
  CHECK(p.run() == before && p.state() == PT_INACTIVE, "läuft weiter: %d, Zustand %d", p.led[0].r, p.state());
  CHECK(outside == 0, "%d Zugriffe neben den Musterdaten (analog %d)", outside, analog);
}

static void goto_enable(bool analog) {
  Pattern p(6, PM_NORMAL, GOTO6, analog);
  p.run(); p.run();
  p.lib.enable = INP_TURNED_OFF;
  CHECK(p.run() == 0 && p.state() == PT_INACTIVE, "nicht aus: %d, Zustand %d (analog %d)", p.led[0].r, p.state(), analog);
  CHECK(outside == 0, "%d Zugriffe neben den Musterdaten beim Ausschalten (analog %d)", outside, analog);
  p.lib.enable = INP_OFF; p.run();
  p.lib.enable = INP_TURNED_ON;  // die Variable hat sich nicht geändert
  p.run(); p.lib.enable = INP_ON; p.run();
  CHECK(p.led[0].r == 0, "LED %d (analog %d)", p.led[0].r, analog);
  CHECK(outside == 0, "%d Zugriffe neben den Musterdaten beim Einschalten (analog %d)", outside, analog);

  Pattern q(6, PM_NORMAL, GOTO6, analog);  // beim Start ausgeschaltet
  q.lib.enable = INP_OFF; q.run();
  q.lib.enable = INP_TURNED_ON; q.run();
  CHECK(q.led[0].r == 77 && outside == 0, "LED %d, %d Zugriffe neben den Musterdaten", q.led[0].r, outside);
}

static void ping_pong(int states) {
  Pattern p(states, PM_PINGPONG, {});
  int last = states - 1, s = 0, dir = 1;
  for (int i = 0; i < 3 * states; i++) {
    uint8_t v = p.run();
    if (v != s + 1) { CHECK(false, "%d Zustände, Schritt %d: %d statt %d", states, i, v, s + 1); return; }
    if (states <= 128) {  // hin und zurück
      if (s + dir > last || s + dir < 0) dir = -dir;
      s += dir;
    } else s = s == last ? 0 : s + 1;  // zu lang für das Richtungsbit: vorwärts und von vorn
  }
  CHECK(outside == 0, "%d Zugriffe neben den Musterdaten", outside);
}

int main() {
  for (int analog = 0; analog < 2; analog++) { goto_unknown_at_start(analog); goto_unknown_while_running(analog); goto_enable(analog); }
  for (int states : {4, 127, 128, 129, 200, 254}) ping_pong(states);
  return errors != 0;
}
'''


@unittest.skipUnless(CXX, "kein C++-Übersetzer")
class AnalogPattern(unittest.TestCase):
    def test_goto_and_ping_pong(self):
        folder = tempfile.mkdtemp(prefix="mll_ap_")
        self.addCleanup(shutil.rmtree, folder, True)
        for name, content in (("MobaLedLib.h", stub_header()), ("AnalogPattern.cpp", text("AnalogPattern.cpp")), ("main.cpp", MAIN)):
            with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
                fh.write(content)
        exe = os.path.join(folder, "test.exe")
        build = subprocess.run([CXX, "-std=c++17", "-w", "-I", folder, "-o", exe, os.path.join(folder, "main.cpp")],
                               capture_output=True, text=True, timeout=120)
        self.assertEqual(build.returncode, 0, build.stderr[-3000:])
        done = subprocess.run([exe], capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr[-500:])


if __name__ == "__main__":
    unittest.main()
