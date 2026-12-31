# Datei-Version: 1.02 (2026-12-30) - table.py
# ----------------------------------------------------------------------------------------------
# Name:           table.py
# Path:           _web/main/table.py
# Version:        1.02
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.02 2026-12-30 Gesammelte Zelleingaben und automatische Spaltenbreiten gemeinsam erhalten.
#   1.01  2026-12-30  Version 7.22, Issue 560: nach neuen Spaltenbreiten auf die Fensterbreite verteilen. Zeilen mit '# v7.22'
#   1.00  2026-12-25  Neu (Version 6.74, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Tabelle: das aktive Blatt anzeigen (show) und wechseln (activate), Schaltflaechen des Blatts, Zelle markieren,
Tabelle neu berechnen und reparieren, Anzeige nachziehen, waehrend ein Befehl laeuft.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import json
import logging
import time

from nicegui import ui

from _web import web_graph
from _web import web_layout
from _web.web_js import font_scales
from _web.web_logic import decor_signature, icon_column_width, renderer_columns, style_columns
from headless.headless_gridmodel import build_grid, row_number_width
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

ICON_HEADER_URL = "/mll_icons/Icon_Icon.png"  # v6.16: Symbol fuer die Ueberschrift der Spalte Icon (icons/Icon_Icon.png, 64 x 64, weiss)


class Table:
    """Tabelle der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.shown = {"version": -1, "shapes": -1}
        self.dbl_sent = {"key": None}
        self.controls_cache = {"key": None}
        self.find_hooks = {"marks": None}  # v3.28: wird von der Suche gesetzt (Markierung der Treffer nach Blattwechsel)
        self.sheet_conn_hook = {"fn": None}  # v4.90 (Issue 59): wird beim Seitenaufbau weiter unten gesetzt

    def build(self):
        """Auswahl der Makros mitverfolgen und die Anzeige nachziehen, waehrend ein Befehl laeuft"""
        self.hook_selection()
        ui.timer(0.5, self.refresh_while_busy)

    def load_sheet_dict(self):
        self.page.state["sheets"] = {ws.Name: ws for ws in self.page.wb.sheets}

    def sync_all_sheets(self):
        for sheet in list(self.page.wb.sheets):
            try:
                self.page.sync_shapes(sheet)
            except Exception:                      # noqa: BLE001
                logger.exception("Shapes von Blatt %s nicht nachgefuehrt", getattr(sheet, "Name", "?"))

    def refresh_after_transfer(self):  # v4.89 (Pull Request 57, moosbewohner)
        """Nach externer Tabellenuebernahme denselben Anzeigeweg wie run_command nutzen."""  # v4.89
        self.load_sheet_dict()  # v4.89
        self.hook_selection()  # v4.89
        current = self.page.wb.ActiveSheet if self.page.wb.ActiveSheet in self.page.wb.sheets else self.page.wb.sheets[0]  # v4.89
        self.page.state["ws"] = current  # v4.89
        self.page.sheet_tabs.rebuild_sheet_tabs()  # v4.89  # v6.71
        self.show(current)  # v4.89

    def recalc_table(self):  # v1.59
        """Menue Tabelle: Proggenerator Tabelle neuberechnen. Alle Tabellenblaetter neu rechnen (LED-Zahlen je Kanal und Start-LED-Nummern, auch die
        der eingebundenen Blaetter), danach fuer das aktive Blatt wie "Symbole aktualisieren" und "Testtasten neu aufbauen"."""
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import ExcelAPI.XLA_Application as X02
        active = X02.ActiveSheet  # v1.59
        M20.Update_All_Start_LedNr()  # v1.59
        active.Select()                                  # Update_All_Start_LedNr waehlt nacheinander alle Blaetter  # v1.59
        M25.Make_sure_that_Col_Variables_match()  # v1.59
        active.refreshicons()                            # Symbole aktualisieren (rechnet das Blatt noch einmal und zeichnet neu)  # v1.59
        M20.ResetTestButtons(False)                      # Testtasten auf den Stand der Tabelle bringen  # v1.59

    def repair_table(self):  # v2.11
        """Menue Tabelle -> Tabelle reparieren: nach Rueckfrage Symbole und Testtasten ALLER Datenblaetter neu aufbauen (rebuild_decorations).
        Das ist die Reparatur fuer fehlende oder falsch stehende Symbole und Testtasten; "Tabelle neu berechnen" legt fehlende nicht an."""
        import ExcelAPI.XLA_Application as X02
        answer = X02.MsgBox("Symbole und Testtasten aller Datenblätter werden gelöscht und aus dem Tabelleninhalt neu angelegt. Bei großen Tabellen kann das einige Sekunden dauern.\n\n"  # v2.11
                            "Das ist nur nötig, wenn Symbole oder Testtasten fehlen oder an der falschen Zeile stehen. Sonst genügt \"Tabelle neu berechnen\".\n\nJetzt reparieren?",  # v2.11
                            4 + 32, "Tabelle reparieren")                                              # Ja/Nein mit Fragezeichen  # v2.11
        if answer != 6:                                                                              # 6 = Ja  # v2.11
            return  # v2.11
        self.rebuild_decorations()  # v2.11

    def rebuild_decorations(self):
        """Reparatur: Symbole und Testtasten aller Datenblaetter aus dem Tabelleninhalt neu anlegen (wie beim Laden
        einer PGF-Datei). Aendert die Namen in der Spalte Name nicht von Hand, sondern setzt sie aus dem Makro."""
        import proggen.M02_Public as M02
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import proggen.M27_Sheet_Icons as M27
        import proggen.M28_Diverse as M28
        import proggen.M30_Tools as M30
        import ExcelAPI.XLA_Application as X02
        for sheet in list(self.page.wb.sheets):
            try:
                if not M28.Is_Data_Sheet(sheet):
                    continue
                sheet.Activate()
                for shape in list(getattr(sheet, "shapelist", []) or []):
                    name = str(getattr(shape, "Name_val", "") or "")
                    is_pic = getattr(shape, "Type", None) == getattr(X02, "msoPicture", object()) or \
                        name.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".svg"))
                    if is_pic or getattr(shape, "OnAction", "") == "DCCSend":
                        sheet.deleteshape(shape)
                M25.Make_sure_that_Col_Variables_match()
                for row in range(int(M02.FirstDat_Row), int(M30.LastUsedRow()) + 1):
                    cfg = X02.Cells(row, M25.Config__Col)
                    if cfg != "":
                        M27.FindMacro_and_Add_Icon_and_Name(cfg, row, sheet)
                # ResetTestButtons aktualisiert nur vorhandene Testtasten (ohne sie legt es keine an, ausser fuer die erste Zeile).
                # Neu anlegen kann Update_TestButtons(redraw=True), wie das Neuzeichnen des Blatts in Excel.
                for row in range(int(M02.FirstDat_Row), int(M30.LastUsedRow()) + 1):  # v1.52
                    start = X02.Cells(row, M25.Start_V_Col)  # v1.52
                    if start != "":  # v1.52
                        M20.Update_TestButtons(row, X02.val(start), redraw=True)  # v1.52
                    else:  # v1.52
                        M20.Update_TestButtons(row, redraw=True)  # v1.52
                self.page.sync_shapes(sheet)
            except Exception:                      # noqa: BLE001
                logger.exception("Symbole/Testtasten fuer Blatt %s nicht aufgebaut", getattr(sheet, "Name", "?"))
        self.page.state["ws"].Activate()

    def update_dbl(self, ws, force=False):
        """Dem Browser sagen, ob und in welchen Spalten ein Doppelklick die Makroauswahl oeffnet (nur Datenblaetter, Schalter in den Einstellungen)."""
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        cols, type_col, icon_col, first = [], None, None, 0  # v5.73
        try:
            if M28.Is_Data_Sheet(ws):
                M25.Make_sure_that_Col_Variables_match(ws)
                cols = [f"c{int(M25.LanName_Col) - 1}", f"c{int(M25.Config__Col) - 1}"]
                type_col = f"c{int(M25.Inp_Typ_Col) - 1}"  # v3.71
                ic_ = self.page.columns.icon_column(ws)  # v5.73
                icon_col = f"c{ic_}" if ic_ is not None else None  # v5.73
                first = int(M02.FirstDat_Row) - 1
        except Exception:                                    # noqa: BLE001
            logger.debug("Spalten fuer den Doppelklick nicht ermittelbar", exc_info=True)
        on = bool(cols) and web_layout.get_dblclick(self.page.ctrl)
        key = (on, tuple(cols), type_col, icon_col, first)  # v5.73
        if key != self.dbl_sent["key"] or force:
            self.dbl_sent["key"] = key
            ui.run_javascript("window.mllDbl = %s;" % json.dumps({"on": on, "cols": cols, "typeCol": type_col, "iconCol": icon_col, "first": first}))  # v5.73

    def sheet_controls(self, ws) -> list:
        """CommandButtons aus dem Abschnitt "Controls" der Blattdefinition, in der Reihenfolge Zeile/Spalte der Formulare"""
        import proggen.M09_Language as M09
        try:
            controls = ws.Workbook.sheetdict.get(ws.Name, {}).get("Controls") or {}
        except Exception:                                  # noqa: BLE001
            return []
        forms = [f for k, f in controls.items() if k != "Default" and isinstance(f, dict)]
        forms.sort(key=lambda f: (f.get("Row") or 0, f.get("Col") or 0))
        found = []
        for form in forms:
            for comp in form.get("Components") or []:
                if comp.get("Type") == "CommandButton" and comp.get("Command"):
                    found.append({"name": comp.get("Name", ""), "command": comp["Command"],
                                  "caption": M09.Get_Language_Str(comp.get("Caption", "") or comp.get("Name", "")),
                                  "tip": M09.Get_Language_Str(comp.get("ControlTipText", "")) if comp.get("ControlTipText") else ""})
        return found

    def refresh_controls(self, ws):
        items = self.sheet_controls(ws)
        key = (ws.Name, tuple((i["name"], i["command"], i["caption"]) for i in items))
        if key == self.controls_cache["key"]:
            return
        self.controls_cache["key"] = key
        self.page.controls_row.clear()
        with self.page.controls_row:
            for item in items:
                func = getattr(ws.Workbook, "jumptable", {}).get(item["command"])
                if func is None:
                    logger.info("Schaltflaeche '%s' von Blatt %s: Funktion '%s' nicht in der JumpTable", item["caption"], ws.Name,
                                item["command"])
                    continue
                btn = ui.button(item["caption"], on_click=self.page.commands.run_command(func, item["caption"])).props("outline no-caps dense")
                if item["tip"]:
                    btn.tooltip(item["tip"])
        self.page.controls_row.set_visibility(len(self.page.controls_row.default_slot.children) > 0)

    def show(self, ws):
        import proggen.M09_Language as M09
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        t_start = time.perf_counter()  # v1.49
        try:
            self.refresh_controls(ws)
        except Exception:                                  # noqa: BLE001
            logger.debug("Schaltflaechen des Blatts nicht aufgebaut", exc_info=True)
        self.update_dbl(ws)
        version = ws.tksheet.version
        self.shown["shapes"] = len(getattr(ws, "shapelist", []) or [])
        ic = self.page.columns.icon_column(ws)
        ec = self.page.columns.enable_column(ws)
        shown_rows = getattr(ws.tksheet, "displayed_rows", None)                  # Breite der Zeilennummer nach der groessten angezeigten Nummer (_r + 1)  # v1.96
        max_row_number = (max(shown_rows) + 1) if shown_rows else len(getattr(ws.tksheet, "data", None) or [])  # v1.96
        buttons_by_cell = self.page.test_button_data(ws)  # v3.89: alle Testtasten einer Zeile stehen in der Spalte Typ (Pull Request #7, moosbewohner)
        type_col = self.page.columns.typ_column(ws)  # v3.89
        if type_col is not None:  # v3.89
            buttons_by_row = {}  # v3.89
            for (row, _column), buttons in sorted(buttons_by_cell.items()):  # v3.89
                buttons_by_row.setdefault(row, []).extend(buttons)  # v3.89
            buttons_by_cell = {(row, type_col): buttons for row, buttons in buttons_by_row.items()}  # v3.89
        column_defs, rows, pinned, meta = build_grid(ws.tksheet, self.page.collect_icons(ws),
                                                     no_edit_cols=(self.page.columns.readonly_columns(ws) or ({ic} if ic is not None else None)),  # v3.72
                                                     check_cols={ec} if ec is not None else None,
                                                     max_col=self.page.columns.last_column(ws), tooltip_cols=self.page.columns.tooltip_columns(ws),
                                                     test_buttons=buttons_by_cell,  # v3.89
                                                     display_cols=({self.page.columns.typ_column(ws): M09.Token_Display} if M09.CANONICAL_TOKENS and self.page.columns.typ_column(ws) is not None else None),  # v2.14
                                                     display_cells=M09.Get_Display_Cells(ws),        # Spaltenkoepfe (mit Tooltip) und Namensspalte in der eingestellten Sprache  # v2.15
                                                     bold_colored=str(self.page.ctrl.getConfigData("ColoredRowsBold") or "").strip().lower() in ("1", "true", "ja", "yes", "an", "ein", "on"),  # v3.27: Schrift in eingefaerbten Zeilen fett (Option)
                                                     row_number_width=row_number_width(max_row_number, font_scales(self.page.ctrl)["grid"]))  # v1.96
        if ic is not None and M28.Is_Data_Sheet(ws):  # v6.16: Spalte Icon: Ueberschrift als Symbol statt Text, Spalte so schmal wie das Symbol
            icon_field = f"c{ic}"  # v6.16
            for head in pinned:  # v6.16
                if head.get("_r") == 1:  # v6.16: Zeile 2 (Ueberschriften); der Tooltip (_tt) bleibt
                    head[icon_field] = ""  # v6.16
                    head.setdefault("_img", {})[icon_field] = ICON_HEADER_URL  # v6.16
            icon_width = icon_column_width(font_scales(self.page.ctrl)["grid"])  # v6.16
            for column in column_defs:  # v6.16
                if column.get("field") == icon_field:  # v6.16
                    column.update(width=icon_width, minWidth=icon_width, maxWidth=icon_width, resizable=False, cellClass="mll-icon-col", headerClass="mll-icon-col")  # v6.16
                    break  # v6.16
        if M28.Is_Data_Sheet(ws):
            M25.Make_sure_that_Col_Variables_match(ws)
            config_field = f"c{M25.Config__Col - 1}"
            for column in column_defs:
                if column.get("field") == config_field:
                    column.update(cellEditor="agLargeTextCellEditor", cellEditorPopup=True,
                                  cellEditorParams={"rows": 8, "cols": 65, "maxLength": 20000})
        if type_col is not None and buttons_by_cell:  # v3.89: Spalte Typ so breit, dass der ganze Typtext und alle Tasten Platz haben
            scale = font_scales(self.page.ctrl)["grid"]  # v3.89
            shown_text = {r_["_r"]: str(r_.get(f"c{type_col}") or "") for r_ in rows}  # v3.89
            label_width = int(max(len(shown_text.get(row, "")) * 6 + 10 for row in buttons_by_cell) * scale)  # v3.89: laengster Typtext einer Zeile mit Tasten
            button_width = max(sum(max(18, 6 * len(button["t"]) + 6) * scale + 3 for button in buttons) for buttons in buttons_by_cell.values())  # v3.89
            required_width = int(label_width + button_width + 17)  # v3.89
            for column in column_defs:  # v3.89
                if column.get("field") == f"c{type_col}":  # v3.89
                    column["cellRendererParams"] = {"labelWidth": label_width}  # v3.89
                    column["minWidth"] = max(column.get("minWidth", 0), required_width)  # v3.89
                    column["width"] = max(column.get("width", 0), column["minWidth"])  # v3.89
                    break  # v3.89
        t_build = time.perf_counter()  # v1.49
        if self.page.shapes_debug:  # v1.51
            logger.info("SHAPES: show(%s): %s | Zeilen mit Testtasten %s | Zeilen mit Symbol %s", ws.Name, self.page.shapes_report(ws),  # v1.51
                        sorted(r["_r"] for r in rows if r.get("_tb"))[:40], sorted(r["_r"] for r in rows if r.get("_img"))[:40])  # v1.51
        header_height = int(round(24 * font_scales(self.page.ctrl)["grid"]))
        row_height = int(round(22 * font_scales(self.page.ctrl)["grid"]))
        # Aufbau der Spalten ohne die Breiten: Zieht der Benutzer eine Spalte breiter, kennt AG Grid die Breite schon; ein
        # Neuaufbau des ganzen Grids (der die Bildlaufposition kostet) ist dafuer nicht noetig.
        layout = (ws.Name, (header_height, row_height if self.page.row_height_fixed else None),
                  tuple((c.get("colId") or c.get("field"), c.get("hide"), c.get("editable"),
                         ":tooltipValueGetter" in c, c.get("cellClass"), c.get("headerName"), c.get("pinned"), c.get("minWidth"), (c.get("cellRendererParams") or {}).get("labelWidth")) for c in column_defs))  # v3.89
        full_update = layout != self.shown.get("layout") or self.page.grid_update == "full"
        widths = {(c.get("colId") or c.get("field")): c.get("width") for c in column_defs}      # Breiten, die der Browser kennt (Stand der letzten Anzeige)  # v1.49
        old_rows = self.page.grid.options.get("rowData") or []              # Stand, den der Browser gerade hat
        old_pinned = self.page.grid.options.get("pinnedTopRowData") or []
        if not full_update and decor_signature(rows) != decor_signature(old_rows):  # v1.52
            full_update = True                             # Symbole oder Testtasten kommen dazu oder fallen weg: alles senden (wie bis 1.48)  # v1.52
        # Bleibt der Aufbau der Spalten gleich und kennt der Server die Ankerzeile des letzten Klicks (juenger als 6 s, gleiches
        # Blatt), wird danach genau diese Zeile wieder an den oberen Rand gestellt. Sonst die Pixelposition wie bisher merken.
        anchor = self.page.state.get("anchor")
        use_anchor = bool(not full_update and anchor and anchor.get("sheet") == ws.Name and time.monotonic() - anchor["mono"] < 6.0)
        if not use_anchor:
            try:
                self.page.grid.client.run_javascript(f"mllFreeze({json.dumps(ws.Name)})")      # Bildlaufposition vor der Aktualisierung merken
            except Exception:                              # noqa: BLE001
                logger.debug("mllFreeze nicht ausgefuehrt", exc_info=True)
        if full_update and self.page.scroll_debug and self.shown.get("layout"):
            old_l, new_l = self.shown["layout"], layout
            diff = [(i, a, b) for i, (a, b) in enumerate(zip(old_l[2], new_l[2])) if a != b][:3]
            logger.info("SCROLL: Spaltenaufbau geaendert: Blatt %r -> %r, Kopfhoehe %s -> %s, Spalten %d -> %d, Unterschiede %s",
                        old_l[0], new_l[0], old_l[1], new_l[1], len(old_l[2]), len(new_l[2]), diff)
        range_sheet = str(id(ws))  # v1.02
        if self.page.grid_wrap is not None and self.shown.get("range_sheet") != range_sheet:  # v1.02
            self.page.grid_wrap.props(f'data-mll-sheet={range_sheet}')  # v1.02
            self.shown["range_sheet"] = range_sheet  # v1.02
        self.shown["layout"] = layout
        # Jede Zuweisung an grid.options laesst NiceGUI die ganze Tabelle an den Browser schicken, AG Grid baut dann Spalten und Zeilen neu auf
        # (auf langsamen Rechnern eine lange weisse Flaeche, auch wenn sich nur eine Zeile geaendert hat). Im unveraenderten Fall werden die
        # Optionen deshalb still nachgefuehrt (dict.__setitem__ umgeht die Beobachtung) und nur die Unterschiede mit run_grid_method gesendet.
        opts = self.page.grid.options  # v1.49
        put = (lambda k, v: opts.__setitem__(k, v)) if full_update else (lambda k, v: dict.__setitem__(opts, k, v))  # v1.49
        put("headerHeight", header_height)  # v1.49
        if self.page.row_height_fixed:
            put("rowHeight", row_height)  # v1.49
        put("columnDefs", column_defs)  # v1.49
        put("rowData", rows)  # v1.49
        put("pinnedTopRowData", pinned)  # v1.49
        changed_rows: list = []
        refresh_cols: set = set()  # v1.50
        mode = "komplett"
        if not full_update:
            if widths != self.shown.get("widths"):              # Breiten wurden von einem Makro geaendert (Ziehen meldet on_column_resized): Spalten neu senden  # v1.49
                self.page.grid.run_grid_method("setGridOption", "columnDefs", column_defs)  # v1.49
                self.page.grid.run_grid_method("sizeColumnsToFit")  # v7.22: die Breiten am Blatt sind nicht auf das Fenster verteilt
            same_rows = [r["_r"] for r in old_rows] == [r["_r"] for r in rows]
            if same_rows:
                # Gleiche Zeilen wie im Browser: nur die geaenderten schicken (applyTransaction). AG Grid fasst die anderen Zeilen
                # nicht an, die Bildlaufposition bleibt, und es wird weniger uebertragen.
                old_by_id = {r["_r"]: r for r in old_rows}
                changed_rows = [r for r in rows if old_by_id[r["_r"]] != r]
                mode = f"{len(changed_rows)} geaenderte Zeilen"
                if pinned != old_pinned:
                    self.page.grid.run_grid_method("setGridOption", "pinnedTopRowData", pinned)
                if changed_rows:
                    self.page.grid.run_grid_method("applyTransaction", {"update": changed_rows})
                    refresh_cols = renderer_columns(changed_rows) | renderer_columns([old_by_id[r["_r"]] for r in changed_rows])  # v1.50
                    refresh_cols |= style_columns(old_rows, changed_rows)  # Farben, die sich geaendert haben (Zeilen faerben)  # v2.23
            else:                                          # Zeilen eingefuegt/geloescht/ausgeblendet: alle Zeilen austauschen
                mode = "alle Zeilen"
                self.page.grid.run_grid_method("setGridOption", "pinnedTopRowData", pinned)
                self.page.grid.run_grid_method("setGridOption", "rowData", rows)
                refresh_cols = renderer_columns(rows) | renderer_columns(old_rows)  # v1.50
                refresh_cols |= style_columns(old_rows, rows)  # Farben, die sich geaendert haben (Zeilen faerben)  # v2.23
        else:
            self.page.grid.update()                                  # neue Spalten (anderes Blatt, Schrift geaendert): alles neu senden
        if refresh_cols:                                   # Testknoepfe und Symbole stehen in Zusatzfeldern der Zeile: die Zellen neu zeichnen lassen  # v1.50
            self.page.grid.run_grid_method("refreshCells", {"columns": sorted(refresh_cols), "force": True})  # v1.50
        if self.page.shapes_debug:  # v1.51
            logger.info("SHAPES: gesendet (%s), refreshCells fuer Spalten %s", mode, sorted(refresh_cols))  # v1.51
        self.shown["widths"] = widths  # v1.49
        if self.page.timing_debug:  # v1.49
            try:  # v1.49
                sent = len(json.dumps(changed_rows if mode.endswith("geaenderte Zeilen") else rows)) // 1024  # v1.49
            except (TypeError, ValueError):  # v1.49
                sent = -1  # v1.49
            t_sent = time.perf_counter()  # v1.49
            logger.info("TIMING: show(%s) %s: Aufbau der Zeilen %d ms, Vergleich und Senden %d ms, gesamt %d ms, %d Zeilen, ca. %d KB gesendet",  # v1.49
                        ws.Name, mode, (t_build - t_start) * 1000, (t_sent - t_build) * 1000, (t_sent - t_start) * 1000, len(rows), sent)  # v1.49
        if self.page.scroll_debug:
            logger.info("SCROLL: show(%s) %s, %d Zeilen", ws.Name, mode, len(rows))
        try:
            if use_anchor:
                if self.page.scroll_debug:
                    logger.info("SCROLL: Ankerzeile Index %s (+%.0f px) wird wieder an den oberen Rand gestellt", anchor["idx"], anchor["off"])
                self.page.grid.run_grid_method("ensureIndexVisible", anchor["idx"], "top")
                self.page.grid.client.run_javascript(f"mllAdjust({anchor['off']:.1f})")
                if len(rows) != len(old_rows):  # v4.84: Zeilen eingefuegt/geloescht: nach dem Neuberechnen der Zeilen im Browser die Ankerzeile noch einmal an den Rand stellen (die neue Zeile darf die Anzeige nicht verschieben)
                    def _again(idx_=anchor["idx"], off_=anchor["off"]):  # v4.84
                        try:  # v4.84
                            self.page.grid.run_grid_method("ensureIndexVisible", idx_, "top")  # v4.84
                            self.page.grid.client.run_javascript(f"mllAdjust({off_:.1f})")  # v4.84
                        except Exception:                  # noqa: BLE001  # v4.84
                            logger.debug("Ankerzeile nicht noch einmal gesetzt", exc_info=True)  # v4.84
                    asyncio.get_running_loop().call_later(0.3, _again)  # v4.84
            else:
                self.page.grid.client.run_javascript("mllRestore()")                       # ... und danach wiederherstellen
        except Exception:                                  # noqa: BLE001
            logger.debug("Bildlaufposition nicht wiederhergestellt", exc_info=True)
        self.shown["version"] = version
        try:
            last_used = self.page.columns.last_entry_row(ws)
        except Exception:                                      # noqa: BLE001
            logger.debug("letzte Zeile mit Eintraegen nicht bestimmbar", exc_info=True)
            last_used = None
        if last_used:
            text = tr('Zeile {zeile} letzte benutzte Zeile von {zeilen} Zeilen', zeile=last_used, zeilen=meta['rows'])  # v2.20
        elif last_used == 0:
            text = tr('Keine Einträge, {zeilen} Zeilen', zeilen=meta['rows'])  # v2.20
        else:
            text = f"{meta['rows']} Zeilen"
        if meta["shown_rows"] != meta["rows"]:                 # Zeilen ausgeblendet (Aus- oder Einblenden)
            text += f", {meta['shown_rows']} sichtbar"
        self.page.info.set_text(text)
        try:  # v2.29
            self.page.graphics.apply_graph_view(ws)  # v2.29  # v6.71
            self.page.graphics.refresh_graph(ws)  # v2.29  # v6.71
        except Exception:                                  # noqa: BLE001  die Grafik darf die Tabelle nie stoeren  # v2.29
            logger.exception("Grafische Ansicht nicht aktualisiert")  # v2.29

    def focus_cell(self, sheet, r, c):
        if self.page.state["ws"] is None or self.page.state["ws"].tksheet is not sheet:
            return
        try:  # v2.29
            if web_graph.show_graph(self.page.graphics.graph_view_for(self.page.state["ws"])):  # v2.29  # v6.71
                self.page.graphics.graph_panel.select(r)                        # die Grafik folgt der Auswahl der Tabelle  # v2.29  # v6.71
        except Exception:                                  # noqa: BLE001  # v2.29
            logger.debug("Auswahl in der Grafik nicht gesetzt", exc_info=True)  # v2.29
        pinned_ids = [p["_r"] for p in self.page.grid.options.get("pinnedTopRowData", [])]
        body_ids = [x["_r"] for x in self.page.grid.options.get("rowData", [])]
        if self.page.scroll_debug:
            logger.info("SCROLL: focus_cell(Zeile=%s, Spalte=%s) -> %s", r, c,
                        "angeheftete Zeile" if r in pinned_ids else (f"Index {body_ids.index(r)}" if r in body_ids else "nicht in der Tabelle"))
        try:
            if r in pinned_ids:
                self.page.grid.run_grid_method("setFocusedCell", pinned_ids.index(r), f"c{c}", "top")
            elif r in body_ids:
                idx = body_ids.index(r)
                self.page.grid.run_grid_method("ensureIndexVisible", idx)
                self.page.grid.run_grid_method("setFocusedCell", idx, f"c{c}")
        except Exception:                        # noqa: BLE001
            logger.debug("focus_cell fehlgeschlagen", exc_info=True)

    def on_prog_select(self, sheet, row, col):         # laeuft im Worker-Thread
        r, c = sheet.displayed_row_to_data(row), sheet.displayed_column_to_data(col)
        self.page.loop.call_soon_threadsafe(self.focus_cell, sheet, r, c)

    def hook_selection(self):
        for w_ in self.page.wb.sheets:
            if self.on_prog_select not in w_.tksheet.on_select:
                w_.tksheet.on_select.append(self.on_prog_select)

    # --- waehrend ein Befehl laeuft (gefuehrter Dialog!) Tabelle nachziehen, wenn sich etwas aendert
    def refresh_while_busy(self):
        ws_ = self.page.state["ws"]
        if not self.page.state["busy"] or not self.page.state.get("live", True) or ws_ is None:
            return
        # Das Neuzeichnen blockiert den Server (und bremst den Befehl); deshalb hoechstens so oft, dass es
        # weniger als ein Achtel der Zeit kostet.
        if time.monotonic() - self.shown.get("last", 0.0) < max(0.5, 8 * self.shown.get("cost", 0.0)):
            return
        shapes_now = len(getattr(ws_, "shapelist", []) or [])
        if ws_.tksheet.version != self.shown["version"] or shapes_now != self.shown["shapes"]:
            t0 = time.monotonic()
            try:
                self.show(ws_)
            except Exception:                    # noqa: BLE001  (Blatt wird gerade im Worker veraendert)
                logger.debug("refresh_while_busy uebersprungen", exc_info=True)
            self.shown["cost"] = time.monotonic() - t0
            self.shown["last"] = time.monotonic()

    def _start_sheet_conn(self, ws):  # v6.56
        """Verbindung an das Blatt anpassen (sheet_conn_hook) als Aufgabe im Kontext der Seite: ui.notify braucht den Client, in einer blossen Aufgabe fehlt der Slot (Fehler 'The current slot cannot be determined')."""
        try:  # v6.56
            client = ui.context.client  # v6.56
        except Exception:                                  # noqa: BLE001  # v6.56: ausserhalb einer Seite: ohne Client (Meldungen entfallen dann)
            client = None  # v6.56

        async def _run():  # v6.56
            if client is None:  # v6.56
                await self.sheet_conn_hook["fn"](ws)  # v6.56
                return  # v6.56
            with client:  # v6.56
                await self.sheet_conn_hook["fn"](ws)  # v6.56
        asyncio.get_running_loop().create_task(_run())  # v6.56

    def activate(self, ws):
        self.page.state["ws"] = ws
        try:  # v3.24: Blatt merken, beim Neustart wird es wieder gewaehlt
            self.page.ctrl.setConfigData("LastSheet", str(ws.Name))  # v3.24
        except Exception:                      # noqa: BLE001  # v3.24
            logger.debug("LastSheet nicht gemerkt", exc_info=True)  # v3.24
        try:
            ws.Activate()           # setzt ActiveSheet wie das Tk-Ereignis NotebookTabChanged
        except Exception:           # noqa: BLE001
            logger.exception("Activate fehlgeschlagen")
        if self.page.sheet_tabs.tab_bar.value != ws.Name:  # v6.71
            if ws.Name not in self.page.sheet_tabs.tab_names:  # v6.71
                self.page.sheet_tabs.rebuild_sheet_tabs()  # v6.71
            else:
                self.page.sheet_tabs.tabs_guard["on"] = True  # v6.71
                try:
                    self.page.sheet_tabs.tab_bar.set_value(ws.Name)  # v6.71
                finally:
                    self.page.sheet_tabs.tabs_guard["on"] = False  # v6.71
        self.show(ws)
        if self.find_hooks["marks"] is not None:  # v3.28: Treffer der Suche auf dem neuen Blatt markieren
            self.find_hooks["marks"]()  # v3.28
        if self.sheet_conn_hook["fn"] is not None:  # v4.90 (Issue 59): Verbindung an den Anschluss des neuen Blatts anpassen
            try:  # v4.90
                self._start_sheet_conn(ws)  # v6.56
            except RuntimeError:                           # noqa: BLE001  # v4.90: ausserhalb der Ereignisschleife
                pass  # v4.90
