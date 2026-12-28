# Datei-Version: 1.02 (2026-12-28) - headless_tempdir.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_tempdir.py
# Path:           headless/headless_tempdir.py
# Version:        1.02
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Issue 447: einen Ordner dieses Laufs vorzeitig löschen (remove_file_folder). Zeilen mit '# v1.02'
#   1.01  2026-12-27  Issue 356: räumt auch alte Ordner mll_view_, mll_log_ und mll_drop_ auf. Zeile mit '# v1.01'
#   1.00  2026-12-21  Neu: gemeinsamer, aufgeräumter Temp-Ordner (Download, Upload, Timeline-Export legten je Vorgang einen Ordner mll_dl_, mll_up_, mll_pcf_ an, der nie gelöscht wurde)
# ----------------------------------------------------------------------------------------------
"""Temporäre Ordner des Programms an einer Stelle, die beim Beenden und beim nächsten Start aufgeräumt wird.

Vorher legten Download (mll_dl_), Upload (mll_up_) und Timeline-Export (mll_pcf_, mll_pcf_zip_) je Vorgang einen Ordner mit ``tempfile.mkdtemp`` im Temp-Ordner des
Systems an und löschten ihn nie. Jetzt liegen alle unter einem Ordner ``mll_run_<Zufall>`` je Programmlauf:
* beim Beenden löscht ``atexit`` den Ordner,
* beim ersten Aufruf von ``run_dir`` werden Reste früherer Läufe gelöscht (Ordner ``mll_run_*`` und die alten Einzelordner ``mll_dl_*``, ``mll_up_*``, ``mll_pcf_*``,
  ``mll_pcf_zip_*``), die länger als ``MAX_AGE_HOURS`` nicht verändert wurden. Die Frist schützt andere Programminstanzen, die gerade laufen.
Unter Windows bleibt ein Ordner stehen, wenn beim Beenden noch eine Datei darin offen ist (zum Beispiel die Protokolldateien eines Tests mit MLL_DATA_DIR); ihn löscht dann der nächste Start nach der Frist.
Die Funktionen nehmen den Temp-Ordner als Parameter (Tests), Standard ist ``tempfile.gettempdir()``."""
from __future__ import annotations

import atexit
import glob
import logging
import os
import shutil
import tempfile
import time

logger = logging.getLogger(__name__)

RUN_PREFIX = "mll_run_"
OLD_PREFIXES = ("mll_dl_", "mll_up_", "mll_pcf_", "mll_view_", "mll_log_", "mll_drop_")  # v1.01  frühere Einzelordner (mll_pcf_ deckt mll_pcf_zip_ mit ab)
MAX_AGE_HOURS = 24.0

_run_dir: str | None = None
_cleaned = False


def cleanup_old(temp_root: str | None = None, max_age_hours: float = MAX_AGE_HOURS, now: float | None = None) -> int:
    """Reste früherer Läufe löschen (Ordner, die länger als max_age_hours nicht verändert wurden). Rückgabe: Zahl der gelöschten Ordner."""
    root = temp_root or tempfile.gettempdir()
    limit = (now if now is not None else time.time()) - max_age_hours * 3600
    removed = 0
    for prefix in (RUN_PREFIX,) + OLD_PREFIXES:
        for path in glob.glob(os.path.join(glob.escape(root), glob.escape(prefix) + "*")):
            try:
                if os.path.isdir(path) and not os.path.islink(path) and os.path.getmtime(path) < limit:
                    shutil.rmtree(path, ignore_errors=True)
                    removed += not os.path.exists(path)
            except OSError:                              # noqa: BLE001  (gerade von einem anderen Prozess gelöscht)
                pass
    return removed


def run_dir(temp_root: str | None = None) -> str:
    """Temp-Ordner dieses Programmlaufs (wird beim ersten Aufruf angelegt und beim Beenden gelöscht)."""
    global _run_dir, _cleaned
    if _run_dir is None or not os.path.isdir(_run_dir):
        if not _cleaned:
            _cleaned = True
            try:
                n = cleanup_old(temp_root)
                if n:
                    logger.info("%d alte temporäre Ordner gelöscht", n)
            except Exception:                            # noqa: BLE001  (Aufräumen darf nie stören)
                logger.exception("Alte temporäre Ordner nicht gelöscht")
        _run_dir = tempfile.mkdtemp(prefix=RUN_PREFIX, dir=temp_root)
        atexit.register(remove_run_dir)
    return _run_dir


def new_folder(prefix: str = "mll_", temp_root: str | None = None) -> str:
    """Neuen, leeren Ordner im Temp-Ordner dieses Laufs anlegen (Ersatz für tempfile.mkdtemp)."""
    return tempfile.mkdtemp(prefix=prefix, dir=run_dir(temp_root))


def remove_file_folder(path: str) -> None:  # v1.02
    """Datei samt ihrem Ordner löschen, wenn new_folder ihn angelegt hat. Andere Dateien, zum Beispiel das Protokoll, bleiben."""  # v1.02
    folder = os.path.dirname(os.path.abspath(path))  # v1.02
    if _run_dir and os.path.dirname(folder) == os.path.abspath(_run_dir):  # v1.02
        shutil.rmtree(folder, ignore_errors=True)  # v1.02


def remove_run_dir() -> None:
    """Temp-Ordner dieses Laufs löschen (beim Beenden)."""
    global _run_dir
    if _run_dir:
        shutil.rmtree(_run_dir, ignore_errors=True)
        _run_dir = None
