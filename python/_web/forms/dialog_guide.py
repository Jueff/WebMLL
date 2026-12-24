# Datei-Version: 1.00 (2026-12-24) - dialog_guide.py
# ----------------------------------------------------------------------------------------------
# Name:           dialog_guide.py
# Path:           _web/forms/dialog_guide.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Fenster 1 des geführten Dialogs: Einführung und Auswahl der Zielzeile (F00.UserForm_DialogGuide1).

Das Fenster steht am unteren Rand und sperrt die Tabelle nicht. Ergebnis in res: vbOK oder vbAbort.
"""
from __future__ import annotations

import logging

import ExcelAPI.XLA_Application as P01
import proggen.M09_Language as M09
from _web import web_dialogs as wd

logger = logging.getLogger(__name__)


async def _dialog_async(o):
    from nicegui import ui
    with wd._bridge["client"]:
        # "seamless": kein Abdunkeln und keine Sperre, damit man waehrend des Dialogs in die Tabelle klicken kann
        with ui.dialog().props("seamless position=bottom") as dlg, ui.card().classes("w-[760px] max-w-[96vw] mll-bottom-card").style(wd.BOTTOM_LIFT):
            ui.label(o.title).classes("text-h6")
            wd.pre_line(ui.label(o.label1_txt))
            ui.label(o.label2_txt).classes("text-blue-700")
            wd.pre_line(ui.label(o.label3_txt))
            with ui.row().classes("justify-end w-full"):
                ui.button(o.button1_txt, on_click=lambda: dlg.submit(wd.vbAbort)).props("flat").classes("mll-cancel")
                ui.button(o.button2_txt, on_click=lambda: dlg.submit(wd.vbOK)).classes("mll-default")
        res = await dlg
        wd.safe_delete(dlg)
    return res


class UserForm_DialogGuide1:
    def __init__(self):
        self.title = M09.Get_Language_Str("Einführung und Auswahl der Zielzeile")
        self.label1_txt = M09.Get_Language_Str("Mit dem Dialog Knopf ist die Eingabe einer Konfigurationszeile ganz einfach. Das Programm zeigt zu jedem Schritt die wichtigsten Informationen. \nDie Eingaben können aber auch jederzeit direkt in der Tabelle gemacht werden.\n\nZunächst muss die Zeile in der Tabelle ausgewählt werden. Die Reihenfolge der Zeilen muss der LEDs Anordnung entsprechen. Die erste Zeile in der Tabelle steuert die erste LED Gruppe auf der Anlage. Mit der zweiten Zeile wird die zweite Gruppe konfiguriert... \nEine Gruppe kann wie bei einem Haus aus mehreren LEDs oder nur aus einer einzigen LED bestehen. Anstelle von LEDs können auch andere Effekte wie Sound, Servos, ... angesteuert werden. Hier wird immer der Begriff LED verwendet. \nFalls die Reihenfolge nicht stimmt können die Zeilen nachträglich verschoben werde.\n")
        self.label2_txt = M09.Get_Language_Str("Mit einem Klick in die Tabelle kann die Zeile jetzt ausgewählt werden.")
        self.label3_txt = M09.Get_Language_Str('Der Dialog muss dazu nicht beendet werden.\nZusätzliche Zeilen können mit der Schaltfläche "Zeile einfügen" hinzugefügt werden. \nWenn die Zeile bereits Daten enthält, dann werden diese ab der ausgewählten Position vervollständigt.')
        self.button1_txt = M09.Get_Language_Str("Abbrechen")
        self.button2_txt = M09.Get_Language_Str("Ok")
        self.IsActive = False
        self.res = None

    def Show(self):
        self.IsActive = True
        res = wd.call_in_loop(_dialog_async, self, default=wd.vbAbort)
        self.res = wd.vbAbort if res is None else res
        self.IsActive = False
        P01.ActiveSheet.Redraw_table()
