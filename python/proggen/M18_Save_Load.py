# Datei-Version: 1.13 (2026-12-02) - M18_Save_Load.py
# ----------------------------------------------------------------------------------------------
# Name:           M18_Save_Load.py
# Path:           proggen/M18_Save_Load.py
# Version:        1.13
# Last Update:    2026-12-02
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.13  2026-12-02  __Copy_and_Clear_Sheet: die Schleife nach dem Kopieren der Vorlage ist begrenzt (lief endlos, wenn von der Kopie nur ein Teil der Zeilen angezeigt wird); Importieren v. altem Prog. mit neuen Seiten blieb dadurch haengen. Zeilen mit # v1.13
#   1.12  2026-11-30  PGF speichern, Seiten waehlen: versteckte Tabellen (user_hidden, Reiter Tabelle verstecken) werden nicht mehr angeboten. Zeilen mit '# v1.12'
#   1.11  2026-11-30  PGF speichern mit mehreren Seiten: Absturz, weil __Create_pgf_File der Parameter AddBoardInfo fehlte (auch im alten Zweig). Zeilen mit '# v1.11'
#   1.10  2026-11-30  PGF speichern: Seitenliste auch bei anderer Sichtbarkeits-Angabe, Protokoll der Seitenwahl (Fehlersuche: Dialog Seiten waehlen erschien nicht). Zeilen mit '# v1.10'
#   1.09  2026-11-30  MLL_PGF speichern: Dateiname mit Datum JJJJ-MM-TT (sortierbar) und dem Namen der Seite bei einer einzelnen Seite (Leerzeichen als Unterstrich); im Browser Dialog Seiten waehlen mit 'Daten aus allen Seiten uebernehmen'. Zeilen mit '# v1.09'
#   1.08  2026-11-26  Import in ein Blatt, das der Anwender oder die Startseite versteckt hat (zum Beispiel Selectrix nach der Wahl einer anderen Zentrale): das Blatt wird wieder eingeblendet, sonst landeten die Daten in einem unsichtbaren Blatt und es sah aus, als wurde nichts importiert. Zeilen mit '# v1.08'
#   1.07  2026-11-25  Umrechnung der Adressen zwischen Selectrix und DCC/LNet/CAN beim Import wie der Wechsel des Protokolls in den Optionen (headless_protocol_switch): Bitposition 1 bis 8 statt 0 bis 7. Zeilen mit '# v1.07'
#   1.06  2026-11-24  PGF-Datei mit mehreren Seiten: Frage 'Soll die Seite importiert werden?' hat im Browser den Knopf 'Ja, alle' (alle weiteren Seiten ohne Nachfrage); Strg+Ja wie bisher
#   1.01  2026-10-17  __Copy_and_Clear_Sheet: Vorlagenzeilen des neuen Blatts ganz loeschen (EntireRow.ClearContents); die Zeile RGB_Heartbeat(#LED) blieb in jedem beim Laden einer PGF-Datei angelegten Blatt stehen; davor Original-Port, nicht erfasst
#   1.02  2026-10-23  Speichern im Format MLL_PGF (Optionen - Update - Datei speichern): In der Web-Oberflaeche keine Meldung 'Datei wurde geschrieben' mit dem internen Pfad mehr vor der Abfrage, wohin die Datei gespeichert werden soll
#   1.03  2026-10-23  Beim Laden einer PGF-Datei: Token in der Spalte Typ in irgendeiner Sprache -> neutrales (deutsches) Token (M09.Token_Canonical_Any)
#   1.04  2026-10-26  Speichern im Format MLL_PGF: Datei wird (Programm Einstellungen, Standard an) in den Windows-Zeichensatz umgeschrieben, wenn alle Zeichen Platz haben (fuer das Excel-Programm)
#   1.05  2026-11-17  Beim Speichern eines Blatts wird der Zwischenspeicher der Spaltennummern (M25.Col_from_Sheet) wirklich zurueckgesetzt (bisher wurde nur eine lokale Variable gesetzt)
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


import os  # v1.02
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
import proggen.M09_SelectMacro_Treeview as M09SMT
import proggen.M10_Par_Description as M10
import proggen.M20_PageEvents_a_Functions as M20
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

import  proggen.F00_mainbuttons as F00

from ExcelAPI.XLC_Excel_Consts import *


from vb2py.vbfunctions import *
from vb2py.vbdebug import *

""" Save and load data from one or several Sheets
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 Save the data from DCC, Selectrix and CAN sheets to a text file

 File Format
 ~~~~~~~~~~~
 - Tab separated text file
 - Header: Filetype, Version
 - Sub Header for each sheet: Sheet Typ, Sheet Name
 - Ext. MLL_pgf
 ToDo:
 - Es soll möglich sein, dass ein Sheet in ein Sheet geladen wird welches eine andere Page_ID hat
 - Wann sol gefragt werden welche Seiten gespeichert/importiert werden sollen
   - Beim Import von einer alten Version sollen alle Seiten importiert werden
   - Beim Speichern Menu werden alle oder alle ausgewählten Seiten gespeichert
   - Beim Laden Menü wird anfangs gefragt ob alle oder nur bestimmte Seiten importiert werden sollen
   - Mit einem Copy Befehl können Daten von einem Sheet in ein anderes Sheet kopiert werden.
"""

PGF_Identification = 'Program_Generator configuration file'
PGF_Version_String_1 = 'V1.0'
PGF_Version_String_2 = 'V2.0'  # 11.02.2025 Juergen add export of board type
__Head_ID = 'Head:'
__SheetID = 'Sheet:'
__Line_ID = 'Line:'
__Board_ID = 'Board' # 11.02.2025 Juergen add export of board type
__Import_Page_ID = String()
__First_Line = Boolean()
__AddedToFilterColumn = Long()
__HiddenRows = Long()
__Start_Row = Long()
__LastA_Row = Long()
__Save_Data_FileName = String()
__Changed2SaveDir = Boolean()
__Copy_S2S_SrcSheet = String()
__ImportFollowingSheets = Boolean()

def __Create_pgf_File(Name, AddBoardInfo):
    fn_return_value = None
    fp = Integer()
    #----------------------------------------------------------
    fp = FreeFile()
    try:
        # VB2PY (UntranslatedCode) On Error GoTo WriteError
        VBFiles.openFile(fp, Name, 'w')
        if AddBoardInfo:                              # 11.02.25 Juergen new export file format which also contains the board information
            VBFiles.writeText(fp, __Head_ID + vbTab + PGF_Identification + vbTab + PGF_Version_String_2, '\n')
        else:
            VBFiles.writeText(fp, __Head_ID + vbTab + PGF_Identification + vbTab + PGF_Version_String_1, '\n')
        fn_return_value = fp
        # VB2PY (UntranslatedCode) On Error GoTo 0
        return fn_return_value
    except:
        P01.MsgBox(M09.Get_Language_Str('Fehler beim erzeugen der Programm Generator Konfigurationsdatei:') + vbCr + '  \'' + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der Konfigurationsdatei:'))
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Sh - ByVal 
def __Save_Sheet_to_pgf(fp, Sh, AddBoardInfo):
    fn_return_value = None
    #OldSh = String()

    #rng = Range()

    #r = Variant()
    #----------------------------------------------------------------------------------
    # VB2PY (UntranslatedCode) On Error GoTo WriteError
    try:
        
        OldSh = P01.ActiveSheet.Name
        Sh.Select()
        Page_ID = P01.Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL)
        VBFiles.writeText(fp, __SheetID + vbTab, Page_ID + vbTab + Sh.Name, '\n')
        if False:# P01.Selection.Cells().Count > 1:
            rng = P01.Selection
        else:
            rng = P01.Range(P01.Cells(M02.FirstDat_Row, 1), P01.Cells(M30.LastFilledRowIn_ChkAll(Sh), 1))
        # Col_from_Sheet = ''  # v1.05 (entfallen: setzte nur eine lokale Variable)
        M25.Col_from_Sheet = ''  # v1.05
        M25.Make_sure_that_Col_Variables_match(Sh)
        for r in rng.Rows:
            if not r.Hidden and r.Row >= M02.FirstDat_Row:
                if P01.Cells(r.Row, M02.Enable_Col) == ChrW(M02.Hook_CHAR):
                    Enabled = 'Act'
                else:
                    Enabled = '-'
                VBFiles.writeText(fp, __Line_ID + vbTab + Enabled)
                for Col in vbForRange(M02.Enable_Col + 1, M30.LastColumnDatSheet()):
                # 27.11.21: Old: LastUsedColumn
                    if Col == M25.MacIcon_Col:
                        #Col = Col + 1
                        continue
                        # Skip the Icon column (MacIcon_Col is -1 if the column doesn't exist)      ' 20.10.21
                    if Col == M25.LanName_Col:
                        #Col = Col + 1
                        continue
                        # Use two lines to be able to enable both new columns separately                             '
                    VBFiles.writeText(fp, vbTab + Replace(P01.Cells(r.Row, Col), vbLf, '{NewLine}'))
                VBFiles.writeText(fp, '', '\n')
        if AddBoardInfo:  # 11.02.25: Juergen also write board type to export file
            VBFiles.writeText(fp, __Board_ID + vbTab + P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL))
            
        # VB2PY (UntranslatedCode) On Error GoTo 0
        PG.ThisWorkbook.Sheets(OldSh).Select()
        fn_return_value = True
        return fn_return_value
    except:
        raise
        PG.ThisWorkbook.Sheets(OldSh).Select()
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Sh - ByVal 
def __Save_SingleSheet_to_pgf(Name, Sh, AddBoardInfo):
    fn_return_value = None
    fp = Integer()
    #-----------------------------------------------------------------------------------------
    if not M28.Is_Data_Sheet(Sh):
        P01.MsgBox(Replace(M09.Get_Language_Str('Fehler: Die Seite \'#1#\' ist keine gültige Datenseite'), '#1#', Sh.Name), vbCritical, M09.Get_Language_Str('Ungültige Daten Seite ausgewählt'))
        return fn_return_value
    fp = __Create_pgf_File(Name, AddBoardInfo)
    if fp > 0:
        fn_return_value = __Save_Sheet_to_pgf(fp, Sh, AddBoardInfo)
        VBFiles.closeFile(fp)
    return fn_return_value

def __Test_Save_SingleSheet_to_pgf():
    #-----------------------------------------
    Debug.Print('Save_SingleSheet_to_pgf: ' + __Save_SingleSheet_to_pgf(M08.GetWorkbookPath() + '/Test.MLL_pgf', P01.ActiveSheet, True))

__Save_Sheet_Names = None  # v1.09: gewaehlte Seiten (Namen) fuer MLL_PGF speichern; None = wie bisher (aktive Seite)

def __Save_Selected_Sheets_to_pgf(Name, Names, AddBoardInfo):  # v1.09
    Res = True  # v1.09
    sheets = [Sh for Sh in P01.ActiveWorkbook.sheets if Sh.Name in Names and M28.Is_Data_Sheet(Sh)]  # v1.09: in der Reihenfolge der Mappe
    if not sheets:  # v1.09
        return False  # v1.09
    if len(sheets) == 1:  # v1.09
        return __Save_SingleSheet_to_pgf(Name, sheets[0], AddBoardInfo)  # v1.09
    # fp = __Create_pgf_File(Name)  # v1.09  # v1.11 (entfallen)
    fp = __Create_pgf_File(Name, AddBoardInfo)  # v1.11: der zweite Parameter fehlte (Absturz bei mehreren Seiten)
    if fp > 0:  # v1.09
        for Sh in sheets:  # v1.09
            Res = __Save_Sheet_to_pgf(fp, Sh, AddBoardInfo)  # v1.09
            if Res == False:  # v1.09
                break  # v1.09
        VBFiles.closeFile(fp)  # v1.09
    else:  # v1.09
        Res = False  # v1.09
    return Res  # v1.09

def Save_Sheets_to_pgf(Name, FromAllSheets, AddBoardInfo):
    fn_return_value = None
    Res = Boolean()
    #--------------------------------------------------------------------------------------
    if __Save_Sheet_Names:  # v1.09: Auswahl aus dem Dialog Seiten waehlen
        Res = __Save_Selected_Sheets_to_pgf(Name, __Save_Sheet_Names, AddBoardInfo)  # v1.09
        if Res == False:  # v1.09
            P01.MsgBox(M09.Get_Language_Str('Fehler beim Schreiben der Programm Generator Konfigurationsdatei:') + vbCr + '  \'' + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim Schreiben der Datei'))  # v1.09
        return Res  # v1.09
    if FromAllSheets == False and P01.ActiveWindow.SelectedSheets["Count"] == 1:
        Res = __Save_SingleSheet_to_pgf(Name, P01.ActiveSheet, AddBoardInfo)
    else:
        Res = True
        # fp = __Create_pgf_File(Name)  # v1.11 (entfallen)
        fp = __Create_pgf_File(Name, AddBoardInfo)  # v1.11: der zweite Parameter fehlte auch hier (Speichern mehrerer Seiten)
        if fp > 0:
            if P01.ActiveWindow.SelectedSheets["Count"] > 1:
                for Sh in P01.ActiveWorkbook.sheets:
                    if M28.Is_Data_Sheet(Sh):
                        Res = __Save_Sheet_to_pgf(fp, Sh, AddBoardInfo)
                        if Res == False:
                            break
            else:
                for Sh in P01.ActiveWorkbook.sheets:
                    if M28.Is_Data_Sheet(Sh) and Sh.Visible == xlSheetVisible and Sh.Name != 'Examples':
                        Res = __Save_Sheet_to_pgf(fp, Sh, AddBoardInfo)
                        if Res == False:
                            break
            VBFiles.closeFile(fp)
    if Res == False:
        P01.MsgBox(M09.Get_Language_Str('Fehler beim Schreiben der Programm Generator Konfigurationsdatei:') + vbCr + '  \'' + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim Schreiben der Konfigurationsdatei:'))
    fn_return_value = Res
    return fn_return_value

def __Test_Save_Sheets_to_pgf():
    #UT----------------------------------
    Debug.Print('Save_Sheets_to_pgf=' + Save_Sheets_to_pgf(M08.GetWorkbookPath() + '/Test_All.MLL_pgf', True, True))

def __Find_Sheet_with_matching_Page_ID(Page_ID):
    fn_return_value = None
    #Sh = P01.Worksheet
    #--------------------------------------------------------------------------------
    for Sh in P01.ActiveWorkbook.sheets:
        if Sh.Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL) == Page_ID:
            fn_return_value = Sh
            return fn_return_value
    return fn_return_value

def __Copy_and_Clear_Sheet(SheetName, Page_ID):
    fn_return_value = None
    #Sh = P01.Worksheet
    #---------------------------------------------------------------------------------------
    Sh = __Find_Sheet_with_matching_Page_ID(Page_ID)
    if Sh is None:
        P01.MsgBox(M09.Get_Language_Str('Fehler: Es existiert keine passende Seite als Vorlage zum importieren der Daten'), vbCritical, M09.Get_Language_Str('Fehler: Seite kann nicht angelegt werden'))
        return fn_return_value
    else:
        for s in PG.ThisWorkbook.sheets: # Find the last data sheet
            if M28.Is_Data_Sheet(s):
                DstSh = s
        if Sh.Visible == xlSheetHidden : #                                  ' 24.05.25 Peter
            M25.Page_ID = Page_ID # **HLI20250728**
            Sh.Visible = xlSheetVisible  #                                   ' unhide hidden shet before copy
            Sh.Copy(SheetName=SheetName, After=DstSh)
            Sh.Visible = xlSheetHidden   #                                  ' hide sheet again
        else:
            M25.Page_ID = Page_ID # **HLI20250728** 
            Sh.Copy(SheetName=SheetName, After=DstSh)
        #P01.ActiveSheet.Name = SheetName
        First_Row = M02.FirstDat_Row
        # while P01.Cells(First_Row, 1).EntireRow.Hidden:  # v1.13 (entfallen)
        #     First_Row = First_Row + 1  # v1.13 (entfallen)
        while First_Row <= M30.LastUsedRowIn(P01.ActiveSheet) and P01.Cells(First_Row, 1).EntireRow.Hidden:  # v1.13: begrenzt. Ohne Grenze lief die Schleife endlos, wenn die Kopie nur einen Teil der Zeilen anzeigt (is_row_hidden meldet dann jede Zeile hinter den Daten als versteckt): Importieren v. altem Prog. und PGF lesen blieben beim Anlegen einer neuen Seite haengen
            First_Row = First_Row + 1  # v1.13
        # Rows(a:b) liefert in diesem Port nur die Spalte A: ClearContents liess die Vorlagenzeile "RGB_Heartbeat(#LED)" in jedem neu angelegten Blatt
        # stehen (jedes eingebundene Blatt zaehlte dadurch eine LED auf Kanal 0 zu viel). EntireRow loescht ganze Zeilen wie in Excel.
        P01.Rows(str(M02.FirstDat_Row) + ':' + str(P01.ActiveSheet.get_LastUsedRow())).EntireRow.ClearContents()  # v1.01
        # P01.Rows(str(M02.FirstDat_Row) + ':' + str(P01.ActiveSheet.get_LastUsedRow())).ClearContents()  # v1.01 (ersetzt)
        fn_return_value = True
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Name - ByVal 
def __Open_or_Create_Sheet(SheetName, Inp_Page_ID, Name, ToActiveSheet):
    global Page_ID,__Import_Page_ID,__First_Line
    fn_return_value = None
    CreatedNewSheet = Boolean()

    Row = Long()

    Col = Long()

    i = Long()
    #---------------------------------------------------------------------------------------------------------------------------------------
    Debug.Print('Open_or_Create_Sheet(')
    if ToActiveSheet:
        Page_ID = P01.ActiveSheet.Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL)
        if not M28.Is_Data_Sheet(P01.ActiveSheet):
            P01.MsgBox(M09.Get_Language_Str('Fehler: Die Ausgewählte Seite ist keine gültige Daten Seite'), vbCritical, M09.Get_Language_Str('Falsche Seite ausgewählt'))
            return fn_return_value
        Name = __Copy_S2S_SrcSheet
        if Page_ID != Inp_Page_ID and  ( Page_ID == 'Selectrix' or Inp_Page_ID == 'Selectrix' ) :
            P01.MsgBox(M09.Get_Language_Str('Achtung: Die Adressen werden automatisch konvertiert. Sie müssen im Anschluss manuell überprüft werden.'), vbInformation, M09.Get_Language_Str('Achtung: Anpassung der Adressen überprüfen'))
    else:
        if not M30.SheetEx(SheetName):
            if not __Copy_and_Clear_Sheet(SheetName, Inp_Page_ID):
                return fn_return_value
            CreatedNewSheet = True
        else:
            PG.ThisWorkbook.Sheets(SheetName).Activate()
        if getattr(P01.ActiveSheet, 'user_hidden', False):  # v1.08: das Zielblatt war versteckt (Startseite, Kontextmenue): wieder einblenden
            P01.ActiveSheet.user_hidden = False  # v1.08
            Debug.Print('Open_or_Create_Sheet: das versteckte Blatt ' + SheetName + ' wurde eingeblendet')  # v1.08
        Page_ID = P01.ActiveSheet.Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL)
    __Import_Page_ID = Inp_Page_ID
    __First_Line = True
    M25.Make_sure_that_Col_Variables_match()
    Row = M30.LastFilledRowIn_ChkAll(P01.ActiveSheet) + 2
    if CreatedNewSheet == False:
        P01.CellDict[Row, M25.Descrip_Col] = M09.Get_Language_Str('Importiert von:') + Name
        #*HL* P01.Cells(Row, M02.Enable_Col).ClearContents()
        # Is set by event => Clear it again
    fn_return_value = True
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: prLst - ByRef 
def __Adapt_Adress_and_Typ_from_Selectrix(prLst):
    Addr = Long()
    #----------------------------------------------------------------------
    # Adapt a DCC or CAN Address from Selectrix to DCC or CAN
    # if IsNumeric(prLst(M25.DCC_or_CAN_Add_Col - 1)):  # v1.07 (entfallen)
    #     Addr = 1 + int(prLst(M25.DCC_or_CAN_Add_Col - 1)) * 8  # v1.07 (entfallen)
    #     if IsNumeric(prLst(M25.DCC_or_CAN_Add_Col - 1 + 1)):  # v1.07 (entfallen)
    #         Addr = Addr + int(prLst(M25.DCC_or_CAN_Add_Col - 1 + 1))  # v1.07 (entfallen)
    #     prLst[M25.DCC_or_CAN_Add_Col - 1] = Addr  # v1.07 (entfallen)
    from headless import headless_protocol_switch as PS  # v1.07: Adresse = Channel * 8 + Bitposition (wie der Code-Generator und der Wechsel des Protokolls in den Optionen)
    Channel = PS._first_number(prLst(M25.DCC_or_CAN_Add_Col - 1))  # v1.07
    if Channel is not None:  # v1.07
        Bit = PS._first_number(prLst(M25.DCC_or_CAN_Add_Col - 1 + 1))  # v1.07
        Addr = PS.from_selectrix(Channel, Bit) if Bit is not None else None  # v1.07
        prLst[M25.DCC_or_CAN_Add_Col - 1] = str(Addr if Addr is not None else Channel)  # v1.07
    if prLst(M25.Inp_Typ_Col - 1 + 1) != '':
        M09.Set_Tast_Txt_Var()
        if prLst(M25.Inp_Typ_Col - 1 + 1) == M09.Tast_T:
            prLst[M25.Inp_Typ_Col - 1 + 1] = ''
    return prLst

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: prLst - ByRef 
def __Adapt_Adress_and_Typ_to_Selectrix(prLst):
    Addr = Long()
    #--------------------------------------------------------------------
    # Adapt a DCC or CAN Address to Selectrix
    # if IsNumeric(prLst(M25.SX_Channel_Col - 1)):  # v1.07 (entfallen)
    #     Addr = prLst(M25.SX_Channel_Col - 1)  # v1.07 (entfallen)
    #     if Addr > 0:  # v1.07 (entfallen)
    #         Addr = Addr - 1  # v1.07 (entfallen)
    #     prLst[M25.SX_Channel_Col - 1] = Int(Addr / 8)  # v1.07 (entfallen)
    #     prLst[M25.SX_Bitposi_Col - 1] = Addr % 8  # v1.07 (entfallen)
    # if prLst(M25.Inp_Typ_Col - 1) != '':  # v1.07 (entfallen)
    #     M09.Set_Tast_Txt_Var()  # v1.07 (entfallen)
    #     if prLst(M25.Inp_Typ_Col - 1) != M09.OnOff_T:  # v1.07 (entfallen)
    #         prLst[M25.Inp_Typ_Col - 1] = M09.Tast_T  # v1.07 (entfallen)
    from headless import headless_protocol_switch as PS  # v1.07: Channel = (Adresse - 1) // 8, Bitposition = (Adresse - 1) % 8 + 1 (vorher Bitposition 0 bis 7, ungueltig)
    Addr = PS._first_number(prLst(M25.SX_Channel_Col - 1))  # v1.07
    Converted = False  # v1.07
    if Addr is not None:  # v1.07
        Pos = PS.to_selectrix(Addr)  # v1.07
        if Pos is not None:  # v1.07
            prLst[M25.SX_Channel_Col - 1], prLst[M25.SX_Bitposi_Col - 1] = str(Pos[0]), str(Pos[1])  # v1.07
            Converted = True  # v1.07
    M09.Set_Tast_Txt_Var()  # v1.07
    if prLst(M25.Inp_Typ_Col - 1) != '':  # v1.07
        if prLst(M25.Inp_Typ_Col - 1) != M09.OnOff_T:  # v1.07
            prLst[M25.Inp_Typ_Col - 1] = M09.Tast_T  # v1.07: Rot und Gruen gibt es bei Selectrix nicht
    elif Converted:  # v1.07
        prLst[M25.Inp_Typ_Col - 1] = M09.Tast_T  # v1.07: Selectrix braucht einen Typ
    return prLst

def __Read_Line(line):
    global __LastA_Row,__First_Line,__Import_Page_ID, __Start_Row, __HiddenRows, __LastA_Row, __AddedToFilterColumn
    
    fn_return_value = False
    parts = vbObjectInitialize(objtype=String)

    SkipLine = Boolean()

    Row = Long()

    Col = Long()

    i = Long()
    #print("__Read_line:",line)
    #----------------------------------------------------
    parts = Split(line, vbTab)
    if Page_ID != __Import_Page_ID:
        # Problem "Selectrix" has an additional column "Bitposition"
        if __Import_Page_ID == 'Selectrix':
            parts = __Adapt_Adress_and_Typ_from_Selectrix(parts)
            M30.DeleteElementAt(M25.Inp_Typ_Col - 1, parts)
            # delete the "Bitposition" column
        if Page_ID == 'Selectrix':
            M30.InsertElementAt(M25.Inp_Typ_Col - 2, parts, '')
            # insert the "Bitposition" column
            parts = __Adapt_Adress_and_Typ_to_Selectrix(parts)
    Row = M30.LastFilledRowIn_ChkAll(P01.ActiveSheet)
    if __First_Line:
        __First_Line = False
        First_Row = M02.FirstDat_Row
        while P01.Cells(First_Row, 1).EntireRow.Hidden:
            First_Row = First_Row + 1
        # Check if the first line in the sheet an in the file is "RGB_Heartbeat(#LED)"
        # The line is skipped
        # 20.01.24 Juergen
        # string compare of config col is not so string anymore, also accepting RGBHeartbeat variants RGBHeartbeat2 and RGBHeartbeat_Color
        # fix problem, that config col changed because of two new cols MacIcon_Col and LanName_Col, now use Config__Col - 3 instead of Config__Col - 1
        if UBound(parts) >= M25.Config__Col - 3:
            if Left(P01.Cells(First_Row, M25.Config__Col), 13) == 'RGB_Heartbeat' and P01.Cells(First_Row, M25.Config__Col) == parts(M25.Config__Col - 3):
                _fn_return_value = True
                return _fn_return_value
    if not SkipLine:
        # 01.05.20: Prevent poping up dialogs
        OldEvents = P01.Application.EnableEvents
        P01.Application.EnableEvents = False
        Row = Row + 1
        Col = M02.Enable_Col
        P01.CellDict[Row, M25.Descrip_Col].Formula = '=""'
        # Otherwise empty rows are overwritten by the following call
        # 01.05.20: Useing formula instead of " "
        for i in vbForRange(2, UBound(parts)):
            Col = Col + 1
            if Col == M25.MacIcon_Col:
                Col = Col + 1
                # Skip the Icon column (MacIcon_Col is -1 if the column doesn't exist)      ' 20.10.21
            # 20.10.21
            if Col == M25.LanName_Col:
                Col = Col + 1
                # Use two lines to be able to enable both new columns separately                             '
            s = Replace(str(parts(i)), '{NewLine}', vbLf)
            if Col == M25.Inp_Typ_Col:  # v1.03
                s = M09.Token_Canonical_Any(s)  # v1.03  Token einer Datei in einer anderen Sprache (zum Beispiel Aan uit) -> neutrales Token
            if Left(s, 2) == '==':
                s = '\'' + s
            if parts(i) != '':
                P01.CellDict[Row, Col] = s
            if Col == M25.Config__Col and s != '':
                # 22.10.21:
                M27.FindMacro_and_Add_Icon_and_Name(s, Row, P01.ActiveSheet)
            if Col == M25.LED_Nr__Col:
                # 25.10.21: (Hopefully) Prevent formating as date
                P01.CellDict[Row, Col].NumberFormat = 'General'
        if P01.Cells(Row, Col).EntireRow.Hidden:
            __HiddenRows = __HiddenRows + 1
        if P01.Cells(Row, M25.Filter__Col) != '':
            __AddedToFilterColumn = __AddedToFilterColumn + 1
        if __Start_Row == 0:
            __Start_Row = Row
        __LastA_Row = Row
        if parts(1) == 'Act':
            P01.CellDict[Row, M02.Enable_Col] = ChrW(M02.Hook_CHAR)
        # Enable the Line
        # 01.05.20:
        M20.Update_TestButtons(Row)
        M20.Update_StartValue(Row)
        P01.Application.EnableEvents = OldEvents
    fn_return_value = True
    return fn_return_value

def __PGF_has_Multiple_Sheets(lines):
    fn_return_value = None
    line = Variant()

    SheetCnt = Long()
    #---------------------------------------------------------------------
    for line in lines:
        line = Replace(line, vbLf, '')
        if Left(line, Len(__SheetID)) == __SheetID:
            SheetCnt = SheetCnt + 1
            if SheetCnt > 1:
                fn_return_value = True
                return fn_return_value
    return fn_return_value

def __Check_Hidden_Lines():
    global __HiddenRows, __AddedToFilterColumn
    return #*HL

    #-------------------------------
    if __AddedToFilterColumn:
        M25.Make_sure_that_Col_Variables_match()
        if __HiddenRows > 0:
            P01.Range(P01.Cells(__Start_Row, M25.Filter__Col), P01.Cells(__LastA_Row, M25.Filter__Col)).Select()
            #Application.ScreenUpdating = True
            Proc_Hide_Unhide()
        ## VB2PY (CheckDirective) VB directive took path 1 on 0
        if P01.MsgBox(M09.Get_Language_Str('Achtung es wurden Zeilen hinzugefügt welche durch die Filtereinstellungen ' + 'im aktuellen Blatt ausgeblendet werden können!' + vbCr + 'Der Filter muss angepasst werden sonst werden diese Zeilen evtl. bei der nächsten ' + 'Änderung wieder ausgeblendet.' + vbCr + vbCr + 'Bei dem normalerweise verwendeten Filter löscht man dazu die Einträge in der ' + '\'Filter\' Spalte.' + vbCr + 'Alternativ können die Filtereinstellungen im Anschluss angepasst werden.' + vbCr + vbCr + 'Sollen die Einträge in der Filterspalte gelöscht werden damit die Einträge immer sichtbar sind ?'), vbQuestion + vbYesNo, M09.Get_Language_Str('Zeilen hinzugefügt welche durch den Filter ausgeblendet werden können')) == vbYes:
            P01.Selection.ClearContents()
        if __HiddenRows > 0:
            #Application.ScreenUpdating = False
            P01.Cells(__Start_Row, M25.Descrip_Col).Select()

def __Read_PGF_from_String_V1and2(lines, Name, ToActiveSheet):
    global __AddedToFilterColumn, __HiddenRows, __Start_Row, __ImportFollowingSheets
    fn_return_value = False
    LNr = 0 #Long()


    SkipSheet = Boolean()

    Inp_Page_ID = String()

    SheetName = String()

    Multiple_Sheets = Boolean()

    SheetCnt = Long()

    LineNrInSheet = 0 # Long()
    #-----------------------------------------------------------------------------------------------------------------
    Multiple_Sheets = __PGF_has_Multiple_Sheets(lines)
    __AddedToFilterColumn = 0
    __HiddenRows = 0
    __Start_Row = 0
    __ImportFollowingSheets = False
    #Unload(UserForm_Options)
    for LNr in vbForRange(1, UBound(lines) - 1):
        if Trim(Replace(lines(LNr), vbLf, '')) != '':
            parts = Split(Replace(lines(LNr), vbLf, ''), vbTab)
            select_0 = parts(0)
            if (select_0 == __SheetID):
                __Check_Hidden_Lines()
                if M28.Is_Data_Sheet(P01.ActiveSheet):
                    M20.Format_Cells_to_Row(P01.ActiveSheet.get_LastUsedRow() + M02.SPARE_ROWS)
                    #M20.Update_Start_LedNr() 17.04.23 removed - do it after import of all sheets is done (include feature)
                Inp_Page_ID = parts(1)
                SheetName = parts(2)
                __AddedToFilterColumn = 0
                __HiddenRows = 0
                __Start_Row = 0
                if Multiple_Sheets:
                    if SheetName == 'Examples':
                        SkipSheet = True
                    else:
                        if __ImportFollowingSheets:
                            SkipSheet = False
                        else:
                            # select_1 = P01.MsgBox(M09.Get_Language_Str('Soll die Seite') + ' \'' + SheetName + '\' ' + M09.Get_Language_Str('importiert werden?'), vbQuestion + vbYesNoCancel, M09.Get_Language_Str('Seite importieren?'))  # v1.06 (entfallen)
                            _Msg = M09.Get_Language_Str('Soll die Seite') + ' \'' + SheetName + '\' ' + M09.Get_Language_Str('importiert werden?')  # v1.06
                            _Title = M09.Get_Language_Str('Seite importieren?')  # v1.06
                            if getattr(P01, "MsgBoxLabelled", None) is not None:  # v1.06: Web: zusaetzlicher Knopf 'Ja, alle'
                                select_1 = P01.MsgBoxLabelled(_Msg, vbQuestion + vbYesNoCancel, _Title, {}, {100: M09.Get_Language_Str('Ja, alle')})  # v1.06
                                if select_1 == 100:  # v1.06: alle weiteren Seiten ohne Nachfrage
                                    __ImportFollowingSheets = True  # v1.06
                                    select_1 = vbYes  # v1.06
                            else:  # v1.06
                                select_1 = P01.MsgBox(_Msg, vbQuestion + vbYesNoCancel, _Title)  # v1.06
                            if (select_1 == vbYes):
                                if P01.GetAsyncKeyState(P01.__VK_CONTROL) != 0:
                                    __ImportFollowingSheets = True
                                SkipSheet = False
                            elif (select_1 == vbNo):
                                SkipSheet = True
                            else:
                                if SheetCnt > 0:
                                    M20.Format_Cells_to_Row(P01.ActiveSheet.get_LastUsedRow() + M02.SPARE_ROWS)
                                    # Add some reserve lines    ' 07.08.20:
                                M20.Update_All_Start_LedNr()
                                return fn_return_value
                else:
                    SkipSheet = False
                if not SkipSheet:
                    if SheetCnt > 0:
                        M20.Format_Cells_to_Row(P01.ActiveSheet.get_LastUsedRow() + M02.SPARE_ROWS)
                        # Add some reserve lines    ' 06.08.20:
                    SheetCnt = SheetCnt + 1
                    LineNrInSheet = 1
                    F00.StatusMsg_UserForm.ShowDialog(M09.Get_Language_Str('Lade Seite \'') + SheetName + '\'', '...')
                    if not __Open_or_Create_Sheet(SheetName, Inp_Page_ID, Name, ToActiveSheet):
                        M20.Update_All_Start_LedNr() # 17.04.23 do it after import of all sheets is done (include feature)
                        return fn_return_value
            elif (select_0 == __Line_ID):
                if not SkipSheet:
                    if not __Read_Line(lines(LNr)):
                        #M20.Update_StartValue(Row)                        
                        M20.Update_All_Start_LedNr() # 17.04.23 do it after import of all sheets is done (include feature)
                        return fn_return_value
                    F00.StatusMsg_UserForm.Set_ActSheet_Label('Line: ' + str(LineNrInSheet))
                    LineNrInSheet = LineNrInSheet + 1
            elif (select_0 == __Board_ID):
                if not SkipSheet:
                    P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value = parts[1]
            else:
                P01.MsgBox(M09.Get_Language_Str('Fehler: Unbekannter Zeilentyp in Zeile:') + ' ' + LNr + vbCr + M09.Get_Language_Str('in der PGF Datei:') + vbCr + '  \'' + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler in PGF Datei'))
                M20.Update_All_Start_LedNr() # 17.04.23 do it after import of all sheets is done (include feature)
                return fn_return_value
    __Check_Hidden_Lines()
    M20.Format_Cells_to_Row(P01.ActiveSheet.get_LastUsedRow() + M02.SPARE_ROWS)
    #M20.Update_Start_LedNr()
    M20.Update_All_Start_LedNr() # 17.04.23 do it after import of all sheets is done (include feature)
    fn_return_value = True
    P01.Unload(F00.StatusMsg_UserForm)
    P01.ActiveSheet.Redraw_table()
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Name - ByVal 
def Read_PGF(Name, ToActiveSheet=False):
    global __ImportFollowingSheets
    
    fn_return_value = False
    #FileStr = String()

    Lines = vbObjectInitialize(objtype=String)

    parts = vbObjectInitialize(objtype=String)

    Err = Boolean()
    #-------------------------------------------------------------------------------------------
    __ImportFollowingSheets = False
    FileStr = M30.Read_File_to_String(Name)
    if FileStr == '#ERROR#':
        return fn_return_value
    Lines = Split(FileStr, vbCr)
    if UBound(Lines) <= 1:
        Lines = Split(FileStr,"\n")
        if UBound(Lines) <= 1:
            P01.MsgBox(M09.Get_Language_Str('Fehler: Die PGF Datei enthält keine Daten:') + vbCr + '  \'' + Name + '\'', vbCritical, M09.Get_Language_Str('Ungültige PGF Datei'))
            return fn_return_value
    parts = Split(Lines(0), vbTab)
    Err = ( UBound(parts) < 2 )
    if not Err:
        Err = ( str(parts(0)) != __Head_ID )
    if not Err:
        Err = ( str(parts(1)) != PGF_Identification )
    if not Err:
        ScrUpd = P01.Application.ScreenUpdating
        P01.Application.ScreenUpdating = False
        VerStr = parts(2)
        if (VerStr == PGF_Version_String_1 or VerStr == PGF_Version_String_2):
            fn_return_value = __Read_PGF_from_String_V1and2(Lines, Name, ToActiveSheet)
            #*HL StatusMsg_UserForm.Hide()
        else:
            Err = True
        P01.Application.ScreenUpdating = ScrUpd
    if Err:
        P01.MsgBox(M09.Get_Language_Str('Fehler: Die PGF Datei enthält keinen gültigen Header:') + vbCr + '  \'' + Name + '\'', vbCritical,M09.Get_Language_Str('Ungültige PGF Datei'))
    return fn_return_value

def __Test_Read_PGF():
    #UT------------------------
    #Debug.Print "Read_PGF=" & Read_PGF(ThisWorkbook.Path & "\Test.MLL_pgf")
    P01.Application.EnableEvents = False
    Debug.Print('Read_PGF=' + Read_PGF('C:\\Dat\\Märklin\\Arduino\\LEDs_Eisenbahn\\Doc\\von anderen\\Dominik\\Prog_Gen_Data_06_08_2020.MLL_pgf'))
    Debug.Print('Application.EnableEvents:' + P01.Application.EnableEvents)
    P01.Application.EnableEvents = True

def Get_MyExampleDir():
    fn_return_value = None
    Dir = [] 
    #-------------------------------------------
    Dir = Environ(M02.Env_USERPROFILE) + '/Documents/' + M02.MyExampleDir
    M30.CreateFolder(Dir + '/')
    fn_return_value = Dir
    return fn_return_value

def Convert_to_Excel_Charset(FileName):  # v1.04
    # Programm Einstellungen "Dateien fuer das Excel-Programm im Windows-Zeichensatz speichern" (Standard an): Die Datei wird in den Windows-Zeichensatz umgeschrieben, wenn alle Zeichen darin Platz haben
    try:  # v1.04
        enabled = str(PG.global_controller.getConfigData('SaveExcelCharset')).strip().lower() in ('1', 'true', 'ja', 'yes', 'an', 'ein', 'on')  # v1.04
        if enabled:  # v1.04
            from vb2py.vbclasses import VBFiles  # v1.04
            Debug.Print('Convert_to_Excel_Charset(' + str(FileName) + '): ' + VBFiles.to_excel_charset(FileName))  # v1.04
    except Exception as ex:  # v1.04
        Debug.Print('Convert_to_Excel_Charset: ' + str(ex))  # v1.04


def __Save_Data_to_File_CallBack(Do_Import, Import_FromAllSheets):
    global __Changed2SaveDir
    #--------------------------------------------------------------------------------------------
    Debug.Print('Save_Data_to_File_CallBack(' + str(Do_Import) + ', ' + str(Import_FromAllSheets) + ')')
    if Do_Import:
        if Save_Sheets_to_pgf(__Save_Data_FileName, Import_FromAllSheets, False):
            # P01.MsgBox(M09.Get_Language_Str('Die Datei wurde erfolgreich geschrieben:') + vbCr + '  \'' + __Save_Data_FileName + '\'', vbInformation, 'Datei wurde geschrieben')  # v1.02 (entfallen)
            # In der Web-Oberflaeche (MLL_HEADLESS=1) entfaellt die Meldung: Sie nannte den internen Pfad und stand vor der Abfrage des Browsers, wohin die Datei gespeichert werden soll.
            if os.environ.get('MLL_HEADLESS') != '1':  # v1.02
                P01.MsgBox(M09.Get_Language_Str('Die Datei wurde erfolgreich geschrieben:') + vbCr + '  \'' + __Save_Data_FileName + '\'', vbInformation, 'Datei wurde geschrieben')  # v1.02
            Convert_to_Excel_Charset(__Save_Data_FileName)  # v1.04

def __Achtivate_MyExampleDir_if_called_the_first_time():
    global __Changed2SaveDir
    #------------------------------------------------------------
    if __Changed2SaveDir == False:
        ChDir(( Get_MyExampleDir() ))
        __Changed2SaveDir = True

def Save_Data_to_File():
    global __Save_Data_FileName
    global __Save_Sheet_Names  # v1.09
    
    ExampleName = String()

    Res = Variant()
    #-----------------------------
    # Is called from the options dialog
    __Achtivate_MyExampleDir_if_called_the_first_time()
    # datestr = P01.Date_str()  # v1.09 (entfallen)
    # datestr = datestr.replace(".","_")  # v1.09 (entfallen)
    # datestr = datestr.replace("/","_")  # v1.09 (entfallen)
    # ExampleName = 'Prog_Gen_Data_' + datestr  # v1.09 (entfallen)
    import datetime  # v1.09
    datestr = datetime.datetime.now().strftime('%Y-%m-%d')  # v1.09: JJJJ-MM-TT, sortiert richtig
    __Save_Sheet_Names = None  # v1.09
    names = []  # v1.09
    if os.environ.get('MLL_HEADLESS') == '1':  # v1.09: im Browser: Seiten waehlen (wie der Dialog in Excel)
        try:  # v1.09
            from _web import web_dialogs  # v1.09
            import logging  # v1.10
            _log = logging.getLogger('M18_Save_Load')  # v1.10
            all_sheets = [Sh for Sh in P01.ActiveWorkbook.sheets if M28.Is_Data_Sheet(Sh)]  # v1.10
            # names = [Sh.Name for Sh in all_sheets if Sh.Name != 'Examples' and Sh.Visible in (xlSheetVisible, True, -1)]  # v1.10: Visible kann auch True/-1 sein  # v1.12 (entfallen)
            names = [Sh.Name for Sh in all_sheets if Sh.Name != 'Examples' and Sh.Visible in (xlSheetVisible, True, -1) and not getattr(Sh, 'user_hidden', False)]  # v1.12: versteckte Tabellen (Reiter: Tabelle verstecken) nicht anbieten
            if not names:  # v1.10: Sichtbarkeit nicht erkennbar: alle Datenseiten anbieten
                names = [Sh.Name for Sh in all_sheets if Sh.Name != 'Examples' and not getattr(Sh, 'user_hidden', False)]  # v1.12
            _log.info('PGF speichern: Seiten %s', names)  # v1.10
            active = P01.ActiveSheet.Name  # v1.09
            if names:  # v1.09
                chosen = web_dialogs.web_select_sheets(M09.Get_Language_Str('Daten speichern'), names, [active] if active in names else names[:1])  # v1.09
                _log.info('PGF speichern: Auswahl %s', chosen)  # v1.10
                if chosen is None:  # v1.09: Abbrechen
                    return  # v1.09
                if chosen:  # v1.09: Liste (bei False: kein Browser, bisheriges Verhalten)
                    __Save_Sheet_Names = list(chosen)  # v1.09
        except Exception:  # noqa: BLE001  # v1.09
            import logging  # v1.10
            logging.getLogger('M18_Save_Load').exception('PGF speichern: Seiten waehlen nicht moeglich')  # v1.10
            __Save_Sheet_Names = None  # v1.09
    ExampleName = 'Prog_Gen_Data_' + datestr  # v1.09
    single = __Save_Sheet_Names[0] if __Save_Sheet_Names and len(__Save_Sheet_Names) == 1 else (P01.ActiveSheet.Name if not __Save_Sheet_Names else '')  # v1.09: Seitenname nur bei einer einzelnen Seite
    if single:  # v1.09
        safe = ''.join('_' if (c.isspace() or c in '\\/:*?"<>|') else c for c in str(single))  # v1.09: keine Leerzeichen und Zeichen, die in Dateinamen nicht erlaubt sind
        ExampleName = ExampleName + '_' + safe  # v1.09
    Res = P01.Application.GetSaveAsFilename(InitialFileName= ExampleName, fileFilter= M09.Get_Language_Str('Program Generator File (*.MLL_pgf), *.MLL_pgf'), Title= M09.Get_Language_Str('Dateiname zum abspeichern der Daten angeben'))
    if Res:
        #*HL if Dir(Res) != '':
        #*HL    if P01.MsgBox(M09.Get_Language_Str('Achtung die Datei existiert bereits!' + vbCr + vbCr + 'Soll die Datei überschrieben werden?'), vbQuestion + vbOKCancel, M09.Get_Language_Str('Existierende Datei überschreiben?')) != vbOK:
        #*HL         return
        __Save_Data_FileName = Res
        #*HL M17.Remove_Selections_in_all_Data_Sheets()
        #M30.Import_Hide_Unhide.Start('Save_Data_to_File_CallBack', Import_FromAll=ActiveWindow.SelectedSheets.Count - 1)
        try:  # v1.09
            __Save_Data_to_File_CallBack(True,False) #*HL
        finally:  # v1.09: die Auswahl gilt nur fuer diesen Aufruf (Kopieren von Seite zu Seite nutzt sie nicht)
            __Save_Sheet_Names = None  # v1.09

def Load_Data_from_File():
    Res = Variant()
    #-------------------------------
    # Is called from the options dialog
    __Achtivate_MyExampleDir_if_called_the_first_time()
    Res = P01.Application.GetOpenFilename(fileFilter= M09.Get_Language_Str('Program Generator File (*.MLL_pgf), *.MLL_pgf'), Title= M09.Get_Language_Str('Dateiname zum Importieren der Daten angeben'))
    if Res != "":
        Read_PGF(Res)

def __Copy_to_Selected_Sheet_Callback(Do_Copy):
    #--------------------------------------------------------------
    if Do_Copy:
        if P01.ActiveSheet.Name == __Copy_S2S_SrcSheet:
            P01.MsgBox(M09.Get_Language_Str('Achtung: Zum Kopieren der Daten von einer Seite auf eine andere Seite müssen zwei ' + 'verschiedene Seiten ausgewählt werden.' + vbCr + 'Dazu wählt man im folgenden Dialog die gewünschte Zielseite über die Reiter am ' + 'unteren Rand der Seite aus BEVOR man \'OK\' betätigt.'), vbInformation, M09.Get_Language_Str('Zielseite wurde nicht ausgewählt'))
            __Copy_to_Selected_Sheet_Callback() #*HL Select_Dest_Sheet.Start('Copy_to_Selected_Sheet_Callback')
        else:
            Read_PGF(__Save_Data_FileName, ToActiveSheet=True)

def __Save_Data_from_active_Sheet_to_File_CallBack(Do_Import, Import_FromAllSheets):
    global __Copy_S2S_SrcSheet
    
    #--------------------------------------------------------------------------------------------------------------
    Debug.Print('Save_Data_from_active_Sheet_to_File_CallBack(' + Do_Import + ', ' + Import_FromAllSheets + ')')
    if Do_Import:
        P01.ActiveSheet.Select()
        __Copy_S2S_SrcSheet = P01.ActiveSheet.Name
        if Save_Sheets_to_pgf(__Save_Data_FileName, Import_FromAllSheets, False):
            __Copy_to_Selected_Sheet_Callback() #*HLSelect_Dest_Sheet.Start('Copy_to_Selected_Sheet_Callback')

def Copy_from_Sheet_to_Sheet():
    global __Save_Data_FileName
    global __Save_Sheet_Names  # v1.09
    __Save_Sheet_Names = None  # v1.09
    #------------------------------------
    # Is called from the options dialog
    if P01.MsgBox(M09.Get_Language_Str('Mit dieser Funktion können ausgewählte Daten aus der ' + 'aktuellen Seite in eine andere Seite kopiert werden.'), vbOKCancel, M09.Get_Language_Str('Kopieren von Daten von dieser Seite in eine andere Seite')) != vbOK:
        return
    __Save_Data_FileName = Get_MyExampleDir() + '/Copy_Sheet2Sheet.MLL_pgf'
    #*HL M17.Remove_Selection_in_Sheet(P01.ActiveSheet)
    __Save_Data_from_active_Sheet_to_File_CallBack(True,True) #*HLImport_Hide_Unhide.Start('Save_Data_from_active_Sheet_to_File_CallBack', Import_FromAll=- 2)

# VB2PY (UntranslatedCode) Option Explicit
