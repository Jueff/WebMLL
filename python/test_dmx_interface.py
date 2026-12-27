# Datei-Version: 1.00 (2026-12-27) - test_dmx_interface.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dmx_interface.py
# Path:           test_dmx_interface.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Issue 326: DMX am ESP32 (UART-Einrichtung, Sendepuffer, nächstes Telegramm erst nach dem vorigen)
# ----------------------------------------------------------------------------------------------
"""Übersetzt die echte DMXInterface.cpp mit einer nachgebildeten UART (Core 1.0.4 und 2.x) und lässt sie laufen.
Die Nachbildung rechnet die Sendedauer aus Baudrate und Bits je Byte. Ohne C++-Übersetzer werden die Tests übersprungen."""
import os
import subprocess
import unittest

import simulator_linux.compiler_install as CI

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "libraries", "MobaLedLib", "src")
CXX = CI.find_compiler()

ARDUINO_H = r"""#pragma once
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stddef.h>
#ifdef CORE_MAJOR
#define ESP_ARDUINO_VERSION_MAJOR CORE_MAJOR
#endif
#define SERIAL_8N2 0x800003c
#define log_e(...) (printf("log_e\n"))
extern unsigned long long now_us;
inline unsigned long millis() { return (unsigned long)(now_us / 1000); }
inline unsigned long micros() { return (unsigned long)now_us; }
inline void delayMicroseconds(unsigned int us) { now_us += us; }
struct HardwareSerial
{
  size_t txSize = 0;
  bool begun = false;
  size_t setTxBufferSize(size_t size);
  void begin(unsigned long baud, uint32_t config, int8_t rxPin, int8_t txPin);
};
extern HardwareSerial Serial1;
"""

UART_H = r"""#pragma once
#include <stdint.h>
#include <stddef.h>
typedef int esp_err_t;
#define ESP_OK 0
#define ESP_FAIL -1
#define UART_FIFO_LEN 128
#define UART_NUM_1 1
typedef enum { UART_DATA_8_BITS = 3 } uart_word_length_t;
typedef enum { UART_PARITY_DISABLE = 0, UART_PARITY_EVEN = 2 } uart_parity_t;
typedef enum { UART_STOP_BITS_2 = 3 } uart_stop_bits_t;
typedef enum { UART_HW_FLOWCTRL_DISABLE = 0 } uart_hw_flowcontrol_t;
typedef struct
{
  int baud_rate;
  uart_word_length_t data_bits;
  uart_parity_t parity;
  uart_stop_bits_t stop_bits;
  uart_hw_flowcontrol_t flow_ctrl;
  uint8_t rx_flow_ctrl_thresh;
  bool use_ref_tick;
} uart_config_t;
esp_err_t uart_param_config(int num, const uart_config_t* config);
esp_err_t uart_driver_install(int num, int rxSize, int txSize, int queueSize, void* queue, int flags);
esp_err_t uart_set_baudrate(int num, uint32_t baud);
esp_err_t uart_set_parity(int num, uart_parity_t parity);
int uart_write_bytes(int num, const char* data, size_t len);
esp_err_t uart_wait_tx_done(int num, unsigned long ticks);
"""

MAIN_CPP = r"""#include <stdlib.h>
#include <new>
#include "DMXInterface.h"

unsigned long long now_us = 100000;
HardwareSerial Serial1;

static bool installed = false, failInstall = false;
static size_t txBuffer = 0;
static unsigned long long busyUntil = 0;
static uint32_t baud = 115200;
static uart_parity_t parity = UART_PARITY_DISABLE;
static int paramParity = -1, paramBool = -1, paramCalls = 0;
static int frames = 0, overlaps = 0;
static unsigned long long blockedUs = 0, firstFrame = 0, lastFrame = 0;

size_t HardwareSerial::setTxBufferSize(size_t size) { if (begun) return 0; txSize = size; return size; }

void HardwareSerial::begin(unsigned long b, uint32_t, int8_t, int8_t)
{
  begun = true;
  baud = b;
#if defined(CORE_MAJOR) && CORE_MAJOR >= 2
  installed = !failInstall;   // wie Core 2.x: Treiber neu, mit dem Puffer aus setTxBufferSize (sonst ohne)
  txBuffer = txSize;
#endif
}

esp_err_t uart_param_config(int, const uart_config_t* c)
{
  paramCalls++;
  paramParity = c->parity;
  paramBool = c->use_ref_tick;
  return ESP_OK;
}

esp_err_t uart_driver_install(int, int, int size, int, void*, int)
{
  if (failInstall) return ESP_FAIL;
  installed = true;
  txBuffer = size;
  return ESP_OK;
}

static void must_be_idle() { if (now_us < busyUntil) overlaps++; }

esp_err_t uart_set_baudrate(int, uint32_t b)
{
  if (b < 250000) must_be_idle();   // Beginn des Break: das vorige Telegramm muss draußen sein
  baud = b;
  return ESP_OK;
}

esp_err_t uart_set_parity(int, uart_parity_t p) { parity = p; return ESP_OK; }

int uart_write_bytes(int, const char*, size_t len)
{
  if (!installed) return -1;
  unsigned long long bitsPerByte = 11 + (parity == UART_PARITY_EVEN ? 1 : 0);
  unsigned long long byteUs = bitsPerByte * 1000000ULL / baud;
  if (busyUntil < now_us) busyUntil = now_us;
  busyUntil += byteUs * len;
  // Ohne Sendepuffer wartet uart_write_bytes, bis der Rest in den FIFO passt
  unsigned long long room = byteUs * (UART_FIFO_LEN + txBuffer);
  if (busyUntil - now_us > room) { blockedUs += busyUntil - now_us - room; now_us = busyUntil - room; }
  if (len > 1) { if (!frames) firstFrame = now_us; lastFrame = now_us; frames++; }
  return (int)len;
}

esp_err_t uart_wait_tx_done(int, unsigned long) { return installed && now_us >= busyUntil ? ESP_OK : ESP_FAIL; }

int main(int argc, char** argv)
{
  int channels = atoi(argv[1]);
  failInstall = argc > 2;
  static uint8_t data[600];
  static uint8_t memory[sizeof(DMXInterface)];
  memset(memory, 0xA5, sizeof(memory));
  DMXInterface* dmx = new (memory) DMXInterface;
  dmx->setup(17, data, channels);
  unsigned long long start = now_us;
  while (now_us - start < 2000000) { dmx->loop(); now_us += 100; }
  printf("installed=%d\ntxBuffer=%d\nparamCalls=%d\nparamParity=%d\nparamBool=%d\n", installed, (int)txBuffer, paramCalls, paramParity, paramBool);
  printf("frames=%d\noverlaps=%d\nblockedUs=%llu\n", frames, overlaps, blockedUs);
  printf("periodUs=%llu\n", frames > 1 ? (lastFrame - firstFrame) / (frames - 1) : 0);
  return 0;
}
"""


@unittest.skipUnless(CXX, "kein C++-Übersetzer")
class DMXInterfaceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless import headless_tempdir
        cls.tmp = headless_tempdir.new_folder("test_dmx_")
        os.mkdir(os.path.join(cls.tmp, "driver"))
        for name, text in (("Arduino.h", ARDUINO_H), ("pins_arduino.h", ""), ("driver/uart.h", UART_H), ("main.cpp", MAIN_CPP)):
            with open(os.path.join(cls.tmp, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        cls.programs = {}
        env = dict(os.environ, PATH=os.path.dirname(os.path.abspath(CXX)) + os.pathsep + os.environ.get("PATH", ""))
        for core in (1, 2, 3):
            exe = os.path.join(cls.tmp, "dmx%d.exe" % core)
            defines = ["-DESP32"] + ([] if core == 1 else ["-DCORE_MAJOR=%d" % core])  # 1.0.4 kennt ESP_ARDUINO_VERSION_MAJOR nicht
            run = subprocess.run([CXX, "-std=c++11", "-static"] + defines + ["-I", cls.tmp, "-I", SOURCE,
                                  os.path.join(cls.tmp, "main.cpp"), os.path.join(SOURCE, "DMXInterface.cpp"), "-o", exe],
                                 capture_output=True, text=True, env=env)
            if run.returncode:
                raise AssertionError(run.stderr)
            cls.programs[core] = exe

    def run_dmx(self, core, channels, fail=False):
        args = [self.programs[core], str(channels)] + (["fail"] if fail else [])
        out = subprocess.run(args, capture_output=True, text=True, timeout=60, check=True).stdout
        self.log = out.count("log_e")
        return {k: int(v) for k, v in (line.split("=") for line in out.split() if "=" in line)}

    def test_no_frame_starts_while_the_previous_one_is_sent(self):
        for core in (1, 2, 3):
            for channels in (30, 400, 450, 512):
                with self.subTest(core=core, channels=channels):
                    result = self.run_dmx(core, channels)
                    self.assertGreater(result["frames"], 50)
                    self.assertEqual(result["overlaps"], 0)

    def test_sending_does_not_block(self):
        for core in (1, 2, 3):
            with self.subTest(core=core):
                result = self.run_dmx(core, 512)
                self.assertEqual(result["txBuffer"], 128 + 512)
                self.assertEqual(result["blockedUs"], 0)

    def test_frame_rate(self):
        for core in (1, 2):
            with self.subTest(core=core):
                self.assertLess(abs(self.run_dmx(core, 30)["periodUs"] - 20000), 200)   # 50 je Sekunde wie bisher
                period = self.run_dmx(core, 512)["periodUs"]                            # rund 43 je Sekunde
                self.assertTrue(22600 < period < 23500, period)

    def test_channels_are_limited_to_512(self):
        for core in (1, 2):
            with self.subTest(core=core):
                self.assertEqual(self.run_dmx(core, 600)["txBuffer"], 128 + 512)

    def test_old_core_sets_all_uart_fields(self):
        result = self.run_dmx(1, 100)
        self.assertEqual((result["paramCalls"], result["paramParity"], result["paramBool"]), (1, 0, 0))
        self.assertEqual(self.run_dmx(2, 100)["paramCalls"], 0)   # ab Core 2.x richtet nur Serial1.begin() ein

    def test_failed_driver_installation_sends_nothing(self):
        for core in (1, 2):
            with self.subTest(core=core):
                self.assertEqual(self.run_dmx(core, 100, fail=True)["frames"], 0)
        self.run_dmx(1, 100, fail=True)
        self.assertEqual(self.log, 1)


if __name__ == "__main__":
    unittest.main()
