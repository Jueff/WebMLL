# Datei-Version: 1.02 (2026-12-21) - test_esp32_build_fix.py
# ----------------------------------------------------------------------------------------------
# Name:           test_esp32_build_fix.py
# Path:           test_esp32_build_fix.py
# Version:        1.02
# Last Update:    2026-12-21
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-21  Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp: die Ordner werden beim Beenden und beim nächsten Start gelöscht (Zeilen mit # v1.02)
#   1.01  2026-12-18  6.44: MllReplyLine ruft flush() nur fuer Serial (WiFiClient::flush verwirft empfangene Daten): Test mit zweitem Stream. Zeilen mit '# v1.01'
#   1.00  2026-12-18  Neu (6.43): MllReplyLine auch ohne MLL_DYNAMIC_CONFIG/MLL_IDENTIFY (minimale ESP32-Firmware), Kopfdatei neu nach Typwechsel
#                     in der Geraeteauswahl (M08 Board_Changed_Restart), Erkennung des beschaedigten ESP32-Pakets (M08 Broken_ESP32_Framework, Build_Watch)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_esp32_build_fix.py

Die M08-Funktionen werden per ast mit einer Ersatz-Umgebung ausgefuehrt (kein Import von M08, keine Arbeitsmappe).
Ist g++ vorhanden, wird MLLAdminCommunication.h ohne MLL_DYNAMIC_CONFIG und MLL_IDENTIFY uebersetzt (mit einer Ersatz-Klasse Stream).
Nicht geprueft: Build mit PlatformIO, Hochladen, echte Hardware."""
import ast
import os
import re
import shutil
import subprocess
import tempfile
from headless import headless_tempdir  # v1.02
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
SKETCH = os.path.join(ROOT, "LEDs_AutoProg")
M08_FILE = os.path.join(ROOT, "proggen", "M08_ARDUINO.py")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def m08_env(names, env):
    """Die genannten Funktionen und Klassen aus M08 in env ausfuehren."""
    tree = ast.parse(read(M08_FILE))
    body = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    exec(compile(ast.Module(body=body, type_ignores=[]), M08_FILE, "exec"), env)
    return env


class Firmware(unittest.TestCase):
    def test_reply_line_before_guard(self):
        h = read(os.path.join(SKETCH, "MLLAdminCommunication.h"))
        guard = h.index("#if defined(MLL_DYNAMIC_CONFIG) || defined(MLL_IDENTIFY)  // v1.03")
        self.assertLess(h.index("static void MllReplyLine"), guard)
        self.assertLess(h.index("#define MLL_CFG_LINE_MAX"), guard)
        self.assertGreater(h.index("static void MllCommunicationError"), guard)

    def test_flush_only_serial(self):  # v1.01
        h = read(os.path.join(SKETCH, "MLLAdminCommunication.h"))  # v1.01
        body = h[h.index("static void MllReplyLine"):h.index("// #if defined(MLL_DYNAMIC_CONFIG)")]  # v1.01
        self.assertIn("if (&port == &Serial) port.flush();", body)  # v1.01
        self.assertNotIn("\n  port.flush();", body)  # v1.01

    def test_wifi_headers_include_admin(self):
        for name in ("ESP32WifiUsb.h", "ESP32DeviceConnection.h"):
            self.assertIn('#include "MLLAdminCommunication.h"', read(os.path.join(SKETCH, name)), name)

    @unittest.skipUnless(shutil.which("g++"), "g++ fehlt")
    def test_compile_without_identify(self):
#        folder = tempfile.mkdtemp(prefix="mll_reply_")  # v1.02 (entfallen)
        folder = headless_tempdir.new_folder("mll_reply_")  # v1.02
        src = os.path.join(folder, "t.cpp")
        with open(src, "w", encoding="utf-8") as handle:
            handle.write('#include <cstdio>\n#include <cstdint>\n#include <cstddef>\n'
                         # 'struct Stream { size_t write(const uint8_t*b,size_t n){return fwrite(b,1,n,stdout);} void flush(){} };\n'  # v1.01 (entfallen)
                         'struct Stream { int flushes = 0; size_t write(const uint8_t*b,size_t n){return fwrite(b,1,n,stdout);} void flush(){ flushes++; } };\n'  # v1.01
                         'Stream Serial;\nStream Client;\n#include "MLLAdminCommunication.h"\n#include "MLLAdminCommunication.h"\n'  # v1.01
                         # 'int main(){ MllReplyLine(Serial, "!MLLWIFI NET %d %s", -50, "ab"); return 0; }\n')  # v1.01 (entfallen)
                         'int main(){ MllReplyLine(Serial, "!MLLWIFI NET %d %s", -50, "ab"); MllReplyLine(Client, "OK");\n'  # v1.01
                         '  return Serial.flushes == 1 && Client.flushes == 0 ? 0 : 3; }\n')  # v1.01: flush nur fuer Serial
        exe = os.path.join(folder, "t")
        subprocess.run(["g++", "-I", SKETCH, src, "-o", exe], check=True, capture_output=True)
        out = subprocess.run([exe], check=True, capture_output=True).stdout
        # self.assertEqual(out, b"!MLLWIFI NET -50 ab\r\n")  # v1.01 (entfallen)
        self.assertEqual(out, b"!MLLWIFI NET -50 ab\r\nOK\r\n")  # v1.01


class BoardChange(unittest.TestCase):
    def env(self, board_now):
        return m08_env({"Board_Changed_Restart"}, {
            "_Board_Restart_Running": False,
            "M25": SimpleNamespace(COMPort_COL=5),
            "M02a": SimpleNamespace(Get_BoardTyp=lambda: board_now),
        })

    def test_changed(self):
        self.assertTrue(self.env("ESP32")["Board_Changed_Restart"]("PICO", 5))

    def test_same_board(self):
        self.assertFalse(self.env("PICO")["Board_Changed_Restart"]("PICO", 5))

    def test_not_for_hex_right_or_files_only(self):
        f = self.env("ESP32")["Board_Changed_Restart"]
        self.assertFalse(f("PICO", 5, False, "x.hex"))
        self.assertFalse(f("PICO", 6))
        self.assertFalse(f("PICO", 5, True))

    def test_no_loop(self):
        env = self.env("ESP32")
        env["_Board_Restart_Running"] = True
        self.assertFalse(env["Board_Changed_Restart"]("PICO", 5))


class BrokenFramework(unittest.TestCase):
    LINE = ("C:/Users/x/.platformio/packages/framework-arduinoespressif32/cores/esp32/esp32-hal-misc.c:253: "
            "undefined reference to `esp_bt_controller_mem_release'")

    def env(self):
        return m08_env({"Output_Lines", "_As_Lines", "Broken_ESP32_Framework", "Build_Watch"},
                       {"_ANSI_RE": re.compile(r'\x1b\[[0-9;?]*[ -/]*[@-~]')})

    def test_detect(self):
        f = self.env()["Broken_ESP32_Framework"]
        self.assertTrue(f("Linking\n" + self.LINE + "\ncollect2.exe: error"))
        self.assertTrue(f([(self.LINE, "Error")]))
        self.assertFalse(f("LEDs_AutoProg.ino:12: undefined reference to `Foo'"))
        self.assertFalse(f(""))

    def test_watch_passes_through(self):
        seen = []
        w = self.env()["Build_Watch"](lambda text, **kw: seen.append((text, kw)))
        w("Compiling x.o")
        self.assertFalse(w.broken)
        w(self.LINE, highlight="Error")
        self.assertTrue(w.broken)
        self.assertEqual(seen, [("Compiling x.o", {}), (self.LINE, {"highlight": "Error"})])


if __name__ == "__main__":
    unittest.main(verbosity=2)
