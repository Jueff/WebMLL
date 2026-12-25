# Datei-Version: 1.01 (2026-12-25) - printing.py
# ----------------------------------------------------------------------------------------------
# Name:           printing.py
# Path:           _web/main/printing.py
# Version:        1.01
# Last Update:    2026-12-25
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.69, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Drucken: Spalten und Zeilen waehlen, Druckansicht der Tabelle (Seite /mll-print in webmobaledlib.py).

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import logging

from nicegui import ui

from _web import web_dialogs
from headless.headless_gridmodel import build_grid, col_letter
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

PRINT_JOBS: dict = {}  # v4.62: Druckansichten (Kennung -> Funktion(Spaltenliste, mit_farben) -> HTML)


class Printing:
    """Drucken der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page

    def print_grid(self, ws):  # v4.62
        """Spalten und Zeilen der Tabelle wie im Raster (ohne Symbole): (Spaltenliste [(Index, Titel)], Kopfzeile, Zeilen)"""  # v4.62
        import proggen.M09_Language as M09
        type_col_ = self.page.columns.typ_column(ws)  # v4.62  # v1.01
        column_defs, rows, pinned, _ = build_grid(ws.tksheet, {}, max_col=self.page.columns.last_column(ws),  # v4.62  # v1.01
                                                  display_cols=({type_col_: M09.Token_Display} if M09.CANONICAL_TOKENS and type_col_ is not None else None),  # v4.62
                                                  display_cells=M09.Get_Display_Cells(ws))  # v4.62
        head = next((p for p in pinned if p.get("_r") == 1), None)  # v4.62: Zeile 2 enthaelt die Ueberschriften
        cols = []  # v4.62
        for d in column_defs:  # v4.62
            if d.get("hide") or not d.get("field"):  # v4.62
                continue  # v4.62
            c = int(d["field"][1:])  # v4.62
            title = str((head or {}).get(d["field"], "") or "").replace("\n", " ").strip() or d.get("headerName", "")  # v4.62
            cols.append((c, title, bool(head and str(head.get(d["field"], "")).strip())))  # v4.62
        return cols, rows  # v4.62

    def print_html(self, ws, wanted, with_color, with_rn, row_numbers=None):  # v4.62  # v4.64: row_numbers: Zeilennummern wie in der Tabelle oder None (alle)
        import html as _html  # v4.62
        import datetime  # v4.62
        cols, rows = self.print_grid(ws)  # v4.62
        pick = [(c, t) for c, t, _ in cols if c in set(wanted)]  # v4.62
        ec_ = self.page.columns.enable_column(ws)  # v4.62  # v1.01
        out = ["<!doctype html><html><head><meta charset='utf-8'><title>%s</title><style>" % _html.escape(str(ws.Name)),  # v4.62
               "@page{size:A4 landscape;margin:10mm}body{font:9pt Arial,sans-serif;margin:8px}",  # v4.62
               "table{border-collapse:collapse;width:100%}th,td{border:1px solid #999;padding:2px 4px;vertical-align:top;white-space:pre-wrap;word-break:break-word}",  # v4.62
               "th{background:#1A75D2;color:#fff;text-align:left}thead{display:table-header-group}tr{page-break-inside:avoid}td.n{text-align:right;background:#e9e9e9;color:#555}",  # v4.62
               "*{-webkit-print-color-adjust:exact;print-color-adjust:exact}.bar{margin-bottom:8px}@media print{.bar{display:none}}</style></head><body>",  # v4.62
               "<div class='bar'><button onclick='window.print()'>%s</button> &nbsp; %s</div>" % (_html.escape(tr("Drucken")), _html.escape(tr("Im Druckdialog des Browsers kann auch als PDF gespeichert werden. Tipp: Querformat, Hintergrundgrafiken einschalten."))),  # v4.62
               "<h3 style='margin:4px 0'>%s &nbsp; <small>%s</small></h3>" % (_html.escape(str(ws.Name)), datetime.date.today().isoformat()),  # v4.62
               "<table><thead><tr>"]  # v4.62
        if with_rn:  # v4.62
            out.append("<th>%s</th>" % _html.escape(tr("Zeile")))  # v4.62
        out += ["<th>%s</th>" % _html.escape(t) for _, t in pick]  # v4.62
        out.append("</tr></thead><tbody>")  # v4.62
        for row in rows:  # v4.62
            if row_numbers is not None and int(row["_r"]) + 1 not in row_numbers:  # v4.64
                continue  # v4.64
            out.append("<tr>")  # v4.62
            if with_rn:  # v4.62
                out.append("<td class='n'>%d</td>" % (int(row["_r"]) + 1))  # v4.62
            for c, _ in pick:  # v4.62
                v = row.get(f"c{c}", "")  # v4.62
                v = "" if v is None else str(v)  # v4.62
                if c == ec_ and v == "*":  # v4.62
                    v = "\u2713"  # v4.62
                st = row.get("_st", {}).get(f"c{c}", {}) if with_color else {}  # v4.62
                css = ";".join(f"{ {'backgroundColor': 'background', 'color': 'color', 'fontWeight': 'font-weight'}[k] }:{x}" for k, x in st.items() if k in ("backgroundColor", "color", "fontWeight"))  # v4.62
                out.append("<td%s>%s</td>" % ((" style='%s'" % _html.escape(css, quote=True)) if css else "", _html.escape(v)))  # v4.62
            out.append("</tr>")  # v4.62
        out.append("</tbody></table></body></html>")  # v4.62
        return "".join(out)  # v4.62

    async def open_print_dialog(self):  # v4.62
        """Menue Datei, Tabelle drucken ...: Spalten waehlen, dann die Druckansicht (alle Zeilen der aktuellen Tabelle) in einem neuen Tab oeffnen"""  # v4.62
        import uuid  # v4.62
        ws = self.page.state["ws"]  # v4.62
        try:  # v4.62
            cols, rows = self.print_grid(ws)  # v4.62
        except Exception as exc:                       # noqa: BLE001  # v4.62
            logger.exception("Tabelle drucken")  # v4.62
            ui.notify(tr("Die Tabelle kann nicht gedruckt werden: {fehler}", fehler=exc), type="negative")  # v4.62
            return  # v4.62
        used = {c for c, _, _ in cols if any(str(r.get(f"c{c}", "") or "").strip() for r in rows)}  # v4.62: Spalten mit Inhalt
        try:  # v4.64: markierte Zeilen (Zeilennummern wie in der Tabelle)
            selected = sorted({int(d["_r"]) + 1 for d in await self.page.grid.get_selected_rows()} & {int(r["_r"]) + 1 for r in rows})  # v4.64
        except Exception:                              # noqa: BLE001  # v4.64
            selected = []  # v4.64
        all_numbers = [int(r["_r"]) + 1 for r in rows]  # v4.64
        saved = self.page.ctrl.getConfigData("PrintSettings")  # v4.63: zuletzt gewaehlt: {"Blattname": [Spalten], "_rn": 1, "_color": 1}
        saved = saved if isinstance(saved, dict) else {}  # v4.63
        saved_cols = saved.get(str(ws.Name))  # v4.63
        token = uuid.uuid4().hex  # v4.62
        while len(PRINT_JOBS) > 20:  # v4.62
            PRINT_JOBS.pop(next(iter(PRINT_JOBS)))  # v4.62
        PRINT_JOBS[token] = lambda wanted, color, rn, numbers=None: self.print_html(ws, wanted, color, rn, numbers)  # v4.64
        checks: dict = {}  # v4.62
        opts: dict = {}  # v4.62
        link = {}  # v4.62

        def update_link(_=None):  # v4.62
            wanted = ",".join(str(c) for c, cb in checks.items() if cb.value)  # v4.62
            rows_arg = ""  # v4.64
            if opts["mode"].value == "sel":  # v4.64
                rows_arg = ",".join(str(n) for n in selected)  # v4.64
            elif opts["mode"].value == "range":  # v4.64
                lo, hi = sorted((int(opts["from"].value or 0), int(opts["to"].value or 0)))  # v4.64
                rows_arg = f"{lo}-{hi}"  # v4.64
            opts["from"].set_visibility(opts["mode"].value == "range")  # v4.64
            opts["to"].set_visibility(opts["mode"].value == "range")  # v4.64
            href = f"/mll-print/{token}?cols={wanted}&color={int(opts['color'].value)}&rn={int(opts['rn'].value)}&rows={rows_arg}"  # v4.64
            link["btn"].props('href="%s" target=_blank' % href)  # v4.62

        def set_all(value):  # v4.62
            for cb in checks.values():  # v4.62
                cb.set_value(value)  # v4.62
            update_link()  # v4.62

        with ui.dialog().props("persistent") as dlg, ui.card().classes("max-w-full gap-2").style("width: 640px; max-height: 96vh; display: flex; flex-direction: column; flex-wrap: nowrap"):  # v4.62
            ui.label(tr("Tabelle drucken")).classes("text-h6")  # v4.62
            ui.label(tr("Gedruckt werden alle Zeilen der aktuellen Tabelle. Spalten wählen:")).classes("text-caption text-grey-8")  # v4.62
            with ui.row().classes("gap-2"):  # v4.62
                ui.button(tr("Alle"), on_click=lambda: set_all(True)).props("flat dense no-caps")  # v4.62
                ui.button(tr("Keine"), on_click=lambda: set_all(False)).props("flat dense no-caps")  # v4.62
            with ui.column().classes("w-full gap-0").style("overflow-y: auto; flex: 1 1 auto; min-height: 0; flex-wrap: nowrap"):  # v4.62
                for c, title, has_head in cols:  # v4.62
                    checks[c] = ui.checkbox(f"{title} ({col_letter(c)})" if has_head else col_letter(c), value=((c in saved_cols) if isinstance(saved_cols, list) else (has_head and c in used)), on_change=update_link).props("dense")  # v4.62  # v4.63
            ui.separator()  # v4.64
            modes = {"all": tr("Alle Zeilen")}  # v4.64
            if selected:  # v4.64: nur wenn Zeilen markiert sind
                modes["sel"] = tr("Markierte Zeilen ({anzahl})", anzahl=len(selected))  # v4.64
            modes["range"] = tr("Zeilenbereich")  # v4.64
            opts["mode"] = ui.radio(modes, value=("sel" if len(selected) > 1 else "all"), on_change=update_link).props("inline dense")  # v4.64
            with ui.row().classes("items-center gap-2"):  # v4.64: Zeilennummern wie in der Tabelle
                opts["from"] = ui.number(tr("von Zeile"), value=(all_numbers[0] if all_numbers else 1), min=1, format="%d", on_change=update_link).props("dense outlined").classes("w-32")  # v4.64
                opts["to"] = ui.number(tr("bis Zeile"), value=(all_numbers[-1] if all_numbers else 1), min=1, format="%d", on_change=update_link).props("dense outlined").classes("w-32")  # v4.64
            opts["rn"] = ui.checkbox(tr("Zeilennummer"), value=bool(saved.get("_rn", 1)), on_change=update_link).props("dense")  # v4.62
            opts["color"] = ui.checkbox(tr("Mit Farben"), value=bool(saved.get("_color", 1)), on_change=update_link).props("dense")  # v4.62
            with ui.row().classes("justify-end w-full").style("flex: 0 0 auto"):  # v4.62
                ui.button("Abbrechen (A)", on_click=lambda: dlg.submit(False)).props("flat data-key=A").classes("mll-cancel")  # v4.62
                link["btn"] = ui.button(tr("Druckansicht öffnen"), on_click=lambda: dlg.submit(True)).props("color=primary no-caps")  # v4.62
        update_link()  # v4.62
        result = await dlg  # v4.63
        if result:  # v4.63: Auswahl merken (je Tabelle)
            try:  # v4.63
                saved[str(ws.Name)] = [c for c, cb in checks.items() if cb.value]  # v4.63
                saved["_rn"], saved["_color"] = int(opts["rn"].value), int(opts["color"].value)  # v4.63
                self.page.ctrl.setConfigData("PrintSettings", saved)  # v4.63
                self.page.ctrl.SaveConfigData()  # v4.63
            except Exception:                          # noqa: BLE001  # v4.63
                logger.debug("Druckauswahl nicht gesichert", exc_info=True)  # v4.63
        web_dialogs.safe_delete(dlg)  # v4.62
