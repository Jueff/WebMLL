# Datei-Version: 1.13 (2026-12-27) - headless_usb_detect.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_usb_detect.py
# Path:           headless/headless_usb_detect.py
# Version:        1.13
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.13  2026-12-28  Neue Einstellung je Blatt: possible und der CH9102 als ESP32 gelten nur bei eingeschaltetem 'ESP32 mit CH340 oder FTDI' (bridge_enabled, BRIDGE_PROVIDER, Filterfeld bridge). Zeilen mit '# v1.12'
#   1.12  2026-12-28  Issue 290: CH340, CH341 und FTDI als möglicher ESP32; Nano-Bootloader vor der ESP32-Prüfung, modales Wartefenster (Zusammenführung mit main)
#   1.11  2026-12-27  Issue 334: Gemerktes zu einem Anschluss (bestätigter Chip, CHIP_CHECKED) wird vergessen, wenn der Anschluss verschwindet oder dort andere USB-Daten stehen (usb_signature, forget_stale). Zeilen mit '# v1.11'
#   1.10  2026-12-26  Issue 328: chip_for_device sucht den Anschluss in der gemeinsamen Anschlussliste (headless_ports), comports bleibt für Tests. Zeilen mit '# v1.10'
#   1.09  2026-12-24  Version 6.65 (Issue 241, Schritt C): Verweis auf forms/select_com_port.py
#   1.08  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.07  2026-12-21  Die Regeln detectionRules haengen an der Plattform (csv/Lichtmaschinen_prop.json 1.18, platforms[].detectionRules) statt an einer eigenen Liste; devices.detect entfaellt, eine LichtMaschine wird ueber devices.platform erkannt. Neues Feld group der Plattform (Uno gehoert zur Gruppe AM328): der erkannte Typ (Nano, ESP32, Pico) bleibt AM328. Die Geraeteauswahl ist wie vorher. Zeilen mit '# v1.07'
#   1.06  2026-12-17  Ausschluss des CH343 (1A86:55D3) gilt immer: Nano (AM328) und Uno schliessen ihn auch ohne die Einstellung ESP32-S3 Unterstuetzung aus. Vorher galt der Ausschluss nur mit der Einstellung, und ein ESP32-S3 am UART-Anschluss erschien als Nano. Die Ausschluesse mit s3 (303A) bleiben an die Einstellung gebunden (match_filter unveraendert). Zeilen mit '# v1.06'
#   1.05  2026-12-16  Neu: display_name(chip): Anzeigename der LichtMaschine aus dem Chip (ESP32S3 und ESP32S3_USB -> Pro-S3, ESP32 -> Pro), ANZEIGENAME-Tabelle. Zeilen mit '# v1.05'
#   1.04  2026-12-14  Neues Filterfeld not (Ausschluss): ein Filter passt nicht, wenn die Felder von not (Filter oder Liste von Filtern) passen. Nano und Uno schliessen den CH343 (1A86:55D3) aus, die schwachen Filter den ESP32-S3 (303A). Neu: Chip einer LichtMaschine Pro (csv/Lichtmaschinen_prop.json, Liste chips): chip_for_port, chip_for_device, load_chips; der ESP32-S3 (303A) gehoert zum Regel-Set ESP32 (LichtMaschine Pro); set_verified_chip/apply_verified: mit esptool bestaetigter Chip eines Anschlusses (Vorrang vor der USB-Kennung, ausser beim nativen USB 303A); s3_enabled/S3_PROVIDER: Einstellung ESP32-S3 Unterstuetzung (experimentell): Filter, Ausschluesse und Chips mit "s3": true gelten nur bei eingeschalteter Einstellung. Zeilen mit '# v1.04'
#   1.03  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.02  2026-11-28  Planaenderung des Entwicklers: die Schluessel von detectionRules sind Namen von Regel-Sets, auf die devices.detect verweist (zum Beispiel AM328, Uno,
#                     ESP32, Pico; Gross-/Kleinschreibung egal). rule_sets_for_port liefert die passenden Sets, devices_for_port die Lichtmaschinen, platforms_for_port deren
#                     Plattformen. Ein Set ohne verweisendes Geraet gilt weiter als Plattform, wenn es so heisst (AM328, ESP32, PICO; eingebaute Regeln, aeltere Dateien).
#                     Neu: load_links, rule_sets_for_port, devices_for_port. Zeilen mit '# v1.02'
#   1.01  2026-11-27  DEFAULT_RULES AM328: schwache Regel um 'Serielles USB-Gerät' (wie im Excel-Programm seit 07.06.25) und 'USB Serial Device' (englisches Windows) ergaenzt.
#                     Zeilen mit '# v1.01'
#   1.00  2026-11-27  Neu: Plattform eines seriellen Anschlusses aus den USB-Daten (VID, PID, Beschreibung, Hersteller, Produkt, Hardware-Kennung) nach den Regeln
#                     detectionRules in csv/Lichtmaschinen_prop.json. Ersetzt die festen Regeln in M07_COM_Port (Classify_Port, EnumComPorts, Find_Nano_Like_Device),
#                     web_serial.port_type und web_form_comport. Fehlt die Liste oder ist die Datei fehlerhaft, gelten die eingebauten Regeln (DEFAULT_RULES, Stand 5.60).
# ----------------------------------------------------------------------------------------------
"""Plattform eines seriellen Anschlusses aus den USB-Daten.

Die USB-Kennung bestimmt nur die Plattform (AM328, ESP32, PICO), nicht das genaue Geraet: Uno und Nano, Original und Clone haben dieselben USB-Chips.

Regeln (csv/Lichtmaschinen_prop.json, platforms[].detectionRules; der Name der Plattform ist der Name des Regel-Sets, devices.platform verweist darauf (v1.07), Gross-/Kleinschreibung egal;
group der Plattform = Plattform, zu der sie gehoert, zum Beispiel Uno -> AM328):
  priority  Reihenfolge, wenn mehrere Sets passen (kleiner zuerst)
  filters   Liste von Filtern. Ein Filter passt, wenn ALLE seine Felder passen; die Plattform passt, wenn EIN Filter passt.
            vid, pid  USB-Kennung hexadezimal ("2E8A") oder Liste davon
            text      Teiltext in Beschreibung, Hersteller oder Produkt (Gross-/Kleinschreibung egal), Text oder Liste (einer davon genuegt)
            hwid      Teiltext der Hardware-Kennung (zum Beispiel "VID:PID=2E8A:"), Text oder Liste
            not       Ausschluss (v1.04): ein Filter (mit denselben Feldern) oder eine Liste von Filtern; der Filter passt NICHT, wenn einer davon zu den USB-Daten passt.
                      Beispiel: {"vid": "1A86", "not": {"pid": "55D3"}} = jeder Chip von WCH ausser dem CH343.
            weak      true: schwacher Filter. Er zaehlt nur, wenn schwache Treffer erlaubt sind (weak=True) und keine Plattform mit einem normalen Filter passt.
  possible  Liste von Filtern (v1.10): die Plattform ist an diesem Anschluss möglich, aber nicht sicher (CH340 und FTDI sitzen auf Nano- und auf ESP32-Platinen). Sie ändern den Vorschlag
            (platform_for_port) nicht, nur possible_platforms.
Ein Filter ohne bekanntes Feld oder mit einem unbekannten Feld passt nie.

Aufbau:
  rule_sets_for_port(port, weak=False)   passende Regel-Sets, nach priority sortiert (v1.02)
  devices_for_port(port, weak=False)     LichtMaschinen (devices.key), deren platform auf ein passendes Set verweist (v1.02, v1.07)
  platforms_for_port(port, weak=False)   passende Plattformen, nach priority sortiert ([] wenn keine)
  platform_for_port(port, weak=False)    erste passende Plattform oder ''
  possible_platforms(port)               alle Plattformen, die an diesem USB-Chip hängen können, die wahrscheinlichste zuerst (v1.10)
  legacy_type(platform)                  bisheriger Typname: 'Nano' (AM328), 'ESP32', 'Pico'
  load_rules()                           Regeln (gelesen bei Aenderung der Datei)
"""
import json
import logging
import os

logger = logging.getLogger(__name__)

RULES_FILE = os.path.join("csv", "Lichtmaschinen_prop.json")
# FIELDS = ("vid", "pid", "text", "hwid", "weak")  # v1.04 (entfallen)
FIELDS = ("vid", "pid", "text", "hwid", "weak", "not", "s3", "bridge")  # v1.04  # v1.12

S3_PROVIDER = None  # v1.04: Funktion ohne Argument, liefert die Einstellung ESP32-S3 Unterstuetzung (webmobaledlib setzt sie); ohne Funktion (Tests, headless) gilt: an


BRIDGE_PROVIDER = None  # v1.12: Funktion ohne Argument, liefert die Einstellung "ESP32 mit CH340 oder FTDI" (webmobaledlib setzt sie); ohne Funktion (Tests, headless) gilt: an


def bridge_enabled():  # v1.12
    """Einstellung 'ESP32 mit CH340 oder FTDI bei der Suche erkennen': True, wenn possible und die Filter mit "bridge": true gelten. Scheitert die Funktion: False (wie ohne das Merkmal)."""
    if BRIDGE_PROVIDER is None:  # v1.12
        return True  # v1.12
    try:  # v1.12
        return bool(BRIDGE_PROVIDER())  # v1.12
    except Exception:                                                  # noqa: BLE001  # v1.12
        return False  # v1.12


def _switched_off(flt):  # v1.12
    """Filter oder Ausschluss gehört zu einer Einstellung, die aus ist"""
    return bool(flt.get("s3") and not s3_enabled()) or bool(flt.get("bridge") and not bridge_enabled())  # v1.12


def s3_enabled():  # v1.04
    """Einstellung ESP32-S3 Unterstuetzung (experimentell): True, wenn die ESP32-S3-Funktionen gelten. Ohne S3_PROVIDER: True; scheitert die Funktion: False (sicher: wie vor dem ESP32-S3)."""  # v1.04
    if S3_PROVIDER is None:  # v1.04
        return True  # v1.04
    try:  # v1.04
        return bool(S3_PROVIDER())  # v1.04
    except Exception:                                                  # noqa: BLE001  # v1.04
        return False  # v1.04

DEFAULT_RULES = {  # Stand 5.60: M07_COM_Port.Classify_Port, EnumComPorts, Find_Nano_Like_Device, web_serial.port_type, select_com_port._classify_group
    "PICO": {"priority": 1, "filters": [{"vid": "2E8A"}, {"vid": "239A", "pid": "813D"},
                                        {"hwid": ["VID:PID=2E8A:", "VID:PID=239A:813D", "VID_2E8A&PID_", "VID_239A&PID_813D"]}]},
    # "ESP32": {"priority": 2, "filters": [{"vid": "10C4"}, {"text": ["CP210x", "CP2102 USB to UART"]}]},  # v1.04 (entfallen)
    "ESP32": {"priority": 2, "filters": [{"vid": "10C4"}, {"text": ["CP210x", "CP2102 USB to UART"]}, {"vid": "303A", "s3": True}, {"vid": "1A86", "pid": "55D3", "s3": True},
                                         {"vid": "1A86", "pid": "55D4", "bridge": True}],  # v1.12  # v1.11: CH9102
              "possible": [{"vid": ["1A86", "0403"], "not": {"vid": "1A86", "pid": "55D3"}}, {"text": ["CH340", "CH341", "FT232", "USB2.0-Ser"]}, {"hwid": "VID:PID=0403:"}]},  # v1.11  # v1.04: 303A = ESP32-S3 am nativen USB, 1A86:55D3 = CH343 am UART-Anschluss des ESP32-S3-DevKits (auch eine LichtMaschine Pro)
    # "AM328": {"priority": 3, "filters": [{"vid": ["1A86", "0403", "2341", "2A03"]},  # v1.04 (entfallen)
    # "AM328": {"priority": 3, "filters": [{"vid": ["1A86", "0403", "2341", "2A03"], "not": {"vid": "1A86", "pid": "55D3", "s3": True}},  # v1.04 (entfallen v1.06)
    "AM328": {"priority": 3, "filters": [{"vid": ["1A86", "0403", "2341", "2A03"], "not": [{"vid": "1A86", "pid": "55D3"}, {"vid": "1A86", "pid": "55D4", "bridge": True}]},  # v1.11: auch der CH9102  # v1.06: der CH343 ist kein Nano, auch ohne Einstellung ESP32-S3
                                         {"text": ["CH340", "CH341", "Arduino", "FT232", "USB2.0-Ser"]},
                                         {"hwid": "VID:PID=0403:"},
                                         # {"text": ["USB Serial Port", "Serielles USB-Gerät", "USB Serial Device", "tty"], "weak": True}]},  # v1.01:  # v1.04 (entfallen)
                                         {"text": ["USB Serial Port", "Serielles USB-Gerät", "USB Serial Device", "tty"], "weak": True, "not": {"vid": "303A", "s3": True}}],  # v1.01:  # v1.04: Espressif (ESP32-S3) ist kein Nano
              "possible": [{"vid": "1A86", "pid": "55D4"}]},  # v1.11
                                         # (v1.01 weiter: Windows-Name eines USB-Seriell-Geraets ohne eigenen Treiber (deutsch, englisch)
}

LEGACY_TYPES = {"AM328": "Nano", "ESP32": "ESP32", "PICO": "Pico"}

DEFAULT_CHIPS = {"ESP32S3_USB": {"filters": [{"vid": "303A"}], "s3": True},  # v1.04: ESP32-S3 am nativen USB (Serial ueber USB)
                 "ESP32S3": {"filters": [{"vid": "1A86", "pid": "55D3"}], "s3": True},  # v1.04: ESP32-S3 am UART-Anschluss (CH343)
                 # v1.04: Chip der LichtMaschine Pro nach den USB-Daten (csv/Lichtmaschinen_prop.json, Liste chips)
                 "ESP32": {"filters": [{"vid": "10C4"}, {"text": ["CP210x", "CP2102 USB to UART"]}]}}  # v1.04

_cache = {"path": None, "mtime": None, "rules": None, "links": None}  # v1.02: links = Set (klein) -> [(key, Plattform)] aus devices.platform (v1.07; vorher devices.detect)


def _base_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _as_list(value):
    if value is None:
        return []
    return list(value) if isinstance(value, (list, tuple)) else [value]


def _hex(value):
    """'2E8A', '0x2E8A' oder 11914 -> 11914; ungueltig -> None"""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    try:
        return int(str(value).strip(), 16)
    except (TypeError, ValueError):
        return None


def normalize_rules(raw):
    """Regeln pruefen und vereinheitlichen: {Plattform: {"priority": int, "filters": [Filter]}}. Eintraege, die mit '_' beginnen, sind Hinweise."""
    out = {}
    for plat, ent in (raw or {}).items():
        if str(plat).startswith("_") or not isinstance(ent, dict):
            continue
        filters = [f for f in _as_list(ent.get("filters")) if isinstance(f, dict)]
        try:
            prio = int(ent.get("priority", 99))
        except (TypeError, ValueError):
            prio = 99
        # out[str(plat).strip()] = {"priority": prio, "filters": filters}  # v1.11 (entfallen)
        out[str(plat).strip()] = {"priority": prio, "filters": filters, "possible": [f for f in _as_list(ent.get("possible")) if isinstance(f, dict)]}  # v1.11
    return out


def load_rules(base_dir=None):
    """detectionRules der Plattformen aus csv/Lichtmaschinen_prop.json (neu gelesen, wenn sich die Datei aendert). Fehlen sie oder ist die Datei fehlerhaft: DEFAULT_RULES."""  # v1.07
    path = os.path.join(base_dir or _base_dir(), RULES_FILE)
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = None
    if _cache["rules"] is not None and _cache["path"] == path and _cache["mtime"] == mtime:
        return _cache["rules"]
    rules = None
    links = {}  # v1.02
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        # rules = normalize_rules(data.get("detectionRules")) or None  # v1.07 (entfallen)
        plats = [p for p in (data.get("platforms") or []) if isinstance(p, dict) and str(p.get("platform", "") or "").strip()]  # v1.07: die Regeln stehen bei der Plattform
        rules = normalize_rules({str(p["platform"]).strip(): p["detectionRules"] for p in plats if isinstance(p.get("detectionRules"), dict)}) or None  # v1.07
        groups = {str(p["platform"]).strip().lower(): (str(p.get("group", "") or "").strip() or str(p["platform"]).strip()).upper() for p in plats}  # v1.07: Gruppe der Plattform (Uno -> AM328)
        for d in data.get("devices", []) or []:  # v1.02: Verweise devices.platform -> Regel-Set (Plattform)  # v1.07
            # if isinstance(d, dict) and str(d.get("detect", "") or "").strip() and d.get("key"):  # v1.02 (entfallen)  # v1.07 (entfallen)
            #     links.setdefault(str(d["detect"]).strip().lower(), []).append((str(d["key"]), str(d.get("platform", "") or "").strip().upper()))  # v1.02 (entfallen)  # v1.07 (entfallen)
            plat = str(d.get("platform", "") or "").strip() if isinstance(d, dict) else ""  # v1.07
            if plat and d.get("key") and str(d.get("type", "lichtmaschine") or "lichtmaschine").lower() == "lichtmaschine":  # v1.07: nur LichtMaschinen werden am USB erkannt
                links.setdefault(plat.lower(), []).append((str(d["key"]), groups.get(plat.lower(), plat.upper())))  # v1.07: Plattform des Geraets = Gruppe seiner Plattform
        if rules is None:
            logger.info("%s: keine detectionRules der Plattformen, eingebaute Regeln benutzt", RULES_FILE)  # v1.07
    except Exception:                                                  # noqa: BLE001
        logger.warning("%s nicht gelesen (detectionRules), eingebaute Regeln benutzt", RULES_FILE, exc_info=True)
    if rules is None:
        rules = normalize_rules(DEFAULT_RULES)
    _cache.update(path=path, mtime=mtime, rules=rules, links=links)  # v1.02
    return rules


def load_links(base_dir=None):  # v1.02
    """Verweise aus devices.platform: {Name des Sets = der Plattform (klein): [(key, Gruppe der Plattform)]} (zusammen mit den Regeln gelesen)"""  # v1.02  # v1.07
    load_rules(base_dir)  # v1.02
    return _cache["links"] or {}  # v1.02


def port_data(port):
    """USB-Daten eines Anschlusses (pyserial ListPortInfo oder aehnlich): vid, pid (int oder None), text (Beschreibung, Hersteller, Produkt), hwid (gross)"""
    text = " ".join(str(getattr(port, n, "") or "") for n in ("description", "manufacturer", "product"))
    return {"vid": getattr(port, "vid", None), "pid": getattr(port, "pid", None), "text": text.lower(),
            "hwid": str(getattr(port, "hwid", "") or "").upper()}


def match_filter(flt, data):
    """Passt ein Filter (alle Felder) zu den USB-Daten (port_data)?"""
    # keys = [k for k in flt if k != "weak"]  # v1.04 (entfallen)
    keys = [k for k in flt if k not in ("weak", "not", "s3", "bridge")]  # v1.04: not und s3 sind keine Felder, die passen muessen
    if not keys or any(k not in FIELDS for k in keys):
        return False
    for excl in _as_list(flt.get("not")):  # v1.04: Ausschluss: passt einer der Filter von not, passt dieser Filter nicht
        if isinstance(excl, dict) and not _switched_off(excl) and match_filter(excl, data):  # v1.12  # v1.04  # v1.06: bleibt; der CH343-Ausschluss hat kein s3 mehr und gilt damit immer, der Ausschluss des 303A (s3) weiter nur mit der Einstellung
            return False  # v1.04
    for key in keys:
        values = _as_list(flt[key])
        if key in ("vid", "pid"):
            wanted = {v for v in (_hex(x) for x in values) if v is not None}
            if data[key] is None or data[key] not in wanted:
                return False
        elif key == "text":
            if not any(str(v).lower() in data["text"] for v in values if str(v)):
                return False
        elif key == "hwid":
            if not any(str(v).upper() in data["hwid"] for v in values if str(v)):
                return False
    return True


def rule_sets_for_port(port, weak=False, rules=None, base_dir=None):  # v1.02 (Inhalt wie bisher platforms_for_port)
    """Regel-Sets, die zum Anschluss passen, nach priority sortiert. weak=True: ohne normalen Treffer zaehlen auch schwache Filter."""  # v1.02
    rules = rules if rules is not None else load_rules(base_dir)
    data = port_data(port)
    strong, weak_hits = [], []
    for plat, ent in rules.items():
        for flt in ent["filters"]:
            if _switched_off(flt):  # v1.12  # v1.04: Filter fuer den ESP32-S3 nur mit eingeschalteter Einstellung
                continue  # v1.04
            if match_filter(flt, data):
                (weak_hits if flt.get("weak") else strong).append(plat)
                if not flt.get("weak"):
                    break
    hits = strong or (weak_hits if weak else [])
    order = sorted(set(hits), key=lambda p: (rules[p]["priority"], p))
    return order


def devices_for_port(port, weak=False, rules=None, base_dir=None, links=None):  # v1.02
    """LichtMaschinen (devices.key), deren platform auf ein passendes Regel-Set verweist; Reihenfolge nach priority der Sets"""  # v1.02  # v5.74  # v1.07
    links = links if links is not None else load_links(base_dir)  # v1.02
    out = []  # v1.02
    for s in rule_sets_for_port(port, weak=weak, rules=rules, base_dir=base_dir):  # v1.02
        for key, _plat in links.get(s.lower(), []):  # v1.02
            if key not in out:  # v1.02
                out.append(key)  # v1.02
    return out  # v1.02


def platforms_for_port(port, weak=False, rules=None, base_dir=None, links=None):  # v1.02: ueber devices.detect
    """Plattformen der passenden Regel-Sets, nach priority sortiert: die Gruppen der Plattformen der LichtMaschinen, deren platform auf das Set verweist (Uno: AM328); ein Set ohne Verweis gilt als
    Plattform, wenn es so heisst (AM328, ESP32, PICO). weak=True: ohne normalen Treffer zaehlen auch schwache Filter."""  # v1.02
    links = links if links is not None else load_links(base_dir)  # v1.02
    out = []  # v1.02
    for s in rule_sets_for_port(port, weak=weak, rules=rules, base_dir=base_dir):  # v1.02
        plats = [p for _k, p in links.get(s.lower(), []) if p] or ([s.upper()] if s.upper() in LEGACY_TYPES else [])  # v1.02
        for p in plats:  # v1.02
            if p not in out:  # v1.02
                out.append(p)  # v1.02
    return out  # v1.02


def platform_for_port(port, weak=False, rules=None, base_dir=None):
    """Erste passende Plattform oder ''"""
    plats = platforms_for_port(port, weak=weak, rules=rules, base_dir=base_dir)
    return plats[0] if plats else ""


def possible_platforms(port, rules=None, base_dir=None):  # v1.11
    """Alle Plattformen, die an diesem USB-Chip hängen können, die wahrscheinlichste zuerst: CH340, CH341, FTDI -> ['AM328', 'ESP32'], CP210x -> ['ESP32'], Pico -> ['PICO'].
    Nur die USB-Daten zählen; was wirklich angeschlossen ist, sagt die Antwort der Firmware. Schwache Filter zählen nicht."""
    rules = rules if rules is not None else load_rules(base_dir)
    out = platforms_for_port(port, rules=rules, base_dir=base_dir)
    data = port_data(port)
    for plat in sorted(rules, key=lambda p: (rules[p]["priority"], p)):
        if bridge_enabled() and plat.upper() in LEGACY_TYPES and plat.upper() not in out and any(match_filter(f, data) for f in rules[plat].get("possible", ())):  # v1.12
            out.append(plat.upper())
    known = detected_platform(data.get("device") or getattr(port, "device", ""))  # v1.11: erkannt ist erkannt
    if known and known in out:  # v1.11
        return [known]  # v1.11
    return out


def load_chips(base_dir=None):  # v1.04
    """Chips aus csv/Lichtmaschinen_prop.json (Liste chips: {Name: {"filters": [...]}}, Eintraege mit _ am Anfang sind Hinweise); fehlt die Liste: DEFAULT_CHIPS"""  # v1.04
    path = os.path.join(base_dir or _base_dir(), RULES_FILE)  # v1.04
    raw = None  # v1.04
    try:  # v1.04
        with open(path, "r", encoding="utf-8") as fh:  # v1.04
            raw = json.load(fh).get("chips")  # v1.04
    except Exception:                                                  # noqa: BLE001  # v1.04
        logger.debug("%s nicht gelesen (chips), eingebaute Chips benutzt", RULES_FILE, exc_info=True)  # v1.04
    chips = {}  # v1.04
    for name, ent in (raw if isinstance(raw, dict) else DEFAULT_CHIPS).items():  # v1.04
        if not str(name).startswith("_") and isinstance(ent, dict) and not (ent.get("s3") and not s3_enabled()):  # v1.04: Chips fuer den ESP32-S3 nur mit eingeschalteter Einstellung
            chips[str(name).strip()] = [f for f in _as_list(ent.get("filters")) if isinstance(f, dict)]  # v1.04
    return chips or {k: v["filters"] for k, v in DEFAULT_CHIPS.items()}  # v1.04


def chip_for_port(port, base_dir=None):  # v1.04
    """Chip der LichtMaschine Pro an diesem Anschluss nach den USB-Daten (zum Beispiel ESP32S3 bei 303A, ESP32 beim CP210x); '' wenn unbekannt (zum Beispiel eine USB-UART-Bruecke CH340/CH343)"""  # v1.04
    data = port_data(port)  # v1.04
    for chip, filters in load_chips(base_dir).items():  # v1.04
        if any(match_filter(flt, data) for flt in filters):  # v1.04
            return chip  # v1.04
    return ""  # v1.04


VERIFIED = {}  # v1.04: Anschluss (gross) -> mit esptool bestaetigter Chip (ESP32 oder ESP32S3) fuer diesen Programmlauf
ASSUMED = set()  # v1.11: Anschlüsse aus VERIFIED, die nur der Anwender bestätigt hat
CHIP_CHECKED = set()  # v1.11: Anschlüsse (groß), an denen esptool den Chip schon geprüft hat (web_serial.chip_check_needed)
_SIGNATURES = {}  # v1.11: Anschluss (groß) -> USB-Daten des Geräts, zu dem der Chip bestätigt wurde


def usb_signature(port):  # v1.11
    """USB-Daten, an denen ein anderes Gerät unter demselben Anschlussnamen auffällt. Viele USB-Wandler haben keine eigene Seriennummer: sicher ist nur das Abziehen."""  # v1.11
    return tuple(getattr(port, name, None) for name in ("vid", "pid", "serial_number", "location"))  # v1.11


def is_stale(key, signature, present) -> bool:  # v1.11
    """Gilt Gemerktes zum Anschluss key nicht mehr? present: {Anschluss (groß): usb_signature} aller vorhandenen Anschlüsse.
    WLAN-Adressen und Links (/dev/serial/...) stehen nie in der Liste und bleiben."""  # v1.11
    if key.startswith(("IP:", "/DEV/SERIAL/")):  # v1.11
        return False  # v1.11
    return key not in present or signature not in (None, present[key])  # v1.11


def forget_stale(present):  # v1.11
    """Bestätigten Chip und esptool-Prüfung zu Anschlüssen vergessen, die es nicht mehr gibt oder an denen ein anderes Gerät steckt"""  # v1.11
    for key in set(VERIFIED) | set(CHIP_CHECKED):  # v1.11
        if is_stale(key, _SIGNATURES.get(key), present):  # v1.11
            VERIFIED.pop(key, None)  # v1.11
            CHIP_CHECKED.discard(key)  # v1.11
            ASSUMED.discard(key)  # v1.11
            _SIGNATURES.pop(key, None)  # v1.11


def set_verified_chip(device, chip, assumed=False):  # v1.04  # v1.11: assumed
    """Chip eines Anschlusses für diesen Programmlauf merken: 'ESP32', 'ESP32S3' (esptool, ~MLLINFO) oder 'AM328' (Bootloader eines Nano); leer oder None löscht den Eintrag.
    assumed=True: nicht erkannt, sondern vom Anwender so bestätigt; der Chip gilt, die Plattform des Anschlusses bleibt offen (detected_platform)"""  # v1.11
    key = str(device or "").strip().upper()  # v1.04
    ASSUMED.discard(key)  # v1.11
    if chip in ("ESP32", "ESP32S3", "AM328"):  # v1.04
        from headless import headless_ports as HP  # erst hier: headless_ports importiert dieses Modul  # v1.11
        found = HP.find_port(key)  # v1.11: vor dem Eintragen: das Lesen der Liste vergisst Veraltetes
        _SIGNATURES[key] = usb_signature(found) if found is not None else None  # v1.11
        VERIFIED[key] = chip  # v1.04
        if assumed:  # v1.11
            ASSUMED.add(key)  # v1.11
    else:  # v1.04
        VERIFIED.pop(key, None)  # v1.04


def detected_platform(device) -> str:  # v1.11
    """Am Gerät selbst erkannte Plattform des Anschlusses: 'AM328', 'ESP32' oder '' (nicht erkannt oder nur vom Anwender bestätigt)"""
    key = str(device or "").strip().upper()  # v1.11
    chip = "" if key in ASSUMED else VERIFIED.get(key, "")  # v1.11
    return {"ESP32S3": "ESP32"}.get(chip, chip)  # v1.11


def is_nano(device) -> bool:  # v1.11
    """Hat an diesem Anschluss in diesem Programmlauf der Bootloader eines Nano geantwortet?"""
    return detected_platform(device) == "AM328"  # v1.11


def apply_verified(device, rule_chip):  # v1.04
    """Chip eines Anschlusses unter Beruecksichtigung der esptool-Pruefung: der bestaetigte Chip gilt statt des Ergebnisses der USB-Kennung. Ausnahme: ESP32S3_USB (nativer USB-Stecker, 303A)
    bleibt, denn dort entscheidet der Stecker (gesperrt), nicht der Chip."""  # v1.04
    verified = VERIFIED.get(str(device or "").upper(), "")  # v1.04
    if verified not in ("", "AM328") and rule_chip != "ESP32S3_USB" and s3_enabled():  # v1.04  # v1.11
        return verified  # v1.04
    return rule_chip  # v1.04


def chip_for_device(device, base_dir=None, comports=None):  # v1.04
    """chip_for_port zum Namen eines Anschlusses (COM24, /dev/ttyACM0), mit der esptool-Pruefung (apply_verified); '' wenn der Anschluss nicht gefunden wird. comports: Funktion, die die Anschlussliste liefert (Standard: pyserial)"""  # v1.04
    try:  # v1.04
        # if comports is None:  # v1.04  # v1.10 (entfallen)
            # from serial.tools import list_ports  # v1.04  # v1.10 (entfallen)
            # comports = list_ports.comports  # v1.04  # v1.10 (entfallen)
        # for cp in comports(include_links=False):  # v1.04  # v1.10 (entfallen)
        if comports is None:  # v1.10
            from headless import headless_ports as HP  # erst hier: headless_ports importiert dieses Modul  # v1.10
            found = HP.find_port(device)  # v1.10
            ports = [found] if found is not None else []  # v1.10
        else:  # v1.10
            ports = comports(include_links=False)  # v1.10
        for cp in ports:  # v1.10
            if str(cp.device).upper() == str(device).upper():  # v1.04
                return apply_verified(cp.device, chip_for_port(cp, base_dir))  # v1.04
    except Exception:                                                  # noqa: BLE001  # v1.04
        logger.debug("Chip von %s nicht ermittelt", device, exc_info=True)  # v1.04
    return ""  # v1.04


ANZEIGENAME = {"ESP32S3": "Pro-S3", "ESP32S3_USB": "Pro-S3", "ESP32": "Pro"}  # v1.05: Chip -> Name in Statusmeldungen ('Verbunden mit Pro-S3/COM25')


def display_name(chip, fallback=""):  # v1.05
    """Anzeigename der LichtMaschine zum Chip (chip_for_device): 'Pro-S3' fuer den ESP32-S3, 'Pro' fuer den ESP32. Unbekannter oder leerer Chip: fallback"""  # v1.05
    return ANZEIGENAME.get(str(chip or "").upper(), fallback)  # v1.05


def legacy_type(platform):
    """Bisheriger Typname der Anschlusserkennung: AM328 -> 'Nano', ESP32 -> 'ESP32', PICO -> 'Pico'; sonst ''"""
    return LEGACY_TYPES.get(str(platform or "").upper(), "")
