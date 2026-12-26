# Datei-Version: 1.01 (2026-12-25) - sheet_tabs.py
# ----------------------------------------------------------------------------------------------
# Name:           sheet_tabs.py
# Path:           _web/main/sheet_tabs.py
# Version:        1.01
# Last Update:    2026-12-25
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.71, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Blattreiter: Reiter der Blaetter am unteren Tabellenrand, ihr Kontextmenue (umbenennen, duplizieren, Farbe, verschieben,
verstecken, einblenden, Spaltenbreiten kopieren) und das Verschieben mit Alt + Maustaste.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import logging

from nicegui import ui

from _web import web_sheet_tabs as WT             # Reiterfarben, Kontextmenue, Verschieben
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class SheetTabs:
    """Blattreiter der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.tabs_guard = {"on": False}
        self.tab_names: list = []                 # Namen der angezeigten Reiter
        self.tab_bar = None                       # Element mit den Reitern (build)
        self.tabs_host = None                     # bleibt beim Neuaufbau der Reiter bestehen (Dialoge)  # v6.25
        self.tab_callbacks = {"rename": self.tab_rename, "duplicate": self.tab_duplicate, "step": self.tab_step, "color": self.tab_set_color, "color_custom": self.tab_custom_color,  # v2.63
                              "hide": self.tab_hide, "show_hidden": self.tab_show_hidden, "hidden_count": lambda: len(self.hidden_sheet_names()), "can_hide": self.tab_can_hide,  # v3.90
                              "can_hide_tab": self.tab_can_hide, "copy_widths": self.tab_copy_widths}  # v4.08  # v6.25

    def build(self):
        """Reiter an der aktuellen Stelle der Seite anlegen"""
        self.tab_bar = ui.tabs(on_change=self.on_sheet_tab).props("dense align=left no-caps active-color=primary "
                                                                  "indicator-color=transparent").classes("w-full sheet-tabs")
        self.tabs_host = self.tab_bar.parent_slot.parent  # v6.25
        ui.add_body_html("<script>" + WT.load_js() + "</script>")        # Ziehen der Reiter mit Alt + Maustaste  # v2.63
        ui.on("mll_tab_move", self.on_tab_move)  # v2.63
        self.rebuild_sheet_tabs()

    def sheet_allowed(self, ws_):  # v6.25: Blatt darf als Reiter erscheinen (Systemblaetter wie Config, Languages, Named_Ranges nur mit "versteckte Tabellen anzeigen"); user_hidden bleibt unberuecksichtigt
        import proggen.M02_Public as M02
        show_hidden = str(self.page.ctrl.getConfigData("ShowHiddentables")).lower() in ("1", "true")   # "versteckte Tabellen anzeigen"  # v6.25
        if show_hidden:  # v6.25
            return True  # v6.25
        try:  # v6.25
            vis = ws_.Visible                 # False bei Blaettern, die das Programm ausblendet (Lib_Macros usw.)  # v6.25
        except Exception:                    # noqa: BLE001  # v6.25
            vis = True  # v6.25
        return vis is not False and ws_.Name != M02.ConfigSheet  # v6.25: die Seite Config ist versteckt (die Werte stehen in den Programm Einstellungen)

    def sheet_shown(self, ws_):  # v6.25: Blatt steht regulaer als Reiter da (erlaubt und nicht vom Anwender versteckt)
        return self.sheet_allowed(ws_) and not getattr(ws_, "user_hidden", False)  # v6.25

    def visible_sheet_names(self):
        names = []
        for ws_ in self.page.wb.sheets:
            if self.sheet_shown(ws_):  # v6.25: gleiche Regel wie Verstecken und Einblenden
                names.append(ws_.Name)
        cur = self.page.state["ws"].Name
        if cur not in names:
            names.append(cur)                    # das aktive Blatt ist immer sichtbar
        return names

    def on_sheet_tab(self, e):
        if self.tabs_guard["on"] or e.value is None:
            return
        target = self.page.state["sheets"].get(e.value)
        if target is not None and target is not self.page.state["ws"]:
            self.page.table.activate(target)  # v1.01

    def sheet_original_names(self):  # v2.63
        """Namen der Blaetter des Programms (DCC, Selectrix, CAN, LNet und die Systemblaetter): sie lassen sich nicht umbenennen"""  # v2.63
        return set(getattr(self.page.wb, "sheetdict", {}) or {})  # v2.63

    def is_data_sheet(self, ws_):  # v2.63
        import proggen.M28_Diverse as M28
        try:  # v2.63
            return bool(M28.Is_Data_Sheet(ws_))          # der Typ steht im Blatt selbst (erste Zeile)  # v2.63
        except Exception:                                # noqa: BLE001  # v2.63
            return False  # v2.63

    def rebuild_sheet_tabs(self):
        """Reiter neu aufbauen (Blattliste geaendert) bzw. den aktiven Reiter nachfuehren."""
        import proggen.M02_Public as M02
        if getattr(self.page.state["ws"], "user_hidden", False) and not self.tabs_guard.get("fixing"):  # v4.07: das aktive Blatt ist versteckt (z.B. nach dem Laden einer Arbeitsmappe: Startblatt DCC): erstes sichtbares Blatt waehlen
            first_visible = [w_ for w_ in self.page.wb.sheets if not getattr(w_, "user_hidden", False) and getattr(w_, "Visible", True) is not False  # v4.07
                             and w_.Name != M02.ConfigSheet]  # v4.07
            if first_visible:  # v4.07
                self.tabs_guard["fixing"] = True  # v4.07
                try:  # v4.07
                    if self.tabs_guard.get("page_ready"):  # v6.28: im Betrieb wie bisher (Tabelle neu zeichnen, LastSheet, Anschluss des Blatts)
                        self.page.table.activate(first_visible[0])  # v6.28  # v1.01
                    else:  # v6.28 (PR 157, Issue 156): beim Aufbau der Seite ist activate() noch nicht definiert (NameError, HTTP 500): nur das Blatt merken und aktivieren, die Reiter baut rebuild_sheet_tabs danach
                        self.page.state["ws"] = first_visible[0]  # v6.28
                        try:  # v6.28
                            first_visible[0].Activate()  # v6.28
                        except Exception:  # noqa: BLE001  v6.28
                            logger.exception("Activate fehlgeschlagen")  # v6.28
                finally:  # v4.07
                    self.tabs_guard["fixing"] = False  # v4.07
        self.tabs_guard["on"] = True
        try:
            self.page.table.load_sheet_dict()  # v2.63  # v1.01
            self.tab_bar.clear()
            self.tab_names[:] = self.visible_sheet_names()
            originals = self.sheet_original_names()  # v2.63
            with self.tab_bar:
                for i, name in enumerate(self.tab_names):  # v2.63
                    ws_ = self.page.state["sheets"].get(name)  # v2.63
                    WT.build_tab(ui, name, getattr(ws_, "tab_color", ""), WT.can_rename(name, originals), ws_ is not None and self.is_data_sheet(ws_),  # v2.63
                                 i > 0, i < len(self.tab_names) - 1, self.tab_callbacks)  # v2.63
            self.tab_bar.set_value(self.page.state["ws"].Name)
        finally:
            self.tabs_guard["on"] = False

    def tab_apply_order(self, new_order):  # v2.63
        self.page.wb.reorder_sheets(new_order)  # v2.63
        self.rebuild_sheet_tabs()  # v2.63

    def tab_step(self, name, step):  # v2.63
        """Reiter um einen sichtbaren Reiter nach links (-1) oder rechts (+1) verschieben (Kontextmenue, auch ohne Alt-Taste)"""  # v2.63
        plan = WT.plan_step([w.Name for w in self.page.wb.sheets], self.tab_names, name, step)  # v2.63
        if plan:  # v2.63
            self.tab_apply_order(plan)  # v2.63

    def on_tab_move(self, e):  # v2.63
        """Ereignis mll_tab_move aus mll_tabs.js: Reiter name wurde mit Alt + Maustaste vor den Reiter before gezogen (None = ans Ende)"""  # v2.63
        args = e.args if isinstance(getattr(e, "args", None), dict) else {}  # v2.63
        name, before = args.get("name"), args.get("before")  # v2.63
        if not isinstance(name, str) or not (before is None or isinstance(before, str)):  # v2.63
            return  # v2.63
        plan = WT.plan_move([w.Name for w in self.page.wb.sheets], self.tab_names, name, before)  # v2.63
        if plan:  # v2.63
            self.tab_apply_order(plan)  # v2.63

    def tab_set_color(self, name, color):  # v2.63
        ws_ = self.page.state["sheets"].get(name)  # v2.63
        if ws_ is None:  # v2.63
            return  # v2.63
        ws_.set_tab_color(color)  # v2.63
        self.rebuild_sheet_tabs()  # v2.63

    async def tab_custom_color(self, name):  # v2.63
        ws_ = self.page.state["sheets"].get(name)  # v2.63
        if ws_ is None:  # v2.63
            return  # v2.63
        value = await WT.ask_color(ui, tr("Reiterfarbe"), getattr(ws_, "tab_color", ""))  # v2.63
        if value:  # v2.63
            self.tab_set_color(name, value)  # v2.63

    async def tab_rename(self, name):  # v2.63
        ws_ = self.page.state["sheets"].get(name)  # v2.63
        if ws_ is None:  # v2.63
            return  # v2.63
        originals = self.sheet_original_names()  # v2.63
        if not WT.can_rename(name, originals):  # v2.63
            ui.notify(tr("Nur eigene Blätter (Kopien) lassen sich umbenennen."), type="warning")  # v2.63
            return  # v2.63
        names = [w.Name for w in self.page.wb.sheets]  # v2.63
        new = await WT.ask_name(ui, tr("Blatt umbenennen"), tr("Neuer Name des Blattes"), name, lambda v: WT.validate_sheet_name(v, names, current=name, reserved=originals))  # v2.63
        if not new or new == name:  # v2.63
            return  # v2.63
        try:  # v2.63
            ws_.rename_sheet(new)  # v2.63
        except Exception as ex:                          # noqa: BLE001  # v2.63
            logger.exception("Blatt nicht umbenannt")  # v2.63
            ui.notify(tr("Das Blatt konnte nicht umbenannt werden: {ex}", ex=ex), type="negative")  # v2.63
            return  # v2.63
        for key in ("pos", "view"):                      # Verzeichnisse der Grafik, die nach dem Namen des Blatts geordnet sind  # v2.63
            table = self.page.graphics.graph_state.get(key)  # v2.63
            if isinstance(table, dict) and name in table:  # v2.63
                table[new] = table.pop(name)  # v2.63
        self.rebuild_sheet_tabs()  # v2.63

    def duplicate_sheet(self, src, new_name):  # v2.63
        src.Copy(new_name, copydata=True)                # wie im Tk-Menue (XLA_Application.copy_tab); legt die Kopie am Ende an und macht sie zum aktiven Blatt  # v2.63
        dst = self.page.wb.Sheets(new_name)  # v2.63
        if getattr(src, "shapelist", None):              # Symbole und Testtasten gehoeren zur Zeile: Copy kopiert nur die Zellen  # v2.63
            import copy as _copy  # v2.63
            dst.setData(_copy.deepcopy(src.getData()), copyshapes=True)  # v2.63
        if getattr(src, "esp32_wlan", None):  # v3.40: gleiche WLAN-Einstellungen wie das Original
            dst.esp32_wlan = dict(src.esp32_wlan)
        if getattr(src, "esp32_options", None):  # v3.94
            dst.esp32_options = {k: v for k, v in src.esp32_options.items() if k != "lnet_license"}  # v3.94  # v5.51: die Bestaetigung der LNet-Lizenz gilt nur fuer das eigene Blatt
        dst.set_tab_color(getattr(src, "tab_color", ""))  # wie in Excel: die Kopie hat dieselbe Reiterfarbe  # v2.63
        return dst  # v2.63

    async def tab_duplicate(self, name):  # v2.63
        ws_ = self.page.state["sheets"].get(name)  # v2.63
        if ws_ is None:  # v2.63
            return  # v2.63
        if not self.is_data_sheet(ws_):  # v2.63
            ui.notify(tr("Nur Datenblätter lassen sich duplizieren."), type="warning")  # v2.63
            return  # v2.63
        names = [w.Name for w in self.page.wb.sheets]  # v2.63
        originals = self.sheet_original_names()  # v2.63
        new = await WT.ask_name(ui, tr("Blatt duplizieren"), tr("Name der Kopie"), WT.unique_name(name, names), lambda v: WT.validate_sheet_name(v, names, reserved=originals))  # v2.63
        if not new:  # v2.63
            return  # v2.63
        try:  # v2.63
            new_ws = self.duplicate_sheet(ws_, new)  # v2.63
        except Exception as ex:                          # noqa: BLE001  # v2.63
            logger.exception("Blatt nicht dupliziert")  # v2.63
            ui.notify(tr("Das Blatt konnte nicht dupliziert werden: {ex}", ex=ex), type="negative")  # v2.63
            return  # v2.63
        self.rebuild_sheet_tabs()  # v2.63
        self.page.table.activate(new_ws)  # v2.63  # v1.01

    def hidden_sheet_names(self):  # v3.90
        return [w.Name for w in self.page.wb.sheets if getattr(w, "user_hidden", False) and self.sheet_allowed(w)]  # v6.25: versteckte Systemblaetter (Config, Languages ...) nicht anbieten

    def shown_sheet_names(self):  # v6.25: regulaere Reiter (ohne das aktive Blatt, das nur wegen der Auswahl dasteht)
        return [w.Name for w in self.page.wb.sheets if self.sheet_shown(w)]  # v6.25

    def tab_can_hide(self, name=None):  # v6.25: mindestens ein anderer regulaerer Reiter bleibt sichtbar (Systemblaetter zaehlen nicht mit)
        return WT.can_hide(self.shown_sheet_names(), name)  # v6.25

    def tab_hide(self, name):  # v3.90: Tabelle verstecken (Kontextmenue am Reiter); ist es die aktive, wird die naechste sichtbare gewaehlt
        ws_ = self.page.state["sheets"].get(name)  # v3.90
        if ws_ is None or not self.tab_can_hide(name):  # v6.25
            return  # v3.90
        order = self.shown_sheet_names()  # v6.25: Nachfolger nur unter den regulaeren Reitern suchen (sonst erschien Config oder Languages)
        if self.sheet_allowed(ws_):  # v6.25: ein Systemblatt, das nur als aktives Blatt dasteht, wird nicht versteckt, nur verlassen
            ws_.user_hidden = True  # v3.90
            ws_.sheet_was_modified(None)  # v3.90
        if self.page.state["ws"] is ws_:  # v3.90
            target = self.page.state["sheets"].get(WT.next_after_hide(order, name) or "")  # v6.25
            if target is not None:  # v3.90
                self.page.table.activate(target)  # v3.90  # v1.01
        self.rebuild_sheet_tabs()  # v3.90

    def tab_show_hidden(self):  # v3.90
        names = self.hidden_sheet_names()  # v3.90
        if not names:  # v3.90
            ui.notify(tr("Es gibt keine versteckten Tabellen."), type="info")  # v3.90
            return  # v3.90

        def do_show(selected):  # v3.90
            first = None  # v6.25
            for n in selected:  # v3.90
                w = self.page.state["sheets"].get(n)  # v3.90
                if w is not None:  # v3.90
                    w.user_hidden = False  # v3.90
                    w.sheet_was_modified(None)  # v3.90
                    first = first or w  # v6.25
            if first is not None and not self.sheet_shown(self.page.state["ws"]):  # v6.25: aktiv war ein Systemblatt (Config, Languages ...) oder ein verstecktes Blatt: zum ersten eingeblendeten wechseln
                self.page.table.activate(first)  # v6.25  # v1.01
            self.rebuild_sheet_tabs()  # v3.90
        with self.tabs_host:  # v6.25: Dialog ausserhalb des Reiter-Kontextmenues anlegen (das Menue wird beim Neuaufbau der Reiter geloescht)
            WT.show_hidden_dialog(ui, names, do_show)  # v6.25

    def tab_copy_widths(self, name):  # v4.08 (PR 19, moosbewohner): Spaltenbreiten auf andere Datenblaetter uebertragen
        source = self.page.state["sheets"].get(name)  # v4.08
        if source is None or not self.is_data_sheet(source):  # v4.08
            return  # v4.08
        names = [n for n in self.visible_sheet_names() if n != name and self.is_data_sheet(self.page.state["sheets"][n])]  # v4.08

        def apply(selected, columns):  # v4.08
            WT.copy_column_widths(source, [self.page.state["sheets"][n] for n in selected], columns)  # v4.08
            self.page.table.show(self.page.state["ws"])  # v4.08  # v1.01
        WT.show_copy_widths_dialog(ui, name, names, apply, source.tksheet.get_total_columns())  # v4.08
