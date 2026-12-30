# Datei-Version: 1.22 (2026-12-30) - web_update.py
# ----------------------------------------------------------------------------------------------
# Name:           web_update.py
# Path:           _web/web_update.py
# Version:        1.22
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.22  2026-12-30  Issue 523: Pfade mit „..“ und absolute Pfade in der gespeicherten Dateiliste werden nie gelöscht. Zeilen mit '# v1.22'
#   1.21  2026-12-30  Update Testversion nimmt auch Änderungs-ZIPs an (nur die seit einer Version geänderten Dateien). Zeilen mit '# v1.21'
#   1.20  2026-12-28  Issue 452: Meldungen mit Umlauten, alle Meldungen übersetzt. Zeilen mit '# v1.20'
#   1.11  2026-11-08  Das Update loescht keine Datei mehr, die das neue Release in anderer Schreibweise enthaelt und die auf diesem Rechner dieselbe Datei ist (Windows und macOS: ampel.png und Ampel.png sind eine Datei); vorher fehlten danach die neu geschriebenen Dateien (Symbole), das Programm meldete sie als fehlend (fruehere Versionen ohne Eintrag)
#   1.12  2026-11-09  Testversion: Die Liste der Releases von GitHub (release_entries, available_releases, release_choices) fuer die Auswahl der Version im Dialog; newest_release liest die Antwort ueber _fetch_releases_json
#   1.13  2026-11-12  Update Testversion: Releases, deren Tag oder Name mit 'test' beginnt (zum Beispiel test1: Tests des Entwicklers), stehen am Ende der Liste (hoechstens 5), werden nie vorgewaehlt und tragen den Zusatz 'Entwicklertest'; pick_release nimmt sie nur, wenn es nichts anderes gibt
#   1.14  2026-11-17  version_key: Bei Tags wie 'V3.5.0L3-3.85' (Version der MobaLedLib vor der webMobaLedLib-Version) wird die webMobaLedLib-Version genommen; vorher stand bei neueren Releases faelschlich 'aeltere Version'
#   1.15  2026-11-18  Ein ZIP darf neben dem Ordner python die Datei START_HIER.txt enthalten (wird ignoriert); vorher: 'Das ZIP enthaelt nicht den Ordner python mit webmobaledlib.py'
#   1.17  2026-12-01  Version 5.91: die Version aus webmobaledlib.py ist die LETZTE Zeile VERSION = "..." (die Datei enthaelt mehrere, die letzte gilt beim Start); vorher die erste: 5.90 wurde als 5.74 erkannt
#   1.16  2026-11-18  Update Testversion: eigener Link (https) zu einer ZIP-Datei oder ZIP-Datei vom Rechner (check_custom_url, save_upload); wird wie webmobaledlib.zip behandelt
#   1.18  2026-12-05  Version 6.06: pip_install mit --upgrade und den getesteten Versionen aus install/constraints-web.txt (opentelemetry-api 1.46.0 brach FastAPI: Internal Server Error); eine geaenderte constraints-web.txt loest die Aktualisierung der Pakete ebenfalls aus
#   1.19  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
# ----------------------------------------------------------------------------------------------
"""Update der Web-Oberflaeche aus dem neuesten Release auf GitHub (Menue Hilfe -> Update webmobaledlib).

Anders als das Update des Originals (komplettes Ueberschreiben des Programmordners, bei dem Virenscanner wegen der vielen Schreibzugriffe
Alarm geschlagen haben) arbeitet dieses Update gezielt:

  - Es laedt webmobaledlib.zip in den temporaeren Ordner und vergleicht jede Datei per SHA-256 mit der installierten.
  - Es schreibt NUR neue und geaenderte Dateien (zuerst in eine Hilfsdatei, dann ersetzen) und loescht nur Dateien, die eine fruehere
    Version dieses Updates installiert hat und die im neuen Release nicht mehr vorkommen (Liste der installierten Dateien:
    update_manifest.json im Datenordner). Beim ersten Update gibt es diese Liste noch nicht: Es wird nichts geloescht.
  - Vorher werden die zu ersetzenden und zu loeschenden Dateien im Datenordner gesichert (update_backup/<Zeitpunkt>/, die letzten 5).
  - Geschuetzt (nie ueberschrieben, nie geloescht): Python-Umgebungen (venv, venv_web), .git, __pycache__, Protokolle, Konfiguration,
    Passwort-Datei, Sicherungen der Tabellen. Auch wenn ein ZIP solche Dateien enthaelt, werden sie nicht installiert.
  - Pruefungen am ZIP: nur HTTPS (ausser mit MLL_UPDATE_URL), Groessenbegrenzung, keine Pfade nach aussen ("..", absolute Pfade, Laufwerke),
    keine Verknuepfungen, es muss den Ordner python mit webmobaledlib.py und _web enthalten. Aus dem ZIP wird nichts ausgefuehrt.
  - Statt eines vollstaendigen Release geht auch eine Aenderungs-ZIP (tools/aenderungs_zips.py): nur die seit einer Version geaenderten Dateien. Sie muss zur
    installierten Version passen, geloescht wird nur, was sie als entfallen nennt, und die Pruefliste der Installation wird nachgefuehrt.
"""
from __future__ import annotations

import fnmatch
import hashlib
import io  # v1.21
import json
import logging
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error  # v1.09
import urllib.request
import warnings  # v1.03
import zipfile
from dataclasses import dataclass, field

import recover  # v1.03
import release_tools  # v1.02
import userdata
try:  # v1.08
    from _web.web_i18n import tr  # v1.08
except ImportError:                                   # aeltere Installation ohne web_i18n.py: Texte bleiben deutsch  # v1.08
    def tr(text, **values):  # v1.08
        return text.format(**values) if values else text  # v1.08

logger = logging.getLogger(__name__)

DEFAULT_URL = "https://github.com/haroldlinke/WebMLL/releases/latest/download/webmobaledlib.zip"
API_URL = "https://api.github.com/repos/haroldlinke/WebMLL/releases"        # Liste aller Releases, auch der Pre-Releases (releases/latest liefert nur das letzte normale)  # v1.09
ASSET_NAME = "webmobaledlib.zip"  # v1.09
ROOT_FILES = ("START_HIER.txt",)  # v1.15: Dateien im obersten Ordner des ZIP, die das Update ignoriert
MAX_ZIP_BYTES = 80 * 1024 * 1024               # Grenzen gegen kaputte oder boesartige ZIP-Dateien
MAX_UNPACKED_BYTES = 300 * 1024 * 1024
MAX_FILE_BYTES = 60 * 1024 * 1024
MAX_FILES = 5000
BACKUPS_KEPT = 5
MAX_DELETE = 20                                # mehr zu loeschende Dateien: das ZIP ist vermutlich unvollstaendig (zum Beispiel eine Sammlung geaenderter Dateien): Abbruch  # v1.02
MIN_RATIO_KNOWN = 0.8                          # das ZIP muss mindestens so viele Dateien enthalten wie 80 Prozent der installierten  # v1.02

# Nie ueberschreiben, nie loeschen (auch nicht, wenn das ZIP sie enthaelt)
PROTECTED_DIRS = {"__pycache__", "venv", "venv_web", ".git", ".idea", ".vscode", ".pio"}                 # .pio: PlatformIO (Uebersetzungsergebnisse), bleibt unberuehrt  # v1.07
PROTECTED_FILES = ("MobaLedTest_param.json", "MobaLedTest_config.json", "web_password.json", "*.log", "*.log.*", "*.autosave.json",
                   "*.tmp", "*.update.tmp", "temp_workbook*", ".update_*")  # v1.03
# Dateien, die das Programm spaeter selbst aendert (genau diese Pfade, nicht alle .cmd-Dateien): Sie gehoeren ins Release. Fehlen sie, werden sie installiert; sind sie da,
# werden sie NICHT ersetzt (auch wenn sie vom Release abweichen) und nie geloescht. Eine Abweichung ist kein Unterschied im Vergleich.
VOLATILE_PATHS = ("LEDs_AutoProg/LEDs_AutoProg.h", "LEDs_AutoProg/*.cmd", "platformio.ini")  # v1.06
EXEC_SUFFIXES = (".sh", ".command")
EXEC_NAMES = {"mobaledlib-set-hostname"}


class UpdateError(Exception):
    """Fehler mit einer Meldung, die dem Anwender gezeigt werden kann"""


@dataclass
class Release:
    path: str                                   # ZIP-Datei
    entries: dict = field(default_factory=dict)  # relativer Pfad -> Name im ZIP
    version: str = "?"
    ignored: list = field(default_factory=list)  # geschuetzte Dateien im ZIP (werden nicht installiert)
    hashes: dict = field(default_factory=dict)  # relativer Pfad -> SHA-256
    manifest: dict = field(default_factory=dict)  # Pruefliste des Releases (release_manifest.json), leer: keine  # v1.02
    patch_base: str = ""                         # Aenderungs-ZIP: Version, auf der sie aufsetzt; leer: vollstaendiges Release  # v1.21
    deleted: list = field(default_factory=list)  # Aenderungs-ZIP: seit patch_base entfallene Dateien  # v1.21
    generated: dict = field(default_factory=dict)  # Dateien, die nicht im ZIP stehen, sondern hier erzeugt werden: relativer Pfad -> Inhalt  # v1.21
    tracked: dict = field(default_factory=dict)  # Aenderungs-ZIP: alle Dateien der Installation nach dem Update: relativer Pfad -> SHA-256  # v1.21


@dataclass
class Plan:
    version_old: str = "?"
    version_new: str = "?"
    new: list = field(default_factory=list)
    changed: list = field(default_factory=list)
    delete: list = field(default_factory=list)
    same: int = 0
    ignored: list = field(default_factory=list)
    local_modified: list = field(default_factory=list)   # vom Anwender veraenderte Dateien, die ersetzt werden (sie werden gesichert)
    downgrade: bool = False                               # das ZIP hat eine aeltere Version als die installierte: nur nach ausdruecklicher Bestaetigung (apply allow_downgrade)  # v1.02
    first_update: bool = False                            # noch keine Liste der installierten Dateien: es wird nichts geloescht
    confirm_delete: bool = False                          # mehr als MAX_DELETE Dateien werden geloescht: nur nach ausdruecklicher Bestaetigung (apply allow_many_delete)  # v1.10
    requirements_changed: bool = False
    pi_changed: bool = False

    @property
    def empty(self) -> bool:
        return not (self.new or self.changed or self.delete)

    @property  # v1.10
    def many_deletes(self) -> bool:  # v1.10
        """Werden mehr als MAX_DELETE Dateien geloescht? Dann fragt die Oberflaeche den Anwender, ob das wirklich gewollt ist (zum Beispiel viele nicht mehr benutzte Symbole)"""  # v1.10
        return len(self.delete) > MAX_DELETE  # v1.10

    @property
    def count(self) -> int:
        return len(self.new) + len(self.changed) + len(self.delete)


@dataclass
class Result:
    written: list = field(default_factory=list)
    deleted: list = field(default_factory=list)
    failed: list = field(default_factory=list)           # (Pfad, Fehlermeldung)
    backup: str = ""


# ------------------------------------------------------------------ Hilfen
def update_url() -> str:
    url = os.environ.get("MLL_UPDATE_URL", "").strip() or DEFAULT_URL
    if not url.lower().startswith("https://") and not os.environ.get("MLL_UPDATE_URL"):
        # raise UpdateError("Die Update-Adresse muss mit https:// beginnen.")  # v1.20 (entfallen)
        raise UpdateError(tr("Die Update-Adresse muss mit https:// beginnen."))  # v1.20
    return url


def blocked_reason(project_dir: str) -> str:
    """Grund, warum hier nicht aktualisiert wird (leer: erlaubt). Eine Git-Arbeitskopie (Entwicklung) wuerde mit dem Release ueberschrieben:
    gesperrt. MLL_ALLOW_UPDATE=1 hebt die Sperre auf."""
    if os.environ.get("MLL_ALLOW_UPDATE") == "1":
        return ""
    folder = os.path.abspath(project_dir)
    for _ in range(5):                                          # Projektordner und vier Ordner darueber
        if os.path.exists(os.path.join(folder, ".git")):
            return ("Dieser Ordner gehört zu einem Git-Repository (Entwicklung). Ein Update würde die Dateien mit dem Release überschreiben "
                    "und ist hier gesperrt. (Mit der Umgebungsvariable MLL_ALLOW_UPDATE=1 lässt es sich erzwingen.)")
        parent = os.path.dirname(folder)
        if parent == folder:
            break
        folder = parent
    return ""


def is_protected(rel: str) -> bool:
    parts = rel.split("/")
    if any(p in PROTECTED_DIRS for p in parts[:-1]) or parts[-1] in PROTECTED_DIRS:
        return True
    return any(fnmatch.fnmatch(parts[-1], pattern) for pattern in PROTECTED_FILES)


def same_file_other_spelling(project_dir: str, relpath: str, release_lower: dict) -> bool:  # v1.11
    """True, wenn das neue Release dieselbe Datei in anderer Schreibweise enthaelt (zum Beispiel icons/InfoB.png alt, icons/infoB.png neu) UND beide Namen auf diesem Rechner dieselbe
    Datei sind (Windows und macOS: die Schreibweise zaehlt nicht). Eine solche Datei darf nicht geloescht werden: Sie wird mit der neuen Schreibweise ueberschrieben, das Loeschen des alten
    Namens wuerde die neue Datei entfernen. Unter Linux sind es zwei Dateien, die alte wird geloescht."""  # v1.11
    other = release_lower.get(relpath.lower())  # v1.11
    if not other or other == relpath:  # v1.11
        return False  # v1.11
    old_path = os.path.join(project_dir, *relpath.split("/"))  # v1.11
    new_path = os.path.join(project_dir, *other.split("/"))  # v1.11
    try:  # v1.11
        return os.path.exists(old_path) and os.path.exists(new_path) and os.path.samefile(old_path, new_path)  # v1.11
    except OSError:  # v1.11
        return False  # v1.11


def is_volatile(rel: str) -> bool:  # v1.05
    """Vom Programm spaeter geaenderte Datei (siehe VOLATILE_PATHS)"""  # v1.05
    return any(fnmatch.fnmatchcase(rel.lower(), pattern.lower()) for pattern in VOLATILE_PATHS)  # v1.05


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manifest_path() -> str:
    return userdata.path("update_manifest.json")


def read_manifest() -> dict:
    try:
        with open(manifest_path(), encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) and isinstance(data.get("files"), dict) else {}
    except (OSError, ValueError):
        return {}


def write_manifest(version: str, files: dict) -> None:
    tmp = manifest_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump({"version": version, "installed": time.strftime("%Y-%m-%d %H:%M:%S"), "files": files}, fh, indent=0, sort_keys=True)
    os.replace(tmp, manifest_path())


# ------------------------------------------------------------------ Herunterladen
def download(url: str, dest: str, progress=None, timeout: float = 30.0) -> str:
    """ZIP in die Datei dest laden. progress(bytes, gesamt oder 0) wird zwischendurch aufgerufen."""
    request = urllib.request.Request(url, headers={"User-Agent": "webmobaledlib-updater"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as resp, open(dest, "wb") as out:
            total = int(resp.headers.get("Content-Length") or 0)
            if total > MAX_ZIP_BYTES:
                # raise UpdateError(tr('Das ZIP ist mit {groesse} MB ungewoehnlich gross (Grenze {grenze} MB).', groesse=total // 1048576, grenze=MAX_ZIP_BYTES // 1048576))  # v1.08  # v1.20 (entfallen)
                raise UpdateError(tr('Das ZIP ist mit {groesse} MB ungewöhnlich groß (Grenze {grenze} MB).', groesse=total // 1048576, grenze=MAX_ZIP_BYTES // 1048576))  # v1.08  # v1.20
            done = 0
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                done += len(chunk)
                if done > MAX_ZIP_BYTES:
                    # raise UpdateError("Das ZIP ist ungewoehnlich gross: Abbruch.")  # v1.20 (entfallen)
                    raise UpdateError(tr("Das ZIP ist ungewöhnlich groß: Abbruch."))  # v1.20
                out.write(chunk)
                if progress:
                    progress(done, total)
    except UpdateError:
        raise
    except Exception as ex:                                  # noqa: BLE001  (Netz, DNS, HTTP-Fehler, Zeitueberschreitung ...)
        raise UpdateError(tr('Das Update konnte nicht geladen werden: {ex}', ex=ex)) from ex  # v1.08
    return dest


# ------------------------------------------------------------------ Eigene Quelle: Link oder ZIP-Datei vom Rechner  # v1.16
def check_custom_url(url: str) -> str:  # v1.16
    """Eigener Link zu einer ZIP-Datei: Leerzeichen am Rand weg, nur https:// ist erlaubt. Rueckgabe: die Adresse."""  # v1.16
    url = (url or "").strip()  # v1.16
    if not url.lower().startswith("https://") or len(url) < 12 or any(c.isspace() for c in url):  # v1.16
        raise UpdateError(tr("Die Adresse muss mit https:// beginnen (ohne Leerzeichen)."))  # v1.16
    return url  # v1.16


def save_upload(data: bytes, dest: str) -> str:  # v1.16
    """ZIP-Datei, die der Anwender im Browser ausgewaehlt hat, nach dest schreiben (Groesse und ZIP-Kennung werden geprueft)."""  # v1.16
    if len(data) > MAX_ZIP_BYTES:  # v1.16
        # raise UpdateError(tr('Das ZIP ist mit {groesse} MB ungewoehnlich gross (Grenze {grenze} MB).', groesse=len(data) // 1048576, grenze=MAX_ZIP_BYTES // 1048576))  # v1.16  # v1.20 (entfallen)
        raise UpdateError(tr('Das ZIP ist mit {groesse} MB ungewöhnlich groß (Grenze {grenze} MB).', groesse=len(data) // 1048576, grenze=MAX_ZIP_BYTES // 1048576))  # v1.16  # v1.20
    with open(dest, "wb") as out:  # v1.16
        out.write(data)  # v1.16
    if not zipfile.is_zipfile(dest):  # v1.16
        raise UpdateError(tr("Die gewählte Datei ist kein ZIP."))  # v1.16
    return dest  # v1.16


# ------------------------------------------------------------------ Testversion: das neueste Release (Pre-Release oder normal)
def api_url() -> str:  # v1.09
    return os.environ.get("MLL_UPDATE_API_URL", "").strip() or API_URL  # v1.09


TEST_RELEASE_RE = re.compile(r"(?i)^\s*v?test")  # v1.13: Tag oder Name beginnt mit 'test' (Tests des Entwicklers, zum Beispiel 'test1')
TEST_RELEASES_MAX = 5  # v1.13: so viele Tests des Entwicklers stehen hoechstens am Ende der Liste


def is_test_release(tag, name="") -> bool:  # v1.13
    """True, wenn Tag oder Name eines Releases mit 'test' beginnt (Gross-/Kleinschreibung und ein vorangestelltes v egal)"""  # v1.13
    return bool(TEST_RELEASE_RE.match(str(tag or "")) or TEST_RELEASE_RE.match(str(name or "")))  # v1.13


def pick_release(releases) -> dict:  # v1.09
    """Aus der Liste der GitHub-Releases das NEUESTE (Pre-Release oder normales, keine Entwuerfe), das den Anhang webmobaledlib.zip hat.
    Rueckgabe {"tag", "name", "prerelease", "date" (JJJJ-MM-TT), "url", "size"}; UpdateError, wenn es keines gibt."""
    found = []  # v1.09
    for rel in releases or []:  # v1.09
        if not isinstance(rel, dict) or rel.get("draft"):  # v1.09
            continue  # v1.09
        asset = next((a for a in (rel.get("assets") or []) if isinstance(a, dict) and a.get("name") == ASSET_NAME  # v1.09
                      and str(a.get("browser_download_url") or "").lower().startswith("https://")), None)  # v1.09
        if asset is None:  # v1.09
            continue  # v1.09
        found.append((str(rel.get("published_at") or rel.get("created_at") or ""), rel, asset))  # v1.09
    if not found:  # v1.09
        raise UpdateError(tr('Auf GitHub gibt es kein Release mit dem Anhang {datei}.', datei=ASSET_NAME))  # v1.09
    normal = [item for item in found if not is_test_release(item[1].get("tag_name"), item[1].get("name"))]  # v1.13: Tests des Entwicklers nur, wenn es nichts anderes gibt
    when, rel, asset = max(normal or found, key=lambda item: item[0])  # v1.13
    return {"tag": str(rel.get("tag_name") or ""), "name": str(rel.get("name") or ""), "prerelease": bool(rel.get("prerelease")),  # v1.09
            "date": when[:10], "url": str(asset["browser_download_url"]), "size": int(asset.get("size") or 0)}  # v1.09


def _fetch_releases_json(timeout: float = 30.0) -> list:  # v1.12: aus newest_release herausgeloest
    """Fragt GitHub nach den Releases (die letzten 30). Ohne Konto, 60 Abfragen je Stunde und Adresse."""  # v1.12
    url = api_url()  # v1.09
    url += ("&" if "?" in url else "?") + "per_page=30"  # v1.09
    request = urllib.request.Request(url, headers={"User-Agent": "webmobaledlib-updater", "Accept": "application/vnd.github+json"})  # v1.09
    try:  # v1.09
        with urllib.request.urlopen(request, timeout=timeout) as resp:  # v1.09
            data = json.loads(resp.read().decode("utf-8"))  # v1.09
    except urllib.error.HTTPError as ex:  # v1.09
        if ex.code in (403, 429):  # v1.09
            raise UpdateError(tr('GitHub erlaubt gerade keine weiteren Abfragen (Grenze: 60 je Stunde). Bitte später noch einmal versuchen.')) from ex  # v1.09
        raise UpdateError(tr('GitHub antwortet mit dem Fehler {code}.', code=ex.code)) from ex  # v1.09
    except (urllib.error.URLError, OSError, ValueError) as ex:  # v1.09
        raise UpdateError(tr('Die Liste der Releases konnte nicht gelesen werden: {ex}', ex=ex)) from ex  # v1.09
    if not isinstance(data, list):  # v1.09
        raise UpdateError(tr('Die Liste der Releases konnte nicht gelesen werden: {ex}', ex="unerwartete Antwort"))  # v1.09
    return data  # v1.12


def newest_release(timeout: float = 30.0) -> dict:  # v1.09
    """Fragt GitHub nach den Releases und liefert das neueste (siehe pick_release)."""  # v1.09
    return pick_release(_fetch_releases_json(timeout))  # v1.12


def release_entries(releases, limit: int = 15) -> list:  # v1.12
    """Die Releases der GitHub-Antwort fuer die Auswahl: ohne Entwuerfe, nur mit dem Anhang webmobaledlib.zip, das NEUESTE zuerst, hoechstens limit.
    Jeder Eintrag: {"tag", "name", "prerelease", "date" (JJJJ-MM-TT), "url", "size"} wie pick_release."""  # v1.12
    found = []  # v1.12
    for rel in releases or []:  # v1.12
        if not isinstance(rel, dict) or rel.get("draft"):  # v1.12
            continue  # v1.12
        asset = next((a for a in (rel.get("assets") or []) if isinstance(a, dict) and a.get("name") == ASSET_NAME  # v1.12
                      and str(a.get("browser_download_url") or "").lower().startswith("https://")), None)  # v1.12
        if asset is None:  # v1.12
            continue  # v1.12
        when = str(rel.get("published_at") or rel.get("created_at") or "")  # v1.12
        found.append((when, {"tag": str(rel.get("tag_name") or ""), "name": str(rel.get("name") or ""), "prerelease": bool(rel.get("prerelease")),  # v1.12
                             "date": when[:10], "url": str(asset["browser_download_url"]), "size": int(asset.get("size") or 0)}))  # v1.12
    found.sort(key=lambda item: item[0], reverse=True)  # v1.12
    normal = [entry for _, entry in found if not is_test_release(entry["tag"], entry["name"])]  # v1.13: Tests des Entwicklers ans Ende
    tests = [entry for _, entry in found if is_test_release(entry["tag"], entry["name"])]  # v1.13
    return normal[:max(1, int(limit))] + tests[:TEST_RELEASES_MAX]  # v1.13


def available_releases(timeout: float = 30.0, limit: int = 15) -> list:  # v1.12
    """Die letzten Releases von GitHub (siehe release_entries); UpdateError, wenn es keines gibt oder GitHub nicht antwortet."""  # v1.12
    entries = release_entries(_fetch_releases_json(timeout), limit)  # v1.12
    if not entries:  # v1.12
        raise UpdateError(tr('Auf GitHub gibt es kein Release mit dem Anhang {datei}.', datei=ASSET_NAME))  # v1.12
    return entries  # v1.12


def version_key(text) -> tuple:  # v1.12
    """Versionsnummer aus einem Text wie 'v3.04', '3.04 (2026-11-09)' oder 'webMobaLedLib 3.04' als (3, 4); () ohne Nummer"""  # v1.12
    text = str(text or "")  # v1.14
    found = re.findall(r"(?<![\d.])(\d+)\.(\d+)(?![\d.])", text)  # v1.14: Zahlenpaare ohne dritten Teil (3.5.0 zaehlt nicht); das letzte ist die webMobaLedLib-Version
    if not found:  # v1.14
        found = re.findall(r"(\d+)\.(\d+)", text)  # v1.14: wie bisher
        found = found[:1]  # v1.14
    return (int(found[-1][0]), int(found[-1][1])) if found else ()  # v1.14


def release_choices(entries: list, installed_version: str) -> list:  # v1.12
    """Auswahl fuer den Dialog: [{"label", "entry", "newest", "installed", "older"}]. Das neueste Release (erster Eintrag) steht zuerst; markiert werden die installierte Version
    und aeltere Versionen (ein Rueckgang, der im Dialog zusaetzlich bestaetigt werden muss)."""  # v1.12
    installed = version_key(installed_version)  # v1.12
    choices = []  # v1.12
    for index, entry in enumerate(entries):  # v1.12
        key = version_key(entry.get("tag")) or version_key(entry.get("name"))  # v1.12
        is_installed = bool(key) and key == installed  # v1.12
        is_older = bool(key) and bool(installed) and key < installed  # v1.12
        label = "%s  -  %s, %s" % (entry.get("tag") or entry.get("name") or "?", tr("Pre-Release") if entry.get("prerelease") else tr("Release"), entry.get("date") or "")  # v1.12
        is_test = is_test_release(entry.get("tag"), entry.get("name"))  # v1.13
        if index == 0 and not is_test:  # v1.12 (v1.13: ein Test des Entwicklers ist nie die neueste Version)
            label += "  -  " + tr("neueste Version")  # v1.12
        if is_test:  # v1.13
            label += "  -  " + tr("Entwicklertest")  # v1.13
        if is_installed:  # v1.12
            label += "  -  " + tr("installiert")  # v1.12
        elif is_older:  # v1.12
            label += "  -  " + tr("ältere Version")  # v1.12
        choices.append({"label": label, "entry": entry, "newest": index == 0 and not is_test, "installed": is_installed, "older": is_older, "test": is_test})  # v1.12 (v1.13: test)
    return choices  # v1.12


# ------------------------------------------------------------------ Release pruefen
def _clean_name(name: str) -> str:
    """Name im ZIP pruefen: nur relative Pfade ohne '..', ohne Laufwerk, ohne Verknuepfungen"""
    norm = name.replace("\\", "/")
    if norm.startswith("/") or re.match(r"^[A-Za-z]:", norm) or "\x00" in norm:
        raise UpdateError(tr('Unzulaessiger Pfad im ZIP: {name}', name=name))  # v1.08
    parts = [p for p in norm.split("/") if p not in ("", ".")]
    if any(p == ".." for p in parts):
        raise UpdateError(tr('Unzulaessiger Pfad im ZIP: {name}', name=name))  # v1.08
    return "/".join(parts)


def _is_clean(name: str) -> bool:  # v1.22
    try:  # v1.22
        return _clean_name(str(name)) == str(name)  # v1.22
    except UpdateError:  # v1.22
        return False  # v1.22
def open_release(zip_path: str, source_name: str = "") -> Release:  # v1.21
    """ZIP pruefen: ein vollstaendiges Release oder eine Aenderungs-ZIP. source_name: Dateiname oder Link, nennt bei einer Aenderungs-ZIP ohne
    Pruefliste (bis 7.14) die Ausgangsversion."""  # v1.21
    if not zipfile.is_zipfile(zip_path):
        # raise UpdateError("Die geladene Datei ist kein ZIP (falsche Adresse oder kein Release vorhanden?).")  # v1.20 (entfallen)
        raise UpdateError(tr("Die geladene Datei ist kein ZIP (falsche Adresse oder kein Release vorhanden?)."))  # v1.20
    rel = Release(path=zip_path)
    with zipfile.ZipFile(zip_path) as zf:
        infos = [i for i in zf.infolist() if not i.is_dir()]
        if not infos:
            # raise UpdateError("Das ZIP ist leer.")  # v1.20 (entfallen)
            raise UpdateError(tr("Das ZIP ist leer."))  # v1.20
        if len(infos) > MAX_FILES or sum(i.file_size for i in infos) > MAX_UNPACKED_BYTES:
            # raise UpdateError("Das ZIP enthaelt ungewoehnlich viele oder zu grosse Dateien: Abbruch.")  # v1.20 (entfallen)
            raise UpdateError(tr("Das ZIP enthält ungewöhnlich viele oder zu große Dateien: Abbruch."))  # v1.20
        names = {}
        for info in infos:
            if (info.external_attr >> 28) == 0xA:                      # Verknuepfung (Unix)
                raise UpdateError(tr('Verknuepfungen im ZIP sind nicht erlaubt: {datei}', datei=info.filename))  # v1.08
            if info.file_size > MAX_FILE_BYTES:
                raise UpdateError(tr('Eine Datei im ZIP ist zu gross: {datei}', datei=info.filename))  # v1.08
            names[_clean_name(info.filename)] = info.filename
        for root_file in ROOT_FILES:  # v1.15: START_HIER.txt liegt im obersten Ordner des ZIP (neben python) und gehoert nicht zur Installation
            names.pop(root_file, None)  # v1.15
        patch_info = _read_patch_info(zf, names, source_name)  # v1.21
        if patch_info is not None:                                     # Anleitungen, Wiki-Seiten und HOC-Dateien liegen neben python und werden nicht installiert  # v1.21
            names = {n: original for n, original in names.items() if n.startswith("python/")}  # v1.21
            rel.patch_base = patch_info["base"]  # v1.21
        prefix = "python/" if all(n.startswith("python/") for n in names) else ""  # v1.15
        for clean, original in names.items():
            relpath = clean[len(prefix):]
            if not relpath:
                continue
            if is_protected(relpath):
                rel.ignored.append(relpath)
            else:
                rel.entries[relpath] = original
        # if "webmobaledlib.py" not in rel.entries or not any(r.startswith("_web/") for r in rel.entries):  # v1.21 (entfallen)
        if "webmobaledlib.py" not in rel.entries or not (rel.patch_base or any(r.startswith("_web/") for r in rel.entries)):  # v1.21
            # raise UpdateError("Das ZIP enthaelt nicht den Ordner python mit webmobaledlib.py und _web.")  # v1.20 (entfallen)
            raise UpdateError(tr("Das ZIP enthält nicht den Ordner python mit webmobaledlib.py und _web."))  # v1.20
        for relpath, original in rel.entries.items():
            digest = hashlib.sha256()
            with zf.open(original) as fh:                               # prueft nebenbei die CRC der Datei
                for chunk in iter(lambda: fh.read(65536), b""):
                    digest.update(chunk)
            rel.hashes[relpath] = digest.hexdigest()
        matches = re.findall(rb'^VERSION = "([^"]+)"', zf.read(rel.entries["webmobaledlib.py"]), re.M)  # v1.17: die letzte Zeile gilt (wie beim Start)
        rel.version = matches[-1].decode("utf-8", "replace") if matches else "?"  # v1.17
        # _check_manifest(zf, rel)  # v1.02  # v1.21 (entfallen)
        if patch_info is not None:  # v1.21
            _check_patch(rel, patch_info)  # v1.21
        else:  # v1.21
            _check_manifest(zf, rel)  # v1.02  # v1.21
    return rel


# ------------------------------------------------------------------ Aenderungs-ZIP (nur die seit einer Version geaenderten Dateien)
def _read_patch_info(zf, names: dict, source_name: str):  # v1.21
    """Pruefliste einer Aenderungs-ZIP (aenderungen_manifest.json) oder None, wenn das ZIP keine Aenderungs-ZIP ist. Aenderungs-ZIPs bis 7.14 haben keine
    Pruefliste: dort steht die Ausgangsversion im Dateinamen (Aenderungen_seit_Stand_7.13_Stand_7.14.zip)."""  # v1.21
    if "python/" + release_tools.MANIFEST_NAME in names or release_tools.MANIFEST_NAME in names:      # vollstaendiges Release  # v1.21
        return None
    if release_tools.PATCH_NAME in names:  # v1.21
        try:
            return release_tools.parse_patch_info(zf.read(names[release_tools.PATCH_NAME]))  # v1.21
        except ValueError as ex:  # v1.21
            raise UpdateError(tr('{ex} Es wurde nichts verändert.', ex=ex)) from ex  # v1.21
    if "python/webmobaledlib.py" not in names or os.environ.get("MLL_UPDATE_ALLOW_NO_MANIFEST") == "1":  # v1.21
        return None
    base = release_tools.patch_base(source_name)  # v1.21
    if not base:  # v1.21
        raise UpdateError(tr("Das ZIP enthält keine Prüfliste. Es ist kein vollständiges Release, und die Ausgangsversion ist nicht erkennbar. Eine Änderungs-ZIP bis Version 7.14 muss ihren ursprünglichen Namen haben, zum Beispiel Aenderungen_seit_Stand_7.13_Stand_7.14.zip. Es wurde nichts verändert."))  # v1.21
    return {"base": base}  # v1.21


def _check_patch(rel: Release, info: dict) -> None:  # v1.21
    """Dateien der Aenderungs-ZIP mit ihrer Pruefliste vergleichen und die entfallenen Dateien uebernehmen"""  # v1.21
    if "files" not in info:                                            # Aenderungs-ZIP bis 7.14: nur der Dateiname, die CRC der Dateien ist schon geprueft  # v1.21
        return
    listed = {name: meta for name, meta in info["files"].items() if not is_protected(name)}  # v1.21
    missing, extra = sorted(set(listed) - set(rel.entries)), sorted(set(rel.entries) - set(listed))  # v1.21
    differs = sorted(r for r in set(listed) & set(rel.entries) if rel.hashes[r] != listed[r].get("sha256"))  # v1.21
    if missing or extra or differs:  # v1.21
        parts = [tr("fehlt: {datei}", datei=r) for r in missing[:3]] + [tr("Inhalt weicht ab: {datei}", datei=r) for r in differs[:3]] + [tr('nicht in der Prüfliste: {r}', r=r) for r in extra[:3]]  # v1.21
        raise UpdateError(tr('Das ZIP stimmt nicht mit seiner Prüfliste überein ({fehlen} fehlen, {abweichend} weichen ab, {zusaetzlich} zusätzlich): {examples}. Es ist unvollständig oder beschädigt. Es wurde nichts verändert.', fehlen=len(missing), abweichend=len(differs), zusaetzlich=len(extra), examples="; ".join(parts)))  # v1.21
    if info.get("version") != rel.version:  # v1.21
        raise UpdateError(tr('Die Version der Prüfliste ({pruefliste}) und die von webmobaledlib.py ({version}) sind verschieden. Es wurde nichts verändert.', pruefliste=info.get('version'), version=rel.version))  # v1.21
    rel.deleted = [name for name in (_clean_name(d) for d in info["deleted"]) if name and name not in rel.entries]  # v1.21


def _check_patch_fits(project_dir: str, release: Release, version_old: str) -> None:  # v1.21
    """Passt die Aenderungs-ZIP zur installierten Version? Sie muss mindestens die Ausgangsversion haben und darf nicht neuer sein. Danach muessen alle Dateien
    die Mindestversionen aus REQUIRED_FILES erreichen (so faellt auch eine unvollstaendige Installation auf)."""  # v1.21
    base, key_old, key_new = (release_tools.version_key(v) for v in (release.patch_base, version_old, release.version))  # v1.21
    if key_old and base and key_old < base:  # v1.21
        raise UpdateError(tr("Diese Änderungs-ZIP setzt auf Version {basis} auf, installiert ist {alt}. Bitte eine Änderungs-ZIP nehmen, die auf Ihrer oder einer älteren Version aufsetzt, oder ein vollständiges Release. Es wurde nichts verändert.", basis=release.patch_base, alt=version_old))  # v1.21
    if key_old and key_new and key_new < key_old:  # v1.21
        raise UpdateError(tr("Diese Änderungs-ZIP führt zu Version {neu}, installiert ist schon die neuere Version {alt}. Zurück auf eine ältere Version geht nur mit einem vollständigen Release. Es wurde nichts verändert.", neu=release.version, alt=version_old))  # v1.21
    with zipfile.ZipFile(release.path) as zf:  # v1.21
        required = release_tools.required_files(zf.read(release.entries["webmobaledlib.py"]).decode("utf-8", "replace"))  # v1.21
        old = []  # v1.21
        for relpath, wanted in sorted(required.items()):  # v1.21
            try:
                if relpath in release.entries:  # v1.21
                    head = zf.read(release.entries[relpath])[:4096]  # v1.21
                else:  # v1.21
                    with open(os.path.join(project_dir, *relpath.split("/")), "rb") as fh:  # v1.21
                        head = fh.read(4096)  # v1.21
            except OSError:  # v1.21
                head = b""  # v1.21
            if release_tools._tuple(release_tools.file_version(head)) < release_tools._tuple(wanted):  # v1.21
                old.append(relpath)  # v1.21
    if old:  # v1.21
        raise UpdateError(tr("Die Änderungs-ZIP reicht für diese Installation nicht aus: {anzahl} Dateien wären danach zu alt oder fehlen ({beispiele}). Bitte die Änderungs-ZIP mit der ältesten Ausgangsversion oder ein vollständiges Release nehmen. Es wurde nichts verändert.", anzahl=len(old), beispiele=", ".join(old[:3])))  # v1.21


def _patched_manifest(project_dir: str, release: Release, installed: dict, version_old: str, deleted: list) -> dict:  # v1.21
    """Pruefliste der Installation (release_manifest.json) nach dem Einspielen der Aenderungs-ZIP. Gehoert die vorhandene zu einer anderen Version als das
    Programm (Dateien von Hand eingespielt), gilt fuer die uebrigen Dateien der Stand auf der Festplatte."""  # v1.21
    files = dict(installed["files"])  # v1.21
    if installed.get("version") != version_old:  # v1.21
        for relpath in files:  # v1.21
            local = os.path.join(project_dir, *relpath.split("/"))  # v1.21
            if os.path.isfile(local) and not is_volatile(relpath):  # v1.21
                files[relpath] = {"sha256": sha256_file(local), "size": os.path.getsize(local)}  # v1.21
    for relpath in deleted:  # v1.21
        files.pop(relpath, None)  # v1.21
    with zipfile.ZipFile(release.path) as zf:  # v1.21
        for relpath, original in release.entries.items():  # v1.21
            files[relpath] = {"sha256": release.hashes[relpath], "size": zf.getinfo(original).file_size}  # v1.21
    return dict(installed, version=release.version, files=files, file_count=len(files))  # v1.21


def _add_manifest(project_dir: str, release: Release, plan: Plan, installed: dict) -> None:  # v1.21
    """Die Pruefliste der Installation gehoert zum Plan der Aenderungs-ZIP: ohne sie meldet der naechste Start Dateien mit anderer Groesse"""  # v1.21
    manifest = _patched_manifest(project_dir, release, installed, plan.version_old, plan.delete)  # v1.21
    if manifest == installed:  # v1.21
        return
    name = release_tools.MANIFEST_NAME  # v1.21
    data = json.dumps(manifest, indent=0, sort_keys=True).encode("utf-8")  # v1.21
    release.generated[name] = data  # v1.21
    release.hashes[name] = hashlib.sha256(data).hexdigest()  # v1.21
    plan.changed.append(name)  # v1.21


def _check_manifest(zf, rel: Release) -> None:  # v1.02
    """Pruefliste (release_manifest.json) des ZIP lesen und mit den Dateien vergleichen. Ein ZIP ohne gueltige Pruefliste ist kein vollstaendiges Release
    (zum Beispiel eine Sammlung geaenderter Dateien) und wird nicht installiert. Mit MLL_UPDATE_ALLOW_NO_MANIFEST=1 laesst sich das fuer Notfaelle umgehen."""
    name = release_tools.MANIFEST_NAME  # v1.02
    if name not in rel.entries:  # v1.02
        if os.environ.get("MLL_UPDATE_ALLOW_NO_MANIFEST") == "1":  # v1.02
            return  # v1.02
        raise UpdateError("Das ZIP enthält keine Prüfliste (release_manifest.json). Es ist kein vollständiges Release (vielleicht nur eine Sammlung geänderter Dateien "  # v1.02
                          "oder ein altes Release). Es wurde nichts verändert.")  # v1.02
    try:  # v1.02
        manifest = release_tools.parse_manifest(zf.read(rel.entries[name]))  # v1.02
    except ValueError as ex:  # v1.02
        raise UpdateError(tr('{ex} Es wurde nichts verändert.', ex=ex)) from ex  # v1.08
    listed = set(manifest["files"])  # v1.02
    present = set(rel.entries) - {name}  # v1.02
    missing, extra = sorted(listed - present), sorted(present - listed)  # v1.02
    differs = sorted(r for r in listed & present if rel.hashes.get(r) != manifest["files"][r].get("sha256"))  # v1.02
    if missing or extra or differs:  # v1.02
        parts = [f"fehlt: {r}" for r in missing[:3]] + [f"weicht ab: {r}" for r in differs[:3]] + [tr('nicht in der Prüfliste: {r}', r=r) for r in extra[:3]]  # v1.08
        examples = "; ".join(parts)  # v1.02
        raise UpdateError(tr('Das ZIP stimmt nicht mit seiner Prüfliste überein ({fehlen} fehlen, {abweichend} weichen ab, {zusaetzlich} zusätzlich): {examples}. Es ist unvollständig oder beschädigt. Es wurde nichts verändert.', fehlen=len(missing), abweichend=len(differs), zusaetzlich=len(extra), examples=examples))  # v1.08
    if manifest.get("version") != rel.version:  # v1.02
        raise UpdateError(tr('Die Version der Prüfliste ({pruefliste}) und die von webmobaledlib.py ({version}) sind verschieden. Es wurde nichts verändert.', pruefliste=manifest.get('version'), version=rel.version))  # v1.08
    rel.manifest = manifest  # v1.02


# ------------------------------------------------------------------ Plan
def make_plan(project_dir: str, release: Release, version_old: str, manifest: dict | None = None) -> Plan:
    manifest = read_manifest() if manifest is None else manifest
    if release.patch_base:  # v1.21
        _check_patch_fits(project_dir, release, version_old)  # v1.21
    known = dict(manifest.get("files", {}))  # v1.02
    installed = release_tools.load_installed_manifest(project_dir)               # Pruefliste der installierten Version (aus dem Release, auch beim ersten Update dieses Verfahrens)  # v1.02
    if installed:  # v1.02
        for rel_name, meta in installed["files"].items():  # v1.02
            known.setdefault(rel_name, meta.get("sha256"))  # v1.02
    known = {name: digest for name, digest in known.items() if _is_clean(name)}  # Issue 523  # v1.22
    plan = Plan(version_old=version_old, version_new=release.version, ignored=sorted(release.ignored), first_update=not known)
    key_old, key_new = release_tools.version_key(version_old), release_tools.version_key(release.version)  # v1.02
    plan.downgrade = bool(key_old and key_new and key_new < key_old)  # v1.02
    for relpath in sorted(release.entries):
        local = os.path.join(project_dir, *relpath.split("/"))
        if not os.path.isfile(local):
            plan.new.append(relpath)
            continue
        local_hash = sha256_file(local)
        if local_hash == release.hashes[relpath] or is_volatile(relpath):             # vom Programm geaendert: kein Unterschied, wird nicht ersetzt  # v1.05
            plan.same += 1
            continue
        plan.changed.append(relpath)
        if relpath in known and known[relpath] != local_hash:
            plan.local_modified.append(relpath)
    release_lower = {name.lower(): name for name in release.entries}  # v1.11
    # for relpath in sorted(known):  # v1.21 (entfallen)
    for relpath in sorted(set(known) & set(release.deleted) if release.patch_base else known):      # Aenderungs-ZIP: nur, was sie ausdruecklich als entfallen nennt  # v1.21
        if relpath not in release.entries and not is_protected(relpath) and not is_volatile(relpath) and os.path.isfile(os.path.join(project_dir, *relpath.split("/"))) \
                and not same_file_other_spelling(project_dir, relpath, release_lower):  # v1.11
            plan.delete.append(relpath)
    if release.patch_base:  # v1.21
        plan.first_update = False                               # der Hinweis dazu gilt nur fuer ein vollstaendiges Release  # v1.21
        plan.confirm_delete = plan.many_deletes  # v1.21
        if installed:  # v1.21
            _add_manifest(project_dir, release, plan, installed)  # v1.21
        release.tracked = {name: digest for name, digest in {**known, **release.hashes}.items() if name not in plan.delete}  # v1.21
    # if known:                                                                      # Schutz vor einem unvollstaendigen oder falschen ZIP  # v1.02  # v1.21 (entfallen)
    elif known:                                                                    # Schutz vor einem unvollstaendigen oder falschen ZIP  # v1.02  # v1.21
        if len(release.entries) < MIN_RATIO_KNOWN * len(known):  # v1.02
            raise UpdateError(tr('Das ZIP enthält nur {anzahl} Dateien, die installierte Version hat {installiert}. Es ist unvollständig oder gehört nicht zu diesem Programm. Es wurde nichts verändert.', anzahl=len(release.entries), installiert=len(known)))  # v1.08
        if len(plan.delete) > MAX_DELETE:  # v1.02
            plan.confirm_delete = True                          # kein Abbruch mehr: der Anwender wird gefragt, ob wirklich so viele Dateien geloescht werden sollen (ein unvollstaendiges ZIP faengt die Pruefung auf die Zahl der Dateien ab)  # v1.10
    changed_all = set(plan.new) | set(plan.changed)
    plan.requirements_changed = bool(changed_all & {"install/requirements-web.txt", "pi/requirements-pi.txt", CONSTRAINTS_FILE})  # v1.18
    plan.pi_changed = any(r.startswith("pi/") for r in changed_all | set(plan.delete))
    return plan


# def prepare(zip_path: str, project_dir: str, version_old: str):  # v1.21 (entfallen)
def prepare(zip_path: str, project_dir: str, version_old: str, source_name: str = ""):  # v1.21
    """ZIP pruefen und mit dem installierten Stand vergleichen (laeuft in einem Hintergrund-Thread). source_name: Dateiname oder Link der eigenen Quelle"""  # v1.21
    # release = open_release(zip_path)  # v1.21 (entfallen)
    release = open_release(zip_path, source_name)  # v1.21
    return release, make_plan(project_dir, release, version_old)


# ------------------------------------------------------------------ Anwenden
def _target_mode(local: str, relpath: str):
    """Rechte der neuen Datei: bei einer vorhandenen Datei deren Rechte, sonst ausfuehrbar fuer Skripte"""
    if os.name == "nt":
        return None
    try:
        return stat.S_IMODE(os.stat(local).st_mode)
    except OSError:
        name = relpath.rsplit("/", 1)[-1]
        return 0o755 if name.endswith(EXEC_SUFFIXES) or name in EXEC_NAMES else 0o644


def _remove_empty_dirs(start: str, project_dir: str) -> None:
    folder = start
    root = os.path.abspath(project_dir)
    while os.path.abspath(folder) != root and os.path.abspath(folder).startswith(root + os.sep):
        try:
            os.rmdir(folder)                                   # nur, wenn leer
        except OSError:
            break
        folder = os.path.dirname(folder)


class _Failed(Exception):  # v1.03
    """Ein Schritt des Updates ist fehlgeschlagen (Datei, Meldung): das ganze Update wird zurueckgenommen"""  # v1.03

    def __init__(self, relpath, message):  # v1.03
        super().__init__(f"{relpath}: {message}")  # v1.03
        self.relpath, self.message = relpath, message  # v1.03


def _write_one(zf, release: Release, project_dir: str, relpath: str) -> None:  # v1.03
    """Eine Datei aus dem ZIP schreiben: Hilfsdatei, Pruefsumme, dann ersetzen"""  # v1.03
    local = os.path.join(project_dir, *relpath.split("/"))  # v1.03
    tmp = local + ".update.tmp"  # v1.03
    try:  # v1.03
        mode = _target_mode(local, relpath)  # v1.03
        os.makedirs(os.path.dirname(local), exist_ok=True)  # v1.03
        digest = hashlib.sha256()  # v1.03
        # with zf.open(release.entries[relpath]) as src, open(tmp, "wb") as out:  # v1.03  # v1.21 (entfallen)
        with (io.BytesIO(release.generated[relpath]) if relpath in release.generated else zf.open(release.entries[relpath])) as src, open(tmp, "wb") as out:  # v1.21
            for chunk in iter(lambda: src.read(65536), b""):  # v1.03
                digest.update(chunk)  # v1.03
                out.write(chunk)  # v1.03
            out.flush()  # v1.03
            try:  # v1.03
                os.fsync(out.fileno())  # v1.03
            except OSError:  # v1.03
                pass  # v1.03
        if digest.hexdigest() != release.hashes[relpath]:                 # beim Schreiben veraendert (Festplatte, Virenscanner, Sicherungsprogramm)?  # v1.03
            raise OSError("die geschriebene Datei weicht vom Release ab (Prüfsumme)")  # v1.03
        if mode is not None:  # v1.03
            os.chmod(tmp, mode)  # v1.03
        os.replace(tmp, local)  # v1.03
    except OSError as ex:  # v1.03
        logger.warning("Update: %s nicht geschrieben: %s", relpath, ex)  # v1.03
        try:  # v1.03
            os.remove(tmp)  # v1.03
        except OSError:  # v1.03
            pass  # v1.03
        raise _Failed(relpath, str(ex)) from ex  # v1.03


def _delete_one(project_dir: str, relpath: str) -> None:  # v1.03
    local = os.path.join(project_dir, *relpath.split("/"))  # v1.03
    try:  # v1.03
        if os.path.isfile(local):  # v1.03
            os.remove(local)  # v1.03
        _remove_empty_dirs(os.path.dirname(local), project_dir)  # v1.03
    except OSError as ex:  # v1.03
        logger.warning("Update: %s nicht geloescht: %s", relpath, ex)  # v1.03
        raise _Failed(relpath, str(ex)) from ex  # v1.03


def _verify(project_dir: str, release: Release, relpaths: list) -> None:  # v1.03
    """Geschriebene Dateien noch einmal lesen: Pruefsumme, und Python-Dateien muessen sich kompilieren lassen"""  # v1.03
    for relpath in relpaths:  # v1.03
        local = os.path.join(project_dir, *relpath.split("/"))  # v1.03
        try:  # v1.03
            with open(local, "rb") as fh:  # v1.03
                data = fh.read()  # v1.03
        except OSError as ex:  # v1.03
            raise _Failed(relpath, f"nach dem Schreiben nicht lesbar ({ex})") from ex  # v1.03
        if hashlib.sha256(data).hexdigest() != release.hashes[relpath]:  # v1.03
            raise _Failed(relpath, "nach dem Schreiben weicht die Datei vom Release ab (Prüfsumme)")  # v1.03
        if relpath.endswith(".py"):  # v1.03
            with warnings.catch_warnings():  # v1.03
                warnings.simplefilter("ignore")  # v1.03
                try:  # v1.03
                    compile(data, relpath, "exec")  # v1.03
                except (SyntaxError, ValueError) as ex:  # v1.03
                    if relpath in release_tools.LEGACY_UNCOMPILABLE:  # v1.03
                        continue  # v1.03
                    raise _Failed(relpath, f"Syntaxfehler ({ex})") from ex  # v1.03


def apply(project_dir: str, release: Release, plan: Plan, progress=None, allow_downgrade: bool = False, allow_many_delete: bool = False) -> Result:  # v1.10
    """Plan ausfuehren, ALLES ODER NICHTS: sichern, Journal schreiben, neue und geaenderte Dateien schreiben, veraltete loeschen, alles pruefen, zuletzt recover.py,
    webmobaledlib.py und release_manifest.json, Journal loeschen, Liste der installierten Dateien erneuern. Schlaegt ein Schritt fehl, wird der alte Stand aus der
    Sicherung wiederhergestellt (UpdateError). Bricht der Prozess mittendrin ab, macht recover.py beim naechsten Start das Update rueckgaengig.
    Ein ZIP mit aelterer Version wird nur mit allow_downgrade=True installiert (ausdrueckliche Bestaetigung des Anwenders).
    Werden mehr als MAX_DELETE Dateien geloescht, geschieht das nur mit allow_many_delete=True (ebenfalls nach ausdruecklicher Bestaetigung)."""
    if plan.downgrade and not allow_downgrade:  # v1.02
        raise UpdateError(tr('Das ZIP hat die ältere Version {neue_version} (installiert: {installierte_version}). Ohne ausdrückliche Bestätigung wird nichts verändert.', neue_version=plan.version_new, installierte_version=plan.version_old))  # v1.08
    if len(plan.delete) > MAX_DELETE and not allow_many_delete:  # v1.10
        raise UpdateError(tr('Das Update würde {anzahl} Dateien löschen (mehr als {grenze}). Es wurde nichts verändert.', anzahl=len(plan.delete), grenze=MAX_DELETE))  # v1.08
    result = Result()
    new_set = set(plan.new)  # v1.03
    first = [r for r in plan.new + plan.changed if r not in recover.LAST_FILES]  # v1.03
    final = [r for r in recover.LAST_FILES if r in new_set or r in plan.changed]            # zuletzt: ein Abbruch davor laesst das alte Programm startbar  # v1.03
    todo = len(first) + len(plan.delete) + len(final)  # v1.03
    done = 0
    if todo:
        backup_root = userdata.path("update_backup")
        result.backup = os.path.join(backup_root, time.strftime("%Y%m%d-%H%M%S"))
        for relpath in plan.changed + plan.delete:             # sichern, was ersetzt oder geloescht wird
            source = os.path.join(project_dir, *relpath.split("/"))
            target = os.path.join(result.backup, *relpath.split("/"))
            try:
                os.makedirs(os.path.dirname(target), exist_ok=True)
                shutil.copy2(source, target)
            except OSError as ex:
                # raise UpdateError(tr('Die Sicherung von {relpath} ist fehlgeschlagen ({ex}). Es wurde nichts veraendert.', relpath=relpath, ex=ex)) from ex  # v1.08  # v1.20 (entfallen)
                raise UpdateError(tr('Die Sicherung von {relpath} ist fehlgeschlagen ({ex}). Es wurde nichts verändert.', relpath=relpath, ex=ex)) from ex  # v1.08  # v1.20
        journal = {"format": recover.FORMAT, "state": "applying", "started": time.strftime("%Y-%m-%d %H:%M:%S"), "version_old": plan.version_old,  # v1.03
                   "version_new": release.version, "backup": os.path.abspath(result.backup),  # v1.03
                   "ops": [{"path": r, "kind": "new" if r in new_set else "changed"} for r in first] + [{"path": r, "kind": "delete"} for r in plan.delete] +  # v1.03
                          [{"path": r, "kind": "new" if r in new_set else "changed"} for r in final]}  # v1.03
        try:
            recover.write_journal(project_dir, journal)  # v1.03
        except OSError as ex:
            # raise UpdateError(tr('Das Journal des Updates konnte nicht geschrieben werden ({ex}). Es wurde nichts veraendert.', ex=ex)) from ex  # v1.08  # v1.20 (entfallen)
            raise UpdateError(tr('Das Journal des Updates konnte nicht geschrieben werden ({ex}). Es wurde nichts verändert.', ex=ex)) from ex  # v1.08  # v1.20
        try:  # v1.03
            with zipfile.ZipFile(release.path) as zf:  # v1.03
                for relpath in first:  # v1.03
                    _write_one(zf, release, project_dir, relpath)  # v1.03
                    result.written.append(relpath)  # v1.03
                    done += 1  # v1.03
                    if progress:  # v1.03
                        progress(done, todo, relpath)  # v1.03
                for relpath in plan.delete:  # v1.03
                    _delete_one(project_dir, relpath)  # v1.03
                    result.deleted.append(relpath)  # v1.03
                    done += 1  # v1.03
                    if progress:  # v1.03
                        progress(done, todo, relpath)  # v1.03
                _verify(project_dir, release, first)  # v1.03
                for relpath in final:  # v1.03
                    _write_one(zf, release, project_dir, relpath)  # v1.03
                    result.written.append(relpath)  # v1.03
                    done += 1  # v1.03
                    if progress:  # v1.03
                        progress(done, todo, relpath)  # v1.03
                _verify(project_dir, release, final)  # v1.03
        except _Failed as ex:  # v1.03
            restored, problems = recover.rollback(project_dir, journal)  # v1.03
            if not problems:  # v1.03
                recover.clear_journal(project_dir)  # v1.03
                raise UpdateError(tr('Das Update ist fehlgeschlagen ({datei}: {meldung}). Der vorherige Stand wurde automatisch wiederhergestellt ({restored} Dateien), es ist nichts verändert. Bitte das Programm beenden, was die Datei sperrt (Sicherungs- oder Virenprogramm), und das Update wiederholen.', datei=ex.relpath, meldung=ex.message, restored=restored)) from ex  # v1.08
            raise UpdateError(tr('Das Update ist fehlgeschlagen ({datei}: {meldung}), und das Zurücksetzen war nicht vollständig ({probleme}). Beim nächsten Start versucht das Programm es erneut. Hilft das nicht: repair.py ausführen (Anleitung, Abschnitt 9.6).', datei=ex.relpath, meldung=ex.message, probleme='; '.join(problems[:3]))) from ex  # v1.08
        except BaseException:                                  # unerwarteter Fehler oder Abbruch: den alten Stand wiederherstellen und den Fehler weitergeben  # v1.03
            _, problems = recover.rollback(project_dir, journal)  # v1.03
            if not problems:  # v1.03
                recover.clear_journal(project_dir)  # v1.03
            raise  # v1.03
        recover.clear_journal(project_dir)  # v1.03
    # write_manifest(release.version, dict(release.hashes))  # v1.03  # v1.21 (entfallen)
    write_manifest(release.version, dict(release.tracked or release.hashes))  # v1.21
    _prune_backups()
    try:  # v1.03
        # cache_release(release.path, release.version)  # v1.03  # v1.21 (entfallen)
        if not release.patch_base:                              # repair.py braucht ein vollstaendiges Release  # v1.21
            cache_release(release.path, release.version)  # v1.03  # v1.21
    except OSError:  # v1.03
        logger.warning("Das Release konnte nicht zwischengespeichert werden", exc_info=True)  # v1.03
    logger.info("Update auf %s: %d geschrieben, %d geloescht, Sicherung %s", release.version, len(result.written), len(result.deleted), result.backup or "-")  # v1.03
    return result


# ------------------------------------------------------------------ Zwischenspeicher der letzten Release-ZIP (fuer repair.py ohne Internet)
CACHE_KEPT = 2  # v1.03


def cache_dir() -> str:  # v1.03
    return userdata.path("release_cache")  # v1.03


def cache_release(zip_path: str, version: str) -> str:  # v1.03
    """Das installierte Release (ZIP) im Datenordner aufheben, die letzten CACHE_KEPT bleiben"""  # v1.03
    key = release_tools.version_key(version)  # v1.03
    name = f"webmobaledlib_{key[0]}.{key[1]:02d}.zip" if key else "webmobaledlib_x.zip"  # v1.03
    folder = cache_dir()  # v1.03
    os.makedirs(folder, exist_ok=True)  # v1.03
    dest = os.path.join(folder, name)  # v1.03
    tmp = dest + ".tmp"  # v1.03
    shutil.copy2(zip_path, tmp)  # v1.03
    os.replace(tmp, dest)  # v1.03
    def sort_key(file_name):  # v1.03
        match = re.match(r"webmobaledlib_(\d+)\.(\d+)\.zip$", file_name)  # v1.03
        return ((int(match.group(1)), int(match.group(2))) if match else (0, 0), os.path.getmtime(os.path.join(folder, file_name)))  # v1.03
    names = sorted((n for n in os.listdir(folder) if n.startswith("webmobaledlib_") and n.endswith(".zip")), key=sort_key)  # v1.03
    for old in names[:-CACHE_KEPT]:  # v1.03
        try:  # v1.03
            os.remove(os.path.join(folder, old))  # v1.03
        except OSError:  # v1.03
            pass  # v1.03
    return dest  # v1.03


def _prune_backups() -> None:
    root = userdata.path("update_backup")
    try:
        old = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))[:-BACKUPS_KEPT]
    except OSError:
        return
    for name in old:
        shutil.rmtree(os.path.join(root, name), ignore_errors=True)


# ------------------------------------------------------------------ Python-Pakete
CONSTRAINTS_FILE = "install/constraints-web.txt"  # v1.18: getestete Paketversionen fuer pip -c (alle Systeme)


def requirements_file(project_dir: str) -> str:
    """Anforderungen der Python-Pakete: Raspberry Pi (Dienst) pi/requirements-pi.txt, sonst install/requirements-web.txt"""
    name = os.path.join("pi", "requirements-pi.txt") if os.environ.get("INVOCATION_ID") else os.path.join("install", "requirements-web.txt")
    return os.path.join(project_dir, name)


def pip_install(project_dir: str, timeout: float = 900.0):
    """Pakete der Python-Umgebung auf den Stand der Anforderungen bringen. Gibt (ok, Ausgabe) zurueck."""
    req = requirements_file(project_dir)
    if not os.path.isfile(req):
        return True, "Keine Anforderungsdatei gefunden: nichts zu installieren."
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "--prefer-binary", "-r", req]  # v1.18
    constraints = os.path.join(project_dir, *CONSTRAINTS_FILE.split("/"))  # v1.18
    if os.path.isfile(constraints):  # v1.18
        cmd += ["-c", constraints]  # v1.18
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as ex:
        return False, str(ex)
    tail = "\n".join((proc.stdout + proc.stderr).strip().splitlines()[-12:])
    return proc.returncode == 0, tail


def describe(plan: Plan, limit: int = 40) -> list:
    """Zeilen fuer die Anzeige: was wird neu geschrieben, geaendert, geloescht"""
    lines = []
    for title, items in (("Neu", plan.new), ("Geändert", plan.changed), ("Wird gelöscht (nicht mehr im Release)", plan.delete)):
        if items:
            lines.append(f"{title} ({len(items)}):")
            lines += [f"    {i}" for i in items[:limit]]
            if len(items) > limit:
                lines.append(tr('    ... und {anzahl} weitere', anzahl=len(items) - limit))  # v1.08
    return lines
