# Datei-Version: 1.00 (2026-12-24) - description.py
# ----------------------------------------------------------------------------------------------
# Name:           description.py
# Path:           _web/forms/description.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Eingabe der Beschreibung einer Zeile (F00.UserForm_Description). ShowForm liefert den Text oder "<Abort>"."""
from __future__ import annotations

import logging

import proggen.M09_Language as M09
from _web import web_dialogs as wd

logger = logging.getLogger(__name__)


async def _dialog_async(o, text):
    from nicegui import ui
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[900px] max-w-full"):
            ui.label(o.title).classes("text-h6")
            wd.pre_line(ui.label(o.label1_txt))
            box = ui.textarea(value=str(text or "")).props("outlined autogrow autofocus").classes("w-full")

            def on_enter(e):                         # Enter = OK, Umschalt+Enter = neue Zeile
                if not (e.args or {}).get("shiftKey"):
                    dlg.submit(box.value.rstrip("\n"))
            box.on("keydown.enter", on_enter, args=["shiftKey"])
            ui.label(o.label2_txt).classes("text-blue-700")
            with ui.row().classes("justify-end w-full"):
                ui.button(o.button1_txt, on_click=lambda: dlg.submit("<Abort>")).props("flat").classes("mll-cancel")
                ui.button(o.button2_txt, on_click=lambda: dlg.submit(box.value)).classes("mll-default")
        res = await dlg
        wd.safe_delete(dlg)
    return res


class UserForm_Description:
    def __init__(self):
        self.title = M09.Get_Language_Str("Eingabe der Beschreibung")
        self.label1_txt = M09.Get_Language_Str("Zu jeder Zeile sollte eine aussagekräftige Beschreibung eingegeben werden damit man später noch versteht was die Funktion macht und welches Haus oder andere Objekt von der Zeile gesteuert wird. Die Beschreibung kann beliebig lang sein. Es können auch mehrere Zeilen verwendet werden. \n\nMögliche Angaben:\n* Beschreibung des Objekts (z.B.: Hauptbahnhof)\n* Angaben zur Funktion (z.B: Wird automatisch bei Dunkelheit aktiviert)\n* ...")
        self.label2_txt = M09.Get_Language_Str("Mit Shift+Enter wird eine neue Zeile begonnen")
        self.button1_txt = M09.Get_Language_Str("Abbrechen")
        self.button2_txt = M09.Get_Language_Str("Ok")
        self.Userform_res = ""

    def ShowForm(self, Txt):
        res = wd.call_in_loop(_dialog_async, self, Txt, default="<Abort>")
        self.Userform_res = "<Abort>" if res is None else res
        return self.Userform_res
