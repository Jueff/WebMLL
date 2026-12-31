# Datei-Version: 1.01 (2026-12-31) - test_millis_ueberlauf.py
# ----------------------------------------------------------------------------------------------
# Name:           test_millis_ueberlauf.py
# Path:           test_millis_ueberlauf.py
# Version:        1.01
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Zeitvergleiche über den Überlauf von millis() nach 49,7 Tagen (Issue 373)
#   1.01  2026-12-31  Empfang der '~'-Zeile ohne Warten (MLLAdminCommunication.h 1.10, Issue 535). Zeilen mit '# v1.01'
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echten Abschnitte der Firmware mit einem vorgebbaren millis() und lässt die Zeit über 0xFFFFFFFF laufen.
Ohne C++-Übersetzer werden die Tests übersprungen.
Nicht geprüft: die Übersetzung für Nano, ESP32 und Pico und der Lauf auf der Hardware."""
import os
import re
import subprocess
import tempfile
import unittest

import simulator_linux.compiler_install as CI
import simulator_linux.sim_ext_gen as SEG

HERE = os.path.dirname(os.path.abspath(__file__))
AUTOPROG = os.path.join(HERE, "LEDs_AutoProg")
LIB = os.path.join(HERE, "libraries", "MobaLedLib")
DCC_INO = os.path.join(LIB, "examples", "23_A.DCC_Interface", "23_A.DCC_Interface.ino")
SV_MAIN = os.path.join(HERE, "sicherungsverteiler", "firmware", "src", "main.cpp")
CXX = CI.find_compiler()

# millis() ist auf allen Boards 32 Bit breit. now ist hier 64 Bit, damit die Schleifen über den Überlauf zählen können.
PRELUDE = """#include <stdint.h>
#include <stdio.h>
#include <string.h>
static uint64_t now = 0;
static uint32_t millis() { return (uint32_t)now; }
static const uint64_t WRAP = 0x100000000ULL;
static int errors = 0;
#define CHECK(c) do { if (!(c)) { if (errors < 5) printf("Zeile %d, millis=%lu: %s\\n", __LINE__, (unsigned long)millis(), #c); errors++; } } while (0)
"""


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read().replace("\r\n", "\n")


def block(path, pattern):
    found = re.search(pattern, read(path), re.M | re.S)
    assert found, pattern + " nicht gefunden in " + path
    return found.group(0)


def run(source):
    with tempfile.TemporaryDirectory(prefix="test_millis_") as tmp:
        src, exe = os.path.join(tmp, "test.cpp"), os.path.join(tmp, "test.exe")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(PRELUDE + source)
        env = dict(os.environ, PATH=os.path.dirname(CXX) + os.pathsep + os.environ.get("PATH", ""))
        proc = subprocess.run([CXX, "-O2", src, "-o", exe], capture_output=True, text=True, errors="replace", env=env)
        assert proc.returncode == 0, proc.stderr
        return subprocess.run([exe], capture_output=True, text=True, errors="replace", env=env, timeout=120)


SOUND = """
#include <stddef.h>
struct FakeSerial { int packets = 0; void write(const uint8_t*, size_t) { packets++; } };
#define SOFTWARE_SERIAL_TYPE FakeSerial
#define DEBUG_OFF 1
enum { SOUND_CHANNEL_CMD_INCREASE_VOLUME, SOUND_CHANNEL_CMD_DECREASE_VOLUME, SOUND_CHANNEL_CMD_PAUSE,
       SOUND_CHANNEL_CMD_CONTINUE, SOUND_CHANNEL_CMD_PLAY_TRACK = 8, SOUND_CHANNEL_CMD_SET_VOLUME,
       SOUND_CHANNEL_CMD_LOOP_MODE, SOUND_CHANNEL_CMD_PLAY_ADVERT };
enum { LOOP_ALL, LOOP_RND, LOOP_OFF, LOOP_ONE };
%(headers)s
template <class Player> void test(uint32_t pause)
{
  FakeSerial serial;
  Player player(0, &serial);
  const uint8_t args[2] = { 1, 0 };
  now = 0;
  CHECK(player.available());                                  // noch nichts gesendet
  const uint64_t starts[] = { 1000, WRAP - pause - 1, WRAP - 5, WRAP + 1000 };
  for (uint64_t start : starts)
    {
    now = start;
    player.process(SOUND_CHANNEL_CMD_PLAY_TRACK, args);
    CHECK(!player.available());
    now = start + pause - 1; CHECK(!player.available());
    now = start + pause;     CHECK(player.available());
    now = start + 2000;      CHECK(player.available());
    }
  now = WRAP - 50;
  player.process(SOUND_CHANNEL_CMD_PLAY_TRACK, args);
  const uint64_t later[] = { WRAP + 1000, WRAP + 0x40000000ULL, WRAP + 0x90000000ULL };   // auch nach mehr als 24,8 Tagen
  for (uint64_t t : later) { now = t; CHECK(player.available()); }
}
int main()
{
  test<JQ6500SoundPlayer>(DELAY_AFTER_JQ6500_PACKET);
  test<MP3TF16PSoundPlayer>(DELAY_AFTER_MP3TF16P_PACKET);
  return errors != 0;
}
"""

# Die Funktion wird jede %(step)d ms aufgerufen, bis 100 Takte nach dem Überlauf. Jeder Takt muss genau eine Periode dauern.
DAYNIGHT = """
%(code)s
int main()
{
  int last = -1;
  uint64_t lastTick = 0;
  uint32_t ticks = 0;
  for (now = 0; now < WRAP + 100 * PERIOD; now += %(step)d)
    {
    %(call)s;
    const int state = Darkness * 4 + DayState;   // jeder Takt ändert Darkness oder DayState
    if (last < 0) last = state;
    if (state != last)
      {
      if (ticks) CHECK(now - lastTick == PERIOD);
      last = state; lastTick = now; ticks++;
      }
    }
  CHECK(lastTick > WRAP + 90 * PERIOD);
  CHECK(ticks > WRAP / PERIOD);
  return errors != 0;
}
"""

DAY_GLOBALS = """
#define PERIOD 1875
#define DayAndNightTimer_Period 1875.0
#define NO_SERIAL_OPTPUT
enum { INP_OFF, INP_ON };
enum DayState_E { SunRise, SunSet, Unknown };
static uint8_t Darkness = 0;
static DayState_E DayState = Unknown;
"""

ADMIN = """
#define MLL_CFG_LINE_MAX 64
#define F(x) x
static void delay(unsigned ms) { now += ms; }
struct MllAdminLine { char Line[MLL_CFG_LINE_MAX]; uint16_t n; bool Active; bool Over; uint32_t LastChar; };
struct Stream
{
  const char* data; size_t pos = 0; uint64_t next = 0; unsigned gap;
  Stream(const char* d, unsigned g) : data(d), gap(g) {}
  int available() { return data[pos] && now >= next; }
  void feed(const char* d) { data = d; pos = 0; next = now; }
  char read() { next = now + gap; return data[pos++]; }
};
static int failed = 0, infos = 0;
static void MllCommunicationError(Stream&, const char*) { failed++; }
static void MllCfgProcessLine(Stream&, char*) {}
static void MllIdentProcessLine(Stream&, char*) {}
static void MllInfoReply(Stream&) { infos++; }
%(function)s
static char other[64];                              // Zeichen, die zu keiner '~'-Zeile gehören
static int others = 0;
static MllAdminLine rx, rx2;
// Ein Durchlauf der LED Schleife. Der Empfang darf die Zeit nicht weiterstellen (nicht warten).
static void loopOnce(Stream& port, MllAdminLine& line)
{
  const uint64_t before = now;
  char c;
  if (MllAdminRead(port, line, c) && others < 63) other[others++] = c;
  CHECK(now == before);
}
static void run(Stream& port, MllAdminLine& line, unsigned ms) { for (unsigned t = 0; t < ms; t++) { loopOnce(port, line); now++; } }
int main()
{
  const uint64_t starts[] = { 5000, WRAP - 1500, WRAP - 999, WRAP - 20, WRAP - 1 };
  int n = 0;
  for (uint64_t start : starts)
    {
    now = start;
    Stream port("~MLLINFO\\r\\n", 10);           // Zeichen alle 10 ms
    run(port, rx, 200);
    n++;
    CHECK(infos == n);
    CHECK(failed == 0);
    }
  now = WRAP - 500;                               // ein einzelnes '~': Abbruch 1 s nach dem letzten Zeichen
  Stream port("~", 0);
  run(port, rx, 1000);
  CHECK(failed == 0);
  run(port, rx, 1);
  CHECK(failed == 1);
  port.feed("@ 1\\n");                            // danach sind normale Befehle nicht verschluckt
  run(port, rx, 20);
  CHECK(strcmp(other, "@ 1\\n") == 0);
  others = 0;
  memset(other, 0, sizeof(other));
  port.feed("~MLLIN");                            // zwei Verbindungen mischen ihre Zeichen nicht
  Stream net("~MLLINFO\\n$x", 0);
  run(port, rx, 2);
  run(net, rx2, 20);
  port.feed("FO\\n#");                            // nach der Zeile folgt ein anderes Zeichen
  run(port, rx, 20);
  CHECK(infos == n + 2);
  CHECK(failed == 1);
  CHECK(strcmp(other, "$x#") == 0);
  static char big[200];                           // überlange Zeile
  memset(big, 'x', sizeof(big) - 2);
  big[0] = '~'; big[sizeof(big) - 2] = '\\n';
  port.feed(big);
  run(port, rx, 400);
  CHECK(failed == 2);
  CHECK(!rx.Active);
  return errors != 0;
}
"""

# Die LED muss vor und nach dem Überlauf im Takt der Tabelle blinken (1500 ms an, 1500 ms aus).
BLINK = """
#define __AVR__ 1
static uint64_t lastWrite = 0;
static uint32_t writes = 0;
static void digitalWrite(int, int)
{
  if (writes > 2) CHECK(now - lastWrite == 1500);
  lastWrite = now; writes++;
}
%(code)s
int main()
{
  for (now = 0; now < WRAP + 60000; now += 50) { %(call)s; }
  CHECK(lastWrite > WRAP + 55000);
  return errors != 0;
}
"""


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestUeberlauf(unittest.TestCase):
    def check(self, source):
        result = run(source)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_sound_module(self):
        headers = []
        for name in ("SoundPlayer.h", "JQ6500SoundPlayer.h", "MP3TF16PSoundPlayer.h"):
            headers.append(read(os.path.join(AUTOPROG, name)).replace("#pragma once\n", ""))
        self.check(SOUND % {"headers": "\n".join(headers)})

    def test_tag_nacht_zeitgeber(self):
        function = block(os.path.join(AUTOPROG, "LEDs_AutoProg.ino"),
                         r"^  void Update_DayAndNightTimer\(\)\n.*?^  \}\n")
        self.check(DAYNIGHT % {"code": DAY_GLOBALS + function, "step": 125, "call": "Update_DayAndNightTimer()"})

    def test_tag_nacht_zeitgeber_simulator(self):
        code = DAY_GLOBALS + "struct MobaLedLib_C {};\nstatic MobaLedLib_C mll;\n" + SEG.DAYNIGHT_ON
        self.check(DAYNIGHT % {"code": code, "step": 125, "call": "SimDayAndNightUpdate(mll)"})

    def test_empfang_admin_zeile(self):
        function = block(os.path.join(AUTOPROG, "MLLAdminCommunication.h"), r"^bool MllAdminReceive\(.*?^\}\n")
        function += block(os.path.join(AUTOPROG, "MLLAdminCommunication.h"), r"^static bool MllAdminRead\(.*?^\}[^\n]*\n")  # v1.01
        function = re.sub(r"#if defined\(ARDUINO_RASPBERRY_PI_PICO\).*?#endif[^\n]*\n", "", function, flags=re.S)
        self.check(ADMIN % {"function": function})

    def test_status_led_commbus(self):
        text = read(os.path.join(LIB, "src", "CommInterface.cpp"))
        start = text.index("static uint8_t       Error")
        variables = text[start:text.index("#ifndef __AVR__", text.index("static uint8_t  FlashState"))]
        function = block(os.path.join(LIB, "src", "CommInterface.cpp"), r"^void CommInterface::processErrorLed\(\)\n.*?^\}\n")
        code = ("struct CommInterface { static void processErrorLed(); };\n" + variables +
                function.replace("if (StatusLedPin<0) return;", "LastSignalTime = millis() ? millis() : 1;"))
        self.check(BLINK % {"code": code, "call": "CommInterface::processErrorLed()"})

    def test_status_led_dcc_sketch(self):
        function = block(DCC_INO, r"^void Process_Status_and_Error_LED\(\).*?^     FlashState\+\+;\n     \}\n\}?")
        if not function.endswith("}\n}"):
            function += "\n}\n" if function.endswith("     }\n") else "\n"
        variables = "\n".join(re.findall(r"^(?:uint16_t \w+_Flash_Table\[\][^\n]*|uint\w+ +(?:NextStatusFlash|StatusFlash\w+|FlashState) *=[^\n]*)$",
                                         read(DCC_INO), re.M))
        code = ("#define STATUSLED_PIN 13\n#define STATUSLED_MOD\n#define USE_SPI_SLAVE 0\n"
                "static uint8_t Error = 0, LED_Arduino_signal_detected = 0, SPI_is_Active = 1;\n"
                "static bool DCCMsgTimeout = false, Use_RS232 = true;\nstatic uint32_t LastSyncTime = 0;\n" +
                variables + "\n" + function)
        self.check(BLINK % {"code": code, "call": "LastSyncTime = millis() ? millis() : 1; Process_Status_and_Error_LED()"})

    def test_dcc_serielle_schnittstelle_abschalten(self):
        condition = block(DCC_INO, r"^  if \(DisableSerial != SERIAL_DISABLED && [^\n]*$")
        self.check("""
#define SERIAL_DISABLED 0
static uint32_t DisableSerial;
static bool due() {
%s
    return true;
  return false;
}
int main()
{
  const uint64_t starts[] = { 5000, WRAP - 2000, WRAP - 500, WRAP - 1, WRAP + 10 };
  for (uint64_t start : starts)
    {
    now = start; DisableSerial = millis() + 1000;
    now = start + 1;    CHECK(!due());
    now = start + 999;  CHECK(!due());
    now = start + 1001; CHECK(due());
    }
  return errors != 0;
}
""" % condition)

    def test_sicherungsverteiler_farbleiste(self):
        declaration = block(SV_MAIN, r"^unsigned long \w+LogoUpdate = 0;")
        part = block(SV_MAIN, r"^  if \(screenOn && [^\n]*LogoUpdate[^\n]*\n  \{.*?^  \}\n")
        self.check("""
static bool screenOn = true;
static uint64_t lastDraw = 0;
static uint32_t draws = 0;
struct Logo { void draw() { if (draws > 1) CHECK(now - lastDraw == 50); lastDraw = now; draws++; } };
static Logo mllLogo;
%s
int main()
{
  for (now = 0; now < WRAP + 10000; now += 10) {
%s  }
  CHECK(lastDraw > WRAP + 9000);
  return errors != 0;
}
""" % (declaration, part))

    def test_testausgaben(self):
        check = block(os.path.join(LIB, "src", "Check_UpdateTime.h"), r"^void Check_UpdateTime\(\)\n.*?^\}\n")
        ldr = block(os.path.join(AUTOPROG, "LEDs_AutoProg.ino"), r"^  void Debug_Print_LDR_Values\(\)\n.*?^  \}\n")
        self.check("""
#define F(x) x
static uint64_t lastLine[2] = { 0, 0 };
static uint32_t lines[2] = { 0, 0 };
static int source = 0;
static void line(uint64_t every) { if (lines[source] > 1) CHECK(now - lastLine[source] == every); lastLine[source] = now; lines[source]++; }
struct { void print(const char*) {} void print(unsigned) {} void println(const char*) { line(source ? 1000 : 5000); } } Serial;
enum DayState_E { SunRise, SunSet, Unknown };
static DayState_E DayState = Unknown;
static uint8_t Darkness = 0;
static struct { bool SwitchMode; } AD_Flags;
static int Get_Act_Darkness() { return 0; }
%s
%s
int main()
{
  for (now = 0; now < WRAP + 60000; now += 50) { source = 0; Check_UpdateTime(); source = 1; Debug_Print_LDR_Values(); }
  CHECK(lastLine[0] > WRAP + 50000);
  CHECK(lastLine[1] > WRAP + 50000);
  return errors != 0;
}
""" % (check, ldr))


if __name__ == "__main__":
    unittest.main()
