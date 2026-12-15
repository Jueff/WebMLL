# Datei-Version: 1.01 (2026-12-15) - arbeitsbereich.py
# ----------------------------------------------------------------------------------------------
# Name:           arbeitsbereich.py
# Path:           arbeitsbereich.py
# Version:        1.01
# Last Update:    2026-12-15
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-15  Die WLAN/OTA-Vorgabe des ESP32 (esp32_wlan_vorgabe.json) gehoert zum Bereich: wird beim Duplizieren und Exportieren
#                     mitgenommen (Issue 191). Zeilen mit '# v1.01'
#   1.00  2026-12-12  Neu: MLL-Arbeitsbereiche (Wunsch eines Anwenders: mehrere unabhaengige Anlagenteile mit je eigener LichtMaschine,
#                     bisher je eine Excel-Datei). Anlegen, Duplizieren, Umbenennen, Loeschen, Wechseln, Export und Import als .MLL_WAF
# ----------------------------------------------------------------------------------------------
"""MLL-Arbeitsbereiche: getrennte Anlagendaten fuer mehrere unabhaengige Anlagenteile.

Ein Arbeitsbereich enthaelt nur die Anlagendaten: die Tabellen (Arbeitsmappen <Praefix>_<Arbeitsmappe>.json), die Bilder des Pattern
Configurators (pattern_pictures), die Sicherungen (Inkrementell speichern) und die Daten des Tabellenabgleichs. Alles andere gehoert zum
Rechner und bleibt fuer alle Bereiche gleich: Programm Einstellungen, Erweiterungen, Passwort, Netzzugriff, Protokolle, Update.

Ordner:
    Standard        der Datenordner selbst (userdata.data_dir()), wie bisher
    <Name>          <Datenordner>/Arbeitsbereiche/<Name>
    geloeschte      <Datenordner>/Arbeitsbereiche/_geloescht/<Name>_<Zeit>.MLL_WAF (Sicherung vor dem Loeschen)
Der aktive Bereich steht in <Datenordner>/arbeitsbereich_aktiv.json und gilt ab dem naechsten Start. Beim Start legt start() den Bereich
fuer die ganze Laufzeit fest (current_name, current_dir), ein Wechsel startet das Programm neu.

Nur Standardbibliothek und userdata: die Funktionen laufen auch ohne Oberflaeche (Tests).
"""
from __future__ import annotations

import io
import json
import logging
import os
import re
import shutil
import socket
import time
import zipfile

import userdata

logger = logging.getLogger(__name__)

STANDARD = "Standard"
AREAS_DIR = "Arbeitsbereiche"
ACTIVE_FILE = "arbeitsbereich_aktiv.json"
INFO_FILE = "arbeitsbereich.json"
TRASH_DIR = "_geloescht"
EXTENSION = ".MLL_WAF"
FORMAT = "MobaLedLib-Arbeitsbereich"
MANIFEST = "mll_arbeitsbereich.json"
BACKUP_DIR = "Sicherungen"
AREA_DIRS = ("pattern_pictures",)                 # Ordner, die zum Bereich gehoeren (Sicherungen nur auf Wunsch)
# AREA_FILE_PREFIXES = ("tabellenabgleich",)       # Dateien des Tabellenabgleichs (web_table_sync)  # v1.01 (entfallen)
AREA_FILE_PREFIXES = ("tabellenabgleich", "esp32_wlan_vorgabe")  # Tabellenabgleich (web_table_sync), WLAN/OTA-Vorgabe des ESP32 (headless_esp32_ota)  # v1.01
MAX_NAME = 60
MAX_TOTAL = 500 * 1024 * 1024                    # Obergrenze fuer den entpackten Inhalt einer .MLL_WAF
_BAD_CHARS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')
_RESERVED = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}

# Meldungen auf Deutsch; die Oberflaeche uebersetzt sie mit tr() (Zeilen in csv/Web_Languages.csv)
MSG_EMPTY = "Bitte einen Namen eingeben."
MSG_TOO_LONG = "Der Name ist zu lang (höchstens 60 Zeichen)."
MSG_BAD_CHARS = 'Der Name darf diese Zeichen nicht enthalten: \\ / : * ? " < > |'
MSG_RESERVED = "Dieser Name ist nicht erlaubt."
MSG_EXISTS = "Einen Arbeitsbereich mit diesem Namen gibt es schon."
MSG_STANDARD = "Der Arbeitsbereich Standard kann nicht umbenannt oder gelöscht werden."
MSG_ACTIVE = "Der aktive Arbeitsbereich kann nicht umbenannt oder gelöscht werden. Bitte vorher in einen anderen Bereich wechseln."
MSG_MISSING = "Den Arbeitsbereich gibt es nicht."

_current: dict = {"name": None, "dir": None}


# ---------------------------------------------------------------------------------------------- Ordner
def areas_root() -> str:
    return os.path.join(userdata.data_dir(), AREAS_DIR)


def is_standard(name: str | None) -> bool:
    return not name or str(name).strip().casefold() == STANDARD.casefold()


def folder(name: str | None) -> str:
    """Ordner eines Bereichs (Standard: der Datenordner)"""
    if is_standard(name):
        return userdata.data_dir()
    return os.path.join(areas_root(), str(name).strip())


def exists(name: str | None) -> bool:
    return is_standard(name) or _find(name) is not None


def _find(name: str | None) -> str | None:
    """Genauer Name des vorhandenen Bereichs (Gross/Klein egal), sonst None"""
    if is_standard(name):
        return STANDARD
    want = str(name or "").strip().casefold()
    for n in _names():
        if n.casefold() == want:
            return n
    return None


def _names() -> list:
    root = areas_root()
    try:
        entries = os.listdir(root)
    except OSError:
        return []
    return sorted((e for e in entries if not e.startswith((".", "_")) and os.path.isdir(os.path.join(root, e))), key=str.casefold)


# ---------------------------------------------------------------------------------------------- aktiver Bereich
def active_name() -> str:
    """Bereich laut arbeitsbereich_aktiv.json (gilt ab dem naechsten Start). Fehlt der Ordner: Standard"""
    try:
        with open(os.path.join(userdata.data_dir(), ACTIVE_FILE), "r", encoding="utf-8") as fh:
            name = str((json.load(fh) or {}).get("aktiv") or "").strip()
    except (OSError, ValueError, AttributeError):
        return STANDARD
    found = _find(name)
    if found is None:
        logger.warning("Arbeitsbereich %s nicht gefunden (Ordner fehlt): Standard wird benutzt", name)
        return STANDARD
    return found


def set_active(name: str) -> str:
    """Bereich fuer den naechsten Start festlegen. Rueckgabe: der genaue Name"""
    found = _find(name)
    if found is None:
        raise ValueError(MSG_MISSING)
    path = os.path.join(userdata.data_dir(), ACTIVE_FILE)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump({"aktiv": found, "geaendert": time.strftime("%Y-%m-%d %H:%M:%S")}, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
    logger.info("Arbeitsbereich fuer den naechsten Start: %s", found)
    return found


def start() -> str:
    """Beim Programmstart: aktiven Bereich festlegen und seinen Ordner anlegen. Rueckgabe: Ordner der Anlagendaten"""
    name = active_name()
    path = folder(name)
    try:
        os.makedirs(path, exist_ok=True)
    except OSError:
        logger.exception("Ordner des Arbeitsbereichs %s nicht nutzbar: Standard wird benutzt", name)
        name, path = STANDARD, userdata.data_dir()
    _current.update(name=name, dir=path)
    logger.info("Arbeitsbereich %s, Ordner %s", name, path)
    return path


def current_name() -> str:
    """Bereich dieser Laufzeit (nach start()); vorher der Bereich laut Datei"""
    return _current["name"] or active_name()


def current_dir() -> str:
    return _current["dir"] or folder(current_name())


# ---------------------------------------------------------------------------------------------- Namen
def validate_name(name: str, current: str | None = None) -> str | None:
    """None: Name in Ordnung, sonst die Meldung (deutsch). current: bisheriger Name beim Umbenennen"""
    name = str(name or "").strip()
    if not name:
        return MSG_EMPTY
    if len(name) > MAX_NAME:
        return MSG_TOO_LONG
    if _BAD_CHARS.search(name):
        return MSG_BAD_CHARS
    if name.startswith((".", "_")) or name.endswith(".") or name.split(".")[0].upper() in _RESERVED:
        return MSG_RESERVED
    if is_standard(name):
        return MSG_EXISTS
    found = _find(name)
    if found is not None and not (current and found.casefold() == str(current).strip().casefold()):
        return MSG_EXISTS
    return None


def suggest_name(base: str) -> str:
    """Freier Name: base, sonst 'base 2', 'base 3' ..."""
    base = _BAD_CHARS.sub("", str(base or "").strip()).strip(" ._")[:MAX_NAME - 4] or "Bereich"
    if validate_name(base) is None:
        return base
    for i in range(2, 1000):
        cand = f"{base} {i}"
        if validate_name(cand) is None:
            return cand
    return base + time.strftime(" %H%M%S")


# ---------------------------------------------------------------------------------------------- Liste
def _read_info(path: str) -> dict:
    try:
        with open(os.path.join(path, INFO_FILE), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_info(path: str, info: dict) -> None:
    with open(os.path.join(path, INFO_FILE), "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=1)


def list_areas() -> list:
    """[{name, folder, created, description, current, next}] Standard zuerst. current: Bereich dieser Laufzeit, next: ab dem naechsten Start"""
    cur, nxt = current_name().casefold(), active_name().casefold()
    rows = []
    for name in [STANDARD] + _names():
        path = folder(name)
        info = _read_info(path) if not is_standard(name) else {}
        rows.append({"name": name, "folder": path, "created": info.get("angelegt", ""), "description": info.get("beschreibung", ""),
                     "current": name.casefold() == cur, "next": name.casefold() == nxt})
    return rows


def set_description(name: str, text: str) -> None:
    found = _find(name)
    if found is None or is_standard(found):
        return
    path = folder(found)
    info = _read_info(path)
    info["beschreibung"] = str(text or "").strip()
    _write_info(path, info)


# ---------------------------------------------------------------------------------------------- Dateien eines Bereichs
def area_files(path: str, table_prefix: str, with_backups: bool = False) -> list:
    """Dateien der Anlagendaten im Ordner path (relativ, mit '/'): Tabellen <table_prefix>_*.json, Tabellenabgleich, pattern_pictures,
    auf Wunsch die Sicherungen. Im Ordner Standard liegen auch die Dateien des Rechners: sie werden hier nicht erfasst."""
    files = []
    try:
        entries = sorted(os.listdir(path))
    except OSError:
        return files
    for e in entries:
        full = os.path.join(path, e)
        if not os.path.isfile(full) or e.endswith((".tmp", ".autosave.json", ".discarded.json")):   # Zwischenstaende gehoeren nicht dazu
            continue
        if (table_prefix and e.startswith(table_prefix + "_") and e.endswith(".json")) or e.startswith(AREA_FILE_PREFIXES) or e == INFO_FILE:
            files.append(e)
    dirs = list(AREA_DIRS) + ([BACKUP_DIR] if with_backups else [])
    for d in dirs:
        base = os.path.join(path, d)
        for dp, _dn, fn in os.walk(base):
            for f in sorted(fn):
                files.append(os.path.relpath(os.path.join(dp, f), path).replace("\\", "/"))
    return files


def _copy_files(src: str, dst: str, files: list) -> None:
    for rel in files:
        target = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(os.path.join(src, rel), target)


# ---------------------------------------------------------------------------------------------- Anlegen, Umbenennen, Loeschen
def create(name: str, copy_from: str | None = None, table_prefix: str = "", description: str = "") -> str:
    """Neuen Bereich anlegen: leer (wie eine Neuinstallation) oder als Kopie von copy_from (ohne Sicherungen). Rueckgabe: genauer Name"""
    error = validate_name(name)
    if error:
        raise ValueError(error)
    name = str(name).strip()
    path = folder(name)
    os.makedirs(path, exist_ok=False)
    try:
        if copy_from is not None:
            src_name = _find(copy_from)
            if src_name is None:
                raise ValueError(MSG_MISSING)
            src = folder(src_name)
            files = [f for f in area_files(src, table_prefix) if f != INFO_FILE]
            _copy_files(src, path, files)
            if not description:
                description = _read_info(src).get("beschreibung", "") if not is_standard(src_name) else ""
        _write_info(path, {"name": name, "angelegt": time.strftime("%Y-%m-%d %H:%M"), "beschreibung": description,
                           "kopie_von": _find(copy_from) if copy_from is not None else ""})
    except Exception:
        shutil.rmtree(path, ignore_errors=True)
        raise
    logger.info("Arbeitsbereich angelegt: %s%s", name, f" (Kopie von {copy_from})" if copy_from is not None else "")
    return name


def _check_changeable(name: str) -> str:
    found = _find(name)
    if found is None:
        raise ValueError(MSG_MISSING)
    if is_standard(found):
        raise ValueError(MSG_STANDARD)
    if found.casefold() in (current_name().casefold(), active_name().casefold()):
        raise ValueError(MSG_ACTIVE)
    return found


def rename(old: str, new: str) -> str:
    found = _check_changeable(old)
    error = validate_name(new, current=found)
    if error:
        raise ValueError(error)
    new = str(new).strip()
    if new == found:
        return found
    src, dst = folder(found), folder(new)
    if found.casefold() == new.casefold():                 # nur Gross/Klein: unter Windows ueber einen Zwischennamen
        tmp = dst + ".umbenennen"
        os.rename(src, tmp)
        os.rename(tmp, dst)
    else:
        os.rename(src, dst)
    info = _read_info(dst)
    info["name"] = new
    _write_info(dst, info)
    logger.info("Arbeitsbereich umbenannt: %s -> %s", found, new)
    return new


def delete(name: str, table_prefix: str = "", version: str = "") -> str:
    """Bereich loeschen. Vorher wird er vollstaendig (mit Sicherungen) als .MLL_WAF in Arbeitsbereiche/_geloescht gesichert.
    Rueckgabe: Pfad dieser Sicherung"""
    found = _check_changeable(name)
    trash = os.path.join(areas_root(), TRASH_DIR)
    os.makedirs(trash, exist_ok=True)
    data, _files = export_zip(found, table_prefix, version, with_backups=True)
    backup = os.path.join(trash, f"{found}_{time.strftime('%Y-%m-%d_%H%M%S')}{EXTENSION}")
    with open(backup, "wb") as fh:
        fh.write(data)
    shutil.rmtree(folder(found))
    logger.info("Arbeitsbereich geloescht: %s (Sicherung %s)", found, backup)
    return backup


# ---------------------------------------------------------------------------------------------- Export und Import (.MLL_WAF)
def export_zip(name: str, table_prefix: str, version: str = "", with_backups: bool = False, source_dir: str | None = None) -> tuple:
    """Bereich als ZIP (.MLL_WAF). source_dir: Ordner mit dem aktuellen Stand (statt des Bereichsordners, zum Beispiel eine
    Momentaufnahme des laufenden Bereichs). Rueckgabe: (Inhalt, Liste der Dateien)"""
    found = _find(name)
    if found is None:
        raise ValueError(MSG_MISSING)
    info = _read_info(folder(found)) if not is_standard(found) else {}
    path = source_dir or folder(found)
    files = [f for f in area_files(path, table_prefix, with_backups) if f != INFO_FILE]
    manifest = {"format": FORMAT, "name": found, "version": version, "date": time.strftime("%Y-%m-%d %H:%M:%S"),
                "computer": socket.gethostname(), "table_prefix": table_prefix, "description": info.get("beschreibung", ""),
                "backups": bool(with_backups), "files": files}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(MANIFEST, json.dumps(manifest, indent=1, ensure_ascii=False))
        for rel in files:
            z.write(os.path.join(path, rel), rel)
    return buf.getvalue(), files


def _safe_name(name: str) -> bool:
    return bool(name) and not name.startswith("/") and "\\" not in name and ".." not in name.split("/") and ":" not in name


def inspect_zip(data: bytes) -> dict:
    """Prueft eine .MLL_WAF und gibt das Manifest zurueck (mit count). ValueError mit verstaendlicher Meldung"""
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as ex:
        raise ValueError("Das ist keine Datei eines Arbeitsbereichs (.MLL_WAF).") from ex
    with z:
        names = z.namelist()
        if MANIFEST not in names:
            raise ValueError("Das ist keine Datei eines Arbeitsbereichs (.MLL_WAF).")
        try:
            manifest = json.loads(z.read(MANIFEST).decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as ex:
            raise ValueError("Die Angaben in der Datei sind nicht lesbar.") from ex
        if not isinstance(manifest, dict) or manifest.get("format") != FORMAT:
            raise ValueError("Das ist keine Datei eines Arbeitsbereichs (.MLL_WAF).")
        total = 0
        for info in z.infolist():
            if info.is_dir():
                continue
            if not _safe_name(info.filename):
                logger.warning("Arbeitsbereich-Datei: unzulaessiger Dateiname %s", info.filename)
                raise ValueError("Die Datei enthält einen unzulässigen Dateinamen.")
            total += info.file_size
        if total > MAX_TOTAL:
            raise ValueError("Die Datei ist zu groß.")
    manifest["count"] = len([n for n in names if not n.endswith("/") and n != MANIFEST])
    return manifest


def import_zip(data: bytes, name: str, table_prefix: str) -> str:
    """Neuen Bereich name aus einer .MLL_WAF anlegen (ein vorhandener Bereich wird nie ueberschrieben). Tabellen mit anderem Namensanfang
    werden auf table_prefix umbenannt. Rueckgabe: genauer Name"""
    manifest = inspect_zip(data)
    error = validate_name(name)
    if error:
        raise ValueError(error)
    name = str(name).strip()
    path = folder(name)
    os.makedirs(path, exist_ok=False)
    old_prefix = str(manifest.get("table_prefix") or "")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for info in z.infolist():
                rel = info.filename
                if info.is_dir() or rel == MANIFEST or rel == INFO_FILE:
                    continue
                if old_prefix and table_prefix and old_prefix != table_prefix and "/" not in rel and rel.startswith(old_prefix + "_"):
                    rel = table_prefix + rel[len(old_prefix):]
                target = os.path.join(path, rel)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with z.open(info) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
        _write_info(path, {"name": name, "angelegt": time.strftime("%Y-%m-%d %H:%M"), "beschreibung": str(manifest.get("description") or ""),
                           "importiert_von": f"{manifest.get('name', '?')} ({manifest.get('computer', '?')}, {manifest.get('date', '?')})"})
    except Exception:
        shutil.rmtree(path, ignore_errors=True)
        raise
    logger.info("Arbeitsbereich importiert: %s aus %s", name, manifest.get("name"))
    return name


def export_filename(name: str) -> str:
    safe = re.sub(r"[^\w\-]+", "_", str(name)).strip("_") or "Arbeitsbereich"
    return f"Arbeitsbereich_{safe}_{time.strftime('%Y-%m-%d_%H%M')}{EXTENSION}"
