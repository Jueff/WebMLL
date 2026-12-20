# Datei-Version: 1.02 (2026-12-20) - test_connection_signals.py
# ----------------------------------------------------------------------------------------------
# Name:           test_connection_signals.py
# Path:           test_connection_signals.py
# Version:        1.02
# Last Update:    2026-12-20
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-20  Erwartungen an signal_text ohne ESP32-Hinweis (serial_transport 1.04), neuer Test für DTR=1 und RTS=1 am Pico. Zeilen mit '# v1.02'
#   1.01  2026-12-14  Verbinden ohne feste Wartezeit von 1 s: Text des Protokolls 'Steuerleitungen vor der Anfrage' (web_serial 1.40). Zeilen mit '# v1.01'
#   1.00  2026-12-11  Neu: Steuerleitungen (DTR, RTS, CTS, DSR, RI, CD) im Verbindungsprotokoll (Issue 129, web_serial 1.39)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_connection_signals.py  (mit dem Python von venv_web: braucht pyserial)

Benutzt die echten Funktionen signal_text, esp32_reset_hint, SerialMixin._open_serial und SerialMixin._close_serial aus _web/web_serial.py.
Als Anschluss dient pyserial mit loop:// (läuft ohne Hardware unter Windows, Linux und macOS; dort ist CTS = RTS und DSR = DTR) und ein einfacher Ersatz,
der Öffnen und Schließen mitschreibt. Geprüft wird:
  * signal_text: gesetzte Werte (DTR, RTS) und gelesene (CTS, DSR, RI, CD), geschlossener Anschluss ('?'), Netzwerkverbindung, Fehler beim Lesen,
  * die Deutung für den ESP32 (Reset gehalten bei DTR=0 und RTS=1),
  * _open_serial schreibt vor und nach open() die Steuerleitungen und den Grund der Entscheidung ins Protokoll,
  * _close_serial schreibt vorher, nach dem Ausschalten und nach dem Schließen, mit dem Anlass; beim Pico bleiben DTR und RTS unverändert,
  * die Reihenfolge im Protokoll (vor open, nach open, vorher, ausgeschaltet, geschlossen),
  * DTR und RTS beim Öffnen nach dem Typ des Anschlusses (USB-Kennung) vor dem Blatt, Schließen: RTS vor DTR, Zustand wie beim Öffnen (Issue 129),
  * Verbinden und Trennen mit einem ESP32-Ersatz: Steuerleitungen nach der Wartezeit und nach der Startmeldung, Reset-Meldung des Boot-ROM (rst:), Anlass des Schließens."""
import os
import sys
import types
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import serial  # noqa: E402

from _web import web_serial  # noqa: E402
from _web.web_serial import esp32_reset_hint, signal_text  # noqa: E402

LOGGER = "_web.web_serial"


class Ctl(web_serial.SerialMixin):
    """Kleinster Controller um den echten SerialMixin"""

    def __init__(self, override=None):
        self._serial_init()
        self.dtr_override = override
        self.cfg = {}

    def getConfigData(self, key):
        return self.cfg.get(key, "")

    def set_connectstatusmessage(self, text, fg="black"):
        pass


class FakeSerialModule:
    """Ersatz für das Modul serial: Serial() liefert einen loop://-Anschluss, der erst bei open() geöffnet wird"""
    PARITY_NONE = serial.PARITY_NONE
    STOPBITS_ONE = serial.STOPBITS_ONE
    EIGHTBITS = serial.EIGHTBITS

    @staticmethod
    def Serial():
        ser = serial.serial_for_url("loop://", do_not_open=True)
        return ser


class SignalTextTests(unittest.TestCase):
    def test_open_loop_port(self):
        ser = serial.serial_for_url("loop://")
        self.addCleanup(ser.close)
        ser.dtr, ser.rts = False, False
        self.assertEqual(signal_text(ser), "DTR=0 RTS=0 | CTS=0 DSR=0 RI=0 CD=1")  # loop://: CD ist immer 1
        ser.dtr, ser.rts = False, True
        self.assertEqual(signal_text(ser), "DTR=0 RTS=1 | CTS=1 DSR=0 RI=0 CD=1")  # loop://: CTS folgt RTS, kein ESP32-Hinweis mehr (serial_transport 1.04)
        ser.dtr, ser.rts = True, False
        self.assertEqual(signal_text(ser), "DTR=1 RTS=0 | CTS=0 DSR=1 RI=0 CD=1")  # loop://: DSR folgt DTR

    def test_closed_port_reads_nothing(self):
        ser = serial.serial_for_url("loop://", do_not_open=True)
        ser.dtr, ser.rts = False, False
        self.assertEqual(signal_text(ser), "DTR=0 RTS=0 | CTS=? DSR=? RI=? CD=?")

    def test_network_connection_has_no_signals(self):
        tcp = web_serial.TcpPort.__new__(web_serial.TcpPort)
        self.assertEqual(signal_text(tcp), "keine Steuerleitungen (Netzwerkverbindung)")
        self.assertEqual(signal_text(None), "kein Anschluss")

    def test_read_error_gives_question_mark(self):
        class Broken:
            is_open = True
            dtr = True
            rts = False

            @property
            def cts(self):
                raise OSError("Treiber antwortet nicht")
            dsr = ri = cd = False
        self.assertEqual(signal_text(Broken()), "DTR=1 RTS=0 | CTS=? DSR=0 RI=0 CD=0")

    def test_pico_lines_have_no_esp32_hint(self):
        # serial_transport 1.04: DTR=1 RTS=1 am Pico hieß vorher fälschlich 'ESP32 ... läuft'
        class Pico:
            is_open = True
            dtr = True
            rts = True
            cts = dsr = ri = cd = False
        self.assertEqual(signal_text(Pico()), "DTR=1 RTS=1 | CTS=0 DSR=0 RI=0 CD=0")
        self.assertNotIn("ESP32", signal_text(Pico()))

    def test_esp32_hint_four_states(self):
        self.assertIn("läuft", esp32_reset_hint(False, False))
        self.assertIn("läuft", esp32_reset_hint(True, True))
        self.assertIn("Reset wird gehalten", esp32_reset_hint(False, True))
        self.assertIn("GPIO0 niedrig", esp32_reset_hint(True, False))
        self.assertEqual(esp32_reset_hint(None, True), "")


class OpenCloseLogTests(unittest.TestCase):
    def test_open_logs_before_and_after(self):
        ctl = Ctl(override=False)                       # DTR und RTS aus (Nano, ESP32)
        with self.assertLogs(LOGGER, level="INFO") as cm:
            ser = ctl._open_serial(FakeSerialModule, "loop://")
        self.addCleanup(ser.close)
        text = "\n".join(cm.output)
        self.assertIn("werden vor open() ausgeschaltet", text)
        self.assertIn("für diese Verbindung vorgegeben (dtr_override=False)", text)
        i_before = text.index("Steuerleitungen vor open(): DTR=0 RTS=0 | CTS=? DSR=? RI=? CD=?")
        i_after = text.index("open() nach")
        self.assertLess(i_before, i_after)
        self.assertIn("Steuerleitungen: DTR=0 RTS=0 | CTS=0 DSR=0 RI=0 CD=1", text[i_after:])
        self.assertEqual((ser.dtr, ser.rts), (False, False))

    def test_open_pico_keeps_lines_on(self):
        ctl = Ctl(override=True)
        with self.assertLogs(LOGGER, level="INFO") as cm:
            ser = ctl._open_serial(FakeSerialModule, "loop://")
        self.addCleanup(ser.close)
        self.assertIn("bleiben an", "\n".join(cm.output))
        self.assertEqual((ser.dtr, ser.rts), (True, True))

    def test_close_logs_order_and_reason(self):
        ctl = Ctl(override=False)
        ser = ctl._open_serial(FakeSerialModule, "loop://")
        ser.rts = True                                  # Zustand, der einen ESP32 im Reset hält
        with self.assertLogs(LOGGER, level="INFO") as cm:
            ctl._close_serial(ser, "Trennen")
        text = "\n".join(cm.output)
        self.assertFalse(ser.is_open)
        self.assertIn("(Trennen): Steuerleitungen vorher: DTR=0 RTS=1", text)
        self.assertIn("Steuerleitungen vorher: DTR=0 RTS=1 | CTS=1", text)  # serial_transport 1.04: kein ESP32-Hinweis mehr
        self.assertNotIn("übliche Schaltung", text)
        i1 = text.index("Steuerleitungen vorher")
        i2 = text.index("DTR und RTS ausgeschaltet")
        i3 = text.index("Anschluss geschlossen")
        self.assertTrue(i1 < i2 < i3)
        self.assertIn("DTR=0 RTS=0", text[i2:i3])

    def test_close_pico_leaves_lines(self):
        ctl = Ctl(override=True)
        ser = ctl._open_serial(FakeSerialModule, "loop://")
        with self.assertLogs(LOGGER, level="INFO") as cm:
            ctl._close_serial(ser)
        text = "\n".join(cm.output)
        self.assertIn("DTR und RTS bleiben unverändert", text)
        self.assertIn("ohne Angabe", text)
        self.assertFalse(ser.is_open)

    def test_close_none_does_nothing(self):
        Ctl()._close_serial(None, "Trennen")            # kein Fehler, keine Ausgabe

    def test_close_logs_when_lines_cannot_be_set(self):
        ctl = Ctl(override=False)
        closed = []

        class Stubborn:
            is_open = True
            portstr = "COM9"
            cts = dsr = ri = cd = False

            @property
            def dtr(self):
                return True

            @dtr.setter
            def dtr(self, value):
                raise OSError("Treiber verweigert")
            rts = True

            def close(self):
                closed.append(True)
        with self.assertLogs(LOGGER, level="INFO") as cm:
            ctl._close_serial(Stubborn(), "Fehler")
        self.assertEqual(closed, [True])                # der Anschluss wird trotzdem geschlossen
        self.assertIn("COM9 (Fehler)", "\n".join(cm.output))


ROM_TEXT = b"ets Jun  8 2016 00:22:57\r\n\r\nrst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\n"
STARTMSG = b"#?LEDs_AutoProg Ver 3: ESP32 3.5.0-L3 26.11.26 09:22,26\r\n"


class FakeEsp:
    """Ersatz für einen ESP32 am seriellen Anschluss: auf '#?' meldet er sich mit der Meldung des Boot-ROM (Reset) und der Startmeldung"""
    is_open = True
    portstr = "COM7"
    dtr = False
    rts = False
    cts = dsr = ri = cd = False                       # Klassenebene: signal_text erkennt einen seriellen Anschluss

    def __init__(self):
        self._buf = bytearray()
        self.is_open = True

    @property
    def in_waiting(self):
        return len(self._buf)

    def read(self, n=1):
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def write(self, data):
        if b"#?" in bytes(data):
            self._buf.extend(ROM_TEXT + STARTMSG)
        return len(data)

    def flush(self):
        pass

    def reset_input_buffer(self):
        self._buf.clear()

    def close(self):
        self.is_open = False


class HandshakeCtl(Ctl):
    def __init__(self):
        super().__init__(override=False)
        self.maxled = 20
        self.fake = FakeEsp()

    def _open_serial(self, serial_module, port):
        return self.fake

    def set_maxLEDcnt(self, n):
        self.maxled = n

    def get_maxLEDcnt(self):
        return self.maxled

    def led_off(self):
        pass


class SheetSaysPicoCtl(Ctl):
    """Das Blatt sagt Pico (so war es beim automatischen Verbinden beim Start, noch vor dem zwischengespeicherten Stand)"""
    sheet_is_pico = True

    def _board_needs_dtr(self):
        if self.dtr_override is not None:                              # wie die echte Funktion: die Vorgabe hat Vorrang
            return bool(self.dtr_override)
        self._dtr_reason = "Board im Blatt: %s" % ("Pico" if self.sheet_is_pico else "ESP32")
        return self.sheet_is_pico


class PortTypeTests(unittest.TestCase):
    """Issue 129: DTR und RTS richten sich nach dem Typ des Anschlusses (USB-Kennung), nicht nach dem Blatt"""

    def open_with(self, port_type_dtr, sheet_is_pico):
        ctl = SheetSaysPicoCtl()
        ctl.sheet_is_pico = sheet_is_pico
        ctl._monitor_dtr = lambda port: port_type_dtr                 # statt der Anschlussliste des Rechners
        with self.assertLogs(LOGGER, level="INFO") as cm:
            ser = ctl._open_serial(FakeSerialModule, "loop://")
        self.addCleanup(ser.close)
        return ctl, ser, "\n".join(cm.output)

    def test_esp32_port_stays_off_although_sheet_says_pico(self):
        ctl, ser, text = self.open_with(False, True)
        self.assertEqual((ser.dtr, ser.rts), (False, False))          # kein Reset des ESP32 beim automatischen Verbinden
        self.assertIn("Typ des Anschlusses laut USB-Kennung: Nano/Uno oder ESP32", text)
        self.assertIn("werden vor open() ausgeschaltet", text)
        self.assertIs(ctl._dtr_on_open, False)

    def test_pico_port_stays_on_although_sheet_says_esp32(self):
        ctl, ser, text = self.open_with(True, False)
        self.assertEqual((ser.dtr, ser.rts), (True, True))
        self.assertIn("Typ des Anschlusses laut USB-Kennung: Pico", text)
        self.assertIs(ctl._dtr_on_open, True)

    def test_unknown_port_type_falls_back_to_sheet(self):
        ctl, ser, text = self.open_with(None, True)
        self.assertEqual((ser.dtr, ser.rts), (True, True))
        self.assertIn("Board im Blatt: Pico", text)
        ctl2, ser2, text2 = self.open_with(None, False)
        self.assertEqual((ser2.dtr, ser2.rts), (False, False))

    def test_override_beats_port_type(self):
        ctl = SheetSaysPicoCtl(override=False)
        ctl._monitor_dtr = lambda port: True
        ser = ctl._open_serial(FakeSerialModule, "loop://")
        self.addCleanup(ser.close)
        self.assertEqual((ser.dtr, ser.rts), (False, False))

    def test_close_follows_state_at_open_not_the_sheet(self):
        ctl, ser, _ = self.open_with(True, True)                      # als Pico geöffnet: DTR und RTS an
        ctl.sheet_is_pico = False                                      # später zeigt das Blatt einen ESP32
        with self.assertLogs(LOGGER, level="INFO") as cm:
            ctl._close_serial(ser, "Trennen")
        self.assertIn("DTR und RTS bleiben unverändert", "\n".join(cm.output))
        self.assertIsNone(ctl._dtr_on_open)

    def test_close_turns_rts_off_before_dtr(self):
        ctl = SheetSaysPicoCtl()
        ctl.sheet_is_pico = False
        order = []

        class Recorder:
            is_open = True
            portstr = "COM3"
            cts = dsr = ri = cd = False
            _v = {"dtr": True, "rts": True}

            def __getattr__(self, name):
                raise AttributeError(name)

            def close(self):
                order.append("close")
        for name in ("dtr", "rts"):
            def getter(self, n=name):
                return self._v[n]

            def setter(self, value, n=name):
                self._v[n] = value
                order.append("%s=%d" % (n, value))
            setattr(Recorder, name, property(getter, setter))
        with self.assertLogs(LOGGER, level="INFO"):
            ctl._close_serial(Recorder(), "Trennen")                   # nie DTR=0 bei RTS=1
        self.assertEqual(order, ["rts=0", "dtr=0", "close"])


class HandshakeLogTests(unittest.TestCase):
    def test_connect_and_disconnect_are_logged(self):
        ctl = HandshakeCtl()
        with self.assertLogs(LOGGER, level="INFO") as cm:
            status, _err = ctl._open_and_handshake("COM7")
            ok = ctl.is_connection_open()
            ctl.disconnect()
        text = "\n".join(cm.output)
        self.assertEqual((status, ok), ("ok", True))
        # self.assertIn("Steuerleitungen nach 1 s Wartezeit, vor der Anfrage '#?': DTR=0 RTS=0", text)  # v1.01 (entfallen)
        self.assertIn("Steuerleitungen vor der Anfrage '#?': DTR=0 RTS=0", text)  # v1.01
        self.assertIn("Reset-Meldung des ESP32 (Boot-ROM", text)                  # Grund des Resets und Startmodus stehen im Protokoll
        self.assertIn("rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)", text)
        self.assertIn("Startmeldung erhalten nach", text)
        self.assertIn("Wiederholung(en) der Anfrage), Steuerleitungen: DTR=0 RTS=0", text)
        self.assertIn("COM7 (Trennen): Steuerleitungen vorher: DTR=0 RTS=0", text)
        self.assertLess(text.index("Reset-Meldung"), text.index("Startmeldung erhalten"))
        self.assertLess(text.index("Startmeldung erhalten"), text.index("(Trennen)"))
        self.assertFalse(ctl.fake.is_open)


if __name__ == "__main__":
    unittest.main(verbosity=2)
