# Datei-Version: 1.04 (2026-12-25) - main_page.py
# ----------------------------------------------------------------------------------------------
# Name:           main_page.py
# Path:           _web/main/main_page.py
# Version:        1.04
# Last Update:    2026-12-25
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-25  Version 6.73 (Issue 234): Bereiche Bearbeiten und Testtasten. Zeilen mit '# v1.04'
#   1.03  2026-12-25  Version 6.71 (Issue 234): Bereiche Blattreiter und Grafik. Zeilen mit '# v1.03'
#   1.02  2026-12-25  Version 6.70 (Issue 234): Bereiche Verbindung und Hochladen. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.69 (Issue 234): Bereiche Update, Drucken und Suche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.68, Issue 234): gemeinsames Objekt der Hauptseite mit den Bereichen Speichern und Beenden
# ----------------------------------------------------------------------------------------------
"""Gemeinsames Objekt der Hauptseite eines Browserfensters.

build_page() in webmobaledlib.py legt es bei jedem Seitenaufbau neu an, nie einmal fuer das ganze Programm: Jedes Browserfenster hat eigene Elemente.
Die Bereiche erreichen Elemente und andere Bereiche erst beim Aufruf ueber dieses Objekt (zum Beispiel self.page.saving.save_now()),
weil manche Elemente beim Aufbau erst nach ihnen entstehen."""
from _web.main.connection import Connection  # v1.02
from _web.main.dcc_buttons import DccButtons  # v1.04
from _web.main.editing import Editing  # v1.04
from _web.main.graphics import Graphics  # v1.03
from _web.main.printing import Printing  # v1.01
from _web.main.quit import Quit
from _web.main.saving import Saving
from _web.main.search import Search  # v1.01
from _web.main.sheet_tabs import SheetTabs  # v1.03
from _web.main.update import Update  # v1.01
from _web.main.upload import Upload  # v1.02


class MainPage:
    """Zustand, Elemente und Bereiche der Hauptseite eines Browserfensters"""

    def __init__(self, ctrl, wb, state, version, here, log_info):  # v1.01
        self.ctrl = ctrl                           # HeadlessAppController (einer fuer das Programm)
        self.wb = wb                               # Arbeitsmappe des Programm Generators
        self.state = state                         # Zustand der Seite: aktives Blatt (ws), Vorgang laeuft (busy) ...
        self.version = version                     # VERSION aus webmobaledlib.py
        self.here = here                           # Ordner von webmobaledlib.py  # v1.01
        self.log_info = log_info                   # Protokoll: {"file": Datei oder None, "level": Stufe}  # v1.01
        self.shapes_debug = None                   # Symbole und Testtasten im Protokoll (MLL_DEBUG_SHAPES)  # v1.04
        self.timing_debug = None                   # Zeitmessung im Protokoll (MLL_DEBUG_TIMING)  # v1.04

        # Elemente: build_page() traegt sie nach dem Aufbau ein, grid, grid_wrap, Knopf und Statuszeile schon vorher  # v1.01  # v1.02  # v1.04
        self.autosave_label = None                 # Text „Zwischengespeichert“ in der Menuezeile
        self.tabs = None                           # Reiter
        self.zugziel_state = None                  # Reiter Zugzielanzeiger: {"view": Ansicht oder None}

        self.grid = None                           # Tabelle des Programm Generators (AG Grid)  # v1.01
        self.loop = None                           # Ereignisschleife der Oberflaeche  # v1.01
        self.find_input = None                     # Suchfeld  # v1.01
        self.find_word = None                      # Suche: Haken „Wort“  # v1.01
        self.find_all = None                       # Suche: Haken „Alle“ (alle Blaetter)  # v1.01
        self.find_count = None                     # Suche: Anzeige „3 / 12“  # v1.01

        self.generator = None                      # Seite des Programm Generators (Prog_Generator.py), eine fuer das Programm  # v1.02
        self.conn_label = None                     # Kopfzeile: Verbindung zur LichtMaschine  # v1.02
        self.connect_btn = None                    # Kopfzeile: Knopf „Mit LichtMaschine verbinden“  # v1.02
        self.connect_arrow = None                  # Kopfzeile: Pfeil neben dem Knopf  # v1.02
        self.status_label = None                   # Meldung des Programms  # v1.02

        self.find_row = None                       # Suche: Rahmen um alle Felder  # v1.03
        self.grid_wrap = None                      # Traeger der Tabelle  # v1.03
        self.view_toggle = None                    # Umschalter Tabelle, Grafik, Beides  # v1.03

        # Funktionen, die noch in build_page() (oder webmobaledlib.py) stehen: build_page() traegt sie nach dem Aufbau ein,
        # activate und load_sheet_dict schon vorher, weil die Blattreiter sie beim Aufbau brauchen  # v1.03
        self.activate = None  # v1.01
        self.collect_icons = None  # v1.03
        self.collect_test_buttons = None  # v1.04
        self.enable_column = None  # v1.01
        self.fire_selection_event = None  # v1.03
        self.focus_cell = None  # v1.01
        self.graph_test_buttons = None  # v1.03
        self.icon_column = None  # v1.03
        self.icon_large_url = None  # v1.03
        self.is_libraries_sheet = None  # v1.04
        self.last_column = None  # v1.01
        self.load_sheet_dict = None  # v1.03
        self.offer_download = None  # v1.01
        self.open_macro_dialog = None  # v1.03
        self.readonly_columns = None  # v1.04
        self.recalc_led_start = None  # v1.04
        self.run_command = None
        self.run_in_worker = None  # v1.03
        self.shapes_report = None  # v1.04
        self.show = None  # v1.03
        self.sync_all_sheets = None
        self.sync_shapes = None  # v1.04
        self.typ_column = None  # v1.01

        # Bereiche
        self.saving = Saving(self)
        self.quit = Quit(self)
        self.update = Update(self)  # v1.01
        self.printing = Printing(self)  # v1.01
        self.search = Search(self)  # v1.01
        self.connection = Connection(self)  # v1.02
        self.upload = Upload(self)  # v1.02
        self.sheet_tabs = SheetTabs(self)  # v1.03
        self.graphics = Graphics(self)  # v1.03
        self.editing = Editing(self)  # v1.04
        self.dcc_buttons = DccButtons(self)  # v1.04
