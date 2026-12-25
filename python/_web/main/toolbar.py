# Datei-Version: 1.00 (2026-12-25) - toolbar.py
# ----------------------------------------------------------------------------------------------
# Name:           toolbar.py
# Path:           _web/main/toolbar.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu (Version 6.74, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Werkzeugleiste: Funktionsknoepfe anlegen, Groesse der Symbole, Knoepfe im Anfaenger Modus, Fokus zurueck in die Tabelle.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import logging
import os

from nicegui import ui

from _web import web_sim_ui
from _web import web_toolbar
from _web.web_logic import TOOLBAR_ICON_PX, icon_scale
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class Toolbar:
    """Werkzeugleiste der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.toolbar_icons = []                                 # Symbole der Funktionsknoepfe (Groesse aus PGIconSize)
        self.toolbar_labels = []                                # Beschriftungen der Funktionsknoepfe (Schriftgroesse folgt der Groesse der Symbole)  # v2.68
        self.beginner_buttons = []  # v2.96: Knoepfe, die im Anfaenger Modus fehlen (Zeilen Faerben)
        self.b_cols = None               # Knopf Alle Spalten mit Beschriftung und Tooltip (build)
        self.cols_label = None
        self.cols_tip = None

    def build(self, slot, buttons, icon_dir):
        """Funktionsknoepfe in slot anlegen. buttons: toolbar_buttons() in webmobaledlib.py; icon_dir: Ordner der grossen Symbole"""
        import proggen.M09_Language as M09
        with slot:
            for icon, text, tooltip, func in buttons:
                label = web_toolbar.translate_label(M09.Get_Language_Str, text)              # in der eingestellten Sprache (Blatt Languages, sonst Katalog der Web-Oberflaeche)  # v2.68
                is_wiki = icon == "Btn_Help.png"                          # Online Wiki: der Browser oeffnet es selbst im neuen Tab (kein Umweg ueber den Server, den Popup-Blocker sperren koennten)  # v2.54
                if is_wiki:  # v2.54
                    func = lambda: None                                          # der Server tut nichts: das Oeffnen macht der Klick im Browser (js_handler unten)  # v2.54
                b = web_toolbar.build_tool_button(ui, icon, label, M09.Get_Language_Str(tooltip), (self.page.upload.transfer_setup if icon == "Btn_Send_to_ARDUINO.png" else (self.page.upload.simulate_setup if icon == "Btn_Simulate.png" else self.page.commands.run_command(func, web_toolbar.single_line(label)))),  # v2.68, v3.58  # v6.33  # v6.70
                                                  os.path.join(self.page.here, "images_btn"), icon_dir, self.toolbar_icons, self.toolbar_labels,  # v6.33
                                                  after=self.refocus_table)     # Symbol (images_btn, ohne Text) und uebersetzter Text; eingedrueckt, solange der Befehl laeuft; danach Fokus zurueck in die Tabelle (Issue 187)  # v2.68, v6.33
                if icon == "Btn_Simulate.png":  # v3.58
                    web_sim_ui.register_button(b)  # v3.58, v6.28
                    web_sim_ui.apply_visibility()  # v3.58  # v6.74
                if icon == "Btn_Color_Row.png":  # v2.96
                    self.beginner_buttons.append(b)  # v2.96
                if is_wiki:  # v2.54
                    import json as _json  # v2.54
                    import proggen.M20_PageEvents_a_Functions as _M20  # v2.54
                    b.on("click", js_handler="() => window.open(" + _json.dumps(_M20.HELP_WIKI_URL) + ", '_blank', 'noopener')")  # v2.54
            # Datenblaetter zeigen nur die Spalten bis Q (M30.LastColumnDatSheet). Dieser Knopf blendet auch die Spalten dahinter ein
            # (zum Beispiel die LED-Zahlen der Kanaele 1 bis 9 in Zeile 1) und wieder aus.
            def toggle_all_cols():  # v1.56
                self.page.state["all_cols"] = not self.page.state["all_cols"]  # v1.56
                self.cols_label.set_text("Spalten\nbis Q" if self.page.state["all_cols"] else "Alle\nSpalten")  # v1.56
                self.cols_tip.set_text("Nur die Spalten bis Q anzeigen" if self.page.state["all_cols"] else "Auch die Spalten hinter Q anzeigen (zum Beispiel die LED-Zahlen der Kanäle 1 bis 9 in Zeile 1)")  # v1.56
                if self.page.state.get("ws") is not None:  # v1.56
                    self.page.table.show(self.page.state["ws"])                          # andere Spalten: die Tabelle wird neu aufgebaut  # v1.56
            with ui.button(on_click=toggle_all_cols).props("flat no-caps dense").classes("items-center mll-tool") as self.b_cols:  # v1.56
                self.cols_label = ui.label("Alle\nSpalten").classes("text-xs text-center mll-tool-text").style("white-space: pre-line")  # v1.56
                self.cols_tip = ui.tooltip("Auch die Spalten hinter Q anzeigen (zum Beispiel die LED-Zahlen der Kanäle 1 bis 9 in Zeile 1)")  # v1.56
            self.b_cols.set_visibility(web_toolbar.hidden_tables_on(self.page.ctrl.getConfigData("ShowHiddentables")))     # der Knopf ist nur zum Testen da: nur mit "Programmgenerator versteckte Tabellen anzeigen"  # v2.77
        self.apply_beginner_buttons()  # v2.96
        self.apply_icon_size()

    def refocus_table(self):  # v6.33
        """Nach einem Befehl der Werkzeugleiste: Tastaturfokus zurueck in die zuletzt benutzte Zelle (Issue 187: sonst wirkt die Leertaste nicht auf die Zeilen)"""  # v6.33
        ui.run_javascript("if (window.mllRefocusLater) window.mllRefocusLater();")  # v6.33

    def apply_icon_size(self):
        px = int(round(TOOLBAR_ICON_PX * icon_scale(self.page.ctrl)))
        web_toolbar.apply_size(self.toolbar_icons + self.page.view_toggle.images, self.toolbar_labels + self.page.view_toggle.labels, px)  # v6.60: gemeinsame Funktion (auch Sicherungsverteiler PRO); Symbole des Umschalters Tabelle, Grafik, Beides inbegriffen
        if self.page.sv_state.get('view') is not None:  # v6.60
            self.page.sv_state['view'].toolbar.apply()  # v6.60

    def apply_beginner_buttons(self):  # v2.96
        """Im Anfaenger Modus fehlt der Knopf Zeilen Faerben (der Reiter ProgGenerator Einstellungen, in dem man die Farben festlegt, auch)"""  # v2.96
        from _web import web_tabs  # v2.96
        show_expert = not web_tabs.is_beginner_mode(self.page.ctrl)  # v4.51: die Option Zeilen Faerben Button verstecken entfaellt (der Knopf auch)
        for element in self.beginner_buttons:  # v2.96
            element.set_visibility(show_expert)  # v2.96
