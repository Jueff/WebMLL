# Datei-Version: 1.00 (2026-12-27) - web_shared_jobs.py
# ----------------------------------------------------------------------------------------------
# Name:           web_shared_jobs.py
# Path:           _web/web_shared_jobs.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu: Vorgaenge aller Browserfenster zusammen (SHARED_JOBS, SharedState). Vorher war state["busy"] je Browserfenster getrennt:
#                     ein zweites Fenster konnte waehrend eines Uploads ein weiteres Setup uebertragen oder die Einstellungen aendern.
# ----------------------------------------------------------------------------------------------
"""Vorgaenge, die alle Browserfenster des Programms gemeinsam sperren.

Ein Upload laeuft am Programm (Anschluss, Arbeitsmappe, Verbindung), nicht am Browserfenster.
SHARED_JOBS["n"]: Zahl der laufenden Befehle (MainPage.run_in_worker), SHARED_JOBS["transfer"]: Setup uebertragen laeuft
(auch waehrend der Dialoge davor). SharedState liest 'busy' als wahr, sobald irgendein Fenster einen Vorgang hat.
"""
SHARED_JOBS = {"n": 0, "transfer": 0}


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
