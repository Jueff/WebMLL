# Datei-Version: 1.05 (2026-12-31) - editing.py
# ----------------------------------------------------------------------------------------------
# Name:           editing.py
# Path:           _web/main/editing.py
# Version:        1.05
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.05  2026-12-31  Version 7.31: Parameterzahl des Baustellenlichts 3-15x (ConstrWarnLight12) prüfen. Zeilen mit '# v1.05'
#   1.04  2026-12-31  Meldung, wenn ein Zellbereich zu groß ist. Zeilen mit '# v1.04'
#   1.03 2026-12-30 Zellbereiche mit den Rückgängig-Korrekturen aus main zusammenführen.
#   1.02  2026-12-30  Issue 532 (3.8): Rückgängig eines Zeilenbefehls nimmt spätere Änderungen ohne eigenen Schritt zuerst einzeln zurück. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.73, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Bearbeiten: Eingaben in die Tabelle (mit Pruefung des Makrotexts), Rueckgaengig und Wiederholen, das Kontextmenue der Zellen,
Kopieren, Einfuegen, Ausfuellen und Loeschen, Feldfarben, Mini-Farbtest, Aktiv umschalten und der Doppelklick auf Typ, Name und Makro.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import copy
import json
import logging
import re
import time
import types

from nicegui import ui

from _web import web_colorcheck
from _web import web_dialogs
from _web import web_layout
from _web.web_js import EDIT_CELL_JS
from _web.web_logic import apply_active_toggle, event_col_id, plan_active_toggle
from headless import headless_macro_edit as macro_edit
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

UNDO_MAX = 50  # v4.02  (Schritte je Blatt)
CONSTRGB_RE = re.compile(r"^(\s*ConstRGB\s*\()(.*)(\)\s*)$", re.I | re.S)  # v4.59: Makro ConstRGB(LED, InCh, R0, G0, B0, R1, G1, B1)


class Editing:
    """Bearbeiten der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.undo_stacks: dict = {}  # v4.02: Blattname -> {"ws": Blatt, "undo": [...], "redo": [...]}
        self.ctx_state: dict = {}                 # angeklickte Zelle oder Zeilennummer: {"r": Zeile, "col": Spalte}
        self.clip_buf: dict = {}  # v4.55: zuletzt kopierter Text mit den Feldfarben seiner Zellen {"text": ..., "colors": [[Farbe je Spalte] je Zeile]}
        self.undo_item_label = None              # Kontextmenue: Rueckgaengig mit dem Namen der letzten Aktion (build)
        self.redo_item_label = None              # Kontextmenue: Wiederholen (build)
        self.paste_rows_item = None              # Kontextmenue: Kopierte Zeilen vor aktueller Zeile einfuegen (build)

    def build(self):
        """Kontextmenue der Tabelle anlegen und die Ereignisse der Tabelle anmelden"""
        self.page.grid.on("cellValueChanged", self.on_cell_changed)
        self.page.grid_wrap.on("mll-range-write", self.on_range_write, js_handler="event => emit(event.detail)")  # v1.03

        COPY_JS = ("() => { const c = window.mllCtx; window.mllClipSet(c ? c.text : ''); emit({text: c ? c.text : '', meta: c ? c.meta : null}); }")  # v4.55: auch die Feldfarben merken
        CUT_JS = ("async () => { const c = window.mllCtx; try { window.mllClipSet(c ? c.text : ''); } "  # v4.55
                  "catch (e) {} emit({text: c ? c.text : '', meta: c ? c.meta : null}); }")  # v4.55
        PASTE_JS = ("async () => { try { const t = await window.mllClipGet(); emit({text: t}); } "  # v3.57 (v3.06: der Text der Meldung in der eingestellten Sprache
                    "catch (e) { alert(" + json.dumps(tr("Der Zugriff auf die Zwischenablage wurde vom Browser verweigert.")) + "); } }")  # v3.06

        PASTE_TEXT_JS = PASTE_JS.replace("emit({text: t})", "emit({text: t, text_only: true})")  # v4.55: Nur Text einfuegen

        with self.page.grid_wrap:                                  # das Menue haengt am Traeger: Rechtsklick in der Tabelle oeffnet es
            with ui.context_menu() as ctx_menu_:  # v4.02
                with ui.menu_item(on_click=self.op_undo):  # v4.02
                    self.undo_item_label = ui.item_label(tr("Rückgängig")).classes("mll-undo-label")  # v4.02
                with ui.menu_item(on_click=self.op_redo):  # v4.02
                    self.redo_item_label = ui.item_label(tr("Wiederholen")).classes("mll-undo-label")  # v4.02
                ui.separator()  # v4.02
                with ui.menu_item().on("click", None, js_handler=EDIT_CELL_JS):
                    self.menu_row("Zelle bearbeiten", "F2")
                with ui.menu_item().on("click", self.op_copy, js_handler=COPY_JS):  # v4.55
                    self.menu_row("Kopieren", "Strg+C")
                with ui.menu_item().on("click", self.op_cut, js_handler=CUT_JS):  # v4.55
                    self.menu_row("Ausschneiden", "Strg+X")
                with ui.menu_item().on("click", self.op_paste, js_handler=PASTE_JS):
                    self.menu_row("Einfügen", "Strg+V")
                with ui.menu_item().on("click", self.op_paste_text, js_handler=PASTE_TEXT_JS):  # v4.55
                    self.menu_row("Nur Text einfügen", "Strg+Umschalt+V")  # v4.55
                with ui.menu_item(on_click=self.op_paste_rows_before) as self.paste_rows_item:  # v6.11
                    self.menu_row("Kopierte Zeilen vor aktueller Zeile einfügen")  # v6.11
                with ui.menu_item(on_click=self.op_clear):
                    self.menu_row("Löschen", "Entf")
                with ui.menu_item(on_click=self.op_fill_down):  # v3.93
                    self.menu_row("Nach unten ausfüllen", "Strg+D")  # v3.93
                with ui.menu_item(on_click=self.op_fill_series):  # v3.93
                    self.menu_row("Reihe fortsetzen")  # v3.93
                ui.separator()
                with ui.menu_item(on_click=self.op_toggle_active_ctx):  # v2.93
                    self.menu_row("Zeilen aktivieren/deaktivieren", "Leertaste")  # v2.93
                ui.separator()  # v2.93
                with ui.menu_item(on_click=self.op_set_color):
                    self.menu_row("Farbe setzen")
                with ui.menu_item(on_click=self.op_remove_color):
                    self.menu_row("Farbe entfernen")
                ui.separator()  # v4.58
                with ui.menu_item(on_click=self.op_mini_color):  # v4.58
                    self.menu_row("Mini-Farbtest: LED testen, bei ConstRGB Farbe ändern …", "F3")  # v4.81

        ui.on("mll_ctx", self.on_ctx)
        ui.on("mll_dblmacro", self.on_dblmacro)
        ui.on("mll_cell_op", self.on_cell_op)
        ui.on("mll_space", self.on_space)  # v2.93

    def auto_color_rows(self, ws):  # v3.92: Option Automatisch einfaerben (Seite Tabelle Faerben): nach einer Aenderung das Blatt nach den Bedingungen einfaerben (laeuft im Arbeits-Thread)
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        if str(self.page.ctrl.getConfigData("AutoColorRows") or "").strip().lower() not in ("1", "true", "ja", "yes", "an", "ein", "on"):  # v3.92
            return  # v3.92
        try:  # v3.92
            if not M28.Is_Data_Sheet(ws):  # v3.92
                return  # v3.92
            ws.Activate()  # v3.92
            X02.ActiveCell()  # v3.92
            self.page.generator.RowFormat_Button_click()  # v3.92
        except Exception:                              # noqa: BLE001  # v3.92
            logger.exception("Automatisch einfaerben fehlgeschlagen")  # v3.92

    def undo_cell(self, ws, r, c) -> str:  # v4.02
        try:
            v = ws.tksheet.data[r][c]
        except (IndexError, TypeError, AttributeError):
            return ""
        return "" if v is None else str(v)

    def undo_row_count(self, ws) -> int:  # v4.02
        try:
            return len(ws.tksheet.data)
        except Exception:                            # noqa: BLE001
            return 0

    def undo_stack(self, ws) -> dict:  # v4.02
        st = self.undo_stacks.get(getattr(ws, "Name", ""))
        if st is None or st["ws"] is not ws:        # anderes Blatt-Objekt (z.B. nach Laden/Wiederherstellen): Verlauf verwerfen
            st = {"ws": ws, "undo": [], "redo": []}
            self.undo_stacks[getattr(ws, "Name", "")] = st
        return st

    def sheet_snapshot(self, ws) -> dict:  # v6.12
        """Stand des ganzen Blatts fuer Rueckgaengig von Zeilenbefehlen (Einfuegen, Loeschen, Verschieben, Duplizieren, Tabelle loeschen):
        wie beim Speichern (getData: Inhalte, Feldfarben, ausgeblendete Zeilen, Testtasten, Symbole, Anlagenansicht) und die Zeilenzahl."""  # v6.12
        try:  # v6.12
            self.page.sync_shapes(ws)  # v6.12: Shapes passend zu ihren Zeilen sichern
        except Exception:                            # noqa: BLE001  # v6.12
            logger.debug("sync_shapes vor dem Schnappschuss fehlgeschlagen", exc_info=True)  # v6.12
        snap = copy.deepcopy(ws.getData())  # v6.12
        snap["_rows"] = self.undo_row_count(ws)  # v6.12
        return snap  # v6.12

    def sheet_record(self, ws, before, label: str) -> None:  # v6.12
        """Nach einem Zeilenbefehl: alten und neuen Stand des Blatts als einen Schritt in den Rueckgaengig-Verlauf legen (nur wenn sich etwas geaendert hat)."""  # v6.12
        if before is None:  # v6.12
            return  # v6.12
        try:  # v6.12
            after = self.sheet_snapshot(ws)  # v6.12
        except Exception:                            # noqa: BLE001  # v6.12
            logger.exception("Stand nach dem Befehl nicht gesichert")  # v6.12
            st_ = self.undo_stack(ws)  # v6.12: ohne Schnappschuss passt der Verlauf nicht mehr: verwerfen wie bisher
            st_["undo"].clear()  # v6.12
            st_["redo"].clear()  # v6.12
            return  # v6.12
        if after == before:  # v6.12
            return  # v6.12
        n = abs(int(after["_rows"]) - int(before["_rows"]))  # v6.12
        text = label + (f", {n} " + (tr("Zeilen") if n != 1 else tr("Zeile")) if n else "")  # v6.12
        st = self.undo_stack(ws)  # v6.12
        st["undo"].append({"kind": "sheet", "label": text, "before": before, "after": after,  # v6.12
                           "rows": after["_rows"], "rows_before": before["_rows"]})  # v6.12
        del st["undo"][:-UNDO_MAX]  # v6.12
        st["redo"].clear()  # v6.12

    def later_changes(self, ws, snap: dict) -> list:  # v1.02
        """Zellen, die vom gemerkten Stand abweichen: [((zeile0, spalte0), gemerkter Text, jetziger Text)], ohne die berechneten Spalten"""  # v1.02
        first = self.first_data_row0()  # v1.02
        skip = self.page.columns.readonly_columns(ws) - {self.page.columns.enable_column(ws)}  # v1.02
        text = lambda v: "" if v is None else str(v)  # v1.02
        result = []  # v1.02
        for r, (old, now) in enumerate(zip(snap.get("TKSHEET_data") or [], ws.tksheet.data)):  # v1.02
            for c in range(max(len(old), len(now))):  # v1.02
                a, b = text(old[c]) if c < len(old) else "", text(now[c]) if c < len(now) else ""  # v1.02
                if a != b and r >= first and c not in skip:  # v1.02
                    result.append(((r, c), a, b))  # v1.02
        return result  # v1.02

    def sheet_restore(self, ws, snap: dict) -> None:  # v6.12
        """Blatt auf einen gesicherten Stand setzen (Rueckgaengig/Wiederholen eines Zeilenbefehls). Laeuft im Worker, Ereignisse aus."""  # v6.12
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        old_events = X02.Application.EnableEvents  # v6.12
        X02.Application.EnableEvents = False  # v6.12
        try:  # v6.12
            ws.Activate()  # v6.12
            for shape in list(getattr(ws, "shapelist", []) or []):  # v6.12: Testtasten und Symbole kommen aus dem Stand
                try:  # v6.12
                    ws.deleteshape(shape)  # v6.12
                except Exception:                    # noqa: BLE001  # v6.12
                    logger.debug("Shape beim Zuruecksetzen nicht entfernt", exc_info=True)  # v6.12
            ws.shapelist = []  # v6.12
            sh = ws.tksheet  # v6.12
            sh.data = []                             # setData schreibt ab A1: ohne Leeren blieben ueberzaehlige Zeilen stehen  # v6.12
            for attr in ("_cell_hl", "_row_hl", "_manual_cells", "_manual_rows"):  # v6.12: Farben kommen aus dem Stand
                v = getattr(sh, attr, None)  # v6.12
                if v is not None:  # v6.12
                    v.clear()  # v6.12
            data = copy.deepcopy(snap)  # v6.12
            data.pop("_rows", None)  # v6.12
            ws.setData(data)  # v6.12
            self.page.sync_shapes(ws)  # v6.12
            if M28.Is_Data_Sheet(ws):  # v6.12
                M25.Make_sure_that_Col_Variables_match(ws)  # v6.12
                M20.Update_Start_LedNr()  # v6.12
        finally:  # v6.12
            X02.Application.EnableEvents = old_events  # v6.12

    def cell_manual(self, ws, r, c):  # v4.55
        """Manuell gesetzte Hintergrundfarbe der Zelle (nur die Zelle selbst) oder None."""  # v4.55
        sh = ws.tksheet  # v4.55
        if (r, c) in getattr(sh, "_manual_cells", ()):  # v4.55
            hl = sh._cell_hl.get((r, c))  # v4.55
            return hl.bg if hl is not None and hl.bg else None  # v4.55
        return None  # v4.55

    def apply_manual_colors(self, ws, colors: dict):  # v4.55
        """colors: {(zeile0, spalte0): Farbe}. "#rrggbb": manuell faerben (vor den Faerberegeln geschuetzt); None: nur die manuelle Farbe
        wegnehmen (die Regeln faerben die Zelle dann neu); "": die Farbe der Zelle in jedem Fall entfernen."""  # v4.55
        import proggen.M20_PageEvents_a_Functions as M20
        sh = ws.tksheet  # v4.55
        if not hasattr(sh, "set_manual_color"):  # v4.55
            return  # v4.55
        recolor = set()  # v4.57: Zeilen, aus denen eine Farbe entfernt wurde: die Regeln faerben sie neu
        for (r, c), col in colors.items():  # v4.55
            if col:  # v4.55
                sh.set_manual_color(r, c, col)  # v4.55
            elif col == "" or (r, c) in sh._manual_cells:  # v4.55
                sh.set_manual_color(r, c, None)  # v4.55
                recolor.add(r)  # v4.57
        for r in sorted(recolor):  # v4.57: wie nach einer Textaenderung (unabhaengig von Automatisch einfaerben)
            try:  # v4.57
                M20.check_conditionalformating(ws.Cells(r + 1, 1), allcolumns=True)  # v4.57
            except Exception:                          # noqa: BLE001  # v4.57
                logger.debug("Faerberegeln fuer Zeile %s nicht angewandt", r + 1, exc_info=True)  # v4.57

    def undo_record(self, ws, before: list, label: str, rows: int, redo_stack: bool = False, include_unchanged: bool = False, colors_before: dict | None = None):  # v4.02  # v4.55
        """before: [((zeile0, spalte0), alter Text)]; der neue Text wird jetzt aus der Tabelle gelesen. colors_before: {(zeile0, spalte0): alte manuelle Farbe}."""  # v4.55
        cells = []
        changed = 0  # v4.37
        for (r, c), old in before:
            new = self.undo_cell(ws, r, c)
            changed += new != old  # v4.37
            if new != old or include_unchanged:
                cells.append(((r, c), old, new))
        ccells = []  # v4.55
        for (r, c), old in (colors_before or {}).items():  # v4.55
            new = self.cell_manual(ws, r, c)  # v4.55
            if new != old:  # v4.55
                ccells.append(((r, c), old, new))  # v4.55
        if not changed and not ccells:  # v4.55
            return
        count = len({pos for pos, _, _ in cells if pos} | {pos for pos, _, _ in ccells})  # v4.55: geaenderte Zellen (Text oder Farbe)
        st = self.undo_stack(ws)
        st["undo"].append({"label": f"{label}, {count} " + (tr("Zellen") if count != 1 else tr("Zelle")),  # v4.37  # v4.55
                           "cells": cells, "colors": ccells, "rows": rows})  # v4.55
        del st["undo"][:-UNDO_MAX]
        st["redo"].clear()

    async def op_undo_redo(self, redo: bool):  # v4.02
        ws = self.page.state["ws"]
        if self.page.state["busy"]:
            ui.notify(tr("Es läuft noch ein Vorgang - bitte warten."), type="warning")
            return
        st = self.undo_stack(ws)
        src, dst = (st["redo"], st["undo"]) if redo else (st["undo"], st["redo"])
        if not src:
            ui.notify(tr("Nichts zum Wiederholen") if redo else tr("Nichts zum Rückgängig machen"), type="info")
            return
        entry = src.pop()
        if entry.get("kind") == "sheet":  # v6.12: Zeilenbefehl: das ganze Blatt auf den Stand davor oder danach setzen
            if (entry["rows_before"] if redo else entry["rows"]) != self.undo_row_count(ws):  # v6.12
                st["undo"].clear()  # v6.12
                st["redo"].clear()  # v6.12
                ui.notify(tr("Zeilen wurden eingefügt oder gelöscht - der Verlauf wurde zurückgesetzt."), type="warning")  # v6.12
                return  # v6.12
            later = self.later_changes(ws, entry["before"] if redo else entry["after"])  # v1.02
            if later and later != entry.get("tolerated"):    # zum Beispiel Makro-Dialog, Typ-Auswahl oder Haken Aktiv  # v1.02
                if redo:                                     # der gemerkte Stand passt nicht mehr  # v1.02
                    src.clear()  # v1.02
                    ui.notify(tr("Die Tabelle wurde seitdem geändert, Wiederholen ist nicht mehr möglich."), type="warning")  # v1.02
                    return  # v1.02
                src.append(entry)  # v1.02
                src.append({"label": f"{tr('Änderung')}, {len(later)} " + (tr("Zellen") if len(later) != 1 else tr("Zelle")), "cells": later, "colors": [], "rows": entry["rows"]})  # v1.02
                await self.op_undo_redo(False)  # v1.02
                entry["tolerated"] = self.later_changes(ws, entry["after"])    # was sich nicht zurücknehmen ließ, hält den nächsten Schritt nicht auf  # v1.02
                return  # v1.02
            entry.pop("tolerated", None)  # v1.02
            try:  # v6.12
                await self.page.run_in_worker(lambda: self.sheet_restore(ws, entry["after"] if redo else entry["before"]))  # v6.12
            except Exception as ex:                  # noqa: BLE001  # v6.12
                logger.exception("Rueckgaengig des Zeilenbefehls fehlgeschlagen")  # v6.12
                src.append(entry)  # v6.12
                ui.notify(tr('Fehler beim Schreiben: {ex}', ex=ex), type="negative")  # v6.12
                self.page.table.show(ws)  # v6.12  # v1.01
                return  # v6.12
            dst.append(entry)  # v6.12
            self.page.graphics.graph_state["key"] = None  # v6.12: Grafik neu aufbauen  # v6.71
            self.page.table.show(ws)  # v6.12  # v1.01
            ui.notify((tr("Wiederholt: {aktion}", aktion=entry["label"]) if redo  # v6.12
                       else tr("Rückgängig: {aktion}", aktion=entry["label"])), type="positive")  # v6.12
            return  # v6.12
        if entry["rows"] != self.undo_row_count(ws):      # Zeilen wurden eingefuegt/geloescht: die Positionen stimmen nicht mehr
            st["undo"].clear()
            st["redo"].clear()
            ui.notify(tr("Zeilen wurden eingefügt oder gelöscht - der Verlauf wurde zurückgesetzt."), type="warning")
            return
        items = [(pos, new if redo else old) for pos, old, new in entry["cells"]]
        ok = await self.write_cells(items, record=False, colors={pos: ((new if redo else old) if (new if redo else old) else "") for pos, old, new in entry.get("colors", [])})  # v4.55: Farben mit zurueck/wiederholen
        if ok:
            dst.append(entry)
            await self.refresh_icons_after_paste(items)
            ui.notify((tr("Wiederholt: {aktion}", aktion=entry["label"]) if redo
                       else tr("Rückgängig: {aktion}", aktion=entry["label"])), type="positive")
        else:
            src.append(entry)

    async def op_undo(self, _=None):  # v4.02
        await self.op_undo_redo(False)

    async def op_redo(self, _=None):  # v4.02
        await self.op_undo_redo(True)

    def undo_menu_label(self, redo: bool) -> str:  # v4.02
        st = self.undo_stack(self.page.state["ws"]) if self.page.state.get("ws") is not None else None
        stack = (st["redo"] if redo else st["undo"]) if st else []
        base = tr("Wiederholen") if redo else tr("Rückgängig")
        return f"{base}: {stack[-1]['label']}" if stack else base

    def validate_macro_text(self, ws, text):
        import proggen.M02_Public as M02
        import proggen.M09_Select_Macro as M09SM
        parsed = macro_edit.parse_call(text)
        if parsed is None:
            return
        ws.Activate()
        lib_row = M09SM.Find_Macro_in_Lib_Macros_Sheet(parsed[0] + "(")
        if not lib_row:
            return  # Custom macros can be defined outside Lib_Macros.
        lib = self.page.wb.Sheets(M02.LIBMACROS_SH)
        typ = str(lib.Cells(lib_row, M02.SM_Typ___COL)).strip()  # v5.61
        is_extension = macro_edit.is_extension_type(typ)  # v5.61
        if (typ and not is_extension) or str(lib.Cells(lib_row, M02.SM_Mode__COL)).strip():  # v5.61
            return  # Special forms have their own, sometimes variable syntax.
        template = str(lib.Cells(lib_row, M02.SM_Macro_COL))
        param_sheet = self.page.wb.Sheets(M02.PAR_DESCR_SH)
        if is_extension:  # v5.61: the arguments of an extension are described by its metadata, checked like in the extension dialog
            cells = lambda r, i: str(r[i]).strip() if len(r) > i and r[i] is not None else ""  # v5.61
            parameters = {cells(r, 0): (cells(r, 2), cells(r, 3), cells(r, 4), cells(r, 7)) for r in param_sheet.tksheet.data if cells(r, 0)}  # v5.61
            error = macro_edit.check_extension_arguments(template.split("§")[0], parsed[1], parameters, M02.PAT_LEDVariableName)  # v5.61
            if error:  # v5.61
                raise macro_edit.MacroSyntaxError(tr(error[0], **error[1]))  # v5.61
            return  # v5.61
        types = {str(r[0]).strip(): str(r[2]).strip() for r in param_sheet.tksheet.data if len(r) > 2}
        # count = macro_edit.expected_argument_count(template, types)  # v1.05 (entfallen)
        count = macro_edit.library_argument_count(parsed[0]) or macro_edit.expected_argument_count(template, types)  # v1.05
        if count is not None and len(parsed[1]) != count:
            raise macro_edit.MacroSyntaxError(tr("Das Makro erwartet {expected} Parameter, angegeben wurden {actual}.",
                                                  expected=count, actual=len(parsed[1])))

    def macro_field_values(self, ws, text):  # v4.38
        """(Zeile in Lib_Macros, Werte fuer LEDs/InCnt/LocInCh) wie im Auswahldialog; Werte None bei Makros mit eigenem Dialog."""  # v4.38
        import proggen.M02_Public as M02
        import proggen.M09_Select_Macro as M09SM
        parsed = macro_edit.parse_call(text)  # v4.38
        if parsed is None:  # v4.38
            return 0, None  # v4.38
        lib_row = M09SM.Find_Macro_in_Lib_Macros_Sheet(parsed[0] + "(")  # v4.38
        if not lib_row:  # v4.38
            return 0, None  # v4.38
        lib = self.page.wb.Sheets(M02.LIBMACROS_SH)  # v4.38
        types = {str(r[0]).strip(): str(r[2]).strip() for r in self.page.wb.Sheets(M02.PAR_DESCR_SH).tksheet.data if len(r) > 2}  # v4.38
        cells = {"typ": lib.Cells(lib_row, M02.SM_Typ___COL), "leds": lib.Cells(lib_row, M02.SM_LEDS__COL),  # v4.38
                 "incnt": lib.Cells(lib_row, M02.SM_InCnt_COL), "locinch": lib.Cells(lib_row, M02.SM_LocInCCOL),  # v4.38
                 "sngled": lib.Cells(lib_row, M02.SM_SngLEDCOL), "template": lib.Cells(lib_row, M02.SM_Macro_COL)}  # v4.38
        count_inch = getattr(M09SM, "__Get_Number_of_used_InCh_in_Par")  # v4.38
        return lib_row, macro_edit.macro_row_fields(cells, text, types, count_inch)  # v4.38

    def apply_macro_fields(self, ws, row, fields):  # v4.38
        """Schreibt LEDs, InCnt und LocInCh wie der Auswahldialog und berechnet Adressen, Testtasten und Start-LEDs neu."""  # v4.38
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import ExcelAPI.XLA_Application as X02
        old_leds = str(X02.CRange(row, M25.LEDs____Col, ws=ws).Value or "")  # v4.38
        leds = fields["leds"]  # v4.38
        if leds is not None:  # v4.38
            if old_leds.lstrip().startswith("^") and M20.Check_IsSingleChannelCmd(leds):  # v4.38: Kennzeichnung 'gleicher Kanal wie vorher' bleibt
                leds = "^ " + leds  # v4.38
            X02.CRange(row, M25.LEDs____Col, ws=ws).Value = leds  # v4.38
        if fields["incnt"] is not None:  # v4.38
            X02.CRange(row, M25.InCnt___Col, ws=ws).Value = fields["incnt"]  # v4.38
        X02.CRange(row, M25.LocInCh_Col, ws=ws).Value = fields["locinch"]  # v4.38
        old_events = X02.Application.EnableEvents  # v4.38
        X02.Application.EnableEvents = False  # v4.38
        try:  # v4.38
            M20.Complete_Addr_Column_with_InCnt(row)  # v4.38
            M20.Update_TestButtons(row)  # v4.38
            M20.Update_Start_LedNr()  # v4.38
        finally:  # v4.38
            X02.Application.EnableEvents = old_events  # v4.38

    async def correct_macro_text(self, ws, text, error):
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[720px] max-w-full"):
            ui.label(tr("Ungültiger Makrotext")).classes("text-h6 text-negative")
            message = ui.label(error).classes("text-negative")
            editor = ui.textarea(tr("Makrotext"), value=text).props("outlined autogrow autofocus").classes("w-full")  # v5.61: Cursor beim Oeffnen im Makrotext
            editor.on("keydown.enter.exact.prevent", lambda _: dlg.submit(editor.value))  # v5.61: Return loest 'Änderung prüfen' aus (Umschalt+Return bleibt ein Zeilenumbruch)
            with ui.row().classes("w-full justify-end"):
                ui.button(tr("Ursprünglichen Makrotext wiederherstellen"), on_click=lambda: dlg.submit(None)).props("flat")
                ui.button(tr("Änderung prüfen"), on_click=lambda: dlg.submit(editor.value)).props("color=primary")
        while True:
            candidate = await dlg
            if candidate is None:
                return None
            try:
                await self.page.run_in_worker(lambda: self.validate_macro_text(ws, candidate))
            except macro_edit.MacroSyntaxError as ex:
                message.set_text(tr(str(ex)))
            except Exception as ex:
                logger.exception("Makrotext konnte nicht geprüft werden")
                message.set_text(tr("Fehler beim Prüfen des Makrotexts: {ex}", ex=ex))
            else:
                return candidate

    def restore_grid_row(self, ws, row):
        self.page.table.show(ws)  # v1.01
        original = next((r for r in self.page.grid.options.get("rowData", []) if r.get("_r") == row - 1), None)
        if original is not None:
            self.page.grid.run_grid_method("applyTransaction", {"update": [original]})

    async def on_cell_changed(self, e):
        import proggen.M09_Language as M09
        import proggen.M09_Select_Macro as M09SM
        import proggen.M25_Columns as M25
        import proggen.M27_Sheet_Icons as M27
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        a = e.args
        ws = self.page.state["ws"]
        if self.page.state["busy"]:
            ui.notify("Es laeuft noch ein Vorgang - bitte warten.", type="warning")
            self.page.table.show(ws)  # v1.01
            return
        row = int(a["data"]["_r"]) + 1
        col = int(event_col_id(a)[1:]) + 1
        if row - 1 < self.first_data_row0() or col - 1 in self.page.columns.readonly_columns(ws):  # v3.72: Kopfzeilen und berechnete Spalten werden nicht von Hand geaendert  # v1.01
            logger.info("Eingabe in %s!%s,%s abgelehnt (schreibgeschuetzt)", ws.Name, row, col)  # v3.72
            self.page.table.show(ws)  # v3.72  # v1.01
            return  # v3.72

        new_value = a["newValue"]
        if new_value is None:                    # Zelle im Grid geleert (null) -> wie Excel: leerer Text
            new_value = ""
        if M09.CANONICAL_TOKENS and col - 1 == self.page.columns.typ_column(ws):  # v2.14  # v1.01
            new_value = M09.Token_Canonical(new_value)                  # in der Spalte Typ wird ein Token der Anzeigesprache als neutrales (deutsches) Token gespeichert  # v2.14

        undo_before = self.undo_cell(ws, row - 1, col - 1)  # v4.02
        undo_rows = self.undo_row_count(ws)  # v4.02
        data_sheet = M28.Is_Data_Sheet(ws)
        if data_sheet:
            M25.Make_sure_that_Col_Variables_match(ws)
        is_macro = data_sheet and col == int(M25.Config__Col)
        before = [((row - 1, col - 1), undo_before)]
        if is_macro:
            # Felder, die mit dem Makro neu gefuellt werden, gehoeren zum Rueckgaengig  # v4.38
            for extra in (M25.LanName_Col, M25.LEDs____Col, M25.InCnt___Col, M25.LocInCh_Col, M25.DCC_or_CAN_Add_Col, M25.SX_Channel_Col,
                          M25.SX_Bitposi_Col, M25.Inp_Typ_Col):  # v4.38
                if int(extra) > 0 and ((row - 1, int(extra) - 1), self.undo_cell(ws, row - 1, int(extra) - 1)) not in before:  # v4.38
                    before.append(((row - 1, int(extra) - 1), self.undo_cell(ws, row - 1, int(extra) - 1)))  # v4.38
            try:
                await self.page.run_in_worker(lambda: self.validate_macro_text(ws, str(new_value)))
            except macro_edit.MacroSyntaxError as ex:
                self.restore_grid_row(ws, row)
                new_value = await self.correct_macro_text(ws, str(new_value), tr(str(ex)))
                if new_value is None:
                    return
            except Exception as ex:
                logger.exception("Makrotext konnte nicht geprüft werden")
                ui.notify(tr("Fehler beim Prüfen des Makrotexts: {ex}", ex=ex), type="negative")
                self.restore_grid_row(ws, row)
                return
            macro_name = str(new_value).split("(", 1)[0].strip()  # v4.38
            if macro_name in ("BlueLight1", "BlueLight2", "Leuchtfeuer") and " C_ALL," in str(new_value):  # v4.38: wie im Auswahldialog
                ui.notify(M09.Get_Language_Str("Fehler: Das Makro '#1#' kann nur mit einer oder zwei LEDs benutzt werden.").replace("#1#", macro_name), type="negative")  # v4.38
                new_value = str(new_value).replace(" C_ALL,", " C12,")  # v4.38

        def write():
            try:
                if self.page.shapes_debug:  # v1.51
                    logger.info("SHAPES: vor dem Schreiben von %s!%s,%s: %s", ws.Name, row, col, self.page.shapes_report(ws))  # v1.51
                ws.Activate()
                X02.CRange(row, col, ws=ws).Value = new_value     # loest wie in Excel Worksheet_Change aus
                if is_macro:
                    old_lib = M09SM.Find_Macro_in_Lib_Macros_Sheet(undo_before) if undo_before else 0
                    parsed = macro_edit.parse_call(str(new_value))
                    new_lib = M09SM.Find_Macro_in_Lib_Macros_Sheet(parsed[0] + "(") if parsed else (M09SM.Find_Macro_in_Lib_Macros_Sheet(new_value) if new_value else 0)
                    old_name = undo_before.split("(", 1)[0].strip()
                    new_name = parsed[0] if parsed else str(new_value).split("(", 1)[0].strip()
                    if old_lib != new_lib or (not new_lib and old_name != new_name):
                        M27.Del_one_Icon_in_IconCol(row, ws)
                        if new_lib:
                            M09SM.Add_Icon_and_Name(new_lib, row, ws)
                        else:
                            X02.CRange(row, M25.LanName_Col, ws=ws).Value = new_name
                            if new_value:
                                M27.FindMacro_and_Add_Icon_and_Name(new_value, row, ws)
                    if new_lib:  # v4.38: LEDs, InCnt, LocInCh und Start-LEDs wie nach dem Auswahldialog
                        fields = self.macro_field_values(ws, str(new_value))[1]  # v4.38
                        if fields:  # v4.38
                            self.apply_macro_fields(ws, row, fields)  # v4.38
                if data_sheet and col == int(M25.LED_Cha_Col):  # v5.52: Kanal in der Tabelle geaendert: Start LedNr neu berechnen
                    self.page.columns.recalc_led_start(ws)  # v5.52  # v1.01
                self.auto_color_rows(ws)  # v3.92
                if self.page.shapes_debug:  # v1.51
                    logger.info("SHAPES: nach dem Schreiben: %s", self.page.shapes_report(ws))  # v1.51
            except SystemExit:
                raise RuntimeError("Das Makro wurde mit EndProg beendet") from None
        try:
            await self.page.run_in_worker(write)
        except Exception as ex:                  # noqa: BLE001
            logger.exception("Schreiben von %s!%s,%s fehlgeschlagen", ws.Name, row, col)
            ui.notify(tr('Fehler beim Schreiben: {ex}', ex=ex), type="negative")  # v2.16
        else:  # v4.02
            self.undo_record(ws, before, tr("Zelleingabe"), undo_rows, include_unchanged=is_macro)  # v4.02
        self.page.table.show(ws)                                 # Handler koennen weitere Zellen geaendert haben  # v1.01

    def col_index(self, col_id: str) -> int:
        return int(str(col_id)[1:])

    def ctx_ok(self) -> bool:
        """Es gibt eine angeklickte Datenzelle oder Zeilennummer."""
        col = str(self.ctx_state.get("col", ""))
        return bool(self.ctx_state) and self.ctx_state.get("r") is not None and (col == "_rn" or (col.startswith("c") and col[1:].isdigit()))

    def ctx_is_rn(self) -> bool:
        return str(self.ctx_state.get("col", "")) == "_rn"

    async def ctx_rows(self, r: int) -> list:
        """Zeilen, auf die ein Eintrag der Zeilennummer wirkt: die markierten Zeilen, wenn die angeklickte dabei ist."""
        try:
            rows = sorted({int(d["_r"]) for d in await self.page.grid.get_selected_rows()})
        except Exception:                            # noqa: BLE001
            rows = []
        return rows if r in rows else [r]

    def first_data_row0(self) -> int:
        """Erste bearbeitbare Zeile (0-basiert): bei Datenblaettern ab FirstDat_Row, sonst alle."""
        import proggen.M02_Public as M02
        import proggen.M28_Diverse as M28
        try:
            if M28.Is_Data_Sheet(self.page.state["ws"]):
                return int(M02.FirstDat_Row) - 1
        except Exception:                            # noqa: BLE001
            pass
        return 0

    async def target_cells(self, r: int, c: int) -> list:
        """Zellen, auf die ein Menuepunkt wirkt: die angeklickte Zelle, oder (Zeilen markiert) alle Zellen der Zeilen."""
        try:
            rows = sorted({int(d["_r"]) for d in await self.page.grid.get_selected_rows()})
        except Exception:                            # noqa: BLE001
            rows = []
        if len(rows) > 1 and r in rows:
            ncols = self.page.columns.last_column(self.page.state["ws"]) or self.page.state["ws"].tksheet.get_total_columns()  # v1.01
            return [(rr, cc) for rr in rows for cc in range(0, ncols)]
        return [(r, c)]

    def on_ctx(self, e):
        a = e.args or {}
        self.ctx_state.clear()
        self.ctx_state.update(a)
        try:  # v4.02: Menueeintraege Rueckgaengig/Wiederholen mit dem Namen der letzten Aktion
            self.undo_item_label.text = self.undo_menu_label(False)
            self.redo_item_label.text = self.undo_menu_label(True)
        except Exception:                            # noqa: BLE001
            logger.debug("Rueckgaengig-Beschriftung nicht gesetzt", exc_info=True)
        try:  # v6.11: nur aktiv, wenn zuletzt ganze Zeilen kopiert wurden
            self.paste_rows_item.set_enabled(bool(self.clip_buf.get("whole")))  # v6.11
        except Exception:                            # noqa: BLE001  # v6.11
            logger.debug("Menuepunkt Kopierte Zeilen einfuegen nicht umgeschaltet", exc_info=True)  # v6.11
        try:                                         # wie Excel: Rechtsklick markiert die Zelle
            if str(a.get("col", "")) != "_rn":
                r, c = int(a["r"]), self.col_index(a["col"])
                self.page.state["ws"].tksheet.set_selection(cells={(r, c)}, current=(r, c))
        except Exception:                            # noqa: BLE001
            logger.debug("Rechtsklick: Zelle nicht markierbar", exc_info=True)

    def block_rows(self, items: list) -> list:  # v6.11
        """Zeilen (1-basiert), in die ganze Zeilen geschrieben werden: in derselben Zeile Adresse oder Typ und InCnt (Einfuegen, Rueckgaengig ganzer Zeilen).
        Solche Zeilen werden ohne die Pruefung je Zelle geschrieben und danach als Ganzes nachgerechnet (after_block_write)."""  # v6.11
        import proggen.M25_Columns as M25
        try:  # v6.11
            M25.Make_sure_that_Col_Variables_match(self.page.state["ws"])  # v6.11
            key_cols = {int(c) - 1 for c in (M25.DCC_or_CAN_Add_Col, M25.SX_Channel_Col, M25.Inp_Typ_Col) if int(c) > 0}  # v6.11
            incnt_col = int(M25.InCnt___Col) - 1  # v6.11
        except Exception:                            # noqa: BLE001  # v6.11
            return []  # v6.11
        cols_by_row: dict = {}  # v6.11
        for (r, c), _v in items:  # v6.11
            cols_by_row.setdefault(r, set()).add(c)  # v6.11
        return sorted(r + 1 for r, cols in cols_by_row.items() if incnt_col in cols and cols & key_cols)  # v6.11

    def after_block_write(self, ws, rows: list) -> None:  # v6.11
        """Nach dem Schreiben ganzer Zeilen (Ereignisse aus): wie Excel nach dem Einfuegen eines Bereichs Zellen formatieren, dann je Zeile Adressbereich und Testtasten,
        zuletzt Start LedNr aller Zeilen neu berechnen. InCnt steht jetzt in der Zeile, deshalb bleiben Adresse und Typ erhalten."""  # v6.11
        import proggen.M02_Public as M02
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import ExcelAPI.XLA_Application as X02
        M25.Make_sure_that_Col_Variables_match(ws)  # v6.11
        try:  # v6.11
            M20.Format_Cells_to_Row(max(rows) + int(M02.SPARE_ROWS))  # v6.11
        except Exception:                            # noqa: BLE001  # v6.11
            logger.debug("Zellen nach dem Einfuegen nicht formatiert", exc_info=True)  # v6.11
        for row in rows:  # v6.11
            try:  # v6.11
                M20.Complete_Addr_Column_with_InCnt(row)  # v6.11
                start = X02.Cells(row, M25.Start_V_Col)  # v6.11
                if start != "":  # v6.11
                    M20.Update_TestButtons(row, X02.val(start))  # v6.11
                else:  # v6.11
                    M20.Update_TestButtons(row)  # v6.11
            except Exception:                        # noqa: BLE001  # v6.11
                logger.exception("Testtasten der Zeile %s nicht aktualisiert", row)  # v6.11
        M20.Update_Start_LedNr()  # v6.11

    async def write_cells(self, items: list, label: str = "", record: bool = True, colors: dict | None = None) -> bool:  # v4.02: label/record/Rueckgabe  # v4.55: colors
        """items: [((zeile0, spalte0), Text)] ueber den normalen Schreibweg (loest Worksheet_Change aus).
        label: Name der Aktion im Rueckgaengig-Verlauf; record=False beim Rueckgaengig/Wiederholen selbst. True = geschrieben."""
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        ws = self.page.state["ws"]
        if self.page.state["busy"]:
            ui.notify("Es läuft noch ein Vorgang - bitte warten.", type="warning")
            return False  # v4.02
        floor = self.first_data_row0()
        items = [(pos, v) for pos, v in items if pos[0] >= floor]       # Kopfzeilen bleiben unveraendert
        colors = {pos: v for pos, v in (colors or {}).items() if pos[0] >= floor}  # v4.55
        colors_before = {pos: self.cell_manual(ws, pos[0], pos[1]) for pos in colors} if record else {}  # v4.55
        undo_before = [(pos, self.undo_cell(ws, pos[0], pos[1])) for pos, _ in items] if record else []  # v4.02
        undo_rows = self.undo_row_count(ws)  # v4.02

        def work():
            ws.Activate()
            try:
                data_sheet = bool(M28.Is_Data_Sheet(ws))
            except Exception:                        # noqa: BLE001
                data_sheet = False
            old_events = X02.Application.EnableEvents
            if not data_sheet:
                X02.Application.EnableEvents = False   # Worksheet_Change gibt es nur auf Datenblaettern
            block = self.block_rows(items) if data_sheet else []  # v6.11: ganze Zeilen wie in Excel als Block schreiben
            if block:  # v6.11
                X02.Application.EnableEvents = False  # v6.11: keine Pruefung je Zelle (sie loeschte Adresse und Typ, solange InCnt der Zeile noch leer war)
            try:
                for (r, c), v in items:
                    X02.CRange(r + 1, c + 1, ws=ws).Value = v
                if block:  # v6.11
                    self.after_block_write(ws, block)  # v6.11
                if data_sheet and any(c + 1 == int(M25.LED_Cha_Col) for (_r, c), _v in items):  # v5.52: Ausfuellen, Einfuegen, Rueckgaengig im Kanal
                    self.page.columns.recalc_led_start(ws)  # v5.52  # v1.01
                if colors:  # v4.55: Feldfarben nach dem Schreiben setzen (vor dem Einfaerben nach den Regeln, das manuelle Farben auslaesst)
                    self.apply_manual_colors(ws, colors)  # v4.55
                self.auto_color_rows(ws)  # v3.92
            except SystemExit:
                raise RuntimeError("Das Makro wurde mit EndProg beendet") from None
            finally:
                X02.Application.EnableEvents = old_events
        try:
            await self.page.run_in_worker(work)
        except Exception as ex:                      # noqa: BLE001
            logger.exception("Schreiben fehlgeschlagen")
            ui.notify(tr('Fehler beim Schreiben: {ex}', ex=ex), type="negative")  # v2.16
            self.page.table.show(ws)  # v4.02  # v1.01
            return False  # v4.02
        if record and (undo_before or colors_before):  # v4.02  # v4.55
            self.undo_record(ws, undo_before, label or tr("Änderung"), undo_rows, colors_before=colors_before)  # v4.02  # v4.55
        self.page.table.show(ws)  # v1.01
        return True  # v4.02

    def clip_norm(self, t) -> str:  # v4.55
        return str(t or "").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")  # v4.55

    def record_clip(self, a):  # v4.55
        """Kopieren/Ausschneiden: die manuellen Feldfarben der kopierten Zellen zum Text merken (Einfuegen setzt sie wieder)."""  # v4.55
        if isinstance(a, (list, tuple)) and a:  # v4.55
            a = a[0]  # v4.55
        self.clip_buf.clear()  # v4.55
        if not isinstance(a, dict):  # v4.55
            return  # v4.55
        try:  # v4.55
            sh = self.page.state["ws"].tksheet  # v4.55
            meta = a.get("meta") or {}  # v4.55
            if not hasattr(sh, "manual_color_at") or not meta.get("rows") or not meta.get("cols"):  # v4.55
                return  # v4.55
            colors = [[sh.manual_color_at(int(r), int(c)) for c in meta["cols"]] for r in meta["rows"]]  # v4.55
            self.clip_buf.update({"text": self.clip_norm(a.get("text", "")), "colors": colors})  # v4.55
            self.clip_buf.update({"whole": len(meta["cols"]) > 1, "cols": [int(c) for c in meta["cols"]]})  # v6.11: ganze Zeilen kopiert (Zeilennummer oder mehrere markierte Zeilen) und ihre echten Spalten
        except Exception:                            # noqa: BLE001  # v4.55
            logger.debug("Feldfarben beim Kopieren nicht gemerkt", exc_info=True)  # v4.55

    async def op_copy(self, e):  # v4.55: Kontextmenue Kopieren
        self.record_clip(e.args)  # v4.55

    async def op_cut(self, e):  # v4.55: Kontextmenue Ausschneiden
        self.record_clip(e.args)  # v4.55
        await self.op_clear()  # v4.55

    async def op_clear(self, _=None):                      # Entf und Ausschneiden (der Text ist schon in der Zwischenablage)
        if self.ctx_ok():
            if self.ctx_is_rn():                          # Zeilennummer: der ganze Inhalt der Zeilen
                ncols = self.page.columns.last_column(self.page.state["ws"]) or self.page.state["ws"].tksheet.get_total_columns()  # v1.01
                cells = [(rr, cc) for rr in await self.ctx_rows(int(self.ctx_state["r"])) for cc in range(0, ncols)]
            else:
                cells = await self.target_cells(int(self.ctx_state["r"]), self.col_index(self.ctx_state["col"]))
            items = [(pos, "") for pos in cells]  # v6.21
            if await self.write_cells(items, label=tr("Löschen")):  # v6.21
                await self.refresh_icons_after_paste(items)  # v6.21: Issue 131: Symbol der Zeilen mit geleerter Makro-Spalte entfernen (wie beim Rueckgaengig)

    async def refresh_icons_after_paste(self, items: list):
        """Wie M23.Proc_Copy_Row nach dem Kopieren: Symbol der Zeile aus der Beleuchtungs-Spalte neu anlegen. Der eingefuegte
        Name (Spalte Name) bleibt erhalten, Add_Icon_and_Name wuerde ihn sonst aus dem Makro neu setzen."""
        import proggen.M25_Columns as M25
        import proggen.M27_Sheet_Icons as M27
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        ws = self.page.state["ws"]
        try:
            if not M28.Is_Data_Sheet(ws):
                return
            M25.Make_sure_that_Col_Variables_match(ws)
            cfg0, name0, floor = int(M25.Config__Col) - 1, int(M25.LanName_Col) - 1, self.first_data_row0()
        except Exception:                            # noqa: BLE001
            return
        rows = sorted({r for (r, c), _ in items if c == cfg0 and r >= floor})
        if not rows:
            return
        names = {r: v for (r, c), v in items if c == name0}

        def work():
            ws.Activate()
            for r0 in rows:
                row = r0 + 1
                cfg = X02.Cells(row, M25.Config__Col)
                M27.Del_one_Icon_in_IconCol(row, ws)
                if cfg != "":
                    M27.FindMacro_and_Add_Icon_and_Name(cfg, row, ws)
                    if r0 in names and str(X02.Cells(row, M25.LanName_Col)) != names[r0]:
                        X02.CRange(row, M25.LanName_Col, ws=ws).Value = names[r0]
        try:
            await self.page.run_in_worker(work)
        except Exception as ex:                      # noqa: BLE001
            logger.exception("Symbole nach dem Einfuegen nicht aktualisiert")
            ui.notify(tr('Symbole: {ex}', ex=ex), type="warning")  # v2.16
        self.page.table.show(ws)  # v1.01

    async def on_range_write(self, event):  # v1.03
        import proggen.M09_Language as M09  # v1.03

        payload = event.args  # v1.03
        ws = self.page.state["ws"]  # v1.03
        if not isinstance(payload, dict) or payload.get("sheet") != str(id(ws)):  # v1.03
            return  # v1.03
        operation = payload.get("op")  # v1.03
        if operation in ("undo", "redo"):  # v1.03
            await self.op_undo_redo(operation == "redo")  # v1.03
            return  # v1.03
        if operation == "too_big":  # v1.04
            ui.notify(tr("Der Bereich ist zu groß. Höchstens 50000 Zellen auf einmal."), type="warning")  # v1.04
            return  # v1.04
        if not isinstance(payload.get("items"), list) or len(payload["items"]) > 50000:  # v1.03
            return  # v1.03

        floor = self.first_data_row0()  # v1.03
        options = self.page.grid.options  # v1.03
        rows = {row["_r"] for row in options["rowData"] if not row.get("_ro")}  # v1.03
        protected = self.page.columns.readonly_columns(ws)  # v1.03
        columns = {  # v1.03
            int(col["field"][1:]) for col in options["columnDefs"]  # v1.03
            if col.get("field", "").startswith("c") and not col.get("hide")  # v1.03
            and col.get("editable") is not False  # v1.03
        } - protected  # v1.03
        type_column = self.page.columns.typ_column(ws) if M09.CANONICAL_TOKENS else None  # v1.03
        values = {}  # v1.03
        for item in payload["items"]:  # v1.03
            if not isinstance(item, list) or len(item) != 3:  # v1.03
                return  # v1.03
            row, col, value = item  # v1.03
            if type(row) is not int or type(col) is not int or not isinstance(value, str):  # v1.03
                return  # v1.03
            if row >= floor and row in rows and col in columns:  # v1.03
                values[row, col] = M09.Token_Canonical(value) if col == type_column else value  # v1.03
        items = [(pos, value) for pos, value in values.items() if self.undo_cell(ws, *pos) != value]  # v1.03
        if not items:  # v1.03
            return  # v1.03
        labels = {"fill": tr("Ausfüllen"), "cut": tr("Ausschneiden"), "delete": tr("Löschen")}  # v1.03
        label = labels.get(str(payload.get("op")), tr("Einfügen"))  # v1.03
        if await self.write_cells(items, label=label) and self.page.state["ws"] is ws:  # v1.03
            await self.refresh_icons_after_paste(items)  # v1.03

    async def op_paste_insert(self, e):                    # Paste (Zeilen einfuegen): neue Zeilen statt Ueberschreiben
        await self.op_paste(e, insert=True)

    async def op_paste_rows_before(self, _=None):  # v6.11: Kopierte Zeilen vor aktueller Zeile einfuegen (die gemerkten Zeilen, auch von einer Zelle aus)
        if not self.ctx_ok():  # v6.11
            return  # v6.11
        if not self.clip_buf.get("whole") or not self.clip_buf.get("text"):  # v6.11
            ui.notify(tr("Zuerst ganze Zeilen kopieren: Rechtsklick auf die Zeilennummer, Kopieren."), type="info")  # v6.11
            return  # v6.11
        await self.op_paste(None, insert=True, clip_text=self.clip_buf["text"])  # v6.11

    async def op_paste_text(self, e):  # v4.55: Nur Text einfuegen (ohne Feldfarben)
        await self.op_paste(e, text_only=True)  # v4.55

    async def op_paste(self, e, insert=False, text_only=False, clip_text=None):  # v4.55  # v6.11: clip_text: die gemerkten ganzen Zeilen (ohne Zwischenablage)
        a = {"text": clip_text} if clip_text is not None else e.args  # v6.11
        if isinstance(a, (list, tuple)) and a:
            a = a[0]
        text = a.get("text", "") if isinstance(a, dict) else ""
        if isinstance(a, dict) and a.get("text_only"):  # v4.55: Strg+Umschalt+V
            text_only = True  # v4.55
        if not self.ctx_ok() or text == "":
            return
        rn = self.ctx_is_rn() or clip_text is not None  # v6.11: die gemerkten Zeilen wirken wie von der Zeilennummer aus (ab der ersten Spalte)
        if rn and "\t" not in text and "\n" not in text.replace("\r", "").rstrip("\n"):
            ui.notify("Die Zwischenablage enthält keine ganze Zeile. Zuerst Zeile(n) über die Zeilennummer kopieren.",
                      type="warning")
            return
        # Zeilennummer: die kopierten Zeilen ersetzen die angeklickte Zeile (und die folgenden), ab der ersten Spalte
        if insert and not rn:
            ui.notify("Zeilen einfügen geht nur über die Zeilennummer: Rechtsklick auf die Nummer der Zeile, "
                      "über der eingefügt werden soll.", type="info")
            return
        r0, c0 = int(self.ctx_state["r"]), (0 if rn else self.col_index(self.ctx_state["col"]))
        lines = text.replace("\r\n", "\n").replace("\r", "\n")
        if lines.endswith("\n"):
            lines = lines[:-1]
        items = []
        text_lines = lines.split("\n")  # v4.55
        # Wie Excel: ist das Ziel (mehrere markierte Zeilen) ein Vielfaches des kopierten Blocks, wird das Muster wiederholt  # v4.55
        reps = 1  # v4.55
        if not insert and len(text_lines) >= 1:  # v4.55
            sel = await self.ctx_rows(r0)  # v4.55
            if len(sel) > len(text_lines) and len(sel) % len(text_lines) == 0 and sel == list(range(sel[0], sel[0] + len(sel))):  # v4.55
                r0, reps = sel[0], len(sel) // len(text_lines)  # v4.55
        use_colors = (not text_only) and bool(self.clip_buf) and self.clip_buf.get("text") == self.clip_norm(text)  # v4.55: Farben nur, wenn der Text der zuletzt kopierte ist
        src_cols = self.clip_buf.get("cols") if (rn and self.clip_buf.get("whole") and self.clip_buf.get("text") == self.clip_norm(text)) else None  # v6.11: ganze Zeilen in ihre echten Spalten (ausgeblendete Spalten verschieben nichts)
        colmap: dict = {}  # v4.55
        for k in range(reps):  # v4.55
            for i, line in enumerate(text_lines):  # v4.55
                for j, v in enumerate(line.split("\t")):  # v4.55
                    pos = (r0 + k * len(text_lines) + i, src_cols[j] if src_cols and j < len(src_cols) else c0 + j)  # v6.11
                    items.append((pos, v))  # v4.55
                    if use_colors:  # v4.55
                        src = self.clip_buf["colors"]  # v4.55
                        colmap[pos] = src[i][j] if i < len(src) and j < len(src[i]) else None  # v4.55
        if insert:
            n_rows = len({pos[0] for pos, _ in items})
            if r0 < self.first_data_row0():
                ui.notify("Oberhalb der ersten Datenzeile kann nichts eingefügt werden.", type="warning")
                return
            if self.page.state["busy"]:
                ui.notify("Es läuft noch ein Vorgang - bitte warten.", type="warning")
                return

            snap_holder: dict = {}  # v6.12

            def insert_rows():
                ws_ = self.page.state["ws"]
                ws_.Activate()
                snap_holder["before"] = self.sheet_snapshot(ws_)  # v6.12: Stand vor dem Einfuegen (Rueckgaengig)
                # wie der Knopf "Zeile einfuegen" (CWorksheet.addrow_before_current_row): leere Zeilen ueber der angeklickten.
                # M23.Proc_Insert_Line_Above braucht Application.CutCopyMode, das es in der Excel-Schicht nicht gibt.
                ws_.tksheet.insert_rows(rows=n_rows, idx=r0)
                self.page.sync_shapes(ws_)  # v6.11: Testtasten und Symbole der verschobenen Zeilen nachfuehren (sonst hielt Update_TestButtons sie fuer verwaist und loeschte sie)
            try:
                await self.page.run_in_worker(insert_rows)
            except Exception as ex:                  # noqa: BLE001
                logger.exception("Zeilen einfuegen fehlgeschlagen")
                ui.notify(tr('Fehler beim Einfügen der Zeilen: {ex}', ex=ex), type="negative")  # v2.16
                self.page.table.show(self.page.state["ws"])  # v1.01
                return
            ws_ins = self.page.state["ws"]  # v6.12
            await self.write_cells(items, label=tr("Einfügen"), record=False, colors=colmap or None)  # v6.12: ein Schritt fuer Einfuegen und Schreiben (unten)
            await self.refresh_icons_after_paste(items)  # v6.12
            await self.page.run_in_worker(lambda: self.sheet_record(ws_ins, snap_holder.get("before"), tr("Zeilen eingefügt")))  # v6.12
            return  # v6.12
        await self.write_cells(items, label=tr("Einfügen"), colors=colmap or None)  # v4.02  # v4.55
        await self.refresh_icons_after_paste(items)

    def series_value(self, base: str, n: int) -> str:  # v3.93
        """Wert n Schritte nach base: 5 -> 6, V3 -> V4, V01 -> V02, Text ohne Zahl am Ende bleibt unveraendert"""  # v3.93
        import re as _re  # v3.93
        m = _re.match(r"^(.*?)(\d+)$", str(base).strip())  # v3.93
        if not m:  # v3.93
            return str(base)  # v3.93
        num = m.group(2)  # v3.93
        return m.group(1) + str(int(num) + n).zfill(len(num) if num.startswith("0") else 0)  # v3.93

    async def op_fill(self, mode: str):  # v3.93
        """Nach unten ausfuellen (mode copy, Strg+D) und Reihe fortsetzen (mode series): mehrere Zeilen markiert: die oberste Zelle ist die Quelle
        fuer die uebrigen; sonst die Zelle darueber."""  # v3.93
        if not self.ctx_ok():  # v3.93
            return  # v3.93
        ws = self.page.state["ws"]  # v3.93
        r = int(self.ctx_state["r"])  # v3.93
        floor = self.first_data_row0()  # v3.93
        data = ws.tksheet.data  # v3.93
        rows = await self.ctx_rows(r)  # v3.93
        if len(rows) > 1:  # v3.93
            src_row, targets = rows[0], rows[1:]  # v3.93
        else:  # v3.93
            src_row, targets = r - 1, [r]  # v3.93
        if src_row < floor or src_row >= len(data):  # v3.93
            ui.notify(tr("Keine Zeile darüber zum Ausfüllen"), type="warning")  # v3.93
            return  # v3.93
        if self.ctx_is_rn():  # v3.93
            cols = list(range(0, self.page.columns.last_column(ws) or ws.tksheet.get_total_columns()))  # v3.93  # v1.01
        else:  # v3.93
            cols = [self.col_index(self.ctx_state["col"])]  # v3.93
        ro = self.page.columns.readonly_columns(ws) or set()  # v3.93  # v1.01
        items = []  # v3.93
        for c in cols:  # v3.93
            if c in ro:  # v3.93
                continue  # v3.93
            base = data[src_row][c] if c < len(data[src_row]) else ""  # v3.93
            base = "" if base is None else str(base)  # v3.93
            for k, tr_row in enumerate(targets, start=1):  # v3.93
                items.append(((tr_row, c), self.series_value(base, k) if mode == "series" else base))  # v3.93
        if items:  # v3.93
            await self.write_cells(items, label=(tr("Reihe fortsetzen") if mode == "series" else "Strg+D"))  # v3.93  # v4.02

    async def op_fill_down(self, _=None):  # v3.93
        await self.op_fill("copy")  # v3.93

    async def op_fill_series(self, _=None):  # v3.93
        await self.op_fill("series")  # v3.93

    def constrgb_parts(self, text):  # v4.59
        """Zerlegt den Text eines ConstRGB-Makros: (Anfang, [Argumente], Ende, Zahlen R0 G0 B0 R1 G1 B1) oder None (anderes Makro, Variablen statt Zahlen)"""  # v4.59
        m = CONSTRGB_RE.match(text or "")  # v4.59
        if not m:  # v4.59
            return None  # v4.59
        args = m.group(2).split(",")  # v4.59
        if len(args) != 8:  # v4.59
            return None  # v4.59
        try:  # v4.59
            nums = [int(a.strip()) for a in args[2:]]  # v4.59
        except ValueError:  # v4.59
            return None  # v4.59
        if any(n < 0 or n > 255 for n in nums):  # v4.59
            return None  # v4.59
        return m.group(1), args, m.group(3), nums  # v4.59

    def constrgb_text(self, parts, nums):  # v4.59
        """Makrotext mit neuen Zahlen; Leerzeichen um die Argumente bleiben wie sie waren"""  # v4.59
        head, args, tail, _ = parts  # v4.59
        out = list(args[:2])  # v4.59
        for old, n in zip(args[2:], nums):  # v4.59
            out.append(old.replace(old.strip(), str(n), 1) if old.strip() else str(n))  # v4.59
        return head + ",".join(out) + tail  # v4.59

    async def op_mini_color(self, _=None):  # v4.59
        """F3 / Kontextmenue: Mini-Farbtest fuer die Zelle(n) mit dem Makro ConstRGB; OK ersetzt die Farbzahlen im Makrotext (rueckgaengig moeglich)"""  # v4.59
        if not self.ctx_ok() or self.page.state["busy"]:  # v4.59
            return  # v4.59
        r = int(self.ctx_state["r"])  # v4.59
        c = 0 if self.ctx_is_rn() else self.col_index(self.ctx_state["col"])  # v4.59
        cells = [pos for pos in await (self.target_cells(r, c) if not self.ctx_is_rn() else self.color_cells(r, c, True)) if pos[0] >= self.first_data_row0()]  # v4.59
        await self.mini_color_cells(cells)  # v4.83: gemeinsam fuer Tabelle und Grafik

    async def mini_color_cells(self, cells):  # v4.83: aus op_mini_color herausgeloest (Tabelle: markierte Zellen, Grafik: Konfigurationszelle der Zeile)
        import proggen.M25_Columns as M25
        ws = self.page.state["ws"]  # v4.83 (bisher in op_mini_color, v4.59)
        found = [(pos, self.constrgb_parts(self.undo_cell(ws, pos[0], pos[1]))) for pos in cells]  # v4.59
        found = [(pos, p) for pos, p in found if p]  # v4.59

        def led_of_row(row0):  # v4.81: LED der Zeile aus den Spalten Start LedNr, LEDs und LED Channel (None: keine LED-Nummer)
            try:  # v4.60
                M25.Make_sure_that_Col_Variables_match(ws)  # v4.60
                num = lambda col, default: (lambda m: int(m.group(1)) if m else default)(re.match(r"^\s*(\d+)", self.undo_cell(ws, row0, int(col) - 1)))  # noqa: E731  # v4.60
                first = re.match(r"^\s*(?:(\d+)\s*-\s*)?(\d+)", self.undo_cell(ws, row0, int(M25.LED_Nr__Col) - 1))  # v4.61: 17, 0-17 oder 2-17 (Kanal-LedNr)
                if first:  # v4.60
                    return (int(first.group(2)), max(num(M25.LEDs____Col, 1), 1), int(first.group(1)) if first.group(1) is not None else num(M25.LED_Cha_Col, 0))  # v4.61
            except Exception:                              # noqa: BLE001  # v4.60
                logger.debug("Mini-Farbtest: LED der Zeile nicht gelesen", exc_info=True)  # v4.60
            return None  # v4.81

        if not found:  # v4.81: kein ConstRGB mit festen Zahlen: Mini-Farbtest nur zum Testen der LED der Zeile (z. B. LED suchen mit Blinken), es wird nichts gespeichert
            led = led_of_row(cells[0][0]) if cells else None  # v4.81
            if led is None:  # v4.81
                ui.notify(tr("Der Mini-Farbtest gilt für Zeilen mit einer LED-Nummer. Bitte eine Zelle einer solchen Zeile anklicken."), type="warning")  # v4.81
                return  # v4.81
            await web_colorcheck.open_mini(self.page.ctrl, None, title=tr("Mini-Farbtest"), led=led, passive=True)  # v4.82: nichts senden, bis Blinken oder Farbaenderung
            return  # v4.81
        nums = found[0][1][3]  # v4.59: R0 G0 B0 R1 G1 B1 des ersten Makros
        led = led_of_row(found[0][0][0])  # v4.81 (bisher inline, v4.60/v4.61)
        result = await web_colorcheck.open_mini(self.page.ctrl, None, title=tr("Mini-Farbtest"), led=led,  # v4.60
                                                slots=[("Farbe bei Ein (R1, G1, B1)", tuple(nums[3:6])), ("Farbe bei Aus (R0, G0, B0)", tuple(nums[0:3]))])  # v4.60
        if result:  # v4.59
            new = [*result[1], *result[0]]  # v4.59: R0 G0 B0 (Aus) dann R1 G1 B1 (Ein)
            items = [(pos, self.constrgb_text(p, new)) for pos, p in found]  # v4.59
            await self.write_cells(items, label=tr("Farbe (Mini-Farbtest)"))  # v4.59

    async def on_cell_op(self, e):                         # Tastenkuerzel aus der Tabelle (Strg+X, Strg+V, Entf)
        a = e.args or {}
        self.ctx_state.clear()
        self.ctx_state.update({"r": a.get("r"), "col": a.get("col")})
        if a.get("op") == "copy":  # v4.55
            self.record_clip(a)  # v4.55
        elif a.get("op") in ("cut", "delete"):  # v4.55
            if a.get("op") == "cut":  # v4.55
                self.record_clip(a)  # v4.55
            now_t = time.monotonic()  # v5.32
            logger.info("Zellbefehl %s in Zeile %s, Spalte %s (busy=%s)", a.get("op"), a.get("r"), a.get("col"), self.page.state["busy"])  # v5.32: Diagnose zu 'Es laeuft noch ein Vorgang' nach Entf
            if self.page.state["busy"] or now_t - self.page.state.get("last_clear_t", 0) < 0.8:  # v5.32: Entf ein zweites Mal (Tastenwiederholung oder doppeltes Ereignis) waehrend oder kurz nach dem Loeschen: ignorieren statt Warnung
                self.page.state["last_clear_t"] = now_t  # v5.32
                return  # v5.32
            self.page.state["last_clear_t"] = now_t  # v5.32
            await self.op_clear()
            self.page.state["last_clear_t"] = time.monotonic()  # v5.32
        elif a.get("op") == "paste":
            await self.op_paste(types.SimpleNamespace(args=a))
        elif a.get("op") == "filldown":  # v3.93
            await self.op_fill("copy")  # v3.93
        elif a.get("op") == "minicolor":  # v4.58
            await self.op_mini_color()  # v4.58
        elif a.get("op") == "undo":  # v4.02
            await self.op_undo()  # v4.02
        elif a.get("op") == "redo":  # v4.02
            await self.op_redo()  # v4.02

    async def op_toggle_active(self, r):  # v2.93
        """Haken der Spalte Aktiv der markierten Zeilen umschalten (Leertaste, Kontextmenue)"""  # v2.93
        import proggen.M02_Public as M02
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import ExcelAPI.XLA_Application as X02
        ws = self.page.state["ws"]  # v2.93
        if self.page.state["busy"]:  # v2.93
            ui.notify("Es läuft noch ein Vorgang - bitte warten.", type="warning")  # v2.93
            return  # v2.93
        ec = self.page.columns.enable_column(ws)  # v2.93  # v1.01
        if ec is None or self.page.columns.is_libraries_sheet(ws):  # v2.93: nur Datenblaetter  # v1.01
            return  # v2.93
        data = ws.tksheet.data  # v2.93
        floor = self.first_data_row0()  # v2.93
        shown_rows = getattr(ws.tksheet, "displayed_rows", None)  # v2.93: versteckte Zeilen bleiben unveraendert
        shown_set = set(shown_rows) if shown_rows else None  # v2.93
        rows = [x for x in await self.ctx_rows(int(r)) if floor <= x < len(data) and (shown_set is None or x in shown_set)]  # v2.93

        def active_of(x):  # v2.93
            return data[x][ec] if ec < len(data[x]) else ""  # v2.93

        def has_content(x):  # v2.93
            return any(str(v).strip() != "" for i, v in enumerate(data[x]) if i != ec)  # v2.93
        value, todo = plan_active_toggle(rows, active_of, has_content, hook=chr(M02.Hook_CHAR))  # v2.93
        if not todo:  # v2.93
            return  # v2.93
        try:  # v2.93
            await self.page.run_in_worker(lambda: apply_active_toggle(ws, todo, ec, value, X02, M20, M25))  # v2.93
        except Exception as ex:                      # noqa: BLE001  # v2.93
            logger.exception("Aktiv umschalten fehlgeschlagen")  # v2.93
            ui.notify(tr('Fehler beim Schreiben: {ex}', ex=ex), type="negative")  # v2.93
        self.page.table.show(ws)  # v2.93  # v1.01

    async def on_space(self, e):  # v2.93: Leertaste in der Tabelle
        a = e.args or {}  # v2.93
        if a.get("r") is None:  # v2.93
            return  # v2.93
        await self.op_toggle_active(int(a["r"]))  # v2.93

    async def op_toggle_active_ctx(self):  # v2.93: Eintrag im Kontextmenue
        if self.ctx_ok():  # v2.93
            await self.op_toggle_active(int(self.ctx_state["r"]))  # v2.93

    async def op_set_color(self):
        if not self.ctx_ok():
            return
        sh = self.page.state["ws"].tksheet
        rn = self.ctx_is_rn()
        r = int(self.ctx_state["r"])
        c = 0 if rn else self.col_index(self.ctx_state["col"])
        hl = sh._row_hl.get(r) if rn else sh._cell_hl.get((r, c))
        initial = (hl.bg if hl is not None and hl.bg else None) or "#FFFFFF"
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[420px] max-w-full"):
            ui.label("Hintergrundfarbe der Zelle").classes("text-h6")
            color = web_dialogs.color_input(ui, label="Farbe", value=initial).classes("w-full")          # die Farbwahl geht neben dem Knopf auf und verdeckt OK nicht  # v2.67
            with ui.row().classes("justify-end w-full"):
                ui.button("Abbrechen", on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
                ui.button("OK", on_click=lambda: dlg.submit(color.value)).classes("mll-default")
        chosen = await dlg
        web_dialogs.safe_delete(dlg)
        if chosen:
            await self.write_cells([], label=tr("Feldfarbe"), colors={pos: chosen for pos in await self.color_cells(r, c, rn)})  # v4.55: manuell gesetzt: vor den Faerberegeln geschuetzt, rueckgaengig moeglich

    async def color_cells(self, r, c, rn) -> list:  # v4.55
        """Zellen (zeile0, spalte0), die Farbe setzen/entfernen betrifft: die Zelle, bei der Zeilennummer alle Zellen der markierten Zeilen."""  # v4.55
        if rn:  # v4.55
            ncols = self.page.columns.last_column(self.page.state["ws"]) or self.page.state["ws"].tksheet.get_total_columns()  # v4.55  # v1.01
            return [(rr, cc) for rr in await self.ctx_rows(r) for cc in range(0, ncols)]  # v4.55
        return await self.target_cells(r, c)  # v4.55

    async def op_remove_color(self):
        if not self.ctx_ok():
            return
        r = int(self.ctx_state["r"])
        await self.write_cells([], label=tr("Farbe entfernen"), colors={pos: "" for pos in await self.color_cells(r, 0 if self.ctx_is_rn() else self.col_index(self.ctx_state["col"]), self.ctx_is_rn())})  # v4.55

    def menu_row(self, label, shortcut=""):
        with ui.item_section():
            ui.item_label(label)
        if shortcut:
            with ui.item_section().props("side"):          # (ItemSection kennt kein Argument side: Quasar-Eigenschaft)
                ui.item_label(shortcut).classes("text-grey-6")

    async def quick_edit_macro(self, ws_, r, c):  # v5.73
        """Doppelklick auf das Makro-Symbol: der Dialog des vorhandenen Makros mit seinen Werten, ohne Makroauswahl (wie Umschalt + Doppelklick in der Grafik). Das Makro der Zeile wird mit der Suche der Makroauswahl
        ermittelt; ist die Zelle leer, oeffnet die Makroauswahl; ist das Makro unbekannt, oeffnet sie mit einem Hinweis."""  # v5.73
        import proggen.M25_Columns as M25
        from _web.forms import macro_tree  # v5.73
        ws_.tksheet.set_selection(cells={(r, c)}, current=(r, c))  # v5.73
        await self.page.selection.fire_selection_event(ws_)  # v5.73  # v1.01

        def lookup():  # v5.73
            ws_.Activate()  # v5.73
            M25.Make_sure_that_Col_Variables_match(ws_)  # v5.73
            text = str(ws_.tksheet.get_cell_data(r, int(M25.Config__Col) - 1) or "").strip()  # v5.73
            return text, macro_tree.macro_result_for_text(text)  # v5.73
        try:  # v5.73
            text, found = await self.page.run_in_worker(lookup)  # v5.73
        except Exception:                                  # noqa: BLE001  # v5.73
            logger.debug("Makro der Zeile nicht ermittelt", exc_info=True)  # v5.73
            text, found = "", ""  # v5.73
        if found:  # v5.73
            macro_tree.force_result(found)  # v5.73
        elif text:  # v5.73
            ui.notify(tr("Das Makro in dieser Zeile ist nicht bekannt. Die Makroauswahl wird geöffnet."), type="warning")  # v5.73
        try:  # v5.73
            await self.page.selection.open_macro_dialog(ws_)  # v5.73  # v1.01
        finally:  # v5.73
            macro_tree.clear_forced()  # v5.73

    async def on_dblmacro(self, e):
        import proggen.M02_Public as M02
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        if self.page.tabs.value != "pg":return  # v6.47: Keine ProgGenerator-Dialoge aus anderen Editoren öffnen.
        """Doppelklick auf Typ, Name oder Beleuchtung."""  # v3.71
        a = e.args or {}
        if a.get("quick"):  # v5.73: Doppelklick auf das Makro-Symbol: den wartenden Einfachklick abbrechen und warten, bis die Klicks davor fertig sind (wie in on_graph_hit)
            self.page.state["icon_click"] = None  # v5.73
            self.page.state["icon_dbl_t"] = time.monotonic()  # v5.73
            for _ in range(30):  # v5.73
                if not self.page.state["busy"]:  # v5.73
                    break  # v5.73
                await asyncio.sleep(0.1)  # v5.73
        if self.page.state["busy"]:  # v3.71
            return
        try:
            r, c = int(a["r"]), int(str(a["col"])[1:])
        except (KeyError, TypeError, ValueError):
            return
        ws_ = self.page.state["ws"]
        if not M28.Is_Data_Sheet(ws_) or r + 1 < M02.FirstDat_Row:  # v3.71
            return  # v3.71
        M25.Make_sure_that_Col_Variables_match(ws_)  # v3.71
        if a.get("quick") and c + 1 == M25.MacIcon_Col:  # v5.73: Doppelklick auf das Makro-Symbol
            self.page.state["icon_click"] = None  # v5.73
            await self.quick_edit_macro(ws_, r, c)  # v5.73
            return  # v5.73
        if c + 1 == M25.Inp_Typ_Col:  # v3.71: Doppelklick auf Typ: Typauswahl (Beitrag moosbewohner, PR 5)
            def choose_type():  # v3.71
                ws_.Activate()  # v3.71
                if not M25.Address_starts_with_a_Number(r + 1):  # v3.73: noch keine Adresse: statt nichts zu tun den Dialog der Adress-Spalte starten
                    import proggen.F00_mainbuttons as F00_adr  # v3.73
                    X02.Cells(r + 1, int(M25.DCC_or_CAN_Add_Col) or int(M25.SX_Channel_Col)).Select()  # v3.73
                    F00_adr.Dialog_Button_Click()  # v3.73: wie der Knopf Dialog mit der Zelle der Adress-Spalte
                    return  # v3.73
                M20.Select_Typ_by_Dialog(X02.Cells(r + 1, c + 1))  # v3.71

            await self.page.run_in_worker(choose_type)  # v3.71
            self.page.table.show(ws_)  # v3.71  # v1.01
            return  # v3.71
        if not web_layout.get_dblclick(self.page.ctrl) or c + 1 not in (M25.LanName_Col, M25.Config__Col):  # v3.71
            return  # v3.71
        ws_.tksheet.set_selection(cells={(r, c)}, current=(r, c))
        await self.page.selection.fire_selection_event(ws_)  # v1.01
        await self.page.selection.open_macro_dialog(ws_)  # v1.01
