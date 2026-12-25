# Datei-Version: 1.00 (2026-12-24) - select_src.py
# ----------------------------------------------------------------------------------------------
# Name:           select_src.py
# Path:           _web/forms/select_src.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: aus web_form_exchange.py und Select_ProgGen_Src_Form.py (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Import in den Timeline Editor: Quellzeile im Programm Generator wählen (F00.Select_ProgGen_Src_Form)."""
from __future__ import annotations

import ExcelAPI.XLA_Application as X02
import proggen.M09_Language as M09
import proggen.M25_Columns as M25
from _web.forms.select_row import SelectRowForm


class CSelect_ProgGen_Src_Form(SelectRowForm):
    kind = "src"
    title_txt = "Quellzeile im Programm Generator auswählen aus der das LED Muster gelesen werden soll."
    label_txt = ("Klicken Sie in die Zeile aus der das Muster gelesen werden soll und betätigen dann den 'OK' Knopf.\n\n"
                 "Achtung: Es können nur Zeilen importiert werden welche den 'Pattern' Befehl enthalten.")
    abort_args = (False, "", "", 0)

    def check_row(self) -> str:
        message = super().check_row()
        if message:
            return message
        M25.Make_sure_that_Col_Variables_match()
        if 'PatternT' not in str(X02.Cells(X02.ActiveCell().Row, M25.Config__Col)):
            return M09.Get_Language_Str('Achtung: Die ausgewählte Zeile enthält kein Makro welches vom Pattern_Generator importiert werden kann.')
        return ""

    def finish(self):
        row = X02.ActiveCell().Row
        self.Callback_Proc(True, X02.Cells(row, M25.Descrip_Col), X02.Cells(row, M25.Config__Col), row)
