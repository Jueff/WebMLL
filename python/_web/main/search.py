# Datei-Version: 1.01 (2026-12-25) - search.py
# ----------------------------------------------------------------------------------------------
# Name:           search.py
# Path:           _web/main/search.py
# Version:        1.01
# Last Update:    2026-12-25
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.69, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Suche: Suchfeld ueber der Tabelle (Strg+F), Treffer markieren und anspringen.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import json
import logging

from nicegui import ui

from headless import headless_search as HS  # v3.28
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class Search:
    """Suche der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.find_state = {"matches": [], "idx": None}  # v3.28: Treffer (Blattname, Zeile, Spalte), Nummer des aktuellen Treffers

    def find_marks(self):  # v3.28
        """Treffer des gezeigten Blatts gelb, den aktuellen orange hinterlegen (window.mllFind: {"Zeile:Feld": 1 oder 2})"""  # v3.28
        ws_ = self.page.state["ws"]  # v3.28
        marks = {}  # v3.28
        if ws_ is not None:  # v3.28
            for k, (name, r, c) in enumerate(self.find_state["matches"]):  # v3.28
                if name == str(ws_.Name):  # v3.28
                    marks[f"{r}:c{c}"] = 2 if k == self.find_state["idx"] else 1  # v3.28
        try:  # v3.28
            ui.run_javascript("window.mllFind = " + json.dumps(marks) + ";")  # v3.28
            self.page.grid.run_grid_method("refreshCells", {"force": True})  # v3.28
        except Exception:                                  # noqa: BLE001  # v3.28
            logger.debug("Treffer der Suche nicht markiert", exc_info=True)  # v3.28

    def find_label(self):  # v3.28
        n, k = len(self.find_state["matches"]), self.find_state["idx"]  # v3.28
        if not str(self.page.find_input.value or "").strip():  # v3.28
            self.page.find_count.set_text("")  # v3.28
        elif n == 0:  # v3.28
            self.page.find_count.set_text(tr("Kein Treffer"))  # v3.28
        else:  # v3.28
            self.page.find_count.set_text(f"{(k or 0) + 1} / {n}{'+' if n >= HS.MAX_MATCHES else ''}")  # v3.28

    def find_goto(self, idx):  # v3.28
        """Zum Treffer Nummer idx springen: ggf. das Blatt wechseln, die Zeile in den sichtbaren Bereich bringen und die Zelle markieren"""  # v3.28
        self.find_state["idx"] = idx  # v3.28
        if idx is None:  # v3.28
            self.find_marks()  # v3.28
            self.find_label()  # v3.28
            return  # v3.28
        name, r, c = self.find_state["matches"][idx]  # v3.28
        target = self.page.state["sheets"].get(name)  # v3.28
        switched = False  # v3.33
        if target is not None and (self.page.state["ws"] is None or str(self.page.state["ws"].Name) != name):  # v3.34: die Wiederherstellung der alten Bildlaufposition des Blatts abbrechen, sie stellte die Tabelle auf die alte Stelle zurueck
            ui.run_javascript("window.mllSkipRestore = true; setTimeout(function () { window.mllSkipRestore = false; }, 3000);")  # v3.34
        if target is not None and (self.page.state["ws"] is None or str(self.page.state["ws"].Name) != name):  # v3.28
            self.page.table.activate(target)  # v3.28  # v1.01
            switched = True  # v3.33
        self.find_marks()  # v3.28
        if target is not None:  # v3.28
            self.page.table.focus_cell(target.tksheet, r, c)  # v3.28  # v1.01
            if switched:  # v3.33: nach einem Blattwechsel baut der Browser die Zeilen erst spaeter auf und stellt die Bildlaufposition wieder her; das Scrollen zum Treffer deshalb wiederholen
                for delay in (0.3, 0.8):  # v3.33
                    self.page.loop.call_later(delay, lambda sh=target.tksheet, rr=r, cc=c, nm=name: self.page.table.focus_cell(sh, rr, cc) if self.find_state["idx"] is not None and self.find_state["matches"][self.find_state["idx"]][:1] == (nm,) else None)  # v3.33  # v1.01
        self.find_label()  # v3.28

    def find_recompute(self, jump=True):  # v3.28
        """Alle Treffer neu suchen (aktuelles Blatt oder alle Datenblaetter) und zum ersten Treffer ab der gewaehlten Zelle springen"""  # v3.28
        import proggen.M02_Public as M02
        import proggen.M28_Diverse as M28
        ws_ = self.page.state["ws"]  # v3.28
        query = str(self.page.find_input.value or "")  # v3.28
        if ws_ is None or not query.strip():  # v3.28
            self.find_state["matches"], self.find_state["idx"] = [], None  # v3.28
        elif self.page.find_all.value:  # v3.28
            self.find_state["matches"] = HS.find_in_sheets(list(self.page.wb.sheets), query, bool(self.page.find_word.value), is_data_sheet=M28.Is_Data_Sheet, first_row=M02.FirstDat_Row - 1)  # v3.28 / v3.29: ohne Kopfzeilen
        else:  # v3.28
            self.find_state["matches"] = [(str(ws_.Name), r, c) for r, c in HS.find_in_sheet(ws_.tksheet, query, bool(self.page.find_word.value), first_row=M02.FirstDat_Row - 1)]  # v3.28 / v3.29: ohne Kopfzeilen
        matches = self.find_state["matches"]  # v3.28
        idx = None  # v3.28
        if matches and jump:  # v3.28
            start = (str(ws_.Name), 0, 0)  # v3.28
            try:  # v3.28
                cur = ws_.tksheet.get_currently_selected()  # v3.28
                if cur is not None and cur.row is not None and cur.column is not None:  # v3.28
                    start = (str(ws_.Name), ws_.tksheet.displayed_row_to_data(cur.row), ws_.tksheet.displayed_column_to_data(cur.column))  # v3.28
            except Exception:                              # noqa: BLE001  # v3.28
                pass  # v3.28
            idx = HS.first_index_from(matches, start, [str(w.Name) for w in self.page.wb.sheets])  # v3.28
        self.find_goto(idx)  # v3.28
        try:  # v3.28: der Cursor bleibt im Suchfeld, damit man weitertippen kann
            ui.run_javascript("var i = document.querySelector('.mll-find-input input'); if (i) { i.focus(); }")  # v3.28
        except Exception:                                  # noqa: BLE001  # v3.28
            pass  # v3.28

    def find_step(self, step):  # v3.28
        """step = 1 naechster, -1 voriger Treffer, 0 Suche beenden (Markierung entfernen)"""  # v3.28
        if step == 0:  # v3.28
            self.find_state["matches"], self.find_state["idx"] = [], None  # v3.28
            self.find_marks()  # v3.28
            self.page.find_count.set_text("")  # v3.28
            return  # v3.28
        if not self.find_state["matches"]:  # v3.28
            self.find_recompute()  # v3.28
            return  # v3.28
        self.find_goto(HS.next_index(self.find_state["matches"], self.find_state["idx"], step))  # v3.28

    def on_find_event(self, e):  # v3.28: Eingabetaste (naechster), Umschalt+Eingabetaste (voriger), Esc (beenden) im Suchfeld
        try:  # v3.28
            self.find_step(int((e.args or {}).get("step", 1)))  # v3.28
        except Exception:                                  # noqa: BLE001  # v3.28
            logger.exception("Suche")  # v3.28
