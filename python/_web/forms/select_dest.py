# Datei-Version: 1.00 (2026-12-24) - select_dest.py
# ----------------------------------------------------------------------------------------------
# Name:           select_dest.py
# Path:           _web/forms/select_dest.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: aus web_form_exchange.py und Select_ProgGen_Dest_Form.py (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Export aus dem Timeline Editor: Zielzeile im Programm Generator wählen (F00.Select_ProgGen_Dest_Form)."""
from __future__ import annotations

import ExcelAPI.XLA_Application as X02
import mlpyproggen.Prog_Generator as PG
import proggen.M25_Columns as M25
import proggen.M27_Sheet_Icons as M27
from _web.forms.select_row import SelectRowForm


class CSelect_ProgGen_Dest_Form(SelectRowForm):
    kind = "dest"
    title_txt = "Zielzeile für das neu erzeugte LED Muster im Programm Generator auswählen."
    label_txt = ("Klicken Sie in die Zeile in der das Muster eingetragen werden soll und betätigen dann den 'OK' Knopf.\n\n"
                 "Achtung: Bereits existierende Einträge in der Spalte 'Beleuchtung, Sound, oder andere Effekte' werden überschrieben.")
    abort_args = (False, False, False)

    def __init__(self, controller):
        super().__init__(controller)
        self.SendToArduino = False      # Haken des Hinweisbands
        self.GoBack = True

    def finish(self):
        self.Callback_Proc(True, self.SendToArduino, self.GoBack)
        PG.ThisWorkbook.Activate()
        row = X02.ActiveCell().Row
        macro = X02.ActiveSheet.Cells(row, M25.Config__Col).Value
        if macro != '':
            M27.FindMacro_and_Add_Icon_and_Name(macro, row, PG.ThisWorkbook.ActiveSheet, False)
        if self.GoBack:
            self.Callback_Proc(False, False, True)
