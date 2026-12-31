# Datei-Version: 1.01 (2026-12-29) - test_issues_713.py
# ----------------------------------------------------------------------------------------------
# Name:           test_issues_713.py
# Path:           test_issues_713.py
# Version:        1.01
# Last Update:    2026-12-29
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-29  Die Prüfungen der Linux-Regeln laufen auch unter Windows. Zeilen mit '# v1.01'
#   1.00  2026-12-29  Neu: Issues 330 (Rechte am Anschluss), 479 (gespeichertes WLAN), 487 (Rückmeldungen) und 490 (Partitionstabelle)
# ----------------------------------------------------------------------------------------------
"""Tests zu Version 7.13. Nicht geprüft: echte Hardware."""
import os
import shutil
import struct
import subprocess
import tempfile
import threading
import time
import unittest
from unittest import mock

import serial_transport as ST
from _web import web_serial as WS
from headless import headless_esp32_ota as OTA
from headless import headless_ports as HP

HERE = os.path.dirname(os.path.abspath(__file__))


class Port:
    """Anschluss mit vorgegebenen Bytes, danach kommt nichts mehr"""
    portstr = port = "COM9"
    is_open = True

    def __init__(self, data):
        self.data = bytearray(data)

    @property
    def in_waiting(self):
        return len(self.data)

    def read(self, size=1):
        if not self.data:
            time.sleep(0.01)
        out = bytes(self.data[:size])
        del self.data[:size]
        return out


def feedback(payload):
    raw = bytes([0xD0, len(payload) + 1]) + payload
    chk = 0xFF
    for value in raw:
        chk ^= value
    return raw + bytes([chk])


class FeedbackTests(unittest.TestCase):
    """Issue 487"""

    def received(self, data, wait=0.2):
        out = []
        ctl = WS.SerialMixin()
        ctl.queue, ctl.cfg_lines, ctl.feedback_time, ctl.arduino = mock.Mock(put=out.append), None, 0.05, None
        stop = threading.Event()
        thread = threading.Thread(target=ctl._reader_loop, args=(Port(data), stop))
        thread.start()
        time.sleep(wait)
        stop.set()
        thread.join(3)
        return out

    def test_noise_before_start_message(self):
        for noise in (b"\xF0", b"\xD0", b"\xD0\xD0"):
            self.assertEqual(self.received(noise + b"#?LEDs_AutoProg\r\nzwei\r\n"), ["#?LEDs_AutoProg\r\n", "zwei\r\n"], noise)

    def test_wrong_checksum(self):
        broken = bytearray(feedback(b"\x11\x22"))
        broken[-1] ^= 1
        out = self.received(bytes(broken) + b"Text\r\n")
        self.assertFalse([x for x in out if x.startswith("JSON")])
        self.assertTrue(out[-1].endswith("Text\r\n"), out)

    def test_incomplete(self):
        self.assertFalse([x for x in self.received(feedback(bytes(20))[:9]) if x.startswith("JSON")])

    def test_valid(self):
        for payload in (b"\x11", bytes(range(0, 127)) * 2):
            self.assertEqual(self.received(b"a\n" + feedback(payload) + b"b\n"), ["a\n", 'JSON:{"RMBUS": "' + payload.hex() + '"}', "b\n"])
        self.assertEqual(len(feedback(bytes(range(0, 127)) * 2)), 257)


class RightsTests(unittest.TestCase):
    """Issue 330"""

    def kinds(self, system, *errors):
        with mock.patch.object(ST.os, "name", system):
            return [ST.open_error_kind(e) for e in errors]

    def test_linux(self):
        class SerialError(OSError):
            pass
        denied = SerialError(13, "could not open port /dev/ttyUSB0: [Errno 13] Permission denied: '/dev/ttyUSB0'")
        busy = SerialError(16, "[Errno 16] Device or resource busy")
        locked = SerialError(11, "Could not exclusively lock port /dev/ttyUSB0: [Errno 11] Resource temporarily unavailable")
        self.assertEqual(self.kinds("posix", denied, busy, locked, PermissionError(), OSError("x")), ["rights", "busy", "busy", "rights", "other"])
        # self.assertEqual(ST.open_error_kind(denied, "/dev/gibtesnicht"), "missing")  # v1.01 (entfallen)
        with mock.patch.object(ST.os, "name", "posix"):  # auch unter Windows die Regeln von Linux prüfen  # v1.01
            self.assertEqual(ST.open_error_kind(denied, "/dev/gibtesnicht"), "missing")  # v1.01

    def test_windows(self):
        self.assertEqual(self.kinds("nt", OSError("could not open port 'COM3': PermissionError(13, 'Zugriff verweigert', None, 5)"),
                                    OSError("could not open port 'COM3': FileNotFoundError(2, 'x')"), OSError("x")), ["busy", "missing", "other"])

    def test_ports_of_the_dialog(self):
        import proggen.M07_COM_Port_New as M07New
        self.addCleanup(M07New._Port_Opened, "/dev/null")
        # with mock.patch.object(ST.os, "name", "posix"):  # v1.01 (entfallen)
        with mock.patch.object(ST.os, "name", "posix"), mock.patch.object(ST.os.path, "exists", return_value=True):  # /dev/null gibt es unter Windows nicht  # v1.01
            M07New._Note_Open_Error("/dev/null", PermissionError(13, "Permission denied"))
            self.assertIn("/dev/null", M07New.NO_RIGHTS_PORTS)
            self.assertNotIn("/dev/null", M07New.BLOCKED_PORTS)
            M07New._Note_Open_Error("/dev/null", OSError(16, "busy"))
        self.assertIn("/dev/null", M07New.BLOCKED_PORTS)
        self.assertNotIn("/dev/null", M07New.NO_RIGHTS_PORTS)

    def test_text(self):
        with mock.patch.object(HP.sys, "platform", "linux"), mock.patch.object(ST, "port_group", return_value="uucp"):
            self.assertIn("sudo usermod -aG uucp $USER", HP.rights_text("/dev/ttyUSB0"))


def table(fs=0x290000):
    def entry(kind, sub, start, size):
        return struct.pack("<HBBII16sI", 0x50AA, kind, sub, start, size, b"x", 0)
    out = entry(1, 2, 0x9000, 0x5000) + entry(1, 0, 0xE000, 0x2000) + entry(0, 0x10, 0x10000, 0x140000) + entry(0, 0x11, 0x150000, 0x140000) + entry(1, 0x82, fs, 0x160000)
    return out.ljust(0xC00, b"\xFF")


class PartitionTests(unittest.TestCase):
    """Issue 490"""

    def flash(self, on_chip, bootloader=b"boot", image=b"app"):
        commands = []

        def run(command, report, timeout, *a, **k):
            commands.append(command[command.index("460800") + 1:])
            if "read_flash" in command:
                with open(command[-1], "wb") as f:
                    f.write(on_chip)
            return 0
        with mock.patch.object(OTA, "run_streaming", run), mock.patch.object(OTA, "_esptool_tools", return_value=(OTA.Path("/core"), ["esptool"])), \
                mock.patch("headless.headless_firmware_identity.ensure_target"):
            OTA.flash_usb("COM7", image, table(), lambda text: None, bootloader=bootloader)
        return commands[1:]

    def test_same_table_writes_only_the_app(self):
        (write,) = self.flash(table())
        self.assertEqual([x for x in write if x.startswith("0x")], ["0xe000", "0x10000"])

    def test_other_or_empty_table(self):
        for chip in (b"\xFF" * 0xC00, table()[:96].ljust(0xC00, b"\xFF")):
            erase, write = self.flash(chip)
            self.assertEqual(erase, ["erase_region", "0x290000", "0x160000"])
            self.assertEqual([x for x in write if x.startswith("0x")], ["0x1000", "0x8000", "0xe000", "0x10000"])

    def test_no_bootloader_or_too_large(self):
        with self.assertRaises(ValueError):
            self.flash(b"\xFF" * 0xC00, bootloader=b"")
        with self.assertRaises(ValueError):
            self.flash(table(), image=bytes(0x140001))


class WifiPort:
    """ESP32 am USB-Anschluss: beantwortet INFO (None: ältere Firmware) und SCAN"""

    def __init__(self, saved):
        self.saved, self.sent, self.out = saved, [], []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def reset_input_buffer(self):
        pass

    def write(self, data):
        self.sent.append(data)
        if b"INFO" in data and self.saved:
            self.out.append(b"!MLLWIFI SAVED " + self.saved + b"\r\n")
        if b"SCAN" in data:
            self.out += [b"!MLLWIFI NET -50 " + b"Netz".hex().encode() + b"\r\n", b"!MLLWIFI DONE\r\n"]

    def read_until(self, size=None):
        return self.out.pop(0) if self.out else b""


class SavedWifiTests(unittest.TestCase):
    """Issue 479"""

    def read(self, saved):
        port, clock = WifiPort(saved), [0.0]

        def monotonic():
            clock[0] += 0.05
            return clock[0]
        with mock.patch.object(ST, "open_port", return_value=port), mock.patch.object(ST, "pulse_esp32_reset"), mock.patch("time.monotonic", monotonic):
            return OTA.current_wifi("COM7"), port.sent

    def test_connected(self):
        result, sent = self.read("Mein Netz".encode().hex().encode() + b" 192.0.2.5")
        self.assertEqual(result, ("Mein Netz", "192.0.2.5", []))
        self.assertNotIn(b"!MLLWIFI SCAN\n", sent)

    def test_not_connected_scans(self):
        self.assertEqual(self.read(b"4d4c4c 0.0.0.0")[0], ("MLL", "", [("Netz", -50)]))
        self.assertEqual(self.read(b"- 0.0.0.0")[0], ("", "", [("Netz", -50)]))

    def test_old_firmware_scans(self):
        self.assertEqual(self.read(None)[0], ("", "", [("Netz", -50)]))

    @unittest.skipUnless(shutil.which("g++"), "g++ fehlt")
    def test_firmware_answer(self):
        with tempfile.TemporaryDirectory() as folder:
            def write(name, text):
                with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                    f.write(text)
            shutil.copy(os.path.join(HERE, "LEDs_AutoProg", "ESP32WifiUsb.h"), folder)
            write("MLLAdminCommunication.h", "#pragma once\n#include <cstdarg>\n#include <cstdio>\n#define MllReplyLine(port, ...) (printf(__VA_ARGS__), printf(\"\\n\"))\n")
            write("WiFi.h", "#pragma once\n#include <cstdint>\n#include <cstring>\n#include <cstdlib>\n#include <cstdio>\n#include <string>\n"
                            "struct String : std::string { using std::string::string; String(const std::string &s) : std::string(s) {} };\n"
                            "struct IPAddress { int a, b, c, d; IPAddress(int a, int b, int c, int d) : a(a), b(b), c(c), d(d) {} bool operator!=(const IPAddress &o) const { return a != o.a || d != o.d; }\n"
                            " String toString() const { return std::to_string(a) + \".\" + std::to_string(b) + \".\" + std::to_string(c) + \".\" + std::to_string(d); } };\n"
                            "enum { WL_CONNECTED = 3, WIFI_MODE_STA = 1, WIFI_STA = 1 };\nextern bool Up;\n"
                            "typedef struct { struct { uint8_t ssid[32]; uint8_t password[64]; } sta; } wifi_config_t;\ntypedef int esp_err_t;\ntypedef int wifi_interface_t;\nenum { WIFI_IF_STA, ESP_OK = 0 };\n"
                            "struct { int status() { return Up ? 3 : 6; } IPAddress localIP() { return {192, 0, 2, 5}; } int getMode() { return 1; } void mode(int) {} int scanNetworks(bool, bool) { return 0; }\n"
                            " void disconnect() {} String SSID(int) { return \"x\"; } int RSSI(int) { return 0; } void scanDelete() {} void reconnect() {} void persistent(bool) {} void begin(const char *, const char *) {} } WiFi;\n"
                            "inline unsigned long millis() { return 1; }\ninline void delay(int) {}\n")
            write("t.cpp", '#include "WiFi.h"\nconst char *Name; bool Up;\n#include "ESP32WifiUsb.h"\n'
                           'esp_err_t esp_wifi_get_config(wifi_interface_t, wifi_config_t *c) { if (!Name) return 1; memcpy(c->sta.ssid, Name, strlen(Name)); strcpy((char *)c->sta.password, "geheim"); return ESP_OK; }\n'
                           'static void Ask() { for (const char *p = "!MLLWIFI INFO\\n"; *p; ++p) WifiUsbReceive(*p); }\n'
                           'int main() { Ask(); Name = "Mein \\xc3\\xbc"; Ask(); Up = true; Ask(); Name = "12345678901234567890123456789012"; Ask(); }\n')
            exe = os.path.join(folder, "t")
            subprocess.run(["g++", "-I", folder, os.path.join(folder, "t.cpp"), "-o", exe], check=True, capture_output=True, text=True)
            out = subprocess.run([exe], check=True, capture_output=True, text=True).stdout.split("\n")
        self.assertEqual(out[:4], ["!MLLWIFI SAVED - 0.0.0.0", "!MLLWIFI SAVED 4d65696e20c3bc 0.0.0.0", "!MLLWIFI SAVED 4d65696e20c3bc 192.0.2.5",
                                   "!MLLWIFI SAVED " + b"12345678901234567890123456789012".hex() + " 192.0.2.5"])


class OtaButtonTests(unittest.TestCase):
    """Issue 480"""

    def test_button_is_in_the_firmware_tab(self):
        with open(os.path.join(HERE, "_web", "forms", "options.py"), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(text.count('ui.button(tr("ESP32-Firmware über WLAN hochladen …")'), 1)
        self.assertIn('if t.get("ota_upload") and ota_upload_handler is not None:', text)
        tab = text[text.index('tabs.append({"name": tr("Firmware Installation")'):]
        self.assertIn('"ota_upload": True', tab[:tab.index("})")])


if __name__ == "__main__":
    unittest.main()
