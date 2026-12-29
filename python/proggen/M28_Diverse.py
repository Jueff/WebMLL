# Datei-Version: 1.07 (2026-12-27) - M28_Diverse.py
# ----------------------------------------------------------------------------------------------
# Name:           M28_Diverse.py
# Path:           proggen/M28_Diverse.py
# Version:        1.07
# Last Update:    2026-12-27
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.07  2026-12-27  Taste losgelassen selbst erzeugen (GEN_BUTTON_RELEASE_COM) in den Hardware Optionen wählbar, Vorgabe GEN_AUTOMATIC (Get_Button_Release_Option)
#   1.06  2026-12-27  Issue 332: Replace_WLAN_Pico stellt Blaetter mit dem frueheren WLAN-Pico auf den normalen Pico um
#   1.05  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.04  2026-12-11  __Clear_COM_Port_Check: der Start macht die Anschluesse der Blaetter nicht mehr zu negativen Zahlen (Erbe des Excel-Programms: Anschluss je Sitzung neu abfragen). Der Geraetetyp wird stattdessen einmal je Blatt geprueft (M07_COM_Port 1.24). Zeilen mit '# v1.04'
#   1.00  2026-10-12  Stand der Umstellung (nicht erfasst)
#   1.01  2026-10-27  Is_PlatformIO: ist PlatformIO als Entwicklungsumgebung eingestellt?
#   1.02  2026-11-12  Excel-Programm 3.5.0L3: Support fuer den Arduino Nano Every (ATmega4809) entfernt (Jürgen, 09.11.26)
#   1.03  2026-11-17  Migrate_Config_to_Settings (einmalige Uebernahme der Werte der Seite Config); Neun Werte der Config-Seite (MinTime_House, MaxTime_House, DCC_Offset, Sim*) stehen in den Programm Einstellungen (SETTINGS_VARS); Get_*/Set_*_Config_Var lesen und schreiben sie dort
# ----------------------------------------------------------------------------------------------
# -*- coding: utf-8 -*-
#
#         Write header
#
# * Version: 1.21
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
import logging  # v1.06
import re  # v1.06

import ExcelAPI.XLA_Application as P01
import proggen.M25_Columns as M25
import proggen.M02_Public as M02
import proggen.M09_Language as M09
import proggen.M30_Tools as M30
import mlpyproggen.Prog_Generator as PG
import proggen.F00_mainbuttons as F00


"""--------------------------------------------------------------
UT-----------------------------
----------------------------
-------------------------------------------------------------------
 24.12.19:
 Bei Armin stürtzt das Programm beim starten in den beiden folgenden Zeilen ab:
   sh.Cells(FirstDat_Row, Descrip_Col).Select
   .Cells(LRow + 1, Descrip_Col).Select
 Siehe Mail vom 23.12.19.
 Bei ihm hat die
   sh.Select
 Zeile gefehlt.
 Als Work arround habe ich die "On Error.. " Zeilen eingebaut. Damut läuft es.
-----------------------------------------------------------------------------------
UT-----------------------------------------------------------------
-------------------------------------------------------------
------------------------------------------
------------------------------------------   04.03.22 Juergen
UT----------------------------------
-------------------------------------------------------------
--------------------------------------------------------------
--------------------------------------------------------------
--------------------------------------------------------------
--------------------------------------------------------------------
"""


# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Sh - ByVal 
def Is_Data_Sheet(Sh):
    _fn_return_value = False
    PageId = String()
    #--------------------------------------------------------------
    PageId = Sh.Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL)
    if PageId == '':
        return _fn_return_value
    # 07.10.21:
    _fn_return_value = ( InStr(M02.AllData_PgIDs, ' ' + PageId + ' ') > 0 )
    # 17.10.20: removed: And Sh.Name <> "Examples"
    # 07.08.20: Added: And Sh.Name <> "Examples"
    #Debug.Print "Is_Data_Sheet(" & sh.Name & ")=" & Is_Data_Sheet
    # Debug
    return _fn_return_value

def Test_Is_Data_Sheet():
    #UT-----------------------------
    Debug.Print(Is_Data_Sheet(P01.ThisWorkbook.Sheets('Start')))

def EnableAllButtons():
    Sh = Variant()
    #----------------------------
    # Enable all buttons in case they have been disabled by a crash
    for Sh in PG.ThisWorkbook.sheets:
        if Is_Data_Sheet(Sh):
            Sh.EnableDisableAllButtons(True)

def __Clear_COM_Port_Check(r, ReleaseMode):
    #-------------------------------------------------------------------
    # Set to a negativ number.
    _with0 = r
    # if not ReleaseMode and IsNumeric(_with0.Value):  # v1.04 (entfallen)
    #     _with0.Value = - Abs(P01.val(_with0.Value))  # v1.04 (entfallen)
    # else:  # v1.04 (entfallen)
    if True:  # v1.04: die Anschluesse im Blatt bleiben beim Start unveraendert
        #_with0.Value = 'COM?'
        #_with0.Value = F00.port_set_busy(_with0.Value)
        pass

def Clear_COM_Port_Check_and_Set_Cursor_in_all_Sheets(ReleaseMode):
    
    Skip_Scroll_Down = Boolean()
    # 25.12.19: Old: Clear_COM_Port_Check_ans_Set_Cursor_in_all_Sheets
    #-----------------------------------------------------------------------------------
    OldSh = P01.ActiveSheet
    if P01.ActiveSheet is None:
        # 29.10.19:
        Debug.Print('ActiveSheet Is Nothing in Clear_COM_Port_Check_and_Set_Cursor_in_all_Sheets')
        Debug.Print('Tritt beim ersten Start nach dem Download vom Internet auf (\'Geschützte Ansicht\')')
        Skip_Scroll_Down = True
    for Sh in PG.ThisWorkbook.sheets:
        if Is_Data_Sheet(Sh):
            _with1 = Sh
            M25.Make_sure_that_Col_Variables_match(Sh)
            __Clear_COM_Port_Check(_with1.Cells(M02.SH_VARS_ROW, M25.COMPort_COL), ReleaseMode)
            if Sh.Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL) != 'CAN':
                __Clear_COM_Port_Check(_with1.Cells(M02.SH_VARS_ROW, M25.COMPrtR_COL), ReleaseMode)
                if ReleaseMode:
                    _with1.CellDict[M02.SH_VARS_ROW, M25.R_UPLOD_COL] = 'R not Chk'
                # Right arduino software is not checked
            if not Skip_Scroll_Down:
                # 29.10.19:
                # VB2PY (UntranslatedCode) On Error Resume Next
                # 24.12.19: Problems with Office 365 ?
                Sh.Select()
                # 29.10.19:
                Sh.Cells(M02.FirstDat_Row, M25.Descrip_Col).Select()
                # Scroll to the top
                LRow = M30.LastFilledRowIn_ChkAll(Sh)
                _with1.Cells(LRow + 1, M25.Descrip_Col).Select()
                # Select the first empty row
                #While .Rows(LRow).EntireRow.Hidden                            ' 29.10.19: Disabled
                # 29.10.19: Disabled
                #   LRow = LRow + 1
                #Wend
                # VB2PY (UntranslatedCode) On Error GoTo 0
                # 24.12.19:
            # 12.10.21: Jürgen Clear errors
            #*HL for rngCell in Sh.UsedRange:
            #*HL     for i in vbForRange(1, 7):
            #*HL        pass #*HL rngCell.Errors.Item[i].Ignore = True
    if not OldSh is None:
        OldSh.Select()

def Test_Clear_COM_Port_Check_and_Set_Cursor_in_all_Sheets():
    #UT-----------------------------------------------------------------
    Clear_COM_Port_Check_and_Set_Cursor_in_all_Sheets(True)

def Is_PlatformIO():  # v1.01
    """PlatformIO ist als Entwicklungsumgebung eingestellt (Optionen, Entwicklungsumgebung): Dann gibt es keine Pruefung der ARDUINO IDE und ihrer Bibliotheken und Boards;
    der Sketchbook-Pfad ist der Python-Ordner (M02a.Get_Project_Dir)."""
    try:  # v1.01
        return Get_Bool_Config_Var("Use_PlatformIO") == True  # v1.01
    except Exception:  # v1.01
        return False  # v1.01


# Werte der Config-Seite, die in den Programm Einstellungen stehen (je Installation); alle anderen Namen kommen aus dem Blatt Config  # v1.03
SETTINGS_VARS = ("MinTime_House", "MaxTime_House", "DCC_Offset", "SimLedsX", "SimLedsY", "SimLedSize", "SimPosX", "SimPosY", "SimOffset")  # v1.03


def _settings_controller():  # v1.03
    try:  # v1.03
        return PG.ThisWorkbook.controller  # v1.03
    except Exception:                                      # noqa: BLE001  # v1.03
        return None  # v1.03


def _settings_value(Name):  # v1.03
    """(True, Wert) wenn der Name in den Programm Einstellungen steht (leer = ''), sonst (False, None)"""  # v1.03
    if Name not in SETTINGS_VARS:  # v1.03
        return False, None  # v1.03
    ctrl = _settings_controller()  # v1.03
    if ctrl is None:  # v1.03
        return False, None  # v1.03
    try:  # v1.03
        value = ctrl.getConfigData(Name)  # v1.03
    except Exception:                                      # noqa: BLE001  # v1.03
        return False, None  # v1.03
    return True, ("" if value is None else value)  # v1.03


SETTINGS_DEFAULTS = {"MinTime_House": "", "MaxTime_House": "", "DCC_Offset": "", "SimLedsX": 8, "SimLedsY": 8, "SimLedSize": 24, "SimPosX": 800, "SimPosY": 200, "SimOffset": 0}  # v1.03: Vorgaben wie auf der Seite Config


def Migrate_Config_to_Settings(ctrl, workbook):  # v1.03
    """Einmalig beim ersten Start: Werte, die jemand auf der Seite Config geaendert hat, in die Programm Einstellungen uebernehmen (Flag ConfigMigrated)."""  # v1.03
    if str(ctrl.ConfigData.data.get("ConfigMigrated", "")) == "1":  # v1.03
        return []  # v1.03
    taken = []  # v1.03
    for name in SETTINGS_VARS:  # v1.03
        try:  # v1.03
            raw = workbook.Sheets(M02.ConfigSheet).Range(name)  # v1.03
        except Exception:                                  # noqa: BLE001  # v1.03
            continue  # v1.03
        text = "" if raw is None else str(raw).strip()  # v1.03
        default = SETTINGS_DEFAULTS.get(name, "")  # v1.03
        if text == "" or text == str(default):  # v1.03
            continue  # v1.03
        number = P01.val(text)  # v1.03
        ctrl.setConfigData(name, int(number) if float(number) == int(number) else number)  # v1.03
        taken.append(name)  # v1.03
    ctrl.setConfigData("ConfigMigrated", "1")  # v1.03
    ctrl.SaveConfigData()  # v1.03
    return taken  # v1.03


def Get_Bool_Config_Var(Name):
    _fn_return_value = False
    #-------------------------------------------------------------
    # VB2PY (UntranslatedCode) On Error GoTo NotFound
    
    _with2 = PG.ThisWorkbook.Sheets(M02.ConfigSheet).Range(Name)
    conf_value = UCase(Left(Trim(_with2.Value), 1))
    # Languages (DE,  EN, NL,  FR,   IT, ES)
    #confsheet = PG.ThisWorkbook.Sheets(M02.ConfigSheet)
    #conf_value = confsheet.find_in_col_ret_col_val(Name,4,3,cache=True)
    if conf_value !=None:
        if (conf_value == '') or (conf_value == 'N') or (conf_value == 'G') or (conf_value == 'A') or (conf_value == '0'):
            _fn_return_value = False
            #            Nein No  geen aucun no  no
            # 14.05.20: Added "0"
            return _fn_return_value
        else:
            _fn_return_value = True
        #            Ja   Yes ja   oui   sì sì
    return _fn_return_value
    P01.MsgBox('Interner Fehler: Die Konfigurationsvariable \'' + Name + '\' wurde nicht im Sheet \'' + M02.ConfigSheet + '\' gefunden', vbCritical, 'Interner Fehler in Get_Bool_Config_Var')
    M30.EndProg()
    return _fn_return_value

# "Taste losgelassen" selbst erzeugen (GEN_BUTTON_RELEASE_COM): Einstellung -> Zusatz im Namen der fertigen Datei des DCC Arduino
BUTTON_RELEASE_SUFFIX = {1: '', 2: '.AUTOMATIC', 3: '.ON'}  # 1 = GEN_OFF, 2 = GEN_AUTOMATIC, 3 = GEN_ON
BUTTON_RELEASE_DEFAULT = 2


def Get_Button_Release_Option():
    """1 bis 3 wie oben; 0 = bei Selectrix und LNet: deren Programm kennt den Schalter nicht, dort erzeugt die LichtMaschine das Loslassen"""
    import proggen.M25_Columns as M25
    if str(M25.Page_ID) != 'DCC':
        return 0
    ctrl = _settings_controller()
    value = P01.val(ctrl.getConfigData('GEN_BUTTON_RELEASE_COM') or 0) if ctrl is not None else 0
    return int(value) if value in BUTTON_RELEASE_SUFFIX else BUTTON_RELEASE_DEFAULT


def Set_Button_Release_Option(value):
    ctrl = _settings_controller()
    if ctrl is not None:
        ctrl.setConfigData('GEN_BUTTON_RELEASE_COM', int(value))
        ctrl.SaveConfigData()


def Get_Num_Config_Var(Name):
    _ret = -1
    p_str = String()
    #------------------------------------------
    # VB2PY (UntranslatedCode) On Error GoTo NotFound
    p_str = PG.ThisWorkbook.Sheets(M02.ConfigSheet).Range(Name)
    
    #confsheet = PG.ThisWorkbook.Sheets(M02.ConfigSheet)
    #Str = confsheet.find_in_col_ret_col_val(Name,4,3,cache=True)    
    if p_str:
        if IsNumeric(p_str):
            _ret = P01.val(p_str)
        else:
            _ret = - 1
        return _ret
    else:
        P01.MsgBox('Interner Fehler: Die Konfigurationsvariable \'' + Name + '\' wurde nicht im Sheet \'' + M02.ConfigSheet + '\' gefunden', vbCritical, 'Interner Fehler in Get_Num_Config_Var')
        M30.EndProg()
        return _ret
    
"""------------------------------------------   04.03.22 Juergen"""


def Get_Num_Config_Var_Range(Name, Min, Max, Default=0):
    fn_return_value = None
    p_str = String()
    #------------------------------------------
    # VB2PY (UntranslatedCode) On Error GoTo NotFound
    try:
        
        found, value = _settings_value(Name)  # v1.03: Wert aus den Programm Einstellungen (leer = Vorgabe)
        if found:  # v1.03
            if str(value).strip() == "":  # v1.03
                return max(Min, min(Max, Default))  # v1.03
        else:  # v1.03
            value = PG.ThisWorkbook.Sheets(M02.ConfigSheet).Range(Name)  # v1.03
        if value != None:
            fn_return_value = P01.val(value)
        else:
            fn_return_value = Default
        if fn_return_value < Min:
            fn_return_value = Min
        if fn_return_value> Max:
            fn_return_value = Max
        return fn_return_value
    except:
        
        P01.MsgBox('Interner Fehler: Die Konfigurationsvariable \'' + Name + '\' wurde nicht im Sheet \'' + M02.ConfigSheet + '\' gefunden', vbCritical, 'Interner Fehler in Get_Num_Config_Var')
        M30.EndProg()
        return fn_return_value



def __TestGet_Bool_Config_Var():
    #UT----------------------------------
    Debug.Print('Get_Bool_Config_Var=' + Get_Bool_Config_Var('Lib_Installed_other'))

def Set_Bool_Config_Var(Name, val):
    #-------------------------------------------------------------
    # VB2PY (UntranslatedCode) On Error GoTo NotFound
    _with3 = PG.ThisWorkbook.Sheets(M02.ConfigSheet).Range(Name)
    #if val:
    #    val_str = M09.Get_Language_Str('Ja')
    #else:
    #    val_str = M09.Get_Language_Str('Nein')    
    #confsheet = PG.ThisWorkbook.Sheets(M02.ConfigSheet)
    #if confsheet.find_in_col_set_col_val(Name,4,3,val_str,cache=True):
    #    return True
    #else:
    if _with3!=None:    
        if val:
            _with3.Value = M09.Get_Language_Str('Ja')
        else:
            _with3.Value = M09.Get_Language_Str('Nein')
        return
    else:
        P01.MsgBox('Interner Fehler: Die Konfigurationsvariable \'' + Name + '\' wurde nicht im Sheet \'' + M02.ConfigSheet + '\' gefunden', vbCritical, 'Interner Fehler in Set_Bool_Config_Var')
        M30.EndProg()
    return

def Get_String_Config_Var(Name):
    _ret = ""
    Debug.Print("Get_String_Config_Var: %s",Name)
    #--------------------------------------------------------------
    # VB2PY (UntranslatedCode) On Error GoTo NotFound
    found, value = _settings_value(Name)  # v1.03
    if found:  # v1.03
        return str(value)  # v1.03
    _ret = PG.ThisWorkbook.Sheets(M02.ConfigSheet).Range(Name)
    if _ret!=None:
        return str(_ret)
    #confsheet = PG.ThisWorkbook.Sheets(M02.ConfigSheet)
    #conf_value = confsheet.find_in_col_ret_col_val(Name,4,3,cache=True)    
    #if conf_value!=None:
    #    return conf_value
    else:
        P01.MsgBox('Interner Fehler: Die Konfigurationsvariable \'' + Name + '\' wurde nicht im Sheet \'' + M02.ConfigSheet + '\' gefunden', vbCritical, 'Interner Fehler in Get_String_Config_Var')
        M30.EndProg()
    return _ret

def Set_String_Config_Var(Name, val):
    #--------------------------------------------------------------
    # VB2PY (UntranslatedCode) On Error GoTo NotFound
    if Name in SETTINGS_VARS and _settings_controller() is not None:  # v1.03: in die Programm Einstellungen schreiben (zum Beispiel die Fensterposition des Simulators)
        ctrl = _settings_controller()  # v1.03
        try:  # v1.03
            number = P01.val(val) if str(val).strip() != "" else ""  # v1.03
            ctrl.setConfigData(Name, int(number) if number != "" and float(number) == int(number) else number)  # v1.03
            ctrl.SaveConfigData()  # v1.03
        except Exception:                                  # noqa: BLE001  # v1.03
            Debug.Print("Set_String_Config_Var: Einstellung %s nicht gesichert" % Name)  # v1.03
        return  # v1.03
    try:
        PG.ThisWorkbook.Sheets(M02.ConfigSheet).Range(Name).Value=val
    #confsheet = PG.ThisWorkbook.Sheets(M02.ConfigSheet)
    #if confsheet.find_in_col_set_col_val(Name,4,3,val,cache=True):
    #    return True
    except:  
        P01.MsgBox('Interner Fehler: Die Konfigurationsvariable \'' + Name + '\' wurde nicht im Sheet \'' + M02.ConfigSheet + '\' gefunden', vbCritical, 'Interner Fehler in Set_String_Config_Var')
        #test M30.EndProg()

def Get_Old_Board(LeftArduino):
    _ret = ""
    Col = Integer()

    BuildOpt = String()
    # 04.05.20: Extracted from Get_Arduino_Typ()
    #--------------------------------------------------------------
    if LeftArduino:
        Col = M25.BUILDOP_COL
    else:
        Col = M25.BUILDOpRCOL
    BuildOpt = P01.Cells(M02.SH_VARS_ROW, Col)
    if InStr(BuildOpt, M02.BOARD_NANO_OLD) > 0:
        _ret = M02.BOARD_NANO_OLD
    elif InStr(BuildOpt, M02.BOARD_UNO_NORM) > 0:
        _ret = M02.BOARD_UNO_NORM
    elif InStr(BuildOpt, M02.BOARD_NANO_FULL) > 0:
        _ret = M02.BOARD_NANO_FULL
        # 28.10.20: Jürgen
    elif InStr(BuildOpt, M02.BOARD_NANO_NEW) > 0:
        _ret = M02.BOARD_NANO_NEW
    return _ret

def Change_Board_Typ(LeftArduino, NewBrd):
    Col = int()

    Brd = Integer()

    BuildOpt = String()

    Old_Board = String()
    #--------------------------------------------------------------------
    #  If Disable_Set_Arduino_Typ Then Exit Sub
    if LeftArduino:
        Col = M25.BUILDOP_COL
        Brd = 0
    else:
        Col = M25.BUILDOpRCOL
        Brd = 1
    Old_Board = Get_Old_Board(LeftArduino)
    BuildOpt = P01.Cells(M02.SH_VARS_ROW, Col)
    if Old_Board == '':
        BuildOpt = NewBrd
        # & " " & BuildOpt               28.10.20: Jürgen: Disabled "& " " & BuildOpt"
    else:
        BuildOpt = Replace(BuildOpt, Old_Board, NewBrd)
    P01.CellDict[M02.SH_VARS_ROW, Col] = Trim(BuildOpt)

def Replace_WLAN_Pico(Sheets):  # v1.06
    """Blaetter, die fuer den frueheren WLAN-Pico eingestellt sind (Build Optionen mit WLAN=..., Anschluss 'IP:...'), auf den normalen Pico am USB umstellen und einmal darauf hinweisen.
    Aufruf nach dem Laden einer Datei. Gibt die Namen der umgestellten Blaetter zurueck."""
    Names = []
    for Sh in Sheets:
        if not Is_Data_Sheet(Sh):
            continue
        M25.Make_sure_that_Col_Variables_match(Sh)
        Port = Sh.Cells(M02.SH_VARS_ROW, M25.COMPort_COL)
        BuildOpt = Sh.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL)
        OldOpt = str(BuildOpt.Value or '')
        IsWlan = 'WLAN=' in OldOpt
        IsIP = str(Port.Value or '').strip().lstrip('*').upper().startswith('IP:')
        if not IsWlan and not IsIP:
            continue
        if IsWlan:
            BuildOpt.Value = re.sub(r'[,: ]?WLAN=\w*', '', OldOpt)
        if IsIP:
            Port.Value = 'COM?'
        Names.append(Sh.Name)
    if P01.ActiveSheet is not None:
        M25.Make_sure_that_Col_Variables_match(P01.ActiveSheet)
    if Names:
        from _web.web_i18n import tr
        logging.getLogger(__name__).info('WLAN-Pico entfallen, umgestellt: %s', Names)
        P01.MsgBox(tr('Der Pico über WLAN wird nicht mehr unterstützt. Diese Blätter wurden auf den Raspberry Pico am USB-Anschluss umgestellt: {names}. Bitte wählen Sie den Anschluss in den Hardware Optionen neu.', names=', '.join(Names)), vbInformation, tr('Pico über WLAN'))
    return Names

def Is_Named_Range(rng):
    _ret = False
    # VB2PY (UntranslatedCode) On Error Resume Next
    _ret = rng.Name.Name != ''
    return _ret

# VB2PY (UntranslatedCode) Option Explicit
