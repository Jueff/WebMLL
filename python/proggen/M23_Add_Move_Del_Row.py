# Datei-Version: 1.01 (2026-12-28) - M23_Add_Move_Del_Row.py
# ----------------------------------------------------------------------------------------------
# Name:           M23_Add_Move_Del_Row.py
# Path:           proggen/M23_Add_Move_Del_Row.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Issue 460: nicht benutzte Funktionen gelöscht (Zeilen löscht die Oberfläche in _web/main/editing.py). Zeilen mit '# v1.01'
#   1.00  2026-12-24  Version 6.65 (Issue 241, Schritt C): Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt
# ----------------------------------------------------------------------------------------------
# -*- coding: utf-8 -*-
#
#         Write header
#
# * Version: 4.02
# * Author: Harold Linke
# * Date: January 7, 2021
# * Copyright: Harold Linke 2021
# *
# *
# * MobaLedCheckColors on Github: https://github.com/haroldlinke/MobaLedCheckColors
# *
# *  
# * https://github.com/Hardi-St/MobaLedLib
# *
# * MobaLedCheckColors is free software: you can redistribute it and/or modify
# * it under the terms of the GNU General Public License as published by
# * the Free Software Foundation, either version 3 of the License, or
# * (at your option) any later version.
# *
# * MobaLedCheckColors is distributed in the hope that it will be useful,
# * but WITHOUT ANY WARRANTY; without even the implied warranty of
# * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# * GNU General Public License for more details.
# *
# * You should have received a copy of the GNU General Public License
# * along with this program.  if not, see <http://www.gnu.org/licenses/>.
# *
# *
# ***************************************************************************

#------------------------------------------------------------------------------
# CHANGELOG:
# 2020-12-23 v4.01 HL: - Inital Version converted by VB2PY based on MLL V3.1.0
# 2021-01-07 v4.02 HL: - Else:, ByRef check done, first PoC release


from vb2py.vbfunctions import *
from vb2py.vbdebug import *
from vb2py.vbconstants import *

import proggen.M02_Public as M02
import proggen.M02_global_variables as M02GV
import proggen.M03_Dialog as M03
import proggen.M06_Write_Header as M06
import proggen.M06_Write_Header_LED2Var as M06LED
import proggen.M06_Write_Header_Sound as M06Sound
import proggen.M06_Write_Header_SW as M06SW
import proggen.M07_COM_Port as M07
import proggen.M08_ARDUINO as M08
import proggen.M09_Language as M09
import proggen.M09_Select_Macro as M09SM
import proggen.M10_Par_Description as M10
import proggen.M20_PageEvents_a_Functions as M20
import proggen.M24_Mouse_Insert_Pos as M24
import proggen.M25_Columns as M25
import proggen.M27_Sheet_Icons as M27
import proggen.M28_Diverse as M28
import proggen.M30_Tools as M30
import proggen.M31_Sound as M31
import proggen.M37_Inst_Libraries as M37
import proggen.M60_CheckColors as M60
import proggen.M70_Exp_Libraries as M70
import proggen.M80_Create_Multiplexer as M80

import mlpyproggen.Prog_Generator as PG

import ExcelAPI.XLA_Application as P01

from ExcelAPI.XLC_Excel_Consts import *

from vb2py.vbfunctions import *
from vb2py.vbdebug import *


__Move_Info_Shown = Boolean()

def Proc_Insert_Line_Above(c):
    OldUpdating = Boolean()

    OldMode = Variant()
    #--------------------------------------------
    OldUpdating = P01.Application.ScreenUpdating
    P01.Application.ScreenUpdating = False
    OldMode = P01.Application.CutCopyMode
    P01.Application.CutCopyMode = xlCut
    if c.Row == M02.FirstDat_Row:
        c.EntireRow.Insert(Shift=xlDown, CopyOrigin=xlFormatFromRightOrBelow)
    elif c.Row > M02.FirstDat_Row:
        c.EntireRow.Insert(Shift=xlDown, CopyOrigin=xlFormatFromLeftOrAbove)
    P01.Application.CutCopyMode = OldMode
    P01.Application.ScreenUpdating = OldUpdating

def Proc_Insert_Line():
    #----------------------------
    Proc_Insert_Line_Above(P01.ActiveCell())

def Proc_Move_Row():
    global __Move_Info_Shown

    #-------------------------
    ActSh = P01.ActiveSheet
    ActSh.prepare_moveRows()
    if not __Move_Info_Shown:
        if P01.MsgBox(M09.Get_Language_Str('Mit dem \'Verschiebe Zeilen\' Knopf können eine oder mehrere Zeilen verschoben werden.' + vbCr + 'Damit kann die Reihenfolge der Beleuchtungen oder der anderen Effekte an die physikalisch vorgegebene ' + 'Anschlussreihenfolge angepasst werden.' + vbCr + vbCr + 'Die zu verschiebenden Zeilen markiert man mit der Maus oder Tastatur und der Großschreibetaste und betätigt den \'Verschieben\' Knopf. ' + 'Dann wählt man mit der Maus die neue Position der Zeilen. Eine Grüne Linie markiert dabei die Zielposition.' + vbCr + 'Mit der \'ESC\' Taste kann die Aktion abgebrochen werden.' + vbCr + vbCr + 'Achtung: Diese Meldung wird nur einmal pro Programmstart angezeigt.'), vbOKCancel, M09.Get_Language_Str('Funktionsweise des \'Verschiebe Zeilen\' Knopfes')) == vbCancel:
            return
        __Move_Info_Shown = True
    if P01.ActiveCell().Row < M02.FirstDat_Row:
        P01.MsgBox(M09.Get_Language_Str('Achtung: Zum verschieben von Zeilen müssen eine oder mehrere Zellen im Datenbereich der Tabelle markiert ' + 'sein. Die entsprechenden Zeilen können dann per Maus verschoben werden.' + vbCr + vbCr + 'Der gewählte Bereich liegt (teilweise) außerhalb des Datenbereichs'), vbInformation, M09.Get_Language_Str('Zu verschiebende Zeile muss im Datenbereich der Tabelle liegen'))
        return
    ActSh.do_moveRows()
    M20.Update_Start_LedNr()
    
    return

def Proc_Copy_Row():
    
    ActSh = P01.ActiveSheet
    #ActSh.do_copyRows()
    #M20.Update_Start_LedNr()
    #return

    OldUpdating = Boolean()

    OldEvents = Boolean()
    #-------------------------
    M25.Make_sure_that_Col_Variables_match()
    OldUpdating = P01.Application.ScreenUpdating
    P01.Application.ScreenUpdating = False
    OldEvents = P01.Application.EnableEvents
    P01.Application.EnableEvents = False
    if P01.Selection.Row >= M02.FirstDat_Row:
        DestRow = P01.Selection.Row + len(P01.Selection.Rows()) ##.Count
        RowCnt = len(P01.Selection.Rows()) #P01.Selection.Rows.Count
        for i in vbForRange(1, RowCnt):
            P01.Rows(DestRow).EntireRow.Insert(Shift=xlDown, CopyOrigin=xlFormatFromLeftOrAbove)
        EndDestRow = DestRow + RowCnt - 1
        #P01.Cells(DestRow, P01.Selection.Column).Select()
        
        # copy row value to destinationrows - needs to be updated
        P01.RowDict[str(DestRow) + ':' + str(EndDestRow)] = P01.Selection.EntireRow.Value
        P01.Range(P01.Cells(DestRow, P01.Selection.Column), P01.Cells(EndDestRow, P01.Selection.Column + P01.Selection.Columns.Count - 1)).Select()
        #Used_Rows_All_Borderlines()
        #Format_Cells_to_Row(DestRow + Selection.Rows.Count)
        M20.Update_Sum_Func()
        # Copy the icons
        # 04.11.21:
        for Row in vbForRange(DestRow, DestRow + RowCnt):
            s = P01.Cells(Row, M25.Config__Col)
            if s != '':
                M27.FindMacro_and_Add_Icon_and_Name(s, Row, P01.ActiveSheet)
    M20.Update_Start_LedNr()
    P01.Application.ScreenUpdating = OldUpdating
    P01.Application.EnableEvents = OldEvents

# VB2PY (UntranslatedCode) Option Explicit


