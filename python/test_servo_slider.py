# Datei-Version: 1.10 (2027-01-01) - test_servo_slider.py
# ----------------------------------------------------------------------------------------------
# Name:           test_servo_slider.py
# Path:           test_servo_slider.py
# Version:        1.10
# Last Update:    2027-01-01
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.10  2027-01-01  Issue 600: vor der Servo-Auswahl geht Wert 0 mit Pause hinaus (web_servotest 2.23); Tests fuer die Reihenfolge, Zaehlungen angepasst. Zeilen mit '# v1.10'
#   1.09  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.09'
#   1.08  2026-12-15  Byte für Byte oder ganze Zeile folgt dem Plattform-Parameter ServoBytewise (serial_transport 1.01, web_serial 1.42): die Tests setzen dazu die Sendepolicy (_send_policy). Zeilen mit '# v1.08'
#   1.00  2026-11-28  Neu: Regler der Seite Servo Einstellungen sendet nur die neueste Position, mit der normalen Pause, ohne Stau (web_servotest 2.12)
#   1.01  2026-11-28  Anschluss ueber 2 / unter 0 geht zur naechsten / vorigen LED Nummer (web_servotest 2.13)
#   1.02  2026-11-28  Mit echtem NiceGUI (Client, ui.number): nach dem Weiterschalten geht der neue Anschluss (0 bzw. 2) an den Browser, nicht 3 oder -1 (web_servotest 2.14)
#   1.03  2026-11-28  Tasten < und > gedrueckt halten: weiterlaufen, Stufen, Endpunkt, Loslassen; Knopf-Ereignisse mit echtem NiceGUI (web_servotest 2.15)
#   1.04  2026-11-28  Alle Servo-Nachrichten ueber send_to_ARDUINO_servo; kein Stau beim Konfigurieren und Wackeln; Abbrechen/Verlassen leeren die Warteschlange; servo_send_mode und Sendethread von web_serial wie im Excel-Dialog (web_servotest 2.16, web_serial 1.35)
#   1.05  2026-11-30  Version 5.85: Tests fuer Nachrichtenform (Excel-Schreibweise), Keep-Alive, Wechsel der LED Nummer, Obergrenze der Sendewarteschlange, Nano Byte fuer Byte und das Pendeln bei der Geschwindigkeit (web_servotest 2.19, web_serial 1.37)
#   1.06  2026-11-30  Version 5.85: Hilfetexte der Pfeiltasten mit Information zum Halten: Geschwindigkeit (stark verlangsamen, verlangsamen, beschleunigen, stark beschleunigen) und Position, Uebersetzungen (web_servotest 2.20)
#   1.07  2026-12-13  serial_transport 1.00 / web_serial 1.40: Pause nach der Servo-Nachricht beim Nano wie VBA gerundet (344 LEDs: 13 statt 12 ms), Sendewarteschlange mit TxItem (after_pause statt Index 4). Zeilen mit '# v1.07'
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_servo_slider.py

Prueft mit dem echten ServoModel (web_servotest.py) und einem Ersatz-Controller mit Sendewarteschlange:
  * eine Reglerbewegung bei leerer Warteschlange geht sofort hinaus, mit send_to_ARDUINO (normale Pause), nicht mit send_to_ARDUINO_servo,
  * viele Bewegungen, waehrend die vorige Nachricht unterwegs ist, ergeben genau eine Nachricht mit der neuesten Position (kein Stau),
  * die Befehle zum Konfigurieren und das Waehlen des Servos gehen weiter mit send_to_ARDUINO_servo,
  * Verlassen der Seite verwirft eine wartende Position; beim Konfigurieren (min_max_active) wird keine Reglerposition gesendet,
  * die Zeitgeber der Seite werden gemeinsam ein- und ausgeschaltet (build mit MagicMock statt nicegui)."""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from _web import web_servotest as S1  # noqa: E402


class FakeCtrl:
    """Sendewarteschlange: busy = die vorige Nachricht ist noch unterwegs"""

    def __init__(self):
        self.max_ledcnt_list = ["20"]
        self.config = {}
        self.normal, self.servo = [], []
        self.servo_pauses = []  # 1.05
        self.busy = False
        self.cleared = 0
        self.mobaledlib_version = 2

    def getConfigData(self, key):
        return self.config.get(key, "")

    def setConfigData(self, key, value):
        self.config[key] = value

    def SaveConfigData(self):
        pass

    def get_lednum_offset_for_channel(self, channel):
        return 0

    def tx_idle(self):
        return not self.busy

    def send_to_ARDUINO(self, message):
        self.normal.append(message)

    def send_to_ARDUINO_servo(self, message, extra_pause=0.0):  # 1.05
        self.servo.append(message)
        self.servo_pauses.append(extra_pause)  # 1.05

    def clear_tx_queue(self):
        self.cleared += 1
        return 0

    def ARDUINO_begin_direct_mode(self):
        pass

    def ARDUINO_end_direct_mode(self):
        pass

    def is_connection_open(self):
        return True


def position_of(message):
    return int(message.split()[1], 16)                    # '#L1 7c 0 0 1' (Excel-Schreibweise) -> Anschluss 0


class SliderTests(unittest.TestCase):
    def setUp(self):
        self.ctrl = FakeCtrl()
        self.m = S1.ServoModel(self.ctrl)

    def test_idle_sends_at_once_with_normal_pause(self):
        msg = self.m.set_position(150)
        self.assertIsNotNone(msg)
        self.assertEqual(self.ctrl.servo, [msg])                  # 1.04: wie im Excel-Dialog ueber send_to_ARDUINO_servo
        self.assertEqual(self.ctrl.normal, [])
        self.assertEqual(position_of(msg), 150)

    def test_busy_only_latest_position(self):
        self.ctrl.busy = True
        for p in range(100, 160, 5):
            self.assertIsNone(self.m.set_position(p))
        self.assertEqual(self.ctrl.servo, [])
        self.assertIsNone(self.m.send_pending_position())        # noch unterwegs: nichts
        self.ctrl.busy = False
        msg = self.m.send_pending_position()
        self.assertEqual(position_of(msg), 155)
        self.assertEqual(len(self.ctrl.servo), 1)
        self.assertIsNone(self.m.send_pending_position())        # schon gesendet: nichts mehr

    def test_slider_stops_wiggle(self):
        self.m.start_wig()
        self.assertGreater(self.m.wig_count, 0)
        self.m.set_position(130)
        self.assertEqual(self.m.wig_count, 0)

    def test_select_and_config_keep_servo_pause(self):
        self.m.send_select_current_module()
        self.m.send_value_to_current(S1.SRV_MIN_MAX)
        self.assertEqual(len(self.ctrl.servo), 3)                  # v1.10: 0, Auswahl, 240
        self.assertEqual(self.ctrl.normal, [])

    def test_select_is_a_jump_from_0(self):  # v1.10
        """Issue 600: die Firmware nimmt die Auswahl nur als Sprung an; vorher 0 mit Pause, auch wenn der Regler am Ende steht"""  # v1.10
        for module, value in S1.SRV_SEL_LED.items():  # v1.10
            self.ctrl.servo.clear()  # v1.10
            self.ctrl.servo_pauses.clear()  # v1.10
            self.m.module = module  # v1.10
            self.m.position = S1.SERVO_SCALE_MAX  # v1.10
            self.m.send_select_current_module()  # v1.10
            zero = [0, 0, 0]  # v1.10
            select = [0, 0, 0]  # v1.10
            select[module] = value  # v1.10
            led = "#L{:X} ".format(self.m.get_current_address())  # v1.10
            expected = [led + " ".join("{:X}".format(v) for v in zero) + " 1\n",  # v1.10
                        led + " ".join("{:X}".format(v) for v in select) + " 1\n"]  # v1.10
            self.assertEqual(self.ctrl.servo, expected)  # v1.10
            self.assertEqual(self.ctrl.servo_pauses, [S1.SRV_WAIT_TIME_CMD, 0.0])  # v1.10: Pause nach der 0, damit sie bei der LED ankommt

    def test_leave_drops_pending(self):
        self.ctrl.busy = True
        self.m.set_position(140)
        self.m.leave(quiet=True)
        self.ctrl.busy = False
        self.assertIsNone(self.m.send_pending_position())

    def test_no_slider_during_config(self):
        self.ctrl.busy = True
        self.m.set_position(140)
        self.m.min_max_active = True
        self.ctrl.busy = False
        self.assertIsNone(self.m.send_pending_position())

    def test_constants(self):
        self.assertEqual(S1.SERVO_RATE, 0.05)
        self.assertEqual(S1.POSITION_TICK, 0.05)
        self.assertEqual(S1.TICK, 0.1)                           # Pfeiltasten und Wackeln unveraendert


class QueueTests(unittest.TestCase):
    """Kein Stau beim Konfigurieren und Wackeln; Abbrechen, Speichern, Konfigurieren und Verlassen leeren die Warteschlange (Tester-Log: Minuten Verzoegerung)"""

    def setUp(self):
        self.ctrl = FakeCtrl()
        self.clock = Clock()
        self.m = S1.ServoModel(self.ctrl, now=self.clock, sleep=self._sleep)

    async def _sleep(self, seconds):
        return None

    def test_config_timer_waits_for_empty_queue(self):
        self.m.min_max_active = True
        self.ctrl.busy = True
        for _ in range(50):
            self.assertIsNone(self.m.on_timer())
        self.assertEqual(self.ctrl.servo, [])
        self.ctrl.busy = False
        self.assertIsNotNone(self.m.on_timer())
        self.assertEqual(len(self.ctrl.servo), 1)

    def test_wiggle_waits_for_empty_queue(self):
        self.m.start_wig()
        sent = len(self.ctrl.servo)
        count = self.m.wig_count
        self.ctrl.busy = True
        self.clock.t += 5
        self.assertIsNone(self.m.on_timer())
        self.assertEqual((len(self.ctrl.servo), self.m.wig_count), (sent, count))   # nichts gesendet, kein Schritt verloren
        self.ctrl.busy = False
        self.m.on_timer()
        self.assertEqual(len(self.ctrl.servo), sent + 1)

    def test_cancel_and_save_and_set_min_clear_queue(self):
        import asyncio
        asyncio.run(self.m.set_min())
        self.assertEqual(self.ctrl.cleared, 1)
        asyncio.run(self.m.cancel_config())
        self.assertEqual(self.ctrl.cleared, 2)
        asyncio.run(self.m.set_min())
        asyncio.run(self.m.save())
        self.assertEqual(self.ctrl.cleared, 4)

    def test_leave_clears_queue_first(self):
        order = []
        self.ctrl.clear_tx_queue = lambda: order.append("clear")
        self.ctrl.send_to_ARDUINO_servo = lambda msg: order.append("servo")
        self.ctrl.ARDUINO_end_direct_mode = lambda: order.append("end")
        self.m.tab_selected()
        order.clear()
        self.m.leave()
        self.assertEqual(order, ["clear", "servo", "end"])


class SerialServoSendTests(unittest.TestCase):
    """web_serial: servo_send_mode und Sendethread wie im Excel-Dialog Servo Test (SendMLLCommandEx mit Pause 0, DynamicSleep nur beim Nano)"""

    def _ctl(self, leds=344):
        from _web import web_serial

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

    def _mode(self, board, handshake, leds=344):
        import proggen.M30_Tools as M30
        import proggen.M02a_Public as M02a
        with mock.patch.object(M30, "Get_Current_Platform_Bool", lambda name, silent=False: handshake), \
                mock.patch.object(M02a, "Get_BoardTyp", lambda: board):
            return self._ctl(leds).servo_send_mode()

    def test_esp32_once_without_pause(self):
        self.assertEqual(self._mode("ESP32", True), (1, 0.0))

    def test_pico_once_without_pause(self):
        self.assertEqual(self._mode("PICO", True), (1, 0.0))

    def test_nano_twice_with_pause_after(self):
        repeat, after = self._mode("AM328", False, leds=344)
        self.assertEqual(repeat, 2)
        self.assertAlmostEqual(after, 0.013)                      # ((344 * 33) + 500) / 1000 = 11,852: VBA rundet beim Zuweisen an Integer auf 12, dann Sleep + 1 ms  # v1.07 (vorher 0.012: abgeschnitten)
        self.assertAlmostEqual(self._mode("AM328", False, leds=20)[1], 0.002)

    def test_unknown_platform_like_nano(self):
        import proggen.M30_Tools as M30

        def boom(*a, **k):
            raise RuntimeError("keine Arbeitsmappe")
        with mock.patch.object(M30, "Get_Current_Platform_Bool", boom):
            self.assertEqual(self._ctl(20).servo_send_mode(), (2, 0.002))

    def test_tx_thread_writes_whole_line(self):
        import time

        class Port:
            is_open = True

            def __init__(self):
                self.writes = []

            def write(self, data):
                self.writes.append(data)
        ctl = self._ctl()
        port = Port()
        ctl.arduino = port
        from serial_transport import Policy  # v1.08
        with mock.patch.object(type(ctl), "servo_send_mode", lambda self: (2, 0.0)), mock.patch.object(type(ctl), "_send_policy", lambda self: Policy.for_board("ESP32", True)):  # v1.08: ganze Zeile (ServoBytewise false)
            start = time.time()
            ctl.send_to_ARDUINO_servo("#L 0001 00 6e 00 01\n")
            for _ in range(200):
                if ctl.tx_idle() and port.writes:
                    break
                time.sleep(0.005)
            elapsed = time.time() - start
        self.assertEqual(port.writes, [b"#L 0001 00 6e 00 01\n#L 0001 00 6e 00 01\n"])   # eine Schreiboperation, zweimal die Zeile (Nano)
        self.assertLess(elapsed, 0.5)                             # vorher: 21 Zeichen * 68,8 ms = 1,4 s

    def test_clear_tx_queue(self):
        ctl = self._ctl()
        for n in range(5):
            ctl._tx_queue.put(("p", "x%d" % n, False))
        self.assertEqual(ctl.clear_tx_queue(), 5)
        self.assertTrue(ctl._tx_queue.empty())


class ExcelDialogTests(unittest.TestCase):  # 1.05
    """Wie der Excel-Dialog 3.6.0: Nachrichtenform, Keep-Alive, Wert 0 an die vorige LED Nummer beim Wechsel"""

    def setUp(self):
        self.ctrl = FakeCtrl()
        self.m = S1.ServoModel(self.ctrl)

    def test_message_format_like_excel(self):
        self.assertEqual(self.m.send_value(1, 0, 100), "#L1 64 0 0 1\n")
        self.assertEqual(self.m.send_value(18, 1, 255), "#L12 0 FF 0 1\n")
        self.assertEqual(self.m.send_value(0x15E, 2, 0xE1), "#L15E 0 0 E1 1\n")

    def test_keep_alive_uses_servo_path(self):
        self.assertEqual(self.m.send_keep_alive(), "#L 0 0 0 0 0\n")
        self.assertEqual(self.ctrl.servo, ["#L 0 0 0 0 0\n"])
        self.assertEqual(self.ctrl.normal, [])

    def test_keep_alive_waits_while_busy(self):
        self.ctrl.busy = True
        self.assertIsNone(self.m.send_keep_alive())
        self.assertEqual(self.ctrl.servo, [])

    def test_address_change_sets_previous_servo_to_zero_with_pause(self):
        self.m.address_changed(3)                                 # erster Aufruf: keine vorige LED Nummer
        self.assertEqual(self.ctrl.servo[:2], ["#L3 0 0 0 1\n", "#L3 E1 0 0 1\n"])   # v1.10: nur 0 und Auswahl an die neue LED
        self.assertEqual(self.ctrl.servo_pauses[:2], [S1.SRV_WAIT_TIME_CMD, 0.0])   # v1.10: Pause nach der 0 vor der Auswahl
        self.ctrl.servo.clear()
        self.ctrl.servo_pauses.clear()
        self.m.address_changed(5)
        self.assertEqual(self.ctrl.servo[0], "#L3 0 0 0 1\n")        # LED 3, Anschluss 0, Wert 0
        self.assertEqual(self.ctrl.servo_pauses[0], S1.SRV_WAIT_TIME_CMD)   # Sleep SRV_WAIT_TIME_CMD nach dieser Nachricht
        self.assertTrue(self.ctrl.servo[1].startswith("#L5 "))     # danach der neue Servo
        self.assertEqual(self.ctrl.cleared, 0)                    # Warteschlange war leer

    def test_entering_the_page_does_not_clear_start_commands(self):
        self.m.tab_selected()
        self.m.leave()
        self.ctrl.cleared = 0
        self.ctrl.busy = True                                     # die Startbefehle des Direktmodus warten noch
        self.m.tab_selected()
        self.assertEqual(self.ctrl.cleared, 0)                    # beim Betreten wird nichts verworfen

    def test_address_change_clears_stale_queue_first(self):
        self.m.address_changed(3)
        self.ctrl.busy = True                                     # es wartet noch etwas
        self.m.address_changed(4)
        self.assertEqual(self.ctrl.cleared, 1)                    # vorher geleert: Pausen stapeln sich nie


class SpeedDemoTests(unittest.TestCase):  # 1.05
    """Geschwindigkeit einstellen: ohne Tastendruck pendelt der Servo selbst zwischen min und max"""

    def setUp(self):
        self.ctrl = FakeCtrl()
        self.m = S1.ServoModel(self.ctrl)
        self.m.prog_step = 3
        self.m.min_max_active = True

    def values(self, n):
        out = []
        for _ in range(n):
            self.m.on_timer()
            out.append(self.m.min_max_value)
        return out

    def test_alternates_100_and_101_without_key(self):
        # die Firmware ruft readSpeed (Wipe) nur bei geaendertem Wert auf; 100 und 101 sind beide "keine Taste"
        self.assertEqual(self.values(6), [101, 100, 101, 100, 101, 100])

    def test_waits_for_busy_queue(self):
        self.ctrl.busy = True
        self.m.on_timer()
        self.assertEqual(self.ctrl.servo, [])

    def test_key_has_priority(self):
        self.m.arrow_press("minus1")
        self.m.on_timer()
        self.assertLess(self.m.min_max_value, 100)
        self.assertEqual(self.m.active_button, -1)

    def test_no_sweep_in_min_max_steps(self):
        self.m.prog_step = 1
        self.assertEqual(self.values(5), [S1.SRV_POS_DEFAULT] * 5)


class ServoQueueLimitTests(unittest.TestCase):  # 1.05
    """web_serial: die Sendewarteschlange hat eine Obergrenze fuer Werte-Nachrichten"""

    def _ctl(self):
        return SerialServoSendTests()._ctl(20)

    def test_values_are_trimmed_newest_wins(self):
        from _web import web_serial
        ctl = self._ctl()
        for n in range(web_serial.TX_QUEUE_MAX + 15):
            ctl._tx_queue.put(("p", "#L%X %X 0 0 1\n" % (1, n), False))
            ctl._trim_tx_queue("#L1 %X 0 0 1\n" % (n + 1))
        self.assertLessEqual(ctl._tx_queue.qsize(), web_serial.TX_QUEUE_MAX)
        newest = [item[1] for item in list(ctl._tx_queue.queue)][-1]
        self.assertEqual(newest, "#L1 %X 0 0 1\n" % (web_serial.TX_QUEUE_MAX + 14))

    def test_commands_are_never_dropped(self):
        from _web import web_serial
        ctl = self._ctl()
        for n in range(web_serial.TX_QUEUE_MAX + 5):
            ctl._tx_queue.put(("p", "@%d 1 1\n" % n, False))
        self.assertEqual(ctl._trim_tx_queue("#L1 64 0 0 1\n"), 0)
        self.assertEqual(ctl._tx_queue.qsize(), web_serial.TX_QUEUE_MAX + 5)

    def test_no_trim_for_commands(self):
        from _web import web_serial
        ctl = self._ctl()
        for n in range(web_serial.TX_QUEUE_MAX + 5):
            ctl._tx_queue.put(("p", "#L1 %X 0 0 1\n" % n, False))
        self.assertEqual(ctl._trim_tx_queue("#X\n"), 0)           # ein Befehl darf nichts verdraengen

    def test_extra_pause_added_to_after(self):
        ctl = self._ctl()
        ctl.arduino = object()
        with mock.patch.object(ctl, "_ensure_tx_thread", lambda: None),                 mock.patch.object(type(ctl), "servo_send_mode", lambda self: (2, 0.002)):
            ctl.send_to_ARDUINO_servo("#L1 64 0 0 1\n", extra_pause=0.2)
        item = ctl._tx_queue.get_nowait()
        self.assertAlmostEqual(item.after_pause, 0.202)  # v1.07 (TxItem statt Tupel)


class NanoByteWiseTests(unittest.TestCase):  # 1.05
    """Servo-Nachrichten zum Nano gehen Byte fuer Byte hinaus (wie WriteFile je Byte in Excel), zum ESP32 als ganze Zeile"""

    class Port:
        is_open = True

        def __init__(self):
            self.writes, self.flushes = [], 0

        def write(self, data):
            self.writes.append(data)

        def flush(self):
            self.flushes += 1

    def _send(self, mode):
        import time
        ctl = SerialServoSendTests()._ctl(20)
        port = self.Port()
        ctl.arduino = port
        text = '#L1 64 0 0 1' + chr(10)
        from serial_transport import Policy  # v1.08
        policy = Policy.for_board("AM328", False) if mode[1] > 0 else Policy.for_board("ESP32", True)  # v1.08: Nano (ServoBytewise true) oder ESP32 (false)
        with mock.patch.object(type(ctl), 'servo_send_mode', lambda self: mode), mock.patch.object(type(ctl), '_send_policy', lambda self: policy):  # v1.08
            ctl.send_to_ARDUINO_servo(text)
            for _ in range(400):
                if ctl.tx_idle() and port.writes:
                    break
                time.sleep(0.005)
        return port, text

    def test_nano_writes_single_bytes(self):
        port, text = self._send((2, 0.002))
        self.assertEqual(len(port.writes), 2 * len(text))          # zweimal, jedes Byte einzeln
        self.assertTrue(all(len(w) == 1 for w in port.writes))
        self.assertEqual(b''.join(port.writes), (text * 2).encode())
        self.assertEqual(port.flushes, 2 * len(text))              # jedes Byte bis zum Ende der Uebertragung

    def test_esp32_writes_whole_line(self):
        port, text = self._send((1, 0.0))
        self.assertEqual(port.writes, [text.encode()])


class ModuleWrapTests(unittest.TestCase):
    """Anschluss: Pfeil hoch bei 2 -> naechste LED Nummer, Anschluss 0; Pfeil runter bei 0 -> vorige LED Nummer, Anschluss 2 (20 LEDs: 0 bis 19)"""

    def setUp(self):
        self.ctrl = FakeCtrl()
        self.m = S1.ServoModel(self.ctrl)

    def test_up_from_2(self):
        self.m.address, self.m.module = 5, 2
        self.m.module_changed(3)
        self.assertEqual((self.m.address, self.m.module), (6, 0))
        self.assertEqual((self.ctrl.config["ServoAddress"], self.ctrl.config["ServoChannel"]), (6, 0))
        self.assertTrue(self.ctrl.servo[0].startswith("#L6 "))                # neuer Servo gewaehlt

    def test_up_at_last_led(self):
        self.m.address, self.m.module = 19, 2
        self.m.module_changed(3)
        self.assertEqual((self.m.address, self.m.module), (19, 2))

    def test_down_from_0(self):
        self.m.address, self.m.module = 5, 0
        self.m.module_changed(-1)
        self.assertEqual((self.m.address, self.m.module), (4, 2))

    def test_down_at_led_0(self):
        self.m.address, self.m.module = 0, 0
        self.m.module_changed(-1)
        self.assertEqual((self.m.address, self.m.module), (0, 0))

    def test_normal_steps(self):
        self.m.address, self.m.module = 5, 0
        self.m.module_changed(1)
        self.assertEqual((self.m.address, self.m.module), (5, 1))

    def test_field_allows_minus1_and_3(self):
        fake = mock.MagicMock()
        with mock.patch.dict(sys.modules, {"nicegui": fake}):
            S1.build(FakeCtrl())
        channel = [c for c in fake.ui.number.call_args_list if c.kwargs.get("label") == "Anschluss"][0]
        self.assertEqual((channel.kwargs["min"], channel.kwargs["max"]), (-1, 3))

    def test_translation(self):
        from _web import web_i18n as I
        for n in range(1, 7):
            with I.use_language(n):
                self.assertNotEqual(I.tr(S1.TEXT_MODULE_WRAP), S1.TEXT_MODULE_WRAP, "Sprache %d" % n)


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


class HoldTests(unittest.TestCase):
    """Tasten < und > neben dem Regler gedrueckt halten (HOLD_STAGES: ab 0,4 s 1, ab 1,5 s 2, ab 3 s 5 Schritte je Takt)"""

    def setUp(self):
        self.ctrl = FakeCtrl()
        self.clock = Clock()
        self.m = S1.ServoModel(self.ctrl, now=self.clock)
        self.m.position = 100

    def ticks(self, seconds):
        n = int(round(seconds / S1.POSITION_TICK))
        for _ in range(n):
            self.clock.t += S1.POSITION_TICK
            self.m.hold_tick()

    def test_click_is_one_step(self):
        self.m.hold_press(1)
        self.m.hold_release(1)
        self.ticks(1.0)
        self.assertEqual(self.m.position, 101)

    def test_first_pause(self):
        self.m.hold_press(1)
        self.ticks(0.35)
        self.assertEqual(self.m.position, 101)

    def test_stages(self):
        self.assertEqual(S1.HOLD_STAGES, ((0.4, 1), (1.5, 2), (3.0, 5)))
        self.m.hold_press(-1)
        self.clock.t += 0.5
        self.assertEqual(self.m.hold_step_size(), 1)
        self.clock.t += 1.1
        self.assertEqual(self.m.hold_step_size(), 2)
        self.clock.t += 1.5
        self.assertEqual(self.m.hold_step_size(), 5)

    def test_runs_and_stops_on_release(self):
        self.m.hold_press(1)
        self.ticks(1.0)
        moved = self.m.position
        self.assertGreater(moved, 105)
        self.m.hold_release(1)
        self.ticks(1.0)
        self.assertEqual(self.m.position, moved)

    def test_stops_at_end(self):
        self.m.hold_press(1)
        self.ticks(10.0)
        self.assertEqual(self.m.position, S1.SERVO_SCALE_MAX)
        self.assertEqual(self.m.hold_direction, 0)
        self.m.position = S1.SERVO_SCALE_MIN + 3
        self.m.hold_press(-1)
        self.ticks(10.0)
        self.assertEqual(self.m.position, S1.SERVO_SCALE_MIN)

    def test_release_of_other_key_ignored(self):
        self.m.hold_press(1)
        self.m.hold_release(-1)
        self.assertEqual(self.m.hold_direction, 1)

    def test_not_during_config_and_leave_stops(self):
        self.m.min_max_active = True
        self.assertIsNone(self.m.hold_press(1))
        self.assertEqual(self.m.position, 100)
        self.m.min_max_active = False
        self.m.hold_press(1)
        self.m.leave(quiet=True)
        self.assertEqual(self.m.hold_direction, 0)

    def test_sends_latest_without_backlog(self):
        self.ctrl.busy = True
        self.m.hold_press(1)
        self.ticks(2.0)
        self.assertEqual(self.ctrl.normal, [])
        self.ctrl.busy = False
        msg = self.m.send_pending_position()
        self.assertEqual(position_of(msg), self.m.position)

    def test_translation(self):
        from _web import web_i18n as I
        for n in range(1, 7):
            with I.use_language(n):
                self.assertNotEqual(I.tr(S1.TEXT_HOLD), S1.TEXT_HOLD, "Sprache %d" % n)


class RealNiceGuiTests(unittest.TestCase):
    """Seite mit echten NiceGUI-Elementen (ohne Server): das Ereignis des Browsers (Anschluss 3 bzw. -1) wird eingespielt, geprueft wird, was an den Browser zurueckgeht.
    Ursache des Fehlers in 2.13: ui.number hat LOOPBACK = False; ein im eigenen Aenderungsereignis gesetzter Wert wurde nicht gesendet, im Feld blieb 3 oder -1 stehen."""

    def _run(self, address, module, browser_value):
        import warnings
        from nicegui import Client
        from nicegui.page import page
        from nicegui.elements.number import Number
        client = Client(page("/"))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)                  # run_javascript ohne verbundenen Browser
            with client:
                pg = S1.build(FakeCtrl())
        pg.model.address, pg.model.module = address, module
        fields = {e.props.get("label"): e for e in client.elements.values() if isinstance(e, Number)}
        sent = {}
        for f in fields.values():
            f._is_safe_to_interact = lambda: True
        client.outbox.enqueue_update = lambda el: sent.__setitem__(el.props.get("label"), el)
        field = fields["Anschluss"]
        listener = [k for k, l in field._event_listeners.items() if l.type == "update:modelValue"][0]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            field._handle_event({"listener_id": listener, "args": browser_value})
        out = {label: el._to_dict()["props"].get("model-value") for label, el in sent.items()}
        return pg.model, out

    def test_arrow_tooltips_switch_with_the_step(self):  # 1.06
        import warnings
        from nicegui import Client
        from nicegui.page import page
        from nicegui.elements.tooltip import Tooltip
        client = Client(page("/"))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            with client:
                pg = S1.build(FakeCtrl())
            texts = lambda: {e.text for e in client.elements.values() if isinstance(e, Tooltip)}
            names = ("minus2", "minus1", "plus1", "plus2")
            position = {S1.POSITION_TIPS[n] + ". " + S1.TEXT_HOLD_POSITION for n in names}
            speed = {S1.SPEED_TIPS[n] + ". " + S1.TEXT_HOLD_SPEED for n in names}
            self.assertTrue(position <= texts() and not (speed & texts()))
            pg.model.prog_step = 3
            pg._refresh()
            self.assertTrue(speed <= texts() and not (position & texts()))
            pg.model.prog_step = 1
            pg._refresh()
            self.assertTrue(position <= texts() and not (speed & texts()))

    def test_hold_buttons_events(self):
        import warnings
        from nicegui import Client
        from nicegui.page import page
        from nicegui.elements.button import Button
        client = Client(page("/"))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            with client:
                pg = S1.build(FakeCtrl())
        buttons = {e.props.get("icon"): e for e in client.elements.values() if isinstance(e, Button)}
        right = buttons["chevron_right"]
        types_ = sorted(l.type for l in right._event_listeners.values())
        self.assertEqual(types_, ["pointercancel", "pointerdown", "pointerleave", "pointerup"])        # kein click mehr (sonst doppelter Schritt)
        listeners = {l.type: k for k, l in right._event_listeners.items()}
        start = pg.model.position
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            right._handle_event({"listener_id": listeners["pointerdown"], "args": {}})
        self.assertEqual((pg.model.position, pg.model.hold_direction), (start + 1, 1))
        right._handle_event({"listener_id": listeners["pointerleave"], "args": {}})
        self.assertEqual(pg.model.hold_direction, 0)

    def test_up_sends_0(self):
        model, out = self._run(5, 2, 3)
        self.assertEqual((model.address, model.module), (6, 0))
        self.assertEqual(out.get("Anschluss"), "0")
        self.assertEqual(out.get("LED Nummer"), "6")

    def test_down_sends_2(self):
        model, out = self._run(5, 0, -1)
        self.assertEqual((model.address, model.module), (4, 2))
        self.assertEqual(out.get("Anschluss"), "2")
        self.assertEqual(out.get("LED Nummer"), "4")

    def test_up_at_last_led_sends_2(self):
        model, out = self._run(19, 2, 3)
        self.assertEqual((model.address, model.module), (19, 2))
        self.assertEqual(out.get("Anschluss"), "2")


class SpeedTipsTests(unittest.TestCase):  # 1.06
    """Pfeiltasten beim Einstellen der Geschwindigkeit: stark verlangsamen, verlangsamen, beschleunigen, stark beschleunigen"""

    def test_tips_for_all_arrows(self):
        self.assertEqual(S1.SPEED_TIPS, {"minus2": "stark verlangsamen", "minus1": "verlangsamen", "plus1": "beschleunigen", "plus2": "stark beschleunigen"})
        self.assertEqual(set(S1.SPEED_TIPS), set(S1.ARROWS))

    def test_tips_are_translated_in_all_languages(self):
        # import csv  # v1.09 (entfallen)
        # path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv", "Web_Languages.csv")  # v1.09 (entfallen)
        # with open(path, encoding="utf-8-sig", newline="") as fh:  # v1.09 (entfallen)
            # rows = {r[0]: r for r in csv.reader(fh, delimiter=";") if r}  # v1.09 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.09
        rows = {r[0]: r for r in catalog_rows()}  # v1.09
        for text in list(S1.SPEED_TIPS.values()) + list(S1.POSITION_TIPS.values()) + [S1.TEXT_HOLD_SPEED, S1.TEXT_HOLD_POSITION, S1.TEXT_HOLD]:
            self.assertIn(text, rows)
            self.assertEqual(len(rows[text]), 7, text)
            self.assertTrue(all(cell.strip() for cell in rows[text]), text)

    def test_page_creates_position_tooltips_with_hold_info(self):
        fake = mock.MagicMock()
        fake.ui.timer.side_effect = lambda interval, fn: mock.Mock(interval=interval, callback=fn, active=True)
        with mock.patch.dict(sys.modules, {"nicegui": fake}):
            S1.build(FakeCtrl())
        texts = [c.args[0] for c in fake.ui.tooltip.call_args_list if c.args]
        self.assertEqual(texts[:4], [S1.POSITION_TIPS[n] + ". " + S1.TEXT_HOLD_POSITION for n in ("minus2", "minus1", "plus1", "plus2")])


class BuildTests(unittest.TestCase):
    def test_timers_switch_together(self):
        fake = mock.MagicMock()
        timers = []

        def make_timer(interval, fn):
            t = mock.Mock(interval=interval, callback=fn, active=True)
            timers.append(t)
            return t
        fake.ui.timer.side_effect = make_timer
        ctrl = FakeCtrl()
        with mock.patch.dict(sys.modules, {"nicegui": fake}):
            page = S1.build(ctrl)
        self.assertEqual(sorted(t.interval for t in timers), [0.05, 0.1])
        self.assertTrue(all(t.active is False for t in timers))
        page.tab_selected()
        self.assertTrue(all(t.active is True for t in timers))
        page.tab_unselected()
        self.assertTrue(all(t.active is False for t in timers))
        slider_on = [c for c in fake.ui.slider.return_value.props.return_value.classes.return_value.on.call_args_list]
        self.assertEqual(slider_on[0].kwargs.get("throttle"), 0.05)


if __name__ == "__main__":
    unittest.main(verbosity=2)
