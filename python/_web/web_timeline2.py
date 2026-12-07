# Datei-Version: 1.01 (2026-12-06) - web_timeline2.py
# ----------------------------------------------------------------------------------------------
# Name:           web_timeline2.py
# Path:           _web/web_timeline2.py
# Version:        1.01
# Last Update:    2026-12-06
# Author:         Harold Linke, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.01 2026-12-06 moosbewohner: Im Studio den angebundenen Timeline-Editor einbetten; eigenständige Demo bleibt erhalten.
#   1.00  2026-12-05  Neu: Reiter Timeline Editor2 (zum Testen der neuen Implementierung des Timeline Editors, Paket _web.timeline2). Seite /timeline2 und
#                     Inhalt des Reiters (iframe auf /timeline2)
# ----------------------------------------------------------------------------------------------

"""Reiter Timeline Editor2: neue Implementierung des Timeline Editors zum Testen.

Der Editor (Paket _web.timeline2, Stand v37) ist eine eigene NiceGUI-Seite unter /timeline2. Sein CSS gilt fuer die ganze Seite (body, .grid, .cell, .title,
.top, .head ...); damit es die Oberflaeche des Studios nicht verstellt, zeigt der Reiter die Seite in einem iframe. Der bestehende Timeline Editor (Reiter patt,
web_pattgen) bleibt unveraendert.
Einschraenkungen beim Test: Der Zustand des Editors liegt im Modul (zwei offene Fenster teilen sich ein Muster), jedes Laden der Seite beginnt mit dem
Vorgabe-Muster, und das Ergebnis geht nur ueber die Zwischenablage (keine Uebernahme in die Tabelle).
"""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

PAGE_URL = "/timeline2"
_registered = {"done": False}


def register(ui) -> None:
    """Seite /timeline2 anmelden (einmal, vor ui.run). Fehler beim Import des Editors erscheinen erst auf der Seite und im Protokoll."""
    if _registered["done"]:
        return
    _registered["done"] = True

    @ui.page(PAGE_URL, title="Timeline Editor2")
    def timeline2_page():
        try:
            from _web.timeline2 import pattern_timeline_editor_gui_v37 as editor
            editor.build()
        except Exception:                                   # noqa: BLE001
            logger.exception("Der Timeline Editor2 konnte nicht aufgebaut werden")
            ui.label("Der Timeline Editor2 konnte nicht aufgebaut werden. Einzelheiten stehen im Protokoll (Hilfe → Logfile anzeigen).").classes("text-negative")


# def build(ui) -> None:  # v1.01 (entfallen)
def build(ui, *, ctrl=None, page=None, grid_scale=None, offer_download=None):  # v1.01
#     """Inhalt des Reiters: die Seite /timeline2 in einem iframe, so gross wie der Reiter"""  # v1.01 (entfallen)
    """Studio: angebundener Editor; ohne Studio-Argumente bleibt die ursprüngliche Demo im iframe."""  # v1.01
    if ctrl is not None and page is not None:  # v1.01
        from _web.web_timeline import build as build_timeline  # v1.01
        return build_timeline(ctrl,page,grid_scale or (lambda:1.0),offer_download)  # v1.01
    ui.element("iframe").props(f'src="{PAGE_URL}" title="Timeline Editor2"').classes("w-full").style(
        "flex: 1 1 0; min-height: 0; height: 100%; border: 0; background: #f7f8fa")
