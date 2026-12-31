# Datei-Version: 1.12 (2026-12-31) - main_page.py
# ----------------------------------------------------------------------------------------------
# Name:           main_page.py
# Path:           _web/main/main_page.py
# Version:        1.12
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.12  2026-12-31  Bereich App (Als App installieren). Zeilen mit '# v1.12'
#   1.11  2026-12-28  Während eines Befehls gelten die gemeinsamen Rückrufe seines Fensters (web_active_window). Zeilen mit '# v1.11'
#   1.10  2026-12-28  Issue 447: Adresse und temporäre Datei eines Downloads nach dem Schließen des Dialogs entfernen. Zeilen mit '# v1.10'
#   1.09  2026-12-28  Issues 426 und 428: ein Vorgang gilt erst als beendet, wenn sein Thread endet (auch bei geschlossenem Fenster), Bezug für Dialoge je Vorgang. Zeilen mit '# v1.09'
#   1.08  2026-12-27  Issue 334: Nach einem Befehl werden währenddessen abgezogene Geräte vergessen. Zeilen mit '# v1.08'
#   1.07  2026-12-27  PR 369 (Jueff): Vorgaenge zaehlen fuer alle Browserfenster gemeinsam (SHARED_JOBS). Zeilen mit '# v1.07'
#   1.06  2026-12-25  Version 6.75 (Issue 234): Bereiche Reiter, Einstellungen, Menue und Startablauf. Zeilen mit '# v1.06'
#   1.05  2026-12-25  Version 6.74 (Issue 234): Bereiche Tabelle, Spalten, Auswahl, Befehle und Werkzeugleiste; run_in_worker, offer_download und flush_downloads
#                       stehen jetzt hier. Zeilen mit '# v1.05', Zeilen mit '# v2.16' bis '# v4.90' nennen die Version von webmobaledlib.py, aus der sie stammen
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
import asyncio  # v1.05
import json  # v1.05
import logging  # v1.05
import os  # v1.05
import threading  # v1.08

from nicegui import app as nicegui_app, context, run, ui  # v1.05

from _web import web_dialogs  # v1.05
from _web.main.app_install import AppInstall  # v1.12
from _web.main.columns import Columns  # v1.05
from _web.main.commands import Commands  # v1.05
from _web.main.connection import Connection  # v1.02
from _web.main.dcc_buttons import DccButtons  # v1.04
from _web.main.editing import Editing  # v1.04
from _web.main.graphics import Graphics  # v1.03
from _web.main.menu import Menu  # v1.06
from _web.main.printing import Printing  # v1.01
from _web.main.quit import Quit
from _web.main.saving import Saving
from _web.main.search import Search  # v1.01
from _web.main.selection import Selection  # v1.05
from _web.main.settings import Settings  # v1.06
from _web.main.sheet_tabs import SheetTabs  # v1.03
from _web.main.startup import Startup  # v1.06
from _web.main.tab_pages import TabPages  # v1.06
from _web.main.table import Table  # v1.05
from _web.main.toolbar import Toolbar  # v1.05
from _web.main.update import Update  # v1.01
from _web.web_shared_jobs import SHARED_JOBS  # v1.07
from _web import web_active_window  # v1.11
from headless import headless_ports as HP  # v1.08
from headless import headless_tempdir  # v1.10
from _web.main.upload import Upload  # v1.02
try:  # v1.05
    from _web.web_i18n import tr  # v1.05
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter  # v1.05
    def tr(text, **values):  # v1.05
        return text.format(**values) if values else text  # v1.05

logger = logging.getLogger("webmobaledlib")  # v1.05

# v1.07: SHARED_JOBS (in web_shared_jobs.py): Vorgaenge aller Browserfenster zusammen. Ein Upload laeuft am Programm (Anschluss, Arbeitsmappe, Verbindung),
# nicht am Fenster: ein zweites Fenster darf nicht gleichzeitig hochladen oder die Einstellungen aendern.


KEEP_DOWNLOAD = 60.0  # Sekunden nach dem Schließen des Dialogs, damit ein laufender Download fertig wird  # v1.10


class MainPage:
    """Zustand, Elemente und Bereiche der Hauptseite eines Browserfensters"""

    def __init__(self, ctrl, wb, state, version, here, log_info):  # v1.01
        self.ctrl = ctrl                           # HeadlessAppController (einer fuer das Programm)
        self.wb = wb                               # Arbeitsmappe des Programm Generators
        self.state = state                         # Zustand der Seite: aktives Blatt (ws), Vorgang laeuft (busy) ...
        self.client = None                         # Browserfenster (NiceGUI-Client), traegt build_page() ein  # v1.12
        self.version = version                     # VERSION aus webmobaledlib.py
        self.here = here                           # Ordner von webmobaledlib.py  # v1.01
        self.log_info = log_info                   # Protokoll: {"file": Datei oder None, "level": Stufe}  # v1.01
        self.shapes_debug = None                   # Symbole und Testtasten im Protokoll (MLL_DEBUG_SHAPES)  # v1.04
        self.timing_debug = None                   # Zeitmessung im Protokoll (MLL_DEBUG_TIMING)  # v1.04
        self.scroll_debug = None                   # Bildlaufposition im Protokoll (MLL_DEBUG_SCROLL)  # v1.05
        self.grid_update = None                    # Tabelle senden: "delta" (nur geaenderte Zeilen) oder "full" (MLL_GRID_UPDATE)  # v1.05
        self.row_height_fixed = None               # feste Zeilenhoehe (MLL_ROWHEIGHT)  # v1.05

        # Elemente: build_page() traegt sie nach dem Aufbau ein, die meisten gleich nach dem Anlegen, weil die Bereiche sie schon waehrend des Aufbaus brauchen  # v1.01  # v1.02  # v1.04  # v1.06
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
        self.info = None                           # Zeile unter der Werkzeugleiste: Zeilen des aktiven Blatts  # v1.05
        self.controls_row = None                   # Schaltflaechen des Blatts (zum Beispiel Libraries)  # v1.05
        self.lib_version_label = None              # Kopfzeile: Version der MobaLedLib  # v1.06
        self.lang_active = None                    # Sprache, in der die Seite aufgebaut ist: {"value": Nummer}  # v1.06
        self.dark_mode_el = None                   # Darstellung Hell, Dunkel, Wie System (ui.dark_mode)  # v1.06
        self.sv_state = None                       # Reiter Sicherungsverteiler PRO: {"view": Ansicht oder None}  # v1.05

        # Funktionen, die in webmobaledlib.py stehen: build_page() traegt sie nach dem Aufbau ein  # v1.05  # v1.06
        self.collect_icons = None  # v1.03
        self.collect_test_buttons = None  # v1.04
        self.graph_test_buttons = None  # v1.03
        self.icon_large_url = None  # v1.03
        self.shapes_report = None  # v1.04
        self.sync_shapes = None  # v1.04
        self.test_button_data = None  # v1.05

        # Bereiche
        self.app_install = AppInstall(self)  # v1.12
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
        self.columns = Columns(self)  # v1.05
        self.table = Table(self)  # v1.05
        self.selection = Selection(self)  # v1.05
        self.commands = Commands(self)  # v1.05
        self.toolbar = Toolbar(self)  # v1.05
        self.tab_pages = TabPages(self)  # v1.06
        self.settings = Settings(self)  # v1.06
        self.menu = Menu(self)  # v1.06
        self.startup = Startup(self)  # v1.06

    def offer_download(self, path, name):
        """Dialog "Datei bereit": Speichern unter ... (Dateiauswahl des Browsers, nur Chromium: Edge, Chrome) oder
        normaler Download in den Downloads-Ordner. Der Speichern-unter-Dialog des Browsers darf nur direkt nach einem
        Klick geoeffnet werden; deshalb laeuft der JavaScript-Teil direkt im Klick (js_handler), nicht ueber den Server."""
        url = nicegui_app.add_static_file(local_file=path)
        loop = asyncio.get_running_loop()  # v1.10

        def forget():  # v1.10
            nicegui_app.remove_route(url)  # v1.10
            headless_tempdir.remove_file_folder(path)  # v1.10

        def to_downloads():  # v1.10
            with open(path, "rb") as fh:  # v1.10
                ui.download(fh.read(), name)  # v1.10
            dlg.close()  # v1.10
        js = ("async () => { const name = " + json.dumps(name) + ", url = " + json.dumps(url) + "; "
              "try { if (window.showSaveFilePicker) { "
              "const h = await window.showSaveFilePicker({suggestedName: name}); "
              "const r = await fetch(url); const b = await r.blob(); "
              "const w = await h.createWritable(); await w.write(b); await w.close(); "
              "} else { const a = document.createElement('a'); a.href = url; a.download = name; "
              "document.body.appendChild(a); a.click(); a.remove(); } "
              "} catch (err) { if (!err || err.name !== 'AbortError') alert('Speichern fehlgeschlagen: ' + err); } "
              "emit(); }")
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[520px] max-w-full"):
            ui.label("Datei bereit").classes("text-h6")
            ui.label(name).classes("text-bold")
            ui.label("Speichern unter ... fragt nach dem Speicherort (Edge, Chrome). Sonst landet die Datei im "  # v4.72
                     "Downloads-Ordner.").classes("text-caption text-grey-8 mll-saveas-hint")  # v4.72
            ui.label("Dieser Zugang erlaubt keine Auswahl des Speicherorts: Der Browser bietet sie nur mit Edge oder Chrome "  # v4.72
                     "und nur über https oder auf dem Rechner selbst (localhost) an. Die Datei landet im Downloads-Ordner "  # v4.72
                     "(in den Browser-Einstellungen lässt sich „Vor dem Download nach dem Speicherort fragen“ einschalten).").classes("text-caption text-grey-8 mll-saveas-nohint").style("display: none")  # v4.72
            with ui.row().classes("justify-end w-full"):
                ui.button("Verwerfen", on_click=dlg.close).props("flat").classes("mll-cancel")
                ui.button("In den Downloads-Ordner",
                          # on_click=lambda: (ui.download(open(path, "rb").read(), name), dlg.close())).props("outline")  # v1.10 (entfallen)
                          on_click=to_downloads).props("outline")  # v1.10
                ui.button("Speichern unter ...").classes("mll-default mll-saveas").on("click", lambda: dlg.close(), js_handler=js)  # v4.72 (Klasse mll-saveas)
        dlg.on_value_change(lambda e: None if e.value else loop.call_later(KEEP_DOWNLOAD, forget))  # v1.10
        dlg.open()
        # v4.72: Ohne showSaveFilePicker (Firefox, oder http statt https im Netz) wuerde der Knopf nur in den Downloads-Ordner speichern: ausblenden
        ui.run_javascript("setTimeout(() => { if (typeof window.showSaveFilePicker !== 'function') { "
                          "document.querySelectorAll('.mll-saveas').forEach(e => e.style.display = 'none'); "
                          "document.querySelectorAll('.mll-saveas-hint').forEach(e => e.style.display = 'none'); "
                          "document.querySelectorAll('.mll-saveas-nohint').forEach(e => e.style.display = ''); } }, 150);")  # v4.72

    def flush_downloads(self):
        """Dateien, die ein Befehl "gespeichert" hat (asksaveasfilename), dem Anwender zum Speichern anbieten."""
        for path, name in web_dialogs.take_downloads():
            try:
                if os.path.exists(path):
                    self.offer_download(path, name)
                else:
                    ui.notify(tr('Die Datei {name} wurde nicht erzeugt.', name=name), type="warning")  # v2.16
            except Exception as ex:                  # noqa: BLE001
                logger.exception("Download von %s fehlgeschlagen", name)
                ui.notify(tr('Download fehlgeschlagen: {ex}', ex=ex), type="negative")  # v2.16

    async def run_in_worker(self, fn):
        """fn im Worker-Thread ausfuehren. Dialoge (MsgBox/InputBox) erscheinen waehrenddessen im
        Browser, der Worker wartet auf die Antwort. Waehrenddessen sind weitere Befehle gesperrt."""
        self.state["busy_n"] = self.state.get("busy_n", 0) + 1  # v4.90: Zaehler, damit ein zweiter, kurzer Befehl (zum Beispiel Verbinden) busy nicht abschaltet, solange der erste (Kompilieren) noch laeuft (Issue 60)
        self.state["busy"] = True
        SHARED_JOBS["n"] += 1  # v1.07: auch die anderen Browserfenster sehen den Vorgang
        task = bridge = None  # v1.09
        try:  # v4.35: set_bridge innerhalb try, sonst blieb busy bei einem Fehler (kein Browserbezug) dauerhaft gesetzt: "Es laeuft noch ein Vorgang"
            # web_dialogs.set_bridge(asyncio.get_running_loop(), context.client)  # v4.35 (stand vor try)  # v1.09 (entfallen)
            # return await run.io_bound(fn)  # v1.09 (entfallen)
            bridge = web_dialogs.set_bridge(asyncio.get_running_loop(), context.client)  # v4.35 (stand vor try)  # v1.09
            client = context.client  # v1.11

            def in_window():  # v1.11: im Worker, damit die Zuordnung bis zum Ende gilt, auch wenn das Fenster vorher geschlossen wird
                with web_active_window.running(client):  # v1.11
                    return fn()  # v1.11

            # task = asyncio.ensure_future(run.io_bound(web_dialogs.in_own_context(fn)))  # v1.09  # v1.11 (entfallen)
            task = asyncio.ensure_future(run.io_bound(web_dialogs.in_own_context(in_window)))  # v1.11
            return await asyncio.shield(task)  # v1.09
        finally:
            # SHARED_JOBS["n"] = max(0, SHARED_JOBS["n"] - 1)  # v1.07  # v1.09 (entfallen)
            # threading.Thread(target=HP.recheck, name="port-recheck", daemon=True).start()  # v1.08: während des Vorgangs abgezogene Geräte jetzt vergessen  # v1.09 (entfallen)
            # self.state["busy_n"] = max(0, self.state.get("busy_n", 1) - 1)  # v4.90  # v1.09 (entfallen)
            # if self.state["busy_n"] == 0:  # v4.90  # v1.09 (entfallen)
                # web_dialogs.clear_bridge()  # v1.09 (entfallen)
                # self.state["busy"] = False  # v4.90: nur wenn kein Befehl mehr laeuft  # v1.09 (entfallen)
                # self.flush_downloads()  # v1.09 (entfallen)
            if task is None or task.done():  # v1.09
                self._job_done(bridge)  # v1.09
                if self.state["busy_n"] == 0:  # v4.90  # v1.09
                    self.flush_downloads()  # v1.09
            else:  # das Fenster wurde geschlossen (Zeitgeber abgebrochen), der Thread läuft weiter: erst an seinem Ende freigeben (Issue 426)  # v1.09
                task.add_done_callback(lambda done: (done.cancelled() or done.exception(), self._job_done(bridge)))  # v1.09

    def _job_done(self, bridge):  # v1.09
        """Ein Vorgang ist zu Ende: Sperren und Bezug für Dialoge freigeben"""  # v1.09
        SHARED_JOBS["n"] = max(0, SHARED_JOBS["n"] - 1)  # v1.07  # v1.09
        threading.Thread(target=HP.recheck, name="port-recheck", daemon=True).start()  # v1.08: während des Vorgangs abgezogene Geräte jetzt vergessen  # v1.09
        if bridge is not None:  # v1.09
            web_dialogs.clear_bridge(bridge)  # v1.09
        self.state["busy_n"] = max(0, self.state.get("busy_n", 1) - 1)  # v4.90  # v1.09
        if self.state["busy_n"] == 0:  # v4.90  # v1.09
            self.state["busy"] = False  # v4.90: nur wenn kein Befehl mehr laeuft  # v1.09
