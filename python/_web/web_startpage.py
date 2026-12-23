# Datei-Version: 1.22 (2026-12-22) - web_startpage.py
# ----------------------------------------------------------------------------------------------
# Name:           web_startpage.py
# Path:           _web/web_startpage.py
# Version:        1.22
# Last Update:    2026-12-22
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.22  2026-12-21  Die Erkennung der LichtMaschinen haengt an der Plattform (csv/Lichtmaschinen_prop.json 1.18): devices.detect entfaellt, load_platforms liefert group (Uno gehoert zur Gruppe AM328), neu group_map und platform_group. protocols_for_platform und machine_for_port_type rechnen mit der Gruppe der Plattform. Zeilen mit '# v1.22'
#   1.21  2026-12-21  devices haben type (Vorgabe lichtmaschine) und identity (Kennung aus ~MLLINFO: type oder platform). load_machines liefert nur LichtMaschinen, neu load_devices (alle), device_for_identity und hardware_platform_of. platforms enthaelt nur noch die Hardware (AM328, ESP32, PICO); platform_entry, platform_name und platform_image finden Sound/Servo, S88 Gateway und ZZA ueber devices. Zeilen mit '# v1.21'
#   1.20  2026-12-02  Version 5.99 (Issue 107): Abfrage oben auf der Startseite: Kommst du von der Excel-Version? Knopf Von Excel umsteigen schliesst die Seite mit {"excel": True, "hide": True}. Zeilen mit # v1.20
#   1.19  2026-12-02  Version 5.93 (Issue 108): Kacheln der Startseite nach devices.sortPriority sortiert (groesste Zahl zuerst; nicht nach platforms.sortPriority); 'Automatisch erkennen' nennt bei mehreren angeschlossenen LichtMaschinen die gefundenen Geraete und bittet, nur eine anzuschliessen. Zeilen mit '# v5.93'
#   1.18  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.17  2026-11-28  machine_for_port_type: devices.detect verweist jetzt auf ein Regel-Set (csv/Lichtmaschinen_prop.json 1.12); der erkannte Typ (Nano, ESP32, Pico) waehlt die
#                     Vorgabe der Plattform (platforms.defaultDevice), sonst die erste erkennbare Lichtmaschine der Plattform. Zeilen mit '# v1.17'
#   1.16  2026-11-28  Eingebaute Liste DEFAULT_MACHINES: Mini ohne Protokoll (protocols leer, wie csv/Lichtmaschinen_prop.json 1.11). Zeilen mit '# v1.16'
#   1.15  2026-11-27  load_machines und load_platforms liefern sortPriority (Zahl, fehlt: 0; csv/Lichtmaschinen_prop.json 1.10), neu sort_priority. Die Kacheln der Startseite
#                     behalten ihre Reihenfolge. Zeilen mit '# v1.15'
#   1.14  2026-11-27  load_platforms liefert auch defaultDevice (Vorgabe der Lichtmaschine je Plattform fuer die Hardware Optionen, csv/Lichtmaschinen_prop.json 1.09). Zeilen mit '# v1.14'
#   1.13  2026-11-26  isCentral entfaellt: csv/Lichtmaschinen_prop.json hat die Listen devices (Lichtmaschinen) und platforms (Plattformen anderer MobaLedLib Geraete: platform, name, text, image); load_platforms, platform_name (zuerst platforms, dann devices), platform_image. Zeilen mit '# v1.13'
#   1.12  2026-11-26  platform_name: Name des Geraets (name) zu einer Plattform aus csv/Lichtmaschinen_prop.json, fuer die Ueberschriften der Firmware-Auswahl. Zeilen mit '# v1.12'
#   1.11  2026-11-26  Hat ein Eintrag in csv/Lichtmaschinen_prop.json kein Bild (image leer) oder fehlt die Bilddatei im Ordner images, zeigt die Kachel eine leere Flaeche in der Groesse des Bildes (kein kaputtes Bildsymbol, keine verschobene Kachel; image_exists). Zeilen mit '# v1.11'
#   1.10  2026-11-26  Die Liste in csv/Lichtmaschinen_prop.json heisst devices (vorher Lichtmaschinen; der alte Name wird noch gelesen). Zeilen mit '# v1.10'
#   1.09  2026-11-26  protocols_for_platform: die Protokolle, die die Lichtmaschinen einer Plattform (AM328, ESP32, PICO) unterstuetzen (Einstellung protocols in csv/Lichtmaschinen_prop.json); die Hardware Optionen bieten nur diese Protokolle an. Zeilen mit '# v1.09'
#   1.08  2026-11-26  Feld centrals heisst protocols (supported_centrals: supported_protocols; eine aeltere Datei mit centrals wird noch gelesen); neues Feld isCentral: nur Lichtmaschinen (true) erscheinen als Kachel, andere MobaLedLib Geraete (false) nicht. Zeilen mit '# v1.08'
#   1.00  2026-11-25  Neu: Startseite fuer Einsteiger (Version 5.23). Auswahl der Modellbahnzentrale (DCC, Selectrix, LNet, CAN, ohne Zentrale) und der
#   1.01  2026-11-25  Korrektur: Auswahl der Lichtmaschine brach mit 'unsupported format character' ab (50% im Format-String, Schrittnummern der Anleitung)
#   1.02  2026-11-25  Auswahl der Zentrale: Text 'LocoNet' durch 'LNet-Zentrale' ersetzt (Begriff LocoNet ist geschuetzt)
#                     Lichtmaschine (Classic/Mini, Pro, Pico Zero/MoLLi, auch automatisch erkennen), Erklaerung "Setup uebertragen" und "Dialog Wizard",
#                     Knopf Anfangen (blendet die anderen Zentralen-Tabellen aus, stellt das Board ein und laedt das Startprogramm aus
#                     Startprogramme/<Lichtmaschine>[_<Zentrale>].MLL_pgf), Haken "nicht mehr anzeigen" (Einstellung ShowStartPage), Hinweis zum Anfaenger Modus
#   1.03  2026-11-26  Reihenfolge: erst die Lichtmaschine, dann die Zentrale (nur die von der Lichtmaschine unterstuetzten); Lichtmaschinen aus csv/Lichtmaschinen_prop.json (jedes Produkt eine Kachel); Anrede Du statt Sie
#   1.04  2026-11-26  Lichtmaschinen berichtigt: Mini (Nano, nur DCC), Pico Zero (alle Zentralen), MoLLi (Pico, nur DCC) je eine Kachel
#   1.07  2026-11-26  Eigene Bilder fuer Lichtmaschine Mini und MoLLi (images/Mini_image.png, images/MoLLi_image.png; eingebaute Liste und csv/Lichtmaschinen_prop.json 1.03)
#   1.06  2026-11-26  Pico Zero unterstuetzt nur DCC (Selectrix, LNet und CAN sind auf der Hardware nicht vorhanden; csv/Lichtmaschinen_prop.json 1.02 und eingebaute Liste)
#   1.05  2026-11-26  Alle Kacheln (Lichtmaschinen und Zentralen) gleich gross: Raster statt Zeile mit Umbruch, die letzte Zeile wird nicht breiter, Kacheln einer Zeile gleich hoch
# ----------------------------------------------------------------------------------------------
"""Startseite fuer Einsteiger.

Die Seite ist ein Dialog ueber der ganzen Oberflaeche. Dieses Modul kennt nur die Seite und die Regeln (welche Datei, welche Tabellen);
die Befehle am Programm (Board einstellen, Tabellen ausblenden, Datei laden) fuehrt webmobaledlib.py nach der Auswahl aus.
"""
from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)

SETTING = "ShowStartPage"                      # Einstellung (Allgemeine Einstellungen): Startseite beim Programmstart anzeigen, Vorgabe an

# Zentralen: Schluessel, Name, Kurztext, Kennung der Tabelle (Page_ID des Blatts)
CENTRALS = (
    ("DCC", "DCC", "DCC-Zentrale", "DCC"),
    ("Selectrix", "Selectrix", "Selectrix-Zentrale", "Selectrix"),
    # ("LNet", "LNet", "LocoNet", "LNet"),  # v5.25 (entfallen)
    ("LNet", "LNet", "LNet-Zentrale", "LNet"),  # v5.25
    ("CAN", "CAN", "Märklin CAN-Bus", "CAN"),
    ("None", "Ohne Zentrale", "Es wird die Tabelle DCC benutzt", "DCC"),
)
# Lichtmaschinen: kommen aus csv/Lichtmaschinen_prop.json (load_machines). Jeder Eintrag ist ein Dictionary mit key, name, platform, board, protocols, text, program, image (detect gilt seit 1.21 nicht mehr: die Erkennung steht bei der Plattform).
# Diese Liste gilt, wenn die Datei fehlt oder fehlerhaft ist.
DEFAULT_MACHINES = (
    {"key": "Classic", "name": "LichtMaschine Classic", "platform": "AM328", "board": "Nano", "protocols": ["DCC", "Selectrix", "CAN", "LNet"], "text": "Arduino Nano", "program": "Classic_Mini", "image": "LED_image.png", "detect": "Nano"},  # v5.74
    # {"key": "Mini", "name": "Lichtmaschine Mini", "platform": "AM328", "board": "Nano", "protocols": ["DCC"], "text": "Arduino Nano", "program": "Classic_Mini", "image": "LED_image.png", "detect": ""},  # v1.07 (entfallen)
    # {"key": "Mini", "name": "Lichtmaschine Mini", "platform": "AM328", "board": "Nano", "protocols": ["DCC"], "text": "Arduino Nano", "program": "Classic_Mini", "image": "Mini_image.png", "detect": ""},  # v1.07  # v1.16 (entfallen)
    {"key": "Mini", "name": "LichtMaschine Mini", "platform": "AM328", "board": "Nano", "protocols": [], "text": "Arduino Nano", "program": "Classic_Mini", "image": "Mini_image.png", "detect": ""},  # v1.07  # v1.16: Mini unterstuetzt kein Protokoll (wie csv/Lichtmaschinen_prop.json 1.11)  # v5.74
    {"key": "Pro", "name": "LichtMaschine Pro", "platform": "ESP32", "board": "ESP32", "protocols": ["DCC", "Selectrix", "CAN", "LNet"], "text": "ESP32", "program": "Pro", "image": "ESP32_image.png", "detect": "ESP32"},  # v5.74
    # {"key": "PicoZero", "name": "Lichtmaschine Pico Zero", "platform": "PICO", "board": "Pico", "protocols": ["DCC", "Selectrix", "CAN", "LNet"], "text": "Raspberry Pi Pico", "program": "Pico_Zero_MoLLi", "image": "PICO_image.png", "detect": "Pico"},  # v1.06 (entfallen)
    {"key": "PicoZero", "name": "LichtMaschine Pico Zero", "platform": "PICO", "board": "Pico", "protocols": ["DCC"], "text": "Raspberry Pi Pico", "program": "Pico_Zero_MoLLi", "image": "PICO_image.png", "detect": "Pico"},  # v1.06  # v5.74
    # {"key": "MoLLi", "name": "Lichtmaschine MoLLi", "platform": "PICO", "board": "Pico", "protocols": ["DCC"], "text": "Raspberry Pi Pico", "program": "Pico_Zero_MoLLi", "image": "PICO_image.png", "detect": ""},  # v1.07 (entfallen)
    {"key": "MoLLi", "name": "LichtMaschine MoLLi", "platform": "PICO", "board": "Pico", "protocols": ["DCC"], "text": "Raspberry Pi Pico", "program": "Pico_Zero_MoLLi", "image": "MoLLi_image.png", "detect": ""},  # v1.07  # v5.74
)
MACHINES_FILE = os.path.join("csv", "Lichtmaschinen_prop.json")
MACHINES = [dict(m) for m in DEFAULT_MACHINES]        # v1.03


def sort_priority(value) -> int:  # v1.15
    """Feld sortPriority (devices, platforms) als Zahl; fehlt es oder ist es keine Zahl: 0"""  # v1.15
    try:  # v1.15
        return int(value) if value is not None and not isinstance(value, bool) else 0  # v1.15
    except (TypeError, ValueError):  # v1.15
        return 0  # v1.15


def load_machines(base_dir) -> list:
    """Liest csv/Lichtmaschinen_prop.json (Eintraege ohne key oder name werden uebergangen). Bei einem Fehler gilt DEFAULT_MACHINES."""
    global MACHINES
    result = []
    try:
        import json
        with open(os.path.join(base_dir, MACHINES_FILE), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        for m in data.get("devices", data.get("LichtMaschinen", [])):  # v1.10  # v5.74
            if not isinstance(m, dict) or not m.get("key") or not m.get("name"):
                continue
            if str(m.get("type", "lichtmaschine") or "lichtmaschine").strip().lower() != "lichtmaschine":  # v1.21: andere MobaLedLib Geraete stehen in load_devices
                continue  # v1.21
            item = {"key": str(m["key"]), "name": str(m["name"]), "platform": str(m.get("platform", "")), "board": str(m.get("board", "")),
                    "protocols": [str(c) for c in (m.get("protocols", m.get("centrals")) if m.get("protocols", m.get("centrals")) is not None else ["DCC"])], "text": str(m.get("text", "")),  # v1.08
                    # "program": str(m.get("program") or m["key"]), "image": str(m.get("image", "")), "detect": str(m.get("detect", "")),  # v1.22 (entfallen)
                    "program": str(m.get("program") or m["key"]), "image": str(m.get("image", "")),  # v1.22: detect entfaellt (die Regeln stehen bei der Plattform)
                    "sortPriority": sort_priority(m.get("sortPriority")),  # v1.15: Reihenfolge im Menue der Hardware Optionen
                    "type": "lichtmaschine", "identity": str(m.get("identity", "") or "")}  # v1.21
            if all(x["key"] != item["key"] for x in result):
                result.append(item)
    except Exception:                                  # noqa: BLE001
        logger.warning("%s nicht gelesen, eingebaute Liste benutzt", MACHINES_FILE, exc_info=True)
        result = []
    MACHINES = result or [dict(m) for m in DEFAULT_MACHINES]
    return MACHINES


def load_devices(base_dir) -> list:  # v1.21
    """Alle Eintraege aus devices (csv/Lichtmaschinen_prop.json), LichtMaschinen und andere MobaLedLib Geraete: [{"key", "name", "type", "identity", "platform", "text", "image", "sortPriority"}].
    type fehlt: lichtmaschine. platform ist die Hardware (AM328, ESP32, PICO). Eine fehlende oder fehlerhafte Datei ergibt eine leere Liste."""
    result = []
    try:
        import json
        with open(os.path.join(base_dir, MACHINES_FILE), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        for m in data.get("devices", []):
            if isinstance(m, dict) and m.get("key") and m.get("name") and all(x["key"] != str(m["key"]) for x in result):
                result.append({"key": str(m["key"]), "name": str(m["name"]), "type": str(m.get("type", "") or "lichtmaschine").strip().lower(),
                               "identity": str(m.get("identity", "") or "").strip(), "platform": platform_group(str(m.get("platform", "") or "").strip(), base_dir),  # v1.22: Hardware (Uno -> AM328)
                               "text": str(m.get("text", "")), "image": str(m.get("image", "")), "sortPriority": sort_priority(m.get("sortPriority"))})
    except Exception:                                  # noqa: BLE001
        logger.warning("%s nicht gelesen (devices)", MACHINES_FILE, exc_info=True)
        result = []
    return result


def device_for_identity(*names, base_dir=None):  # v1.21
    """Erstes Geraet aus devices, dessen identity zu einem der Namen passt (Gross-/Kleinschreibung egal), sonst None. Namen sind type und platform aus der Antwort auf ~MLLINFO
    (LichtMaschinen melden type LICHTMASCHINE, die anderen Geraete ihre platform, zum Beispiel ZZA)."""
    wanted = {str(n or "").strip().lower() for n in names} - {""}
    if not wanted:
        return None
    for d in load_devices(base_dir or _own_base_dir()):
        if d["identity"] and d["identity"].lower() in wanted:
            return d
    return None


def hardware_platform_of(info_type, info_platform, base_dir=None) -> str:  # v1.21
    """Hardware (AM328, ESP32, PICO) eines Geraets aus der Antwort auf ~MLLINFO: bei einem bekannten Geraet (devices.identity) dessen platform, bei einer LichtMaschine die gemeldete
    platform (ESP32, PICO; ESP32S3 gilt als ESP32), sonst die gemeldete platform. Leer, wenn nichts gemeldet wurde."""
    plat = str(info_platform or "").strip().upper()
    dev = device_for_identity(info_type, info_platform, base_dir=base_dir)
    if dev is not None and dev["type"] != "lichtmaschine" and dev["platform"]:
        return dev["platform"].upper()
    return "ESP32" if plat == "ESP32S3" else plat


def supported_protocols(machine_key) -> list:
    """Zentralen (Schluessel aus CENTRALS), die die LichtMaschine unterstuetzt, in der Reihenfolge von CENTRALS. 'Ohne Zentrale' (None) ist immer dabei.
    Ohne LichtMaschine: leere Liste."""
    m = machine_by_key(machine_key)
    if not m:
        return []
    wanted = {c.strip().lower() for c in m["protocols"]}
    return [c[0] for c in CENTRALS if c[0] == "None" or c[0].lower() in wanted]


def protocols_for_platform(platform):  # v1.09
    """Protokolle (Schluessel aus CENTRALS, Reihenfolge DCC, LNet, CAN, Selectrix), die die LichtMaschinen (devices) der Plattform (AM328, ESP32, PICO) unterstuetzen: die
    Vereinigung der Einstellung protocols aller ihrer Eintraege in csv/Lichtmaschinen_prop.json. None, wenn die Plattform dort nicht steht (der Aufrufer entscheidet dann anders)."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    wanted = set()
    found = False
    groups = group_map(base_dir)  # v1.22
    for m in load_machines(base_dir):
        # if str(m.get("platform", "")).strip().lower() == str(platform or "").strip().lower():  # v1.13  # v1.22 (entfallen)
        plat_ = str(m.get("platform", "")).strip().lower()  # v1.22: Gruppe der Plattform (Uno -> AM328)
        if groups.get(plat_, plat_).lower() == str(platform or "").strip().lower():  # v1.13  # v1.22
            found = True
            wanted |= {str(c).strip().lower() for c in m["protocols"]}
    if not found:
        return None
    return [p for p in ("DCC", "LNet", "CAN", "Selectrix") if p.lower() in wanted]


def load_platforms(base_dir) -> list:  # v1.13
    """Liste platforms aus csv/Lichtmaschinen_prop.json (Plattformen): [{"platform", "name", "text", "image", "defaultDevice", "sortPriority"}]; Eintraege ohne platform werden uebergangen.
    Eine fehlende oder fehlerhafte Datei ergibt eine leere Liste."""
    result = []
    try:
        import json
        with open(os.path.join(base_dir, MACHINES_FILE), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        for m in data.get("platforms", []):
            if isinstance(m, dict) and str(m.get("platform", "")).strip():
                # result.append({"platform": str(m["platform"]).strip(), "name": str(m.get("name", "")), "text": str(m.get("text", "")), "image": str(m.get("image", ""))})  # v1.14 (entfallen)
                result.append({"platform": str(m["platform"]).strip(), "name": str(m.get("name", "")), "text": str(m.get("text", "")), "image": str(m.get("image", "")),  # v1.14
                               # "defaultDevice": str(m.get("defaultDevice", "") or "").strip()})  # v1.14: Vorgabe der Lichtmaschine in den Hardware Optionen (key aus devices, leer: keine)  # v1.15 (entfallen)
                               "defaultDevice": str(m.get("defaultDevice", "") or "").strip(),  # v1.14: Vorgabe der Lichtmaschine in den Hardware Optionen (key aus devices, leer: keine)
                               # "sortPriority": sort_priority(m.get("sortPriority"))})  # v1.15: Reihenfolge der Gruppen im Menue der Hardware Optionen  # v1.22 (entfallen)
                               "sortPriority": sort_priority(m.get("sortPriority")),  # v1.15: Reihenfolge der Gruppen im Menue der Hardware Optionen
                               "group": str(m.get("group", "") or "").strip()})  # v1.22: Plattform, zu der diese gehoert (Uno -> AM328); leer: die Plattform selbst
    except Exception:                                  # noqa: BLE001
        logger.warning("%s nicht gelesen (platforms)", MACHINES_FILE, exc_info=True)
        result = []
    return result


def group_map(base_dir=None):  # v1.22
    """{Plattform (klein): Gruppe} aus platforms.group (csv/Lichtmaschinen_prop.json); nur Plattformen mit group"""  # v1.22
    return {p["platform"].lower(): p["group"] for p in load_platforms(base_dir or _own_base_dir()) if p.get("group")}  # v1.22


def platform_group(platform, base_dir=None):  # v1.22
    """Gruppe einer Plattform (platforms.group): die Plattform, zu der sie gehoert (zum Beispiel Uno -> AM328); ohne group die Plattform selbst"""  # v1.22
    name = str(platform or "").strip()  # v1.22
    return group_map(base_dir).get(name.lower(), name)  # v1.22


def _own_base_dir():  # v1.13
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def platform_entry(platform, base_dir=None):  # v1.13
    """Eintrag aus platforms zu einer Plattform (Gross-/Kleinschreibung egal) oder None"""
    wanted = str(platform or "").strip().lower()
    if not wanted:
        return None
    for m in load_platforms(base_dir or _own_base_dir()):
        if m["platform"].lower() == wanted:
            return m
    for d in load_devices(base_dir or _own_base_dir()):  # v1.21: andere MobaLedLib Geraete (Kennung = identity) stehen in devices
        if d["type"] != "lichtmaschine" and d["identity"].lower() == wanted:  # v1.21
            return {"platform": d["identity"], "name": d["name"], "text": d["text"], "image": d["image"], "defaultDevice": "", "sortPriority": d["sortPriority"], "board": {"AM328": "Nano", "ESP32": "ESP32", "PICO": "Pico"}.get(d["platform"].upper(), "")}  # v1.21: board wie bei LichtMaschinen
    return None


def platform_name(platform, base_dir=None):  # v1.12  # v1.13: erst platforms, dann devices
    """Name (name) zu einer Plattform aus csv/Lichtmaschinen_prop.json: erst die Liste platforms, dann devices (jeweils der erste Eintrag mit dieser platform, Gross-/Kleinschreibung
    egal); None, wenn nichts gefunden wird."""
    wanted = str(platform or "").strip().lower()
    if not wanted:
        return None
    base = base_dir or _own_base_dir()
    entry = platform_entry(platform, base)
    if entry and entry["name"]:
        return entry["name"]
    for m in load_machines(base):
        if str(m.get("platform", "")).strip().lower() == wanted:
            return m["name"]
    return None  # v1.21: andere MobaLedLib Geraete liefert platform_entry


def platform_image(platform, base_dir=None):  # v1.13
    """Name der Bilddatei (Ordner images) aus platforms zu einer Plattform; None, wenn es keinen Eintrag, kein Bild oder die Datei nicht gibt (dann zeigt die Geraeteauswahl keines)"""
    base = base_dir or _own_base_dir()
    entry = platform_entry(platform, base)
    if entry and image_exists(base, entry["image"]):
        return entry["image"].strip()
    return None


def image_exists(base_dir, name) -> bool:  # v1.11
    """Gibt es die Bilddatei (Ordner images im Programmordner)? Leerer Name, Pfadteile ausserhalb des Ordners oder eine fehlende Datei: False."""
    name = str(name or "").strip()
    if not name or os.path.basename(name) != name:
        return False
    return os.path.isfile(os.path.join(base_dir, "images", name))


def board_of(machine_key) -> str:
    """Board der LichtMaschine: Nano, ESP32 oder Pico ('' wenn unbekannt)"""  # v5.74
    m = machine_by_key(machine_key)
    return m["board"] if m else ""


GRID_STYLE = "display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px;align-items:stretch"  # v1.05
PAGE_IDS = ("DCC", "Selectrix", "LNet", "CAN")        # Tabellen der Zentralen
PROGRAM_DIR = "Startprogramme"
HERO_IMAGE = "Mobaled_ARDUINOs.png"


def central_by_key(key):
    for c in CENTRALS:
        if c[0] == key:
            return c
    return None


def machine_by_key(key):
    for m in MACHINES:
        if m["key"] == key:
            return m
    return None


def machine_for_port_type(port_type):
    """Typ aus der Anschlusserkennung (Nano, ESP32, Pico) -> Schluessel der LichtMaschine; None, wenn unbekannt"""  # v5.74
    # for m in MACHINES:  # v1.17 (entfallen: detect verweist jetzt auf ein Regel-Set in detectionRules, nicht mehr auf den Typ)
    #     if m["detect"] and m["detect"] == port_type:  # v1.13  # v1.17 (entfallen)
    #         return m["key"]  # v1.17 (entfallen)
    # return None  # v1.17 (entfallen)
    platform = {"Nano": "AM328", "ESP32": "ESP32", "Pico": "PICO"}.get(str(port_type or ""))  # v1.17: Typ -> Plattform
    if not platform:  # v1.17
        return None  # v1.17
    entry = platform_entry(platform)  # v1.17: Vorgabe der Plattform (platforms.defaultDevice), wenn sie zur Plattform gehoert
    default = machine_by_key((entry or {}).get("defaultDevice", ""))  # v1.17
    groups = group_map()  # v1.22: Plattform der Lichtmaschine -> Gruppe (Uno -> AM328)
    # if default is not None and default["platform"].upper() == platform:  # v1.17  # v1.22 (entfallen)
    if default is not None and groups.get(default["platform"].lower(), default["platform"]).upper() == platform:  # v1.17  # v1.22
        return default["key"]  # v1.17
    # return next((m["key"] for m in MACHINES if m["platform"].upper() == platform and m["detect"]), None)  # v1.17: sonst die erste erkennbare Lichtmaschine der Plattform  # v1.22 (entfallen)
    return next((m["key"] for m in MACHINES if groups.get(m["platform"].lower(), m["platform"]).upper() == platform), None)  # v1.17: sonst die erste Lichtmaschine der Plattform  # v1.22: detect entfaellt


def page_id_for(central_key) -> str:
    """Kennung der Tabelle fuer die Zentrale (Ohne Zentrale: DCC)"""
    c = central_by_key(central_key)
    return c[3] if c else "DCC"


def program_candidates(machine_key, central_key) -> list:
    """Dateinamen des Startprogramms in der Reihenfolge der Suche: erst fuer die Kombination, dann fuer die LichtMaschine"""  # v5.74
    m = machine_by_key(machine_key)
    if not m:
        return []
    return ["%s_%s.MLL_pgf" % (m["program"], page_id_for(central_key)), "%s.MLL_pgf" % m["program"]]


def program_file(base_dir, machine_key, central_key):
    """Pfad des Startprogramms (Ordner Startprogramme) oder None, wenn es fuer die Auswahl keins gibt"""
    for name in program_candidates(machine_key, central_key):
        path = os.path.join(base_dir, PROGRAM_DIR, name)
        if os.path.isfile(path):
            return path
    return None


def plan_sheets(page_ids: dict, central_key) -> tuple:
    """page_ids: {Blattname: Kennung}. Rueckgabe (zu verbergen, zu zeigen, Zieltabelle oder None):
    Tabellen anderer Zentralen werden verborgen, die der gewaehlten gezeigt. Andere Blaetter bleiben unveraendert."""
    target_id = page_id_for(central_key)
    hide = [n for n, p in page_ids.items() if p in PAGE_IDS and p != target_id]
    show = [n for n, p in page_ids.items() if p == target_id]
    return hide, show, (show[0] if show else None)


def is_enabled(ctrl) -> bool:
    """Einstellung ShowStartPage: Vorgabe AN (ohne Eintrag oder leer)"""
    try:
        value = ctrl.getConfigData(SETTING)
    except Exception:                                  # noqa: BLE001
        return True
    text = str(value if value is not None else "").strip().lower()
    return True if text == "" else text in ("1", "true", "ja", "yes", "an", "ein", "on")


def save_hide(ctrl) -> None:
    """Haken 'Startseite nicht mehr anzeigen': Einstellung ausschalten und speichern"""
    try:
        ctrl.setConfigData(SETTING, "0")
        ctrl.SaveConfigData()
    except Exception:                                  # noqa: BLE001
        logger.warning("Einstellung %s nicht gespeichert", SETTING, exc_info=True)


# ------------------------------------------------------------------ Seite
async def show_start_page(base_dir, tr, *, detect, beginner=False):
    """Zeigt die Startseite. detect: async Funktion ohne Argumente, liefert (Schluessel der LichtMaschine oder None, Anschluss oder '').
    Rueckgabe: None (Seite uebersprungen) oder {"central": Schluessel, "machine": Schluessel, "program": Pfad oder None}.
    Der Haken 'nicht mehr anzeigen' wird hier ausgewertet (Rueckgabe-Schluessel "hide")."""
    from nicegui import ui

    load_machines(base_dir)                            # v1.03
    st = {"central": None, "machine": None, "detect": "idle", "port": "", "hide": False, "notice": ""}
    border = "1px solid rgba(128,128,128,.55)"
    blue = "#1565c0"

    def tile_style(selected):
        return ("box-sizing:border-box;flex:1 1 210px;min-width:0;min-height:104px;display:flex;flex-direction:column;align-items:flex-start;justify-content:space-between;"
                "gap:8px;padding:14px 16px;border-radius:12px;cursor:pointer;" +
                ("border:2px solid %s;background:rgba(21,101,192,.14);" % blue if selected else "border:2px solid rgba(128,128,128,.55);"))

    def check_icon():
        ui.icon("check_circle").style("color:%s;font-size:28px;flex:none" % blue)

    def tile(title, sub, selected, on_click, image=None):
        box = ui.element("div").props('role=button tabindex=0 aria-pressed="%s"' % ("true" if selected else "false")).style(tile_style(selected))
        box.on("click", on_click)
        box.on("keydown.enter", on_click)
        box.on("keydown.space.prevent", on_click)
        with box:
            if image is not None:  # v1.11: None = Kachel ohne Bildflaeche (Zentralen); sonst ein Bild oder, wenn es fehlt, eine leere Flaeche gleicher Groesse
                with ui.row().classes("w-full no-wrap justify-between items-start"):
                    if image_exists(base_dir, image):  # v1.11
                        ui.image("/mll_images/" + image).props("fit=contain").style("width:110px;height:84px")
                    else:  # v1.11
                        ui.element("div").style("width:110px;height:84px;flex:none")  # v1.11: leeres Bild
                    if selected:
                        check_icon()
            ui.label(tr(title)).style("font-size:20px;font-weight:700;line-height:1.2")
            with ui.row().classes("w-full no-wrap justify-between items-center"):
                ui.label(tr(sub)).style("font-size:14px;opacity:.8")
                if selected and image is None:  # v1.11
                    check_icon()

    def pick_central(key):
        st["central"] = key
        body.refresh()

    def pick_machine(key):
        st["machine"] = key
        st["detect"] = "idle"
        set_machine_side_effects()
        body.refresh()

    def set_machine_side_effects():                    # v1.03: eine schon gewaehlte Zentrale, die die Lichtmaschine nicht kann, wird durch DCC ersetzt
        st["notice"] = ""
        if st["central"] and st["machine"] and st["central"] not in supported_protocols(st["machine"]):
            old = central_by_key(st["central"])
            st["central"] = "DCC"
            st["notice"] = tr("{lichtmaschine} unterstützt {zentrale} nicht. Es wurde DCC eingestellt.",
                              lichtmaschine=tr(machine_by_key(st["machine"])["name"]), zentrale=old[1] if old else "")

    async def do_detect():
        st["detect"] = "busy"
        body.refresh()
        try:
            # key, port = await detect()  # v5.93 (entfallen)
            res = await detect()  # v5.93: (Typ, Anschluss) oder (Typ, Anschluss, Liste der gefundenen Geraete)
            key, port = res[0], res[1]  # v5.93
            st["many"] = list(res[2]) if len(res) > 2 and not key else []  # v5.93: mehrere LichtMaschinen angeschlossen
        except Exception:                              # noqa: BLE001
            logger.exception("Erkennen der LichtMaschine fehlgeschlagen")  # v5.74
            key, port = None, ""
            st["many"] = []  # v5.93
        if key and machine_by_key(key):
            st["machine"], st["detect"], st["port"] = key, "found", port or ""
            set_machine_side_effects()                 # v1.03
        else:
            st["detect"] = "many" if len(st.get("many", [])) > 1 else "none"  # v5.93
        body.refresh()

    def finish(go):
        dlg.submit({"go": go, "hide": st["hide"], "central": st["central"], "machine": st["machine"]})

    def set_hide(e):
        st["hide"] = bool(e.value)

    def step_button(image, line1, line2):
        with ui.column().classes("items-center no-wrap").style("gap:2px;padding:6px 12px 4px;border:1px solid rgba(128,128,128,.6);border-radius:8px;flex:none"):
            ui.image("/mll_images_btn/" + image).props("fit=contain").style("width:54px;height:41px")
            ui.label(tr(line1)).style("font-size:13px;font-weight:600;line-height:1.2;text-align:center")
            ui.label(tr(line2)).style("font-size:13px;font-weight:600;line-height:1.2;text-align:center")

    def step_row(number, *parts):
        with ui.row().classes("w-full no-wrap items-start").style("gap:14px"):
            # ui.label(str(number)).style("flex:none;width:30px;height:30px;border-radius:50%;background:%s;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center" % blue)  # v5.24 (entfallen)
            ui.label(str(number)).style("flex:none;width:30px;height:30px;border-radius:50%%;background:%s;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center" % blue)  # v5.24
            with ui.row().classes("items-center").style("gap:8px;flex:1 1 auto;min-width:0"):
                for part in parts:
                    if isinstance(part, str):
                        ui.label(part).style("font-size:16px;line-height:1.5")
                    else:
                        part()

    def badge(number, on, text):
        with ui.row().classes("items-center no-wrap").style("gap:10px"):
            ui.label(str(number)).style(("background:%s;color:#fff;" % blue if on else "border:2px solid rgba(128,128,128,.7);") +
                                        "width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;box-sizing:border-box")
            ui.label(tr(text)).style("font-size:16px;font-weight:600;" + ("" if on else "opacity:.7"))

    @ui.refreshable
    def body():
        cen, mac = central_by_key(st["central"]), machine_by_key(st["machine"])
        ready = bool(cen and mac)
        with ui.row().classes("items-center").style("gap:12px 28px"):
            badge(1, bool(mac), "LichtMaschine")  # v5.74
            badge(2, bool(cen), "Modellbahnzentrale")
            badge(3, ready, "So geht es los")
        # Schritt 1: Lichtmaschine  # v1.03 (bisher Schritt 2)
        with ui.column().classes("w-full").style("gap:12px"):
            ui.label(tr("1. Welche LichtMaschine hast du?")).style("font-size:22px;font-weight:700")  # v5.74
            with ui.element("div").classes("w-full").style(GRID_STYLE):  # v1.05: gleich grosse Kacheln, auch in der letzten Zeile
                # for m in MACHINES:  # v1.13  # v5.93 (entfallen)
                for m in sorted(MACHINES, key=lambda x: -x.get("sortPriority", 0)):  # v5.93: nach devices.sortPriority, die groesste Zahl zuerst (gleiche Zahl: Reihenfolge der Datei)
                    tile(m["name"], m["text"], st["machine"] == m["key"], lambda _e=None, k=m["key"]: pick_machine(k), image=m["image"])
            with ui.row().classes("w-full items-center").style("gap:14px;padding:14px 16px;border:%s;border-radius:12px" % border):
                ui.button(tr("Automatisch erkennen"), on_click=do_detect).props("outline no-caps").style("min-height:44px")
                if st["detect"] == "busy":
                    text = tr("Suche läuft …")
                elif st["detect"] == "found":
                    text = tr("Gefunden: {name} am Anschluss {port}. Die Auswahl ist gesetzt.", name=tr(mac["name"]) if mac else "", port=st["port"])
                elif st["detect"] == "many":  # v5.93 (Issue 108)
                    text = tr("Es sind mehrere LichtMaschinen angeschlossen: {liste}. Bitte nur eine per USB anschließen und noch einmal versuchen oder oben selbst auswählen.", liste=", ".join(st["many"]))  # v5.93
                elif st["detect"] == "none":
                    text = tr("Keine LichtMaschine gefunden. Bitte per USB anschließen und noch einmal versuchen oder oben selbst auswählen.")  # v5.74
                else:
                    text = tr("LichtMaschine anschließen und auf „Automatisch erkennen“ klicken, dann wird sie für dich ausgewählt.")  # v5.74
                ui.label(text).style("flex:1 1 320px;font-size:15px").props('role=status')
        # Schritt 2: Zentrale, nur die von der Lichtmaschine unterstuetzten  # v1.03 (bisher Schritt 1)
        with ui.column().classes("w-full").style("gap:12px"):
            ui.label(tr("2. Welche Modellbahnzentrale hast du?")).style("font-size:22px;font-weight:700")
            if not mac:
                ui.label(tr("Wähle zuerst die LichtMaschine. Dann siehst du, welche Zentralen möglich sind.")).style(  # v5.74
                    "padding:16px 18px;border:1px dashed rgba(128,128,128,.7);border-radius:12px;font-size:15px;opacity:.85")
            else:
                ui.label(tr("Alle Tabellen, die du nicht brauchst, werden ausgeblendet. Du siehst später nur die Seite deiner Zentrale.")).style("font-size:15px;opacity:.85")
                if st["notice"]:
                    ui.label(st["notice"]).style("font-size:15px;font-weight:600").props('role=status')
                with ui.element("div").classes("w-full").style(GRID_STYLE):  # v1.05: gleich grosse Kacheln, auch in der letzten Zeile
                    for key, name, sub, _pid in CENTRALS:
                        if key in supported_protocols(mac["key"]):
                            tile(name, sub, st["central"] == key, lambda _e=None, k=key: pick_central(k))
        # Schritt 3
        with ui.column().classes("w-full").style("gap:12px"):
            ui.label(tr("3. So schickst du dein erstes Programm zur LichtMaschine")).style("font-size:22px;font-weight:700")  # v5.74
            if not ready:
                ui.label(tr("Wähle zuerst LichtMaschine und Zentrale. Dann steht hier die Anleitung für deine Kombination.")).style(  # v5.74
                    "padding:16px 18px;border:1px dashed rgba(128,128,128,.7);border-radius:12px;font-size:15px;opacity:.85")
            else:
                program = program_file(base_dir, mac["key"], cen[0])
                with ui.column().classes("w-full").style("gap:14px;padding:20px 22px;border:%s;border-radius:14px" % border):
                    table = "DCC" if cen[0] == "None" else cen[1]
                    if program:
                        ui.label(tr("In der Tabelle „{tabelle}“ liegt schon ein Startprogramm für die {lichtmaschine}. Du musst es nur noch hochladen.",
                                    tabelle=table, lichtmaschine=tr(mac["name"]))).style("font-size:16px;line-height:1.5")
                    else:
                        ui.label(tr("Für diese Auswahl gibt es noch kein Startprogramm. Es wird die leere Tabelle „{tabelle}“ geöffnet.", tabelle=table)).style("font-size:16px;line-height:1.5")
                    step_row(1, tr("Verbinde die LichtMaschine per USB mit dem Computer."))  # v5.74
                    step_row(2, tr("Klicke in der Tabelle auf den Knopf"), lambda: step_button("Btn_Send_to_ARDUINO.png", "Setup", "übertragen"),
                             tr("Das Programm wird zur LichtMaschine übertragen. Die Heartbeat-LED blinkt, wenn es geklappt hat."))  # v5.74
                    step_row(3, tr("Für eigene Beleuchtungen klickst du oben links auf"), lambda: step_button("Btn_Dialog.png", "Dialog", "Wizard"),
                             tr("Das Programm fragt Schritt für Schritt alles ab. Danach überträgst du wieder mit „Setup übertragen“."))
                    if program:
                        ui.label(tr("Geladen wird: {pfad}", pfad=PROGRAM_DIR + "/" + os.path.basename(program))).style(
                            "font-size:13px;opacity:.75;font-family:ui-monospace,Menlo,Consolas,monospace")
        # Fuss
        with ui.row().classes("w-full items-center justify-between").style("gap:18px;padding-top:18px;border-top:%s" % border):
            with ui.column().style("gap:4px;flex:1 1 380px"):
                ui.checkbox(tr("Diese Startseite nicht mehr anzeigen"), value=st["hide"], on_change=set_hide)
                ui.label(tr("Wieder einschalten: Einstellungen → Allgemein → „Startseite beim Programmstart anzeigen“.")).style("font-size:13px;opacity:.75;padding-left:40px")
            with ui.row().classes("items-center").style("gap:12px"):
                ui.button(tr("Überspringen"), on_click=lambda: finish(False)).props("flat no-caps").style("min-height:48px")
                go = ui.button(tr("Anfangen"), on_click=lambda: finish(True)).props("no-caps color=primary").style("min-height:48px;font-size:18px;font-weight:700;padding:0 28px")
                go.set_enabled(ready)
        if beginner:
            with ui.row().classes("w-full no-wrap items-start").style("gap:14px;padding:14px 16px;border:1px solid rgba(21,101,192,.5);border-radius:12px;background:rgba(21,101,192,.10)").props("role=note"):
                ui.icon("info").style("color:%s;font-size:24px;flex:none" % blue)
                with ui.column().style("gap:2px;flex:1 1 auto;min-width:0"):
                    ui.label(tr("Du bist im Anfänger-Modus.")).style("font-size:15px;line-height:1.5;font-weight:700")
                    ui.label(tr("In diesem Modus sind viele Funktionen der MobaLedLib ausgeblendet. Du kannst ihn unter Einstellungen → Allgemein ausschalten und hast dann die volle Funktionalität der MobaLedLib zur Verfügung.")).style(
                        "font-size:15px;line-height:1.5")

    with ui.dialog().props("persistent maximized") as dlg, ui.card().classes("w-full").style("overflow:auto;border-radius:0;align-items:center"):
        with ui.column().classes("w-full").style("max-width:1100px;margin:0 auto;padding:24px 16px 32px;gap:26px"):
            with ui.row().classes("w-full items-center justify-between").style("gap:24px"):
                with ui.column().style("gap:10px;flex:1 1 520px;min-width:0"):
                    ui.label("MobaLedLib Studio").style("font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:%s" % blue)
                    ui.label(tr("Willkommen! In drei Schritten zur ersten Beleuchtung")).style("font-size:36px;line-height:1.15;font-weight:700")
                    ui.label(tr("Sag uns kurz, welche LichtMaschine und welche Zentrale du hast. Danach öffnen wir die passende Tabelle mit einem fertigen Startprogramm. Du musst es nur noch zur LichtMaschine schicken.")).style(  # v5.74
                        "font-size:18px;line-height:1.5;opacity:.9")
                ui.image("/mll_images/" + HERO_IMAGE).props("fit=contain").style("width:210px;height:159px;flex:none")
            # v1.20: Abfrage fuer Umsteiger von der Excel-Version (Issue 107)
            with ui.row().classes("w-full items-center justify-between").style("gap:16px;padding:16px 20px;border:%s;border-radius:12px" % border):  # v1.20
                with ui.column().style("gap:4px;flex:1 1 380px;min-width:0"):  # v1.20
                    ui.label(tr("Kommst du von der Excel-Version?")).style("font-size:20px;font-weight:700")  # v1.20
                    ui.label(tr("Dann übernehmen wir deine Daten aus der Datei Prog_Generator_MobaLedLib.xlsm, schalten den Anfänger-Modus aus und zeigen diese Startseite nicht mehr an. Bist du neu bei der MobaLedLib, machst du unten mit den drei Schritten weiter.")).style("font-size:15px;line-height:1.5;opacity:.9")  # v1.20
                ui.button(tr("Von Excel umsteigen"), on_click=lambda: dlg.submit({"excel": True, "hide": True, "go": False, "central": None, "machine": None})).props("no-caps outline color=primary").style("min-height:48px;font-size:16px;font-weight:700")  # v1.20
            body()
    result = await dlg
    try:
        dlg.delete()
    except Exception:                                  # noqa: BLE001
        pass
    return result
