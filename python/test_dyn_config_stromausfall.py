# Datei-Version: 1.01 (2026-12-27) - test_dyn_config_stromausfall.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dyn_config_stromausfall.py
# Path:           test_dyn_config_stromausfall.py
# Version:        1.01
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Neu (Issue 325): Stromausfall und Fehler beim Speichern der schnellen Konfiguration (LEDs_AutoProg/MLLDynConfig.h)
#   1.01  2026-12-27  Ersatz für persistence_flush() (Issue 324). Zeile mit '// v1.01'
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echte Datei LEDs_AutoProg/MLLDynConfig.h mit g++ und einem Ersatz für das Dateisystem und überträgt Konfigurationen
mit dem Protokoll ~MLLCFG. Vor jedem Schreibzugriff wird einmal der Strom "abgeschaltet" und danach neu geladen:
Es muss immer die alte oder die neue Konfiguration gültig sein. Schlägt rename() fehl, muss die alte Konfiguration bleiben.
Nicht geprüft: echtes LittleFS und echte Hardware."""
import os
import shutil
import subprocess
import tempfile
import unittest

from headless import headless_dyn_config as DC
from simulator_linux import compiler_install

HERE = os.path.dirname(os.path.abspath(__file__))
SIG = "0123456789abcdef"

LITTLEFS_H = r'''
#pragma once
#include <map>
#include <memory>
#include <string>
struct PowerCut {};
struct FSInfo { size_t totalBytes, usedBytes; };
struct FakeFS;
struct File {
  std::string *data = nullptr; size_t pos = 0;
  explicit operator bool() const { return data != nullptr; }
  size_t size() { return data->size(); }
  int read(uint8_t *b, size_t n) { n = std::min(n, data->size() - pos); memcpy(b, data->data() + pos, n); pos += n; return (int)n; }
  size_t write(const uint8_t *b, size_t n);
  void close() { data = nullptr; }
};
struct FakeFS {
  std::map<std::string, std::string> files;
  long step = 0, cut = -1; bool failRename = false;
  void change() { if (step++ == cut) throw PowerCut(); }   // vor jeder Aenderung am Dateisystem
  bool begin() { return true; }
  bool info(FSInfo &i) { i.totalBytes = 1 << 19; i.usedBytes = 0; for (auto &f : files) i.usedBytes += f.second.size(); return true; }
  File open(const char *p, const char *mode) {
    File f;
    if (*mode == 'w') { change(); files[p] = ""; }
    auto it = files.find(p);
    if (it != files.end()) f.data = &it->second;
    return f;
  }
  bool remove(const char *p) { if (!files.count(p)) return false; change(); return files.erase(p) != 0; }
  bool rename(const char *a, const char *b) {              // wie lfs_rename: ein vorhandenes Ziel wird in einem Schritt ersetzt
    if (failRename || !files.count(a)) return false;
    change(); files[b] = files[a]; files.erase(a); return true;
  }
  void reboot() { cut = -1; step = 0; failRename = false; }
};
static FakeFS LittleFS;
inline size_t File::write(const uint8_t *b, size_t n) { LittleFS.change(); data->append((const char*)b, n); return n; }
'''

ADMIN_H = r'''
#pragma once
static std::string reply;
static void persistence_flush() {}  // v1.01
static void MllReplyLine(Stream &, const char *fmt, ...) { char b[300]; va_list a; va_start(a, fmt); vsnprintf(b, sizeof(b), fmt, a); va_end(a); reply = b; }
static void MllCommunicationError(Stream &, const char *r) { reply = std::string("~MLLERR ") + r; }
'''

MAIN = r'''
#include <algorithm>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#define F(x) x
#define EndCfg 0
#define OUTPUT 1
#define HIGH 1
#define LOW 0
struct Stream { void flush() {} };
struct MobaLedLib_C { void Set_Input(int, int) {} bool Get_Input(int) { return false; } };
static uint16_t mllNumLeds;
static int restarts = 0;
static struct { void restart() { restarts++; } } rp2040;
static void delay(int) {}
#define MLL_DYNAMIC_CONFIG
#include "MLLDynConfig.h"

static Stream port;
static int bad = 0;
static void check(bool ok, const char *what, long n) { if (!ok) { bad++; printf("FEHLER %s (Schritt %ld, Antwort '%s')\n", what, n, reply.c_str()); } }
static std::string readFile(const char *p) { std::string s; FILE *f = fopen(p, "rb"); int c; while ((c = fgetc(f)) != EOF) s += (char)c; fclose(f); return s; }
static uint32_t crcOf(const std::string &s) { return MllCrc32(0, (const uint8_t*)s.data(), s.size()); }
static void line(std::string s) { MllCfgProcessLine(port, &s[0]); }
static void send(const std::string &d)
{
  char b[80];
  snprintf(b, sizeof(b), "BEGIN %lu %08lx", (unsigned long)d.size(), (unsigned long)crcOf(d)); line(b);
  for (size_t p = 0; p < d.size(); p += 100)
  {
    std::string s = "DATA " + std::to_string(p) + " ";
    for (size_t i = p; i < std::min(p + 100, d.size()); i++) { snprintf(b, sizeof(b), "%02x", (uint8_t)d[i]); s += b; }
    line(s);
  }
  line("END");
}
static uint32_t boot() { mllRxActive = false; LittleFS.reboot(); return MllDynLoad() ? mllDyn.id : 0; }

int main(int, char **argv)
{
  std::string a = readFile(argv[1]), b = readFile(argv[2]);
  uint32_t ia = crcOf(a), ib = crcOf(b);
  send(a); check(reply == "~MLLCFG OK" && boot() == ia, "erste Konfiguration", 0);
  send(b); check(reply == "~MLLCFG OK" && boot() == ib, "zweite Konfiguration", 0);
  send(a); check(reply == "~MLLCFG OK" && boot() == ia, "dritte Konfiguration", 0);
  check(restarts == 3, "Neustart nach jeder Konfiguration", restarts);
  long n = 0, before = 0, after = 0;
  for (bool done = false; !done; n++)
  {
    LittleFS.cut = n;
    try { send(b); done = true; } catch (PowerCut &) {}
    uint32_t id = boot();
    if (id == ia) before++; else if (id == ib) after++;
    check(id == ia || id == ib, "nach dem Stromausfall gibt es keine Konfiguration", n);
    send(a); check(boot() == ia, "Uebertragen nach dem Stromausfall", n);
  }
  check(n > 5 && before > 0 && after > 0, "Zahl der Stromausfaelle", n);
  LittleFS.failRename = true; send(b);
  check(reply == "~MLLERR rename", "Meldung bei Fehler von rename", 0);
  check(boot() == ia, "alte Konfiguration nach Fehler von rename", 0);
  printf("%ld Stromausfaelle, alt %ld, neu %ld, %d Fehler\n", n - 1, before, after, bad);
  return bad != 0;
}
'''


def blob(leds, size):
    params = {"num_leds": leds, "channels": [leds], "controllers": [[16, 0, 0, leds]], "leds_per_channel": ",%d" % leds, "start_msg": "Test"}
    return DC.pack_blob(bytes(i % 251 for i in range(size)), b"", b"", b"", b"", 50, SIG, DC.pack_params(params))


class Stromausfall(unittest.TestCase):
    def test_konfiguration_bleibt_erhalten(self):
        gxx = compiler_install.find_compiler()
        if not gxx:
            self.skipTest("kein g++ gefunden")
        folder = tempfile.mkdtemp(prefix="mll_stromausfall_")
        try:
            shutil.copy(os.path.join(HERE, "LEDs_AutoProg", "MLLDynConfig.h"), folder)
            for name, text in (("LittleFS.h", LITTLEFS_H), ("MLLAdminCommunication.h", ADMIN_H), ("t.cpp", MAIN)):
                with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                    f.write(text)
            for name, data in (("a.bin", blob(20, 700)), ("b.bin", blob(30, 900))):
                with open(os.path.join(folder, name), "wb") as f:
                    f.write(data)
            env = dict(os.environ, PATH=os.path.dirname(gxx) + os.pathsep + os.environ.get("PATH", ""))
            r = subprocess.run([gxx, "-std=c++17", "-O1", "-I.", '-DMLL_FIRMWARE_SIG="%s"' % SIG, "t.cpp", "-o", "t.exe"], cwd=folder, env=env, capture_output=True, text=True, errors="replace", timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            r = subprocess.run([os.path.join(folder, "t.exe"), "a.bin", "b.bin"], cwd=folder, env=env, capture_output=True, text=True, errors="replace", timeout=60)
            self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr)
            self.assertIn(", 0 Fehler", r.stdout)
        finally:
            shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
