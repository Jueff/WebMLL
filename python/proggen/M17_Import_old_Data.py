# Datei-Version: 1.06 (2026-12-02) - M17_Import_old_Data.py
# ----------------------------------------------------------------------------------------------
# Name:           M17_Import_old_Data.py
# Path:           proggen/M17_Import_old_Data.py
# Version:        1.06
# Last Update:    2026-12-02
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.06  2026-12-02  Schneller: beim Anlegen einer neuen Seite liest Studio die Vorlage aus csv/Prog_Generator_MobaLedLib.xlsm; dafuer wird jetzt der Zwischenspeicher mit dieser Mappe benutzt (vorher ersetzte jede neue Seite den Zwischenspeicher, und die Excel-Datei wurde fuer jede Seite zweimal neu gelesen). Zeilen mit # v1.06
#   1.05  2026-12-02  Import_Data_Sheets_from_Excel_File: Rueckruf progress(Nr, Anzahl, Name) vor jeder Seite (Fortschrittsanzeige). Zeilen mit # v1.05
#   1.04  2026-12-02  Neu: Import_Data_Sheets_from_Excel_File (Importieren v. altem Prog. im Web, Issue 107): alle Daten-Tabellenblaetter (DCC, Selectrix, CAN, LNet und Kopien) einer Prog_Generator-Datei (.xlsm) werden komplett uebernommen (openpyxl, wie beim ersten Anlegen der Seiten); Config, Languages usw. nicht
#   1.01  2026-10-17  Remove_Selection_in_Sheet: Sh.Visible in (xlSheetVisible, True) (Visible liefert True/False); davor Original-Port, nicht erfasst
#   1.02  2026-10-28  M02a importieren: Get_MobaUserDir steht in M02a_Public
#   1.03  2026-10-28  Get_MobaUserDir steht in M02a_Public (3 Stellen)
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
import proggen.M02a_Public as M02a  # v1.02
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
import proggen.M18_Save_Load as M18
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

""" Import data from an old version

 ToDo:
 - Sollen mehrere Sheets gespeichert / geladen werden oder nur eins
   => Beim speichern werden alle Sheets gespeichert
 - Was ist wenn mehrere DCC Sheets vorhanden sind
   => Die Sheets werden angelegt
 - Save und Load
"""

__ImportWB = None

def __Close_and_Delete_Temp_Prog_Gen(TempName):
    fn_return_value = None
    #-----------------------------------------------------------------
    #*HL if Same_Name_already_open(FileNameExt(TempName)):
    #*HL     Workbooks(FileNameExt(TempName)).Close(Savechanges=False)
    # VB2PY (UntranslatedCode) On Error GoTo Error_Kill
    try:
        if Dir(TempName) != '':
            Kill(TempName)()
        # VB2PY (UntranslatedCode) On Error GoTo 0
        fn_return_value = True
        return fn_return_value
    except:
        P01.MsgBox(M09.Get_Language_Str('Fehler beim löschen der Datei') + vbCr + '  \'' + TempName + '\' ', vbCritical, M09.Get_Language_Str('Fehler beim löschen des temporären version alten Programm Generators'))
        return fn_return_value

def Select_and_Open_Old_Version(OldProgGeneratorFilename):
    _fn_return_value = False
    Name = Variant()

    path = String()
    # 19.01.24 Juergen new argument OldProgGeneratorFilename
    #---------------------------------------------------------
    # Select the old version of the Prog_Generator and open it
    # 19.01.24 Juergen only ask user for previous filename if OldProgGeneratorFilename isn't given
    if OldProgGeneratorFilename == '':
        # path = M02.Get_MobaUserDir()  # v1.03 (entfallen)
        path = M02a.Get_MobaUserDir()  # v1.03
    else:
        path = GetPathOnly(OldProgGeneratorFilename)
    M08.SafeChDriveAndDir(path)
    # 18.01.24: Jürgen
    # 19.01.24: Juergen is user holds the CTRL key the OldProgGeneratorFilename is automatically imported
    if OldProgGeneratorFilename == '' or XLWA.GetAsyncKeyState(proggen.M24_Mouse_Insert_Pos.VK_CONTROL) == 0:
        while 1:
            Name = P01.Application.GetOpenFilename('Program generator  (*.xlsm), *.xlsm', Title= M09.Get_Language_Str('Altes Prog_Generator Programm auswählen von der importiert werden soll'))
            if Name != False:
                if InStr(fileName(Name), 'Prog_Generator') == 0:
                    if P01.MsgBox(M09.Get_Language_Str('Fehler: Der Dateiname muss \'Prog_Generator\' enthalten.' + vbCr + vbCr + 'Auswahl wiederholen?'), vbQuestion + vbOKCancel, M09.Get_Language_Str('Fehler: Falsche Datei ausgewählt')) == vbCancel:
                        Name = ''
                    else:
                        Name = False
                if Name == PG.ThisWorkbook.FullName:
                    Name = False
                    if P01.MsgBox(M09.Get_Language_Str('Fehler: Die Daten können nicht aus der aktuellen Datei importiert werden.' + vbCr + vbCr + 'Auswahl wiederholen?'), vbQuestion + vbOKCancel, M09.Get_Language_Str('Fehler: Aktuelle Datei ausgewählt')) == vbCancel:
                        Name = ''
            else:
                Name = ''
            if Name != False:
                break
    else:
        Name = OldProgGeneratorFilename
    if Name != '':
        TempName = FilePath(Name) + '~' + fileName(Name) + '~Temp.xlsm'
        if Close_and_Delete_Temp_Prog_Gen(TempName):
            # VB2PY (UntranslatedCode) On Error GoTo Error_Copy
            FileCopy(Name, TempName)
            # VB2PY (UntranslatedCode) On Error GoTo 0
            _fn_return_value = P01.Workbooks.Open(TempName, ReadOnly= True)
    M08.SafeChDriveAndDir(M08.GetWorkbookPath())
    # 18.01.24: Jürgen
    return _fn_return_value
    P01.MsgBox(M09.Get_Language_Str('Fehler beim kopieren der Datei') + vbCr + '  \'' + Name + '\' ' + M09.Get_Language_Str('nach') + vbCr + '  \'' + TempName + '\'', vbCritical, M09.Get_Language_Str('Fehler beim kopieren der alten Programm Generators'))
    M08.SafeChDriveAndDir(M08.GetWorkbookPath())
    # 18.01.24: Jürgen
    return _fn_return_value

def Import_from_Old_Version_CallBack(Do_Import, Import_FromAllSheets):
    global ImportWB
    #--------------------------------------------------------------------------------------------------
    Debug.Print('Import_from_Old_Version_CallBack(' + Do_Import + ', ' + Import_FromAllSheets + ')')
    if Do_Import:
        PGF_Name = M08.GetWorkbookPath() + '/Import_From_old_Prog.MLL_pgf'
        Res = proggen.M18_Save_Load.Save_Sheets_to_pgf(PGF_Name, Import_FromAllSheets, True)
        ImportWB.Close(Savechanges=False)
        P01.ThisWorkbook.Activate()
        if Res:
            Res = M18.Read_PGF(PGF_Name)
    else:
        ImportWB.Close(Savechanges=False)
    ImportWB = None

def Remove_Selection_in_Sheet(Sh):
    #----------------------------------------------------
    # if M28.Is_Data_Sheet(Sh) and Sh.Visible == xlSheetVisible:  # v1.01 (ersetzt)
    if M28.Is_Data_Sheet(Sh) and Sh.Visible in (xlSheetVisible, True):  # v1.01
        # 25.04.20: Added: And Sh.Visible = xlSheetVisible
        Sh.Select()
        # VB2PY (UntranslatedCode) On Error Resume Next
        # In case something else (Textbox, ...) has been selected
        # 07.10.20:
        if P01.Selection.Cells.Count > 1:
            P01.Cells(P01.Selection.Row(), P01.Selection.Column()).Select()
        # VB2PY (UntranslatedCode) On Error GoTo 0

def Remove_Selections_in_all_Data_Sheets():
    OldSheet = String()

    Sh = P01.Worksheet

    ScrUpd = Boolean()
    #------------------------------------------------
    ScrUpd = P01.Application.ScreenUpdating
    P01.Application.ScreenUpdating = False
    OldSheet = P01.ActiveSheet.Name
    for Sh in P01.sheets:
        Remove_Selection_in_Sheet(Sh)
    P01.Sheets(OldSheet).Select()
    P01.Application.ScreenUpdating = ScrUpd

def Test_Import_from_Old_Version():
    Import_from_Old_Version(( 'C:\\Users\\Jürgen\\Documents\\Arduino\\MobaLedLib\\Ver_3.3.2\\Prog_Generator_MobaLedLib_Old_4.xlsm' ))

def Test_Import_from_Old_Version2():
    Import_from_Old_Version()

def Import_from_Old_Version(OldProgGeneratorFilename=''):
    global ImportWB
    askUser = Boolean()

    DoImport = Boolean()
    # 19.01.24 Juergen add OldProgGeneratorFilename
    #-----------------------------------
    # 19.01.24 Juergen don't ask user to select filename if CTRL key is pressed (and OldProgGeneratorFilename given...)
    askUser = XLWA.GetAsyncKeyState(proggen.M24_Mouse_Insert_Pos.VK_CONTROL) == 0
    if askUser:
        DoImport = P01.MsgBox(M09.Get_Language_Str('Mit dem folgenden Dialog wird die alte Version des Prog_Generatos ausgewählt ' + 'von der die Daten importiert werden sollen.'), vbOKCancel, M09.Get_Language_Str('Import der Daten von alter Programm Version')) == vbOK
    else:
        DoImport = True
    if DoImport:
        ImportWB = Select_and_Open_Old_Version(OldProgGeneratorFilename)
        # 19.01.24: Juergen add OldProgGeneratorFilename
        if not ImportWB is None:
            P01.Application.Visible = True
            Remove_Selections_in_all_Data_Sheets()
            Import_Hide_Unhide.Start('Import_from_Old_Version_CallBack')

def Old_Version_exists():
    _fn_return_value = False
    Name = Variant()

    path = String()

    ActDir = String()
    #-----------------------------------------------
    ActDir = M30.FileName(PG.ThisWorkbook.Path)
    # path = M02.Get_MobaUserDir() + 'MobaLedLib_*'  # v1.03 (entfallen)
    path = M02a.Get_MobaUserDir() + 'MobaLedLib_*'  # v1.03
    Name = Dir(path, vbDirectory)
    while Name != '':
        if M30.FileName(Name) != ActDir:
            fn_return_value = True
            return fn_return_value
        Name = Dir()
    # Since Version 1.9.6 the data are stored in the directory "MobaLedlib" and use the prefix "Ver_"  ' 26.10.20:
    # path = M02.Get_MobaUserDir() + 'MobaLedLib/Ver_*'  # v1.03 (entfallen)
    path = M02a.Get_MobaUserDir() + 'MobaLedLib/Ver_*'  # v1.03
    Name = Dir(path, vbDirectory)
    while Name != '':
        if M30.FileName(Name) != ActDir:
            fn_return_value = True
            return fn_return_value
        Name = Dir()
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: CheckExisting - ByVal 
def Import_from_Old_Version_If_exists(CheckExisting, OldProgGeneratorFilename):
    # 12.11.21: Juergen make OldVersion check optional
    # 19.01.24: Juergen add OldProgGeneratorFilename
    #---------------------------------------------
    if CheckExisting == False or Old_Version_exists():
        if P01.MsgBox(M09.Get_Language_Str('Sollen die Daten aus der alten Programm Version importiert werden?' + vbCr + 'Dieser Schritt kann auch Später über die \'Optionen/Dateien\' durchgeführt werden.' + vbCr + vbCr + 'Daten jetzt importieren?'), vbQuestion + vbYesNo, M09.Get_Language_Str('Importieren von Daten aus alter Version')) == vbYes:
            Import_from_Old_Version(OldProgGeneratorFilename)

# VB2PY (UntranslatedCode) Option Explicit


# def Import_Data_Sheets_from_Excel_File(FileName):  # v1.04  # v1.05 (entfallen)
def Import_Data_Sheets_from_Excel_File(FileName, progress=None):  # v1.05: progress(Nr, Anzahl, Seitenname) wird vor jeder Seite gerufen
    """Importieren v. altem Prog. (Web, Issue 107): uebernimmt den kompletten Inhalt aller Daten-Tabellenblaetter der Prog_Generator-Datei FileName (.xlsm).
    Daten-Tabellenblaetter sind die Seiten mit der Seiten-ID DCC, Selectrix, CAN oder LNet (auch Kopien); 'Examples', Config, Languages usw. werden nicht gelesen.
    Eine gleichnamige Seite dieses Programms wird ersetzt, fehlt sie, wird sie als Kopie der Seite gleichen Typs angelegt.
    Rueckgabe: {"imported": [Namen], "created": [Namen], "skipped": [(Name, Grund)], "error": Text oder ""}"""
    import logging
    import openpyxl
    log = logging.getLogger('M17_Import_old_Data')
    result = {"imported": [], "created": [], "skipped": [], "error": ""}
    try:
        xl = openpyxl.load_workbook(FileName, data_only=True)
    except Exception as ex:  # noqa: BLE001
        log.exception('Import aus altem Programm: Datei nicht lesbar: %s', FileName)
        result["error"] = str(ex)
        return result
    page_ids = M02.AllData_PgIDs.split()
    old_sheets = []
    for name in xl.sheetnames:
        if name == 'Examples':
            continue
        page_id = xl[name].cell(M02.SH_VARS_ROW, M02.PAGE_ID_COL).value
        if page_id is not None and str(page_id) in page_ids:
            old_sheets.append((name, str(page_id)))
    if not old_sheets:
        result["error"] = "no data sheets"
        return result
    wb = PG.ThisWorkbook
    saved_wb, saved_name = getattr(wb, 'wb', None), getattr(wb, 'ws_filename', None)
    default_cache = (saved_wb, saved_name)  # v1.06: Zwischenspeicher mit der Vorlage (csv/Prog_Generator_MobaLedLib.xlsm), den das Anlegen einer neuen Seite braucht
    active_before = P01.ActiveSheet
    old_events = P01.Application.EnableEvents
    P01.Application.EnableEvents = False
    try:
        wb.wb, wb.ws_filename = xl, FileName                       # die schon gelesene Mappe nutzen (LoadSheetfromExcelWorkbook liest sonst noch einmal)
        # for name, page_id in old_sheets:  # v1.05 (entfallen)
        for nr, (name, page_id) in enumerate(old_sheets, 1):  # v1.05
            if progress is not None:  # v1.05
                try:  # v1.05
                    progress(nr, len(old_sheets), name)  # v1.05
                except Exception:  # noqa: BLE001  # v1.05: die Anzeige darf den Import nie abbrechen
                    log.exception('Import aus altem Programm: Fortschrittsanzeige')  # v1.05
            try:
                target = None
                for sh in wb.sheets:
                    if sh.Name == name:
                        target = sh
                        break
                if target is None:                                  # Kopie einer Seite (zum Beispiel DCC_2): als Kopie der Seite gleichen Typs anlegen
                    wb.wb, wb.ws_filename = default_cache  # v1.06: die Vorlage kommt aus dem Zwischenspeicher, nicht noch einmal aus der Datei
                    created_ok = getattr(M18, '__Copy_and_Clear_Sheet')(name, page_id)  # v1.06
                    default_cache = (wb.wb, wb.ws_filename)  # v1.06: falls die Vorlage jetzt neu gelesen wurde, merken
                    wb.wb, wb.ws_filename = xl, FileName  # v1.06
                    # if not getattr(M18, '__Copy_and_Clear_Sheet')(name, page_id):  # v1.06 (entfallen)
                    if not created_ok:  # v1.06
                        result["skipped"].append((name, "create"))
                        continue
                    for sh in wb.sheets:
                        if sh.Name == name:
                            target = sh
                            break
                    if target is None:
                        result["skipped"].append((name, "create"))
                        continue
                    result["created"].append(name)
                else:
                    own_id = str(target.Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL))
                    if own_id != page_id:                           # gleicher Name, anderer Typ: nicht ueberschreiben
                        result["skipped"].append((name, "type"))
                        continue
                target.Activate()
                target.clearData()
                wb.LoadSheetfromExcelWorkbook(target, FileName, target.fieldnames, sheetpropertydict_name=page_id)
                M25.Make_sure_that_Col_Variables_match(target)
                for Row in vbForRange(M02.FirstDat_Row, M30.LastUsedRowIn(target)):
                    s = target.Cells(Row, M25.Config__Col)
                    if s != '':
                        M27.FindMacro_and_Add_Icon_and_Name(s, Row, target)
                    M20.Update_TestButtons(Row)
                    M20.Update_StartValue(Row)
                M20.Format_Cells_to_Row(target.get_LastUsedRow() + M02.SPARE_ROWS)
                if name not in result["created"]:
                    result["imported"].append(name)
            except Exception:  # noqa: BLE001
                log.exception('Import aus altem Programm: Seite %s', name)
                result["skipped"].append((name, "error"))
        M20.Update_All_Start_LedNr()
    finally:
        wb.wb, wb.ws_filename = saved_wb, saved_name
        P01.Application.EnableEvents = old_events
        try:
            if active_before is not None:
                active_before.Activate()
                active_before.Redraw_table()
        except Exception:  # noqa: BLE001
            log.exception('Import aus altem Programm: Ausgangsseite')
    return result

