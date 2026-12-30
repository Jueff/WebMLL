# Datei-Version: 1.01 (2026-12-30) - web_shared_jobs.py
# ----------------------------------------------------------------------------------------------
# Name:           web_shared_jobs.py
# Path:           _web/web_shared_jobs.py
# Version:        1.01
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-30  Issue 531: upload_running für Seiten, die selbst verbinden. Zeilen mit '# v1.01'
#   1.00  2026-12-27  Neu: Vorgaenge aller Browserfenster zusammen (SHARED_JOBS, SharedState). Vorher war state["busy"] je Browserfenster getrennt:
#                     ein zweites Fenster konnte waehrend eines Uploads ein weiteres Setup uebertragen oder die Einstellungen aendern.
# ----------------------------------------------------------------------------------------------
"""Vorgaenge, die alle Browserfenster des Programms gemeinsam sperren.

Ein Upload laeuft am Programm (Anschluss, Arbeitsmappe, Verbindung), nicht am Browserfenster.
SHARED_JOBS["n"]: Zahl der laufenden Befehle (MainPage.run_in_worker), SHARED_JOBS["transfer"]: Setup uebertragen laeuft
(auch waehrend der Dialoge davor). SharedState liest 'busy' als wahr, sobald irgendein Fenster einen Vorgang hat.
"""
from headless import headless_process  # v1.01

SHARED_JOBS = {"n": 0, "transfer": 0}


def upload_running():  # v1.01
    """Wird gerade gebaut oder hochgeladen? Dann darf keine Seite von sich aus verbinden: Sie würde dem Hochladen den Anschluss wegnehmen.
    "n" zählt hier nicht mit, dort steht auch der Befehl, der gerade verbindet."""  # v1.01
    return bool(SHARED_JOBS["transfer"] or SHARED_JOBS.get("flash") or headless_process.any_running())  # v1.01


class SharedState(dict):
    """Zustand einer Browserseite. Der Schluessel 'busy' ist wahr, sobald in IRGENDEINEM Browserfenster ein Vorgang laeuft,
    nicht nur im eigenen. Schreiben aendert nur den Wert dieses Fensters."""

    def __getitem__(self, key):
        if key == "busy":
            return bool(dict.get(self, "busy", False) or SHARED_JOBS["n"] > 0)
        return dict.__getitem__(self, key)

    def get(self, key, default=None):
        if key == "busy":
            return self["busy"]
        return dict.get(self, key, default)
