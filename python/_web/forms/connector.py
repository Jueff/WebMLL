# Datei-Version: 1.00 (2026-12-24) - connector.py
# ----------------------------------------------------------------------------------------------
# Name:           connector.py
# Path:           _web/forms/connector.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Verteiler- und Steckernummer einer Zeile (F00.UserForm_Connector). Start liefert True bei OK und schreibt die Werte in die beiden Zellen."""
from __future__ import annotations

import logging

from _web import web_dialogs as wd

logger = logging.getLogger(__name__)


async def _dialog_async(o, dist_nr, conn_nr):
    """Gibt (Verteiler, Stecker) zurück, None bei Abbruch."""
    from nicegui import ui
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):
            ui.label(o.title).classes("text-h6")
            wd.pre_line(ui.label(o.label1_txt))
            wd.pre_line(ui.label(o.label2_txt)).style("color: #FF0000")
            dist = ui.input(value=str(dist_nr or "")).props("outlined dense").classes("w-full")
            wd.pre_line(ui.label(o.label3_txt)).style("color: #FF0000")
            conn = ui.input(value=str(conn_nr or "")).props("outlined dense").classes("w-full")
            with ui.row().classes("justify-end w-full"):
                ui.button(o.button1_txt, on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
                ui.button(o.button2_txt, on_click=lambda: dlg.submit((dist.value, conn.value))).classes("mll-default")
        res = await dlg
        wd.safe_delete(dlg)
    return res


class UserForm_Connector:
    title = "Verteiler und Stecker Nummer"
    label1_txt = ("Zur Dokumentation des benutzten Anschlusses können eine Beschreibung der Verteilerplatine (Ort/Nummer/...) und die Nummer des benutzten Steckplatzes in die Tabelle eingetragen werden.\n\n"
                  "Damit kann man später leichter nachvollziehen an welcher Stelle innerhalb der LED Kette ein Objekt angeschlossen ist.\n\n"
                  "Die LEDs werden über ihre Position in der Kette adressiert. Die erste LED in der Kette bekommt die Nummer 0. Die Zweite die Nummer 1...\n\n"
                  "Dadurch dass die Verteilerplatinen kaskadiert werden können kann es schnell passieren, dass man den Überblick verliert. Darum ist eine ausführliche Dokumentation besonders wichtig.\n\n"
                  "Details dazu findet man auch in der Dokumentation.")
    label2_txt = "Verteilernummer oder Beschreibung:"
    label3_txt = "Steckernummer:"
    button1_txt = "Abbruch"
    button2_txt = "OK"

    def __init__(self):
        self.OK_Pressed = False

    def Start(self, Dist_Nr_R, Conn_Nr_R):
        res = wd.call_in_loop(_dialog_async, self, Dist_Nr_R.Value, Conn_Nr_R.Value, default=None)
        self.OK_Pressed = res is not None
        if self.OK_Pressed:
            Dist_Nr_R.Value, Conn_Nr_R.Value = res
        return self.OK_Pressed
