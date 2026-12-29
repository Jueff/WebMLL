# Datei-Version: 1.01 (2026-12-28) - web_instance.py
# ----------------------------------------------------------------------------------------------
# Name:           web_instance.py
# Path:           _web/web_instance.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Issue 431: zusätzlich eine Sperre für den Datenordner (acquire_data_dir). Zeilen mit '# v1.01'
#   1.00  2026-10-15  Neu: nur eine Instanz je Port
# ----------------------------------------------------------------------------------------------
"""Nur eine Instanz je Port: Sperrdatei im Datenordner.

Der Start dauert auf langsamen Rechnern 10 bis 30 Sekunden, bevor der Port geoeffnet wird. Wer in dieser Zeit das Symbol noch einmal
anklickt, startet eine zweite Instanz, die erst am Ende mit "address already in use" scheitert (und bis dahin die Dateien nutzt).
Die Sperre gehoert dem Prozess und wird vom Betriebssystem freigegeben, wenn er endet (auch bei einem Absturz): es gibt keine veralteten
Sperrdateien.
"""
from __future__ import annotations

import errno
import os

import userdata

_BUSY = (errno.EACCES, errno.EAGAIN, errno.EDEADLK)


def acquire_data_dir():  # v1.01
    """Sperre für den Datenordner holen: Zwei Instanzen auf verschiedenen Ports würden dieselben Dateien schreiben. Rückgabe wie acquire."""  # v1.01
    return _acquire("webmobaledlib-data.lock")  # v1.01


def acquire(port: int):
    """Sperre fuer diesen Port holen. Gibt die offene Datei zurueck (bis zum Ende des Prozesses offen halten), None wenn eine andere
    Instanz sie haelt, und False, wenn keine Sperre moeglich ist (dann ohne Sperre weitermachen: nie den Start verhindern)."""
    return _acquire(f"webmobaledlib-{port}.lock")  # v1.01


def _acquire(name: str):  # v1.01
    try:
        # fh = open(userdata.path(f"webmobaledlib-{port}.lock"), "a+")  # v1.01 (entfallen)
        fh = open(userdata.path(name), "a+")  # v1.01
        fh.seek(0, os.SEEK_END)
        if fh.tell() == 0:
            fh.write("lock\n")
            fh.flush()
        fh.seek(0)
    except OSError:
        return False
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as ex:
        fh.close()
        return None if ex.errno in _BUSY else False
    except ImportError:
        fh.close()
        return False
    return fh
