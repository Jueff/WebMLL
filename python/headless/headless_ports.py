# Datei-Version: 1.01 (2026-12-26) - headless_ports.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_ports.py
# Path:           headless/headless_ports.py
# Version:        1.01
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-26  Testwerkzeug: die Liste kommt aus serial_transport.list_com_ports (mit den com0com-Anschlüssen der Fakes); Plattform eines Fake ohne USB-Kennung nach seiner Art. Zeilen mit '# v1.01'
#   1.00  2026-12-26  Neu (Issue 328): gemeinsame Liste der seriellen Anschlüsse und gemeinsame Einordnung eines Anschlusses. Ersetzt die einzelnen Aufrufe von
#                     serial.tools.list_ports.comports() und die mehrfachen Umrechnungen des Gerätetyps
# ----------------------------------------------------------------------------------------------
"""Serielle Anschlüsse: eine Liste und eine Einordnung für das ganze Programm.

  list_ports()            alle Anschlüsse (pyserial ListPortInfo), ohne Links und ohne leere Linux-Schnittstellen /dev/ttyS…; bei einem Fehler eine leere Liste
  find_port(device)       Eintrag zu einem Anschluss (Groß- und Kleinschreibung egal) oder None
  is_present(device)      gibt es den Anschluss am Rechner?
  other_device(device)    type eines anderen MobaLedLib-Geräts laut ~MLLINFO (zum Beispiel PICOSERVO), sonst ''
  classify(port)          PortClass: platform, identity, chip und die Namen, die das Programm dafür benutzt (type_name, label, group)

Die Regeln für die Plattform stehen in csv/Lichtmaschinen_prop.json (headless_usb_detect). Hier wird kein Anschluss geöffnet.
Die Liste kommt aus serial_transport.list_com_ports (pyserial, im Testbetrieb dazu die com0com-Anschlüsse der Fakes).
Tests ersetzen comports in serial.tools.list_ports oder list_ports in diesem Modul."""
import functools
import logging
import os
import re
import sys

import serial_transport as ST  # v1.01
from headless import headless_usb_detect as UD

logger = logging.getLogger(__name__)

# Namen der Plattformen im Programm. Der Name für Tabelle und Hochladen (Nano, ESP32, Pico) steht in headless_usb_detect.LEGACY_TYPES
LABELS = {"AM328": "Nano/Uno", "ESP32": "ESP32", "PICO": "Pico"}              # Anzeige im Serial Monitor
GROUPS = {"AM328": "Classic", "ESP32": "Pro", "PICO": "Pico"}                 # Gruppe in der Geräteauswahl
OTHER_TYPE = "Servo"                                                          # Typ und Gruppe jedes anderen MobaLedLib-Geräts (Name historisch)
UNNAMED_OTHER = "PICOSERVO"                                                   # Gerät steht nur in SERVO_PORTS, der type ist nicht bekannt

_state = {"failed": False}                                                    # letzter Aufruf fehlgeschlagen: die Warnung kommt nur einmal, nicht bei jedem Zeitgeber


def is_empty_tty(port) -> bool:
    """Platzhalter unter Linux (/dev/ttyS0 bis /dev/ttyS31), hinter dem keine Schnittstelle steckt"""
    return (os.name != "nt" and re.match(r"^/dev/ttyS\d+$", str(getattr(port, "device", "") or "")) is not None
            and str(getattr(port, "hwid", "") or "").strip().lower() in ("n/a", ""))


def list_ports(skip_empty_ttys=True) -> list:
    """Alle seriellen Anschlüsse in der Reihenfolge von pyserial, immer frisch gelesen; bei einem Fehler eine leere Liste"""
    try:
        # from serial.tools import list_ports as _lp  # v1.01 (entfallen)
        # ports = list(_lp.comports(include_links=False))  # v1.01 (entfallen)
        ports = ST.list_com_ports()  # v1.01
    except Exception:                                      # noqa: BLE001
        logger.log(logging.DEBUG if _state["failed"] else logging.WARNING, "Liste der seriellen Anschlüsse nicht lesbar", exc_info=True)
        _state["failed"] = True
        return []
    _state["failed"] = False
    return [p for p in ports if not is_empty_tty(p)] if skip_empty_ttys else ports


def _key(device) -> str:
    return str(device or "").strip().upper()


def find_port(device):
    """Eintrag zu einem Anschluss (COM3, /dev/ttyUSB0) oder None. Sucht in allen Anschlüssen: ein ausdrücklich genannter /dev/ttyS… wird gefunden."""
    key = _key(device)
    if not key:
        return None
    return next((p for p in list_ports(skip_empty_ttys=False) if _key(p.device) == key), None)


def is_present(device) -> bool:
    return find_port(device) is not None


def other_device(device) -> str:
    """type eines anderen MobaLedLib-Geräts (keine LichtMaschine), das eine Abfrage mit ~MLLINFO an diesem Anschluss gefunden hat; sonst ''.
    Merker: M07_COM_Port_New.OTHER_TYPES (Anschluss -> type) und M07_COM_Port.SERVO_PORTS (Anschluss -> Version)."""
    key = _key(device)
    if not key:
        return ""
    types = getattr(sys.modules.get("proggen.M07_COM_Port_New"), "OTHER_TYPES", None) or {}
    for dev, typ in list(types.items()):
        if _key(dev) == key and str(typ or "").strip():
            return str(typ).strip()
    servo = getattr(sys.modules.get("proggen.M07_COM_Port"), "SERVO_PORTS", None) or {}
    return UNNAMED_OTHER if any(_key(dev) == key for dev in list(servo)) else ""


def _fake_platform(port) -> str:  # v1.01
    """Plattform eines Fake ohne USB-Kennung (--usbid none) nach seiner Art; '' bei echten Anschlüssen und bei Fakes mit USB-Kennung (dort gelten die Regeln)"""
    if getattr(port, "vid", None) is not None or not ST.ist_testfake(port):
        return ""
    typ = ST.testfake_typ(port.device)
    return next((p for p, name in UD.LEGACY_TYPES.items() if typ and name == typ), "") or ("PICO" if "PICO" in UD.platforms_for_port(port) else "")


class PortClass:
    """Einordnung eines Anschlusses.
    platform: AM328, ESP32, PICO oder '' (nur nach den USB-Daten); identity: type eines anderen Geräts laut ~MLLINFO oder ''."""

    def __init__(self, port, weak=False):
        self.port = port
        self.platform = _fake_platform(port) or UD.platform_for_port(port, weak=weak)  # v1.01
        self.identity = other_device(getattr(port, "device", ""))

    @functools.cached_property
    def chip(self) -> str:
        """Chip der LichtMaschine Pro (ESP32, ESP32S3, ESP32S3_USB) mit der esptool-Prüfung, sonst ''. Erst beim Zugriff ermittelt (liest die Datei der Regeln)."""
        return UD.apply_verified(self.port.device, UD.chip_for_port(self.port))

    @property
    def type_name(self) -> str:
        """Nano, ESP32, Pico, Servo (anderes Gerät) oder ''"""
        return OTHER_TYPE if self.identity else UD.legacy_type(self.platform)

    @property
    def label(self) -> str:
        """Nano/Uno, ESP32, Pico, der type des anderen Geräts oder ''"""
        return self.identity or LABELS.get(self.platform, "")

    @property
    def group(self) -> str:
        """Classic, Pro, Pico, Servo (anderes Gerät) oder unbekannt"""
        return OTHER_TYPE if self.identity else GROUPS.get(self.platform, "unbekannt")


def classify(port, weak=False) -> PortClass:
    """Einordnung eines Eintrags aus list_ports(). weak=True: ohne normalen Treffer zählen auch die schwachen Regeln."""
    return PortClass(port, weak=weak)
