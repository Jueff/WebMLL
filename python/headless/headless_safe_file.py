# Datei-Version: 1.02 (2026-12-28) - headless_safe_file.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_safe_file.py
# Path:           headless/headless_safe_file.py
# Version:        1.02
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Issue 446: write_json auf Wunsch ohne Einrückung (Zwischensicherung). Zeilen mit '# v1.02'
#   1.01  2026-12-28  Issue 437: Art "sync" für die Einstellungen des Tabellenabgleichs, Pfad auch als Path. Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu (Version 7.03, Issues 416 bis 418): Dateien der Anwender sicher schreiben, unlesbare aufheben
# ----------------------------------------------------------------------------------------------
"""Dateien der Anwender (Tabellen, Einstellungen) sicher schreiben und unlesbare aufheben.

  write_json(path, data)   schreibt in eine Hilfsdatei und ersetzt erst dann die Datei. Bei jedem Fehler bleibt die alte Datei, der Fehler geht an den Aufrufer.
  keep_broken(path, kind)  benennt eine unlesbare Datei in <Datei>.defekt_<Zeit> um und merkt die Meldung in PROBLEMS.
                           Gelingt das nicht, holt write_json es vor dem Überschreiben nach.
  take_problems()          gemerkte Meldungen abholen. Den Text dazu bildet _web/web_file_problems.py.

Nur Standardbibliothek: das Modul wird vor der Oberfläche geladen."""
import glob
import json
import logging
import os
import shutil
import time

logger = logging.getLogger(__name__)

MARK = ".defekt_"
MAX_BROKEN = 5                  # so viele aufgehobene Fassungen je Datei bleiben liegen
REPLACE_SECONDS = 2.0           # so lange wird das Ersetzen versucht (Windows: ein Virenscanner hält die Zieldatei kurz fest)

PROBLEMS: list = []             # {"kind", "path", "copy", "error"}, siehe keep_broken
_blocked: dict = {}             # unlesbare Dateien, die sich noch nicht aufheben ließen: Pfad -> copy


def _key(path):
    return os.path.normcase(os.path.abspath(path))


def _replace(source, target):
    end = time.monotonic() + REPLACE_SECONDS
    while True:
        try:
            os.replace(source, target)
            return
        except PermissionError:
            if os.name != "nt" or time.monotonic() > end:
                raise
            time.sleep(0.1)


# def write_json(path, data, *, default=None):  # v1.02 (entfallen)
    # """data als JSON nach path schreiben. Danach steht dort entweder der neue oder unverändert der alte Stand."""  # v1.02 (entfallen)
def write_json(path, data, *, default=None, compact=False):  # v1.02
    """data als JSON nach path schreiben. Danach steht dort entweder der neue oder unverändert der alte Stand. compact: ohne Einrückung, schneller"""  # v1.02
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf8") as handle:
            # json.dump(data, handle, ensure_ascii=False, indent=4, default=default)  # v1.02 (entfallen)
            json.dump(data, handle, ensure_ascii=False, indent=None if compact else 4, default=default)  # v1.02
            handle.flush()
            os.fsync(handle.fileno())
        if _key(path) in _blocked:
            _set_aside(path, _blocked[_key(path)])
            del _blocked[_key(path)]
        _replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def broken_copies(path):
    """Aufgehobene Fassungen einer Datei, die älteste zuerst"""
    return sorted(glob.glob(glob.escape(path + MARK) + "*"))


def _set_aside(path, copy=False):
    base = path + MARK + time.strftime("%Y%m%d_%H%M%S")
    target, number = base, 1
    while os.path.exists(target):
        number += 1
        target = f"{base}_{number}"
    if copy:
        shutil.copy2(path, target)
    else:
        _replace(path, target)
    for old in broken_copies(path)[:-MAX_BROKEN]:
        try:
            os.remove(old)
        except OSError:
            logger.debug("Alte Fassung %s nicht gelöscht", old, exc_info=True)
    return target


def keep_broken(path, kind, error, *, copy=False):
    """Die unlesbare Datei path aufheben, damit das nächste Speichern sie nicht überschreibt.
    kind: "tables", "patterns" (Timeline Editor), "old" (Mappe einer zu alten Version), "settings", "sync" (Tabellenabgleich). copy=True: die Datei bleibt zusätzlich an ihrem Platz."""  # v1.01
    path = os.fspath(path)  # v1.01
    target = ""
    try:
        target = _set_aside(path, copy)
    except OSError as ex:
        logger.warning("Unlesbare Datei %s nicht aufgehoben: %s", path, ex)
        _blocked[_key(path)] = copy
    logger.error("Datei %s nicht lesbar (%s), aufgehoben als %s", path, error, target or "-")
    PROBLEMS.append({"kind": kind, "path": path, "copy": target, "error": str(error)})
    return target


def take_problems():
    result = PROBLEMS[:]
    PROBLEMS.clear()
    return result
