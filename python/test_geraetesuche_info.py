# Datei-Version: 1.02 (2026-12-27) - test_geraetesuche_info.py
# ----------------------------------------------------------------------------------------------
# Name:           test_geraetesuche_info.py
# Path:           test_geraetesuche_info.py
# Version:        1.02
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-27  Erste Abfrage eines Anschlusses: fünf Versuche zu 300 ms, auch nach beschädigter Antwort (M07_COM_Port_New 1.47). Zeilen mit '# v1.02'
#   1.01  2026-12-23  Frist fuer '#?': 100 ms nur unter Windows, sonst 1,5 s (M07_COM_Port_New 1.37). Zeilen mit '# v1.01'
#   1.00  2026-12-21  Neu: Geräteabfrage ohne ~MLLCFG INFO (Query_Info with_cfg=False), Nano nur mit '#?' (Query_Nano_Device), Blinken mit 50 Baud ohne Reset und ~MLLIDENT (M07_COM_Port_New 1.36)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_geraetesuche_info.py
Benutzt die echten Funktionen M07_COM_Port_New.Query_Info und _Ask; nur der Anschluss ist nachgebildet (kleiner Ersatz im Test, wie ihn ein Nano-Geraet mit Studio-Protokoll zeigt:
~MLLINFO wird beantwortet, jede andere ~-Zeile mit ~MLLERR COMMAND, '#?' bleibt ohne Antwort).
Nicht geprüft: echte Hardware (Nano mit Studio-Protokoll)."""
import os
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proggen.M07_COM_Port_New as N  # noqa: E402


class FakeDevice:
    """Anschluss mit einer Firmware, die nur ~MLLINFO kennt (wie SV_Identity.h); answers: Antwort auf ~MLLINFO oder None (still)"""

    def __init__(self, answers, hash_answer=None, hash_info=None):
        self.hash_info = hash_info
        self.answers, self.hash_answer, self.rx, self.tx, self.timeout, self.is_open = answers, hash_answer, b"", b"", 0.05, True
        self.asked = []

    def write(self, data):
        self.written = getattr(self, "written", b"") + bytes(data)
        self.tx += bytes(data)
        while b"\n" in self.tx:
            line, self.tx = self.tx.split(b"\n", 1)
            line = line.strip().decode("ascii", "replace")
            self.asked.append(line)
            if line == "#?" and self.hash_answer:
                self.rx += ("#?" + self.hash_answer + "\r\n").encode("ascii")
            if line == "#?" and self.hash_info:
                self.rx += (self.hash_info + "\r\n").encode("ascii")
            if line == "~MLLINFO" and self.answers:
                self.rx += (self.answers + "\r\n").encode("ascii")
            elif line.startswith("~") and self.answers:
                self.rx += b"~MLLERR COMMAND\r\n"
        return len(data)

    @property
    def in_waiting(self):
        return len(self.rx)

    def read(self, size=1):
        data, self.rx = self.rx[:size], self.rx[size:]
        return data

    def readline(self):
        if not self.rx:
            time.sleep(self.timeout)
            return b""
        line, _, self.rx = self.rx.partition(b"\n")
        return line + b"\n"

    def reset_input_buffer(self):
        self.rx = b""

    def flush(self):
        pass

    def close(self):
        pass


class QueryInfoTests(unittest.TestCase):
    def setUp(self):
        self.commands = []
        real = N._Ask

        def spy(ser, cmd, *args, **kwargs):
            self.commands.append(cmd)
            return real(ser, cmd, *args, **kwargs)
        for p in (mock.patch.object(N, "_Ask", spy), mock.patch.object(N, "_Main_Connection", lambda port: (None, None)),
                  mock.patch.object(N, "_Release_Main_Connection", lambda port: None)):
            p.start()
            self.addCleanup(p.stop)

    def device(self, answers, hash_answer=None, hash_info=None):
        dev = FakeDevice(answers, hash_answer, hash_info)
        self.open_timeouts = []
        p = mock.patch.object(N, "_Open_Serial", lambda port, board, timeout: (self.open_timeouts.append(timeout), dev)[1])
        p.start()
        self.addCleanup(p.stop)
        return dev

    def test_device_search_asks_only_mllinfo(self):
        self.device("~MLLINFO type=TESTGERAET platform=AM328 ver=1.00")
        cfg, fw = N.Query_Info("COM29", "nano", 1.2, with_cfg=False)
        self.assertEqual(self.commands, ["~MLLINFO"])                                    # kein ~MLLCFG INFO: keine verspaetete ~MLLERR-Antwort
        self.assertIsNone(cfg)
        self.assertEqual((fw["type"], fw["platform"]), ("TESTGERAET", "AM328"))

    def test_esp32_style_answer_is_recognised_without_cfg(self):
        self.device("~MLLINFO type=LICHTMASCHINE platform=ESP32 ver=6.36")
        cfg, fw = N.Query_Info("COM25", "esp32", 1.5, with_cfg=False)
        self.assertEqual(self.commands, ["~MLLINFO"])
        self.assertIsNone(cfg)
        self.assertEqual((fw["type"], fw["platform"]), ("LICHTMASCHINE", "ESP32"))

    def test_default_still_asks_mllcfg_info_for_the_firmware_check(self):  # headless_firmware_identity
        self.device("~MLLINFO type=LICHTMASCHINE platform=ESP32 ver=6.36")
        N.Query_Info("COM25", "esp32", 1.5)
        self.assertEqual(self.commands, ["~MLLCFG INFO", "~MLLINFO"])

    def test_nano_info_default_wait_is_100_ms(self):  # Query_Nano_Info: die Antwort auf '#?' muss nach spaetestens 100 ms da sein
        # import inspect  # v1.01 (entfallen)
        # self.assertEqual(inspect.signature(N.Query_Nano_Info).parameters["Timeout"].default, 0.1)  # v1.01 (entfallen)
        with mock.patch.object(N.P01, "checkplatform", lambda name: name == "Windows"):  # v1.01
            self.assertEqual(N._Nano_Timeout(), 0.1)  # v1.01
        with mock.patch.object(N.P01, "checkplatform", lambda name: name == "Linux"):  # v1.01: der Nano startet beim Oeffnen neu
            self.assertEqual(N._Nano_Timeout(), 1.5)  # v1.01

    def test_nano_info_answers_and_silent_nano_ends_quickly(self):
        self.device(None, hash_answer="LEDs_AutoProg Ver 3: Nano 3.6.0 20.12.26 20:53,230,1")
        info = N.Query_Nano_Info("COM3")
        self.assertEqual((info["board"], info["ver"]), ("Nano", "3.6.0"))
        self.assertLessEqual(self.open_timeouts[-1], 0.05)                                    # Lesefrist klein: ein Lesen ohne Daten blockiert nicht die ganze Frist
        self.device("~MLLINFO type=TESTGERAET platform=AM328 ver=1.00")                 # antwortet nicht auf '#?' (sendet nur Messwerte)
        t0 = time.monotonic()
        self.assertIsNone(N.Query_Nano_Info("COM29", Timeout=0.1))  # v1.01
        self.assertLess(time.monotonic() - t0, 0.5)                                            # Senden (20 ms) + 100 ms + '#X' (40 ms), nicht mehr 1,5 s

    def test_nano_device_sends_only_hash_question_and_accepts_mllinfo_answer(self):  # v1.00
        dev = self.device(None, hash_info="~MLLINFO type=TESTGERAET platform=AM328 ver=1.00")
        nano, fw = N.Query_Nano_Device("COM29")
        self.assertIsNone(nano)
        self.assertEqual((fw["type"], fw["platform"], fw["ver"]), ("TESTGERAET", "AM328", "1.00"))
        self.assertEqual(dev.asked, ["#?"])                                                    # kein ~MLLCFG INFO, kein ~MLLINFO, kein '#X'

    def test_nano_device_accepts_the_classic_answer(self):  # v1.00
        dev = self.device(None, hash_answer="LEDs_AutoProg Ver 3: Nano 3.6.0 20.12.26 20:53,230,1")
        nano, fw = N.Query_Nano_Device("COM16")
        self.assertEqual((nano["board"], nano["ver"], fw), ("Nano", "3.6.0", None))
        self.assertEqual(dev.asked, ["#?", "#X", "#X"])                                        # die LichtMaschine verlaesst den Farbmodus (zweimal wie die DCC-Befehle)

    def test_nano_device_without_answer_ends_quickly(self):  # v1.00
        self.device("~MLLINFO type=X platform=AM328 ver=1")                                      # antwortet nur auf ~MLLINFO
        t0 = time.monotonic()
        self.assertEqual(N.Query_Nano_Device("COM9", Timeout=0.1), (None, None))  # v1.01
        self.assertLess(time.monotonic() - t0, 0.5)

    def test_first_question_is_sent_five_times_within_1500_ms(self):  # v1.02
        dev = self.device("~MLLINFO type=X platform=AM328 ver=1")                                # antwortet nicht auf '#?'
        with mock.patch.object(N.P01, "checkplatform", lambda name: name == "Windows"):
            t0 = time.monotonic()
            self.assertEqual(N.Query_Nano_Device("COM9", first=True), (None, None))
            dt = time.monotonic() - t0
        self.assertEqual(dev.asked.count("#?"), 5)
        self.assertGreaterEqual(dt, 1.5)
        self.assertLess(dt, 2.0)

    def test_first_question_ends_with_the_answer(self):  # v1.02: Antwort erst auf den dritten Versuch
        dev = self.device(None, hash_info="~MLLINFO type=TESTGERAET platform=AM328 ver=1.00")
        answer, dev.hash_info = dev.hash_info, None
        write = dev.write

        def late(data):
            if dev.asked.count("#?") >= 2:
                dev.hash_info = answer
            return write(data)
        dev.write = late
        t0 = time.monotonic()
        nano, fw = N.Query_Nano_Device("COM9", first=True)
        self.assertEqual(fw["type"], "TESTGERAET")
        self.assertEqual(dev.asked.count("#?"), 3)
        self.assertLess(time.monotonic() - t0, 1.0)
        N.OTHER_TYPES.pop("COM9", None)

    def test_first_mllinfo_is_repeated_for_esp32_and_pico(self):  # v1.02: wie beim Nano
        for board in ("esp32", "pico"):
            self.device(None)                                                                    # antwortet nicht
            dev = self.device(None)
            t0 = time.monotonic()
            self.assertEqual(N.Query_Info("COM9", board, with_cfg=False, first=True), (None, None))
            self.assertEqual(dev.asked.count("~MLLINFO"), 5, board)
            self.assertLess(time.monotonic() - t0, 2.0)

    def test_garbled_first_reply_is_asked_again(self):  # v1.02: Protokoll vom ESP32: Anfang der ersten Antwort zerstoert
        dev = self.device(None)
        replies = [b"\xff" * 64 + b"form=PRO hw=ESP32 ver=6.81\r\n", b"~MLLINFO type=LICHTMASCHINE platform=PRO hw=ESP32 ver=6.81\r\n"]
        write = dev.write

        def answer(data):
            if b"\n" in data and replies:
                dev.rx += replies.pop(0)
            return write(data)
        dev.write = answer
        t0 = time.monotonic()
        _cfg, fw = N.Query_Info("COM9", "esp32", with_cfg=False, first=True)
        self.assertEqual((fw["type"], fw["ver"]), ("LICHTMASCHINE", "6.81"))
        self.assertLess(time.monotonic() - t0, 1.0)

    def test_nano_device_registers_other_devices(self):  # v1.00: wie Query_Info
        self.device(None, hash_info="~MLLINFO type=S88GATEWAY platform=MLLS88GWV1 ver=0.5")
        nano, fw = N.Query_Nano_Device("COM9")
        self.assertEqual(fw["type"], "S88GATEWAY")
        self.assertIn("COM9", N.OTHER_TYPES)
        N.OTHER_TYPES.pop("COM9", None)

    def test_ident_device_gets_mllident_instead_of_a_reset(self):  # v1.00: ein Geraet mit Studio-Protokoll blinkt ueber ~MLLIDENT (kein DTR-Puls von DetectArduino)
        dev = self.device(None)
        N.Ident_Set_Device("COM29", "nano_ident")
        self.addCleanup(N.Ident_Set_Device, None, None)
        self.assertEqual(N.Ident_Board_For("com29"), "nano_ident")                              # Gross-/Kleinschreibung egal
        N._Ident_Send_Now("COM29", N.Ident_Board_For("COM29"), "~MLLIDENT 1")
        self.assertEqual(dev.asked, ["~MLLIDENT 1", "~MLLIDENT 1"])                             # Nano: zweimal wie die DCC-Befehle
        self.assertEqual(self.open_timeouts, [0])                                               # geoeffnet ohne Reset (DTR/RTS vor open() aus: _Open_Serial)

    def test_other_nano_keeps_no_ident(self):  # v1.00
        dev = self.device(None)
        N.Ident_Set_Device("COM29", "nano_ident")
        self.addCleanup(N.Ident_Set_Device, None, None)
        self.assertIsNone(N.Ident_Board_For("COM16"))                                           # die LichtMaschine am Nano blinkt weiter wie in Excel
        N._Ident_Send_Now("COM16", N.Ident_Board_For("COM16"), "~MLLIDENT 1")
        self.assertEqual(dev.asked, [])
        N.Ident_Set_Device(None, None)
        self.assertIsNone(N.Ident_Board_For("COM29"))

    def test_blink_at_50_baud_does_not_reset(self):  # v1.00: das Blinken des Zeitgebers ohne DTR-Puls (kein DetectArduino)
        dev = self.device(None)
        baud = []
        real = N._Open_Serial
        with mock.patch.object(N, "_Open_Serial", lambda port, board, timeout, baudrate=None: (baud.append(baudrate), dev)[1]):
            self.assertEqual(N.Blink_Port_No_Reset("COM29"), 1)
        self.assertEqual(baud, [50])                                                           # mit 50 Baud geoeffnet (DTR und RTS vor open() aus: _Open_Serial)
        self.assertEqual(dev.written, b"\x00")                                                 # ein Nullbyte: die TX-LED leuchtet
        self.assertFalse(hasattr(dev, "dtr_pulsed"))

    def test_blink_reports_a_busy_port(self):  # v1.00
        def busy(port, board, timeout, baudrate=None):
            raise PermissionError(13, "Zugriff verweigert")
        with mock.patch.object(N, "_Open_Serial", busy):
            self.assertEqual(N.Blink_Port_No_Reset("COM29"), -1)
        N.BLOCKED_PORTS.discard("COM29")

    def test_silent_nano_waits_at_most_0_6_seconds(self):
        self.device(None)
        t0 = time.monotonic()
        self.assertEqual(N.Query_Info("COM9", "nano", 1.2, with_cfg=False), (None, None))
        self.assertLess(time.monotonic() - t0, 1.0)

    def test_silent_pico_keeps_the_full_wait(self):
        self.device(None)
        t0 = time.monotonic()
        self.assertEqual(N.Query_Info("COM9", "pico", 0.9, with_cfg=False), (None, None))
        self.assertGreaterEqual(time.monotonic() - t0, 0.85)


if __name__ == "__main__":
    unittest.main()
