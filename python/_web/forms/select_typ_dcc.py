# Datei-Version: 1.00 (2026-12-24) - select_typ_dcc.py
# ----------------------------------------------------------------------------------------------
# Name:           select_typ_dcc.py
# Path:           _web/forms/select_typ_dcc.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Auswahl des Eingabe Typs bei DCC: An/Aus, Rot oder Grün (F00.UserForm_Select_Typ_DCC).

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
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[620px] max-w-full"):
            ui.label(o.title).classes("text-h6")
            wd.pre_line(ui.label(o.label1_txt))
            with ui.row().classes("items-start no-wrap"):
                choice = ui.radio({1: o.radiobtn1_txt, 2: o.radiobtn2_txt, 3: o.radiobtn3_txt}, value=default)
                ui.label(o.label2_txt).classes("text-blue-700").style("max-width: 260px")
            with ui.row().classes("justify-end w-full"):
                ui.button(o.button1_txt, on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
                ui.button(o.button2_txt, on_click=lambda: dlg.submit(choice.value)).classes("mll-default")
        res = await dlg
        wd.safe_delete(dlg)
        wd.refocus_grid()
    return res


class UserForm_Select_Typ_DCC:
    def __init__(self):
        self.title = M09.Get_Language_Str("Einführung und Auswahl der Zielzeile")
        self.label1_txt = M09.Get_Language_Str('Ein Steuereingang von der Zentrale kann entweder als \nEin- / Ausschalter oder als Taster (Rot/Grün) interpretiert werden.\n\n* Ein- / Ausschalter verwendet man z.B. bei Häusern. \n* Taster werden Beispielsweise bei Sounds eingesetzt.\n\nBeim Taster können zwei verschiedene Aktionen über einer Adresse ausgelöst werden.\nAnstelle von "Rot" und "Grün" kann je nach Zentrale auch "Abbiegen" oder "Gerade",0 oder 1 angezeigt werden.')
        self.label2_txt = M09.Get_Language_Str('"Rot" und "Grün" ist symbolisch zu verstehen und hat nichts mit den LED Farben zu tun.')
        self.button1_txt = M09.Get_Language_Str("Abbrechen")
        self.button2_txt = M09.Get_Language_Str("Ok")
        self.radiobtn1_txt = M09.Get_Language_Str("An / Aus")
        self.radiobtn2_txt = M09.Get_Language_Str("Rot")
        self.radiobtn3_txt = M09.Get_Language_Str("Grün")
        self.Userform_res = ""
        self._default = 1

    def setFocus(self, Target):
        M09.Set_Tast_Txt_Var()
        first = str(Target)[:1]
        default = 1                                    # sonst gilt der letzte Zustand (hier: An/Aus)
        if first == M09.OnOff_T[:1].upper():
            default = 1
        elif first == M09.Green_T[:1].upper():
            default = 3
        elif first == M09.Red_T[:1].upper():
            default = 2
        self._default = default

    def Show(self):
        res = wd.call_in_loop(_dialog_async, self, self._default, default=None)
        self.Userform_res = {1: M09.OnOff_T, 2: M09.Red_T, 3: M09.Green_T}.get(res, "")
