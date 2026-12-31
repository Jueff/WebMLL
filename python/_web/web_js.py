# Datei-Version: 1.04 (2026-12-31) - web_js.py
# ----------------------------------------------------------------------------------------------
# Name:           web_js.py
# Path:           _web/web_js.py
# Version:        1.04
# Last Update:    2026-12-31
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-31  Als App installieren (app_install.js). Zeilen mit '# v1.04'
#   1.03  2026-12-30  Issue 560: Spaltenbreiten folgen der Fenstergröße (column_fit.js). Zeilen mit '# v1.03'
#   1.02  2026-12-30  Abschlussseite close_page.js. Zeilen mit '# v1.02'
#   1.01  2026-12-30  Service Worker app_offline.js für die installierte Browser-App. Zeilen mit '# v1.01'
#   1.00  2026-12-24  Neu (Version 6.67, Issue 234): JavaScript und CSS der Hauptseite aus webmobaledlib.py, Texte in _web/mll_js/
# ----------------------------------------------------------------------------------------------
"""JavaScript und CSS der Hauptseite. Jeder Text steht in einer eigenen Datei in _web/mll_js/ (mit Kopf und Versionsnummer).

Der Kopf einer Datei endet mit der ersten Leerzeile und geht nicht an den Browser. webmobaledlib.py uebernimmt die Namen von hier."""
import os

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mll_js")


def load(name: str) -> str:
    """Text einer Datei aus _web/mll_js/ ohne ihren Kopf (alles bis zur ersten Leerzeile)"""
    with open(os.path.join(FOLDER, name), "r", encoding="utf-8") as fh:
        return fh.read().split("\n\n", 1)[1]


# Skripte und CSS der Seite
JS_FIND = "\n" + load("find.js")                                          # Strg+F, Enter und Esc im Suchfeld
JS_MENU_FIT = "\n" + load("menu_fit.js")                                  # Menues im sichtbaren Bereich halten
JS_HOTKEYS = "\n" + load("hotkeys.js")                                    # Tastenkuerzel der ganzen Seite
JS_INCR_SAVE = "\n" + load("incr_save.js")                                # Tastenkombination fuer das inkrementelle Speichern
JS_COPY_HELPER = "\n" + load("copy_helper.js")                            # Kopieren, Einfuegen, Fokus und Pfeiltasten der Tabelle
JS_ROW_DRAG = "\n" + load("row_drag.js")                                  # mehrere Zeilen mit der Maus auf der Zeilennummer markieren
CSS_GRID = "\n" + load("grid.css")                                        # Aussehen der Hauptseite und der Tabelle
SCROLL_JS = "<script>\n" + load("scroll.js") + "</script>"                # Bildlaufposition der Tabelle, Fehler im Browser melden
JS_COLUMN_FIT = "<script>\n" + load("column_fit.js") + "</script>"      # Spaltenbreiten an die Fensterbreite anpassen  # v1.03
CLIP_JS = "<script>\n" + load("clipboard.js") + "</script>"               # Zwischenablage
DROP_JS = "<script>\n" + load("drop.js") + "</script>"                    # MLL_PGF-Datei auf die Tabelle ziehen
JS_DBLCLICK = "\n<script>\n" + load("dblclick.js") + "</script>\n"        # Doppelklick auf Name, Beleuchtung, Typ und Symbol
JS_SPACE_KEY = "\n<script>\n" + load("space_key.js") + "</script>\n"      # Leertaste schaltet die Haken
JS_APP_OFFLINE = load("app_offline.js")                                  # Service Worker der installierten App (web_app_offline.py)  # v1.01
JS_APP_INSTALL = "<script>\n" + load("app_install.js") + "</script>"      # Als App installieren (web_app_install.py)  # v1.04
JS_CLOSE_PAGE = "<script>\n" + load("close_page.js") + "</script>"        # Abschlussseite "Programm beendet"  # v1.02
JS_DIALOG_KEYS = "\n<script>\n" + load("dialog_keys.js") + "</script>\n"  # Tasten in Dialogen (Enter, Esc, Pfeile, Buchstaben)

# Funktionen fuer AG Grid und das Kontextmenue (ein JavaScript-Ausdruck, deshalb ohne Zeilenumbruch am Rand)
JS_CELL_STYLE = load("cell_style.js").strip()                             # Hintergrund- und Schriftfarbe der Zellen (Feld _st), Treffer der Suche
JS_CELL_CONTEXT = load("cell_context.js").strip()                         # Rechtsklick auf eine Zelle
EDIT_CELL_JS = load("edit_cell.js").strip()                               # Kontextmenue "Zelle bearbeiten"
JS_CELL_KEYDOWN = load("cell_keydown.js").strip()                         # Tastenkuerzel in der Tabelle
_CELL_RENDERER = load("cell_renderer.js").strip()
JS_EDITABLE = "params => !(params.data && params.data._ro)"
# Kopfzeilen-Tooltips (Text hinter dem "§" der Ueberschrift) aus den Zeilendaten
JS_TOOLTIP = ("params => (params.data && params.data._tt && params.data._tt[params.colDef.field]) "
              "? params.data._tt[params.colDef.field] : null")
JS_ROW_HEIGHT = ("params => Math.round((params.node.rowPinned ? "  # v3.71: eine Zeile je Datenzeile (kein Zeilenumbruch mehr)
                 "(params.data && params.data._r === 0 ? 18 : 46) : 22) * (window.mllGridScale || 1))")  # v3.71


def cell_renderer_js(bridge_id: int) -> str:
    """Darstellung der Zellen: Symbol, Text und Testtasten; bridge_id: Element, das das Ereignis mll_tb annimmt"""
    return _CELL_RENDERER.replace("BRIDGE_ID", str(bridge_id))


# Schriftgroessen: Faktor = eingestellte Punktgroesse / Standardgroesse (Standard = bisheriges Aussehen)
FONT_DEFAULTS = {"FontTitle": 12.0, "FontLabel": 8.0, "FontSpinbox": 8.0, "FontNormal": 11.0, "FontSmall": 8.0}


def font_scales(ctrl) -> dict:
    """Faktoren fuer Titel, Beschriftung, Eingabefelder, Tabelle und kleine Tabellenschrift (Programm Einstellungen);
    Standardwerte ergeben 1.0, dann sieht alles aus wie bisher."""
    def factor(key):
        try:
            v = float(ctrl.getConfigData(key))
        except (TypeError, ValueError):
            v = FONT_DEFAULTS[key]
        return min(max(v, 4.0), 40.0) / FONT_DEFAULTS[key]
    name = "".join(ch for ch in str(ctrl.getConfigData("FontName") or "Arial") if ch not in "\\\"';{}<>")
    return {"title": factor("FontTitle"), "label": factor("FontLabel"), "input": factor("FontSpinbox"),
            "grid": factor("FontNormal"), "small": factor("FontSmall"), "name": name or "Arial"}


def font_css(ctrl) -> str:
    s = font_scales(ctrl)
    return (":root{--mll-title-scale:%.3f;--mll-label-scale:%.3f;--mll-input-scale:%.3f;--mll-grid-scale:%.3f;"
            "--mll-small-scale:%.3f;--mll-grid-font:'%s';}" % (s["title"], s["label"], s["input"], s["grid"], s["small"], s["name"]))


def theme_js(value, contrast=False, grid_dark=False):  # v4.44: JavaScript, das die Darstellung im Browser umschaltet (nach dem Speichern der Einstellungen)  # v4.47: contrast  # v4.48: grid_dark
    return ("if (window.Quasar && Quasar.Dark) { Quasar.Dark.set(%s); } document.documentElement.classList.toggle('mll-contrast', %s); document.documentElement.classList.toggle('mll-grid-dark', %s);"  # v4.48
            % ("true" if value is True else ("'auto'" if value is None else "false"), "true" if contrast else "false", "true" if grid_dark else "false"))  # v4.48
