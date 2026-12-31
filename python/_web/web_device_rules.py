# Datei-Version: 1.04 (2026-12-29) - web_device_rules.py
# ----------------------------------------------------------------------------------------------
# Name:           web_device_rules.py
# Path:           _web/web_device_rules.py
# Version:        1.04
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-28  identity darf mehrere Namen enthalten, durch Leerzeichen getrennt (build_spec). Zeilen mit '# v1.04'
#   1.03  2026-12-27  Auch ein sicher erkannter ESP32 bestimmt für diesen Programmlauf die Plattform des Anschlusses (port['detected']) (Zeilen mit '# v1.03')
#   1.02  2026-12-26  Issue 290: Ein USB-Chip, den es auf Nano- und auf ESP32-Platinen gibt (port['possible']), ist ohne Antwort der Firmware bei beiden wählbar (unsure). Die Antwort der Firmware entscheidet. Zeilen mit '# v1.02'
#   1.01  2026-12-24  Version 6.65 (Issue 241, Schritt C): Verweis auf forms/select_com_port.py
#   1.00  2026-12-21  Neu: die eine generische Regel der Geräteauswahl (SelectSpec, evaluate_port). Sie entscheidet je Anschluss, in welche Gruppe er gehört, ob er sichtbar und wählbar ist
#                     und ob eine Sicherheitsabfrage oder die Abfrage des Gerätetyps folgt. Gesteuert wird sie nur über die Argumente (key, allowIdentityChange, allowDeviceKeyChange, storedPort).
# ----------------------------------------------------------------------------------------------
"""Regeln der Geräteauswahl (forms/select_com_port.py) ohne Oberfläche, damit sie sich einzeln prüfen lassen.

Gesucht wird ein Gerät mit dem Schlüssel key (csv/Lichtmaschinen_prop.json, devices). Je Anschluss gilt:

  eigene Gruppe   CPU-Typ (detectionRules) und Hardware passen, die Identität (Antwort auf ~MLLINFO) stimmt oder ist nicht ermittelbar
  Andere Geräte   dieselbe Hardware, aber eine andere Identität: wählbar nur mit allowIdentityChange, mit Sicherheitsabfrage
  andere Hardware nur mit 'Unbekannte Ports anzeigen', in der Gruppe ihrer Hardware (Classic, Pro, Pico, Servo): wählbar nur mit allowDeviceKeyChange (nur LichtMaschinen),
                  dann wird gefragt, welches Gerät dieser Hardware es sein soll
  unbekannt       keine Regel erkennt den Anschluss: nur mit 'Unbekannte Ports anzeigen', es wird keine Verbindung zur Abfrage aufgebaut
  unsicher        (v1.02) der USB-Chip passt zu mehreren Plattformen (CH340, FTDI: Nano oder ESP32) und die Firmware hat nicht geantwortet: wählbar in der eigenen Gruppe, aber unsure:
                  die Auswahl wählt ihn nie von selbst
  gespeichert     der gespeicherte Anschluss (storedPort) ist von der Regelprüfung ausgenommen; ein unbekannter gespeicherter Anschluss gilt als gültiges Board
"""
from __future__ import annotations

from dataclasses import dataclass, field

LICHTMASCHINE = "LICHTMASCHINE"
HW_SETS = {"AM328": frozenset({"am328", "uno"}), "ESP32": frozenset({"esp32"}), "PICO": frozenset({"pico"})}  # Hardware -> Regel-Sets (detectionRules)
HW_GROUP = {"AM328": "Classic", "ESP32": "Pro", "PICO": "Pico"}  # Hardware -> Gruppe der LichtMaschinen in der Liste
GROUP_HW = {"Classic": "AM328", "Uno": "AM328", "Pro": "ESP32", "Pico": "PICO"}
OTHER_GROUP = "Servo"  # Gruppe 'Andere MobaLedLib Geräte'
UNKNOWN_GROUP = "unbekannt"


@dataclass
class SelectSpec:
    """Argumente der Geräteauswahl"""
    key: str = ""                          # gesuchtes Gerät (devices.key)
    hardware: str = "AM328"                # AM328, ESP32 oder PICO (devices.platform)
    group: str = "Classic"                 # Gruppe der Geräte, die zum key passen (Classic, Pro, Pico oder der key eines anderen Geräts, zum Beispiel ZZA)
    identities: frozenset = field(default_factory=lambda: frozenset({LICHTMASCHINE}))  # erlaubte Identitäten (groß); leer: jede
    sets: frozenset = frozenset()          # Regel-Sets des gesuchten Geräts (devices.detect); leer: alle der Hardware
    allow_identity_change: bool = True     # Gerät derselben Hardware mit anderer Identität wählbar (mit Warnung)
    allow_key_change: bool = False         # Gerät anderer Hardware wählbar (fragt nach dem Gerät); nur bei LichtMaschinen
    confirm_identity_change: bool = True   # bei einem Identitätswechsel warnen
    stored_port: str = ""                  # gespeicherter Anschluss
    is_lichtmaschine: bool = True
    text: str = ""                         # Text neben der Liste (leer: keiner)
    name: str = ""                         # Name des gesuchten Geraets (devices.name) fuer die Sicherheitsabfrage

    def rule_sets(self):
        return frozenset(self.sets) or HW_SETS.get(self.hardware, frozenset())


def build_spec(key, devices, stored_port="", allow_identity_change=True, allow_key_change=False, confirm_identity_change=True, sets=None, extra_identities=(), text=""):
    """SelectSpec zu einem Schlüssel aus devices (web_startpage.load_devices). Unbekannter key: LichtMaschine mit der Hardware, die der key als Gruppe nennt (Classic, Pro, Pico)."""
    dev = next((d for d in devices if d["key"] == key), None)
    if dev is None:
        hw = GROUP_HW.get(key, "AM328")
        return SelectSpec(key=key, hardware=hw, group=HW_GROUP.get(hw, "Classic"), sets=frozenset(sets or ()), allow_identity_change=allow_identity_change,
                          allow_key_change=allow_key_change, confirm_identity_change=confirm_identity_change, stored_port=stored_port, text=text, name=str(key))
    hw = (dev.get("platform") or "AM328").upper()
    lm = dev.get("type", "lichtmaschine") == "lichtmaschine"
    ident = set(str(dev.get("identity") or key).upper().split()) | {str(x).upper() for x in extra_identities if x}  # v1.04
    return SelectSpec(key=key, hardware=hw, group=HW_GROUP.get(hw, "Classic") if lm else key, identities=frozenset(ident), sets=frozenset(sets or ()),
                      allow_identity_change=allow_identity_change, allow_key_change=allow_key_change and lm, confirm_identity_change=confirm_identity_change,
                      stored_port=stored_port, is_lichtmaschine=lm, text=text, name=str(dev.get("name") or key))


def port_identity(info, usb_group=""):
    """Namen (groß), mit denen sich das Gerät gemeldet hat: type und platform aus ~MLLINFO; eine LichtMaschine meldet type LICHTMASCHINE. Leer: nicht ermittelt."""
    if info is None:
        return {"OTHER"} if usb_group == OTHER_GROUP else set()
    typ = str(info.get("type") or "").upper()
    names = {typ, str(info.get("platform") or "").upper()} - {""}
    if not typ and info.get("kind") not in ("servo", "other", "own"):
        names.add(LICHTMASCHINE)  # Nano (#?) und ESP32/Pico mit Konfiguration ohne type sind LichtMaschinen
    return names


def port_hardware(port, hardware_of=None):
    """Hardware des Anschlusses: laut Antwort (hardware_of(type, platform)), sonst laut Regel-Set (detectionRules), sonst laut USB-Gruppe; leer, wenn nichts bekannt ist"""
    info = port.get("info")
    if info is not None:
        if info.get("kind") == "nano":
            return "AM328"
        if hardware_of is not None:
            hw = str(hardware_of(info.get("type"), info.get("platform")) or "").upper()
            if hw in HW_SETS:
                return hw
    sets = {str(s).lower() for s in port.get("sets", ())}
    for hw, hw_sets in HW_SETS.items():
        if sets & hw_sets:
            return hw
    return GROUP_HW.get(port.get("usb_group", ""), "")


def evaluate_port(spec, port, show_unknown, hardware_of=None):
    """Entscheidung für einen Anschluss. port: {"dev", "usb_group", "sets" (Regel-Sets, klein), "info" (Antwort auf ~MLLINFO oder None),
    "possible" (v1.02: mögliche Plattformen laut USB-Chip, headless_usb_detect.possible_platforms)}.
    Ergebnis: {"visible", "typ" (Gruppe), "sel" (wählbar), "confirm" (Sicherheitsabfrage bei OK), "rekey" (OK fragt nach dem Gerät), "hardware", "reason",
    "unsure" (v1.02: nur möglich, nicht bestätigt)}"""
    dev = str(port.get("dev", ""))
    stored = bool(spec.stored_port) and dev == spec.stored_port
    hw = port_hardware(port, hardware_of)
    possible = {str(p).upper() for p in port.get("possible", ())}  # v1.02
    if port.get("info") is None and port.get("detected"):  # v1.03: am Gerät erkannt (Bootloader, Chip-Abfrage), geht vor den USB-Regeln
        hw = str(port["detected"]).upper()  # v1.03
    maybe = port.get("info") is None and hw != spec.hardware and spec.hardware in possible  # v1.02: ohne Antwort der Firmware gilt die gesuchte Hardware, wenn der USB-Chip sie zulässt
    if maybe:  # v1.02
        hw = spec.hardware  # v1.02
    names = port_identity(port.get("info"), port.get("usb_group", ""))
    ident_ok = (not spec.identities) or bool(names & spec.identities) or not names  # stimmt oder ist nicht ermittelbar
    res = {"visible": True, "typ": spec.group, "sel": True, "confirm": False, "rekey": False, "hardware": hw, "reason": "own", "unsure": maybe and len(possible) > 1}  # v1.02
    if stored and not hw:
        hw = spec.hardware  # c.): ein unbekannter gespeicherter Anschluss gilt als gültiges Board
        res["hardware"] = hw
    if hw and hw != spec.hardware:  # andere Hardware
        lm = (not names) or (LICHTMASCHINE in names)
        res.update(typ=HW_GROUP.get(hw, UNKNOWN_GROUP) if lm else OTHER_GROUP, reason="hardware")
        res["visible"] = bool(show_unknown or stored)
        res["rekey"] = res["sel"] = bool(spec.allow_key_change and spec.is_lichtmaschine and lm)
        return res
    if not hw:  # keine Regel erkennt den Anschluss
        res.update(typ=UNKNOWN_GROUP, reason="unknown", visible=bool(show_unknown))
        return res
    if not ident_ok:  # dieselbe Hardware, andere Identität
        res.update(typ=OTHER_GROUP, reason="identity", sel=bool(spec.allow_identity_change))
        res["confirm"] = bool(spec.allow_identity_change and spec.confirm_identity_change)
        return res
    sets = {str(s).lower() for s in port.get("sets", ())}  # v1.02
    own_sets = not sets or bool(sets & HW_SETS.get(hw, frozenset()))  # v1.02: sonst steht die Hardware aus der Antwort der Firmware oder aus possible fest, nicht aus den Regel-Sets
    if not stored and own_sets and not (sets & spec.rule_sets()):  # dieselbe Hardware, aber nicht der CPU-Typ des Geräts (zum Beispiel Nano beim Uno)  # v1.02
        res.update(typ=UNKNOWN_GROUP, reason="cpu", visible=bool(show_unknown))
    return res
