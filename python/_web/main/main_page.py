# Datei-Version: 1.01 (2026-12-25) - main_page.py
# ----------------------------------------------------------------------------------------------
# Name:           main_page.py
# Path:           _web/main/main_page.py
# Version:        1.01
# Last Update:    2026-12-25
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-25  Version 6.69 (Issue 234): Bereiche Update, Drucken und Suche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.68, Issue 234): gemeinsames Objekt der Hauptseite mit den Bereichen Speichern und Beenden
# ----------------------------------------------------------------------------------------------
"""Gemeinsames Objekt der Hauptseite eines Browserfensters.

build_page() in webmobaledlib.py legt es bei jedem Seitenaufbau neu an, nie einmal fuer das ganze Programm: Jedes Browserfenster hat eigene Elemente.
Die Bereiche erreichen Elemente und andere Bereiche erst beim Aufruf ueber dieses Objekt (zum Beispiel self.page.saving.save_now()),
weil manche Elemente beim Aufbau erst nach ihnen entstehen."""
from _web.main.printing import Printing  # v1.01
from _web.main.quit import Quit
from _web.main.saving import Saving
from _web.main.search import Search  # v1.01
from _web.main.update import Update  # v1.01


class MainPage:
    """Zustand, Elemente und Bereiche der Hauptseite eines Browserfensters"""

    def __init__(self, ctrl, wb, state, version, here, log_info):  # v1.01
        self.ctrl = ctrl                           # HeadlessAppController (einer fuer das Programm)
        self.wb = wb                               # Arbeitsmappe des Programm Generators
        self.state = state                         # Zustand der Seite: aktives Blatt (ws), Vorgang laeuft (busy) ...
        self.version = version                     # VERSION aus webmobaledlib.py
        self.here = here                           # Ordner von webmobaledlib.py  # v1.01
        self.log_info = log_info                   # Protokoll: {"file": Datei oder None, "level": Stufe}  # v1.01

        # Elemente: build_page() traegt sie nach dem Aufbau ein, grid gleich nach dem Anlegen der Tabelle  # v1.01
        self.autosave_label = None                 # Text „Zwischengespeichert“ in der Menuezeile
        self.tabs = None                           # Reiter
        self.zugziel_state = None                  # Reiter Zugzielanzeiger: {"view": Ansicht oder None}

        self.grid = None                           # Tabelle des Programm Generators (AG Grid)  # v1.01
        self.loop = None                           # Ereignisschleife der Oberflaeche  # v1.01
        self.find_input = None                     # Suchfeld  # v1.01
        self.find_word = None                      # Suche: Haken „Wort“  # v1.01
        self.find_all = None                       # Suche: Haken „Alle“ (alle Blaetter)  # v1.01
        self.find_count = None                     # Suche: Anzeige „3 / 12“  # v1.01

        # Funktionen, die noch in build_page() stehen: build_page() traegt sie nach dem Aufbau ein
        self.activate = None  # v1.01
        self.connection_after_restore = None
        self.enable_column = None  # v1.01
        self.focus_cell = None  # v1.01
        self.last_column = None  # v1.01
        self.offer_download = None  # v1.01
        self.op_undo_redo = None
        self.run_command = None
        self.sync_all_sheets = None
        self.transfer_setup = None
        self.typ_column = None  # v1.01

        # Bereiche
        self.saving = Saving(self)
        self.quit = Quit(self)
        self.update = Update(self)  # v1.01
        self.printing = Printing(self)  # v1.01
        self.search = Search(self)  # v1.01
