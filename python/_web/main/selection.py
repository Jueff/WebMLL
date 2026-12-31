# Datei-Version: 1.01 (2026-12-30) - selection.py
# ----------------------------------------------------------------------------------------------
# Name:           selection.py
# Path:           _web/main/selection.py
# Version:        1.01
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-30  Version 7.22, Issue 560: Breiten aus der automatischen Verteilung nicht am Blatt speichern. Zeilen mit '# v7.22'
#   1.00  2026-12-25  Neu (Version 6.74, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Auswahl: Klicks auf Zellen, Symbole und Zeilennummern, markierte Zeilen, Zeilen verschieben, Escape, Spaltenbreite ziehen.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import logging
import time
import types

from nicegui import ui

from ExcelAPI.headless_sheet import Selected
from _web.web_logic import event_col_id
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

ICON_CLICK_DELAY = 0.2                                    # Sekunden: so lange wartet der Einfachklick auf das Makro-Symbol auf einen zweiten Klick (Doppelklick = gleich der Dialog des Makros)  # v5.73


class Selection:
    """Auswahl der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page

    def build(self):
        """Ereignisse der Tabelle anmelden"""
        ui.keyboard(on_key=self.on_key)
        self.page.grid.on("columnResized", self.on_column_resized)
        self.page.grid.on("cellClicked", self.on_cell_clicked)
        self.page.grid.on("selectionChanged", self.on_selection_changed)
        ui.on("mll_row_drag", self.on_row_drag)  # v6.19

    def dismiss_move_note(self):
        n = self.page.state.get("move_note")
        self.page.state["move_note"] = None
        if n is not None:
            try:
                n.dismiss()
            except Exception:                      # noqa: BLE001
                logger.debug("Hinweis konnte nicht geschlossen werden", exc_info=True)

    async def fire_selection_event(self, ws):
        """Wie das tksheet-Ereignis all_select_events: ruft Worksheet_SelectionChange der Makros auf. Dabei wird auch
        die globale Selection der Excel-Schicht gesetzt, die z. B. M23.Proc_Copy_Row (P01.Selection.Row) liest."""
        import proggen.M28_Diverse as M28
        if self.page.state["busy"]:
            logger.info("Klick auf Zelle ignoriert: Programm ist beschaeftigt (Blatt %s)", getattr(ws, "Name", "?"))  # v3.70
            return
        try:
            if not M28.Is_Data_Sheet(ws):         # die Ereignisse (Worksheet_SelectionChange) gibt es nur auf Datenblaettern;
                return                            # auf Config, Par_description ... meldet Make_sure_that_Col_Variables_match sonst einen Fehler
        except Exception:                         # noqa: BLE001
            return
        ev = types.SimpleNamespace(selected=ws.tksheet.get_currently_selected())
        was_moving = bool(getattr(ws, "Flag_move", False))
        version_before = ws.tksheet.version
        move_rows, move_dest = [], None  # v4.88: die zu verschiebenden Zeilen und die angeklickte Zielzeile (Daten-Zeilen), um sie danach zu markieren
        if was_moving:  # v4.88
            try:  # v4.88
                move_rows = sorted(int(x) for x in (getattr(ws, "lastselectedRows", None) or ()))  # v4.88
                cur_ = ev.selected  # v4.88
                move_dest = int(ws.tksheet.displayed_row_to_data(cur_.row)) if cur_ is not None and cur_.row is not None else None  # v4.88
            except Exception:                      # noqa: BLE001  # v4.88
                move_rows, move_dest = [], None  # v4.88

        move_snap: dict = {}  # v6.12

        def fire():
            try:
                if was_moving:  # v6.12: Stand vor dem Verschieben (Rueckgaengig)
                    try:  # v6.12
                        move_snap["before"] = self.page.editing.sheet_snapshot(ws)  # v6.12  # v6.73
                    except Exception:              # noqa: BLE001  # v6.12
                        logger.exception("Stand vor dem Verschieben nicht gesichert")  # v6.12
                ws.Activate()  # v4.11: ActiveSheet/ActiveCell der Makros muessen zum angeklickten Blatt gehoeren (nach "Verwerfen" zeigten sie auf ein altes Blatt-Objekt, Issue 16)
                ws.tksheet.emit("cell_select", ev)      # EventSH_cellselected: Ziel von "Verschiebe Zeilen", Linksklick-Callback
                ws.Evt_SheetSelectionChange(ev)
            except SystemExit:
                pass
        try:
            await self.page.run_in_worker(fire)
        except Exception:                          # noqa: BLE001
            logger.debug("SelectionChange-Ereignis fehlgeschlagen", exc_info=True)
        moved = was_moving and not getattr(ws, "Flag_move", False)
        if moved and move_snap.get("before") is not None:  # v6.12
            try:  # v6.12
                await self.page.run_in_worker(lambda: self.page.editing.sheet_record(ws, move_snap["before"], tr("Zeilen verschoben")))  # v6.12  # v6.73
            except Exception:                      # noqa: BLE001  # v6.12
                logger.exception("Verschieben nicht im Verlauf")  # v6.12
        if ws.tksheet.version != version_before:
            logger.info("Klick auf Zelle %s: Version %s -> %s", ws.tksheet.get_currently_selected(), version_before, ws.tksheet.version)
        if self.page.scroll_debug:
            logger.info("SCROLL: Auswahl-Ereignis fertig: Version %s -> %s, neu zeichnen=%s", version_before, ws.tksheet.version,
                        bool(moved or ws.tksheet.version != version_before))
        if moved:
            self.dismiss_move_note()
            ui.notify("Zeilen verschoben", type="positive")
        if moved or ws.tksheet.version != version_before:
            self.page.table.show(ws)           # nur bei echten Aenderungen neu zeichnen: sonst verschwindet die Markierung im Grid
        if moved and move_rows and move_dest is not None:  # v4.88: die verschobenen Zeilen markieren (tksheet.move_rows setzt sie vor die Zielzeile)
            try:  # v4.88
                first_ = move_dest - sum(1 for x in move_rows if x < move_dest)  # v4.88
                new_rows = list(range(first_, first_ + len(move_rows)))  # v4.88
                ws.tksheet.set_selection(rows=set(new_rows), cells={(new_rows[0], 0)}, current=(new_rows[0], 0), type_="row")  # v4.88
                for i_, r_ in enumerate(new_rows):  # v4.88
                    self.page.grid.run_row_method(str(r_), "setSelected", True, i_ == 0)  # v4.88
                self.page.graphics.graph_follow(new_rows[0])  # v4.88  # v6.71
            except Exception:                      # noqa: BLE001  # v4.88
                logger.debug("Verschobene Zeilen nicht markiert", exc_info=True)  # v4.88

    async def open_macro_dialog(self, ws):
        """Wie ein Klick auf das Symbol (Shape) in Tk: Makroauswahl mit dem aktuellen Makro der Zeile."""
        import proggen.M09_Select_Macro as M09SM
        import ExcelAPI.XLA_Application as X02
        def work():
            ws.Activate()
            try:
                X02.ActiveCell()
                M09SM.SelectMacros()
            except SystemExit:
                raise RuntimeError("Das Makro wurde mit EndProg beendet") from None
        try:
            await self.page.run_in_worker(work)
        except Exception as ex:                      # noqa: BLE001
            logger.exception("Makroauswahl fehlgeschlagen")
            ui.notify(tr('Makroauswahl: {ex}', ex=ex), type="negative")  # v2.16
        self.page.table.show(ws)

    async def toggle_library_select(self, ws, r, c):
        """Haken in der Spalte "Select" des Blatts Libraries setzen oder entfernen (Auswahl fuer Install/Delete selected)"""
        import proggen.M02_Public as M02
        import ExcelAPI.XLA_Application as X02
        def work():
            ws.Activate()
            cell = X02.CRange(r + 1, c + 1, ws=ws)
            old_events = X02.Application.EnableEvents
            X02.Application.EnableEvents = False
            try:
                cell.Value = "" if str(cell.Value or "") != "" else chr(M02.Hook_CHAR)
            finally:
                X02.Application.EnableEvents = old_events
        try:
            await self.page.run_in_worker(work)
        except Exception:                                    # noqa: BLE001
            logger.exception("Auswahl in Libraries nicht umgeschaltet")
        self.page.table.show(ws)

    async def on_cell_clicked(self, e):
        import proggen.M02_Public as M02
        import proggen.M37_Inst_Libraries as M37
        a = e.args
        data = a.get("data") or {}
        col_id = event_col_id(a)
        if not self.page.state.get("click_logged"):
            self.page.state["click_logged"] = True
            logger.info("cellClicked Argumente: %s -> Spalte '%s'", sorted(a.keys()), col_id)
        if "_r" not in data:
            return
        self.page.state["icon_click"] = None  # v5.73: ein neuer Klick bricht den wartenden Einfachklick auf das Symbol ab
        click_t = time.monotonic()  # v5.73: Zeitpunkt dieses Klicks (ein Doppelklick danach bricht den Einfachklick ab, auch wenn dieser seine Marke erst nach dem Doppelklick setzt)
        r = int(data["_r"])
        if col_id == "_rn":                     # Klick auf die Zeilennummer: ganze Zeile
            # Wie in Excel ist die aktive Zelle einer markierten Zeile ihre erste Zelle; die Makros
            # (ActiveCell, getSelectedCell) lesen die ausgewaehlten ZELLEN, nicht nur die Zeilen.
            self.page.state["ws"].tksheet.set_selection(rows={r}, cells={(r, 0)}, current=(r, 0), type_="row")
            self.page.graphics.graph_follow(r)  # v2.30  # v6.71
            await self.fire_selection_event(self.page.state["ws"])
            return
        if not col_id.startswith("c"):
            return
        c = int(col_id[1:])
        if self.page.scroll_debug:
            logger.info("SCROLL: Klick auf Zeile %s, Spalte %s (Zeilenindex im Grid: %s)", r, c, a.get("rowIndex"))
        self.page.state["ws"].tksheet.set_selection(cells={(r, c)}, current=(r, c))
        self.page.graphics.graph_follow(r)                                      # die Grafik folgt der Auswahl in der Tabelle (set_selection loest on_select/focus_cell nicht aus)  # v2.30  # v6.71
        ws0 = self.page.state["ws"]
        if self.page.columns.is_libraries_sheet(ws0) and c == self.page.columns.library_select_column() and r + 1 >= int(M37.First_Dat_Row) and not self.page.state["busy"]:
            await self.toggle_library_select(ws0, r, c)           # wie Is_Libraries_Select_Column im Excel-Original
            return
        ws_ = self.page.state["ws"]  # v3.72
        if c == self.page.columns.enable_column(ws_) and not self.page.columns.is_libraries_sheet(ws_):  # v3.72: Doppelklick auf den Haken (Spalte Aktiv) zaehlt wie ein Einzelklick
            now = time.monotonic()  # v3.72
            last = self.page.state.get("enable_click")  # v3.72
            self.page.state["enable_click"] = (r, c, now)  # v3.72
            if last and last[0] == r and last[1] == c and now - last[2] < 0.5:  # v3.72
                return  # v3.72: zweiter Klick des Doppelklicks
        await self.fire_selection_event(self.page.state["ws"])
        ws_ = self.page.state["ws"]
        if not self.page.state["busy"] and c == self.page.columns.icon_column(ws_) and r + 1 >= M02.FirstDat_Row:  # v5.73
            token = object()  # v5.73
            self.page.state["icon_click"] = token  # v5.73: wartet auf einen zweiten Klick; der Doppelklick (on_dblmacro, quick) und jeder weitere Klick loeschen die Marke
            await asyncio.sleep(ICON_CLICK_DELAY)  # v5.73
            if self.page.state.get("icon_click") is not token or self.page.state.get("icon_dbl_t", 0) >= click_t or self.page.state["busy"]:  # v5.73
                return  # v5.73
            self.page.state["icon_click"] = None  # v5.73
            await self.open_macro_dialog(ws_)  # v5.73

    async def on_selection_changed(self, e):
        if isinstance(e.args, dict) and e.args.get("source") == "mllRowDrag":  # v6.19: waehrend des Ziehens auf der Zeilennummer; die Zeilen kommen beim Loslassen mit mll_row_drag
            return  # v6.19
        rows = await self.page.grid.get_selected_rows()
        sh = self.page.state["ws"].tksheet
        cur = sh.get_currently_selected() or Selected()
        # gespeichert sind angezeigte Indizes -> fuer set_selection zurueck in Datenindizes
        cells = {(sh.displayed_row_to_data(r), sh.displayed_column_to_data(c)) for r, c in sh.get_selected_cells()}
        sel_rows = {int(r["_r"]) for r in rows}
        current = (sh.displayed_row_to_data(cur.row), sh.displayed_column_to_data(cur.column))
        if not cells and sel_rows:               # nur Zeilen markiert: aktive Zelle = erste Zelle der ersten Zeile
            first = min(sel_rows)
            cells, current = {(first, 0)}, (first, 0)
        sh.set_selection(rows=sel_rows, cells=cells, current=current)
        if sel_rows:  # v2.30
            self.page.graphics.graph_follow(min(sel_rows))  # v2.30  # v6.71

    def on_key(self, e):
        if e.action.keydown and getattr(e.key, "escape", False):
            ws_ = self.page.state["ws"]
            if getattr(ws_, "Flag_move", False):
                ws_.Flag_move = False
                self.dismiss_move_note()
                ui.notify("Verschieben abgebrochen", type="warning")

    async def on_column_resized(self, e):
        if e.args.get("finished") is False:          # waehrend des Ziehens nichts tun
            return
        if e.args.get("source") == "sizeColumnsToFit":  # v7.22: Verteilung auf die Fensterbreite: das Blatt behaelt seine Breiten, sonst gingen sie in einem schmalen Fenster verloren
            return  # v7.22
        try:
            cols = await self.page.grid.run_grid_method("getColumnState", timeout=5)        # Standard 1 s: auf langsamen Rechnern zu kurz
        except Exception:                            # noqa: BLE001
            logger.debug("getColumnState fehlgeschlagen", exc_info=True)
            return
        sh = self.page.state["ws"].tksheet
        changed = False
        for c in cols or []:
            cid = str(c.get("colId", ""))
            if cid.startswith("c") and cid[1:].isdigit() and c.get("width"):
                idx = int(cid[1:])
                if idx == self.page.columns.icon_column(self.page.state["ws"]):  # v6.16: Spalte Icon hat eine feste Anzeigebreite (Symbol), die gespeicherte Breite bleibt
                    continue  # v6.16
                width = int(round(c["width"]))
                old_width = sh.column_width(idx)
                if old_width != width:
                    sh.column_width(idx, width)
                    self.page.table.shown.setdefault("widths", {})[f"c{idx}"] = width        # der Browser kennt die Breite schon: show() sendet die Spalten nicht neu  # v1.49
                    try:                              # wie tkEvent_column_width_resize: Shapes rechts davon mitnehmen
                        self.page.state["ws"].moveShapesHorizontal(top_left_cell_column=idx + 1, deltaX=width - old_width)
                    except Exception:                 # noqa: BLE001
                        logger.debug("moveShapesHorizontal fehlgeschlagen", exc_info=True)
                    changed = True
        if changed:
            self.page.table.shown["version"] = sh.version            # die Anzeige ist schon aktuell: kein Neuzeichnen noetig

    async def on_row_drag(self, e):  # v6.19: Zeilen mit gedrueckter Maustaste auf der Zeilennummer markiert (JS_ROW_DRAG)
        rows_ = sorted({int(r_) for r_ in ((e.args or {}).get("rows") or []) if isinstance(r_, (int, float))})  # v6.19
        if not rows_:  # v6.19
            return  # v6.19
        first = rows_[0]  # v6.19: wie in Excel ist die aktive Zelle die erste Zelle der obersten markierten Zeile
        self.page.state["ws"].tksheet.set_selection(rows=set(rows_), cells={(first, 0)}, current=(first, 0), type_="row")  # v6.19
        self.page.graphics.graph_follow(first)  # v6.19  # v6.71
        await self.fire_selection_event(self.page.state["ws"])  # v6.19
