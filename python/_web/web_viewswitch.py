# Datei-Version: 1.02 (2026-12-05) - web_viewswitch.py
# ----------------------------------------------------------------------------------------------
# Name:           web_viewswitch.py
# Path:           _web/web_viewswitch.py
# Version:        1.02
# Last Update:    2026-12-05
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-05  Tooltip wurde nicht nachgefuehrt (blieb bei 'Tabelle (aktiv)'): web_i18n ersetzt ui.tooltip durch eine abgeleitete Klasse, der Tooltip von
#                     element.tooltip() ist aber die Originalklasse; _find sucht jetzt nach den Klassen aus nicegui.elements. Zeilen mit '# v1.02'
#   1.01  2026-12-05  Ein Knopf statt drei (Wunsch Harold): Klick schaltet Tabelle -> Grafik -> Beides -> von vorn; der Knopf zeigt Symbol und Text der Ansicht, die der
#                     naechste Klick einstellt; Rechtsklick (iPad: lange druecken) oeffnet ein Kontextmenue mit allen drei Ansichten (die aktuelle mit Haken); der Tooltip
#                     nennt alle Ansichten in der Reihenfolge des Durchschaltens und markiert die aktive. Keine gelbe Markierung mehr. Zeilen mit '# v1.01'
#   1.00  2026-11-12  Neu: Umschalter Tabelle, Grafik, Beides mit den neuen Symbolen (images_btn/View_table.png, View_rail.png, View_both.png) im Stil der Werkzeugleiste
# ----------------------------------------------------------------------------------------------

"""Umschalter der Ansicht des Programm Generators: Tabelle, Grafik, Beides.

Frueher ein Text-Umschalter (ui.toggle), dann (1.00) drei Knoepfe mit gelb hinterlegter Ansicht. Seit 1.01 ein Knopf im Stil der Werkzeugleiste
(web_toolbar.build_tool_button): Ein Klick schaltet zur naechsten Ansicht (Tabelle -> Grafik -> Beides -> Tabelle). Der Knopf zeigt Symbol und Text der Ansicht,
die der naechste Klick einstellt. Rechtsklick (auf dem iPad: lange druecken) oeffnet ein Kontextmenue zur direkten Wahl; die aktuelle Ansicht hat dort einen Haken.
Der Tooltip nennt alle drei Ansichten in der Reihenfolge des Durchschaltens und markiert die aktive.
Die Klasse ViewSwitch bietet dieselben Aufrufe wie bisher (value, set_value, set_visibility, images, labels); on_change wird bei jeder Aenderung aufgerufen, auch bei einer
Aenderung durch das Programm (der Aufrufer sperrt das selbst, graph_state['guard']).
Symbole (Ordner images_btn, gleiche Groesse wie die der Werkzeugleiste): View_table.png (Tabelle), View_rail.png (Grafik), View_both.png (Beides). Fehlt ein Symbol,
zeigt der Knopf nur den Text.
"""
from __future__ import annotations

import logging

from _web import web_toolbar

logger = logging.getLogger(__name__)

VIEWS = ("Tabelle", "Grafik", "Beides")                        # gespeichert wird der deutsche Name (wie web_graph.VIEWS); zugleich die Reihenfolge beim Durchschalten  # v1.01
ICONS = {"Tabelle": "View_table.png", "Grafik": "View_rail.png", "Beides": "View_both.png"}
# ON_CLASS = "mll-view-on"                                       # gelb hinterlegt (web_layout.CSS)  # v1.01 (entfallen)
TOOLTIPS = {"Tabelle": "Nur die Tabelle anzeigen",              # seit 1.01 nicht mehr angezeigt (der Tooltip kommt aus tooltip_text), bleibt fuer den Aufruf  # v1.01
            "Grafik": "Nur die Grafik anzeigen (Ketten der Makros)",
            "Beides": "Grafik und Tabelle zusammen anzeigen"}
TIP_VIEWS = "Ansichten der Reihe nach: {views} → von vorn"     # v1.01
TIP_ACTIVE = "{view} (aktiv)"                                  # v1.01
TIP_CLICK = "Klick: {view}. Rechtsklick (iPad: lange drücken): Ansicht direkt wählen"  # v1.01


def _plain(text, **values):  # v1.01
    """Ohne Uebersetzung: der deutsche Text mit eingesetzten Werten"""
    return text.format(**values) if values else text


def next_view(view):  # v1.01
    """Die Ansicht, die der naechste Klick einstellt (Tabelle -> Grafik -> Beides -> Tabelle); unbekannte Ansicht: die erste"""
    if view not in VIEWS:
        return VIEWS[0]
    return VIEWS[(VIEWS.index(view) + 1) % len(VIEWS)]


def tooltip_text(value, labels=None, tr=None):  # v1.01
    """Tooltip des Knopfs: alle Ansichten in der Reihenfolge des Durchschaltens, die aktive markiert, dazu Klick und Rechtsklick (zwei Zeilen)"""
    tr = tr or _plain
    labels = labels or {}
    names = [web_toolbar.single_line(labels.get(view, view)) for view in VIEWS]
    parts = [tr(TIP_ACTIVE, view=name) if view == value else name for view, name in zip(VIEWS, names)]
    nxt = next_view(value)
    return tr(TIP_VIEWS, views=" → ".join(parts)) + "\n" + tr(TIP_CLICK, view=names[VIEWS.index(nxt)])


def _find(container, cls):  # v1.01
    """Das erste Element der Klasse cls im Behaelter (Bild, Beschriftung, Tooltip von build_tool_button)"""
    for child in container.default_slot.children:
        if isinstance(child, cls):
            return child
    return None


class ViewSwitch:
    """Ein Knopf fuer die Ansichten Tabelle, Grafik, Beides. labels und tooltips: {Ansicht: Text} (uebersetzt); new_dir: Ordner images_btn; value: die gewaehlte Ansicht;
    on_change(Ansicht): wird bei jeder Aenderung aufgerufen; tr: Uebersetzung fuer den Tooltip (tr(text, **werte)). images und labels sammeln Bild und Beschriftung des
    Knopfs (die Groesse des Symbols folgt der Einstellung PGIconSize)."""  # v1.01

    # def __init__(self, ui, labels, tooltips, new_dir, value, on_change, isfile=None):  # v1.01 (entfallen)
    def __init__(self, ui, labels, tooltips, new_dir, value, on_change, isfile=None, tr=None):  # v1.01
        self.value = value if value in VIEWS else VIEWS[0]
        self.on_change = on_change
        # self.images, self.labels, self.buttons = [], [], {}  # v1.01 (entfallen)
        # with ui.row().classes("items-start gap-1 mll-viewswitch") as self.row:  # v1.01 (entfallen)
        #     for view in VIEWS:  # v1.01 (entfallen)
        #         self.buttons[view] = web_toolbar.build_tool_button(  # v1.01 (entfallen)
        #             ui, ICONS[view], labels.get(view, view), tooltips.get(view, ""), (lambda v=view: self.set_value(v)),  # v1.01 (entfallen)
        #             new_dir, None, self.images, self.labels, isfile)  # v1.01 (entfallen)
        # self._mark()  # v1.01 (entfallen)
        self.tr = tr or _plain  # v1.01
        self.view_labels = {view: labels.get(view, view) for view in VIEWS}  # v1.01
        self.images, self.labels, self.checks = [], [], {}  # v1.01
        self.urls = {view: web_toolbar.image_for(ICONS[view], new_dir, None, isfile)[0] for view in VIEWS}  # v1.01
        nxt = next_view(self.value)  # v1.01
        with ui.row().classes("items-start gap-1 mll-viewswitch") as self.row:  # v1.01
            self.button = web_toolbar.build_tool_button(ui, ICONS[nxt], self.view_labels[nxt], tooltip_text(self.value, self.view_labels, self.tr),  # v1.01
                                                        self.step, new_dir, None, self.images, self.labels, isfile)  # v1.01
        # self.image = _find(self.button, ui.image)  # v1.01: Bild und Beschriftung zeigen die naechste Ansicht  # v1.02 (entfallen)
        # self.label = _find(self.button, ui.label)  # v1.01  # v1.02 (entfallen)
        # self.tip = _find(self.button, ui.tooltip) or _find(self.row, ui.tooltip)  # v1.01: je nach NiceGUI-Version im Knopf oder daneben (NiceGUI 4)  # v1.02 (entfallen)
        from nicegui.elements.image import Image  # v1.02: die Originalklassen (web_i18n ersetzt ui.label und ui.tooltip durch abgeleitete Klassen)
        from nicegui.elements.label import Label  # v1.02
        from nicegui.elements.tooltip import Tooltip  # v1.02
        self.image = _find(self.button, Image)  # v1.02: Bild und Beschriftung zeigen die naechste Ansicht
        self.label = _find(self.button, Label)  # v1.02
        self.tip = _find(self.button, Tooltip) or _find(self.row, Tooltip)  # v1.02: je nach NiceGUI-Version im Knopf oder daneben (NiceGUI 4)
        if self.tip is None:  # v1.02
            logger.warning("Ansicht-Knopf: Tooltip nicht gefunden, er wird nicht nachgefuehrt")  # v1.02
        if self.tip is not None:  # v1.01
            self.tip.style("white-space: pre-line")  # v1.01: zwei Zeilen
        with self.button:  # v1.01: Rechtsklick (iPad: lange druecken) oeffnet das Kontextmenue
            with ui.context_menu().classes("mll-viewmenu"):  # v1.01
                for view in VIEWS:  # v1.01
                    with ui.menu_item(on_click=lambda v=view: self.set_value(v)):  # v1.01
                        with ui.row().classes("items-center no-wrap gap-2"):  # v1.01
                            self.checks[view] = ui.icon("check").classes("text-primary")  # v1.01
                            if self.urls[view]:  # v1.01
                                ui.image(self.urls[view]).props("ratio=%.4f" % web_toolbar.ICON_RATIO).style("width: 28px")  # v1.01
                            ui.label(web_toolbar.single_line(self.view_labels[view]))  # v1.01
        self._mark()  # v1.01

    def _mark(self):
        # """Der Knopf der gewaehlten Ansicht ist gelb hinterlegt"""  # v1.01 (entfallen)
        # for view, button in self.buttons.items():  # v1.01 (entfallen)
        #     on = view == self.value  # v1.01 (entfallen)
        #     if on:  # v1.01 (entfallen)
        #         button.classes(add=ON_CLASS)  # v1.01 (entfallen)
        #     else:  # v1.01 (entfallen)
        #         button.classes(remove=ON_CLASS)  # v1.01 (entfallen)
        #     try:  # v1.01 (entfallen)
        #         button.props("aria-pressed=%s" % ("true" if on else "false"))  # v1.01 (entfallen)
        #     except Exception:                                      # noqa: BLE001  # v1.01 (entfallen)
        #         logger.debug("aria-pressed nicht gesetzt", exc_info=True)  # v1.01 (entfallen)
        """Knopf auf die naechste Ansicht stellen (Symbol, Text, Tooltip), im Kontextmenue die aktuelle mit Haken"""  # v1.01
        nxt = next_view(self.value)  # v1.01
        try:  # v1.01
            if self.image is not None and self.urls[nxt]:  # v1.01
                self.image.set_source(self.urls[nxt])  # v1.01
            if self.label is not None:  # v1.01
                self.label.set_text(web_toolbar.clean_label(self.view_labels[nxt]))  # v1.01
            if self.tip is not None:  # v1.01
                self.tip.set_text(tooltip_text(self.value, self.view_labels, self.tr))  # v1.01
            for view, check in self.checks.items():  # v1.01
                check.style("visibility: %s" % ("visible" if view == self.value else "hidden"))  # v1.01: unsichtbar, aber mit Platz (die Texte stehen buendig)
        except Exception:                                          # noqa: BLE001  # v1.01
            logger.debug("Ansicht-Knopf nicht aktualisiert", exc_info=True)  # v1.01

    def step(self):  # v1.01
        """Klick: zur naechsten Ansicht"""
        self.set_value(next_view(self.value))

    def set_value(self, view):
        """Ansicht wechseln (Klick, Kontextmenue oder Programm); gleiche oder unbekannte Ansicht: nichts"""  # v1.01
        if view not in VIEWS or view == self.value:
            return
        self.value = view
        self._mark()
        self.on_change(view)

    def set_visibility(self, visible):
        self.row.set_visibility(bool(visible))
