# Datei-Version: 1.00 (2026-12-25) - main_page.py
# ----------------------------------------------------------------------------------------------
# Name:           main_page.py
# Path:           _web/main/main_page.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu (Version 6.68, Issue 234): gemeinsames Objekt der Hauptseite mit den Bereichen Speichern und Beenden
# ----------------------------------------------------------------------------------------------
"""Gemeinsames Objekt der Hauptseite eines Browserfensters.

build_page() in webmobaledlib.py legt es bei jedem Seitenaufbau neu an, nie einmal fuer das ganze Programm: Jedes Browserfenster hat eigene Elemente.
Die Bereiche erreichen Elemente und andere Bereiche erst beim Aufruf ueber dieses Objekt (zum Beispiel self.page.saving.save_now()),
weil manche Elemente beim Aufbau erst nach ihnen entstehen."""
from _web.main.quit import Quit
from _web.main.saving import Saving


class MainPage:
    """Zustand, Elemente und Bereiche der Hauptseite eines Browserfensters"""

    def __init__(self, ctrl, wb, state, version):
        self.ctrl = ctrl                           # HeadlessAppController (einer fuer das Programm)
        self.wb = wb                               # Arbeitsmappe des Programm Generators
        self.state = state                         # Zustand der Seite: aktives Blatt (ws), Vorgang laeuft (busy) ...
        self.version = version                     # VERSION aus webmobaledlib.py

        # Elemente: build_page() traegt sie nach dem Aufbau ein
        self.autosave_label = None                 # Text „Zwischengespeichert“ in der Menuezeile
        self.tabs = None                           # Reiter
        self.zugziel_state = None                  # Reiter Zugzielanzeiger: {"view": Ansicht oder None}

        # Funktionen, die noch in build_page() stehen: build_page() traegt sie nach dem Aufbau ein
        self.connection_after_restore = None
        self.op_undo_redo = None
        self.restart_program = None
        self.run_command = None
        self.sync_all_sheets = None
        self.transfer_setup = None

        # Bereiche
        self.saving = Saving(self)
        self.quit = Quit(self)
