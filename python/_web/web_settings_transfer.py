# Datei-Version: 1.03 (2026-12-30) - web_settings_transfer.py
# ----------------------------------------------------------------------------------------------
# Name:           web_settings_transfer.py
# Path:           _web/web_settings_transfer.py
# Version:        1.03
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-30  Issues 523, 524: Der Namensanfang der Tabellen kommt nie aus der ZIP-Datei, Erweiterungen werden nur mit Haken übernommen. Zeilen mit '# v1.03'
#   1.02  2026-12-28  Issue 432: scheitert die Übernahme, kommt der alte Stand vollständig zurück, der nächste Start versucht es erneut. Issue 435: OTA-Passwörter nur auf Wunsch in der ZIP, vorhandene bleiben. Zeilen mit '# v1.02'
#   1.00  2026-11-19  Neu (Issue 29): Einstellungen und Daten auf einen anderen PC uebernehmen. export_zip packt die Dateien des Anwenders
#                     aus dem Datenordner in eine ZIP, inspect_zip prueft sie, stage_import legt sie zur Uebernahme beim naechsten Start bereit,
#                     apply_pending uebernimmt sie dort VOR dem Laden der Konfiguration (sonst wuerde das Programm beim Beenden die alten
#                     Einstellungen wieder darueber schreiben). Passwort, Zugriff aus dem Netz, Protokolle und Zwischenspeicher gehoeren zum
#                     PC und sind nicht dabei; USB-Anschluss und Fensterlage der Konfiguration bleiben auf dem Zielrechner erhalten.
#   1.01  2026-12-12  Arbeitsbereiche: Tabellen liegen im Ordner des aktiven Arbeitsbereichs (area_dir); export_zip liest sie dort,
#                     apply_pending schreibt sie dorthin. Die Einstellungen bleiben im Datenordner
# ----------------------------------------------------------------------------------------------
"""Einstellungen sichern und auf einem anderen PC uebernehmen (Datei -> Einstellungen sichern / uebernehmen)."""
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

from headless import headless_safe_file  # v1.02

logger = logging.getLogger(__name__)

MANIFEST = "mll_settings.json"
FORMAT = "webMobaLedLib-Einstellungen"
PENDING_DIR = "settings_import_pending"
BACKUP_PREFIX = "settings_backup_"
MAX_TOTAL = 300 * 1024 * 1024          # Obergrenze fuer den entpackten Inhalt
KEEP_BACKUPS = 3                       # so viele Sicherungen vor einer Uebernahme bleiben erhalten

# Dateien im Datenordner, die zum Anwender (nicht zum PC) gehoeren
SETTING_FILES = ("MobaLedTest_param.json",      # Programm Einstellungen
                 "MobaLedTest_config.json",     # Farbtest, Palette, letzte Werte
                 "extensions.json",             # Liste der Erweiterungen
                 "esp32-ota.json")              # ESP32 OTA
SETTING_DIRS = ("extensions",)                  # geladene Erweiterungen
CONFIG_FILE = "MobaLedTest_config.json"
OTA_FILE = "esp32-ota.json"            # enthält die OTA-Passwörter  # v1.02
TRIES_FILE = "versuche.txt"            # im Ordner der Übernahme: Zahl der gescheiterten Versuche  # v1.02
MAX_TRIES = 3  # v1.02
# Schluessel der Konfiguration, die zum PC gehoeren: bleiben auf dem Zielrechner, wie sie sind
LOCAL_KEYS = ("serportnumber", "serportname", "Z21Data", "pos_x", "pos_y", "win_height", "win_width")


def _table_files(data_dir: str, table_prefix: str) -> list:
    """Sicherungen der Tabellen im Datenordner: <Name der Zwischendatei>_<Arbeitsmappe>.json"""
    if not table_prefix:
        return []
    try:
        return sorted(f for f in os.listdir(data_dir)
                      if f.startswith(table_prefix + "_") and f.endswith(".json") and os.path.isfile(os.path.join(data_dir, f)))
    except OSError:
        return []


def _allowed(name: str, table_prefix: str, with_tables: bool) -> bool:
    if name == MANIFEST or name in SETTING_FILES:
        return True
    if any(name.startswith(d + "/") for d in SETTING_DIRS):
        return True
    if with_tables and table_prefix and "/" not in name and name.startswith(table_prefix + "_") and name.endswith(".json"):
        return True
    return False


def _safe_name(name: str) -> bool:
    return bool(name) and not name.startswith("/") and "\\" not in name and ".." not in name.split("/") and ":" not in name


# def export_zip(data_dir: str, version: str, table_prefix: str = "", with_tables: bool = False) -> tuple[bytes, list]:  # v1.01 (entfallen)
# def export_zip(data_dir: str, version: str, table_prefix: str = "", with_tables: bool = False, area_dir: str | None = None) -> tuple[bytes, list]:  # v1.01  # v1.02 (entfallen)
def export_zip(data_dir: str, version: str, table_prefix: str = "", with_tables: bool = False, area_dir: str | None = None, with_passwords: bool = False) -> tuple[bytes, list]:  # v1.02
    """ZIP mit den Einstellungen. Rueckgabe: (Inhalt der ZIP, Liste der Dateien darin). area_dir: Ordner der Tabellen (Arbeitsbereich)"""  # v1.01
    area_dir = area_dir or data_dir  # v1.01
    files = []
    for name in SETTING_FILES:
        if os.path.isfile(os.path.join(data_dir, name)):
            files.append(name)
    for d in SETTING_DIRS:
        base = os.path.join(data_dir, d)
        for dp, _dn, fn in os.walk(base):
            for f in fn:
                files.append(os.path.relpath(os.path.join(dp, f), data_dir).replace("\\", "/"))
    # tables = _table_files(data_dir, table_prefix) if with_tables else []  # v1.01 (entfallen)
    tables = _table_files(area_dir, table_prefix) if with_tables else []  # v1.01
    files += tables
    manifest = {"format": FORMAT, "version": version, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "computer": socket.gethostname(),
                "files": files, "tables": bool(tables), "table_prefix": table_prefix if tables else ""}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(MANIFEST, json.dumps(manifest, indent=1, ensure_ascii=False))
        for name in files:
            if name == OTA_FILE and not with_passwords:  # v1.02
                z.writestr(name, _without_passwords(os.path.join(data_dir, name)))  # v1.02
                continue  # v1.02
            # z.write(os.path.join(data_dir, name), name)  # v1.01 (entfallen)
            z.write(os.path.join(area_dir if name in tables else data_dir, name), name)  # v1.01
    return buf.getvalue(), files


def _without_passwords(path: str) -> str:  # v1.02
    """Inhalt von esp32-ota.json ohne die OTA-Passwörter. Eine unlesbare Datei kommt nicht mit."""  # v1.02
    try:  # v1.02
        with open(path, "r", encoding="utf-8") as fh:  # v1.02
            store = json.load(fh)  # v1.02
    except (OSError, ValueError):  # v1.02
        store = {}  # v1.02
    if not isinstance(store, dict):  # v1.02
        store = {}  # v1.02
    return json.dumps({k: v for k, v in store.items() if k not in ("password", "passwords")}, indent=2, ensure_ascii=False)  # v1.02


def _merge_passwords(imported_path: str, local_path: str) -> None:  # v1.02
    """OTA-Passwörter dieses Rechners behalten, die aus der ZIP gehen vor"""  # v1.02
    stores = []  # v1.02
    for path in (imported_path, local_path):  # v1.02
        try:  # v1.02
            with open(path, "r", encoding="utf-8") as fh:  # v1.02
                stores.append(json.load(fh))  # v1.02
        except (OSError, ValueError):  # v1.02
            return  # v1.02
    new, old = stores  # v1.02
    if not isinstance(new, dict) or not isinstance(old, dict):  # v1.02
        return  # v1.02
    passwords = dict(old["passwords"]) if isinstance(old.get("passwords"), dict) else {}  # v1.02
    if old.get("password") and old.get("hostname"):              # altes Einzelpasswort  # v1.02
        passwords.setdefault(str(old["hostname"]).lower(), old["password"])  # v1.02
    passwords.update(new["passwords"] if isinstance(new.get("passwords"), dict) else {})  # v1.02
    if passwords:  # v1.02
        new["passwords"] = passwords  # v1.02
        with open(imported_path, "w", encoding="utf-8") as fh:  # v1.02
            json.dump(new, fh, indent=2, ensure_ascii=False)  # v1.02


EXTENSIONS_FILE = "extensions.json"  # v1.03


def _extensions(data: bytes, names: list) -> list:  # v1.03
    """Namen der Erweiterungen, deren Code oder Adresse in der ZIP-Datei steht"""  # v1.03
    found = {n.split("/")[1] for n in names if n.startswith("extensions/") and n.count("/") > 1}  # v1.03
    if EXTENSIONS_FILE in names:  # v1.03
        try:  # v1.03
            with zipfile.ZipFile(io.BytesIO(data)) as z:  # v1.03
                store = json.loads(z.read(EXTENSIONS_FILE).decode("utf-8"))  # v1.03
            found |= {str(c["folder"]) for c in store.get("custom", [])}  # v1.03
        except (ValueError, KeyError, TypeError, AttributeError):  # v1.03
            found.add("?")  # v1.03
    return sorted(found)  # v1.03
def inspect_zip(data: bytes, table_prefix: str = "") -> dict:
    """Prueft die ZIP und gibt das Manifest zurueck (ValueError mit verstaendlicher Meldung, wenn sie nicht passt)."""
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as ex:
        raise ValueError("Das ist keine gültige ZIP-Datei.") from ex
    with z:
        names = z.namelist()
        if MANIFEST not in names:
            raise ValueError("Das ist keine Datei von „Einstellungen sichern“ (mll_settings.json fehlt).")
        try:
            manifest = json.loads(z.read(MANIFEST).decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as ex:
            raise ValueError("Die Angaben in der ZIP-Datei sind nicht lesbar.") from ex
        if manifest.get("format") != FORMAT:
            raise ValueError("Das ist keine Datei von „Einstellungen sichern“.")
        total = 0
        for info in z.infolist():
            if info.is_dir():
                continue
            if not _safe_name(info.filename):
                raise ValueError("Die ZIP-Datei enthält einen unzulässigen Dateinamen: " + info.filename)
            # if not _allowed(info.filename, manifest.get("table_prefix") or table_prefix, True):  # v1.03 (entfallen)
            if not _allowed(info.filename, table_prefix, True):  # v1.03
                raise ValueError("Die ZIP-Datei enthält eine unerwartete Datei: " + info.filename)
            total += info.file_size
        if total > MAX_TOTAL:
            raise ValueError("Die ZIP-Datei ist zu groß.")
    manifest["extensions"] = _extensions(data, names)  # v1.03
    manifest["count"] = len([n for n in names if not n.endswith("/") and n != MANIFEST])
    return manifest


# def stage_import(data: bytes, data_dir: str, with_tables: bool) -> int:  # v1.03 (entfallen)
def stage_import(data: bytes, data_dir: str, with_tables: bool, table_prefix: str = "", with_extensions: bool = False) -> int:  # v1.03
    """Entpackt die ZIP in den Ordner der Uebernahme beim naechsten Start. Rueckgabe: Anzahl Dateien."""
    # manifest = inspect_zip(data)  # v1.03 (entfallen)
    manifest = inspect_zip(data, table_prefix)  # v1.03
    pending = os.path.join(data_dir, PENDING_DIR)
    shutil.rmtree(pending, ignore_errors=True)
    os.makedirs(pending, exist_ok=True)
    count = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            name = info.filename
            # if name != MANIFEST and not _allowed(name, manifest.get("table_prefix", ""), with_tables):  # v1.03 (entfallen)
            if name != MANIFEST and not _allowed(name, table_prefix, with_tables):  # v1.03
                continue
            if manifest["extensions"] and not with_extensions and (name == EXTENSIONS_FILE or name.startswith("extensions/")):  # v1.03
                continue  # fremder Code nur mit Zustimmung (Issue 524)  # v1.03
            target = os.path.join(pending, name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(info) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)
            count += 1
    return count


def _merge_config(imported_path: str, local_path: str) -> None:
    """Konfiguration uebernehmen, die Schluessel des PCs (USB-Anschluss, Fensterlage) aber vom Zielrechner behalten."""
    try:
        with open(imported_path, "r", encoding="utf-8") as fh:
            new = json.load(fh)
    except (OSError, ValueError):
        return
    try:
        with open(local_path, "r", encoding="utf-8") as fh:
            old = json.load(fh)
    except (OSError, ValueError):
        old = {}
    if isinstance(new, dict) and isinstance(old, dict):
        for key in LOCAL_KEYS:
            if key in old:
                new[key] = old[key]
            else:
                new.pop(key, None)
        with open(imported_path, "w", encoding="utf-8") as fh:
            json.dump(new, fh, indent=2, ensure_ascii=False)


# def apply_pending(data_dir: str) -> bool:  # v1.01 (entfallen)
def apply_pending(data_dir: str, area_dir: str | None = None) -> bool:  # v1.01
    """Beim Start VOR dem Laden der Konfiguration aufrufen: uebernimmt die bereitgelegten Dateien, sichert vorher die vorhandenen.
    area_dir: Ordner des aktiven Arbeitsbereichs; dorthin kommen die Tabellen, die Einstellungen in den Datenordner"""  # v1.01
    area_dir = area_dir or data_dir  # v1.01
    pending = os.path.join(data_dir, PENDING_DIR)
    if not os.path.isdir(pending):
        return False
    names, done, moved = [], [], []                   # done: (Ziel, Sicherung oder None), moved: (Ordner, Sicherung)  # v1.02
    try:  # v1.02
        backup = _new_backup_dir(data_dir)  # v1.02
        for dp, _dn, fn in os.walk(pending):  # v1.02
            for f in fn:  # v1.02
                rel = os.path.relpath(os.path.join(dp, f), pending).replace("\\", "/")  # v1.02
                if rel not in (MANIFEST, TRIES_FILE):  # v1.02
                    names.append(rel)  # v1.02
        if os.path.isfile(os.path.join(pending, CONFIG_FILE)):  # v1.02
            _merge_config(os.path.join(pending, CONFIG_FILE), os.path.join(data_dir, CONFIG_FILE))  # v1.02
        if os.path.isfile(os.path.join(pending, OTA_FILE)):  # v1.02
            _merge_passwords(os.path.join(pending, OTA_FILE), os.path.join(data_dir, OTA_FILE))  # v1.02
        for d in SETTING_DIRS:                       # Erweiterungen: der Ordner wird ersetzt, nicht gemischt  # v1.02
            if any(n.startswith(d + "/") for n in names):  # v1.02
                folder, saved = os.path.join(data_dir, d), os.path.join(backup, d)  # v1.02
                if os.path.isdir(folder):  # v1.02
                    os.makedirs(backup, exist_ok=True)  # v1.02
                    os.rename(folder, saved)         # ganz oder gar nicht, die Sicherung liegt im selben Ordner  # v1.02
                    moved.append((folder, saved))  # v1.02
                else:  # v1.02
                    moved.append((folder, None))  # v1.02
        for rel in names:  # v1.02
            in_dir = any(rel.startswith(d + "/") for d in SETTING_DIRS)  # v1.02
            target = os.path.join(data_dir if in_dir or rel in SETTING_FILES else area_dir, rel)  # v1.01: Tabellen in den Arbeitsbereich  # v1.02
            if not in_dir:  # v1.02
                saved = None  # v1.02
                if os.path.isfile(target):  # v1.02
                    saved = os.path.join(backup, rel)  # v1.02
                    os.makedirs(os.path.dirname(saved), exist_ok=True)  # v1.02
                    shutil.copy2(target, saved)  # v1.02
                done.append((target, saved))  # v1.02
            os.makedirs(os.path.dirname(target), exist_ok=True)  # v1.02
            shutil.copy2(os.path.join(pending, rel), target)  # v1.02
    except Exception as ex:                           # noqa: BLE001  # v1.02
        logger.exception("Einstellungen konnten nicht uebernommen werden")  # v1.02
        _roll_back(done, moved)  # v1.02
        _report_failure(pending, ex)  # v1.02
        return False  # v1.02
    shutil.rmtree(pending, ignore_errors=True)  # v1.02
    logger.info("Einstellungen uebernommen (%d Dateien), Sicherung der alten: %s", len(names), backup)  # v1.02
    old = sorted(d for d in os.listdir(data_dir) if d.startswith(BACKUP_PREFIX))  # v1.02
    for d in old[:-KEEP_BACKUPS]:  # v1.02
        shutil.rmtree(os.path.join(data_dir, d), ignore_errors=True)  # v1.02
    return True  # v1.02


def _new_backup_dir(data_dir: str) -> str:  # v1.02
    """Noch nicht vorhandener Ordner für die Sicherung (zwei Versuche in derselben Sekunde)"""  # v1.02
    base = os.path.join(data_dir, BACKUP_PREFIX + time.strftime("%Y%m%d_%H%M%S"))  # v1.02
    path, n = base, 1  # v1.02
    while os.path.exists(path):  # v1.02
        path, n = "%s_%d" % (base, n), n + 1  # v1.02
    return path  # v1.02


def _roll_back(done: list, moved: list) -> None:  # v1.02
    """Alten Stand wiederherstellen. Jede Datei für sich: Ein weiterer Fehler darf die übrigen nicht verhindern."""  # v1.02
    for target, saved in reversed(done):  # v1.02
        try:  # v1.02
            if saved:  # v1.02
                shutil.copy2(saved, target)  # v1.02
            elif os.path.exists(target):  # v1.02
                os.remove(target)  # v1.02
        except OSError:  # v1.02
            logger.exception("Einstellungen: %s nicht wiederhergestellt, Sicherung: %s", target, saved)  # v1.02
    for folder, saved in moved:  # v1.02
        try:  # v1.02
            shutil.rmtree(folder, ignore_errors=True)  # v1.02
            if saved:  # v1.02
                if os.path.isdir(folder):            # eine Datei darin ist gesperrt  # v1.02
                    shutil.copytree(saved, folder, dirs_exist_ok=True)  # v1.02
                else:  # v1.02
                    os.rename(saved, folder)  # v1.02
        except OSError:  # v1.02
            logger.exception("Einstellungen: %s nicht wiederhergestellt, Sicherung: %s", folder, saved)  # v1.02


def _report_failure(pending: str, error: Exception) -> None:  # v1.02
    """Für die Startmeldung merken. Die neuen Daten bleiben für den nächsten Start liegen, höchstens MAX_TRIES Versuche."""  # v1.02
    counter = os.path.join(pending, TRIES_FILE)  # v1.02
    try:  # v1.02
        with open(counter, encoding="ascii") as fh:  # v1.02
            tries = int(fh.read()) + 1  # v1.02
    except (OSError, ValueError):  # v1.02
        tries = 1  # v1.02
    again = tries < MAX_TRIES  # v1.02
    try:  # v1.02
        with open(counter, "w", encoding="ascii") as fh:  # v1.02
            fh.write(str(tries))  # v1.02
    except OSError:  # v1.02
        again = False  # v1.02
    if not again:  # v1.02
        shutil.rmtree(pending, ignore_errors=True)  # v1.02
    headless_safe_file.PROBLEMS.append({"kind": "transfer" if again else "transfer_end", "path": pending, "copy": "", "error": str(error)})  # v1.02
