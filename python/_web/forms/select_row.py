# Datei-Version: 1.00 (2026-12-24) - select_row.py
# ----------------------------------------------------------------------------------------------
# Name:           select_row.py
# Path:           _web/forms/select_row.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: gemeinsame Grundlage von select_dest.py und select_src.py aus web_form_exchange.py und den Tk-Formularen (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Grundlage der Zeilenauswahl im Programm Generator für den Timeline Editor (Export: select_dest.py, Import: select_src.py).

Die Auswahl läuft nicht in einem Fenster, sondern über ein Hinweisband über der Tabelle (exchange_banner.py). Das Band meldet sich am Controller
an (web_select_row, web_select_row_done) und ruft OK_Button_Click oder Abort_Button_Click auf.
"""
from __future__ import annotations

import logging

import ExcelAPI.XLA_Application as X02
import mlpyproggen.Prog_Generator as PG
import proggen.M09_Language as M09
import proggen.M28_Diverse as M28
import proggen.M50_Exchange as M50
from _web import web_dialogs as wd

logger = logging.getLogger(__name__)


class SelectRowForm:
    kind = ""                           # "dest" oder "src"
    title_txt = ""
    label_txt = ""
    abort_args = ()                     # Argumente des Rückrufs bei Abbruch

    def __init__(self, controller):
        self.controller = controller
        self.IsActive = False
        self.Callback_Proc = None

    def Check_and_Start(self, Callback):
        self.Callback_Proc = Callback
        self.Show()

    def Show(self):
        """Das Hinweisband im Browser zeigen (der Browser wechselt zum Programm Generator)"""
        self.IsActive = True
        hook = getattr(self.controller, "web_select_row", None)
        if hook is None:                                # keine Oberfläche: wie Abbrechen
            logger.warning("Zeilenauswahl: kein Browser verbunden, abgebrochen")
            self.Abort_Button_Click()
            return
        hook(self)

    def Hide(self):
        self.IsActive = False
        hook = getattr(self.controller, "web_select_row_done", None)
        if hook is not None:
            hook(self)

    def Abort_Button_Click(self):
        self.Hide()
        if self.Callback_Proc:
            self.Callback_Proc(*self.abort_args)

    def check_row(self) -> str:
        """Prüft die gewählte Zeile. Rückgabe: Fehlertext, leer wenn die Zeile passt"""
        if X02.ActiveWorkbook.Name != PG.ThisWorkbook.Name:
            return M09.Get_Language_Str('Fehler: Die Zeile muss im Prog_Generator Excel Programm ausgewählt werden')
        if not M28.Is_Data_Sheet(X02.ActiveSheet):
            return M09.Get_Language_Str('Fehler: Das Ausgewählte Excel Blatt ist keine gültige Prog_Generator Konfigurationsseite')
        if not M50.Selected_Row_Valid():
            return M09.Get_Language_Str('Fehler: Die Ausgewählte Zeile ist nicht innerhalb des gültigen Bereichs')
        return ""

    def OK_Button_Click(self):
        message = self.check_row()
        if message:
            answer = X02.MsgBox(message, wd.vbCritical + wd.vbRetryCancel, M09.Get_Language_Str('Fehler bei der Auswahl der Zielzeile'))
            if answer == wd.vbCancel:
                self.Hide()
            elif answer == wd.vbRetry and X02.ActiveWorkbook.Name != PG.ThisWorkbook.Name:
                PG.ThisWorkbook.Activate()
            return
        self.Hide()
        if self.Callback_Proc:
            self.finish()

    def finish(self):
        raise NotImplementedError
