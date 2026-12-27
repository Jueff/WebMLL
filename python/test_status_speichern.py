# Datei-Version: 1.01 (2026-12-27) - test_status_speichern.py
# ----------------------------------------------------------------------------------------------
# Name:           test_status_speichern.py
# Path:           test_status_speichern.py
# Version:        1.01
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-27  Nano: gespeicherter Wert wird beim Wiederherstellen je Typ geprüft (v6.88)
#   1.00  2026-12-27  Status speichern: mehr als 8 Ein/Aus-Eingänge und Kanäle über 255 auf ESP32/Pico, Nano unverändert (Issue 335)
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echten Speicher-Funktionen aus LEDs_AutoProg.ino mit g++ (einmal wie für ESP32/Pico, einmal wie für den Nano),
schaltet Eingänge, "startet neu" und vergleicht. Ohne C++-Übersetzer wird dieser Teil übersprungen."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
CXX = CI.find_compiler()

# Ersatz für Arduino, EEPROM und MobaLedLib. Set_Input() ruft wie die Bibliothek den Callback auf.
STUBS = r'''
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <initializer_list>
typedef uint8_t byte;
#ifdef LONG_INP_ADDR
typedef uint16_t inch_t;
#else
typedef uint8_t inch_t;
#endif
#define PROGMEM
#define pgm_read_byte_near(p) (*(const uint8_t*)(p))
#define pgm_read_word_near(p) ((uint16_t)(((const uint8_t*)(p))[0] | (((const uint8_t*)(p))[1] << 8)))
#define EEPROM_START 64
#define EEPROM_SIZE  1024
#define CT_CHANNEL_CHANGED 0
#define CT_COUNTER_INITIAL 1
#define CT_COUNTER_CHANGED 2
#define INP_OFF       0
#define INP_TURNED_ON 1
#define INP_ON        3
#define INP_TURNED_OFF 2
#define ENABLE_STORE_STATUS
#define _USE_STORE_STATUS 1
static uint8_t eeprom[EEPROM_SIZE];
static int outside = 0, writes = 0;
static uint8_t touched[65536];                          // jeder Kanal, für den Set_Input() aufgerufen wurde  v1.01
static uint8_t PERSISTENCE_READ(int a)        { if (a < 0 || a >= EEPROM_SIZE) { outside++; return 0xFF; } return eeprom[a]; }
static void PERSISTENCE_WRITE(int a, uint8_t d) { if (a < 0 || a >= EEPROM_SIZE) { outside++; return; } eeprom[a] = d; writes++; }
void On_Callback(uint8_t CallbackType, inch_t ValueId, uint8_t OldValue, uint8_t *NewValue);
void StoreStatus(uint16_t EEPromAddr, uint8_t status);
struct Lib_T
{
  uint8_t in[65536];
  uint8_t Get_Input(inch_t c) { return in[c] ? INP_ON : INP_OFF; }
  void Set_Input(inch_t c, uint8_t On) { touched[c] = 1; uint8_t old = Get_Input(c), v = On; in[c] = On != 0; On_Callback(CT_CHANNEL_CHANGED, c, old, &v); }
  void Update() {}
} MobaLedLib;
static const uint8_t *tab; static size_t tabSize;
#define MLL_STORE_TAB  tab
#define MLL_STORE_SIZE tabSize
'''

MAIN = r'''
static int errors = 0, checks = 0;
#define CHECK(cond, ...) do { checks++; if (!(cond)) { if (errors++ < 20) { printf("FEHLER Zeile %d: ", __LINE__); printf(__VA_ARGS__); printf("\n"); } } } while (0)

static uint8_t raw[4096];
static void SetTab(const Store_Channel_T *t, int n)          // Tabelle auf ungerader Adresse wie in der Konfigurationsdatei
{ memcpy(raw + 1, t, n * sizeof(Store_Channel_T)); tab = raw + 1; tabSize = n * sizeof(Store_Channel_T); }
static void Fresh()   { memset(eeprom, 0xFF, sizeof(eeprom)); memset(MobaLedLib.in, 0, sizeof(MobaLedLib.in)); }
static void Restart() { memset(MobaLedLib.in, 0, sizeof(MobaLedLib.in)); RestoreStatus(); }
static void Counter(inch_t id, uint8_t v) { On_Callback(CT_COUNTER_CHANGED, id, (uint8_t)(v - 1), &v); }
static uint8_t CounterStart(inch_t id)    { uint8_t v = 0; On_Callback(CT_COUNTER_INITIAL, id, 0, &v); return v; }

static void Compare(const uint8_t *want, int first, int n, const char *what)
{
  for (int c = 0; c < 65536; c++)
    {
    bool inside = c >= first && c < first + n;
    uint8_t soll = inside ? want[c - first] : 0;
    if (MobaLedLib.in[c] != soll) { CHECK(false, "%s: InCnt %d, Kanal %d ist %d statt %d", what, n, c, MobaLedLib.in[c], soll); return; }
    }
  checks++;
}

static void Toggle(int n, int ch)
{
  Store_Channel_T t[] = { { (uint8_t)(IS_TOGGLE + n), (inch_t)ch } };
  SetTab(t, 1);
  uint8_t want[64];
  for (int i = 0; i < n; i++)                               // jeder Eingang einzeln, frisches EEPROM
      {
      Fresh(); memset(want, 0, sizeof(want));
      Set_Input(ch + i, 1); want[i] = 1;
      Restart(); Compare(want, ch, n, "einzeln");
      }
  Fresh(); memset(want, 0, sizeof(want));                   // viele Schaltvorgänge mit Neustarts dazwischen
  srand(n);
  for (int step = 0; step < 300; step++)
      {
      int i = rand() % n;
      want[i] = !want[i];
      Set_Input(ch + i, want[i]);
      if (step % 7 == 0)
         {
         uint8_t before[EEPROM_SIZE]; memcpy(before, eeprom, sizeof(before));
         Restart(); Compare(want, ch, n, "Folge");
#ifdef LONG_INP_ADDR
         CHECK(memcmp(before, eeprom, sizeof(before)) == 0, "Wiederherstellen hat das EEPROM geaendert (InCnt %d)", n);
#endif
         }
      }
}

int main()
{
#ifdef LONG_INP_ADDR
  CHECK(sizeof(Store_Channel_T) == 3, "Store_Channel_T hat %d Byte", (int)sizeof(Store_Channel_T));
  const int counts[] = { 1, 7, 8, 9, 16, 17, 63 };
  const int high = 300;
#else
  CHECK(sizeof(Store_Channel_T) == 2, "Store_Channel_T hat %d Byte", (int)sizeof(Store_Channel_T));
  const int counts[] = { 1, 7, 8 };
  const int high = 100;
#endif
  for (int n : counts) { Toggle(n, 10); Toggle(n, high); }

  {   // Die folgenden Zeilen haben eigene Speicherplätze
#ifdef LONG_INP_ADDR
  const int n = 17, bytes = 3;
#else
  const int n = 8, bytes = 1;
#endif
  Store_Channel_T t[] = { { (uint8_t)(IS_TOGGLE + n), 10 }, { (uint8_t)(IS_PULSE + 3), (inch_t)high }, { IS_COUNTER, 5 }, { (uint8_t)(IS_TOGGLE + 2), 40 } };
  SetTab(t, 4);
  Fresh();
  for (int i = 0; i < n; i++) Set_Input(10 + i, 1);
  Set_Input(high + 2, 1); Set_Input(high + 2, 0);
  Counter(5, 42);
  Set_Input(41, 1);
  CHECK(eeprom[64 + bytes] == 2, "Taster an falscher Stelle: %d", eeprom[64 + bytes]);
  CHECK(eeprom[64 + bytes + 1] == 42, "Zaehler an falscher Stelle: %d", eeprom[64 + bytes + 1]);
  CHECK(eeprom[64 + bytes + 2] == 2, "letzte Zeile an falscher Stelle: %d", eeprom[64 + bytes + 2]);
  memset(MobaLedLib.in, 0, sizeof(MobaLedLib.in));
  RestoreStatus();
  int on = 0; for (int c = 0; c < 65536; c++) on += MobaLedLib.in[c];
  CHECK(on == n + 1 && MobaLedLib.in[41], "nach Neustart %d Eingaenge an", on);
  CHECK(CounterStart(5) == 42, "Zaehler nach Neustart");
  }

  {   // Leeres EEPROM (0xFF): nichts außerhalb der Zeilen
#ifdef LONG_INP_ADDR
  const int n = 17;
#else
  const int n = 7;
#endif
  Store_Channel_T t[] = { { (uint8_t)(IS_TOGGLE + n), 10 }, { (uint8_t)(IS_PULSE + 3), 60 } };
  SetTab(t, 2);
  Fresh(); Restart();
  for (int c = 0; c < 65536; c++) if (MobaLedLib.in[c] && !(c >= 10 && c < 10 + n)) CHECK(false, "0xFF setzt Kanal %d", c);
#ifdef LONG_INP_ADDR
  CHECK(MobaLedLib.in[10] && MobaLedLib.in[25] && !MobaLedLib.in[26], "volle Bytes gelten wie bisher, das Byte mit einem Eingang ist ungueltig");
  // Taster: nur Nummern kleiner InCnt sind gültig
  for (int v = 3; v < 256; v++)
      {
      Fresh(); memset(eeprom, 0, sizeof(eeprom)); eeprom[64 + 3] = v;
      writes = 0;
      RestoreStatus();
      CHECK(!MobaLedLib.in[60 + v] && writes == 0, "Taster mit ungueltigem Wert %d", v);
      }
#endif
  }

  {   // Am Ende des EEPROM wird nichts darüber hinaus geschrieben
#ifdef LONG_INP_ADDR
  static Store_Channel_T t[140];                             // 140 * 8 Byte = 1120 Byte, Platz sind 960
  for (int i = 0; i < 140; i++) { t[i].TypAndInCnt = IS_TOGGLE + 63; t[i].Channel = 100 + 64 * i; }
  SetTab(t, 140);
  Fresh(); outside = 0;
  Set_Input(100 + 64 * 119 + 62, 1);                        // letzte Zeile, die noch passt
  CHECK(eeprom[64 + 119 * 8 + 7] == 0x40, "letzte passende Zeile");
  Set_Input(100 + 64 * 120, 1);
  Set_Input(100 + 64 * 139, 1);
  Restart();
  CHECK(outside == 0, "%d Zugriffe ausserhalb des EEPROM", outside);
#endif
  }

#ifndef LONG_INP_ADDR
  // v1.01: Nano: jeder gespeicherte Wert 0..255. Set_Input() nur innerhalb der Zeilen, die Nachbarzeile bleibt erhalten.
  for (int n : { 1, 3, 7, 8, 14, 15, 16, 63 })
      {
      Store_Channel_T t[] = { { (uint8_t)(IS_PULSE + n), 10 }, { (uint8_t)(IS_PULSE + n), (inch_t)(10 + n) } };
      SetTab(t, 2);
      for (int v = 0; v < 256; v++)
          {
          Fresh(); eeprom[64] = v; eeprom[65] = 0;
          memset(touched, 0, sizeof(touched));
          RestoreStatus();
          int wrong = -1;
          for (int c = 0; c < 65536; c++)
              if (touched[c] != ((v < n && c == 10 + v) || c == 10 + n)) { wrong = c; break; }
          CHECK(wrong < 0, "Taster InCnt %d, Wert %d: Kanal %d", n, v, wrong);
          CHECK(eeprom[65] == 0, "Taster InCnt %d, Wert %d: Nachbarzeile ist jetzt %d", n, v, eeprom[65]);
          }
      }
  for (int n : { 1, 3, 7, 8, 15, 16 })                      // Ein/Aus: Bits ohne Eingang machen das Byte ungültig
      {
      Store_Channel_T t[] = { { (uint8_t)(IS_TOGGLE + n), 10 } };
      SetTab(t, 1);
      for (int v = 0; v < 256; v++)
          {
          Fresh(); eeprom[64] = v;
          memset(touched, 0, sizeof(touched));
          RestoreStatus();
          bool valid = n >= 8 || (v >> n) == 0;
          int wrong = -1;
          for (int c = 0; c < 65536; c++)
              {
              bool inside = c >= 10 && c < 10 + n;
              if (touched[c] != (valid && inside) || MobaLedLib.in[c] != (valid && inside && c < 18 && ((v >> (c - 10)) & 1))) { wrong = c; break; }
              }
          CHECK(wrong < 0, "Ein/Aus InCnt %d, Wert %d: Kanal %d", n, v, wrong);
          }
      }
#endif

  printf("%d Pruefungen, %d Fehler\n", checks, errors);
  return errors != 0;
}
'''


def read(*parts):
    with open(os.path.join(HERE, *parts), encoding="utf-8") as fh:
        return fh.read()


def program():
    ino = read("LEDs_AutoProg", "LEDs_AutoProg.ino")
    header = read("LEDs_AutoProg", "LEDs_AutoProg.h")
    set_input = re.search(r"^void Set_Input\(inch_t channel.*?^}", ino, re.M | re.S).group(0)
    start = ino.rindex("#if defined(ENABLE_STORE_STATUS)", 0, ino.index("// if function returns TRUE the calling loop stops"))
    end = ino.index("\n", ino.index("#endif // ENABLE_STORE_STATUS"))
    types = header[header.index("typedef bool(*HandleValue_t)"):header.index("} __attribute__ ((packed)) Store_Channel_T;")]
    types += "} __attribute__ ((packed)) Store_Channel_T;\n"
    return STUBS + types + set_input + "\n" + ino[start:end] + "\n" + MAIN


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestSpeichern(unittest.TestCase):
    def _run(self, defines):
        folder = tempfile.mkdtemp(prefix="mll_status_")
        try:
            with open(os.path.join(folder, "t.cpp"), "w", encoding="utf-8") as fh:
                fh.write(program())
            env = dict(os.environ, PATH=os.path.dirname(CXX) + os.pathsep + os.environ.get("PATH", ""))
            r = subprocess.run([CXX, "-O1", "-std=gnu++11"] + defines + ["t.cpp", "-o", "t.exe"], cwd=folder, env=env,
                               capture_output=True, text=True, errors="replace", timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr[-4000:])
            r = subprocess.run([os.path.join(folder, "t.exe")], cwd=folder, env=env, capture_output=True, text=True, errors="replace", timeout=60)
            self.assertEqual(r.returncode, 0, r.stdout[-4000:] + r.stderr)
            self.assertIn(", 0 Fehler", r.stdout)
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_esp32_pico(self):
        self._run(["-DLONG_INP_ADDR"])

    def test_nano(self):
        self._run([])


class TestFormat(unittest.TestCase):
    def test_generator_schreibt_inch_t(self):
        source = read("proggen", "M06_Write_Header.py")
        self.assertIn("'    inch_t  Channel;", source)
        self.assertNotIn("'    uint8_t Channel;'", source)

    def test_format_der_konfigurationsdatei(self):
        firmware = int(re.search(r"#define MLL_CFG_VERSION\s+(\d+)", read("LEDs_AutoProg", "MLLDynConfig.h")).group(1))
        studio = int(re.search(r"^BLOB_VERSION = (\d+)", read("headless", "headless_dyn_config.py"), re.M).group(1))
        self.assertEqual(firmware, studio)
        self.assertGreaterEqual(studio, 9)  # 8 hatte 2 Byte je Eintrag in Store_Values


if __name__ == "__main__":
    unittest.main()
