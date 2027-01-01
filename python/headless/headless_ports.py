# Datei-Version: 1.06 (2027-01-01) - headless_ports.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_ports.py
# Path:           headless/headless_ports.py
# Version:        1.06
# Last Update:    2027-01-01
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.06  2027-01-01  Windows-Fehler 31 an einem CH340: Hinweis auf den zu neuen Treiber (driver_hint). open_failure_text: Meldung zu einem Fehler beim Öffnen für das Hochladen. Zeilen mit '# v1.06'
#   1.05  2026-12-29  Issue 500: device_error_text (Meldung, wenn das Gerät am Anschluss unter Windows einen Fehler meldet). Zeilen mit '# v1.05'
#   1.04  2026-12-29  Issue 330: rights_text (Meldung bei fehlendem Recht auf den Anschluss, mit dem passenden Befehl). Zeilen mit '# v1.04'
#   1.03  2026-12-28  Issue 65, Schritt 1: laufende Uploads meldet headless_process.busy(). Zeilen mit '# v1.03'
#   1.02  2026-12-28  Pull Request 407 (Testwerkzeug Fake-Geräte): die Liste kommt aus serial_transport.list_com_ports (mit den com0com-Anschlüssen der Fakes); Plattform eines Fake ohne USB-Kennung nach seiner Art. Zeilen mit '# v1.02'
#   1.01  2026-12-27  Issue 334: Nach jedem gelungenen Lesen der Liste wird Gemerktes zu abgezogenen oder getauschten Geräten vergessen (nicht während eines Uploads); recheck() für die Meldungen beim An- und Abstecken (headless_port_events) und das Ende eines Vorgangs. Zeilen mit '# v1.01'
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

import serial_transport as ST  # v1.02
from headless import headless_process  # v1.03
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
        # from serial.tools import list_ports as _lp  # v1.02 (entfallen)
        # ports = list(_lp.comports(include_links=False))  # v1.02 (entfallen)
        ports = ST.list_com_ports()  # v1.02
    except Exception:                                      # noqa: BLE001
        logger.log(logging.DEBUG if _state["failed"] else logging.WARNING, "Liste der seriellen Anschlüsse nicht lesbar", exc_info=True)
        _state["failed"] = True
        return []
    _state["failed"] = False
    _forget_stale(ports)  # v1.01
    return [p for p in ports if not is_empty_tty(p)] if skip_empty_ttys else ports


def _key(device) -> str:
    return str(device or "").strip().upper()


def _transfer_running() -> bool:  # v1.01
    """Läuft ein Hochladen? Dabei melden sich manche Geräte kurz ab. Die offene Geräteauswahl läuft zwar als Befehl, lädt aber nichts hoch: dort wird umgesteckt."""  # v1.01
    # ota = sys.modules.get("headless.headless_esp32_ota")  # v1.01  # v1.03 (entfallen)
    # proc = getattr(ota, "_current", {}).get("proc")  # v1.01  # v1.03 (entfallen)
    # if proc is not None and proc.poll() is None:  # v1.01: Build oder Flashen  # v1.03 (entfallen)
    if headless_process.busy():  # v1.03: Build oder Flashen
        return True  # v1.01
    if getattr(sys.modules.get("proggen.M07_COM_Port_New"), "Device_Dialog_Open", False):  # v1.01
        return False  # v1.01
    jobs = getattr(sys.modules.get("_web.web_shared_jobs"), "SHARED_JOBS", {})  # v1.01
    return any(jobs.values())  # v1.01


def _forget_stale(ports):  # v1.01
    """ports: die gerade gelesene, vollständige Liste"""  # v1.01
    try:  # v1.01
        if _transfer_running():  # v1.01
            return  # v1.01
        present = {_key(p.device): UD.usb_signature(p) for p in ports}  # v1.01
        UD.forget_stale(present)  # v1.01
        protocol = sys.modules.get("proggen.M07_COM_Port_New")  # v1.01
        if protocol is not None:  # v1.01
            protocol.Forget_Stale_Confirmed(present)  # v1.01
    except Exception:                                      # noqa: BLE001  # v1.01
        logger.debug("Gemerkte Geräte nicht aufgeräumt", exc_info=True)  # v1.01


def recheck():  # v1.01
    """Anschlussliste lesen, wenn etwas zu einem Anschluss gemerkt ist. Anlass: ein Gerät wurde an- oder abgesteckt (headless_port_events) oder ein Vorgang
    ist zu Ende (während dessen wird nichts vergessen, die Meldung eines Tauschs wäre sonst verloren)."""  # v1.01
    protocol = sys.modules.get("proggen.M07_COM_Port_New")  # v1.01
    if UD.VERIFIED or UD.CHIP_CHECKED or getattr(protocol, "_FOREIGN_CONFIRMED", None):  # v1.01
        list_ports()  # v1.01


def find_port(device):
    """Eintrag zu einem Anschluss (COM3, /dev/ttyUSB0) oder None. Sucht in allen Anschlüssen: ein ausdrücklich genannter /dev/ttyS… wird gefunden."""
    key = _key(device)
    if not key:
        return None
    return next((p for p in list_ports(skip_empty_ttys=False) if _key(p.device) == key), None)


def is_present(device) -> bool:
    return find_port(device) is not None


def rights_text(device) -> str:  # v1.04
    """Meldung, wenn dem Benutzer unter Linux oder macOS das Recht auf den Anschluss fehlt"""
    from _web.web_i18n import tr
    text = tr("Keine Berechtigung für den Anschluss {port}.", port=device)
    group = ST.port_group(device)
    if sys.platform.startswith("linux") and group:
        text += "\n" + tr("Der Benutzer muss in der Gruppe „{gruppe}“ sein. Bitte im Terminal eingeben:", gruppe=group) + "\nsudo usermod -aG " + group + " $USER\n" + tr("Danach einmal ab- und wieder anmelden.")
    return text


CH340_USB_IDS = ("1A86:7523", "1A86:7522", "1A86:5523")  # v1.06: CH340 und CH341, gemeinsamer Windows-Treiber CH341SER (CH9102 und CH343 haben einen anderen)
WINDOWS_NOT_FUNCTIONING = 31  # v1.06: "Ein an das System angeschlossenes Gerät funktioniert nicht"


def driver_hint(device, number, usb=None) -> str:  # v1.06
    """Hinweis auf den CH340-Treiber, sonst ''. Ab Treiber 3.8 lassen sich Anschlüsse mit manchen Nachbauten des CH340 oft nicht öffnen (Windows-Fehler 31), 3.7 geht.
    usb: USB-Kennung wie "1A86:7523", wenn der Aufrufer sie schon hat; sonst wird die Anschlussliste gelesen."""
    if number != WINDOWS_NOT_FUNCTIONING:
        return ""
    if usb is None:
        port = find_port(device)
        vid, pid = getattr(port, "vid", None), getattr(port, "pid", None)
        usb = "%04X:%04X" % (vid, pid) if vid is not None and pid is not None else ""
    if usb not in CH340_USB_IDS:
        return ""
    from _web.web_i18n import tr
    return tr("Wahrscheinlich ist der Windows-Treiber für den USB-Chip CH340 zu neu: Ab Version 3.8 funktionieren manche Nachbauten damit nicht. Abhilfe: Im Geräte-Manager unter „Anschlüsse (COM & LPT)“ den „USB-SERIAL CH340“ doppelt anklicken und im Reiter „Treiber“ die Version ansehen. Ab 3.8 „Vorheriger Treiber“ wählen. Ist der Knopf grau, den CH340-Treiber 3.7 installieren.")


# def device_error_text(device, number) -> str:  # v1.05  # v1.06 (entfallen)
def device_error_text(device, number, usb=None) -> str:  # v1.06
    """Meldung, wenn sich der Anschluss unter Windows wegen eines Fehlers am Gerät nicht öffnen lässt; number: Windows-Fehlernummer, usb: siehe driver_hint"""  # v1.06
    from _web.web_i18n import tr
    # return tr("Das Gerät an {port} reagiert nicht richtig (Windows-Fehler {nr}). Bitte abstecken und wieder anstecken. Hilft das nicht, Kabel, USB-Hub und Gerät prüfen.", port=device, nr=number)  # v1.06 (entfallen)
    text = tr("Das Gerät an {port} reagiert nicht richtig (Windows-Fehler {nr}). Bitte abstecken und wieder anstecken. Hilft das nicht, Kabel, USB-Hub und Gerät prüfen.", port=device, nr=number)  # v1.06
    hint = driver_hint(device, number, usb)  # v1.06
    return text + "\n\n" + hint if hint else text  # v1.06


def open_failure_text(device, error) -> str:  # v1.06
    """Meldung zu einem gemerkten Fehler beim Öffnen: Gerät oder Treiber meldet einen Fehler, oder das Recht fehlt. Sonst '' (belegt, kein Fehler gemerkt): dann gilt die Meldung des Aufrufers"""
    if error is None:
        return ""
    kind = ST.open_error_kind(error, device)
    if kind == "device":
        return device_error_text(device, ST.windows_error_number(error))
    return rights_text(device) if kind == "rights" else ""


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


def _fake_platform(port) -> str:  # v1.02
    """Plattform eines Fake ohne USB-Kennung (--usbid none) nach seiner Art; '' bei echten Anschlüssen und bei Fakes mit USB-Kennung (dort gelten die Regeln)"""
    if getattr(port, "vid", None) is not None or not ST.ist_testfake(port):
        return ""
    return ST.testfake_plattform(port.device)


class PortClass:
    """Einordnung eines Anschlusses.
    platform: AM328, ESP32, PICO oder '' (nur nach den USB-Daten); identity: type eines anderen Geräts laut ~MLLINFO oder ''."""

    def __init__(self, port, weak=False):
        self.port = port
        self.platform = _fake_platform(port) or UD.platform_for_port(port, weak=weak)  # v1.02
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
