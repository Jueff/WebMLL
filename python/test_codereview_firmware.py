# Datei-Version: 1.04 (2026-12-31) - test_codereview_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           test_codereview_firmware.py
# Path:           test_codereview_firmware.py
# Version:        1.04
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-31  Issue 535, 6.7: voller Sendepuffer des DCC Arduinos. Zeilen mit '# v1.04'
#   1.03  2026-12-30  Version 7.27, Issue 535: Startbit des Pico, Tag/Nacht-Uhr nach einer Pause, Keepalive am ESP32. Zeilen mit '# v1.03'
#   1.02  2026-12-29  Pull Request 492: das Programm des DCC Arduinos fragt in loop() nach Befehlen vom PC (Poll_Identity), im Test ohne Wirkung. Zeilen mit '# v1.02'
#   1.01  2026-12-28  Issue 458: die DCC-Automatik der LichtMaschine und des DCC Arduinos im Vergleich. Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu (Version 7.07): Issues 422, 439 bis 443
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echten Funktionen der Firmware mit g++ und Ersatz für Arduino, Bibliotheken und Register und führt sie aus.
Ohne C++-Übersetzer wird dieser Teil übersprungen. Der Hinweis zum Nano (Issue 443) wird im Generator geprüft."""
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
CXX = CI.find_compiler()
INO = os.path.join("LEDs_AutoProg", "LEDs_AutoProg.ino")
SRC = os.path.join("libraries", "MobaLedLib", "src")

STUBS = r'''
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
typedef uint8_t byte;
#define pgm_read_byte_near(p) (*(const uint8_t*)(p))
static int errors = 0;
#define CHECK(cond, ...) do { if (!(cond)) { errors++; printf("Zeile %d: ", __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)
static uint32_t now = 1000;
static uint32_t millis() { return now; }
'''


def text(path, encoding="utf-8"):
    with open(os.path.join(HERE, path), encoding=encoding) as fh:
        return fh.read()


def cut(source, start, end):
    i = source.index(start)
    return source[i:source.index(end, i)]


DCC_FILES = {"NmraDcc.h": "#pragma once\ntypedef int DCC_MSG;\n#define MAN_ID_DIY 0\n#define CV29_ACCESSORY_DECODER 0\n#define CV29_OUTPUT_ADDRESS_MODE 0\n"  # v1.01
                          "struct NmraDcc { void pin(int, int) {} void init(int, int, int, int) {} void process() {} };\n",  # v1.01
             "EEPROM.h": "#pragma once\nstatic struct { uint8_t v = 0xFF; int read(int) { return v; } void write(int, uint8_t x) { v = x; } void commit() {} } EEPROM;\n",  # v1.01
             "CommInterface.h": "#pragma once\nstruct InMemoryStream {};\nstruct CommInterface { static char last[40]; static int sent; static void addToSendBuffer(const char *s) { strcpy(last, s); sent++; }\n"  # v1.01
                            "static void setLastSignalTime(uint32_t) {} void setup(int, InMemoryStream&) {} virtual void process() {} };\nchar CommInterface::last[40]; int CommInterface::sent = 0;\n",  # v1.01
             "Helpers.h": "#pragma once\n#define if_printf(...)\n",  # v1.01
             "DCCInterface.h": text(os.path.join(SRC, "DCCInterface.h")), "DCCInterface.cpp": text(os.path.join(SRC, "DCCInterface.cpp"))}  # v1.01


@unittest.skipUnless(CXX, "kein C++-Übersetzer")
class Firmware(unittest.TestCase):
    def run_cpp(self, code, files=(), defines=(), expected=""):  # v1.01
        folder = tempfile.mkdtemp(prefix="mll_fw_")
        self.addCleanup(shutil.rmtree, folder, True)
        for name, content in dict(files, **{"main.cpp": code}).items():
            with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
                fh.write(content)
        exe = os.path.join(folder, "test.exe")
        build = subprocess.run([CXX, "-std=c++17", "-fpermissive", "-w", "-I", folder] + ["-D" + d for d in defines] + ["-o", exe, os.path.join(folder, "main.cpp")],
                               capture_output=True, text=True, timeout=120)
        self.assertEqual(build.returncode, 0, build.stderr[-3000:])
        done = subprocess.run([exe], capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, done.stdout), (0, expected), done.stderr[-500:])  # v1.01
        return done.stdout  # v1.01

    def test_send_inputs_ends(self):
        """Issue 422"""
        body = cut(text(INO), "void Send_Inputs(char type, bool forceSend)", "\n#endif\n\n")
        for total in (7, 252, 253, 255, 260, 1000):
            self.run_cpp(STUBS + r'''
struct { int calls = 0; uint8_t Get_Input(uint16_t c) { if (++calls > 5000) { printf("endlos"); exit(1); } return c == TOTAL_SEND_INPUTS - 1 + 3; } } MobaLedLib;
struct { uint8_t last[600]; size_t len = 0; void write(const uint8_t *p, size_t n) { memcpy(last, p, n); len = n; } } Serial;
''' + body + r'''
int main() {
  Send_Inputs('x', true);
  size_t data = (TOTAL_SEND_INPUTS + 6) / 7;
  CHECK(Serial.len == data + 3, "Laenge %d", (int)Serial.len);
  CHECK(Serial.last[1] == (uint8_t)(data + 1), "Laengenbyte %d", Serial.last[1]);
  uint8_t bit = 0; for (int i = 0; i < 7; i++) bit = (bit << 1) | ((data - 1) * 7 + i == TOTAL_SEND_INPUTS - 1);
  CHECK(Serial.last[1 + data] == bit, "letzter Eingang %d statt %d", Serial.last[1 + data], bit);
  return errors;
}''', defines=("MLL_SEND_INPUTS_ON", "START_SEND_INPUTS=3", "TOTAL_SEND_INPUTS=%d" % total))

    def test_led_to_var_ends(self):
        """Issue 442"""
        body = cut(text(INO), "  void Update_LED2Var()", "           #if 0 && !defined(NO_SERIAL_OPTPUT) // Debug") + "}}}\n"
        for count in (255, 256, 300):
            self.run_cpp(STUBS + r'''
typedef uint16_t inch_t;
#define pgm_read_inch(p) (*(p))
#define pgm_read_word_near(p) (*(p))
enum { T_EQUAL_THEN, T_NOT_EQUAL_THEN, T_LESS_THEN, T_GREATER_THAN, T_BIN_MASK, T_NOT_BIN_MASK };
struct LED2Var_Tab_T { uint16_t Var_Nr, LED_Nr; uint8_t Offset_and_Typ, Val; };
static LED2Var_Tab_T MLL_L2V_TAB[COUNT];
#define MLL_L2V_COUNT (sizeof(MLL_L2V_TAB) / sizeof(LED2Var_Tab_T))
static uint8_t leds[1][3];
struct { int calls = 0; void Set_Input(uint16_t, uint8_t) { if (++calls > 1000) { printf("endlos"); exit(1); } } } MobaLedLib;
''' + body + 'int main() { Update_LED2Var(); CHECK(MobaLedLib.calls == COUNT, "%d", MobaLedLib.calls); return errors; }', defines=("LONG_INP_ADDR", "LONG_LED_ADDR", "COUNT=%d" % count))

    def test_sound_queue(self):
        """Issue 439"""
        source = text(os.path.join("LEDs_AutoProg", "SoundProcessor.h"), "latin-1")
        body = source[source.index("class SoundProcessor"):]
        for offset in (0, 1):
            self.run_cpp(STUBS + r'''
typedef uint16_t inch_t;
#define pgm_read_inch(p) (*(const uint8_t*)(p))
#define INP_TURNED_ON 1
#define SOUND_CHANNEL_CMD_PLAY_RANDOM 15
#define SOUND_CHANNEL_CMD_PLAY_TRACK 14
#define SOFTWARE_SERIAL_TYPE int
#define SOFTWARE_SERIAL(p) nullptr
static int locked = 0, locks = 0;
#define SOUNDPROCESSOR_MUTEX_ENTER do { CHECK(!locked, "doppelt gesperrt"); locked = 1; locks++; } while (0)
#define SOUNDPROCESSOR_MUTEX_EXIT locked = 0
static uint8_t random8(int) { return 2; }
struct MobaLedLib_C { uint8_t Get_Input(inch_t) { return INP_TURNED_ON; } } lib, *pMobaLedLib = &lib;
struct SoundPlayer {
  bool free = true; int n = 0; uint8_t cmd[20], arg[20];
  int GetType() { return 0; }
  bool available() { return free; }
  void loop() {}
  void process(uint8_t c, const uint8_t *a) { CHECK(!locked, "Senden innerhalb der Sperre"); cmd[n] = c; arg[n++] = a[0]; }
};
''' + body.replace("result->begin(baudrate);", "").replace("#endif\n", "#endif\n") .rsplit("#endif", 1)[0] + r'''
int main() {
  uint8_t buffer[10]; SoundPlayer p; SoundPlayer *players[] = {&p}; SoundProcessor s(buffer, 10, players);
  const uint8_t track[] = {5, 0, 14, 7, 0, 0}, random_[] = {5, 0, 15, 10, 4, 0};
  const uint8_t *a = track + 1 - ADD_INCH_OFFSET, *b = random_ + 1 - ADD_INCH_OFFSET;
  CHECK(s.handle(a, true) == 4 + ADD_INCH_OFFSET, "erster");
  CHECK(s.handle(b, true) == 4 + ADD_INCH_OFFSET, "zweiter");
  CHECK(s.handle(a, true) == 4 + ADD_INCH_OFFSET, "voll");               // passt nicht mehr hinein, die Länge stimmt trotzdem
  p.free = false; for (int i = 0; i < 5; i++) CHECK(!s.process(), "Modul belegt");
  p.free = true; CHECK(s.process() && s.process(), "gesendet"); s.process();
  CHECK(p.n == 2, "Anzahl %d", p.n);
  CHECK(p.cmd[0] == 14 && p.arg[0] == 7, "erster Befehl");
  CHECK(p.cmd[1] == 14 && p.arg[1] == 12, "Zufall wird einmal addiert: %d", p.arg[1]);
  CHECK(locks > 0 && !locked, "Sperre");
  return errors;
}''', defines=("ADD_INCH_OFFSET=%d" % offset,))

    def test_can_frames(self):
        """Issue 441"""
        ino = text(INO)
        accessory = cut(ino, "void Proc_Accessory(uint8_t *rxBuf)", "   #if defined(USE_ATTiny_CAN_GBM)")
        process = cut(ino, "void Process_CAN()", "#endif // USE_CAN_AS_INPUT")
        parse = cut(text(os.path.join(SRC, "MLL_CAN", "ESP32SJA1000.cpp")), "int ESP32SJA1000Class::parsePacket()", "void ESP32SJA1000Class::onReceive")
        self.run_cpp(STUBS + r'''
#define REG_SR 2
#define REG_CMR 1
#define REG_SFF 16
#define REG_EFF 16
struct Guard { uint8_t before[8]; uint8_t data[8]; uint8_t after[8]; };
struct ESP32SJA1000Class {
  uint8_t reg[40]; bool _rxExtended, _rxRtr; int _rxDlc, _rxIndex, _rxLength; long _rxId; Guard g;
#define _rxData g.data
  uint8_t readRegister(int r) { return reg[r]; }
  void modifyRegister(int, int, int) {}
  bool packetRtr() { return _rxRtr; }
  long packetId() { return _rxId; }
  int parsePacket();
  size_t readBytes(uint8_t *p, size_t n) { CHECK(n <= 8, "%d Bytes gelesen", (int)n); if (n > 8) n = 8; memcpy(p, g.data, n); return n; }
} CAN;
static bool CAN_ok = true; static int switched = 0, address = 0;
static void Update_InputCh_if_Addr_exists(uint16_t a, uint8_t, uint8_t) { switched++; address = a; }
''' + parse + accessory + process + r'''
static int frame(int dlc, bool rtr) {
  memset(&CAN.reg, 0, sizeof(CAN.reg)); memset(&CAN.g, 0x55, sizeof(CAN.g)); switched = 0;
  uint32_t id = 0x00160000; CAN.reg[REG_SR] = 1; CAN.reg[REG_SFF] = 0x80 | (rtr ? 0x40 : 0) | dlc;
  CAN.reg[17] = id >> 21; CAN.reg[18] = id >> 13; CAN.reg[19] = id >> 5; CAN.reg[20] = id << 3;
  const uint8_t data[8] = {0, 0, 0x30, 9, 1, 1, 0, 0}; memcpy(CAN.reg + 21, data, 8);
  Process_CAN();
  for (int i = 0; i < 8; i++) CHECK(CAN.g.after[i] == 0x55, "DLC %d schreibt ueber das Ende", dlc);
  return switched;
}
int main() {
  CHECK(frame(6, false) == 1 && address == 10, "normaler Rahmen %d %d", switched, address);
  CHECK(frame(8, false) == 1, "8 Byte");
  CHECK(frame(15, false) == 1, "DLC 15 sind 8 Byte");
  CHECK(frame(4, false) == 0, "zu kurz");
  CHECK(frame(6, true) == 0, "RTR");
  return errors;
}''', defines=("ESP32",))

    def test_dcc_button_release_detection(self):
        """Issue 440"""
        self.run_cpp(STUBS + r'''
#include "DCCInterface.cpp"
static DCCInterface dcc; static InMemoryStream stream;
static void wait(uint32_t ms) { for (uint32_t end = now + ms; now < end; now += 50) dcc.process(); }
static void start(uint8_t mode) { DCCInterface::DCCLastTime = 0; DCCInterface::recentButtonPressTime = 0; DCCInterface::releaseModeChangeDetection = false; dcc.setup(1, 2, stream, true, mode); }
int main() {
  start(GEN_AUTOMATIC);
  notifyDccAccTurnoutOutput(7, 1, 1); wait(31000);
  CHECK(DCCInterface::release_mode == 2 && EEPROM.v == 0xAA, "Automatik an: %d %02X", DCCInterface::release_mode, EEPROM.v);
  notifyDccAccTurnoutOutput(7, 1, 1); wait(200); notifyDccAccTurnoutOutput(7, 1, 0);          // erstes Loslassen
  CHECK(DCCInterface::release_mode == 0 && EEPROM.v == 0x55, "Automatik aus: %d %02X", DCCInterface::release_mode, EEPROM.v);
  int sent = CommInterface::sent; notifyDccAccTurnoutOutput(8, 1, 1); wait(60000);
  CHECK(CommInterface::sent == sent + 1, "Schalter bleibt an");
  EEPROM.v = 0xAA; start(GEN_AUTOMATIC);                                                      // Neustart mit falschem Wert
  notifyDccAccTurnoutOutput(7, 1, 1); wait(200); notifyDccAccTurnoutOutput(7, 1, 0);
  CHECK(DCCInterface::release_mode == 0 && EEPROM.v == 0x55, "nach dem Neustart: %d %02X", DCCInterface::release_mode, EEPROM.v);
  start(GEN_ON); EEPROM.v = 0x11;                                                             // fest eingestellt: keine Automatik
  notifyDccAccTurnoutOutput(7, 1, 1); notifyDccAccTurnoutOutput(7, 1, 0); wait(31000);
  CHECK(DCCInterface::release_mode == 2 && EEPROM.v == 0x11, "fest an");
  start(GEN_OFF); notifyDccAccTurnoutOutput(7, 1, 1); wait(31000);
  CHECK(DCCInterface::release_mode == 0 && EEPROM.v == 0x11, "fest aus");
  return errors;
}''', DCC_FILES, defines=("ESP32",))  # v1.01


    def test_dcc_button_release_same_as_dcc_arduino(self):  # v1.01
        """Issue 458: die Automatik steht auch im Programm des DCC Arduinos (23_A). Beide müssen auf dieselbe Folge von Befehlen gleich antworten."""  # v1.01
        sketch = text(os.path.join("libraries", "MobaLedLib", "examples", "23_A.DCC_Interface", "23_A.DCC_Interface.ino"))  # v1.01
        old = (cut(sketch, "uint16_t LastAddr;", "uint8_t Use_RS232") + cut(sketch, "void sendToLEDArduino(", "\n}\n") + "\n}\n"  # v1.01
               + cut(sketch, "#if GEN_BUTTON_RELEASE_COM==GEN_AUTOMATIC\nvoid StoreReleaseMode", "\n}\n#endif") + "\n}\n#endif\n" + cut(sketch, "void notifyDccAccTurnoutOutput(", "\n}\n") + "\n}\n"  # v1.01
               + "void start() { release_mode = 0; LastTime = 0; recentButtonPressTime = 0;\n" + cut(sketch, "  #if GEN_BUTTON_RELEASE_COM==GEN_OFF", "  #ifdef DEBUG_GEN_BUTTON_RELEASE\n    switch") + "}\n"  # v1.01
               + cut(sketch, "void loop(){", "  Dcc.process();") + "}\n")  # v1.01
        run = r'''
int main() {
  uint32_t seed = 1;
  for (int round = 0; round < 40; round++) {
    if (round % 8 == 0) EEPROM.v = 0xFF;
    printf("Start\n"); start();
    for (int i = 0; i < 12; i++) {
      seed = seed * 1103515245 + 12345; uint32_t r = seed >> 8;
      notifyDccAccTurnoutOutput(1 + r % 3, (r >> 4) & 1, (r >> 6) % (round % 4 + 1) ? 1 : (r >> 9) & 1);
      for (uint32_t end = now + ((r >> 12) % 5 == 0 ? 31000 : 50 + (r >> 15) % 600); now < end; now += 50) loop();
      printf("%d EEPROM %02X\n", i, EEPROM.v);
    }
  }
  return 0;
}'''  # v1.01
        head = STUBS + "\n#define GEN_BUTTON_RELEASE_COM 1\n"  # v1.01
        results = []  # v1.01
        for code in ('#include <EEPROM.h>\nstatic void AddToSendBuffer(const char *s) { printf("%u %s", now, s); }\nvoid sendToLEDArduino(uint16_t, uint8_t, uint8_t);\nvoid Poll_Identity() {}\n' + old,  # v1.01  # v1.02
                     '#include "DCCInterface.cpp"\nstatic DCCInterface dcc; static InMemoryStream stream; static void loop() { dcc.process(); }\n'  # v1.01
                     "static void start() { DCCInterface::DCCLastTime = 0; DCCInterface::recentButtonPressTime = 0; dcc.setup(1, 2, stream, true, GEN_AUTOMATIC); }\n"):  # v1.01
            files = dict(DCC_FILES)  # v1.01
            files["CommInterface.h"] = files["CommInterface.h"].replace("strcpy(last, s); sent++;", 'printf("%u %s", now, s);')  # v1.01
            results.append(self.run_cpp(head + code + run, files, defines=("ESP32",), expected=mock.ANY))  # v1.01
        self.assertGreater(results[0].count("@"), 400)  # v1.01
        self.assertTrue("EEPROM AA" in results[0] and "EEPROM 55" in results[0])  # v1.01
        self.assertEqual(results[0], results[1])  # v1.01

    def test_dcc_send_buffer_full(self):  # v1.04
        """Issue 535, 6.7: ein voller Sendepuffer verwirft nur die neue Meldung"""  # v1.04
        sketch = text(os.path.join("libraries", "MobaLedLib", "examples", "23_A.DCC_Interface", "23_A.DCC_Interface.ino"))  # v1.04
        body = (cut(sketch, "#define QUEUESIZE", "uint8_t           Error") + cut(sketch, "#define sizemask", "/*\n  Problem:")  # v1.04
                + cut(sketch, "void AddToSendBuffer(const char *s)", "#include <stdarg.h>"))  # v1.04
        self.run_cpp(STUBS + r"""
static uint8_t Error = 0; static uint32_t DisableSerial = 0;
#define SERIAL_DISABLED 0
""" + body + r"""
static char out[200];
static const char *drain() { int n = 0; while (QueueFill()) { out[n++] = *rp++; if (rp >= EndSendBuffer) rp = SendBuffer; } out[n] = 0; return out; }
static void add(int i) { char s[20]; sprintf(s, "@%4i %02X %02X\n", i, 1, 1); AddToSendBuffer(s); }
int main() {
  for (int round = 0; round < 12; round++) {                                  // jede Runde beginnt an einer anderen Stelle des Ringpuffers
    Error = 0;
    for (int i = 1; i <= 25; i++) add(i);
    AddToSendBuffer("123456\n");                                              // 7 Zeichen passen genau: 127 von 128
    AddToSendBuffer("x");
    const char *got = drain();
    CHECK(strlen(got) == 127 && !strncmp(got, "@   1 01 01\n", 12) && !strcmp(got + 108, "@  10 01 01\n123456\n"), "Runde %d: %d '%s'", round, (int)strlen(got), got);
    CHECK(Error == 16, "Fehlerzähler %d", Error);
    add(99); CHECK(!strcmp(drain(), "@  99 01 01\n"), "nach dem Überlauf");
  }
  return errors;
}
""")  # v1.04

    def test_pico_start_bit(self):  # v1.03
        """Issue 535, 6.8: alle Bits einschließlich Startbit liegen in der Sperre der Interrupts"""  # v1.03
        body = cut(text(os.path.join("LEDs_AutoProg", "SoftwareSerialTX.cpp")), "size_t SoftwareSerialTX::write(uint8_t b)", "void SoftwareSerialTX::begin")  # v1.03
        self.run_cpp(STUBS + r"""
struct SoftwareSerialTX { uint8_t _transmitPin = 5; uint32_t _tx_delay = 104; size_t write(uint8_t b); };
static bool locked = false; static char bits[20]; static int count = 0;
static uint32_t save_and_disable_interrupts() { locked = true; return 1; }
static void restore_interrupts(uint32_t) { locked = false; }
static void busy_wait_us_32(uint32_t) {}
static void digitalWrite(uint8_t, int v) { CHECK(locked, "Bit %d ohne Sperre", count); bits[count++] = '0' + v; }
""" + body + r"""
int main() { SoftwareSerialTX s; s.write(0x7E); CHECK(!strcmp(bits, "0011111101"), "%s", bits); CHECK(!locked, "bleibt gesperrt"); return errors; }
""")  # v1.03

    def test_day_and_night_after_pause(self):  # v1.03
        """Issue 535, 6.9: nach einer langen Pause geht es im normalen Tempo weiter"""
        body = cut(text(INO), "    static uint32_t Last_Time_Update = 0;", "       if (DayState == SunSet)") + "       steps++;\n       }\n}\n"  # v1.03
        self.run_cpp(STUBS + r"""
static uint32_t period = 100; static int steps = 0;
#define DayAndNightTimer_Period period
static void update() {
""" + body + r"""
static int run(uint32_t ms, uint32_t loop) { steps = 0; for (uint32_t end = now + ms; now != end; now += loop) update(); return steps; }
int main()
{
  run(1000, 5);
  int n = run(10000, 5); CHECK(n >= 99 && n <= 101, "normal: %d", n);
  now += 60000; n = run(10000, 5); CHECK(n >= 99 && n <= 102, "nach der Pause: %d", n);
  now += 500; n = run(10000, 5); CHECK(n >= 104 && n <= 106, "kurze Verzögerung: %d", n);
  now = 0xFFFFFFFFu - 4999; update(); n = run(10000, 5); CHECK(n >= 99 && n <= 102, "Überlauf: %d", n);
  period = 30000; run(60000, 5); now += 600000; n = run(300000, 5); CHECK(n >= 10 && n <= 11, "lange Periode: %d", n);
  return errors;
}
""")  # v1.03

    def test_esp32_keepalive(self):  # v1.03
        """Issue 535, 6.3: der ESP32 prüft eine stille Verbindung nach 15 s und trennt nach etwa 30 s, bevor die Kennung geschickt wird"""  # v1.03
        source = text(os.path.join("LEDs_AutoProg", "ESP32DeviceConnection.h"))  # v1.03
        body = cut(source, "void MllDeviceKeepAlive(int fd)", "void MllDevicePoll()")  # v1.03
        self.run_cpp(STUBS + r"""
enum { SOL_SOCKET = 1, IPPROTO_TCP, SO_KEEPALIVE, TCP_KEEPIDLE, TCP_KEEPINTVL, TCP_KEEPCNT };
static int value[8], calls = 0;
static int setsockopt(int fd, int level, int name, const void *v, size_t size) { CHECK(fd == 3 && size == sizeof(int) && level == (name == SO_KEEPALIVE ? SOL_SOCKET : IPPROTO_TCP), "Option %d", name); value[name] = *(const int*)v; return calls++, 0; }
""" + body + r"""
int main() { MllDeviceKeepAlive(-1); CHECK(!calls, "ohne Verbindung"); MllDeviceKeepAlive(3);
  CHECK(value[SO_KEEPALIVE] == 1 && value[TCP_KEEPIDLE] + value[TCP_KEEPINTVL] * value[TCP_KEEPCNT] == 30, "Zeiten"); return errors; }
""")  # v1.03
        poll = source[source.index("void MllDevicePoll()"):]  # v1.03
        self.assertLess(poll.index("mllDeviceServer.available()"), poll.index("MllDeviceKeepAlive(mllDeviceClient.fd())"))  # v1.03
        self.assertLess(poll.index("MllDeviceKeepAlive(mllDeviceClient.fd())"), poll.index("mllDeviceNonce);"))  # v1.03


class NanoStoreHint(unittest.TestCase):
    """Issue 443"""
    def test_hint_only_for_nano_with_storing(self):
        import proggen.M06_Write_Header as M06
        from proggen import M02_Public as M02
        shown = []
        with mock.patch.object(M06.P01, "MsgBox", lambda text, *a: shown.append(text)), mock.patch.object(M06.P01, "ActiveSheet", mock.Mock(Name="DCC")), \
                mock.patch.object(M06.M09, "Get_Language_Str", lambda t: t), mock.patch.object(M06, "Store_Wide_Rows", [4, 9]), mock.patch.object(M06, "_Store_Warned", set()), \
                mock.patch.object(M06, "ConfigTxt", ""), mock.patch.object(M06.M02a, "Get_BoardTyp") as board, mock.patch.object(M06.M06SW, "Store_Status_Enabled", False):
            board.return_value = "AM328"
            M06._Warn_Nano_Store()
            self.assertEqual(shown, [])
            M06.M06SW.Store_Status_Enabled = True
            for other in (M02.HT_ESP32, M02.HT_PICO):
                board.return_value = other
                M06._Warn_Nano_Store()
            self.assertEqual(shown, [])
            board.return_value = "AM328"
            M06._Warn_Nano_Store()
            M06._Warn_Nano_Store()
        self.assertEqual(len(shown), 1)
        self.assertIn("4, 9", shown[0])


if __name__ == "__main__":
    unittest.main()
