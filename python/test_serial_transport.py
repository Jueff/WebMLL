# Datei-Version: 1.03 (2026-12-27) - test_serial_transport.py
# ----------------------------------------------------------------------------------------------
# Name:           test_serial_transport.py
# Path:           test_serial_transport.py
# Version:        1.03
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-27  _Ask liest mit read/in_waiting (M07_COM_Port_New 1.47): Ersatz-Anschluss angepasst
#   1.02  2026-12-26  DetectArduinoSequenceTests: Ersatz-Verbindung ohne close_when_idle (M07 1.28 schließt darüber, ein offener Mock verschluckte das Schließen). Zeile mit '# v1.02'
#   1.01  2026-12-15  Plattformwerte aus Platform_Parameters.csv (serial_transport 1.01): die Konstanten DEFAULT_TX_PAUSE_US entfallen, die Tabelle PLATFORM_FALLBACK wird mit der Datei verglichen; Wiederholung und Pause folgen der Plattform, nicht UseHardwareHandshake. Zeilen mit '# v1.01'
#   1.00  2026-12-13  Neu: Regeln und Werkzeuge der seriellen Verbindung (serial_transport 1.00, web_serial 1.40, M07_COM_Port_New 1.32, headless_dyn_config 1.11)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_serial_transport.py   (läuft unter Windows, Linux und macOS; keine Hardware nötig)

Prüft mit den echten Funktionen aus serial_transport.py und dem echten SerialMixin (_web/web_serial.py):
  * Policy je Plattform wie Excel 3.6.0 (Nano zweimal mit 5 ms je Zeichen, ESP32 und Pico einmal ohne Pause, DTR nur beim Pico),
  * die Pause nach dem Servo-Befehl (DynamicSleep) mit der Rundung von VBA (Integer-Zuweisung rundet auf gerade),
  * write_item: Zeichen für Zeichen mit Pause nach jedem Zeichen (auch dem letzten), ganze Zeile, Byte für Byte mit flush, Pause danach,
  * Sendewarteschlange: Werte verfallen, Befehle nie, die Ende-Kennung bleibt beim Leeren,
  * open_port: DTR und RTS stehen vor open(), nur der Pico behält DTR; close_port: zuerst RTS, dann DTR,
  * ensure_fine_timer, current_policy (unlesbare Plattform), der Sendethread des SerialMixin mit einer Ersatz-Schnittstelle."""
import decimal
import logging
import os
import queue
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _web import web_serial  # noqa: E402
import serial_transport as T  # noqa: E402


def vba_cint(value) -> int:
    """VBA CInt / Zuweisung eines Double an Integer: auf die nächste ganze Zahl, bei .5 auf die gerade (unabhängig von round())"""
    return int(decimal.Decimal(repr(value)).quantize(decimal.Decimal(1), rounding=decimal.ROUND_HALF_EVEN))


class FakePort:
    is_open = True

    def __init__(self):
        self.events = []

    def write(self, data):
        self.events.append(("write", data))

    def flush(self):
        self.events.append(("flush",))

    def writes(self):
        return [e[1] for e in self.events if e[0] == "write"]


class PolicyTests(unittest.TestCase):
    def test_constants_match_excel_module(self):
        import proggen.M02_Public as M02
        self.assertEqual((T.BOARD_NANO, T.BOARD_ESP32, T.BOARD_PICO), (M02.HT_AM328, M02.HT_ESP32, M02.HT_PICO))
        self.assertEqual(T.PLATFORM_FALLBACK[T.BOARD_NANO]["TxCharPauseUs"], M02.DEFAULT_TX_PAUSE)  # v1.01: 5000 us: M02_Public.DEFAULT_TX_PAUSE

    def test_nano(self):
        p = T.Policy.for_board("AM328", False)
        self.assertEqual((p.repeat, p.char_pause, p.dtr_on_open, p.servo_bytewise), (2, 0.005, False, True))

    def test_esp32(self):
        p = T.Policy.for_board("ESP32", True)
        self.assertEqual((p.repeat, p.char_pause, p.dtr_on_open, p.servo_bytewise, p.servo_after(344)), (1, 0.0, False, False, 0.0))

    def test_pico(self):
        p = T.Policy.for_board("PICO", True)
        self.assertEqual((p.repeat, p.char_pause, p.dtr_on_open, p.servo_bytewise, p.servo_after(344)), (1, 0.0, True, False, 0.0))

    def test_repeat_follows_board_parameters(self):  # v1.01 (vorher: folgte UseHardwareHandshake)
        p = T.Policy.for_board("ESP32", False)                       # UseHardwareHandshake aus der Tabelle nur im Feld handshake, Wiederholung und Pause je Plattform
        self.assertEqual((p.repeat, p.char_pause, p.handshake), (1, 0.0, False))
        self.assertEqual(p.servo_after(100), 0.0)                    # Pause nach dem Servo-Befehl nur beim Nano

    def test_fallback_is_nano(self):
        p = T.Policy.fallback()
        self.assertEqual((p.repeat, p.char_pause, p.nano, p.known), (2, 0.005, True, False))

    def test_servo_after_rounds_like_vba(self):
        p = T.Policy.for_board("AM328", False)
        for leds in (0, 1, 15, 16, 20, 30, 100, 150, 250, 344, 500, 992, 1000, 2000):
            expected = (vba_cint((leds * 33 + 500) / 1000) + 1) / 1000.0
            self.assertAlmostEqual(p.servo_after(leds), expected, msg="LEDs %d" % leds)
        self.assertAlmostEqual(p.servo_after(344), 0.013)            # 11,852 -> 12, Sleep 12 + 1 (abgeschnitten wären 12 ms)
        self.assertAlmostEqual(p.servo_after(100), 0.005)            # 3,8 -> 4, Sleep 4 + 1
        self.assertAlmostEqual(p.servo_after(1000), 0.035)           # 33,5 -> 34 (gerade)
        self.assertAlmostEqual(p.servo_after(2000), 0.067)           # 66,5 -> 66 (gerade)

    def test_board_needs_dtr(self):
        for value in ("pico", "PICO", " Pico "):
            self.assertTrue(T.board_needs_dtr(value), value)
        for value in ("nano", "AM328", "ESP32", "esp32", "", None):
            self.assertFalse(T.board_needs_dtr(value), value)


class CurrentPolicyTests(unittest.TestCase):
    def _policy(self, board, handshake):
        import proggen.M30_Tools as M30
        import proggen.M02a_Public as M02a
        with mock.patch.object(M30, "Get_Current_Platform_Bool", lambda name, silent=False: handshake), mock.patch.object(M02a, "Get_BoardTyp", lambda: board):
            return T.current_policy()

    def test_reads_platform(self):
        self.assertEqual((self._policy("AM328", False).repeat, self._policy("ESP32", True).repeat, self._policy("PICO", True).dtr_on_open), (2, 1, True))

    def test_unreadable_platform_is_nano_and_warns_once(self):
        import proggen.M30_Tools as M30

        def boom(*a, **k):
            raise RuntimeError("keine Arbeitsmappe")
        T._warned["unreadable"] = False
        with mock.patch.object(M30, "Get_Current_Platform_Bool", boom):
            with self.assertLogs(T.logger, level="WARNING") as cm:
                first = T.current_policy()
            self.assertEqual(len(cm.records), 1)
            self.assertIn("keine Arbeitsmappe", cm.output[0])
            with self.assertNoLogs(T.logger, level="WARNING"):
                T.current_policy()                                   # ab dem zweiten Mal nur noch Debug
        self.assertEqual((first.repeat, first.char_pause, first.known), (2, 0.005, False))


class WriteItemTests(unittest.TestCase):
    def setUp(self):
        self.sleeps = []
        self.sleep = self.sleeps.append

    def test_char_by_char_pause_after_every_char_including_the_last(self):
        port = FakePort()
        T.write_item(T.TxItem(port, "#X\n", 0.005), self.sleep)
        self.assertEqual(port.writes(), [b"#", b"X", b"\n"])
        self.assertEqual(self.sleeps, [0.005, 0.005, 0.005])         # wie Excel: Pause auch nach dem letzten Byte
        self.assertNotIn(("flush",), port.events)

    def test_nano_message_twice(self):
        port = FakePort()
        policy = T.Policy.for_board("AM328", False)
        T.write_item(T.TxItem(port, "@1 1\n" * policy.repeat, policy.char_pause), self.sleep)
        self.assertEqual(b"".join(port.writes()), b"@1 1\n@1 1\n")
        self.assertEqual(len(port.writes()), 10)
        self.assertEqual(len(self.sleeps), 10)

    def test_whole_line_without_pause(self):
        port = FakePort()
        policy = T.Policy.for_board("ESP32", True)
        T.write_item(T.TxItem(port, "@1 1\n" * policy.repeat, policy.char_pause), self.sleep)
        self.assertEqual(port.writes(), [b"@1 1\n"])
        self.assertEqual(self.sleeps, [])

    def test_bytewise_with_flush_and_pause_after(self):
        port = FakePort()
        T.write_item(T.TxItem(port, "#L1 64\n", 0.0, 0.013, True), self.sleep)
        expected = []
        for byte in b"#L1 64\n":
            expected += [("write", bytes([byte])), ("flush",)]
        self.assertEqual(port.events, expected)                      # jedes Byte einzeln, danach flush
        self.assertEqual(self.sleeps, [0.013])                       # DynamicSleep einmal nach der ganzen Nachricht

    def test_bytewise_port_without_flush(self):
        class NoFlush:
            is_open = True

            def __init__(self):
                self.data = []

            def write(self, data):
                self.data.append(data)
        port = NoFlush()
        T.write_item(T.TxItem(port, "ab", 0.0, 0.0, True), self.sleep)
        self.assertEqual(port.data, [b"a", b"b"])

    def test_after_pause_for_whole_line(self):
        port = FakePort()
        T.write_item(T.TxItem(port, "#L1 64 0 0 1\n", 0.0, 0.202), self.sleep)
        self.assertEqual(port.writes(), [b"#L1 64 0 0 1\n"])
        self.assertEqual(self.sleeps, [0.202])

    def test_closed_or_missing_port_sends_nothing(self):
        port = FakePort()
        port.is_open = False
        T.write_item(T.TxItem(port, "x", 0.005, 0.1), self.sleep)
        T.write_item(T.TxItem(None, "x", 0.005, 0.1), self.sleep)
        self.assertEqual((port.events, self.sleeps), ([], []))

    def test_port_closed_during_message_stops(self):
        port = FakePort()
        original = port.write

        def write(data):
            original(data)
            port.is_open = False
        port.write = write
        T.write_item(T.TxItem(port, "abc", 0.005), self.sleep)
        self.assertEqual(port.writes(), [b"a"])

    def test_write_error_goes_to_the_caller(self):
        class Broken(FakePort):
            def write(self, data):
                raise OSError("weg")
        with self.assertRaises(OSError):
            T.write_item(T.TxItem(Broken(), "x"), self.sleep)


class QueueTests(unittest.TestCase):
    def test_values_trimmed_newest_wins(self):
        q = queue.Queue()
        for n in range(T.TX_QUEUE_MAX + 15):
            q.put(T.TxItem("p", "#L1 %X 0 0 1\n" % n))
            T.trim_value_messages(q)
        self.assertLessEqual(q.qsize(), T.TX_QUEUE_MAX)
        self.assertEqual(list(q.queue)[-1].text, "#L1 %X 0 0 1\n" % (T.TX_QUEUE_MAX + 14))

    def test_commands_never_dropped(self):
        q = queue.Queue()
        for n in range(T.TX_QUEUE_MAX + 5):
            q.put(T.TxItem("p", "@%d 1 1\n" % n))
        self.assertEqual(T.trim_value_messages(q), 0)
        self.assertEqual(q.qsize(), T.TX_QUEUE_MAX + 5)

    def test_old_tuple_items_still_work(self):
        q = queue.Queue()
        for n in range(T.TX_QUEUE_MAX + 2):
            q.put(("p", "#L%X\n" % n, False))
        self.assertEqual(T.trim_value_messages(q), 3)

    def test_is_value(self):
        self.assertTrue(T.TxItem("p", " #L1 64 0 0 1\n").is_value)
        for text in ("@1 1\n", "#X\n", "#?\n", "$x\n"):
            self.assertFalse(T.TxItem("p", text).is_value, text)

    def test_clear_keeps_the_end_marker(self):
        q = queue.Queue()
        for n in range(4):
            q.put(T.TxItem("p", "x%d" % n))
        q.put(None)
        q.put(T.TxItem("p", "nach der Kennung"))
        self.assertEqual(T.clear_queue(q), 4)
        self.assertIsNone(list(q.queue)[-1])                         # die Kennung bleibt erhalten (wie bisher am Ende der Warteschlange)
        self.assertEqual(sum(item is None for item in q.queue), 1)

    def test_clear_empty(self):
        self.assertEqual(T.clear_queue(queue.Queue()), 0)


class FakeSerial:
    """Hält fest, in welcher Reihenfolge Eigenschaften gesetzt werden und wann open() kommt"""

    def __init__(self):
        object.__setattr__(self, "events", [])
        object.__setattr__(self, "props", {})

    def __setattr__(self, name, value):
        self.events.append(("set", name, value))
        self.props[name] = value

    def open(self):
        self.events.append(("open",))

    def close(self):
        self.events.append(("close",))


class FakeSerialModule:
    PARITY_NONE, STOPBITS_ONE, EIGHTBITS = "N", 1, 8
    last = None

    @classmethod
    def Serial(cls):
        cls.last = FakeSerial()
        return cls.last


class OpenCloseTests(unittest.TestCase):
    def _names(self, ser):
        return [e[1] if e[0] == "set" else e[0] for e in ser.events]

    def test_non_pico_dtr_and_rts_off_before_open(self):
        ser = T.open_port(FakeSerialModule, "COM7", False, timeout=2)
        self.assertEqual((ser.props["port"], ser.props["baudrate"], ser.props["timeout"], ser.props["parity"], ser.props["stopbits"], ser.props["bytesize"]), ("COM7", 115200, 2, "N", 1, 8))
        self.assertIs(ser.props["dtr"], False)
        self.assertIs(ser.props["rts"], False)
        names = self._names(ser)
        self.assertEqual(names[-1], "open")                          # alles vor open()
        self.assertNotIn("write_timeout", names)

    def test_pico_keeps_dtr_and_rts(self):
        ser = T.open_port(FakeSerialModule, "/dev/ttyACM0", True)
        self.assertNotIn("dtr", self._names(ser))
        self.assertNotIn("rts", self._names(ser))

    def test_rts_override_for_dyn_config(self):
        ser = T.open_port(FakeSerialModule, "COM7", True, rts_on=False, baudrate=9600, timeout=0.1, write_timeout=3)
        names = self._names(ser)
        self.assertNotIn("dtr", names)                               # Pico: DTR an
        self.assertIs(ser.props["rts"], False)                       # aber RTS aus
        self.assertEqual((ser.props["baudrate"], ser.props["timeout"], ser.props["write_timeout"]), (9600, 0.1, 3))

    def test_callbacks_around_open(self):
        order = []

        def before(ser):
            order.append(("before", [e[0] for e in ser.events].count("open")))

        def after(ser, millis):
            order.append(("after", [e[0] for e in ser.events].count("open"), millis >= 0))
        T.open_port(FakeSerialModule, "COM7", False, before_open=before, after_open=after)
        self.assertEqual(order, [("before", 0), ("after", 1, True)])

    def test_lines_off_rts_before_dtr(self):
        ser = FakeSerial()
        self.assertTrue(T.lines_off(ser))
        self.assertEqual([e[1] for e in ser.events], ["rts", "dtr"])  # nie DTR=0 bei RTS=1

    def test_lines_off_failure_is_reported_not_raised(self):
        class Stubborn:
            def __setattr__(self, name, value):
                raise OSError("Treiber")
        self.assertFalse(T.lines_off(Stubborn()))

    def test_close_port_non_pico(self):
        ser = FakeSerial()
        T.close_port(ser, False)
        self.assertEqual([e[1] if e[0] == "set" else e[0] for e in ser.events], ["rts", "dtr", "close"])

    def test_pulse_esp32_reset_order_and_hold(self):
        ser, sleeps = FakeSerial(), []
        T.pulse_esp32_reset(ser, 0.15, sleeps.append)
        self.assertEqual([e[1:] for e in ser.events], [("dtr", False), ("rts", True), ("rts", False)])   # DTR aus, RTS an, (Pause), RTS aus
        self.assertEqual(sleeps, [0.15])
        self.assertEqual(ser.events[1][0:2], ("set", "rts"))

    def test_make_port_does_not_open_and_open_prepared_keeps_rts(self):
        ser = T.make_port(FakeSerialModule, None, 9600, 0.2, 1)
        names = self._names(ser)
        self.assertNotIn("open", names)
        self.assertEqual((ser.props["port"], ser.props["baudrate"], ser.props["timeout"], ser.props["write_timeout"]), (None, 9600, 0.2, 1))
        ser.port = "COM7"
        T.open_prepared(ser, False, rts_on=True)                     # Erkennung: DTR aus, RTS bleibt (pyserial-Standard)
        tail = [e for e in ser.events if e[0] == "open" or e[1:2] == ("dtr",)]
        self.assertEqual([e[0] if e[0] == "open" else e[1:] for e in tail], [("dtr", False), "open"])
        self.assertNotIn(("set", "rts", False), ser.events)

    def test_nano_reset_pulse_like_excel(self):
        ser, sleeps, logged = FakeSerial(), [], []
        T.pulse_nano_reset(ser, 0.250, sleeps.append, logged.append)
        self.assertEqual([e[1:] for e in ser.events], [("rts", True), ("dtr", True), ("dtr", False)])   # RTS an, DTR an, (250 ms), DTR aus; RTS bleibt an
        self.assertEqual(sleeps, [0.25])
        self.assertEqual(logged, [ser])

    def test_nano_reset_rts_failure_is_only_logged_dtr_failure_goes_up(self):
        class RtsBroken(FakeSerial):
            def __setattr__(self, name, value):
                if name == "rts":
                    raise OSError("RTS")
                super().__setattr__(name, value)
        ser, sleeps, logged = RtsBroken(), [], []
        T.pulse_nano_reset(ser, 0.25, sleeps.append, logged.append)          # RTS-Fehler: weiter mit dem Puls, keine Protokollzeile
        self.assertEqual((sleeps, logged, [e[1:] for e in ser.events]), ([0.25], [], [("dtr", True), ("dtr", False)]))

        class DtrBroken(FakeSerial):
            def __setattr__(self, name, value):
                if name == "dtr":
                    raise OSError("DTR")
                super().__setattr__(name, value)
        with self.assertRaises(OSError):
            T.pulse_nano_reset(DtrBroken(), 0.25, lambda s: None)

    def test_close_port_pico_and_none(self):
        ser = FakeSerial()
        T.close_port(ser, True)
        self.assertEqual(ser.events, [("close",)])
        T.close_port(None, False)                                    # kein Fehler


class IdentSendTests(unittest.TestCase):
    """M07_COM_Port_New._Ident_Send_Now ohne Hauptverbindung: ~MLLIDENT wie die DCC-Befehle (Nano zweimal mit Pause je Zeichen, ESP32 und Pico einmal ganze Zeile)"""

    def _send(self, board, handshake):
        import proggen.M07_COM_Port_New as M07New
        import proggen.M30_Tools as M30
        port = FakePort()
        port.reset_input_buffer = lambda: None
        port.close = lambda: port.events.append(("close",))
        with mock.patch.object(M07New, "_Main_Connection", lambda p: (None, None)), mock.patch.object(M07New, "_Release_Main_Connection", lambda p: None), \
                mock.patch.object(M07New, "_Open_Serial", lambda p, b, t: port), mock.patch.object(M30, "Get_Platform_Bool", lambda key, name, silent=False: handshake):
            M07New._Ident_Send_Now("COM7", board, "~MLLIDENT 1")
        return port

    def test_nano_and_unknown_get_no_ident(self):
        # v1.35: MLLIDENT nur an ESP32 und Pico; der Nano bekommt nichts (auch wenn der Dialog kein Board liefert)
        for board in ("nano", None, ""):
            port = self._send(board, False)
            self.assertEqual(port.writes(), [], board)

    def test_esp32_and_pico_once_whole_line(self):
        for board in ("esp32", "pico"):
            port = self._send(board, True)
            self.assertEqual(port.writes(), [b"~MLLIDENT 1\n"], board)

    def test_ask_nano_twice_esp32_once(self):
        import proggen.M07_COM_Port_New as M07New
        import proggen.M30_Tools as M30
        for board, handshake, expected in (("nano", False, [bytes([c]) for c in b"~MLLINFO\n~MLLINFO\n"]), ("esp32", True, [b"~MLLINFO\n"])):
            port = FakePort()
            port.reset_input_buffer = lambda: None
            port.in_waiting = 0
            port.read = lambda n=1: b"~MLLINFO type=LICHTMASCHINE ver=1\n"
            with mock.patch.object(M30, "Get_Platform_Bool", lambda key, name, silent=False: handshake):
                result = M07New._Ask(port, "~MLLINFO", "~MLLINFO ", 1.0, None, board)
            self.assertEqual(port.writes(), expected, board)
            self.assertEqual(result.get("type"), "LICHTMASCHINE")

    def test_query_nano_info_sends_hash_question_and_hash_x_like_dcc(self):
        import proggen.M07_COM_Port_New as M07New
        import proggen.M30_Tools as M30
        port = FakePort()
        port.reset_input_buffer = lambda: None
        port.close = lambda: None
        port.in_waiting = 0
        answer = [b"#?LEDs_AutoProg Ver 3: Nano 3.6.0 Dec 13 2026 12:00:00,10\n"]
        port.read = lambda n=1: answer.pop() if answer and len(port.writes()) >= 4 else b""
        with mock.patch.object(M07New, "_Main_Connection", lambda p: (None, None)), mock.patch.object(M07New, "_Release_Main_Connection", lambda p: None), \
                mock.patch.object(M07New, "_Open_Serial", lambda p, b, t: port), mock.patch.object(M30, "Get_Platform_Bool", lambda key, name, silent=False: False):
            result = M07New.Query_Nano_Info("COM7", Timeout=2.0)
        self.assertIsNotNone(result)
        data = b"".join(port.writes())
        self.assertTrue(data.startswith(b"#?\r\n"))                      # nur einmal (die Schleife wartet auf die Antwort), Zeichen für Zeichen
        self.assertEqual(data.count(b"#?\r\n"), 1)
        self.assertTrue(data.endswith(b"#X\r\n#X\r\n"))                  # #X ohne Antwort: wie die DCC-Befehle zweimal
        self.assertTrue(all(len(w) == 1 for w in port.writes()))

    def test_item_repeat_override(self):
        nano, esp = T.Policy.for_board("AM328", False), T.Policy.for_board("ESP32", True)
        self.assertEqual((nano.item("p", "x\n").text, nano.item("p", "x\n", 1).text, nano.item("p", "x\n", 3).text, nano.item("p", "x\n", 0).text), ("x\nx\n", "x\n", "x\nx\nx\n", "x\n"))
        self.assertEqual((esp.item("p", "x\n").text, esp.item("p", "x\n", 2).text), ("x\n", "x\nx\n"))
        self.assertEqual((nano.item("p", "x").char_pause, esp.item("p", "x").char_pause), (0.005, 0.0))     # Pause je Zeichen bleibt die der Plattform

    def test_policy_for_board_name_table_when_platform_unreadable(self):
        import proggen.M30_Tools as M30

        def boom(*a, **k):
            raise RuntimeError("x")
        with mock.patch.object(M30, "Get_Platform_Bool", boom):
            self.assertEqual([T.policy_for_board_name(n).repeat for n in ("nano", "esp32", "ESP32", "pico", "PICO", None, "")], [2, 1, 1, 1, 1, 2, 2])
            self.assertTrue(T.policy_for_board_name("pico").dtr_on_open)
            self.assertFalse(T.policy_for_board_name("esp32").dtr_on_open)


class DetectArduinoSequenceTests(unittest.TestCase):
    """M07_COM_Port._DetectArduino_once: DTR aus vor open(), RTS an, DTR-Puls, danach die Verbindung wieder zu (der Reset-Puls der Nano-Erkennung bleibt erhalten)"""

    def _run(self, **fail):
        import proggen.M07_COM_Port as M07
        import mlpyproggen.Prog_Generator as PG

        class Ser(FakeSerial):
            is_open = False

            def open(self):
                if fail.get("open"):
                    raise OSError("belegt")
                object.__setattr__(self, "is_open", True)
                super().open()

            def close(self):
                object.__setattr__(self, "is_open", False)
                super().close()

            def __setattr__(self, name, value):
                if name == "dtr" and value is True and fail.get("pulse"):
                    raise OSError("DTR")
                super().__setattr__(name, value)

        class Module(FakeSerialModule):
            @classmethod
            def Serial(cls):
                cls.last = Ser()
                return cls.last
        sleeps = []
        old = PG.global_controller
        PG.global_controller = mock.Mock(spec=["arduino"], arduino=None)  # v1.02
        try:
            with mock.patch.object(M07, "serial", Module), mock.patch.object(M07, "Detect_Bootloader_Enabled", lambda: False), mock.patch.object(M07.time, "sleep", sleeps.append):
                result = M07._DetectArduino_once("COM7", 115200)
        finally:
            PG.global_controller = old
        return result, Module.last, sleeps

    def test_sequence(self):
        result, ser, sleeps = self._run()
        self.assertEqual(result, (1, None))
        steps = [e[1:] if e[0] == "set" else e[0] for e in ser.events if e[0] != "set" or e[1] in ("dtr", "rts", "port")]
        self.assertEqual(steps, [("port", None), ("port", "COM7"), ("dtr", False), "open", ("rts", True), ("dtr", True), ("dtr", False), "close"])
        self.assertIn(0.25, sleeps)                                  # 250 ms DTR-Puls
        self.assertEqual((ser.props["timeout"], ser.props["write_timeout"], ser.props["baudrate"]), (0.2, 1, 115200))

    def test_open_error_is_minus_one_and_pulse_error_minus_three(self):
        self.assertEqual(self._run(open=True)[0], (-1, None))
        self.assertEqual(self._run(pulse=True)[0], (-3, None))


class FineTimerTests(unittest.TestCase):
    def setUp(self):
        T._timer["done"] = False

    def tearDown(self):
        T._timer["done"] = False

    def test_noop_on_python_311_or_other_systems(self):
        with mock.patch.object(sys, "platform", "linux"):
            self.assertFalse(T.ensure_fine_timer())
        T._timer["done"] = False
        with mock.patch.object(sys, "platform", "win32"), mock.patch.object(sys, "version_info", (3, 13, 1, "final", 0)):
            self.assertFalse(T.ensure_fine_timer())

    def test_windows_python_310_sets_1ms_once(self):
        import ctypes
        winmm = mock.Mock()
        winmm.timeBeginPeriod.return_value = 0
        windll = mock.Mock(winmm=winmm)
        with mock.patch.object(sys, "platform", "win32"), mock.patch.object(sys, "version_info", (3, 10, 4, "final", 0)), \
                mock.patch.object(ctypes, "windll", windll, create=True), mock.patch("atexit.register") as register:
            self.assertTrue(T.ensure_fine_timer())
            self.assertFalse(T.ensure_fine_timer())                  # nur einmal je Programmlauf
        winmm.timeBeginPeriod.assert_called_once_with(1)
        register.assert_called_once_with(winmm.timeEndPeriod, 1)


class ConnectedDeviceTests(unittest.TestCase):
    """Die Sendepolicy richtet sich nach dem verbundenen Gerät (Startmeldung), das Board im Blatt ist der Rückfall"""

    def test_type_from_startmessage(self):
        f = T.connected_type_from_startmessage
        self.assertEqual(f("#?LEDs_AutoProg Ver 3: PICO 3.3.2 Dec 13 2026 12:00:00,10"), "PICO")
        self.assertEqual(f("LEDs_AutoProg Ver 3: ESP32 3.3.2 Dec 13 2026 12:00:00,10,10"), "ESP32")
        self.assertEqual(f("LEDs_AutoProg Ver 4: Type-3.3.2F5 FastLED 3.9.12 25.03.25 11:39,10"), "AM328")
        self.assertEqual(f("LEDs_AutoProg Ver 3: Nano 3.3.2 Dec 13 2026,10"), "AM328")
        for unknown in ("", None, "LEDs_AutoProg Ver 2: x,10", "nichts"):
            self.assertEqual(f(unknown), "", repr(unknown))

    def _policy(self, sheet_board, sheet_handshake, connected, table_handshake=None):
        import proggen.M30_Tools as M30
        import proggen.M02a_Public as M02a
        table = {"AM328": False, "ESP32": True, "PICO": True} if table_handshake is None else table_handshake
        with mock.patch.object(M30, "Get_Current_Platform_Bool", lambda name, silent=False: sheet_handshake), mock.patch.object(M02a, "Get_BoardTyp", lambda: sheet_board), \
                mock.patch.object(M30, "Get_Platform_Bool", lambda key, name, silent=False: table[key]):
            return T.current_policy(connected)

    def test_connected_device_beats_the_sheet(self):
        p = self._policy("ESP32", True, "AM328")                    # Blatt ESP32, verbunden ein Nano: sicher senden wie zum Nano
        self.assertEqual((p.repeat, p.char_pause, p.nano, p.dtr_on_open), (2, 0.005, True, False))
        p = self._policy("AM328", False, "PICO")                    # Blatt Nano, verbunden ein Pico: einmal, ganze Zeile
        self.assertEqual((p.repeat, p.char_pause, p.nano, p.pico), (1, 0.0, False, True))

    def test_sheet_is_the_fallback(self):
        p = self._policy("ESP32", True, "")
        self.assertEqual((p.repeat, p.char_pause), (1, 0.0))
        p = self._policy("AM328", False, "")
        self.assertEqual((p.repeat, p.char_pause), (2, 0.005))

    def test_connected_device_needs_no_readable_sheet(self):
        import proggen.M30_Tools as M30

        def boom(*a, **k):
            raise RuntimeError("keine Arbeitsmappe")
        T._warned["unreadable"] = False
        with mock.patch.object(M30, "Get_Current_Platform_Bool", boom), mock.patch.object(M30, "Get_Platform_Bool", lambda key, name, silent=False: key != "AM328"):
            with self.assertNoLogs(T.logger, level="WARNING"):
                p = T.current_policy("ESP32")
        self.assertEqual((p.repeat, p.char_pause), (1, 0.0))

    def test_mismatch_is_logged_once(self):
        T._logged_mismatch["last"] = None
        with self.assertLogs(T.logger, level="INFO") as cm:
            self._policy("ESP32", True, "AM328")
            self._policy("ESP32", True, "AM328")
        self.assertEqual(len([r for r in cm.records if "verbundenen Gerät" in r.getMessage()]), 1)
        self.assertIn("zweimal", cm.output[0])


class TypeMismatchTests(unittest.TestCase):
    """type_mismatch: Hinweis, wenn das verbundene Gerät nicht zum Typ im Blatt passt (webmobaledlib after_connect)"""

    def test_same_type_no_mismatch(self):
        for c, s in (("Nano", "Nano"), ("ESP32", "ESP32"), ("Pico", "Pico"), ("AM328", "Nano"), ("PICO", "Pico"), ("esp32", "ESP32")):
            self.assertFalse(T.type_mismatch(c, s), (c, s))

    def test_different_type_is_mismatch(self):
        for c, s in (("ESP32", "Nano"), ("Nano", "ESP32"), ("Pico", "ESP32"), ("AM328", "PICO"), ("Nano", "Pico")):
            self.assertTrue(T.type_mismatch(c, s), (c, s))

    def test_unknown_side_is_no_mismatch(self):
        self.assertFalse(T.type_mismatch("ESP32", ""))     # Typ im Blatt nicht eingetragen
        self.assertFalse(T.type_mismatch("", "Nano"))      # Gerät ohne Typangabe
        self.assertFalse(T.type_mismatch(None, None))


class StopReaderTests(unittest.TestCase):
    """Trennen: _stop_reader holt den Empfangsthread mit cancel_read sofort aus dem wartenden read() (vorher bis zu 2 s, das Zeitlimit des Lesens)"""

    class BlockingPort:
        """read(1) wartet wie pyserial mit timeout=2, bis ein Byte kommt oder cancel_read gerufen wird"""
        is_open = True
        portstr = "COMTEST"

        def __init__(self, cancelable=True):
            self.wake = threading.Event()
            self.cancelable = cancelable
            if not cancelable:
                self.cancel_read = None

        def read(self, size=1):
            self.wake.wait(2.0)
            self.wake.clear()
            return b""

        def cancel_read(self):
            self.wake.set()

    def _ctl(self, port):
        class Ctl(web_serial.SerialMixin):
            def __init__(self):
                self._serial_init()

            def getConfigData(self, key):
                return ""
        ctl = Ctl()
        ctl.arduino = port
        return ctl

    def test_stop_reader_returns_quickly(self):
        port = self.BlockingPort()
        ctl = self._ctl(port)
        ctl._start_reader()
        time.sleep(0.2)                                            # der Thread sitzt im read()
        start = time.time()
        ctl._stop_reader()
        self.assertLess(time.time() - start, 0.5)
        self.assertIsNone(ctl._rx_thread)

    def test_stop_reader_without_cancel_read_still_ends(self):
        port = self.BlockingPort(cancelable=False)                 # Port ohne cancel_read (TcpPort): endet mit dem Zeitlimit
        ctl = self._ctl(port)
        ctl._start_reader()
        time.sleep(0.2)
        ctl._stop_reader()
        self.assertIsNone(ctl._rx_thread)


class SerialMixinSendTests(unittest.TestCase):
    """Der echte SerialMixin sendet über den Sendethread mit der Policy der eingestellten Plattform"""

    def _ctl(self, leds=344):
        class Ctl(web_serial.SerialMixin):
            def __init__(self):
                self._serial_init()
                self.maxled = leds

            def getConfigData(self, key):
                return ""

            def setConfigData(self, key, value):
                pass

            def set_connectstatusmessage(self, text, fg="black"):
                pass

            def get_maxLEDcnt(self):
                return self.maxled
        return Ctl()

    def _send(self, board, handshake, message="@1 1\n", servo=False, leds=344, extra_pause=0.0):
        import proggen.M30_Tools as M30
        import proggen.M02a_Public as M02a
        ctl = self._ctl(leds)
        port = FakePort()
        ctl.arduino = port
        with mock.patch.object(M30, "Get_Current_Platform_Bool", lambda name, silent=False: handshake), mock.patch.object(M02a, "Get_BoardTyp", lambda: board), \
                mock.patch.object(T, "ensure_fine_timer", lambda: False):
            if servo:
                ctl.send_to_ARDUINO_servo(message, extra_pause=extra_pause)
            else:
                ctl.send_to_ARDUINO(message)
            deadline = time.time() + 5
            while time.time() < deadline and not (ctl.tx_idle() and port.events):
                time.sleep(0.005)
        ctl._tx_queue.put(None)                                      # Sendethread beenden
        return port

    def test_nano_general_twice_char_by_char(self):
        port = self._send("AM328", False)
        self.assertEqual(port.writes(), [bytes([c]) for c in b"@1 1\n@1 1\n"])

    def _send_connected(self, sheet_board, sheet_handshake, startmessage, servo=False, message="@1 1\n"):
        import proggen.M30_Tools as M30
        import proggen.M02a_Public as M02a
        ctl = self._ctl()
        port = FakePort()
        ctl.arduino = port
        ctl.ARDUINO_startmessage = startmessage
        with mock.patch.object(M30, "Get_Current_Platform_Bool", lambda name, silent=False: sheet_handshake), mock.patch.object(M02a, "Get_BoardTyp", lambda: sheet_board), \
                mock.patch.object(M30, "Get_Platform_Bool", lambda key, name, silent=False: key != "AM328"), mock.patch.object(T, "ensure_fine_timer", lambda: False):
            (ctl.send_to_ARDUINO_servo if servo else ctl.send_to_ARDUINO)(message)
            deadline = time.time() + 5
            while time.time() < deadline and not (ctl.tx_idle() and port.events):
                time.sleep(0.005)
        ctl._tx_queue.put(None)
        return port

    def test_sheet_esp32_but_nano_connected_sends_like_nano(self):
        port = self._send_connected("ESP32", True, "#?LEDs_AutoProg Ver 3: Nano 3.3.2 Dec 13 2026,10")
        self.assertEqual(port.writes(), [bytes([c]) for c in b"@1 1\n@1 1\n"])            # zweimal, Zeichen für Zeichen: der Nano verliert nichts

    def test_sheet_nano_but_pico_connected_sends_whole_line(self):
        port = self._send_connected("AM328", False, "#?LEDs_AutoProg Ver 3: PICO 3.3.2 Dec 13 2026,10")
        self.assertEqual(port.writes(), [b"@1 1\n"])

    def test_servo_sheet_esp32_but_nano_connected_goes_bytewise_with_flush(self):
        message = "#L1 64 0 0 1\n"
        port = self._send_connected("ESP32", True, "#?LEDs_AutoProg Ver 3: Nano 3.3.2 Dec 13 2026,10", servo=True, message=message)
        self.assertEqual(port.writes(), [bytes([c]) for c in (message * 2).encode()])
        self.assertEqual(port.events.count(("flush",)), len(message) * 2)

    def test_no_startmessage_uses_the_sheet(self):
        self.assertEqual(self._send_connected("ESP32", True, "").writes(), [b"@1 1\n"])

    def test_nano_repeat_override_sends_once(self):
        import proggen.M30_Tools as M30
        import proggen.M02a_Public as M02a
        ctl = self._ctl()
        port = FakePort()
        ctl.arduino = port
        with mock.patch.object(M30, "Get_Current_Platform_Bool", lambda name, silent=False: False), mock.patch.object(M02a, "Get_BoardTyp", lambda: "AM328"), \
                mock.patch.object(T, "ensure_fine_timer", lambda: False):
            ctl.send_to_ARDUINO("#?\n", repeat=1)
            deadline = time.time() + 5
            while time.time() < deadline and not (ctl.tx_idle() and port.events):
                time.sleep(0.005)
        ctl._tx_queue.put(None)
        self.assertEqual(port.writes(), [bytes([c]) for c in b"#?\n"])         # einmal, aber weiter Zeichen für Zeichen mit Pause

    def test_esp32_general_once_whole_line(self):
        self.assertEqual(self._send("ESP32", True).writes(), [b"@1 1\n"])

    def test_pico_general_once_whole_line(self):
        self.assertEqual(self._send("PICO", True).writes(), [b"@1 1\n"])

    def test_nano_servo_twice_bytewise_with_flush(self):
        message = "#L1 64 0 0 1\n"
        start = time.time()
        port = self._send("AM328", False, message, servo=True)
        self.assertEqual(port.writes(), [bytes([c]) for c in (message * 2).encode()])
        self.assertEqual(port.events.count(("flush",)), len(message) * 2)
        self.assertGreaterEqual(time.time() - start, 0.013)          # 344 LEDs: DynamicSleep 13 ms

    def test_esp32_servo_once_whole_line_no_pause(self):
        start = time.time()
        port = self._send("ESP32", True, "#L1 64 0 0 1\n", servo=True)
        self.assertEqual(port.events, [("write", b"#L1 64 0 0 1\n")])
        self.assertLess(time.time() - start, 0.5)

    def test_write_error_closes_the_connection(self):
        import proggen.M30_Tools as M30
        import proggen.M02a_Public as M02a
        ctl = self._ctl()

        class Broken(FakePort):
            def write(self, data):
                raise OSError("Gerät entfernt")
        closed = []
        ctl.arduino = Broken()
        ctl.close_arduino_connection_after_write_error = lambda expected_port=None, lock_timeout=1.0: closed.append(expected_port)
        with mock.patch.object(M30, "Get_Current_Platform_Bool", lambda name, silent=False: True), mock.patch.object(M02a, "Get_BoardTyp", lambda: "ESP32"), \
                mock.patch.object(T, "ensure_fine_timer", lambda: False):
            with self.assertLogs(web_serial.logger, level="INFO"):
                ctl.send_to_ARDUINO("@1 1\n")
                deadline = time.time() + 5
                while time.time() < deadline and not closed:
                    time.sleep(0.005)
        ctl._tx_queue.put(None)
        self.assertEqual(closed, [ctl.arduino])
        self.assertTrue(ctl.send_error)

    def test_names_stay_importable_from_web_serial(self):
        self.assertIs(web_serial.PORT_ACCESS_LOCK, T.PORT_ACCESS_LOCK)
        self.assertEqual(web_serial.TX_QUEUE_MAX, T.TX_QUEUE_MAX)
        self.assertIs(web_serial.signal_text, T.signal_text)
        self.assertIs(web_serial.esp32_reset_hint, T.esp32_reset_hint)


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    unittest.main(verbosity=2)
