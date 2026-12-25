# Datei-Version: 1.00 (2026-12-24) - select_typ_sx.py
# ----------------------------------------------------------------------------------------------
# Name:           select_typ_sx.py
# Path:           _web/forms/select_typ_sx.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Auswahl des Eingabe Typs bei Selectrix: An/Aus oder Taster (F00.UserForm_Select_Typ_SX).

setFocus(Target) wird vor Show() aufgerufen und legt die Vorauswahl fest. Ergebnis in Userform_res, leer bei Abbruch.
"""
from __future__ import annotations

import logging

import proggen.M09_Language as M09
from _web import web_dialogs as wd

logger = logging.getLogger(__name__)


async def _dialog_async(o, default):
    from nicegui import ui
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):
            ui.label(o.title).classes("text-h6")
            wd.pre_line(ui.label(o.label1_txt))
            choice = ui.radio({1: o.radiobtn1_txt, 2: o.radiobtn2_txt}, value=default)
            with ui.row().classes("justify-end w-full"):
                ui.button(o.button1_txt, on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
                ui.button(o.button2_txt, on_click=lambda: dlg.submit(choice.value)).classes("mll-default")
        res = await dlg
        wd.safe_delete(dlg)
        wd.refocus_grid()
    return res


class UserForm_Select_Typ_SX:
    def __init__(self):
        self.title = M09.Get_Language_Str("Auswahl des Eingabe Typs")
        self.label1_txt = M09.Get_Language_Str("Ein Steuereingang von der Zentrale kann entweder als\nEin- / Ausschalter oder als Taster (Rot/Grün) interpretiert werden.\n\n* Ein- / Ausschalter verwendet man z.B. bei Häusern.\n* Taster werden Beispielsweise bei Sounds eingesetzt.\n\nWenn die Taster Funktion aktiviert ist, dann wird bei jeder Änderung des entsprechenden Bits ein Tastendruck generiert.")
        self.button1_txt = M09.Get_Language_Str("Abbrechen")
        self.button2_txt = M09.Get_Language_Str("Ok")
        self.radiobtn1_txt = M09.Get_Language_Str("An / Aus")
        self.radiobtn2_txt = M09.Get_Language_Str("Tast")
        self.Userform_res = ""
        self._default = 1

    def setFocus(self, Target):
        M09.Set_Tast_Txt_Var()
        first = str(Target)[:1]
        default = 1
        if first == M09.OnOff_T[:1].upper():
            default = 1
        elif first == M09.Tast_T[:1].upper():
            default = 2
        self._default = default

    def Show(self):
        res = wd.call_in_loop(_dialog_async, self, self._default, default=None)
        self.Userform_res = {1: M09.OnOff_T, 2: M09.Tast_T}.get(res, "")
