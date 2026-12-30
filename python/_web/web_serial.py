# Datei-Version: 1.68 (2026-12-30) - web_serial.py
# ----------------------------------------------------------------------------------------------
# Name:           web_serial.py
# Path:           _web/web_serial.py
# Version:        1.68
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.68  2026-12-30  Issue 531: Abriss auch beim Senden erkennen und danach selbst neu verbinden, während des Hochladens nicht von selbst verbinden. Zeilen mit '# v1.68'
#   1.67  2026-12-30  Der Neustart über ~MLLRESET prüft die laufende Konfigurationsübertragung nicht mehr selbst, die Prüfung in reset_device gilt für alle Geräte. Zeilen mit '# v1.67'
#   1.66  2026-12-29  Issue 500: eigene Meldung beim Verbinden, wenn das Gerät unter Windows einen Fehler meldet (bisher: von einem anderen Programm benutzt). Zeilen mit '# v1.66'
#   1.65  2026-12-29  Issue 531: Reset über DTR/RTS (Nano, ESP32) wird während einer Konfigurationsübertragung abgelehnt, wie beim Pico schon (ein Reset mitten in der Übertragung startet das Gerät neu). Zeilen mit '# v1.65'
#   1.64  2026-12-29  Issue 531: connect_monitor gibt den Anschluss bei einem Fehlschlag unter der Verbindungssperre frei (vorher danach, ein parallel geöffneter Anschluss blieb verwaist). Zeilen mit '# v1.64'
#   1.63  2026-12-29  Issue 531: die automatische Neuverbindung setzt quiet nur noch unter der Verbindungssperre (vorher ohne Sperre, konnte einen Dialog des Anwenders stummschalten). Zeilen mit '# v1.63'
#   1.62  2026-12-29  Issue 531: connect_if_not_connected prüft unter der Verbindungssperre, verbindet aber außerhalb davon; Fehlermeldungen und Geräteauswahl halten die Sperre nicht mehr. Zeilen mit '# v1.62'
#   1.61  2026-12-29  Verbinden mit der LichtMaschine Pro unter Linux: startet das Gerät beim Öffnen neu, wartet das Verbinden bis zu 4 s auf die Startmeldung (vorher 2 s, der ESP32 braucht bis zu 2,5 s). Zeilen mit '# v1.61'
#   1.60  2026-12-29  Issue 487: Rückmeldungen mit falscher Prüfsumme werden verworfen und die gelesenen Bytes neu ausgewertet, die ganze Nachricht hat eine Frist, nur 0xD0 beginnt eine Rückmeldung. Issue 330: eigene Meldung, wenn unter Linux das Recht auf den Anschluss fehlt. Zeilen mit '# v1.60'
#   1.59  2026-12-26  Firmware-Version des rechten Arduino (DCC, Selectrix, LNet): einmal je Anschluss nach dem Verbinden abfragen (_query_right_arduino, send_break); nach einem Wechsel des Protokolls erneut, bei CAN nicht. Zeilen mit '# v1.59'
#   1.58  2026-12-28  Issue 290: CH340, CH341 und FTDI als möglicher ESP32; Nano-Bootloader vor der ESP32-Prüfung, modales Wartefenster (Zusammenführung mit main)
#   1.57  2026-12-28  Issues 429 und 430: die letzte Nachricht vor dem Trennen geht nicht mehr verloren, Meldungen beim Verbinden halten die Verbindungssperre nicht mehr. Zeilen mit '# v1.57'
#   1.56  2026-12-28  Issue 450: Meldung des Serial Monitors zu einem belegten Anschluss wird übersetzt. Zeilen mit '# v1.56'
#   1.55  2026-12-27  Issue 334: Die Liste der schon mit esptool geprüften Anschlüsse liegt in headless_usb_detect und wird beim Abziehen geleert. Zeilen mit '# v1.55'
#   1.36  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.33  2026-11-28  Version 5.61: Fehlermeldung beim Verbinden unterscheidet: keine Antwort / unlesbare Zeichen (anderes Programm oder falsche Baudrate); Knopfname Zum Arduino schicken; Hinweis Uno wie Nano (neu). Zeilen mit # v1.32
#   1.34  2026-11-28  Version 5.67: Verbinden scheitert beim Oeffnen: ist der Anschluss am Rechner nicht vorhanden (Geraet nicht angesteckt), oeffnet sich ohne Rueckfrage die Geraeteauswahl (wie bei den Testtasten); ist er vorhanden, aber nicht zu oeffnen, fragt das Programm mit Ja/Nein (statt Ja/Nein/Abbrechen, Nein und Abbrechen wirkten gleich) und nennt als wahrscheinlichen Grund ein anderes Programm. Zeilen mit '# v1.34'
#   1.35  2026-11-28  Version 5.84: send_to_ARDUINO_servo sendet wie der Excel-Dialog Servo Test (Excel 3.6.0, SendMLLCommandEx mit Pause 0): ganze Zeile ohne Pause je Zeichen, beim Nano zweimal und danach LED-Anzahl * 33 us + 1 ms, beim ESP32 und Pico einmal (servo_send_mode, Plattform-Parameter UseHardwareHandshake); vorher maxLEDcnt * 0,2 ms je Zeichen (Tester-Log: ESP32 mit 344 LEDs 1,4 s je Nachricht, minutenlanger Stau); neu clear_tx_queue. Zeilen mit '# v1.35'
#   1.32  2026-11-27  port_type: Plattform nach den Regeln detectionRules in csv/Lichtmaschinen_prop.json (headless_usb_detect) statt fester Regeln. Zeilen mit '# v1.32'
#   1.31  2026-11-27  cfg_lines: Zeilen mit ~MLLCFG oder ~MLLERR gehen waehrend einer Konfigurationsuebertragung (Setup uebertragen, schneller Weg) ueber die bestehende Verbindung an die Uebertragung statt in den Serial Monitor (headless_dyn_config.SharedLink). Zeilen mit '# v1.31'
#   1.37  2026-11-30  Version 5.85: Sendeablauf wie Excel 3.6.0: send_to_ARDUINO beim Nano (ohne Hardware-Handshake) zweimal mit 5 ms je Zeichen, beim ESP32 und Pico (UseHardwareHandshake) einmal ohne Pause, WLAN (TcpPort) ganze Zeile; send_to_ARDUINO_servo schreibt beim Nano Byte fuer Byte mit flush (wie Excel WriteFile je Byte) und hat extra_pause (200 ms nach einer Nachricht); neu _trim_tx_queue (hoechstens TX_QUEUE_MAX wartende Nachrichten, die aeltesten Werte '#L' werden verworfen) und _excel_platform. Zeilen mit '# v1.37'
#   1.38  2026-12-11  Version 6.21, Issue 129 (LM Pro haengt nach Trennen/Neu verbinden im Reset): vor dem Schliessen des Anschlusses werden DTR und RTS ausgeschaltet
#                     (ausser beim Pico), damit kein Reset-Pegel am Geraet stehen bleibt (_close_serial)
#   1.39  2026-12-11  Issue 129: Das Verbindungsprotokoll nennt die Steuerleitungen (DTR, RTS, CTS, DSR, RI, CD, signal_text) beim Öffnen (vor und nach open()), nach der Wartezeit,
#                     nach der Startmeldung und beim Schließen (vorher, nach dem Ausschalten, danach), dazu den Grund der Entscheidung für DTR/RTS (_dtr_reason), die USB-Daten des Anschlusses,
#                     die Reset-Meldung des ESP32 (Boot-ROM, 'rst:') und die Zeit bis zur Startmeldung. Schließen nennt den Anlass (_close_serial mit grund).
#                     Korrektur (Protokoll des Testers: ESP32 am CP210x wurde beim automatischen Verbinden beim Start mit DTR und RTS an geöffnet und zurückgesetzt, weil im Blatt noch Pico stand):
#                     DTR und RTS richten sich beim Öffnen nach dem Typ des Anschlusses laut USB-Kennung (Pico an, Nano/Uno und ESP32 aus) und erst danach nach dem Board im Blatt (_dtr_for_port);
#                     Schließen schaltet RTS vor DTR aus (nie DTR=0 bei RTS=1) und folgt dem Zustand beim Öffnen (_dtr_on_open), nicht dem Blatt
#   1.40  2026-12-13  Serielle Schicht vereinheitlicht (neues Modul serial_transport 1.00): Wiederholung, Pause je Zeichen und Pause nach der Nachricht je Plattform (Policy, current_policy), Sendeschritt (TxItem, write_item),
#                     Warteschlange (trim_value_messages, clear_queue), Öffnen und Schließen mit DTR und RTS (open_port, lines_off), signal_text und esp32_reset_hint wohnen dort (hier weiter importierbar).
#                     Excel 3.6.0 genau: die Pause folgt auf jedes Zeichen, auch auf das letzte; DynamicSleep rundet ((LEDs * 33) + 500) / 1000 wie VBA auf eine ganze Millisekunde (vorher abgeschnitten, bis 1 ms zu kurz);
#                     unlesbare Plattform wird einmal als Warnung protokolliert; Windows mit Python 3.10: Zeitgeberauflösung 1 ms. Zeilen mit '# v1.40'
#                     Senden nach dem tatsächlich verbundenen Gerät (Typ aus der Startmeldung, _send_policy), das Board im Blatt ist der Rückfall.
#                     Gelöscht: toter Zweig 'burst' im Sendethread und ARDUINO_has_readbuffer (war immer False und wurde nicht mehr gelesen)
#                     Verbinden: die feste Wartezeit von 1 s vor der ersten Anfrage '#?' entfällt (kein Reset beim Verbinden); der Reconnect dauert damit rund 1 s weniger.
#                     Die Anfrage '#?' wird wie in Excel 3.6.0 alle 100 ms wiederholt, höchstens 20 Versuche (vorher alle 1 s, 4 Versuche)
#                     Trennen: der Empfangsthread wird mit cancel_read sofort aus dem wartenden read() geholt (vorher bis zu 2 s Wartezeit bis zum Zeitlimit des Lesens)
#   1.41  2026-12-14  Verbinden hängt nicht mehr, wenn der Treiber write() oder flush() nie beendet (ESP32-S3 am nativen USB, COM24): Zeitlimit für Schreiben beim Verbinden
#                     (connect_write_timeout, 2 s, nur während des Handshakes, danach wie vorher), flush() und Schließen nach einem Fehler mit Frist (_call_limited);
#                     ein blockiertes Schreiben endet mit 'dropped', der Anschluss wird geschlossen, die Protokollzeile nennt den Grund. Zeilen mit '# v1.41'
#   1.42  2026-12-15  Plattformparameter aus csv/Platform_Parameters.csv (serial_transport 1.01): Abstand und Höchstzahl der Anfragen '#?' beim Verbinden (connect_values), Grenze der Sendewarteschlange (TxQueueMax); Kommentare ohne Excel-Bezug; die ungenutzte Funktion _excel_platform entfällt. Zeilen mit '# v1.42'
#   1.43  2026-12-15  ESP32-S3: keine Antwort beim Verbinden an einem USB-Stecker (USB oder UART): der Hinweis nennt den anderen USB-Stecker des Boards (_s3_cable_hint). Zeilen mit '# v1.43'
#   1.44  2026-12-16  Verbinden nach der Geräteauswahl (connect_silent(chip_check=True)): bleibt die Info (Startmeldung) aus, prüft esptool einmalig den Chip (chip_check_needed, verify_esp32_chip, unter PORT_ACCESS_LOCK, höchstens einmal je Anschluss und Programmlauf); die Geräteauswahl nutzt dieselbe Funktion. Zeilen mit '# v1.44'
#   1.45  2026-12-17  Version 6.40: Keine Startmeldung von einem Gerät, das die Geräteauswahl als anderes MobaLedLib-Gerät erkannt hat (~MLLINFO, zum Beispiel PICOSERVO = PicoServo-Tiny):
#                     eigene Meldung „Keine LichtMaschine an diesem Anschluss“ statt des allgemeinen Textes (RECEIVE_LED_COLOR_PER_RS232); ein Pico ohne Antwort bekommt den Hinweis auf eine andere
#                     Firmware und die BOOTSEL-Taste (_other_device_type, _pico_no_answer_hint). Anlass: Log eines Testers, Pico mit PicoServo-Tiny V1.2. Zeilen mit '# v1.45'
#   1.46  2026-12-18  Jeder erfolgreich geöffnete USB-Anschluss wird als Einstellung serportname gemerkt (_remember_port; bei durchgefallener Prüfung in connect_silent wieder der alte Wert): sie stand nach einem Gerätewechsel noch auf dem früheren Anschluss. Zeilen mit '# v1.46'
#   1.47  2026-12-21  reset_device und reset_kind: Reset des Geräts über die Steuerleitungen bei offenem Anschluss (Nano/Uno: DTR-Puls, ESP32: RTS-Puls); der Anschluss bleibt offen (Serieller Monitor, Knopf Reset auslösen). Zeilen mit '# v1.47'
# ----------------------------------------------------------------------------------------------
"""Serielle Verbindung zum Arduino/Pico ohne Tk (Mixin fuer HeadlessAppController).

Entspricht dem, was im Tk-Programm pyMobaLedLib.py (connect, connectIP, disconnect, send_to_ARDUINO,
send_ledcolor_to_ARDUINO, determine_ARDUINO_Properties_from_Startmessage) und SerialMonitorPage.py
(SerialThread/ReadLine) zusammen machen, aber:

  * ohne Tk: Senden und Empfangen laufen in eigenen Threads (statt mit Tk-"after" und einer Queue, die die
    Seite alle 100 ms leert),
  * Empfangene Zeilen landen in RxLog (statt in einer Queue mit maxsize=100, die den Empfangsthread blockiert,
    wenn niemand sie leert),
  * Telnet (WLAN-Pico) laeuft ueber einen einfachen TCP-Port, weil telnetlib ab Python 3.13 fehlt.

Die Methoden und Attribute haben dieselben Namen wie im Original, damit der uebersetzte Code
(M06, M07, M08 ... und die Testtasten) unveraendert darauf zugreifen kann.
"""
from __future__ import annotations

import logging
import queue
import re
import select
import socket
import sys  # v1.48
import hmac
import threading
import time
from collections import deque
try:  # v1.04
    from _web.web_i18n import tr  # v1.04
except ImportError:                                   # aeltere Installation ohne web_i18n.py: Texte bleiben deutsch  # v1.04
    def tr(text, **values):  # v1.04
        return text.format(**values) if values else text  # v1.04

logger = logging.getLogger(__name__)

# v1.20: Ein Zugriff auf einen seriellen Anschluss gleichzeitig: Verbinden (Oeffnen und Handshake), Abfragen der Geraeteauswahl (Typ, Version, MLLIDENT, Bootloader) und die Erkennung
# (DetectArduino, Get_Arduino_Baudrate). Reihenfolge der Sperren immer: SerialMixin._conn_lock, dann PORT_ACCESS_LOCK, dann M07._DETECT_LOCK. Wiedereintrittsfaehig (RLock).
from serial_transport import (BOARD_ESP32, BOARD_NANO, PORT_ACCESS_LOCK, RESET_ANSWER_TIMEOUT, TX_QUEUE_MAX, TxItem, board_key, boot_seen, resets_on_open, board_needs_dtr, clear_queue, connected_type_from_startmessage, current_policy, connect_values, ensure_fine_timer, esp32_reset_hint,  # noqa: E402,F401  # v1.40
                                       is_value_text, lines_off, open_error_kind, open_port, pulse_esp32_reset, pulse_nano_reset, signal_text, trim_value_messages, windows_error_number, write_item)  # noqa: E402,F401  # v1.40, v1.47 (BOARD_ESP32, BOARD_NANO, board_key, pulse_esp32_reset, pulse_nano_reset): Regeln und Werkzeuge der seriellen Verbindung (Namen bleiben hier importierbar)
from headless import headless_ports as HP  # v1.53
from headless import headless_usb_detect as _UD  # v1.55
from headless import headless_right_arduino as RA  # v1.59
from _web.web_shared_jobs import upload_running  # v1.68


def _call_limited(func, seconds):  # v1.41
    """func() in einem eigenen Thread mit Frist aufrufen (flush() oder close() koennen im Treiber nie zurueckkehren). Rueckgabe (fertig, Fehler); fertig False: nach seconds nicht beendet."""  # v1.41
    result = {"error": None}  # v1.41

    def worker():  # v1.41
        try:  # v1.43
            func()  # v1.41
        except Exception as ex:                           # noqa: BLE001  # v1.41
            result["error"] = ex  # v1.41

    t = threading.Thread(target=worker, name="serial-limited", daemon=True)  # v1.41
    t.start()  # v1.41
    t.join(seconds)  # v1.41
    return (not t.is_alive()), result["error"]  # v1.41


def _const(name: str, default):
    try:
        import mlpyproggen.DefaultConstants as DF
        return getattr(DF, name, default)
    except Exception:                                     # noqa: BLE001
        return default


# ------------------------------------------------------------------------------------------ Empfangspuffer
class RxLog:
    """Ersatz fuer die Queue des Tk-Programms: nimmt Zeilen auf und blockiert nie.

    Die Web-Seite "Serial Monitor" liest mit lines_since(seq) alles, was neu ist."""

    def __init__(self, on_line=None, maxlen: int = 3000):
        self._lines: deque = deque(maxlen=maxlen)
        self._seq = 0
        self._lock = threading.Lock()
        self.on_line = on_line

    def put(self, text, *args, **kwargs):
        text = str(text)
        with self._lock:
            self._seq += 1
            self._lines.append((self._seq, time.time(), text))
        if self.on_line:
            try:
                self.on_line(text)
            except Exception:                             # noqa: BLE001
                logger.debug("on_line fehlgeschlagen", exc_info=True)

    def lines_since(self, seq: int):
        """-> (neue Folgenummer, [(Zeit, Text), ...])"""
        with self._lock:
            new = [(t, s) for (n, t, s) in self._lines if n > seq]
            return self._seq, new

    def qsize(self) -> int:
        return 0

    def clear(self):
        with self._lock:
            self._lines.clear()


# ------------------------------------------------------------------------------------------ TCP statt telnetlib


TCP_DEAD_AFTER = 15  # v1.48: Sekunden, nach denen eine Gegenstelle ohne Antwort als verloren gilt


def watch_socket(sock):  # v1.48
    """Verbindung vom Betriebssystem ueberwachen lassen (Issue 245): Wird die LichtMaschine ausgeschaltet, kommt weder FIN noch RST an und recv() wartet endlos.
    Leerlauf: Keep-Alive (nach 5 s, dann alle 2 s, 5 Versuche). Gesendete, aber unbestaetigte Daten (zum Beispiel Testtasten): eigene Frist, das Keep-Alive ruht solange.
    Danach meldet recv() einen Fehler und der Empfangsthread ruft _connection_lost auf. Was das Betriebssystem nicht kennt, entfaellt."""
    idle, interval, count = 5, 2, 5
    tcp = socket.IPPROTO_TCP
    options = [(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)]
    if sys.platform == "win32":
        options.append((tcp, 5, TCP_DEAD_AFTER))                                  # TCP_MAXRT (Sekunden), hat in Python keinen Namen
    else:
        options.append((tcp, getattr(socket, "TCP_KEEPIDLE", 0x10), idle))         # macOS: TCP_KEEPALIVE = 0x10
        options.append((tcp, getattr(socket, "TCP_KEEPINTVL", None), interval))
        options.append((tcp, getattr(socket, "TCP_KEEPCNT", None), count))
        options.append((tcp, getattr(socket, "TCP_USER_TIMEOUT", None), TCP_DEAD_AFTER * 1000))  # Linux
        if sys.platform == "darwin":
            options.append((tcp, 0x80, TCP_DEAD_AFTER))                            # TCP_RXT_CONNDROPTIME (Sekunden)
    for level, name, value in options:
        if name is None:
            continue
        try:
            sock.setsockopt(level, name, value)
        except OSError:
            logger.debug("Socket-Option %s nicht gesetzt", name, exc_info=True)
    if sys.platform == "win32":
        try:
            sock.ioctl(socket.SIO_KEEPALIVE_VALS, (1, idle * 1000, interval * 1000))
            sock.setsockopt(tcp, socket.TCP_KEEPCNT, count)                        # ab Windows 10 1709, vorher fest 10 Versuche
        except (OSError, AttributeError):
            logger.debug("Keep-Alive-Zeiten nicht gesetzt", exc_info=True)


class TcpPort:
    """Minimaler Ersatz fuer telnetlib.Telnet / serial.Serial bei einer IP-Verbindung (WLAN-Pico)."""

    def __init__(self, host: str, port: int = 23, timeout: float = 5.0):
        try:
            self.sock = socket.create_connection((host, port), timeout=timeout)
        except UnicodeError as error:  # v1.08: Adresse mit zu langem Namensteil ("label too long") wie ein Verbindungsfehler behandeln
            raise OSError("Ungültiger Hostname.") from error
        self.sock.settimeout(2.0)
        watch_socket(self.sock)  # v1.48
        self.is_open = True
        self.portstr = host
        self._buf = b""

    @property
    def in_waiting(self) -> int:
        if self._buf:
            return len(self._buf)
        try:
            r, _, _ = select.select([self.sock], [], [], 0)
            return 1 if r else 0
        except Exception:                                 # noqa: BLE001
            return 0

    def write(self, data: bytes):
        self.sock.sendall(data)

    def read(self, n: int = 1) -> bytes:
        if len(self._buf) < n:
            try:
                chunk = self.sock.recv(max(n, 4096))
                if chunk == b"":
                    self.is_open = False
                    raise ConnectionError("Verbindung vom Gegenueber geschlossen")
                self._buf += chunk
            except socket.timeout:
                pass
        data, self._buf = self._buf[:n], self._buf[n:]
        return data

    def read_until(self, expected: bytes = b"\n", timeout: float = 5.0) -> bytes:
        end = time.time() + timeout
        while expected not in self._buf and time.time() < end:
            try:
                chunk = self.sock.recv(4096)
                if chunk == b"":
                    break
                self._buf += chunk
            except socket.timeout:
                continue
        i = self._buf.find(expected)
        if i < 0:
            data, self._buf = self._buf, b""
        else:
            data, self._buf = self._buf[:i + len(expected)], self._buf[i + len(expected):]
        return data

    def flush(self):
        pass

    def close(self):
        self.is_open = False
        try:
            self.sock.close()
        except OSError:
            pass


def list_serial_ports() -> list[tuple[str, str]]:
    """[(Port, Beschreibung)] der angeschlossenen seriellen Geraete."""
    try:
        # from serial.tools import list_ports  # v1.53 (entfallen)
        # return [(p.device, p.description or "") for p in list_ports.comports()]  # v1.53 (entfallen)
        return [(p.device, p.description or "") for p in HP.list_ports()]  # v1.53
    except Exception:                                     # noqa: BLE001
        logger.debug("Portliste nicht verfuegbar", exc_info=True)
        return []


# ------------------------------------------------------------------------------------------ Typ und Untertyp eines Anschlusses (v1.21)
USB_SUBTYPES = {  # (VID, PID) -> Untertyp; PID None = jedes Geraet dieses Herstellers
    (0x1A86, 0x7523): "CH340", (0x1A86, 0x7522): "CH340", (0x1A86, 0x5523): "CH341", (0x1A86, 0x55D4): "CH9102", (0x1A86, None): "CH34x",
    (0x10C4, 0xEA60): "CP2102", (0x10C4, 0xEA70): "CP2105", (0x10C4, 0xEA71): "CP2108", (0x10C4, None): "CP210x",
    (0x0403, 0x6001): "FT232R", (0x0403, 0x6010): "FT2232", (0x0403, 0x6014): "FT232H", (0x0403, 0x6015): "FT231X", (0x0403, None): "FTDI",
    (0x2341, None): "Arduino", (0x2A03, None): "Arduino",
    (0x2E8A, 0x000A): "Seriell", (0x2E8A, 0x0003): "Bootmodus", (0x2E8A, 0x0005): "MicroPython", (0x2E8A, None): "Raspberry Pi",
    (0x239A, 0x813D): "Adafruit Pico", (0x303A, None): "Espressif",
}


def usb_subtype(vid, pid) -> str:
    """Untertyp nach der USB-Kennung (zum Beispiel CH340, CP2102, FT232R, Seriell beim Pico); '' wenn die Kennung nicht bekannt ist"""
    if vid is None:
        return ""
    return USB_SUBTYPES.get((vid, pid)) or USB_SUBTYPES.get((vid, None)) or ""


def port_type(p) -> str:
    """Bekannter Typ des Anschlusses: 'Nano/Uno', 'ESP32', 'Pico' oder der type eines anderen MobaLedLib Geraets laut ~MLLINFO (PICOSERVO ...); '' wenn unbekannt.
    Gleiche Regeln wie M07_COM_Port.Classify_Port (detectionRules in csv/Lichtmaschinen_prop.json)."""  # v1.32
    # import sys  # v1.53 (entfallen)
    # other = getattr(sys.modules.get("proggen.M07_COM_Port_New"), "OTHER_TYPES", {}) or {}  # v1.53 (entfallen)
    # if str(getattr(p, "device", "")) in other:  # v1.53 (entfallen)
        # return str(other[str(p.device)])  # v1.53 (entfallen)
    # from headless import headless_usb_detect as UD  # v1.32: Regeln detectionRules statt fester Regeln  # v1.53 (entfallen)
    # return {"AM328": "Nano/Uno", "ESP32": "ESP32", "PICO": "Pico"}.get(UD.platform_for_port(p), "")  # v1.32  # v1.53 (entfallen)
    return HP.classify(p).label  # v1.53


# _CHIP_CHECKED = set()  # v1.44  # v1.55 (entfallen)
_CHIP_CHECKED = _UD.CHIP_CHECKED  # v1.55: Anschlüsse (groß), an denen esptool den Chip schon geprüft hat (mit oder ohne Ergebnis): höchstens einmal je eingestecktem Gerät


def _sheet_wants_esp32() -> bool:  # v1.58
    """Ist im Blatt ein ESP32 eingestellt?"""
    import proggen.M02_Public as M02
    import proggen.M02a_Public as M02a
    return M02a.Get_BoardTyp() == M02.HT_ESP32


def chip_check_needed(port) -> bool:  # v1.44
    """Soll esptool den Chip prüfen, weil das Verbinden keine Info (Startmeldung) bekam? Nur bei einem Anschluss, den die Regeln als ESP32 erkennen (oder für möglich halten, wenn das Blatt einen ESP32 hat, v1.50), mit der Einstellung ESP32-S3 Unterstützung,
    nicht per WLAN, nicht am gesperrten USB-Stecker des ESP32-S3 (303A), nicht wenn der Chip schon bestätigt ist und höchstens einmal je Anschluss und Programmlauf."""  # v1.44
    key = str(port or "").strip().upper()  # v1.44
    if not key or key.startswith("IP:") or key in _CHIP_CHECKED:  # v1.44
        return False  # v1.44
    try:  # v1.44
        from headless import headless_usb_detect as UD  # v1.44
        if not UD.s3_enabled() or key in UD.VERIFIED:  # v1.44
            return False  # v1.44
        p = HP.find_port(key)  # v1.53
        if p is not None:  # v1.58
            if port_type(p) != "ESP32":  # v1.58
                return _sheet_wants_esp32() and port_type(p) in ("Nano/Uno", "") and "ESP32" in UD.possible_platforms(p)  # v1.58: CH340, FTDI: nur möglich, deshalb nur beim ESP32 im Blatt
            return UD.chip_for_device(p.device) != "ESP32S3_USB"  # v1.44  # v1.58
    except Exception:                                      # noqa: BLE001  # v1.44
        logger.debug("Chip-Prüfung: Anschluss %s nicht beurteilt", port, exc_info=True)  # v1.44
    return False  # v1.44


def port_check_window(dev, title, text="Der Anschluss #1# wird geprüft."):  # v1.58
    """Modales Wartefenster während der Prüfung eines Anschlusses (ohne Knöpfe: bis dahin lässt sich nichts anderes wählen); title und text auf Deutsch, #1# = Anschluss"""
    from _web import web_dialogs as WD  # v1.58
    from _web.web_i18n import tr as _wtr  # v1.58
    return WD.busy_window(_wtr(text).replace("#1#", str(dev)), _wtr(title))  # v1.58


def _is_nano(dev) -> bool:  # v1.58
    """Antwortet der Bootloader eines Nano? Nur dort gefragt, wo der USB-Chip auch einen Nano zulässt (CH340, FTDI). Geht schneller als esptool und ist eindeutig: ein ESP32 antwortet darauf nicht"""
    try:  # v1.58
        from headless import headless_usb_detect as UD  # v1.58
        import proggen.M07_COM_Port_New as M07New  # v1.58
        UD.set_verified_chip(dev, '')  # v1.58: inzwischen kann ein anderes Gerät dort stecken
        p_ = HP.find_port(dev)  # v1.58
        if p_ is None or "AM328" not in UD.possible_platforms(p_):  # v1.58
            return False  # v1.52
        board = M07New.Query_Nano_Bootloader(dev)  # v1.58
    except Exception:                                      # noqa: BLE001  # v1.58: dann entscheidet esptool
        logger.debug("Bootloader-Abfrage vor der Chip-Prüfung fehlgeschlagen", exc_info=True)  # v1.58
        return False  # v1.52
    if not board:  # v1.58
        return False  # v1.52
    logger.info("Chip-Prüfung an %s: der Bootloader eines Nano antwortet (%s), kein ESP32", dev, board)  # v1.58
    return True  # v1.58


def verify_esp32_chip(dev) -> bool:  # v1.44
    """Chip des Anschlusses bestimmen und für diesen Programmlauf merken (headless_usb_detect.set_verified_chip): zuerst die Firmware fragen (~MLLINFO, ohne Reset), ohne Antwort mit esptool
    (headless_esp32_ota.detect_chip, setzt den Chip zurück). esptool läuft unter PORT_ACCESS_LOCK
    (kein gleichzeitiger Zugriff von Ident oder Verbinden: sonst 'Zugriff verweigert'). Der Anschluss darf nicht offen sein, der Aufrufer schließt ihn vorher. True, wenn der Chip bestätigt wurde."""  # v1.44
    _CHIP_CHECKED.add(str(dev or "").strip().upper())  # v1.44
    with port_check_window(dev, "Der CPU Type wird geprüft ...", "Der Anschluss #1# wird geprüft. Das kann bis zu 30 Sekunden dauern."):  # v1.58
        try:  # v1.44
            import proggen.M07_COM_Port_New as M07New  # v1.58: lokal wegen des Kreisimports
            chip = M07New.Query_ESP32_Chip(dev)  # v1.58
            if chip:  # v1.58
                logger.info("Chip-Prüfung an %s: %s laut ~MLLINFO, esptool nicht nötig", dev, chip)  # v1.58
                return True  # v1.58
            if _is_nano(dev):  # v1.58
                return False  # v1.52
            import serial_transport as _ST  # v1.44
            from headless import headless_usb_detect as UD  # v1.44
            from headless import headless_esp32_ota as OTA  # v1.44
            import proggen.M28_Diverse as M28  # v1.44
            import proggen.M08_ARDUINO as M08  # v1.44
            pio = M08.Find_PIO() if M28.Is_PlatformIO() else None  # v1.44
            chip = _ST.locked_call(OTA.detect_chip, dev, lambda text: logger.info("esptool: %s", str(text).strip()[:400]), pio=pio)  # v1.44
            logger.info("Chip-Prüfung mit esptool an %s: %s", dev, chip or "nicht bestimmt (es gilt die USB-Kennung)")  # v1.44
            UD.set_verified_chip(dev, chip)  # v1.44
            return bool(chip)  # v1.44
        except Exception:                                      # noqa: BLE001  # v1.44
            logger.exception("Chip-Prüfung mit esptool fehlgeschlagen")  # v1.44
            return False  # v1.44


def describe_port(p) -> str:
    """Text fuer die Auswahl: 'COM3 – ESP32 (CP2102, 10C4:EA60)'. Ohne bekannten Typ die Beschreibung des Systems, mit USB-Kennung wenn es eine gibt."""
    vid, pid = getattr(p, "vid", None), getattr(p, "pid", None)
    usb = ("%04X:%04X" % (vid, pid or 0)) if vid is not None else ""
    typ = port_type(p)
    sub = usb_subtype(vid, pid)
    details = ", ".join(x for x in (sub, usb) if x)
    if typ:
        text = typ + (" (" + details + ")" if details else "")
    else:
        desc = str(getattr(p, "description", "") or "").strip()
        desc = "" if desc.lower() in ("n/a", str(getattr(p, "device", "")).lower()) else desc
        text = " ".join(x for x in (desc, ("(" + usb + ")") if usb else "") if x)
    return (str(p.device) + " – " + text) if text else str(p.device)


def list_serial_ports_typed() -> list[tuple[str, str]]:
    """[(Port, Text)] mit bekanntem Typ und Untertyp (describe_port); Reihenfolge wie list_serial_ports"""
    try:
        # from serial.tools import list_ports  # v1.53 (entfallen)
        # return [(p.device, describe_port(p)) for p in list_ports.comports()]  # v1.53 (entfallen)
        return [(p.device, describe_port(p)) for p in HP.list_ports()]  # v1.53
    except Exception:                                     # noqa: BLE001
        logger.debug("Portliste nicht verfuegbar", exc_info=True)
        return []


# ------------------------------------------------------------------------------------------ Mixin
class SerialMixin:
    def _serial_init(self):
        self.arduino = None
        self.queue = RxLog(on_line=self._on_rx_line)
        self.cfg_lines = None  # v1.31: queue.Queue, solange die Konfiguration ueber diese Verbindung uebertragen wird
        self.rx_listeners: list = []                    # Funktionen text -> None, die jede Zeile vom Arduino bekommen (zum Beispiel der Z21 Simulator fuer die Rueckmeldung)  # v1.03
        self.ARDUINO_IP = False
        self.ARDUINO_current_portname = ""
        self.ARDUINO_status = ""
        self.ARDUINO_version = 0
        self.ARDUINO_boardtype = ""
        self.mobaledlib_version = 2
        self.max_ledcnt_list: list = []
        self.max_LEDchannel = 0
        self.LEDchannel = 0
        self.ledhighlight = False
        self.send_active = False
        self.send_error = False
        self.waittime_int = -1
        self.waittime_slowmode = False
        self.serial_port_dict: dict = {}
        self.direct_mode_active = False
        self.detailed_debug_on = False
        self.connection_startup = False
        self.connection_startup_answer = False
        self.connect_status = ("Nicht Verbunden", "black")
        self._tx_queue: queue.Queue = queue.Queue()
        self._tx_thread = None
        self._rx_stop = threading.Event()
        self._rx_thread = None
        self._conn_lock = threading.RLock()
        self._write_lock = threading.RLock()  # v1.52: hält der Sendethread, solange er auf einen Anschluss schreibt

    # ------------------------------------------------------------------ Rechter Arduino (DCC, Selectrix, LNet)  # v1.59
    right_arduino = None  # v1.59: letztes Ergebnis (headless_right_arduino.Found) am offenen Anschluss, None = nicht abgefragt
    _right_arduino_new = None  # v1.59: Ergebnis, das die Oberfläche noch nicht ausgewertet hat
    right_arduino_wanted = None  # v1.59: Funktion ohne Argument: Braucht das Protokoll des Blatts einen rechten Arduino (nicht bei CAN)? None = immer abfragen
    right_arduino_reconnect = None  # v1.59: danach wieder zu diesem Anschluss verbinden
    right_arduino_recheck = False  # v1.59: Protokoll geändert, die Oberfläche soll neu abfragen lassen
    _right_arduino_known = None  # v1.59: Anschluss -> Ergebnis: je Anschluss nur bei der ersten Verbindung abfragen

    def send_break(self, duration=0.05, pause=0.05):  # v1.59
        """Break senden (Leitung auf low): der rechte Arduino meldet darauf seine Version. Über die Sendewarteschlange, damit während des Breaks und der Antwort (pause) nichts anderes gesendet wird."""
        port = self.arduino
        if not port or isinstance(port, TcpPort):
            return
        self._ensure_tx_thread()
        self.send_active = True
        self._tx_queue.put(TxItem(port, "", after_pause=pause, break_time=duration))

    def _query_right_arduino(self, port):  # v1.59
        """Nach dem Verbinden mit einem Nano per USB: Version des rechten Arduino abfragen, je Anschluss nur bei der ersten Verbindung. Gibt die LichtMaschine die Meldung nicht weiter
        (ältere Firmware), wird bei der nächsten Verbindung wieder gefragt (nach dem Hochladen kann sie es)."""
        self.right_arduino = None
        if connected_type_from_startmessage(getattr(self, "ARDUINO_startmessage", "")) != BOARD_NANO:
            return
        if self.right_arduino_wanted is not None and not self.right_arduino_wanted():
            return
        if self._right_arduino_known is None:
            self._right_arduino_known = {}
        key = str(port).upper()
        found = self._right_arduino_known.get(key)
        if found is None:
            try:
                found = RA.query(self)
            except Exception:                             # noqa: BLE001  die Verbindung selbst ist in Ordnung
                logger.warning("Version des rechten Arduino nicht abgefragt", exc_info=True)
                return
            if not self.is_connection_open():             # während der Abfrage getrennt: kein Ergebnis
                return
            logger.info("Rechter Arduino an der LichtMaschine %s: %s %s", port, found.state, found.text)
            if found.state != RA.LED_OLD:
                self._right_arduino_known[key] = found
            self._right_arduino_new = found
        self.right_arduino = found

    def take_right_arduino(self):  # v1.59
        """Neues Ergebnis der Abfrage, nur einmal (für die Oberfläche), sonst None"""
        found, self._right_arduino_new = self._right_arduino_new, None
        return found

    def forget_right_arduino(self):  # v1.59
        """Nach dem Hochladen zum rechten Arduino: bei der nächsten Verbindung neu abfragen"""
        self._right_arduino_known = None
        self.right_arduino = None  # nach dem Hochladen ist die alte Angabe falsch

    def recheck_right_arduino(self, reconnect=None):  # v1.59
        """Das Protokoll des Blatts wurde geändert: neu abfragen. Bei offener Verbindung veranlasst das die Oberfläche (query_right_arduino_again), sobald der Vorgang beendet ist."""
        self.forget_right_arduino()
        self.right_arduino_recheck = True
        self.right_arduino_reconnect = reconnect  # Anschluss der LichtMaschine, wenn das Hochladen die Verbindung getrennt hat

    def query_right_arduino_again(self):  # v1.59
        """Über die offene Verbindung noch einmal abfragen; das Ergebnis holt take_right_arduino. Nicht im Thread der Oberfläche aufrufen."""
        with self._conn_lock:
            if self.is_connection_open() and not self.ARDUINO_IP:
                self._query_right_arduino(self.ARDUINO_current_portname)

    # ------------------------------------------------------------------ Empfang
    def _on_rx_line(self, text: str):
        """Wie SerialMonitorPage.process_serial: Startmeldung des Arduinos auswerten."""
        for listener in list(getattr(self, "rx_listeners", ())):               # Zuhoerer (Z21 Simulator: JSON:{"RMBUS": ...}); ein Fehler darin stoert den Empfang nicht  # v1.03
            try:  # v1.03
                listener(text)  # v1.03
            except Exception:                             # noqa: BLE001  # v1.03
                logger.debug("Zuhoerer der Empfangszeile fehlgeschlagen", exc_info=True)  # v1.03
        t1 = _const("SerialIF_teststring1", "#?LEDs_AutoProg")
        t3 = _const("SerialIF_teststring3", "#?LEDs_AutoProg3")
        if text.startswith(t1) or text.startswith(t3):
            try:
                self.determine_ARDUINO_Properties_from_Startmessage(text)
            except Exception:                             # noqa: BLE001
                logger.debug("Startmeldung nicht auswertbar", exc_info=True)

    def _reader_loop_lines(self, port, stop: threading.Event):
        """Wie TelnetThread: liest zeilenweise (telnetlib.Telnet hat kein read(1))."""
        logger.info("Empfangsthread (Telnet) gestartet (%s)", getattr(port, "portstr", ""))
        while not stop.is_set() and port is not None and getattr(port, "is_open", False):
            try:
                data = port.read_until(b"\n", timeout=2)
            except Exception as ex:                       # noqa: BLE001
                logger.info("Empfangsthread beendet: %s", ex)
                if not stop.is_set() and self.arduino is port:  # v1.48: wie _reader_loop
                    self._connection_lost(port)  # v1.48
                break
            if not data:
                continue
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                text = str(bytes(data))
            logger.debug("LichtMaschine: %r", text)  # v1.11  # v5.74
            cfg = self.cfg_lines  # v1.31
            if cfg is not None and ("~MLLCFG" in text or "~MLLERR" in text):  # v1.31
                cfg.put(text)  # v1.31
                continue  # v1.31
            if not text.startswith("****"):
                self.queue.put(text)
        logger.info("Empfangsthread (Telnet) beendet")

    poll_read = sys.platform == "win32"  # v1.54: nur lesen, was schon im Empfangspuffer liegt; ein wartendes read() lässt sich nicht bei jedem Treiber abbrechen
    poll_interval = 0.01  # v1.54: Sekunden zwischen zwei Blicken in den leeren Empfangspuffer

    def _read_byte(self, port, stop):  # v1.54
        """Ein Byte lesen, b"" nach 2 s ohne Daten oder beim Trennen. Mit poll_read wartet der Thread hier und nicht in read(): der Treiber des Uno (usbser) beendete ein
        wartendes read() weder nach dem Zeitlimit noch durch cancel_read, der Anschluss ließ sich dann nicht mehr schließen."""  # v1.54
        if not (self.poll_read and hasattr(type(port), "in_waiting")):  # v1.54
            return port.read(1)  # v1.54
        end = time.monotonic() + 2  # v1.54: wie das Zeitlimit von read()
        while not stop.is_set() and time.monotonic() < end:  # v1.54
            if port.in_waiting > 0:  # v1.54
                return port.read(1)  # v1.54
            stop.wait(self.poll_interval)  # v1.54
        return b""  # v1.54

    feedback_time = 0.5  # v1.60: Sekunden für eine ganze Rückmeldung (257 Bytes dauern mit 115200 Baud 22 ms)

    def _read_feedback(self, port, stop, pending):  # v1.60
        """Nach 0xD0: Länge, Daten und Prüfsumme lesen (Send_Inputs in LEDs_AutoProg.ino). Rückgabe: die Daten; None, wenn es keine gültige Nachricht ist: dann stehen alle gelesenen Bytes wieder in pending."""
        end = time.monotonic() + self.feedback_time
        raw = bytearray()
        need = 1
        try:
            while len(raw) < need and not stop.is_set():
                if pending:
                    raw.append(pending.pop(0))
                elif port.in_waiting > 0:
                    raw.extend(port.read(1))
                elif time.monotonic() >= end:
                    break
                else:
                    stop.wait(0.002)
                if len(raw) == 1 and need == 1:
                    if raw[0] < 2:                        # mindestens ein Datenbyte und die Prüfsumme
                        break
                    need = raw[0] + 1
        except Exception:                                 # noqa: BLE001  den Lesefehler meldet der nächste Aufruf in _reader_loop
            logger.debug("Rückmeldung nicht lesbar", exc_info=True)
        chk = 0xD0
        for value in raw:
            chk ^= value
        if len(raw) == need and need > 1 and chk == 0xFF:
            return bytes(raw[1:-1])
        logger.debug("Ungültige Rückmeldung verworfen, %d Bytes werden neu ausgewertet: %s", len(raw), raw.hex())
        pending[:0] = raw
        return None

    def _reader_loop(self, port, stop: threading.Event):
        """Wie SerialThread/ReadLine: liest Zeilen; Rückmeldungen (Beginn 0xD0) werden zu JSON:{"RMBUS": ...}."""
        pending = bytearray()  # v1.60: gelesene Bytes einer ungültigen Rückmeldung
        if hasattr(port, "read_until") and not hasattr(port, "in_waiting"):
            return self._reader_loop_lines(port, stop)    # telnetlib.Telnet
        buf = bytearray()
        logger.info("Empfangsthread gestartet (%s)", getattr(port, "portstr", ""))
        while not stop.is_set() and port is not None and getattr(port, "is_open", False):
            try:
                # data = port.read(1)  # v1.54 (entfallen)
                data = bytes((pending.pop(0),)) if pending else self._read_byte(port, stop)  # v1.54  # v1.60
            except Exception as ex:                       # noqa: BLE001
                logger.info("Empfangsthread beendet: %s", ex)
                if not stop.is_set() and self.arduino is port:  # v1.25: nicht selbst getrennt: die Verbindung ist weg (USB abgezogen, WLAN weg)
                    self._connection_lost(port)  # v1.25
                break
            if not data:
                continue
            if data == b"\xD0":  # v1.60
                values = self._read_feedback(port, stop, pending)
                if values is not None:
                    self.queue.put('JSON:{"RMBUS": "' + values.hex() + '"}')
                continue
            if data > b"\xD0":  # v1.60: Störbyte, kommt in keiner Meldung der Firmware vor
                continue
            buf.extend(data)
            if data == b"\n":
                try:
                    text = buf.decode("utf-8")
                except UnicodeDecodeError:
                    text = str(bytes(buf))
                buf.clear()
                logger.debug("LichtMaschine: %r", text)  # v1.11  # v5.74
                cfg = self.cfg_lines  # v1.31
                if cfg is not None and ("~MLLCFG" in text or "~MLLERR" in text):  # v1.31: Antwort der Konfigurationsuebertragung
                    cfg.put(text)  # v1.31
                    continue  # v1.31
                if not text.startswith("****"):           # Debugmeldungen des Arduinos
                    self.queue.put(text)
        logger.info("Empfangsthread beendet")

    _lost_port_object = None                                              # Anschluss, dessen Verlust schon gemeldet ist  # v1.68
    _lost_lock = threading.Lock()  # v1.68

    def _lost_while_sending(self, port):  # v1.68
        """Gehört der Schreibfehler zur stehenden Verbindung? Nicht beim Verbinden (das meldet seine Fehler selbst) und nicht beim Schließen"""  # v1.68
        return port is not None and port is self.arduino and not self.connecting and port is not self._closing_port  # v1.68

    def _connection_lost(self, port):  # v1.25
        """Der Empfangsthread bekam einen Lesefehler, ohne dass getrennt wurde: Verbindung schliessen, Status und Zeile im Serial Monitor."""
        with self._lost_lock:                                             # Empfangs- und Sendethread können den Abriss zugleich bemerken  # v1.68
            if self._lost_port_object is port:  # v1.68
                return  # v1.68
            self._lost_port_object = port  # v1.68
        name = str(getattr(self, "ARDUINO_current_portname", "") or getattr(port, "portstr", "") or getattr(port, "port", "") or "")
        # logger.warning("Verbindung zu %s verloren (Lesefehler)", name)  # v1.68 (entfallen)
        logger.warning("Verbindung zu %s verloren (Fehler beim Lesen oder Schreiben)", name)  # v1.68
        self.lost_port = name  # v1.26
        monitor = bool(getattr(self, "monitor_connected", False))  # v1.27
        self.close_arduino_connection_after_write_error(expected_port=port)
        self._set_connect_status("Verbindung verloren", "red")
        self._start_reconnect_watch(name, monitor)  # v1.27
        self.queue.put("*** " + tr("Verbindung zu {port} verloren", port=name) + "\r\n")

    reconnect_interval = 1.0   # v1.27: Sekunden zwischen zwei Blicken in die Portliste
    reconnect_settle = 1.5     # v1.27: Wartezeit, nachdem der Anschluss wieder da ist (der Treiber braucht einen Moment)
    # connect_retry_interval = 0.1  # v1.40  # v1.42 (entfallen: Parameter ConnectRetryIntervalMs in Platform_Parameters.csv)
    # connect_max_tries = 20  # v1.40  # v1.42 (entfallen: Parameter ConnectMaxTries in Platform_Parameters.csv)
    reconnect_max_wait = 1800  # v1.27: so lange (Sekunden) wird gewartet

    def _start_reconnect_watch(self, port, monitor):  # v1.27
        if not port or port.upper().startswith("IP:") or getattr(self, "ARDUINO_IP", False):
            return                                                 # nur serielle Anschluesse
        t = getattr(self, "_reconnect_thread", None)
        if t is not None and t.is_alive():
            return
        self._reconnect_thread = threading.Thread(target=self._reconnect_watch, args=(port, monitor), name="serial-reconnect", daemon=True)
        self._reconnect_thread.start()

    def _port_present(self, port):  # v1.27
        # try:  # v1.53 (entfallen)
            # from serial.tools import list_ports  # v1.53 (entfallen)
            # return any(str(p.device).upper() == str(port).upper() for p in list_ports.comports())  # v1.53 (entfallen)
        # except Exception:                                          # noqa: BLE001  # v1.53 (entfallen)
            # return False  # v1.53 (entfallen)
        return HP.is_present(port)  # v1.53

    def _reconnect_watch(self, port, monitor):  # v1.27
        """Wartet, bis der verlorene Anschluss wieder da ist, und verbindet neu. Endet, wenn der Anwender getrennt oder anders verbunden hat (lost_port geloescht oder Verbindung offen)."""
        deadline = time.time() + self.reconnect_max_wait
        failures = 0
        logger.info("Warte auf den Anschluss %s fuer die automatische Neuverbindung", port)
        while time.time() < deadline and failures < 3:
            time.sleep(self.reconnect_interval)
            if getattr(self, "lost_port", "") != port or self.is_connection_open():
                return                                             # getrennt oder schon neu verbunden
            if upload_running():                                       # das Hochladen braucht den Anschluss, danach geht es weiter  # v1.68
                continue  # v1.68
            if not self._port_present(port):
                continue
            time.sleep(self.reconnect_settle)
            if getattr(self, "lost_port", "") != port or self.is_connection_open():
                return
            logger.info("Anschluss %s ist wieder da: verbinde neu", port)
            with self._conn_lock:                                  # v1.62: quiet ist gemeinsamer Zustand (wie in connect_silent), nur unter der Verbindungssperre setzen
                self.quiet = True                                  # keine Dialoge im Hintergrund  # v1.62
                try:
                    ok = self.connect_monitor(port) if monitor else self.connect_silent(port=port)
                except Exception:                                  # noqa: BLE001
                    logger.warning("Automatische Neuverbindung zu %s fehlgeschlagen", port, exc_info=True)
                    ok = False
                finally:
                    self.quiet = False                             # v1.62
            if ok:
                self.lost_port = ""
                logger.info("Neu verbunden mit %s", port)
                return
            failures += 1
            self.lost_port = port                                  # weiter warten und noch einmal versuchen
            self._set_connect_status("Verbindung verloren", "red")

    def _start_reader(self):
        self._stop_reader()
        self._rx_stop = threading.Event()
        self._rx_thread = threading.Thread(target=self._reader_loop, args=(self.arduino, self._rx_stop),
                                           name="serial-rx", daemon=True)
        self._rx_thread.start()

    def _stop_reader(self):
        self._rx_stop.set()
        t = self._rx_thread
        if t is not None and t.is_alive() and t is not threading.current_thread():
            # t.join(timeout=3.0)  # v1.40 (entfallen: der Empfangsthread sitzt in read(1) mit Zeitlimit 2 s, Trennen dauerte bis zu 2 s)
            cancel = getattr(self.arduino, "cancel_read", None)  # v1.40: pyserial: ein wartendes read() sofort beenden (vom anderen Thread erlaubt)
            for _ in range(30):  # v1.40: höchstens 3 s; cancel_read wiederholen, falls der Thread noch nicht im read() war
                if cancel is not None:  # v1.40
                    try:  # v1.40
                        cancel()  # v1.40
                    except Exception:                     # noqa: BLE001  # v1.40
                        cancel = None  # v1.40
                t.join(timeout=0.1)  # v1.40
                if not t.is_alive():  # v1.40
                    break  # v1.40
        # self._rx_thread = None  # v1.52 (entfallen: ein nicht beendeter Empfangsthread bleibt bekannt, close_when_idle schließt dann nicht unter ihm)
        if t is None or not t.is_alive() or t is threading.current_thread():  # v1.52
            self._rx_thread = None  # v1.52

    def release_for_detect(self):  # v1.52
        """Anschluss für die Erkennung freigeben: Empfang beenden, Senden abwarten, dann schließen. Läuft unter PORT_ACCESS_LOCK, aber nicht unter _conn_lock (die Reihenfolge der Sperren verlangt das)."""  # v1.52
        self._stop_reader()  # v1.52
        self._wait_sent(3.0)  # v1.52: wartende Nachrichten noch senden (auf das laufende Schreiben wartet close_when_idle)
        if self.arduino is not None:  # v1.52
            try:  # v1.52
                self._close_serial(self.arduino, "Erkennung eines Anschlusses")  # v1.52
            except Exception:                             # noqa: BLE001  # v1.52
                logger.debug("Erkennung: Schließen fehlgeschlagen", exc_info=True)  # v1.52
        self.arduino = None  # v1.52
        self.ARDUINO_current_portname = ""  # v1.52
        self.ARDUINO_status = ""  # v1.52
        self._set_connect_status("Nicht Verbunden", "black")  # v1.52: wie beim Trennen, sonst bliebe die alte Anzeige stehen

    # ------------------------------------------------------------------ Senden
    def _ensure_tx_thread(self):
        if self._tx_thread is None or not self._tx_thread.is_alive():
            self._tx_thread = threading.Thread(target=self._tx_loop, name="serial-tx", daemon=True)
            ensure_fine_timer()  # v1.40: Windows mit Python 3.10: 1 ms Zeitgeberauflösung für die Pause je Zeichen
            self._tx_thread.start()

    _tx_writing = False  # True von der Entnahme aus der Warteschlange bis zum Ende des Schreibens  # v1.57

    def _take_tx_item(self):  # v1.57
        """Wie _tx_queue.get(), merkt aber unter derselben Sperre, dass die Nachricht noch zu schreiben ist. Sonst sieht _wait_sent zwischen Entnahme und
        Schreiben eine leere Warteschlange, und die letzte Nachricht vor dem Trennen entfällt (Issue 429)."""  # v1.57
        q = self._tx_queue  # v1.57
        with q.not_empty:  # v1.57
            while not q.queue:  # v1.57
                q.not_empty.wait()  # v1.57
            self._tx_writing = True  # v1.57
            return q.queue.popleft()  # v1.57

    def _tx_pending(self) -> bool:  # v1.57
        with self._tx_queue.mutex:  # v1.57
            return bool(self._tx_queue.queue) or self._tx_writing  # v1.57

    def _tx_loop(self):
        """Sendet die Nachrichten der Warteschlange wie Excel 3.6.0 (serial_transport.write_item): Beim Nano Zeichen fuer Zeichen mit 5 ms Pause, denn waehrend die LEDs
        aktualisiert werden, sperrt der Arduino die Interrupts und es darf hoechstens ein Byte ankommen; beim ESP32 und Pico die ganze Zeile."""  # v1.40
        while True:  # v1.40: ein Sendeschritt je Nachricht in serial_transport.write_item (wie Excel DoTransactMLLCommand)
            # item = self._tx_queue.get()  # v1.40  # v1.57 (entfallen)
            item = self._take_tx_item()  # v1.57
            if item is None:  # v1.40
                self._tx_writing = False  # v1.57
                return  # v1.40
            self.send_active = True  # v1.40
            try:  # v1.40
                # write_item(item)  # v1.40  # v1.52 (entfallen)
                with self._write_lock:  # v1.52: solange geschrieben wird, schließt niemand den Anschluss
                    if item.port is not self._closing_port:  # v1.52: wird gerade geschlossen: wartende Nachrichten verfallen
                        write_item(item)  # v1.40, v1.52
            except Exception as ex:                       # noqa: BLE001  # v1.40
                logger.info("Schreibfehler zum Arduino: %s", ex)  # v1.40
                self.send_error = True  # v1.40
                self._write_failed_port = item.port  # v1.52: ein laufender Verbindungsaufbau bricht damit selbst ab
                # self.close_arduino_connection_after_write_error(expected_port=item.port)  # v1.40  # v1.68 (entfallen)
                if self._lost_while_sending(item.port):                   # die Verbindung ist weg: wie beim Lesefehler melden und neu verbinden (Issue 531, 2.3)  # v1.68
                    self._connection_lost(item.port)  # v1.68
                else:  # v1.68
                    self.close_arduino_connection_after_write_error(expected_port=item.port)  # v1.68
            finally:  # v1.40
                self._tx_writing = False  # v1.57
                if self._tx_queue.empty():  # v1.40
                    self.send_active = False  # v1.40

    def send_to_ARDUINO(self, message, arduino=None, comport=None, slowmode=False, repeat=None):  # v1.40: repeat überschreibt die Wiederholung der Plattform (1: nur einmal senden, wenn auf eine Antwort gewartet wird)
        port = arduino if arduino is not None else self.arduino
        if not port:
            return
        if self.direct_mode_active and str(message).startswith("@"):
            # DCC-Kommandos der Testtasten wirken nur im EFFECT Mode. Ist der Direktmodus (Farbtest) noch aktiv, zuerst beenden.
            logger.info("DCC-Kommando im Direktmodus: Direktmodus wird beendet (#X)")
            self.ARDUINO_end_direct_mode()
        if self.waittime_int == -1:
            self.waittime_int = max(1, round(self.get_maxLEDcnt() * 0.02))      # 20 us pro LED, mind. 1 ms
        logger.debug("send_to_ARDUINO: %r", message)
        self._ensure_tx_thread()
        self.send_active = True
        self._trim_tx_queue(message)  # v1.37
        if isinstance(port, TcpPort):  # v1.40: WLAN hat keine Plattformregel: ganze Zeile, mit slowmode Zeichen für Zeichen mit waittime_int
            slow = self.waittime_slowmode or slowmode  # v1.40
            self._tx_queue.put(TxItem(port, str(message), (max(self.waittime_int, 1) / 1000.0) if slow else 0.0))  # v1.40
        else:  # v1.40, v1.42: Wiederholung und Pause je Zeichen je Plattform aus Platform_Parameters.csv (Nano: zweimal, 5 ms je Zeichen; ESP32 und Pico: einmal, ganze Zeile)
            policy = self._send_policy()  # v1.40
            self._tx_queue.put(policy.item(port, message, repeat))  # v1.40

    def _trim_tx_queue(self, message):  # v1.37
        """Schutz vor einer ueberfuellten Warteschlange: warten schon TX_QUEUE_MAX Nachrichten oder mehr, werden die aeltesten Werte-Nachrichten ('#L ...': Farben, Servo-Positionen)
        verworfen, denn der zuletzt gesendete Wert gilt. Befehle (@, $, #?, #X ...) werden nie verworfen. Nur wenn die neue Nachricht ein Wert ist. Rueckgabe: Zahl der verworfenen"""  # v1.37
        if not is_value_text(message):  # v1.40
            return 0  # v1.40
        return trim_value_messages(self._tx_queue)  # v1.40, v1.42: Grenze aus dem Parameter TxQueueMax (Rückfall TX_QUEUE_MAX)

    def _send_policy(self):  # v1.40
        """Sendepolicy: nach dem tatsaechlich verbundenen Geraet (Typ aus der Startmeldung), wenn bekannt, sonst nach dem Board im Blatt (current_policy)."""  # v1.40
        return current_policy(connected_type_from_startmessage(getattr(self, "ARDUINO_startmessage", "")))  # v1.40

    def servo_send_mode(self):  # v1.35
        """(Wiederholungen, Pause nach der Nachricht in Sekunden) fuer den Servo Test, ohne Pause je Zeichen. Beides kommt aus den Plattform-Parametern in Platform_Parameters.csv:
        TxRepeat (Nano 2, ESP32 und Pico 1) und ServoSleepUsPerLed (Nano 33: danach LEDs * 33 us + 1 ms, ESP32 und Pico 0: keine Pause). Ist die Plattform nicht lesbar, gilt der Nano (sicher fuer alle)."""  # v1.35, v1.42
        policy = self._send_policy()  # v1.40
        return policy.repeat, policy.servo_after(self.get_maxLEDcnt())  # v1.40: Wiederholung und Pause nach der Nachricht (DynamicSleep, VBA rundet auf eine ganze Millisekunde)

    def send_to_ARDUINO_servo(self, message, arduino=None, comport=None, extra_pause=0.0):  # v1.01, v1.37: extra_pause
        """Servo-Nachricht (servo_send_mode, Plattform-Parameter): ganze Zeile ohne Pause je Zeichen, beim Nano zweimal und danach LED-Anzahl * 33 us + 1 ms, beim ESP32
        und Pico einmal ohne Pause. Vorher (bis 1.34) Zeichen fuer Zeichen mit maxLEDcnt * 0,2 ms Pause: bei 344 LEDs 1,4 s je Nachricht, die Warteschlange staute sich minutenlang."""  # v1.35
        port = arduino if arduino is not None else self.arduino  # v1.01
        if not port:  # v1.01
            return  # v1.01
        repeat, after = self.servo_send_mode()  # v1.35
        nano_mode = self._send_policy().servo_bytewise  # v1.42: Parameter ServoBytewise (Nano); vorher after > 0 (nur der Nano hat die Pause nach der Nachricht)
        after += max(0.0, float(extra_pause))  # v1.37: Pause nach dieser Nachricht (Wechsel der LED Nummer im Servo Test)
        self._trim_tx_queue(message)  # v1.37
        logger.debug("send_to_ARDUINO_servo: %r", message)  # v1.01
        self._ensure_tx_thread()  # v1.01
        self.send_active = True  # v1.01
        self._tx_queue.put(TxItem(port, str(message) * repeat, 0.0, after, nano_mode and not isinstance(port, TcpPort)))  # v1.40: Excel Servo-Dialog, Pause 0 je Zeichen; Nano Byte für Byte (v1.37)

    def clear_tx_queue(self):  # v1.35
        """Noch nicht gesendete Nachrichten verwerfen (Servo Test: Abbrechen und Verlassen sollen sofort wirken, nicht hinter alten Positionen). Rueckgabe: Zahl der verworfenen"""  # v1.35
        return clear_queue(self._tx_queue)  # v1.40

    def tx_idle(self):  # v1.02
        """Ist nichts mehr zu senden (Warteschlange leer, kein Senden aktiv)? Die Seite Servo Test schickt das Keep-Alive nur dann."""  # v1.02
        # return self._tx_queue.empty() and not self.send_active  # v1.02  # v1.57 (entfallen)
        return not self._tx_pending() and not self.send_active  # v1.02  # v1.57

    def send_to_ARDUINO_init_buffer(self, immediatly=False):
        while not self._tx_queue.empty():
            try:
                self._tx_queue.get_nowait()
            except queue.Empty:
                break
        self.send_active = False
        return True

    def _wait_sent(self, timeout=3.0):
        end = time.time() + timeout
        # while (not self._tx_queue.empty() or self.send_active) and time.time() < end:  # v1.57 (entfallen)
        while (self._tx_pending() or self.send_active) and time.time() < end:  # v1.57
            time.sleep(0.01)

    # ------------------------------------------------------------------ Meldungen
    quiet = False  # v1.12: stilles Verbinden (automatisch beim Start oder nach dem Hochladen): Fehler nur ins Protokoll, kein Dialog
    chip_check = False  # v1.44: True nur im Ablauf der Geräteauswahl (connect_silent(chip_check=True)): bleibt die Info aus, prüft esptool einmalig den Chip
    dtr_override = None  # v1.12: True/False ueberschreibt _board_needs_dtr (zum Beispiel ein beim Start gefundener Pico, obwohl ein anderes Board eingestellt ist)

    def _msg(self, text: str, title: str, kind: int = 16):
        if self.quiet:  # v1.12
            logger.info("Stilles Verbinden, Meldung unterdrueckt: %s: %s", title, text)  # v1.12
            return None  # v1.12
        try:
            import ExcelAPI.XLA_Application as X02
            return X02.MsgBox(text, kind, title)
        except Exception:                                 # noqa: BLE001
            logger.info("%s: %s", title, text)
            return None

    # ------------------------------------------------------------------ Eigenschaften des Arduinos
    def determine_ARDUINO_Properties_from_Startmessage(self, startmessage):
        """Startmeldung z. B.: LEDs_AutoProg Ver 4: Type-3.3.2F5 FastLED 3.9.12 25.03.25 11:39,<LEDs je Kanal>"""
        key = str(startmessage or "").strip()  # v1.19
        if key and key == getattr(self, "_evaluated_startmsg", None):  # v1.19: dieselbe Meldung noch einmal (zweiter Aufruf in dieser Verbindung)
            return  # v1.19, v1.20: Ursache: der Handshake legt die Meldung in self.queue (RxLog.on_line -> _on_rx_line wertet sie schon aus, SerialIF_teststring3 = 'LEDs_AutoProg') und ruft danach selbst auf
        self._evaluated_startmsg = key  # v1.19
        self.ARDUINO_version = 0
        self.ARDUINO_startmessage = str(startmessage or "")  # v1.18: fuer die Geraeteauswahl (Version der MobaLedLib-Bibliothek)
        m = re.search(r"Ver (\d+):", startmessage)
        version_number = int(m.group(1)) if m else None
        self.ARDUINO_version = version_number if version_number else 2
        self.ARDUINO_boardtype = ""
        if version_number and version_number >= 3:
            t = re.search(r": (.+?) ", startmessage)
            self.ARDUINO_boardtype = t.group(1) if t else ""
        self.mobaledlib_version = self.ARDUINO_version
        self.ARDUINO_boardtype = ""                       # wie im Original (der Typ wird dort wieder geloescht)
        parts = startmessage.split(",")
        self.max_ledcnt_list = [p.strip() for p in parts[1:]]
        self.max_LEDchannel = len(self.max_ledcnt_list)
        self.LEDchannel = 0
        total = 20
        if self.max_LEDchannel:
            try:
                total = sum(int(x) for x in self.max_ledcnt_list)
            except ValueError:
                total = 20
        self.set_maxLEDcnt(total)
        logger.info("Startmeldung der LichtMaschine: %r -> Version %s, LEDs je Kanal %s, Summe %s (hoechste LED-Nummer %s)",  # v1.11  # v5.74
                    startmessage.strip(), self.ARDUINO_version, self.max_ledcnt_list, total, total - 1)  # v1.11
        self.waittime_int = -1                            # Pause zwischen den Bytes haengt von der LED-Anzahl ab

    def set_maxLEDcnt(self, maxLEDcnt):
        self.maxLEDcnt = maxLEDcnt
        try:
            self.setConfigData("maxLEDcount", maxLEDcnt)
        except Exception:                                 # noqa: BLE001
            logger.debug("maxLEDcount nicht speicherbar", exc_info=True)

    def get_maxLEDcnt(self):
        if getattr(self, "maxLEDcnt", None):
            return int(self.maxLEDcnt)
        try:
            return int(self.getConfigData("maxLEDcount"))
        except (TypeError, ValueError):
            return 20

    def get_lednum_offset_for_channel(self, channel):
        offset = 0
        try:
            if channel < len(self.max_ledcnt_list):
                for i in range(channel):
                    offset += int(self.max_ledcnt_list[i])
        except BaseException as err:                      # noqa: BLE001
            logger.error(err, exc_info=True)
        return offset

    # ------------------------------------------------------------------ LED-Kommandos
    def led_off(self, _event=None):
        self.ledhighlight = False
        self.send_to_ARDUINO("#L00 00 00 00 FF\n" if self.mobaledlib_version == 1 else "#L 00 00 00 00 7FFF\n")

    SwitchoffallLEDs = led_off

    def send_ledcolor_to_ARDUINO(self, lednum, ledcount, ledcolor, ledchannel=0):
        lednum_int = int(lednum)
        if ledchannel != 0:
            lednum_int += self.get_lednum_offset_for_channel(ledchannel)
        message = "#L" if self.mobaledlib_version == 1 else "#L "
        message += ("{:04x}".format(lednum_int) + " " + ledcolor[1:3] + " " + ledcolor[3:5] + " " + ledcolor[5:7]
                    + " " + "{:03x}".format(ledcount) + "\n")
        self.send_to_ARDUINO(message)
        time.sleep(_const("ARDUINO_WAITTIME", 0.02))

    def send_command_to_ARDUINO(self, command):
        self.connect_if_not_connected()
        for c in command:
            self.send_to_ARDUINO(c)
        self.send_to_ARDUINO(chr(10))

    # ------------------------------------------------------------------ Direktmodus (Farbtest, Servo-Test ...)
    def ARDUINO_begin_direct_mode(self):
        logger.info("Direktmodus starten (verbunden: %s)", self.is_connection_open())
        self.direct_mode_active = True
        if self.is_connection_open():
            self.send_active = False
            self._set_connect_status(tr("Verbunden") + " " + self.ARDUINO_current_portname + " - DIRECT Mode", "green")  # v1.05
            self.send_to_ARDUINO("#BEGIN\n" if self.mobaledlib_version == 1 else "#?\n")
            time.sleep(_const("ARDUINO_WAITTIME", 0.02))
            self.led_off()

    def ARDUINO_end_direct_mode(self):
        logger.info("Direktmodus beenden (verbunden: %s)", self.is_connection_open())
        self.direct_mode_active = False
        if self.is_connection_open():
            self.send_active = False
            self.led_off()
            self._set_connect_status(tr("Verbunden") + " " + self.ARDUINO_current_portname + " - EFFECT Mode", "green")  # v1.05
            self.send_to_ARDUINO("#END\n" if self.mobaledlib_version == 1 else "#X\n")

    # ------------------------------------------------------------------ Verbinden
    def is_connection_open(self):
        return bool(self.arduino and getattr(self.arduino, "is_open", False))

    _dtr_reason = ""  # v1.39: Grund der letzten Entscheidung von _board_needs_dtr (für das Protokoll)
    _dtr_on_open = None  # v1.39: blieben DTR und RTS beim Öffnen der aktuellen Verbindung an (True) oder wurden sie ausgeschaltet (False)? None = unbekannt (Schließen fragt dann das Blatt)

    def _board_needs_dtr(self) -> bool:  # v1.06
        if self.dtr_override is not None:  # v1.12
            self._dtr_reason = "für diese Verbindung vorgegeben (dtr_override=%s)" % (self.dtr_override,)  # v1.39
            return bool(self.dtr_override)  # v1.12
        """Braucht der Anschluss DTR (und RTS) an? Nur der Pico: sein serieller USB-Anschluss sendet nur mit DTR (Excel-Programm M07_COM_Port: 'pico serial USB port needs DTR to be on').
        Alle anderen (Nano, Uno, ESP32) werden von DTR zurueckgesetzt. Unbekannter Typ: wie bisher (an)."""  # v1.06
        try:  # v1.06
            import proggen.M02_Public as M02  # v1.06
            import proggen.M02a_Public as M02a  # v1.06
            # return M02a.Get_BoardTyp() == M02.HT_PICO  # v1.06  # v1.39 (entfallen)
            _typ = M02a.Get_BoardTyp()  # v1.39
            self._dtr_reason = "Board im Blatt: %s" % {M02.HT_PICO: "Pico", M02.HT_ESP32: "ESP32"}.get(_typ, "Nano/Uno oder anderes (%s)" % (_typ,))  # v1.39
            return board_needs_dtr(_typ)  # v1.40
        except Exception:                                          # noqa: BLE001  # v1.06
            logger.debug("Board-Typ unbekannt: DTR bleibt an", exc_info=True)  # v1.06
            self._dtr_reason = "Board-Typ unbekannt"  # v1.39
            return True  # v1.06

    def _dtr_for_port(self, port) -> bool:  # v1.39
        """Bleiben DTR und RTS beim Öffnen von port an? Vorrang hat die Vorgabe dtr_override, dann der Typ des Anschlusses laut USB-Kennung (_monitor_dtr: Pico an, Nano/Uno und ESP32 aus;
        dasselbe wie beim Serial Monitor), erst dann das Board im Blatt (_board_needs_dtr). Das Blatt ist beim automatischen Verbinden beim Start noch nicht der zwischengespeicherte Stand:
        dort stand Pico, der ESP32 wurde mit DTR und RTS an geöffnet und zurückgesetzt (Issue 129)."""  # v1.39
        if self.dtr_override is None and port:  # v1.39
            dtr = self._monitor_dtr(port)  # v1.39
            if dtr is not None:  # v1.39
                self._dtr_reason = "Typ des Anschlusses laut USB-Kennung: %s" % ("Pico" if dtr else "Nano/Uno oder ESP32")  # v1.39
                return bool(dtr)  # v1.39
        return self._board_needs_dtr()  # v1.39

    @staticmethod
    def _port_info_text(port) -> str:  # v1.39
        """USB-Daten des Anschlusses für das Protokoll (Typ, Chip, USB-Kennung, Beschreibung des Treibers), zum Beispiel 'COM3 – ESP32 (CP2102, 10C4:EA60); Silicon Labs CP210x USB to UART Bridge (COM3)'."""  # v1.39
        try:  # v1.39
            # from serial.tools import list_ports  # v1.39  # v1.53 (entfallen)
            # for p in list_ports.comports():  # v1.39  # v1.53 (entfallen)
                # if str(p.device).upper() == str(port).upper():  # v1.39  # v1.53 (entfallen)
                    # return "%s; %s; %s" % (describe_port(p), getattr(p, "description", ""), getattr(p, "hwid", ""))  # v1.39  # v1.53 (entfallen)
            p = HP.find_port(port)  # v1.53
            if p is not None:  # v1.53
                return "%s; %s; %s" % (describe_port(p), getattr(p, "description", ""), getattr(p, "hwid", ""))  # v1.53
        except Exception:                                      # noqa: BLE001  # v1.39
            logger.debug("USB-Daten des Anschlusses nicht gelesen", exc_info=True)  # v1.39
        return "USB-Daten nicht lesbar"  # v1.39

    connect_write_timeout = 2.0  # v1.41: Zeitlimit fuer write() waehrend des Verbindens (Sekunden): ein Treiber, der das Schreiben nie beendet, haelt das Verbinden nicht auf

    def _open_serial(self, serial_module, port):  # v1.06
        """Serielle Verbindung oeffnen: erst die Eigenschaften setzen, DTR und RTS (ausser beim Pico) AUSschalten, dann open(). Beim klassischen serial.Serial(port, ...) steigt DTR
        beim Oeffnen und setzt den Nano zurueck (Rueckmeldung des Excel-Entwicklers: Verbinden loest einen Reset aus, das verzoegert den Aufbau und unterbricht die Anlagensteuerung)."""  # v1.06
        needs_dtr = self._dtr_for_port(port)  # v1.39
        self._dtr_on_open = needs_dtr  # v1.39

        def before_open(ser):  # v1.40: Protokoll vor open(), nachdem open_port DTR und RTS gesetzt hat
            logger.info("Öffnen %s: %s", port, self._port_info_text(port))  # v1.39
            logger.info("Öffnen %s: DTR und RTS %s (%s); Steuerleitungen vor open(): %s", port, "bleiben an" if needs_dtr else "werden vor open() ausgeschaltet", self._dtr_reason, signal_text(ser))  # v1.39

        def after_open(ser, millis):  # v1.40
            logger.info("Öffnen %s: open() nach %.0f ms, Steuerleitungen: %s", port, millis, signal_text(ser))  # v1.39

        return open_port(serial_module, port, needs_dtr, before_open=before_open, after_open=after_open)  # v1.40: Eigenschaften, DTR und RTS vor open() setzen, dann open()

    _write_lock = threading.RLock()  # v1.52: Vorgabe, je Verbindung in _serial_init neu angelegt
    _rx_thread = None  # v1.52
    _closing_port = None  # v1.52: Anschluss, der gerade geschlossen wird: der Sendethread schreibt nicht mehr darauf
    _write_failed_port = None  # v1.52: Anschluss, auf dem der Sendethread einen Schreibfehler hatte
    close_grace = 1.0  # v1.52: Sekunden, die ein laufendes Schreiben vor dem Schließen Zeit hat; danach wird es abgebrochen
    close_abort = 2.0  # v1.52: Sekunden, die danach auf das Ende des abgebrochenen Schreibens gewartet wird

    def _acquire_write_lock(self, ser):  # v1.52
        """Auf das laufende Schreiben warten und den Sendethread sperren. Dauert es länger als close_grace, wird es abgebrochen. Rückgabe: ob die Sperre gehalten wird."""  # v1.52
        if self._write_lock.acquire(timeout=self.close_grace):  # v1.52
            return True  # v1.52
        end = time.monotonic() + self.close_abort  # v1.52
        while time.monotonic() < end:  # v1.52
            for name in ("cancel_write", "reset_output_buffer"):  # v1.52: wartendes write() abbrechen, Ausgang leeren (sonst wartet flush() weiter)
                try:  # v1.52
                    getattr(ser, name)()  # v1.52
                except Exception:                         # noqa: BLE001  # v1.52: Anschluss ohne diese Funktion (WLAN) oder schon weg
                    pass  # v1.52
            if self._write_lock.acquire(timeout=0.1):  # v1.52
                return True  # v1.52
        return False  # v1.52

    def close_when_idle(self, ser, close) -> bool:  # v1.52
        """close() erst aufrufen, wenn kein anderer Thread mehr auf ser liest oder schreibt (Issue 333: Windows schreibt sonst in schon freigegebenen Speicher, Python stürzt
        später an beliebiger Stelle ab). Der Empfang ist vorher mit _stop_reader zu beenden. Hängt ein Thread trotz Abbruch im Treiber, wartet ein eigener Thread auf
        sein Ende und schließt dann. Rückgabe: ob der Anschluss jetzt geschlossen ist."""  # v1.52
        self._closing_port = ser  # v1.52
        reader = self._rx_thread if ser is getattr(self, "arduino", None) else None  # v1.52
        if reader is threading.current_thread() or (reader is not None and not reader.is_alive()):  # v1.52
            reader = None  # v1.52
        lock = self._write_lock  # v1.52
        if reader is None and self._acquire_write_lock(ser):  # v1.52
            try:  # v1.52
                close()  # v1.52
            finally:  # v1.52
                self._closing_port = None  # v1.52
                lock.release()  # v1.52
            return True  # v1.52

        def close_later():  # v1.52
            if reader is not None:  # v1.52
                reader.join()  # v1.52
            with lock:  # v1.52
                try:  # v1.52
                    ser.close()  # v1.52
                except Exception:                         # noqa: BLE001  # v1.52
                    logger.debug("Verspätetes Schließen fehlgeschlagen", exc_info=True)  # v1.52
                if self._closing_port is ser:  # v1.52
                    self._closing_port = None  # v1.52
            logger.info("Schließen: Anschluss verspätet geschlossen")  # v1.52

        logger.warning("Schließen: ein Thread hängt noch im Treiber (%s), der Anschluss wird erst danach geschlossen", "Lesen" if reader is not None else "Schreiben")  # v1.52
        threading.Thread(target=close_later, name="serial-late-close", daemon=True).start()  # v1.52
        return False  # v1.52

    def close_for_exit(self, timeout=2.0) -> bool:  # v1.52
        """Beenden des Programms (headless_shutdown): Empfang beenden, dann schließen. Läuft gerade ein Verbindungsaufbau oder eine Erkennung, gehört der Anschluss diesem Thread:
        dann nicht schließen, das Ende des Prozesses gibt ihn frei. Rückgabe: ob der Anschluss geschlossen ist."""  # v1.52
        if not self._conn_lock.acquire(timeout=timeout):  # v1.52
            return False  # v1.52
        try:  # v1.52
            if not PORT_ACCESS_LOCK.acquire(timeout=timeout):  # v1.52
                return False  # v1.52
            try:  # v1.52
                ser = self.arduino  # v1.52
                if ser is None:  # v1.52
                    return True  # v1.52
                self._stop_reader()  # v1.52
                self._close_serial(ser, "Beenden")  # v1.52
                self.arduino = None  # v1.52
                return not getattr(ser, "is_open", False)  # v1.52
            finally:  # v1.52
                PORT_ACCESS_LOCK.release()  # v1.52
        finally:  # v1.52
            self._conn_lock.release()  # v1.52

    # def _close_serial(self, ser):  # v1.38  # v1.39 (entfallen)
    def _close_serial(self, ser, grund=""):  # v1.39: grund = Anlass für das Protokoll (Trennen, Fehler ...)
        """Anschluss schliessen. Vorher DTR und RTS ausschalten (ausser beim Pico): Beim ESP32 (LM Pro) haelt RTS an mit DTR aus den Chip im Reset; der Treiber
        behaelt den letzten Pegel nach dem Schliessen eventuell bei (Issue 129: nach Trennen blieb die LM Pro im Reset haengen)."""  # v1.38
        if ser is None:  # v1.38
            return  # v1.38
        self.close_when_idle(ser, lambda: self._close_serial_now(ser, grund))  # v1.52: nie schließen, solange ein anderer Thread liest oder schreibt

    def _close_serial_now(self, ser, grund=""):  # v1.52: aus _close_serial verschoben, Aufruf nur über close_when_idle
        logger.info("Schließen %s (%s): Steuerleitungen vorher: %s", getattr(ser, "portstr", "") or getattr(ser, "port", "") or "", grund or "ohne Angabe", signal_text(ser))  # v1.39
        # if not self._board_needs_dtr():  # v1.38  # v1.39 (entfallen)
        needs_dtr = self._dtr_on_open if self._dtr_on_open is not None else self._board_needs_dtr()  # v1.39: wie beim Öffnen entschieden, nicht neu nach dem Blatt
        if not needs_dtr:  # v1.39
            lines_off(ser)  # v1.40: zuerst RTS, dann DTR (serial_transport.lines_off)
            logger.info("Schließen: DTR und RTS ausgeschaltet (%s), Steuerleitungen: %s", self._dtr_reason, signal_text(ser))  # v1.39
        else:  # v1.39
            logger.info("Schließen: DTR und RTS bleiben unverändert (%s)", self._dtr_reason)  # v1.39
        ser.close()  # v1.38
        self._dtr_on_open = None  # v1.39
        logger.info("Schließen: Anschluss geschlossen (was der Treiber danach an DTR und RTS legt, lässt sich nicht lesen)")  # v1.39

    def connect_if_not_connected(self, port=None):
        with self._conn_lock:  # v1.20: ein laufender Verbindungsaufbau (self.arduino ist schon gesetzt, der Handshake laeuft noch) wird abgewartet, nicht mitbenutzt
            if self.is_connection_open():
                return True
        if upload_running():                                               # DCC-Keyboard, Z21, Testtasten: dem Hochladen nicht den Anschluss wegnehmen (Issue 531, 2.7)  # v1.68
            logger.info("Nicht verbunden: es wird gerade hochgeladen")  # v1.68
            return False  # v1.68
        # v1.62: connect() läuft außerhalb dieser Sperre. Seine Fehlermeldungen und die Geräteauswahl (Dialoge) warten sonst auf den Anwender, während die Sperre gehalten wird und andere Verbindungen blockiert sind
        return self.connect(port=port, wlan=True)  # v1.10: auch mit Anschlussangabe (Testtasten) zuerst die eingetragene WLAN-Verbindung

    def _set_connect_status(self, text, fg="black"):
        text = tr(text)  # v1.05: feste Texte wie 'Nicht Verbunden' in der eingestellten Sprache (zusammengesetzte Texte sind schon uebersetzt oder bleiben)
        self.connect_status = (text, fg)
        self.set_connectstatusmessage(text, fg=fg)

    def _fail_connect(self):
        self.arduino = None
        self.ARDUINO_status = ""
        self.ARDUINO_current_portname = ""
        self._set_connect_status("Nicht Verbunden", "black")
        return False

    def _remember_port(self, port):  # v1.46
        """Den offenen USB-Anschluss als Einstellung serportname merken: sie ist der Rueckfall fuer Blaetter ohne eigenen Anschluss und stand sonst auf einem frueheren
        Geraet (Meldung 'verbunden (COM7)' bei offenem COM25, Wiederverbinden nach dem Hochladen am alten Anschluss). Nur im Speicher (setConfigData), wie die anderen Stellen."""  # v1.46
        port = str(port or "").strip()  # v1.46
        if not port or port.upper() in ("NO DEVICE", "COM?") or port.upper().startswith("IP:"):  # v1.46
            return  # v1.46
        try:  # v1.46
            if str(self.getConfigData("serportname") or "").strip().upper() != port.upper():  # v1.46
                self.setConfigData("serportname", port)  # v1.46
        except Exception:                                      # noqa: BLE001  # v1.46
            logger.debug("Anschluss nicht als serportname gemerkt", exc_info=True)  # v1.46

    sheet_port_provider = None  # v1.14 (Issue 59): Funktion ohne Argument, liefert den USB-Anschluss des aktiven Blatts (oder None): hat Vorrang vor der globalen Einstellung serportname

    wifi_target_provider = None  # v1.09: Funktion ohne Argument, liefert (Adresse, Passwort) der eingetragenen ESP32-WLAN-Verbindung des aktiven Blatts oder None (setzt webmobaledlib.py)

    def connect(self, port=None, wlan=None):
        # """wlan=None: ohne Anschlussangabe zuerst die eingetragene ESP32-WLAN-Verbindung versuchen, dann USB; wlan=False: nur USB."""  # v1.09  # v1.57 (entfallen)
        """wlan=None: ohne Anschlussangabe zuerst die eingetragene ESP32-WLAN-Verbindung versuchen, dann USB; wlan=False: nur USB.
        Meldungen und Rückfragen kommen erst nach dem Freigeben der Sperre: Trennen und Neuverbinden warten nicht auf die Antwort (Issue 430)."""  # v1.09  # v1.57
        dialogs = []  # v1.57
        with self._conn_lock:
            if (port is None or wlan) and wlan is not False and self.wifi_target_provider is not None:  # v1.09/v1.10
                try:
                    target = self.wifi_target_provider()
                except Exception:                                  # noqa: BLE001
                    logger.debug("wifi_target_provider fehlgeschlagen", exc_info=True)
                    target = None
                if target:
                    if self._is_connected_to(target[0], via_ip=True):  # v1.20: schon mit diesem ESP32 verbunden: nicht trennen und neu verbinden
                        logger.info("Verbindung zu %s besteht schon, sie wird wiederverwendet", target[0])  # v1.20
                        return True  # v1.20
                    if self.arduino:
                        self.disconnect()
                    logger.info("connect: zuerst WLAN %s", target[0])
                    if self.connectIP(target[0], esp32_password=target[1]) and self.is_connection_open():
                        return True
                    logger.info("connect: WLAN %s nicht erreichbar, weiter mit USB", target[0])
            # return self._connect(port)  # v1.57 (entfallen)
            result = self._connect(port, dialogs)  # v1.57
        for show in dialogs:  # v1.57
            result = show() is True  # v1.57
        return result  # v1.57

    # def _connect(self, port=None):  # v1.57 (entfallen)
    def _connect(self, port=None, dialogs=None):  # v1.57
        """dialogs: Liste für Meldungen, die der Aufrufer nach dem Freigeben der Sperre zeigt (None: gleich zeigen)"""  # v1.57
        def later(show):  # v1.57
            if dialogs is None:  # v1.57
                return show() is True  # v1.57
            dialogs.append(show)  # v1.57
            return False  # v1.57

        if port is None and self.sheet_port_provider is not None:  # v1.14 (Issue 59): Anschluss des aktiven Blatts
            try:  # v1.14
                port = self.sheet_port_provider() or None  # v1.14
            except Exception:                                      # noqa: BLE001  # v1.14
                logger.debug("sheet_port_provider fehlgeschlagen", exc_info=True)  # v1.14
                port = None  # v1.14
        if port is None:
            port = self.getConfigData("serportname")
        port = str(port or "")                         # kann eine Zelle (CRange) sein
        if port.isdigit():
            port = "COM" + port                        # wie F00.port_check_format
        if self._s3_usb_blocked(port):  # v1.43: ESP32-S3 am USB-Stecker: gesperrt, der UART-Stecker gilt
            logger.info("Verbinden %s gesperrt: ESP32-S3 am USB-Stecker", port)  # v1.43
            # self._msg(tr("Der ESP32-S3 ist über den USB-Stecker (#1#) verbunden. Am USB-Stecker gehen Daten verloren, Hochladen und Verbinden sind dort gesperrt. Bitte den anderen USB-Stecker des Boards verwenden und den Port neu wählen.").replace("#1#", port), tr("ESP32-S3: USB-Stecker"))  # v1.43 (beim stillen Verbinden nur ins Protokoll)  # v1.57 (entfallen)
            later(lambda: self._msg(tr("Der ESP32-S3 ist über den USB-Stecker (#1#) verbunden. Am USB-Stecker gehen Daten verloren, Hochladen und Verbinden sind dort gesperrt. Bitte den anderen USB-Stecker des Boards verwenden und den Port neu wählen.").replace("#1#", port), tr("ESP32-S3: USB-Stecker")))  # v1.43 (beim stillen Verbinden nur ins Protokoll)  # v1.57
            return self._fail_connect()  # v1.43
        if port.startswith("IP:"):
            ok = self.connectIP(IPAdresse=port[3:])  # v1.20
            if not ok:  # v1.20: wie bisher bleibt ARDUINO_IP nach einem Fehlschlag aus
                self.ARDUINO_IP = False  # v1.20
            return ok  # v1.20
        try:  # v1.20: wer verbindet (Aufrufer von connect)
            import sys as _sys  # v1.19
            _c = _sys._getframe(2)  # v1.20
            logger.info("connect %s (von %s:%s %s)", port, _c.f_code.co_filename.split("\\")[-1].split("/")[-1], _c.f_lineno, _c.f_code.co_name)  # v1.19, v1.20
        except ValueError:  # v1.20
            logger.info("connect %s", port)  # v1.20
        try:  # v1.17: der Dialog Geraeteauswahl belegt die Anschluesse (Ident, Abfrage von Typ und Version): stilles Verbinden jetzt nicht
            import proggen.M07_COM_Port_New as _M07Dlg
            if getattr(self, "quiet", False) and getattr(_M07Dlg, "Device_Dialog_Open", False):
                logger.info("Stilles Verbinden mit %s uebersprungen: der Dialog Geraeteauswahl ist offen", port)
                return False
        except Exception:                                  # noqa: BLE001
            logger.debug("Dialog-Zustand nicht lesbar", exc_info=True)
        if self._is_connected_to(port):  # v1.19, v1.20: schon offen am selben Anschluss: wiederverwenden, nicht neu oeffnen (Reset)
            logger.info("Verbindung zu %s besteht schon, sie wird wiederverwendet", port)  # v1.19
            self._remember_port(port)  # v1.46
            return True  # v1.19
        self.ARDUINO_IP = False  # v1.20 (stand vorher am Anfang von _connect)
        if self.is_connection_open():
            self.disconnect()
        if port == "" or port.upper() == "NO DEVICE":
            # self._msg("Es ist kein Port ausgewählt.", "Verbinden")  # v1.57 (entfallen)
            later(lambda: self._msg("Es ist kein Port ausgewählt.", "Verbinden"))  # v1.57
            return self._fail_connect()
        self._set_connect_status(tr('Versuch sich mit dem Gerät am Port ') + port + " zu verbinden ...", "red")  # v1.16: Gerät statt ARDUINO
        status, err = self._open_and_handshake(port)  # v1.20: Oeffnen und Handshake exklusiv (PORT_ACCESS_LOCK)
        if status == "ok":  # v1.20
            self._remember_port(port)  # v1.46
            self._query_right_arduino(port)  # v1.59
            return True  # v1.20
        if status == "open_error":  # v1.20: Fehlerdialog AUSSERHALB der Sperre (der Dialog Geraeteauswahl braucht sie fuer seine Abfragen)
            macro = self.MacroDef.data.get("StartPage", {}) if getattr(self, "MacroDef", None) else {}
            title = macro.get("connect_open_error_title", tr("Fehler beim Öffnen der Verbindung"))  # v1.15
            text = macro.get("msg_connect_open_error", "Der Port {} konnte nicht geöffnet werden.").format(port)
            if not self._port_present(port):  # v1.34: Anschluss am Rechner nicht vorhanden (Geraet nicht angesteckt): gleich die Geraeteauswahl, wie bei den Testtasten (Check_USB_Port_with_Dialog)
                self._fail_connect()  # v1.34
                if getattr(self, "quiet", False):  # v1.34: stilles Verbinden: kein Dialog
                    logger.info("Stilles Verbinden: Anschluss %s nicht vorhanden, keine Geraeteauswahl", port)  # v1.34
                    return False  # v1.34
                logger.info("Verbinden: Anschluss %s ist am Rechner nicht vorhanden, Geraeteauswahl ohne Rueckfrage", port)  # v1.34
                # answer = 6  # v1.34  # v1.57 (entfallen)
            # else:  # v1.34: Anschluss vorhanden, aber nicht zu oeffnen (meist von einem anderen Programm belegt): Grund nennen, Ja/Nein  # v1.57 (entfallen)
                # logger.info("Verbinden: Anschluss %s ist vorhanden, liess sich aber nicht oeffnen: %s", port, err)  # v1.34  # v1.57 (entfallen)
                # text = text + "\n\n" + tr("Der Port ist vorhanden, lässt sich aber nicht öffnen. Wahrscheinlich benutzt ihn gerade ein anderes Programm (zum Beispiel ein Serial Monitor oder die ARDUINO IDE).")  # v1.34  # v1.57 (entfallen)
                # answer = self._msg(text, title, 4 + 32)   # vbYesNo + vbQuestion  # v1.34  # v1.57 (entfallen)
                # self._fail_connect()  # v1.34  # v1.57 (entfallen)
            # if answer == 6:                               # Ja: anderen Port waehlen  # v1.57 (entfallen)
                # try:  # v1.57 (entfallen)
                    # import proggen.M07_COM_Port_New as M07New  # v1.57 (entfallen)
                    # import proggen.M25_Columns as M25  # v1.57 (entfallen)
                    # res, new_port = M07New.Show_USB_Port_Dialog(M25.COMPort_COL, " ")  # v1.57 (entfallen)
                    # if res:  # v1.57 (entfallen)
                        # return self._connect(new_port)  # v1.57 (entfallen)
                # except Exception:                         # noqa: BLE001  # v1.57 (entfallen)
                    # logger.info("Portauswahl nicht moeglich", exc_info=True)  # v1.57 (entfallen)
            # return False  # v1.57 (entfallen)
                return later(lambda: self._other_port())  # v1.57
            # Anschluss vorhanden, aber nicht zu oeffnen (meist von einem anderen Programm belegt): Grund nennen, Ja/Nein  # v1.57
            logger.info("Verbinden: Anschluss %s ist vorhanden, liess sich aber nicht oeffnen: %s", port, err)  # v1.34  # v1.57
            kind = open_error_kind(err, port)  # v1.66
            if kind == "rights":  # v1.60  # v1.66
                text = text + "\n\n" + HP.rights_text(port)  # v1.60
            elif kind == "device":  # v1.66
                text = text + "\n\n" + HP.device_error_text(port, windows_error_number(err))  # v1.66
            else:  # v1.60
                text = text + "\n\n" + tr("Der Port ist vorhanden, lässt sich aber nicht öffnen. Wahrscheinlich benutzt ihn gerade ein anderes Programm (zum Beispiel ein Serial Monitor oder die ARDUINO IDE).")  # v1.34  # v1.57
            self._fail_connect()  # v1.34  # v1.57
            return later(lambda: self._msg(text, title, 4 + 32) == 6 and self._other_port())   # vbYesNo + vbQuestion, Ja: anderen Port waehlen  # v1.57
        if status == "dropped":  # v1.20
            return self._fail_connect()  # v1.20
        # status == "read_error"  # v1.20
        self._fail_connect()  # v1.20: erst Status und Anschluss freigeben, dann der Dialog
        if self.chip_check and chip_check_needed(port):  # v1.44: nur im Ablauf der Geräteauswahl; keine Info: einmalig den Chip mit esptool prüfen (der Anschluss ist jetzt geschlossen, esptool läuft unter der Anschluss-Sperre)
            logger.info("Verbinden %s: keine Info, esptool prüft den Chip", port)  # v1.44
            verify_esp32_chip(port)  # v1.44
        rx_n, rx_bad = getattr(self, "_rx_info", (0, False))  # v1.33
        logger.info("Verbinden %s: keine gueltige Startmeldung, empfangen: %d Byte(s)%s", port, rx_n, ", unlesbare Zeichen" if rx_bad else "")  # v1.33
        _other = self._other_device_type(port)  # v1.45: die Geräteauswahl hat hier ein anderes MobaLedLib-Gerät erkannt (PicoServo-Tiny ...)
        if _other:  # v1.45
            logger.info("Verbinden %s: am Anschluss ist ein anderes MobaLedLib-Geraet (%s), keine LichtMaschine", port, _other)  # v1.45
            # self._msg(tr("Am Anschluss {port} ist ein anderes MobaLedLib-Gerät angeschlossen ({typ}), keine LichtMaschine. Auf ihm läuft eine eigene Firmware, zum Beispiel PicoServo-Tiny für Servos. Mit ihm kann sich das Studio nicht als LichtMaschine verbinden.", port=port, typ=_other) + "\n\n"  # v1.45  # v1.57 (entfallen)
            later(lambda: self._msg(tr("Am Anschluss {port} ist ein anderes MobaLedLib-Gerät angeschlossen ({typ}), keine LichtMaschine. Auf ihm läuft eine eigene Firmware, zum Beispiel PicoServo-Tiny für Servos. Mit ihm kann sich das Studio nicht als LichtMaschine verbinden.", port=port, typ=_other) + "\n\n"  # v1.45  # v1.57
                      + tr("Soll das Gerät wieder als LichtMaschine arbeiten, das MobaLedLib-Programm mit dem Knopf 'Zum Arduino schicken' neu aufspielen. Findet das Hochladen den Pico nicht, den Pico mit gedrückter BOOTSEL-Taste anstecken."),  # v1.45
                      # tr("Keine LichtMaschine an diesem Anschluss"))  # v1.45  # v1.57 (entfallen)
                      tr("Keine LichtMaschine an diesem Anschluss")))  # v1.45  # v1.57
            return False  # v1.45
        if rx_bad:  # v1.33: Zeichen kommen an, sind aber unlesbar: anderes Programm auf dem Geraet oder falsche Baudrate
            _hint = tr("Das Gerät sendet unlesbare Zeichen. Wahrscheinlich läuft darauf ein anderes Programm oder es verwendet eine andere Baudrate (erwartet: 115200).")  # v1.33
        elif rx_n == 0:  # v1.33
            _hint = tr("Vom Gerät kommt keine Antwort. Prüfe Anschluss und Kabel und ob der richtige Port gewählt ist.")  # v1.33
        else:  # v1.33
            _hint = tr("Das Gerät antwortet, aber nicht mit der erwarteten Startmeldung.")  # v1.33
        _cable = self._s3_cable_hint(port) if rx_n == 0 else ""  # v1.43: ESP32-S3 mit zwei USB-Steckern
        if rx_n == 0 and not _cable:  # v1.45
            _cable = self._pico_no_answer_hint(port)  # v1.45: Pico ohne Antwort: vielleicht läuft eine andere Firmware (PicoServo-Tiny)
        if _cable:  # v1.43
            _hint = _hint + "\n\n" + _cable  # v1.43
        # self._msg(tr("Falsche oder keine Antwort vom Gerät.") + "\n\n" + _hint + "\n\n"  # v1.33  # v1.57 (entfallen)
        later(lambda: self._msg(tr("Falsche oder keine Antwort vom Gerät.") + "\n\n" + _hint + "\n\n"  # v1.33  # v1.57
                  + tr("Prüfe, ob das richtige MobaLedLib-Programm auf das Gerät geladen ist. Es muss mit dem Compilerschalter") + "\n  #define RECEIVE_LED_COLOR_PER_RS232\n"  # v1.33
                  + tr("übersetzt sein. Das Programm kann mit dem Knopf 'Zum Arduino schicken' geladen werden.") + "\n\n"  # v1.33
                  + tr("Ein Uno ist von einem Nano mit neuem Bootloader nicht zu unterscheiden. Bei einem Uno muss im Reiter LichtMaschine der Optionen das Board Uno eingestellt sein, bevor das Programm geladen wird."),  # v1.33  # v5.74
                  # tr("Fehler beim Lesen der Antwort des Geräts"))  # v1.33  # v1.57 (entfallen)
                  tr("Fehler beim Lesen der Antwort des Geräts")))  # v1.33  # v1.57
        return False  # v1.20

    def _other_port(self):  # v1.57
        """Geräteauswahl zeigen und mit dem gewählten Anschluss verbinden"""  # v1.57
        try:  # v1.57
            import proggen.M07_COM_Port_New as M07New  # v1.57
            import proggen.M25_Columns as M25  # v1.57
            res, new_port = M07New.Show_USB_Port_Dialog(M25.COMPort_COL, " ")  # v1.57
            if res:  # v1.57
                return self.connect(new_port)  # v1.57
        except Exception:                         # noqa: BLE001  # v1.57
            logger.info("Portauswahl nicht moeglich", exc_info=True)  # v1.57
        return False  # v1.57

    @staticmethod
    def _s3_usb_blocked(port):  # v1.43
        """True, wenn der Anschluss der USB-Stecker eines ESP32-S3 ist (USB-Kennung 303A, headless_usb_detect.chip_for_device): dort verliert der Treiber des Chips Daten, Verbinden ist gesperrt."""  # v1.43
        try:  # v1.43
            from headless import headless_usb_detect as UD  # v1.43
            return UD.chip_for_device(port) == "ESP32S3_USB"  # v1.43
        except Exception:                                  # noqa: BLE001  # v1.43
            return False  # v1.43

    @staticmethod
    def _other_device_type(port):  # v1.45
        """type laut '~MLLINFO' (M07_COM_Port_New.OTHER_TYPES, zum Beispiel 'PICOSERVO'), wenn die Geräteauswahl am Anschluss ein anderes MobaLedLib-Gerät als eine LichtMaschine erkannt hat; sonst ''."""  # v1.45
        # try:  # v1.45  # v1.53 (entfallen)
            # import sys  # v1.45  # v1.53 (entfallen)
            # other = getattr(sys.modules.get("proggen.M07_COM_Port_New"), "OTHER_TYPES", {}) or {}  # v1.45  # v1.53 (entfallen)
            # key = str(port or "").strip().upper()  # v1.45  # v1.53 (entfallen)
            # for dev, typ in other.items():  # v1.45: Groß-/Kleinschreibung des Anschlusses egal (COM6/com6)  # v1.53 (entfallen)
                # if str(dev).strip().upper() == key and str(typ or "").strip():  # v1.45  # v1.53 (entfallen)
                    # return str(typ).strip()  # v1.45  # v1.53 (entfallen)
        # except Exception:                                  # noqa: BLE001  # v1.45  # v1.53 (entfallen)
            # pass  # v1.45  # v1.53 (entfallen)
        # return ""  # v1.45  # v1.53 (entfallen)
        return HP.other_device(port)  # v1.53

    @staticmethod
    def _pico_no_answer_hint(port):  # v1.45
        """Hinweis, wenn ein Pico (USB-Kennung 2E8A) beim Verbinden nicht antwortet: auf ihm läuft vielleicht eine andere Firmware (zum Beispiel PicoServo-Tiny); leer bei allen anderen Geräten."""  # v1.45
        try:  # v1.45
            # from serial.tools import list_ports  # v1.45  # v1.53 (entfallen)
            # for p in list_ports.comports():  # v1.45  # v1.53 (entfallen)
                # if str(p.device).upper() == str(port).upper():  # v1.45  # v1.53 (entfallen)
                    # if getattr(p, "vid", None) == 0x2E8A or port_type(p) == "Pico":  # v1.45  # v1.53 (entfallen)
            p = HP.find_port(port)  # v1.53
            if p is not None:  # v1.53
                if getattr(p, "vid", None) == 0x2E8A or port_type(p) == "Pico":  # v1.53
                    return tr("Auf dem Pico läuft vielleicht eine andere Firmware (zum Beispiel PicoServo-Tiny für Servos). Die Geräteauswahl zeigt, was am Anschluss steckt. Soll er als LichtMaschine arbeiten, das Programm mit 'Zum Arduino schicken' neu aufspielen; findet das Hochladen den Pico nicht, ihn mit gedrückter BOOTSEL-Taste anstecken.")  # v1.45  # v1.53
                return ""  # v1.45  # v1.53
        except Exception:                                  # noqa: BLE001  # v1.45
            pass  # v1.45
        return ""  # v1.45

    @staticmethod
    def _s3_cable_hint(port):  # v1.43
        """Keine Antwort beim Verbinden an einem ESP32-S3 am UART-Stecker (USB-UART-Bruecke, Umgebung esp32s3): oft laeuft auf dem Board noch eine Firmware fuer den USB-Stecker (esp32s3usb).
        Der Hinweis raet, die Firmware ueber diesen Stecker neu hochzuladen; leer bei allen anderen Geraeten."""  # v1.43
        try:  # v1.43
            from headless import headless_usb_detect as UD  # v1.43
            if UD.chip_for_device(port) == "ESP32S3":  # v1.43
                return tr("Der ESP32-S3 antwortet nicht. Auf dem Board läuft vielleicht noch eine Firmware für den anderen USB-Stecker. Bitte die Firmware über diesen Stecker neu hochladen.")  # v1.43
        except Exception:                                  # noqa: BLE001  # v1.43
            pass  # v1.43
        return ""  # v1.43

    @staticmethod
    def _monitor_dtr(port):  # v1.23
        """DTR (und RTS) fuer den Serial Monitor nach dem Geraet am Anschluss: True beim Pico (sein serieller USB-Anschluss sendet nur mit DTR), False bei Nano, Uno und ESP32 (DTR setzt sie
        zurueck), None wenn der Typ nicht erkennbar ist (dann gilt das Board im Blatt wie beim normalen Verbinden)."""
        try:
            # from serial.tools import list_ports  # v1.53 (entfallen)
            # for p in list_ports.comports():  # v1.53 (entfallen)
                # if str(p.device).upper() == str(port).upper():  # v1.53 (entfallen)
                    # typ = port_type(p)  # v1.53 (entfallen)
                    # if typ == "Pico" or getattr(p, "vid", None) == 0x2E8A:  # v1.53 (entfallen)
                        # return True  # v1.53 (entfallen)
                    # return False if typ in ("Nano/Uno", "ESP32") else None  # v1.53 (entfallen)
            p = HP.find_port(port)  # v1.53
            if p is not None:  # v1.53
                typ = port_type(p)  # v1.53
                if typ == "Pico" or getattr(p, "vid", None) == 0x2E8A:  # v1.53
                    return True  # v1.53
                return False if typ in ("Nano/Uno", "ESP32") else None  # v1.53
        except Exception:                                  # noqa: BLE001
            logger.debug("Typ des Anschlusses nicht ermittelt", exc_info=True)
        return None

    def connect_monitor(self, port):  # v1.22
        """Serial Monitor: den Anschluss nur oeffnen und mitlesen. Anders als connect() fragt es das Geraet nicht ab ('#?' mit Pruefung der Antwort LEDs_AutoProg): es kann jedes Geraet
        sein, auch eines ohne MobaLedLib-Programm oder mit einem anderen. Rueckgabe True, wenn die Verbindung steht."""
        port = str(port or "").strip()
        if port.isdigit():
            port = "COM" + port
        if not port or port.upper() in ("NO DEVICE", "COM?"):
            self._msg("Es ist kein Port ausgewählt.", "Verbinden")
            return False
        with self._conn_lock:
            if self._is_connected_to(port):
                return True
            if self.is_connection_open():
                self.disconnect()
            self.ARDUINO_IP = False
            self._set_connect_status(tr('Versuch sich mit dem Gerät am Port ') + port + " zu verbinden ...", "red")
            self.monitor_only = True
            saved_dtr = self.dtr_override
            dtr = self._monitor_dtr(port)  # v1.23
            if dtr is not None:
                self.dtr_override = dtr
            try:
                status, err = self._open_and_handshake(port)
            finally:
                self.monitor_only = False
                self.dtr_override = saved_dtr
            if status != "ok":
                self._fail_connect()  # v1.64: unter der Sperre; sonst kann ein parallel geöffneter Anschluss verwaist bleiben
        if status == "ok":
            return True
        if status == "open_error":
            # self._msg("Der Port {} konnte nicht geöffnet werden.".format(port), tr("Fehler beim Öffnen der Verbindung"))  # v1.56 (entfallen)
            self._msg(tr("Der Port {} konnte nicht geöffnet werden.").format(port), tr("Fehler beim Öffnen der Verbindung"))  # v1.56
        return False

    def _is_connected_to(self, target, via_ip=False):  # v1.20
        """Ist schon eine fertig aufgebaute Verbindung zu diesem Anschluss (COM7, /dev/ttyUSB0) bzw. dieser IP-Adresse offen? ARDUINO_current_portname wird erst nach dem Handshake gesetzt."""  # v1.20
        return (self.is_connection_open() and bool(self.ARDUINO_IP) == bool(via_ip)  # v1.20
                and str(getattr(self, "ARDUINO_current_portname", "") or "").upper() == str(target or "").upper())  # v1.20

    connecting = False  # v1.24
    monitor_probe_ms = 250  # v1.29: so lange wartet der Serial Monitor auf die Antwort des Tests auf den EFFECT Mode

    def _quick_effect_probe(self, port):  # v1.29, v1.30
        """Schneller Test fuer den Serial Monitor: ein '#?' senden und hoechstens monitor_probe_ms auf '#?LEDs_AutoProg' warten (kein Warten auf den Start des Geraets, kein Wiederholen).
        Hart begrenzt: der Test laeuft in einem eigenen Thread, nach der Frist wird er aufgegeben (ein Geraet, das das Schreiben blockiert oder nur Unsinn sendet, haelt das Verbinden nicht auf).
        True: das Geraet meldet sich im EFFECT Mode (Startmeldung ausgewertet, '#X' gesendet wie beim normalen Verbinden)."""
        t1 = _const("SerialIF_teststring1", "#?LEDs_AutoProg")
        limit = self.monitor_probe_ms / 1000.0
        ser = self.arduino
        cancel = threading.Event()
        result = {"msg": None}
        orig_write_timeout = getattr(ser, "write_timeout", None)

        def worker():
            txt = ""
            end = time.time() + limit
            try:
                try:
                    ser.write_timeout = limit                      # ein blockiertes Schreiben bricht ab (pyserial: SerialTimeoutException)
                except Exception:                                  # noqa: BLE001
                    pass
                ser.write(b"#?" + bytes([13, 10]))
                while time.time() < end and not cancel.is_set():
                    if ser.in_waiting > 0:
                        txt += ser.read(min(ser.in_waiting, 512)).decode(errors="ignore")[-2000:]
                        pos = txt.find(t1)
                        if pos != -1:
                            pos2 = txt.find(chr(13) + chr(10), pos)
                            if pos2 != -1:
                                result["msg"] = txt[pos + 2:pos2]
                                return
                        txt = txt[-2000:]
                    time.sleep(0.005)
            except Exception:                                      # noqa: BLE001
                logger.debug("Schneller Test auf den EFFECT Mode ohne Ergebnis", exc_info=True)

        t = threading.Thread(target=worker, name="serial-probe", daemon=True)
        t.start()
        t.join(limit + 0.05)
        try:
            ser.write_timeout = orig_write_timeout                 # wie vorher (ein haengendes Schreiben im Thread laeuft nach seinem Zeitlimit von selbst ab)
        except Exception:                                          # noqa: BLE001
            pass
        if t.is_alive():
            cancel.set()
            logger.info("Schneller Test auf den EFFECT Mode an %s nach %d ms abgebrochen: DIRECT Mode", port, self.monitor_probe_ms)
            return False
        msg = result["msg"]
        if msg is None:
            return False
        self.queue.put(msg)
        self.determine_ARDUINO_Properties_from_Startmessage(msg)
        self.send_to_ARDUINO("#X" + chr(13) + chr(10))
        return True

    def _open_and_handshake(self, port):  # v1.24: Huelle, setzt das Kennzeichen connecting
        self.connecting = True  # v1.24
        self.monitor_connected = bool(getattr(self, "monitor_only", False))  # v1.27: merken, ob nur mitgelesen wird (fuer die automatische Neuverbindung)
        try:
            return self._open_and_handshake_core(port)  # v1.24
        finally:
            self.connecting = False  # v1.24
            ser = self.arduino  # v1.41: das Zeitlimit gilt nur fuer das Verbinden, danach wie vorher (ohne Zeitlimit)
            if getattr(ser, "is_open", False) and getattr(ser, "write_timeout", None) == self.connect_write_timeout:  # v1.41
                try:  # v1.41
                    ser.write_timeout = None  # v1.41
                except Exception:                         # noqa: BLE001  # v1.41
                    logger.debug("Zeitlimit fuer Schreiben nicht zurueckgesetzt", exc_info=True)  # v1.41

    def _open_and_handshake_core(self, port):  # v1.20: aus _connect verschoben; Ergebnis (Status, Fehler), Status: ok, open_error, dropped, read_error
        """Oeffnet den Anschluss und liest die Startmeldung ('#?'). Alles unter PORT_ACCESS_LOCK: Die Abfragen der Geraeteauswahl und die Erkennung greifen nicht dazwischen
        und oeffnen den Anschluss nicht ein zweites Mal. Keine Dialoge hier (sonst blockiert die Sperre die Geraeteauswahl)."""  # v1.20
        with PORT_ACCESS_LOCK:  # v1.20
            try:
                import serial
                self.ARDUINO_status = "Connecting"
                self.arduino = self._open_serial(serial, port)  # v1.06
                try:  # v1.41: Schreiben mit Zeitlimit (pyserial: SerialTimeoutException, eine OSError); am Ende des Verbindens wieder zurueckgesetzt (_open_and_handshake)
                    self.arduino.write_timeout = self.connect_write_timeout  # v1.41
                except Exception:                         # noqa: BLE001  # v1.41
                    logger.debug("Zeitlimit fuer Schreiben nicht gesetzt", exc_info=True)  # v1.41
                self.ARDUINO_startmessage = ""  # v1.18: Startmeldung des vorherigen Geraets verwerfen
                self._evaluated_startmsg = None  # v1.19: neue Verbindung, neue Auswertung
            except BaseException as e:                    # noqa: BLE001
                logger.info("Port %s nicht zu oeffnen: %s", port, e)
                return "open_error", e  # v1.20

            if getattr(self, "monitor_only", False) and self._quick_effect_probe(port):  # v1.29: Serial Monitor: das Geraet meldet sich im EFFECT Mode: normale Verbindung
                self.monitor_connected = False  # v1.29
                self.ARDUINO_current_portname = port  # v1.29
                self.ARDUINO_status = "Connected"  # v1.29
                self._set_connect_status(tr('Verbunden mit ') + port + " - EFFECT Mode", "green")  # v1.29
                self._start_reader()  # v1.29
                return "ok", None  # v1.29
            if getattr(self, "monitor_only", False):  # v1.22: Serial Monitor: nur mitlesen, keine Abfrage am Geraet (DIRECT Mode)
                self.ARDUINO_current_portname = port
                self.ARDUINO_status = "Connected"
                self._set_connect_status(tr('Verbunden mit ') + port + " - DIRECT Mode", "green")  # v1.28: der Monitor ist der Direktmodus (kein EFFECT Mode)
                self._start_reader()
                return "ok", None

            # time.sleep(1)  # v1.40 (entfallen: beim Verbinden gibt es keinen Reset (DTR/RTS wie open_port sie setzt), die Wartezeit war nur Verzögerung; bleibt die Antwort aus, wiederholt die Schleife die Anfrage '#?')
            logger.info("Verbinden %s: Steuerleitungen vor der Anfrage '#?': %s", port, signal_text(self.arduino))  # v1.40
            self.send_to_ARDUINO_init_buffer(immediatly=True)
            ser = self.arduino  # v1.41
            # try:  # v1.41 (entfallen)
            #     self.arduino.flush()  # v1.41 (entfallen)
            # except Exception:                             # noqa: BLE001  # v1.41 (entfallen)
            #     pass  # v1.41 (entfallen)
            done, _err = _call_limited(ser.flush, self.connect_write_timeout)  # v1.41: flush() ohne Ende (Treiber leert den Ausgang nie) haelt das Verbinden nicht auf
            if not done:  # v1.41
                logger.info("Verbinden %s: flush() nach %.1f s nicht beendet, der Treiber nimmt keine Daten an", port, self.connect_write_timeout)  # v1.41
            self.send_to_ARDUINO("#?\r\n")
            self._wait_sent(2.0)
            txt, read_error = "", False
            self._rx_info = (0, False)  # v1.33: (Anzahl empfangener Bytes, unlesbare Zeichen dabei)
            t1 = _const("SerialIF_teststring1", "#?LEDs_AutoProg")
            trials, start = 0, time.time()
            retry_interval, max_tries = connect_values()  # v1.42: Abstand und Höchstzahl der Anfragen '#?' aus Platform_Parameters.csv (100 ms, 20)
            t_query = start  # v1.39
            min_wait = RESET_ANSWER_TIMEOUT if resets_on_open(self._dtr_on_open is not False) else 0.0  # v1.61: so lange mindestens fragen, auch nach max_tries Versuchen
            tail = b""  # v1.61: Ende des vorigen Blocks, eine Bootmeldung kann auf zwei Blöcke verteilt sein
            try:  # v1.17: wird die Verbindung waehrend des Verbindens von aussen getrennt (self.arduino ist dann None), kein Traceback
                # while True:                                   # wie im Original: bis zu 3 neue Anfragen im Sekundentakt  # v1.40 (entfallen)
                while True:                                   # v1.40, v1.42: Anfrage im Abstand retry_interval, höchstens max_tries Versuche (Plattform-Parameter)
                    if self._write_failed_port is ser:  # v1.52: der Sendethread schließt hier nicht selbst (dieser Thread liest gerade)
                        raise OSError("Schreibfehler im Sendethread")  # v1.52
                    if self.arduino.in_waiting > 0:
                        while "\n" in txt:
                            txt = txt.split("\n")[-1]
                        _raw = self.arduino.read(self.arduino.in_waiting)  # v1.33
                        self._rx_info = (self._rx_info[0] + len(_raw), self._rx_info[1] or any(c > 126 or (c < 32 and c not in (9, 10, 13)) for c in _raw))  # v1.33
                        txt += _raw.decode(errors="ignore")  # v1.33
                        if not min_wait and boot_seen(tail + _raw):  # v1.61: das Gerät startet gerade (auch unter Windows, zum Beispiel nach dem Hochladen)
                            min_wait = RESET_ANSWER_TIMEOUT  # v1.61
                        tail = (tail + _raw)[-32:]  # v1.61
                        if b"rst:" in _raw or b"waiting for download" in _raw:  # v1.39: Meldung des Boot-ROM des ESP32 (Grund des Resets, Startmodus)
                            logger.info("Verbinden %s: Reset-Meldung des ESP32 (Boot-ROM, %.2f s nach der ersten Anfrage): %s", port, time.time() - t_query, _raw.decode(errors="replace").strip().replace("\r\n", " | ")[:300])  # v1.39
                        pos = txt.find(t1)
                        if pos != -1:
                            pos2 = txt.find("\r\n", pos)
                            if pos2 != -1:
                                txt = txt[pos + 2:pos2]
                                self.queue.put(txt)
                                self.determine_ARDUINO_Properties_from_Startmessage(txt)
                                break
                    # if time.time() - start >= 1:  # v1.40 (entfallen)
                    if time.time() - start >= retry_interval:  # v1.40, v1.42
                        trials += 1
                        # if trials > 3:  # v1.40 (entfallen)
                        # if trials >= max_tries:  # v1.40, v1.42  # v1.61 (entfallen)
                        if trials >= max_tries and time.time() - t_query >= min_wait:  # v1.61
                            read_error = True
                            break
                        start = time.time()
                        self.arduino.write(b"#?\n")
                    time.sleep(0.01)
            except (AttributeError, OSError) as ex:  # v1.17, v1.41
                if isinstance(ex, OSError):  # v1.41: Schreib- oder Lesefehler (zum Beispiel SerialTimeoutException: Treiber nimmt keine Daten an), nicht nur getrennt
                    logger.info("Verbinden %s: Schreiben oder Lesen fehlgeschlagen (%s: %s), der Anschluss wird geschlossen", port, type(ex).__name__, ex)  # v1.41
                    if getattr(ser, "is_open", False):  # v1.41: noch offen (der Sendethread hat ihn nicht schon geschlossen)
                        done, _err = _call_limited(lambda: self._close_serial(ser, "Schreiben beim Verbinden fehlgeschlagen"), self.connect_write_timeout)  # v1.41
                        if not done:  # v1.41
                            logger.info("Verbinden %s: Schliessen nach %.1f s nicht beendet, der Anschluss wird aufgegeben", port, self.connect_write_timeout)  # v1.41
                else:  # v1.41
                    logger.info("Verbindung zu %s wurde waehrend des Verbindens getrennt", port)
                # logger.info("Verbindung zu %s wurde waehrend des Verbindens getrennt", port)  # v1.41 (entfallen)
                return "dropped", None  # v1.20
            logger.info("Verbinden %s: %s nach %.2f s (%d Wiederholung(en) der Anfrage), Steuerleitungen: %s", port, "keine Startmeldung" if read_error else "Startmeldung erhalten", time.time() - t_query, trials, signal_text(self.arduino))  # v1.39
            self.send_to_ARDUINO("#X\r\n")
            if read_error:
                self._wait_sent(1.0)  # v1.52: '#X' noch senden, vorher schloss der Anschluss, während der Sendethread schrieb
                try:
                    # self.arduino.close()  # v1.38 (entfallen)
                    # self._close_serial(self.arduino)  # v1.38  # v1.39 (entfallen)
                    self._close_serial(self.arduino, "keine Startmeldung")  # v1.39
                except Exception:                         # noqa: BLE001
                    pass
                return "read_error", None  # v1.20
            self.ARDUINO_current_portname = port
            self.ARDUINO_status = "Connected"
            self._set_connect_status(tr('Verbunden mit ') + port + " - EFFECT Mode", "green")  # v1.04
            self._start_reader()
            return "ok", None  # v1.20

    def connect_esp32(self, host, password):
        with self._conn_lock:
            if self._is_connected_to(host, via_ip=True):  # v1.20: schon mit diesem ESP32 verbunden
                logger.info("Verbindung zu %s besteht schon, sie wird wiederverwendet", host)  # v1.20
                return True  # v1.20
            if self.arduino:
                self.disconnect()
            return self.connectIP(host, esp32_password=password)

    def connectIP(self, IPAdresse=None, *, esp32_password=None):
        """Connect to a WLAN Pico or authenticate to an ESP32 device session."""
        if not IPAdresse:
            return False
        with self._conn_lock:  # v1.20: auch direkte Aufrufe (Zeitgeber des Dialogs: jede Sekunde) sind serialisiert und verbinden nicht neu, wenn die Verbindung steht
            if self._is_connected_to(IPAdresse, via_ip=True):  # v1.20
                return True  # v1.20
            return self._connectIP_impl(IPAdresse, esp32_password=esp32_password)  # v1.20

    def _connectIP_impl(self, IPAdresse, *, esp32_password=None):  # v1.20: Rumpf von connectIP
        if esp32_password is None:
            self._set_connect_status(tr('Versuch sich mit dem PICO- IP: ') + IPAdresse + " zu verbinden ...", "red")
        else:
            self._set_connect_status("ESP32-WLAN-Verbindung zu " + IPAdresse + " …", "red")  # v1.04
        t1 = _const("SerialIF_teststring1", "#?LEDs_AutoProg")
        t3 = _const("SerialIF_teststring3", "#?LEDs_AutoProg3")
        try:
            if esp32_password is not None:
                self.arduino = TcpPort(IPAdresse, 2323, timeout=5)
                nonce = self.arduino.read_until(timeout=5).strip()
                if len(nonce) != 32 or any(char not in b"0123456789abcdef" for char in nonce):
                    raise ConnectionError("Keine gültige ESP32-Anmeldeanfrage")
                digest = hmac.digest(esp32_password.encode("utf-8"), nonce, "sha256")
                self.arduino.write(digest.hex().encode("ascii") + b"\n")
                if self.arduino.read_until(timeout=5).strip() != b"OK":
                    raise ConnectionError("ESP32-Anmeldung fehlgeschlagen")
            else:
                try:
                    import telnetlib
                    self.arduino = telnetlib.Telnet(IPAdresse, 23, timeout=5)
                    watch_socket(self.arduino.get_socket())  # v1.48
                    self.arduino.is_open = True
                    self.arduino.portstr = IPAdresse
                except ImportError:
                    self.arduino = TcpPort(IPAdresse, 23, timeout=5)
            self.arduino.write(b"#?\n")
            txt = self.arduino.read_until(b"\n", 5).decode(errors="ignore")
            pos = txt.find(t1)
            pos = pos + 2 if pos != -1 else txt.find(t3)
            pos2 = txt.find("\n", pos) if pos != -1 else -1
            if pos == -1 or pos2 == -1:
                raise ConnectionError("keine gueltige Antwort: " + txt[:60])
            txt = txt[pos:pos2]
            self.ARDUINO_IP = True
            self._evaluated_startmsg = None  # v1.19
            self.queue.put(txt)
            self.determine_ARDUINO_Properties_from_Startmessage(txt)
            self.ARDUINO_current_portname = IPAdresse
            self.ARDUINO_status = "Connected"
            self._set_connect_status(tr('Verbunden mit ') + IPAdresse + " - EFFECT Mode", "green")  # v1.04
            self._start_reader()
            self.send_to_ARDUINO("#X\r\n")
            return True
        except BaseException as e:                        # noqa: BLE001
            logger.info("ConnectIP: Fehler %s", e)
            try:
                if self.arduino:
                    # self.arduino.close()  # v1.38 (entfallen)
                    # self._close_serial(self.arduino)  # v1.38  # v1.39 (entfallen)
                    self._close_serial(self.arduino, "Fehler beim Verbinden per WLAN")  # v1.39
            except Exception:                             # noqa: BLE001
                pass
            return self._fail_connect()

    def disconnect(self):
        with self._conn_lock:
            if self.arduino:
                try:
                    if str(self.getConfigData("LedOffOnDisconnect")).strip().lower() in ("1", "true"):  # v1.13
                        self.led_off()  # v1.13
                    self.send_to_ARDUINO("#X\n")
                    self._wait_sent(3.0)
                    time.sleep(10 * _const("ARDUINO_WAITTIME", 0.02))
                except Exception:                         # noqa: BLE001
                    logger.debug("Fehler beim Trennen", exc_info=True)
                self._stop_reader()
                try:
                    logger.info("close ARDUINO port %s", getattr(self.arduino, "portstr", ""))
                    # self.arduino.close()  # v1.38 (entfallen)
                    # self._close_serial(self.arduino)  # v1.38  # v1.39 (entfallen)
                    self._close_serial(self.arduino, "Trennen")  # v1.39
                except Exception:                         # noqa: BLE001
                    pass
                self.arduino = None
                self.ARDUINO_current_portname = ""
                self.ARDUINO_status = ""
                self.send_active = False
            self.lost_port = ""  # v1.27: Trennen durch den Anwender beendet das Warten auf die automatische Neuverbindung
            self._set_connect_status("Nicht Verbunden", "black")

    def reset_kind(self) -> str:  # v1.47
        """Wie lässt sich das verbundene Gerät zurücksetzen? 'nano' (Nano/Uno: DTR-Puls), 'esp32' (ESP32, LM Pro: RTS-Puls), 'pico' (Befehl oder Bootmodus) oder '' (nicht möglich: nicht verbunden, WLAN, unbekannt).
        Reihenfolge: Typ des Anschlusses laut USB-Kennung (wie _monitor_dtr), Startmeldung der LichtMaschine, Board im Blatt."""  # v1.47
        if not self.is_connection_open() or getattr(self, "ARDUINO_IP", False) or not hasattr(type(self.arduino), "dtr"):  # v1.47
            return ""  # v1.47
        port = str(getattr(self.arduino, "portstr", "") or getattr(self.arduino, "port", "") or "")  # v1.47
        typ = ""  # v1.47
        try:  # v1.47
            # from serial.tools import list_ports  # v1.47  # v1.53 (entfallen)
            # for p in list_ports.comports():  # v1.47  # v1.53 (entfallen)
                # if str(p.device).upper() == port.upper():  # v1.47  # v1.53 (entfallen)
                    # typ = {"Nano/Uno": BOARD_NANO, "ESP32": BOARD_ESP32, "Pico": "PICO"}.get(port_type(p), "")  # v1.47  # v1.53 (entfallen)
                    # if getattr(p, "vid", None) == 0x2E8A:  # v1.47: Raspberry Pi (Pico)  # v1.53 (entfallen)
                        # typ = "PICO"  # v1.47  # v1.53 (entfallen)
                    # break  # v1.47  # v1.53 (entfallen)
            p = HP.find_port(port)  # v1.53
            if p is not None:  # v1.53
                found = HP.classify(p)  # v1.53
                typ = "" if found.identity else found.platform  # v1.53
                if getattr(p, "vid", None) == 0x2E8A:  # v1.53
                    typ = "PICO"  # v1.53
        except Exception:                                      # noqa: BLE001  # v1.47
            logger.debug("Typ des Anschlusses nicht ermittelt", exc_info=True)  # v1.47
        if not typ:  # v1.47
            typ = connected_type_from_startmessage(getattr(self, "ARDUINO_startmessage", ""))  # v1.47
        if not typ:  # v1.47
            try:  # v1.47
                import proggen.M02a_Public as M02a  # v1.47
                typ = board_key(M02a.Get_BoardTyp())  # v1.47
            except Exception:                                  # noqa: BLE001  # v1.47
                typ = ""  # v1.47
        # return {BOARD_NANO: "nano", BOARD_ESP32: "esp32", "ESP32S3": "esp32"}.get(typ, "")  # v1.47  # v1.51 (entfallen)
        return {BOARD_NANO: "nano", BOARD_ESP32: "esp32", "ESP32S3": "esp32", "PICO": "pico"}.get(typ, "")  # v1.51

    def reset_device(self) -> bool:  # v1.47
        """Gerät über die Steuerleitungen zurücksetzen (Nano/Uno: DTR-Puls wie Excel, ESP32: RTS-Puls). Der Anschluss bleibt offen, der Empfang läuft weiter; danach stehen DTR und RTS
        wieder aus wie nach dem Öffnen. Pico: siehe _reset_pico. Rückgabe True, wenn der Reset ausgelöst wurde; False bei WLAN, ohne Verbindung oder bei einem Fehler."""  # v1.47
        with self._conn_lock:  # v1.47
            if self.cfg_lines is not None:  # v1.65: die Konfiguration wird gerade übertragen; ein Reset würde sie abbrechen (für alle Geräte, nicht nur Pico)
                logger.info("Reset abgelehnt: die Konfiguration wird gerade übertragen")  # v1.65
                return False  # v1.65
            kind = self.reset_kind()  # v1.47
            if not kind:  # v1.47
                return False  # v1.47
            if kind == "pico":  # v1.51
                return self._reset_pico()  # v1.51
            ser = self.arduino  # v1.47
            try:  # v1.47
                self.clear_tx_queue()  # v1.47: Nachrichten vor dem Reset gehören nicht mehr an das neu gestartete Gerät
                with PORT_ACCESS_LOCK:  # v1.47
                    logger.info("Reset %s (%s): Steuerleitungen vorher: %s", getattr(ser, "portstr", ""), kind, signal_text(ser))  # v1.47
                    (pulse_esp32_reset if kind == "esp32" else pulse_nano_reset)(ser)  # v1.47
                    lines_off(ser)  # v1.47: Nano-Puls lässt RTS an; beim ESP32 darf RTS nicht an bleiben (Reset gehalten, Issue 129)
                    logger.info("Reset %s: Puls gesendet, Steuerleitungen: %s", getattr(ser, "portstr", ""), signal_text(ser))  # v1.47
                return True  # v1.47
            except Exception:                                  # noqa: BLE001  # v1.47
                logger.warning("Reset über DTR/RTS fehlgeschlagen", exc_info=True)  # v1.47
                return False  # v1.47

    pico_reset_wait = 1.5  # v1.51: so lange (Sekunden) wird auf die Antwort auf ~MLLRESET gewartet

    def _reset_pico(self) -> bool:  # v1.51
        """Neustart des Pico, Aufruf unter _conn_lock. Zuerst der Befehl ~MLLRESET. Kennt ihn die Firmware nicht, startet der Pico über den Bootmodus neu (headless_pico_reset, der Flash
        bleibt unverändert). Der USB-Anschluss verschwindet dabei: die Verbindung wird geschlossen und danach selbsttätig neu aufgebaut."""
        ser = self.arduino  # v1.67: die Prüfung 'Konfiguration wird übertragen' steht in reset_device
        port = str(getattr(self, "ARDUINO_current_portname", "") or getattr(ser, "portstr", "") or getattr(ser, "port", "") or "")
        monitor = bool(getattr(self, "monitor_connected", False))
        self.clear_tx_queue()
        by_command = self._pico_reset_command()
        logger.info("Reset %s (Pico): %s", port, "~MLLRESET bestätigt" if by_command else "~MLLRESET nicht bestätigt, Neustart über den Bootmodus")
        self.close_arduino_connection_after_write_error(expected_port=ser)
        self.lost_port = port
        self._set_connect_status(tr("Pico startet neu"), "black")
        try:
            if not by_command:
                from headless.headless_pico_reset import reset_over_drive
                with PORT_ACCESS_LOCK:
                    reset_over_drive(port)
            return True
        except Exception as ex:                                # noqa: BLE001
            logger.warning("Reset des Pico fehlgeschlagen", exc_info=True)
            self.queue.put("*** " + tr(str(ex)) + "\r\n")
            self._set_connect_status("Verbindung verloren", "red")
            return False
        finally:
            self._start_reconnect_watch(port, monitor)

    def _pico_reset_command(self) -> bool:  # v1.51
        """Sendet ~MLLRESET und wartet auf '~MLLRESET OK'. False bei einer Fehlermeldung oder ohne Antwort."""
        seq = self.queue.lines_since(0)[0]
        self.send_to_ARDUINO("~MLLRESET\n", repeat=1)
        deadline = time.monotonic() + self.pico_reset_wait
        while time.monotonic() < deadline:
            for _t, text in self.queue.lines_since(seq)[1]:
                if "~MLLRESET OK" in text:
                    return True
                if "~MLLERR" in text:
                    return False
            time.sleep(0.02)
        return False

    def close_arduino_connection_after_write_error(self, expected_port=None, lock_timeout=1.0):
        """Schliesst die Verbindung nach einem Schreibfehler (Sendethread) oder fuer eine Abfrage (expected_port). Unter _conn_lock, damit nicht zugleich verbunden oder getrennt wird;
        kommt die Sperre nicht binnen lock_timeout (0 = nicht warten), wird wie bisher ohne sie geschlossen (kein Stillstand: der Sendethread wird von disconnect abgewartet)."""  # v1.20
        got = self._conn_lock.acquire(timeout=lock_timeout) if lock_timeout and lock_timeout > 0 else self._conn_lock.acquire(blocking=False)  # v1.20
        try:  # v1.20
            if expected_port is not None and self.arduino is not expected_port:
                return
            if not got and lock_timeout and self.connecting:  # v1.52: der Verbindungsaufbau liest gerade in seinem Thread: er bricht selbst ab und schließt (_write_failed_port)
                return  # v1.52
            self._stop_reader()
            try:
                if self.arduino:
                    # self.arduino.close()  # v1.38 (entfallen)
                    # self._close_serial(self.arduino)  # v1.38  # v1.39 (entfallen)
                    self._close_serial(self.arduino, "Fehler beim Lesen oder Schreiben, oder Abfrage der Geräteauswahl")  # v1.39
            except Exception:                             # noqa: BLE001
                pass
            self.arduino = None
            self.ARDUINO_current_portname = ""
            self.ARDUINO_status = ""
            self.send_active = False
            self._set_connect_status("Nicht Verbunden", "black")
        finally:  # v1.20
            if got:  # v1.20
                self._conn_lock.release()  # v1.20

    def connect_silent(self, port=None, wlan=None, dtr=None, esp32=None, verify=None, chip_check=False):  # v1.20  # v1.44: chip_check
        """Verbinden ohne Dialoge (Autoconnect beim Start, nach dem Hochladen, Blattwechsel). quiet und dtr_override gelten nur fuer diesen Aufruf und werden unter _conn_lock gesetzt
        und zurueckgenommen (vorher setzte der Aufrufer sie ungeschuetzt: zwei gleichzeitige Aufrufe stoerten sich). Eine schon offene Verbindung bleibt unberuehrt (Rueckgabe True,
        kein Trennen, kein erneutes Oeffnen); zum Wechseln erst disconnect() unter derselben Sperre aufrufen. verify: Funktion ohne Argument; liefert sie False, wird wieder getrennt."""
        with self._conn_lock:  # v1.20
            if self.is_connection_open():  # v1.20
                return True  # v1.20
            # self.quiet, self.dtr_override = True, dtr  # v1.20  # v1.44 (entfallen)
            try:  # v1.46: serportname vor dem Verbinden merken: besteht die Pruefung (verify) nicht, gilt wieder der bisherige Wert
                previous_port = self.getConfigData("serportname")  # v1.46
            except Exception:                                  # noqa: BLE001  # v1.46
                previous_port = None  # v1.46
            self.quiet, self.dtr_override, self.chip_check = True, dtr, bool(chip_check)  # v1.44
            try:  # v1.20
                if esp32:  # v1.20
                    self.connect_esp32(esp32[0], esp32[1])  # v1.20
                else:  # v1.20
                    self.connect(port=port, wlan=wlan)  # v1.20
                ok = bool(self.is_connection_open())  # v1.20
                if ok and verify is not None and not verify():  # v1.20
                    self.disconnect()  # v1.20
                    if previous_port is not None:  # v1.46: die Verbindung wurde wieder getrennt: serportname nicht auf dem abgelehnten Geraet stehen lassen
                        self.setConfigData("serportname", previous_port)  # v1.46
                    return False  # v1.20
                return ok  # v1.20
            finally:  # v1.20
                # self.quiet, self.dtr_override = False, None  # v1.20  # v1.44 (entfallen)
                self.quiet, self.dtr_override, self.chip_check = False, None, False  # v1.44
