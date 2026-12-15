# Datei-Version: 1.00 (2026-12-15) - test_plattform_csv.py
# ----------------------------------------------------------------------------------------------
# Name:           test_plattform_csv.py
# Path:           test_plattform_csv.py
# Version:        1.00
# Last Update:    2026-12-15
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-15  Neu: Die Sende- und Verbindungswerte je Plattform kommen aus csv/Platform_Parameters.csv (serial_transport 1.01)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_plattform_csv.py   (läuft unter Windows, Linux und macOS; keine Hardware nötig)

Liest csv/Platform_Parameters.csv mit dem csv-Modul und prüft mit den echten Funktionen aus serial_transport.py (platform_values, Policy, board_needs_dtr, policy_for_board_name):
  * die Datei enthält TxRepeat, TxCharPauseUs, ServoSleepUsPerLed, ServoBytewise, DtrOnOpen, ConnectRetryIntervalMs, ConnectMaxTries, AskBootPico, TxQueueMax, SerialBaudrate und ServoLedChangePauseMs für AM328, ESP32 und PICO,
  * die Werte aus der Datei ergeben das bisherige Verhalten (Nano: zweimal, 5 ms je Zeichen, Servo Byte für Byte mit Pause nach der Nachricht;
    ESP32 und Pico: einmal, ganze Zeile, keine Pause; DTR nur beim Pico),
  * die Tabelle PLATFORM_FALLBACK stimmt mit der Datei überein,
  * die Werte kommen wirklich aus der Datei (geänderter Wert wirkt), ein fehlender oder ungültiger Parameter und eine nicht lesbare Tabelle ergeben den Rückfall."""
import csv
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import serial_transport as T                                     # noqa: E402
import proggen.M30_Tools as M30                                  # noqa: E402

PARAMS = ("UseHardwareHandshake", "TxRepeat", "TxCharPauseUs", "ServoSleepUsPerLed", "ServoBytewise", "DtrOnOpen", "ConnectRetryIntervalMs", "ConnectMaxTries", "AskBootPico", "TxQueueMax", "SerialBaudrate", "ServoLedChangePauseMs")


def read_table():
    """{(Plattform, Parameter): Text} aus der echten CSV-Datei."""
    with open(os.path.join(HERE, "csv", "Platform_Parameters.csv"), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f, delimiter=";"))
    header = next(r for r in rows if r and r[0] == "Settings Name")
    columns = {name.strip(): i for i, name in enumerate(header) if name.strip() and i >= 2}
    table = {}
    for r in rows:
        if r and r[0] in PARAMS:
            for board, i in columns.items():
                table[(board, r[0])] = r[i].strip() if i < len(r) else ""
    return table


def patched(table):
    """M30.Get_Platform_String liest aus table statt aus dem Blatt (wie es die echte Funktion mit geladener Datei täte)."""
    return mock.patch.object(M30, "Get_Platform_String", lambda key, name, empty=False, silent=False: table.get((key, name), ""))


class CsvFileTests(unittest.TestCase):
    def test_all_parameters_defined_for_all_platforms(self):
        table = read_table()
        for board in (T.BOARD_NANO, T.BOARD_ESP32, T.BOARD_PICO):
            for name in PARAMS:
                self.assertNotEqual(table.get((board, name), ""), "", "%s fehlt für %s" % (name, board))

    def test_fallback_table_equals_file(self):
        table = read_table()
        with patched(table):
            for board, values in T.PLATFORM_FALLBACK.items():
                self.assertEqual(T.platform_values(board), values, board)
                for name, default in values.items():                  # die Datei selbst, nicht der Rückfall
                    text = table[(board, name)].lower()
                    self.assertEqual(default, (text == "true") if isinstance(default, bool) else int(text), "%s %s" % (board, name))


class BehaviourFromFileTests(unittest.TestCase):
    def setUp(self):
        self.ctx = patched(read_table())
        self.ctx.start()
        self.addCleanup(self.ctx.stop)

    def test_nano(self):
        p = T.policy_for_board_name("nano")
        self.assertEqual((p.handshake, p.repeat, p.char_pause, p.servo_bytewise, p.dtr_on_open), (False, 2, 0.005, True, False))
        self.assertAlmostEqual(p.servo_after(344), 0.013)
        self.assertAlmostEqual(p.servo_after(100), 0.005)
        item = p.item("port", "#L1\n")
        self.assertEqual((item.text, item.char_pause), ("#L1\n#L1\n", 0.005))

    def test_esp32(self):
        p = T.policy_for_board_name("esp32")
        self.assertEqual((p.handshake, p.repeat, p.char_pause, p.servo_bytewise, p.dtr_on_open, p.servo_after(344)), (True, 1, 0.0, False, False, 0.0))
        self.assertEqual(p.item("port", "#L1\n").text, "#L1\n")

    def test_pico(self):
        p = T.policy_for_board_name("pico")
        self.assertEqual((p.handshake, p.repeat, p.char_pause, p.servo_bytewise, p.dtr_on_open, p.servo_after(344)), (True, 1, 0.0, False, True, 0.0))

    def test_board_needs_dtr(self):
        self.assertEqual([T.board_needs_dtr(b) for b in ("PICO", "pico", "ESP32", "AM328", "nano", "", None, "unbekannt")], [True, True, False, False, False, False, False, False])

    def test_current_policy_uses_sheet_board(self):
        import proggen.M02a_Public as M02a
        for board, repeat, pause in (("AM328", 2, 0.005), ("ESP32", 1, 0.0), ("PICO", 1, 0.0)):
            with mock.patch.object(M02a, "Get_BoardTyp", lambda b=board: b), mock.patch.object(M30, "Get_Current_Platform_Bool", lambda name, silent=False, b=board: read_table()[(b, name)] == "true"):
                p = T.current_policy()
                self.assertEqual((p.repeat, p.char_pause), (repeat, pause), board)

    def test_connect_values_and_boot_pico(self):
        import proggen.M02a_Public as M02a
        for board in ("AM328", "ESP32", "PICO"):
            with mock.patch.object(M02a, "Get_BoardTyp", lambda b=board: b):
                self.assertEqual(T.connect_values(), (0.1, 20), board)           # wie bisher: 100 ms, 20 Anfragen
                self.assertTrue(T.ask_boot_pico(), board)

    def test_connect_values_changed_and_invalid(self):
        import proggen.M02a_Public as M02a
        table = read_table()
        table[("ESP32", "ConnectRetryIntervalMs")] = "250"
        table[("ESP32", "ConnectMaxTries")] = "5"
        table[("ESP32", "AskBootPico")] = "false"
        table[("PICO", "ConnectMaxTries")] = "x"
        with patched(table):
            with mock.patch.object(M02a, "Get_BoardTyp", lambda: "ESP32"):
                self.assertEqual(T.connect_values(), (0.25, 5))
                self.assertFalse(T.ask_boot_pico())
            with mock.patch.object(M02a, "Get_BoardTyp", lambda: "PICO"):
                self.assertEqual(T.connect_values(), (0.1, 20))                  # ungültig: Rückfall

    def test_queue_baud_and_servo_pause(self):
        import queue
        import _web.web_servotest as S1
        self.assertEqual(T.sheet_value("TxQueueMax"), T.TX_QUEUE_MAX)
        self.assertEqual(T.sheet_value("SerialBaudrate"), 115200)
        self.assertAlmostEqual(S1.srv_wait_time_cmd(), 0.2)
        ser = T.make_port(mock.MagicMock(Serial=lambda: type("S", (), {})()), "COM1")
        self.assertEqual(ser.baudrate, 115200)
        q = queue.Queue()
        for n in range(30):
            q.put(T.TxItem("p", "#L1 %X 0 0 1\n" % n))
        self.assertGreater(T.trim_value_messages(q), 0)
        self.assertLessEqual(q.qsize(), 20)

    def test_queue_baud_and_servo_pause_from_file(self):
        import queue
        import _web.web_servotest as S1
        table = read_table()
        table[("AM328", "TxQueueMax")] = "5"
        table[("AM328", "SerialBaudrate")] = "57600"
        table[("AM328", "ServoLedChangePauseMs")] = "350"
        with patched(table):
            self.assertEqual(T.sheet_value("TxQueueMax"), 5)
            self.assertEqual(T.sheet_value("SerialBaudrate"), 57600)
            self.assertAlmostEqual(S1.srv_wait_time_cmd(), 0.35)
            ser = T.make_port(mock.MagicMock(Serial=lambda: type("S", (), {})()), "COM1")
            self.assertEqual(ser.baudrate, 57600)
            self.assertEqual(T.make_port(mock.MagicMock(Serial=lambda: type("S", (), {})()), "COM1", 1200).baudrate, 1200)   # ausdrücklich gewählt
            q = queue.Queue()
            for n in range(12):
                q.put(T.TxItem("p", "#L1 %X 0 0 1\n" % n))
            T.trim_value_messages(q)
            self.assertLessEqual(q.qsize(), 5)

    def test_connected_type_decides(self):
        p = T.current_policy(T.connected_type_from_startmessage("LEDs_AutoProg Ver 3: PICO FastLED 3.9.12 25.03.25 11:39,150"))
        self.assertEqual((p.repeat, p.dtr_on_open), (1, True))


class ValuesComeFromFileTests(unittest.TestCase):
    def test_changed_value_takes_effect(self):
        table = read_table()
        table[(T.BOARD_ESP32, "TxCharPauseUs")] = "2000"
        table[(T.BOARD_ESP32, "TxRepeat")] = "2"
        table[(T.BOARD_ESP32, "ServoSleepUsPerLed")] = "40"
        table[(T.BOARD_ESP32, "ServoBytewise")] = "true"
        with patched(table):
            p = T.policy_for_board_name("esp32")
        self.assertEqual((p.repeat, p.char_pause, p.servo_bytewise), (2, 0.002, True))
        self.assertAlmostEqual(p.servo_after(100), 0.005)             # (100 * 40 + 500) / 1000 = 4,5 -> 4, + 1 ms

    def test_missing_empty_or_invalid_parameter_uses_fallback(self):
        table = {k: v for k, v in read_table().items() if k[1] != "TxCharPauseUs"}      # ältere Datei ohne den Parameter
        table[(T.BOARD_NANO, "TxRepeat")] = ""
        table[(T.BOARD_NANO, "ServoBytewise")] = "vielleicht"
        table[(T.BOARD_NANO, "DtrOnOpen")] = "abc"
        with patched(table):
            v = T.platform_values("AM328")
        self.assertEqual(v, T.PLATFORM_FALLBACK["AM328"])

    def test_unreadable_table_uses_fallback(self):
        def boom(*a, **k):
            raise AttributeError("keine Arbeitsmappe")
        with mock.patch.object(M30, "Get_Platform_String", boom):
            for board in ("AM328", "ESP32", "PICO"):
                self.assertEqual(T.platform_values(board), T.PLATFORM_FALLBACK[board])
            self.assertTrue(T.board_needs_dtr("PICO"))
            self.assertFalse(T.board_needs_dtr("ESP32"))

    def test_unknown_board_follows_handshake(self):
        with mock.patch.object(M30, "Get_Platform_String", lambda *a, **k: ""):
            self.assertEqual(T.platform_values("", True), T.PLATFORM_FALLBACK["ESP32"])
            self.assertEqual(T.platform_values("", False), T.PLATFORM_FALLBACK["AM328"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
