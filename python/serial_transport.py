# Datei-Version: 1.10 (2026-12-29) - serial_transport.py
# ----------------------------------------------------------------------------------------------
# Name:           serial_transport.py
# Path:           serial_transport.py
# Version:        1.10
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.10  2026-12-29  Issue 500: open_error_kind wertet unter Windows die Fehlernummer aus (windows_error_number), ein Fehler des Geräts ist 'device' statt 'busy'. Zeilen mit '# v1.10'
#   1.09  2026-12-29  ESP32 und Nano starten unter Linux und macOS beim Öffnen neu: boot_seen, resets_on_open und RESET_ANSWER_TIMEOUT für die Wartezeit auf die erste Antwort. Zeilen mit '# v1.09'
#   1.08  2026-12-29  Issue 330: open_error_kind (Grund, warum sich ein Anschluss nicht öffnen lässt) und port_group. Zeilen mit '# v1.08'
#   1.07  2026-12-26  TxItem mit break_time (Break auf der Sendeleitung) und wait_for_line (auf eine Antwortzeile warten, auch für M07_COM_Port_New._Main_Ask). Zeilen mit '# v1.05'
#   1.06  2026-12-28  Eine Aufzaehlung der Anschluesse zur Zeit: list_com_ports nimmt _COMPORTS_LOCK (Zeitgeber der Geraeteauswahl, Chip-Pruefung, Optionen laufen sonst parallel). Nach COMPORTS_TIMEOUT Sekunden ohne Sperre wie frueher ohne Sperre. Zeilen mit '# v1.06'
#   1.05  2026-12-28  Testwerkzeug (fakedevice.md): list_com_ports ist die einzige Quelle der Anschlussliste (pyserial, dazu die com0com-Anschlüsse der Fakes, nur mit com0com_test_namen.json); com0com_ports, com0com_names, com0com_usb, com0com_extra, ist_testfake, testfake_ports, testfake_art, testfake_plattform, com0com_fake_ports. Zeilen mit '# v1.05'
#   1.04  2026-12-20  signal_text hängt den ESP32-Hinweis nicht mehr an (für Pico und Nano war 'ESP32 (übliche Schaltung): läuft' falsch). esp32_reset_hint bleibt als Funktion erhalten. Zeilen mit '# v1.04'
#   1.03  2026-12-17  ESP32-S3 als eigener Typ ESP32S3 (Startmeldung 'LEDs_AutoProg Ver 3: ESP32S3 ...'): BOARD_ESP32S3, Auswertung der Startmeldung, Sendeparameter ueber fallback_key (ESP32 als Rueckfall), type_mismatch (ESP32 und ESP32S3 gelten als eine Familie). Zeilen mit '# v1.03'
#   1.02  2026-12-16  locked_call: Aufruf unter PORT_ACCESS_LOCK (Chip-Prüfung mit esptool in der Geräteauswahl, web_form_comport 1.60). Ident, Verbinden und Chip-Prüfung teilen sich damit eine Sperre. Zeilen mit '# v1.02'
#   1.01  2026-12-15  Plattformparameter aus csv/Platform_Parameters.csv statt aus festen Werten und Excel-Regeln: neue Parameter TxRepeat, TxCharPauseUs, ServoSleepUsPerLed, ServoBytewise, DtrOnOpen, ConnectRetryIntervalMs, ConnectMaxTries, AskBootPico, TxQueueMax, SerialBaudrate, ServoLedChangePauseMs (Nano, ESP32, Pico); platform_values liest sie je Plattform (Rückfall: Tabelle PLATFORM_FALLBACK mit denselben Werten); Policy und board_needs_dtr nutzen sie. Verhalten der Plattformen unverändert. Zeilen mit '# v1.01'
#   1.00  2026-12-13  Neu: gemeinsame Regeln und Werkzeuge der seriellen Verbindung zur LichtMaschine, aus web_serial.py und M07_COM_Port_New.py herausgelöst:
#                     Policy (Wiederholung, Pause je Zeichen, Pause nach der Nachricht, DTR beim Öffnen je Plattform wie Excel 3.6.0), TxItem und write_item (der Sendeschritt),
#                     trim_value_messages und clear_queue (Sendewarteschlange), open_port, lines_off und close_port (Öffnen und Schließen mit DTR und RTS), signal_text und
#                     esp32_reset_hint (Protokoll der Steuerleitungen), PORT_ACCESS_LOCK, ensure_fine_timer (Windows mit Python 3.10), pulse_esp32_reset (Neustart über RTS), make_port und open_prepared (Anlegen und Öffnen getrennt), pulse_nano_reset (Reset-Puls der Nano-Erkennung), connected_type_from_startmessage (Sendepolicy nach dem verbundenen Gerät, Blatt als Rückfall)
# ----------------------------------------------------------------------------------------------
"""Regeln und Werkzeuge der seriellen Verbindung zur LichtMaschine an einer Stelle.

Die Werte je Plattform stehen in csv/Platform_Parameters.csv (eine Spalte je Plattform: AM328 = Nano, ESP32, PICO); platform_values() liest sie, current_policy() wählt die
Plattform (verbundenes Gerät, sonst Board im Blatt, M02a.Get_BoardTyp). Fehlt ein Parameter (ältere Datei), gilt PLATFORM_FALLBACK mit denselben Werten.

Parameter und was daraus wird:

  * UseHardwareHandshake: Hardware-Handshake der Plattform (Nano false, ESP32 und Pico true)                                  -> Policy.handshake
  * TxRepeat: wie oft eine Nachricht gesendet wird (Nano 2, ESP32 und Pico 1)                                                  -> Policy.repeat
  * TxCharPauseUs: Pause nach jedem Zeichen in us (Nano 5000, ESP32 und Pico 0 = ganze Zeile in einem Schreibvorgang); die Pause folgt auf jedes Zeichen, auch auf das letzte
                                                                                                                              -> Policy.char_pause, write_item
  * Servo Test: Pause 0 je Zeichen; ServoBytewise: jedes Byte einzeln mit flush (Nano true, sonst false)                       -> Policy.servo_bytewise
    ServoSleepUsPerLed: Pause nach der Nachricht sleepTime = ((LEDs * Wert) + 500) / 1000, auf eine ganze Zahl gerundet (kaufmännisch auf gerade), dann + 1 ms;
    Nano 33, ESP32 und Pico 0 = keine Pause                                                                                   -> Policy.servo_after
  * DtrOnOpen: DTR (und RTS) beim Öffnen an (Pico true: sein serieller USB-Anschluss sendet nur mit DTR; Nano und ESP32 false, DTR setzt sie zurück) -> Policy.dtr_on_open
  * Verbinden: ConnectRetryIntervalMs (100) und ConnectMaxTries (20): Abstand und Höchstzahl der Anfragen '#?'; AskBootPico: im Anschlussdialog nach einem Pico im Bootmodus fragen -> connect_values, ask_boot_pico  # v1.01
  * TxQueueMax (20): Höchstzahl wartender Nachrichten, SerialBaudrate (115200): Baudrate, 8N1; ServoLedChangePauseMs (200): Pause nach dem Wert 0 an die vorige LED beim Wechsel der LED Nummer  # v1.01
  * Kein CTS-Handshake: rtscts bleibt aus.

Plattformen: Windows, Linux (auch Raspberry Pi) und macOS verwenden pyserial. Unter Windows setzt pyserial DTR und RTS beim Öffnen so, wie vor open() eingestellt. Unter Linux und macOS
setzt der Treiber DTR und RTS beim open() kurz selbst; pyserial schaltet sie danach aus. Ein Nano kann dadurch beim Verbinden einmal zurückgesetzt werden (wie in der Arduino IDE);
das lässt sich in Python nicht verhindern. Windows mit Python 3.10 hat für time.sleep nur 15,6 ms Auflösung; ensure_fine_timer() stellt 1 ms ein (ab Python 3.11 nicht nötig).
"""
from __future__ import annotations

import dataclasses
import errno  # v1.08
import logging
import os  # v1.05
import queue
import re
import sys
import threading
import time
import typing

logger = logging.getLogger(__name__)

# Boards wie M02_Public.HT_AM328, HT_ESP32 und HT_PICO (der Test prüft die Gleichheit)
BOARD_NANO = "AM328"
BOARD_ESP32 = "ESP32"
BOARD_PICO = "PICO"
BOARD_ESP32S3 = "ESP32S3"                      # v1.03: ESP32-S3 meldet sich in der Startmeldung als ESP32S3

BAUDRATE = 115200                              # Rückfall für SerialBaudrate (Platform_Parameters.csv); wie InitComPort "BAUD=115200 PARITY=N DATA=8 STOP=1"
# DEFAULT_TX_PAUSE_US = 5000                   # v1.01 (entfallen: TxCharPauseUs in Platform_Parameters.csv)
# HANDSHAKE_CHAR_PAUSE_US = 0                  # v1.01 (entfallen: TxCharPauseUs in Platform_Parameters.csv)
# SERVO_US_PER_LED = 33                        # v1.01 (entfallen: ServoSleepUsPerLed in Platform_Parameters.csv)
TX_QUEUE_MAX = 20                              # Rückfall für TxQueueMax (Platform_Parameters.csv): hoechstens so viele Nachrichten warten in der Sendewarteschlange (Werte '#L': die neuesten gewinnen)

# Ein Zugriff auf einen seriellen Anschluss gleichzeitig: Verbinden (Oeffnen und Handshake), Abfragen der Geraeteauswahl (Typ, Version, MLLIDENT, Bootloader) und die Erkennung
# (DetectArduino, Get_Arduino_Baudrate). Reihenfolge der Sperren immer: SerialMixin._conn_lock, dann PORT_ACCESS_LOCK, dann M07._DETECT_LOCK. Wiedereintrittsfaehig (RLock).
PORT_ACCESS_LOCK = threading.RLock()
_COMPORTS_LOCK = threading.RLock()  # v1.06: eine Aufzaehlung der Anschluesse zur Zeit (pyserial list_ports.comports)
COMPORTS_TIMEOUT = 3.0  # v1.06: Sekunden, die list_com_ports auf die Sperre wartet


def locked_call(func, *args, **kwargs):  # v1.02: Aufruf unter PORT_ACCESS_LOCK, zum Beispiel esptool (Chip-Prüfung der Geräteauswahl) neben MLLIDENT und Verbinden: nie zwei Zugriffe auf denselben Anschluss
    """func(*args, **kwargs) unter PORT_ACCESS_LOCK ausführen. Reihenfolge der Sperren beachten: zuerst SerialMixin._conn_lock, dann diese Sperre."""  # v1.02
    with PORT_ACCESS_LOCK:  # v1.02
        return func(*args, **kwargs)  # v1.02


# ------------------------------------------------------------------------------------------ Plattform
# Rückfall, falls ein Parameter in Platform_Parameters.csv fehlt (zum Beispiel eine ältere Datei im Datenordner): dieselben Werte wie die Datei  # v1.01
PLATFORM_FALLBACK = {  # v1.01
    BOARD_NANO:  {"UseHardwareHandshake": False, "TxRepeat": 2, "TxCharPauseUs": 5000, "ServoSleepUsPerLed": 33, "ServoBytewise": True,  "DtrOnOpen": False, "ConnectRetryIntervalMs": 100, "ConnectMaxTries": 20, "AskBootPico": True, "TxQueueMax": TX_QUEUE_MAX, "SerialBaudrate": BAUDRATE, "ServoLedChangePauseMs": 200},  # v1.01
    BOARD_ESP32: {"UseHardwareHandshake": True,  "TxRepeat": 1, "TxCharPauseUs": 0,    "ServoSleepUsPerLed": 0,  "ServoBytewise": False, "DtrOnOpen": False, "ConnectRetryIntervalMs": 100, "ConnectMaxTries": 20, "AskBootPico": True, "TxQueueMax": TX_QUEUE_MAX, "SerialBaudrate": BAUDRATE, "ServoLedChangePauseMs": 200},  # v1.01
    BOARD_PICO:  {"UseHardwareHandshake": True,  "TxRepeat": 1, "TxCharPauseUs": 0,    "ServoSleepUsPerLed": 0,  "ServoBytewise": False, "DtrOnOpen": True,  "ConnectRetryIntervalMs": 100, "ConnectMaxTries": 20, "AskBootPico": True, "TxQueueMax": TX_QUEUE_MAX, "SerialBaudrate": BAUDRATE, "ServoLedChangePauseMs": 200},  # v1.01
}


def board_key(name) -> str:  # v1.01
    """Spaltenname der Plattform in Platform_Parameters.csv ('AM328', 'ESP32', 'PICO') für einen Namen aus dem Blatt (HT_*) oder der Geräteauswahl ('nano', 'esp32', 'pico'); '' wenn unbekannt."""
    key = str(name or "").strip().upper()
    # return BOARD_NANO if key in ("NANO", BOARD_NANO) else key if key in (BOARD_ESP32, BOARD_PICO) else ""  # v1.03 (entfallen)
    return BOARD_NANO if key in ("NANO", BOARD_NANO) else key if key in (BOARD_ESP32, BOARD_PICO, BOARD_ESP32S3) else ""  # v1.03


def _read_platform_value(board, name, default):  # v1.01
    """Parameter name der Plattform board aus Platform_Parameters.csv, im Typ von default (bool oder int). Fehlt er, ist er leer oder ungültig (oder ist die Tabelle nicht geladen): default."""
    try:
        import proggen.M30_Tools as M30
        text = str(M30.Get_Platform_String(board, name, True, True)).strip()  # Silent: keine Fehlermeldung bei fehlendem Parameter (ältere Datei)
    except Exception:                                          # noqa: BLE001
        logger.debug("Plattformparameter %s für %s nicht lesbar: Rückfall", name, board, exc_info=True)
        return default
    if not text:
        return default
    if isinstance(default, bool):
        return True if text.lower() in ("true", "1") else False if text.lower() in ("false", "0") else default
    try:
        return int(float(text))
    except ValueError:
        return default


def fallback_key(board) -> str:  # v1.03: Rueckfall-Spalte: der ESP32-S3 nimmt die Werte des ESP32 (in der CSV erbt die Spalte ESP32S3 sie ueber Parent)
    return BOARD_ESP32 if board == BOARD_ESP32S3 else board  # v1.03


def platform_values(board, handshake=None) -> dict:  # v1.01
    """Alle Sendeparameter der Plattform board ('AM328', 'ESP32', 'PICO' oder ein Name wie in board_key) aus Platform_Parameters.csv, Rückfall PLATFORM_FALLBACK.
    Ist die Plattform unbekannt, gilt die Spalte nach handshake: True ESP32, sonst Nano (sicher: langsamer, aber ohne Verlust)."""
    key = board_key(board) or (BOARD_ESP32 if handshake else BOARD_NANO)
    # return {name: _read_platform_value(key, name, default) for name, default in PLATFORM_FALLBACK[key].items()}  # v1.03 (entfallen)
    return {name: _read_platform_value(key, name, default) for name, default in PLATFORM_FALLBACK[fallback_key(key)].items()}  # v1.03: fallback_key


def _sheet_platform_values() -> dict:  # v1.01
    """platform_values der eingestellten Plattform (Board im Blatt, M02a.Get_BoardTyp); nicht lesbar oder unbekannt: Nano."""
    try:
        import proggen.M02a_Public as M02a
        board = M02a.Get_BoardTyp()
    except Exception:                                          # noqa: BLE001
        board = ""
    return platform_values(board, False)


def sheet_value(name):  # v1.01
    """Wert des Plattformparameters name für die eingestellte Plattform (Board im Blatt); Rückfall PLATFORM_FALLBACK (Nano)."""
    return _sheet_platform_values()[name]


def connect_values() -> tuple:  # v1.01
    """(Abstand der Anfragen '#?' beim Verbinden in Sekunden, höchste Zahl der Anfragen einschließlich der ersten) der eingestellten Plattform (ConnectRetryIntervalMs, ConnectMaxTries)."""
    v = _sheet_platform_values()
    return max(1, v["ConnectRetryIntervalMs"]) / 1000.0, max(1, v["ConnectMaxTries"])


RESET_ANSWER_TIMEOUT = 4.0  # v1.09: Sekunden, die ein Gerät nach einem Neustart für die erste Antwort hat (LichtMaschine Pro am Raspberry Pi: 2,1 bis 2,5 s, alter Nano-Bootloader: 2 s)
_BOOT_MARKS = (b"rst:0x", b"boot:0x", b"load:0x", b"entry 0x", b"LEDs_AutoProg Ver")  # v1.09


def boot_seen(raw) -> bool:  # v1.09
    """Steht in den empfangenen Bytes eine Meldung vom Start des Geräts? Boot-ROM des ESP32 (der Anfang fehlt manchmal) oder die Startmeldung ohne '#?' davor (die kommt beim Start, nicht als Antwort)."""  # v1.09
    raw = bytes(raw).replace(b"#?LEDs_AutoProg Ver", b"")  # v1.09
    return any(mark in raw for mark in _BOOT_MARKS)  # v1.09


def resets_on_open(dtr_on: bool, platform: str = None) -> bool:  # v1.09
    """Startet das Gerät beim Öffnen des Anschlusses neu? Unter Linux und macOS schaltet der Treiber DTR und RTS beim open() selbst kurz ein (Nano und ESP32, nicht Pico)."""  # v1.09
    return not dtr_on and not (platform or sys.platform).startswith("win")  # v1.09


def ask_boot_pico() -> bool:  # v1.01
    """Soll der Anschlussdialog nach einem Pico im Bootmodus fragen (Parameter AskBootPico der eingestellten Plattform)?"""
    return bool(_sheet_platform_values()["AskBootPico"])


def board_needs_dtr(board) -> bool:
    """Bleibt DTR (und RTS) beim Öffnen an? Parameter DtrOnOpen der Plattform (Pico true: sein serieller USB-Anschluss sendet nur mit DTR; Nano, Uno und ESP32 werden von DTR zurückgesetzt).
    Nimmt 'PICO' (M02.HT_PICO) und 'pico' (Geräteauswahl) gleich an; unbekanntes Board: aus."""
    key = board_key(board)  # v1.01
    return bool(platform_values(key)["DtrOnOpen"]) if key else False  # v1.01


@dataclasses.dataclass(frozen=True)
class Policy:
    """Sendeplan einer Plattform nach Platform_Parameters.csv. handshake = UseHardwareHandshake, nano = Board HT_AM328, pico = Board HT_PICO, known = Plattform war lesbar.
    Die übrigen Felder sind die Parameter TxRepeat, TxCharPauseUs, ServoSleepUsPerLed, ServoBytewise und DtrOnOpen (Vorgabe: Nano)."""
    handshake: bool
    nano: bool
    pico: bool = False
    known: bool = True
    tx_repeat: int = 2  # v1.01
    char_pause_us: int = 5000  # v1.01
    servo_us_per_led: int = 33  # v1.01
    servo_bytewise_on: bool = True  # v1.01
    dtr_on: bool = False  # v1.01

    @classmethod
    def for_board(cls, board, handshake: bool) -> "Policy":
        board = str(board or "")
        v = platform_values(board, handshake)  # v1.01: Werte der Plattform aus Platform_Parameters.csv
        return cls(handshake=bool(handshake), nano=board == BOARD_NANO, pico=board == BOARD_PICO, tx_repeat=max(1, v["TxRepeat"]), char_pause_us=max(0, v["TxCharPauseUs"]),  # v1.01
                   servo_us_per_led=max(0, v["ServoSleepUsPerLed"]), servo_bytewise_on=v["ServoBytewise"], dtr_on=v["DtrOnOpen"])  # v1.01

    @classmethod
    def fallback(cls) -> "Policy":
        """Plattform nicht lesbar: wie der Nano (sicher für alle: langsamer, aber ohne Verlust)."""
        v = PLATFORM_FALLBACK[BOARD_NANO]  # v1.01: nicht lesbar: auch die Tabelle, nicht die Datei
        return cls(handshake=False, nano=True, pico=False, known=False, tx_repeat=v["TxRepeat"], char_pause_us=v["TxCharPauseUs"], servo_us_per_led=v["ServoSleepUsPerLed"],  # v1.01
                   servo_bytewise_on=v["ServoBytewise"], dtr_on=v["DtrOnOpen"])  # v1.01

    @property
    def dtr_on_open(self) -> bool:
        return self.dtr_on  # v1.01: Parameter DtrOnOpen (vorher: nur der Pico)

    @property
    def repeat(self) -> int:
        """Wie oft die Nachricht gesendet wird: Parameter TxRepeat (Nano 2, ESP32 und Pico 1)"""
        return self.tx_repeat  # v1.01 (vorher: 1 mit UseHardwareHandshake, sonst 2)

    @property
    def char_pause(self) -> float:
        """Pause nach jedem Zeichen in Sekunden bei einer allgemeinen Nachricht (Parameter TxCharPauseUs). 0: die ganze Zeile in einem Schreibvorgang."""
        return self.char_pause_us / 1000000.0  # v1.01 (vorher: feste Werte je Handshake)

    def item(self, port, text, repeat=None) -> "TxItem":
        """Sendeauftrag für text nach dieser Policy. repeat überschreibt die Wiederholung der Plattform: 1 für Nachrichten, auf die der Aufrufer ohnehin eine Antwort abwartet
        (und bei Bedarf selbst wiederholt), sonst Policy.repeat (Nano 2, ESP32 und Pico 1)."""
        return TxItem(port, str(text) * (self.repeat if repeat is None else max(1, int(repeat))), self.char_pause)

    @property
    def servo_bytewise(self) -> bool:
        """Servo Test: Parameter ServoBytewise (nur der Nano: jedes Byte einzeln, Interrupts gesperrt beim LED-Update)."""
        return self.servo_bytewise_on  # v1.01 (vorher: self.nano)

    def servo_after(self, leds: int) -> float:
        """Pause nach einer Servo-Nachricht in Sekunden: Parameter ServoSleepUsPerLed (Nano 33): (LEDs * Wert + 500) / 1000 auf eine ganze Zahl gerundet + 1 ms; 0 (ESP32, Pico): keine Pause.
        Gerundet wird kaufmännisch auf gerade (Python round(), wie die Integer-Zuweisung in VBA), nicht abgeschnitten."""
        if self.servo_us_per_led <= 0:  # v1.01 (vorher: if not self.nano)
            return 0.0
        return (round((int(leds) * self.servo_us_per_led + 500) / 1000) + 1) / 1000.0  # v1.01


def policy_for_board_name(name) -> Policy:
    """Policy für ein Gerät, dessen Typ der Aufrufer kennt ('nano', 'esp32', 'pico' wie in der Geräteauswahl, auch HT_-Namen), unabhängig vom Board im Blatt.
    Alle Parameter kommen aus Platform_Parameters.csv; sind sie nicht lesbar, gilt PLATFORM_FALLBACK."""
    key = str(name or "").strip().upper()
    # board = BOARD_PICO if key == BOARD_PICO else BOARD_ESP32 if key == BOARD_ESP32 else BOARD_NANO  # v1.03 (entfallen)
    board = BOARD_PICO if key == BOARD_PICO else BOARD_ESP32S3 if key == BOARD_ESP32S3 else BOARD_ESP32 if key == BOARD_ESP32 else BOARD_NANO  # v1.03
    # handshake = PLATFORM_FALLBACK[board]["UseHardwareHandshake"]  # v1.01 (vorher: board != BOARD_NANO)  # v1.03 (entfallen)
    handshake = PLATFORM_FALLBACK[fallback_key(board)]["UseHardwareHandshake"]  # v1.03: fallback_key  # v1.01 (vorher: board != BOARD_NANO)
    try:
        import proggen.M30_Tools as M30
        handshake = bool(M30.Get_Platform_Bool(board, "UseHardwareHandshake", True))
    except Exception:                                          # noqa: BLE001
        logger.debug("UseHardwareHandshake für %s nicht lesbar: Tabelle", board, exc_info=True)
    return Policy.for_board(board, handshake)


def _log_sheet_mismatch(connected_type, policy) -> None:
    """Weicht das verbundene Gerät vom Board im Blatt ab, steht das einmal im Protokoll (danach erst wieder bei einer anderen Kombination)."""
    try:
        import proggen.M02a_Public as M02a
        sheet = str(M02a.Get_BoardTyp())
    except Exception:                                          # noqa: BLE001
        return
    key = (connected_type, sheet)
    if sheet and sheet != connected_type and _logged_mismatch["last"] != key:
        _logged_mismatch["last"] = key
        logger.info("Senden nach dem verbundenen Gerät (%s), nicht nach dem Board im Blatt (%s): %s", connected_type, sheet,
                    "einmal, ganze Zeile" if policy.repeat == 1 and policy.char_pause == 0 else "zweimal, %.0f ms je Zeichen" % (policy.char_pause * 1000))


_warned = {"unreadable": False}


def connected_type_from_startmessage(message) -> str:
    """Typ des verbundenen Geräts aus der Startmeldung der LichtMaschine ('LEDs_AutoProg Ver 3: PICO ...'): 'PICO', 'ESP32' oder 'AM328' (jedes andere Gerät mit Typangabe,
    wie in webmobaledlib._connected_type). '' wenn die Meldung keinen Typ nennt (Ver 2 oder älter, keine Meldung)."""
    m = re.search(r"Ver (\d+): (\S+)", str(message or ""))
    if not m or int(m.group(1)) < 3:
        return ""
    token = m.group(2).upper()
    # return BOARD_PICO if token == "PICO" else BOARD_ESP32 if token == "ESP32" else BOARD_NANO  # v1.03 (entfallen)
    return BOARD_PICO if token == "PICO" else BOARD_ESP32S3 if token == "ESP32S3" else BOARD_ESP32 if token == "ESP32" else BOARD_NANO  # v1.03


def type_mismatch(connected, sheet) -> bool:
    """Weicht das verbundene Gerät vom Typ im Blatt ab? Beide als Name ('Nano', 'ESP32', 'Pico', 'AM328', 'PICO', Groß- und Kleinschreibung egal). Ist einer von beiden leer
    (Typ im Blatt nicht eingetragen oder Gerät ohne Typangabe), gibt es keine Abweichung."""
    def norm(name):
        key = str(name or "").strip().upper()
        if key == BOARD_ESP32S3:  # v1.03: der S3 ist ein ESP32 (Blatt: HT_ESP32)
            return BOARD_ESP32  # v1.03
        return BOARD_NANO if key in ("NANO", BOARD_NANO) else key
    c, s = norm(connected), norm(sheet)
    return bool(c) and bool(s) and c != s


_logged_mismatch = {"last": None}


def current_policy(connected_type="") -> Policy:
    """Policy für das Senden. Ist das verbundene Gerät bekannt (connected_type: 'PICO', 'ESP32' oder 'AM328', siehe connected_type_from_startmessage), gilt sein Typ, denn das Gerät
    bestimmt, wie schnell es Zeichen annimmt; UseHardwareHandshake kommt aus Platform_Parameters.csv für diesen Typ. Sonst gilt die eingestellte Plattform (Board im Blatt).
    Nicht lesbar: Policy.fallback() (einmal als Warnung ins Protokoll)."""
    if connected_type:
        policy = policy_for_board_name(connected_type)
        _log_sheet_mismatch(connected_type, policy)
        return policy
    try:
        import proggen.M30_Tools as M30
        import proggen.M02a_Public as M02a
        handshake = bool(M30.Get_Current_Platform_Bool("UseHardwareHandshake", True))
        board = M02a.Get_BoardTyp()
        return Policy.for_board(board, handshake)
    except Exception as ex:                                    # noqa: BLE001
        if not _warned["unreadable"]:
            _warned["unreadable"] = True
            logger.warning("Plattform für das Senden nicht lesbar (%s: %s): sende wie der Nano (zweimal, 5 ms je Zeichen)", type(ex).__name__, ex)
        logger.debug("Plattform nicht lesbar: wie Nano", exc_info=True)
        return Policy.fallback()


# ------------------------------------------------------------------------------------------ Sendeschritt
class TxItem(typing.NamedTuple):
    """Eine Nachricht in der Sendewarteschlange (ein Tupel mit Namen: Index 0 Port, 1 Text wie bisher). text enthält die Wiederholungen schon (Nano: Zeile zweimal).
    char_pause > 0: Zeichen für Zeichen mit dieser Pause danach (Sekunden), sonst die ganze Zeile in einem Schreibvorgang.
    bytewise: Byte für Byte mit flush (ein Schreibvorgang je Byte). after_pause: Pause nach der ganzen Nachricht.
    break_time > 0: kein Text, sondern ein Break: Die Sendeleitung liegt so lange (Sekunden) auf low, danach gilt after_pause."""  # v1.07
    port: object
    text: str
    char_pause: float = 0.0
    after_pause: float = 0.0
    bytewise: bool = False
    break_time: float = 0.0  # v1.07

    @property
    def is_value(self) -> bool:
        """Wert-Nachricht ('#L ...': Farbe, Servo-Position): der zuletzt gesendete Wert gilt, ältere dürfen verfallen. Befehle (@, $, #?, #X ...) nie."""
        return is_value_text(self.text)


def is_value_text(text) -> bool:
    return str(text).lstrip().startswith("#L")


def _port_is_open(port) -> bool:
    return port is not None and bool(getattr(port, "is_open", False))


def write_item(item: TxItem, sleep=time.sleep) -> None:
    """Sendet eine Nachricht wie DoTransactMLLCommand. Schreibfehler gehen an den Aufrufer (Sendethread schließt dann die Verbindung)."""
    port = item.port
    if not _port_is_open(port):
        return
    if item.break_time > 0:  # v1.07
        flush = getattr(port, "flush", None)  # v1.07
        if flush is not None:  # v1.07: vorherige Zeichen zuerst ganz senden
            flush()  # v1.07
        port.break_condition = True  # v1.07
        try:  # v1.07
            sleep(item.break_time)  # v1.07
        finally:  # v1.07: die Leitung nie auf low lassen
            port.break_condition = False  # v1.07
    elif item.char_pause > 0:                                    # Zeichen für Zeichen, nach jedem Zeichen die Pause (auch nach dem letzten: das nächste Telegramm folgt nie sofort)
        for c in item.text:
            if not _port_is_open(port):
                break
            port.write(c.encode())
            sleep(item.char_pause)
    elif item.bytewise:                                        # jedes Byte einzeln bis zum Ende der Übertragung (flush), sonst gehen 26 Bytes ohne Lücke hinaus und der Nano verliert Zeichen
        flush = getattr(port, "flush", None)
        for byte in item.text.encode():
            port.write(bytes([byte]))
            if flush is not None:
                flush()
    else:
        port.write(item.text.encode())
    if item.after_pause > 0:
        sleep(item.after_pause)


def wait_for_line(lines, match, timeout, start=0, sleep=time.sleep):  # v1.07
    """Wartet, bis in der Liste lines (ein rx_listener füllt sie) ab der Stelle start eine Zeile steht, für die match(Zeile) ein Ergebnis liefert, und gibt dieses zurück.
    None, wenn bis timeout (Sekunden) keine kommt."""
    deadline = time.monotonic() + timeout
    while True:
        for line in list(lines[start:]):
            result = match(line)
            if result:
                return result
        if time.monotonic() >= deadline:
            return None
        sleep(0.01)


# ------------------------------------------------------------------------------------------ Warteschlange
def _item_text(item):
    text = getattr(item, "text", None)
    if text is None and isinstance(item, tuple) and len(item) > 1:
        text = item[1]
    return text


def trim_value_messages(q: "queue.Queue", max_items: int = None) -> int:  # v1.01: None = Parameter TxQueueMax
    """Schutz vor einer überfüllten Warteschlange: warten schon max_items Nachrichten oder mehr, werden die ältesten Wert-Nachrichten ('#L ...') verworfen, denn der zuletzt
    gesendete Wert gilt. Befehle werden nie verworfen. Rückgabe: Zahl der verworfenen. Aufrufen nur, wenn die neue Nachricht selbst ein Wert ist."""
    if max_items is None:  # v1.01
        max_items = max(1, int(sheet_value("TxQueueMax")))  # v1.01
    dropped = 0
    with q.mutex:
        pending = q.queue
        while len(pending) >= max_items:
            for index, item in enumerate(pending):
                text = _item_text(item)
                if item is not None and text is not None and is_value_text(text):
                    del pending[index]
                    dropped += 1
                    break
            else:                                              # nur Befehle in der Warteschlange: nichts verwerfen
                break
    if dropped:
        logger.debug("Sendewarteschlange voll (mehr als %d): %d aelteste Werte verworfen", max_items, dropped)
    return dropped


def clear_queue(q: "queue.Queue") -> int:
    """Noch nicht gesendete Nachrichten verwerfen. Die Ende-Kennung (None) des Sendethreads bleibt erhalten. Rückgabe: Zahl der verworfenen."""
    dropped = 0
    while True:
        try:
            item = q.get_nowait()
        except queue.Empty:
            break
        if item is None:
            q.put(None)
            break
        dropped += 1
    if dropped:
        logger.debug("Sendewarteschlange geleert: %d Nachricht(en) verworfen", dropped)
    return dropped


# ------------------------------------------------------------------------------------------ Öffnen und Schließen
WINDOWS_BUSY_ERRORS = (5, 32, 33, 170)  # v1.10: Zugriff verweigert, von einem anderen Prozess benutzt, gesperrt, Ressource wird verwendet
WINDOWS_MISSING_ERRORS = (2, 3)  # v1.10: Datei oder Pfad nicht gefunden


def windows_error_number(error) -> int:  # v1.10
    """Windows-Fehlernummer eines Fehlers beim Öffnen, 0 ohne Nummer. pyserial gibt den ursprünglichen Fehler nur als Text weiter: "... PermissionError(13, 'Text', None, 31)"."""
    number = getattr(error, "winerror", None)
    if number:
        return int(number)
    found = re.findall(r"error\(\d+,.*?, none, (\d+)\)|\[winerror (\d+)\]", str(error), re.IGNORECASE | re.DOTALL)
    return int(found[-1][0] or found[-1][1]) if found else 0


def open_error_kind(error, port="") -> str:  # v1.08
    """Grund, warum sich ein Anschluss nicht öffnen lässt: 'missing', 'rights', 'busy', 'device' (Windows: das Gerät oder sein Treiber meldet einen Fehler, v1.10) oder 'other'. 'Zugriff verweigert' heißt unter Windows belegt, unter Linux und macOS fehlt das Recht."""
    text, code = str(error).lower(), getattr(error, "errno", None)
    if os.name == "nt":
        number = windows_error_number(error)  # v1.10: Python macht auch aus 21, 22 und 31 (Gerät nicht bereit, funktioniert nicht) einen PermissionError
        if number and number not in WINDOWS_BUSY_ERRORS + WINDOWS_MISSING_ERRORS:  # v1.10
            return "device"  # v1.10
        if number in WINDOWS_BUSY_ERRORS or isinstance(error, PermissionError) or any(k in text for k in ("permissionerror", "access is denied", "zugriff", "errno 13", "busy")):
            return "busy"
        return "missing" if "filenotfounderror" in text else "other"
    if port and str(port).startswith("/") and not os.path.exists(port):
        return "missing"
    if code in (errno.EBUSY, errno.EAGAIN) or any(k in text for k in ("busy", "errno 11]", "errno 16]", "exclusively lock")):
        return "busy"
    if isinstance(error, PermissionError) or code in (errno.EACCES, errno.EPERM) or any(k in text for k in ("permission denied", "permissionerror", "errno 13]")):
        return "rights"
    return "other"


def port_group(port) -> str:  # v1.08
    """Gruppe, der der Anschluss gehört (dialout, unter Arch Linux uucp); '' ohne eigene Gruppe oder wenn sie sich nicht lesen lässt"""
    try:
        import grp
        name = grp.getgrgid(os.stat(port).st_gid).gr_name
    except (ImportError, OSError, KeyError):
        return ""
    return "" if name in ("root", "wheel") else name


def make_port(serial_module, port, baudrate: int = None, timeout=2, write_timeout=None):  # v1.01: baudrate None = Parameter SerialBaudrate
    """Serielle Verbindung anlegen, noch nicht geöffnet (port darf None sein und später gesetzt werden). 8N1 wie InitComPort."""
    ser = serial_module.Serial()                               # ohne Port, noch nicht geöffnet
    ser.port = port
    ser.baudrate = baudrate if baudrate else max(1, int(sheet_value("SerialBaudrate")))  # v1.01 (vorher: baudrate = BAUDRATE)
    ser.timeout = timeout
    if write_timeout is not None:
        ser.write_timeout = write_timeout
    ser.parity = serial_module.PARITY_NONE
    ser.stopbits = serial_module.STOPBITS_ONE
    ser.bytesize = serial_module.EIGHTBITS
    return ser


def open_port(serial_module, port, dtr_on: bool, *, rts_on=None, baudrate: int = None, timeout=2, write_timeout=None, before_open=None, after_open=None):
    """Serielle Verbindung öffnen: erst alle Eigenschaften setzen, DTR und RTS (außer beim Pico) AUS, dann open(). Beim klassischen serial.Serial(port, ...) steigt DTR beim Öffnen
    und setzt den Nano zurück. 8N1 wie InitComPort. rts_on: Vorgabe wie dtr_on, ausnahmsweise abweichend (headless_dyn_config: Pico mit DTR an, RTS aus).
    before_open(ser) und after_open(ser, Millisekunden) erlauben dem Aufrufer eigene Protokollzeilen."""
    return open_prepared(make_port(serial_module, port, baudrate, timeout, write_timeout), dtr_on, rts_on=rts_on, before_open=before_open, after_open=after_open)


def open_prepared(ser, dtr_on: bool, *, rts_on=None, before_open=None, after_open=None):
    """Eine mit make_port angelegte Verbindung öffnen (DTR und RTS wie bei open_port). rts_on=True lässt RTS unverändert (pyserial-Standard: an), auch wenn dtr_on False ist."""
    if not dtr_on:
        ser.dtr = False
    if not (dtr_on if rts_on is None else rts_on):
        ser.rts = False
    if before_open is not None:
        before_open(ser)
    t_open = time.monotonic()
    ser.open()
    if after_open is not None:
        after_open(ser, (time.monotonic() - t_open) * 1000)
    return ser


def pulse_esp32_reset(ser, hold: float = 0.15, sleep=time.sleep) -> None:
    """Neustart des ESP32 über die Auto-Reset-Schaltung: DTR aus (GPIO0 hoch, normaler Start), RTS für hold Sekunden an (EN niedrig), dann RTS aus. Fehler gehen an den Aufrufer."""
    ser.dtr = False
    ser.rts = True
    sleep(hold)
    ser.rts = False


def pulse_nano_reset(ser, hold: float = 0.250, sleep=time.sleep, on_rts=None) -> None:
    """Reset-Puls für die Nano-Erkennung (Excel M07_COM_Port: Version K): zuerst RTS an (manche Module brauchen RTS high, um senden zu dürfen; ein Fehler dabei wird nur
    protokolliert), dann DTR für hold Sekunden an und wieder aus (steigende Flanke setzt den Arduino zurück, die fallende wird ignoriert). RTS bleibt an. Ein Fehler beim
    DTR-Puls geht an den Aufrufer (Erkennung: -3, Arduino nicht zurücksetzbar). on_rts(ser) wird nach dem Einschalten von RTS aufgerufen (Protokollzeile)."""
    try:
        ser.rts = True
    except Exception:                                          # noqa: BLE001
        logger.debug("RTS vor dem Reset-Puls nicht eingeschaltet", exc_info=True)
    else:
        if on_rts is not None:
            on_rts(ser)
    ser.dtr = True
    sleep(hold)
    ser.dtr = False


def lines_off(ser) -> bool:
    """RTS und DTR ausschalten, zuerst RTS, dann DTR: nie DTR=0 bei RTS=1 (das hält den ESP32 im Reset). Fehler werden nur protokolliert. Rückgabe: ob es gelang."""
    try:
        ser.rts = False
        ser.dtr = False
        return True
    except Exception:                                          # noqa: BLE001
        logger.debug("DTR/RTS vor dem Schliessen nicht ausgeschaltet", exc_info=True)
        return False


def close_port(ser, dtr_on: bool) -> None:
    """Anschluss schließen. Vorher DTR und RTS ausschalten (außer beim Pico): der Treiber behält den letzten Pegel nach dem Schließen eventuell bei (Issue 129)."""
    if ser is None:
        return
    if not dtr_on:
        lines_off(ser)
    ser.close()


# ------------------------------------------------------------------------------------------ Anschlussliste (eine Quelle)  # v1.05
# Dateien der Testgeraete (fake_start.py) im Datenordner. Anschluss -> Wert; TEST_OFFEN ist eine Liste von Anschluessen  # v1.05
TEST_NAMEN = "com0com_test_namen.json"
TEST_ARTEN = "com0com_test_arten.json"
TEST_USB = "com0com_test_usb.json"
TEST_OFFEN = "com0com_fake_offen.json"


def com0com_registry() -> dict:  # v1.05
    """Anschluesse aus HKLM\\HARDWARE\\DEVICEMAP\\SERIALCOMM, {Name: 'COMn'}. pyserial zaehlt die com0com-Ports nicht auf, die Registry schon. Nur Windows, sonst {}."""
    if os.name != "nt":
        return {}
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DEVICEMAP\SERIALCOMM") as key:
            eintraege = [winreg.EnumValue(key, i) for i in range(winreg.QueryInfoKey(key)[1])]
        return {str(name): str(value) for name, value, _typ in eintraege}
    except OSError:
        return {}


def com0com_ports() -> list:  # v1.05
    """Die com0com-Anschluesse der Registry, sortiert nach ihrem Namen dort; bei einem Fehler []."""
    try:
        return [port for _name, port in sorted((k, str(v).upper()) for k, v in com0com_registry().items() if "com0com" in k.lower())]
    except Exception:                                          # noqa: BLE001
        return []


def lies_testdatei(name, typ=dict):  # v1.05
    """Inhalt einer Datei der Testgeraete (TEST_...), die Anschluesse in Grossbuchstaben. Fehlt sie, ist sie kaputt oder kein typ (dict oder list): leer."""
    try:
        import json
        import userdata
        with open(os.path.join(userdata.data_dir(), name), encoding="utf-8") as f:
            daten = json.load(f)
        if isinstance(daten, typ):
            return {str(k).upper(): v for k, v in daten.items()} if typ is dict else [str(x).upper() for x in daten]
    except Exception:                                          # noqa: BLE001
        pass
    return typ()


def _nur_com0com(lesen) -> set:  # v1.05
    """Die Anschluesse aus lesen(), die in der Registry wirklich zu com0com gehoeren: ein veralteter Eintrag trifft nie ein echtes Geraet.
    Zuerst die Registry (billig, ohne Nebenwirkung): ohne com0com kein Zugriff auf den Datenordner (userdata.data_dir legt ihn an)."""
    com0com = set(com0com_ports())
    return com0com & set(lesen()) if com0com else set()


def com0com_names() -> dict:  # v1.05
    """Beschreibungen der Testanschluesse {COMn: Text}; ohne Eintraege ist die Testfunktion aus."""
    return {k: str(v) for k, v in lies_testdatei(TEST_NAMEN).items()}


def com0com_usb() -> dict:  # v1.05
    """USB-Daten der Fakes: {COMn: {"usbid": "VID:PID", "description", "manufacturer", "product"}}, ohne ungueltige Eintraege."""
    return {k: v for k, v in lies_testdatei(TEST_USB).items() if isinstance(v, dict) and re.fullmatch(r"[0-9A-Fa-f]{4}:[0-9A-Fa-f]{4}", str(v.get("usbid", "")))}


def ist_testfake(port) -> bool:  # v1.05
    """Ist der Anschluss ein com0com-Testport? port: ListPortInfo (seine Hardware-Kennung ist 'com0com' oder endet nach der USB-Kennung des Fake darauf) oder der Name ('COM41')."""
    if hasattr(port, "device"):
        return str(getattr(port, "hwid", "") or "").lower().endswith("com0com")
    return str(port).strip().upper() in testfake_ports()


def com0com_extra(known) -> list:  # v1.05
    """com0com-Ports der Registry, die in known (Liste von ListPortInfo) fehlen, als ListPortInfo. Nur mit Eintraegen in com0com_test_namen.json, sonst []."""
    ports = com0com_ports()
    namen = com0com_names() if ports else {}
    if not namen:
        return []
    from serial.tools.list_ports_common import ListPortInfo
    usb = com0com_usb()
    vorhanden = {str(p.device).upper() for p in known}
    res = []
    for port in dict.fromkeys(ports):
        if port in vorhanden:
            continue
        info = ListPortInfo(port, skip_link_detection=True)
        info.description = namen.get(port, "com0com (virtuell)")
        info.hwid = "com0com"  # keine USB-Kennung (vid None): nur mit 'Unbekannte Ports anzeigen'
        daten = usb.get(port) if port in namen else None  # v1.05: Fake mit USB-Kennung: erkannt wird es wie ein echtes Geraet nach detectionRules
        if daten:
            info.vid, info.pid = (int(x, 16) for x in daten["usbid"].split(":"))
            info.hwid = "USB VID:PID=%04X:%04X com0com" % (info.vid, info.pid)
            info.description = str(daten.get("description") or "") or info.description
            info.manufacturer, info.product = daten.get("manufacturer") or None, daten.get("product") or None
        res.append(info)
    return res


def testfake_ports() -> set:  # v1.05
    """Anschluesse der Fakes auf der Seite von webMLL."""
    return _nur_com0com(com0com_names)


def com0com_fake_ports() -> set:  # v1.05
    """Anschluesse, an denen ein Fake laeuft (die andere Seite des Paars). Sie sind in der Geraeteauswahl gesperrt."""
    return _nur_com0com(lambda: lies_testdatei(TEST_OFFEN, list))


def testfake_art(port):  # v1.05
    """Art des Fake am Anschluss (nano_old, uno, esp32, ...); None bei echten Anschluessen und ohne Eintrag."""
    art = lies_testdatei(TEST_ARTEN).get(str(port).strip().upper()) if ist_testfake(str(port)) else None
    return str(art) if art else None


def testfake_plattform(port) -> str:  # v1.05
    """Plattform des Fake am Anschluss: 'AM328' (Nano und Uno), 'ESP32', 'PICO' oder '' (kein Fake, stummes Geraet oder Art nicht eingetragen)."""
    art = testfake_art(port) or ""
    return next((plattform for anfang, plattform in (("nano", "AM328"), ("uno", "AM328"), ("esp32", "ESP32"), ("pico", "PICO")) if art.startswith(anfang)), "")


def list_com_ports(include_links=False) -> list:  # v1.05
    """Die Anschlussliste von webMLL (ListPortInfo): pyserial plus die com0com-Testports. Die einzige Stelle, die Anschluesse ermittelt; ohne com0com_test_namen.json genau pyserial."""  # v1.05
    modul = sys.modules.get("serial.tools.list_ports")  # v1.05: das geladene Modul, nicht 'from serial.tools import ...' (Tests ersetzen sys.modules['serial'] durch einen Platzhalter und patchen das echte Modul)
    if modul is None:  # v1.05
        import serial.tools.list_ports as modul  # v1.05
    # echte = list(modul.comports(include_links=include_links))  # v1.05 (entfallen)
    got = _COMPORTS_LOCK.acquire(timeout=COMPORTS_TIMEOUT)  # v1.06
    if not got:  # v1.06
        logger.warning("Aufzaehlung der Anschluesse: Sperre nach %.1f s nicht frei, es wird ohne Sperre aufgezaehlt", COMPORTS_TIMEOUT)  # v1.06
    try:  # v1.06
        echte = list(modul.comports(include_links=include_links))  # v1.05: Zugriff beim Aufruf (Tests ersetzen comports)
    finally:  # v1.06
        if got:  # v1.06
            _COMPORTS_LOCK.release()  # v1.06
    try:  # v1.05: die Testfunktion darf die Liste der echten Anschluesse nie stoeren
        return echte + com0com_extra(echte)  # v1.05
    except Exception:                                          # noqa: BLE001  # v1.05
        logger.debug("com0com-Testports nicht ermittelt", exc_info=True)  # v1.05
        return echte  # v1.05


# ------------------------------------------------------------------------------------------ Protokoll der Steuerleitungen
def _level(value) -> str:
    return "?" if value is None else ("1" if value else "0")


def esp32_reset_hint(dtr, rts) -> str:
    """Wirkung von DTR und RTS an der üblichen Auto-Reset-Schaltung des ESP32 (zwei Transistoren, wie auf den Entwicklungsplatinen):
    RTS=1 bei DTR=0 hält den Chip im Reset (EN niedrig), DTR=1 bei RTS=0 zieht GPIO0 nach unten (Download-Modus beim nächsten Reset), sonst läuft er.
    Gilt nur für Platinen mit dieser Schaltung; der Pegel am Chip ist daraus abgeleitet, nicht gemessen."""
    if dtr is None or rts is None:
        return ""
    if rts and not dtr:
        return "  => ESP32 (übliche Schaltung): Reset wird gehalten (EN niedrig)"
    if dtr and not rts:
        return "  => ESP32 (übliche Schaltung): GPIO0 niedrig (Download-Modus beim nächsten Reset)"
    return "  => ESP32 (übliche Schaltung): läuft"


def signal_text(ser) -> str:
    """Zustand der Steuerleitungen eines seriellen Anschlusses als Text für das Protokoll, zum Beispiel
    'DTR=0 RTS=0 | CTS=0 DSR=0 RI=0 CD=0'.
    DTR und RTS sind die Werte, die das Programm gesetzt hat (pyserial merkt sie sich); was der Treiber beim Öffnen und Schließen wirklich an die Leitungen legt,
    sieht man daran nicht. CTS, DSR, RI und CD liest pyserial vom Anschluss (nur bei offenem Anschluss, sonst '?'). 1 = Leitung aktiv (im RS232-Sinn; am Pin liegt dann Low).
    Netzwerkverbindungen (WLAN) haben keine Steuerleitungen."""
    if ser is None:
        return "kein Anschluss"
    if not hasattr(type(ser), "cts"):                          # TcpPort, telnetlib; nicht hasattr(ser, ...): bei einem geschlossenen Anschluss löst die Eigenschaft einen Fehler aus
        return "keine Steuerleitungen (Netzwerkverbindung)"
    values = {}
    for name in ("dtr", "rts"):
        try:
            values[name] = bool(getattr(ser, name))
        except Exception:                                      # noqa: BLE001
            values[name] = None
    is_open = bool(getattr(ser, "is_open", False))
    for name in ("cts", "dsr", "ri", "cd"):
        try:
            values[name] = bool(getattr(ser, name)) if is_open else None
        except Exception:                                      # noqa: BLE001
            values[name] = None
    return "DTR=%s RTS=%s | CTS=%s DSR=%s RI=%s CD=%s" % (  # v1.04: ohne ESP32-Hinweis
        _level(values["dtr"]), _level(values["rts"]), _level(values["cts"]), _level(values["dsr"]), _level(values["ri"]), _level(values["cd"]))


# ------------------------------------------------------------------------------------------ Zeitgeber
_timer = {"done": False}


def ensure_fine_timer() -> bool:
    """Windows mit Python 3.10: time.sleep hat nur 15,6 ms Auflösung, eine Pause von 5 ms je Zeichen würde dreimal so lang. Stellt die Zeitgeberauflösung auf 1 ms
    (winmm.timeBeginPeriod). Ab Python 3.11 hat time.sleep auf Windows einen hochauflösenden Zeitgeber, Linux und macOS brauchen nichts. Einmal je Programmlauf; Rückgabe: ob eingestellt."""
    if _timer["done"]:
        return False
    _timer["done"] = True
    if sys.platform != "win32" or sys.version_info >= (3, 11):
        return False
    try:
        import atexit
        import ctypes
        winmm = ctypes.windll.winmm
        if winmm.timeBeginPeriod(1) == 0:
            atexit.register(winmm.timeEndPeriod, 1)
            logger.debug("Zeitgeberauflösung 1 ms eingestellt (Python %d.%d unter Windows)", sys.version_info[0], sys.version_info[1])
            return True
    except Exception:                                          # noqa: BLE001
        logger.debug("Zeitgeberauflösung nicht eingestellt", exc_info=True)
    return False
