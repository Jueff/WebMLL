# Datei-Version: 1.14 (2026-12-30) - M38_Extensions.py
# ----------------------------------------------------------------------------------------------
# Name:           M38_Extensions.py
# Path:           proggen/M38_Extensions.py
# Version:        1.14
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.14  2026-12-30  Issue 534 (5.3): Meldung bei fehlerhafter Erweiterung stürzt nicht mehr ab, Issue 524: Name in der platformio.ini nur mit erlaubten Zeichen. Zeilen mit '# v1.14'
#   1.00  2026-10-12  Stand der Umstellung (nicht erfasst)
#   1.01  2026-10-21  Extensions-Schnittstelle V2: MinimumMobaLedLibVersion aus der JSON-Datei, #define USE_EXTENSIONS_V2 ab Mindestversion 3.5.0 (Version K des Excel-Programms)
#   1.02  2026-11-03  Header: #include nur der benutzten Extensions (wie im VBA-Original), nicht aller installierten; unter PlatformIO fehlten die nicht benutzten in platformio.ini: fatal error P_ScheduleDuoMLX.h
#   1.03  2026-11-04  Extensions: Makros mit dem Namen eines schon vorhandenen Makros (eingebaut oder einer anderen Erweiterung) werden abgewiesen, mit Meldung (vorher standen sie doppelt in der Liste)
#   1.04  2026-11-18  Extensions ein-/ausschaltbar (headless_extensions): ausgeschaltete bekannte Extensions werden nicht geladen, eingeschaltete aus dem Cache (Datenordner) kommen zu libraries dazu
#   1.05  2026-11-18  MobaLedLib.properties wird tolerant gelesen (HE.load_properties): Dateien der Extensions mit Schluesseln ohne Anfuehrungszeichen oder fehlendem Komma (wie im Excel-Programm) werden akzeptiert
#   1.06  2026-11-18  platformio.ini: Erweiterungen koennen Bibliotheken mit fester Version vorgeben (lib_deps in extensions_known.json), z.B. IRremote 4.x fuer InfraredMLX (mit IRremote 5.0 uebersetzt der Pico nicht, Issue 6)
#   1.07  2026-11-19  platformio.ini: Pfad der Erweiterung ist der Ordner, nicht die Datei MobaLedLib.properties (unter Windows griff das Entfernen mit '/' nicht; Rueckmeldung Juergen, Issue 6); Einbindung mit symlink:// wie bei MobaLedLib, wo Verknuepfungen erlaubt sind
#   1.08  2026-12-13  Simulator: Extensions, Cache, Compiler-Anbindung (Pull Request, siehe Beschreibung)
#   1.09  2026-12-13  Simulator: Namen aus #ifdef/#if defined der Extension-Header an sim_ext_gen weitergeben (z.B. _PeterDebug)
#   1.10  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.11  2026-12-24  Version 6.65 (Issue 241, Schritt C): Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt
#   1.12  2026-12-27  ESP32/Pico mit Konfigurationsdatei (schnelles Update): Zahlen und Kanal-Namen (Var1, SI_1) in den Konstruktoraufrufen der Extensions stehen in der Konfigurationsdatei (Tabelle Ext_Par_Tab, Makro SETUP_EXTENSIONS), eine Änderung braucht kein neues Programm; alle anderen Argumente bleiben im Programm; ein Name, der keine Zahl von 0 bis 65535 ist, ist ein Übersetzungsfehler der Tabelle (Rückfall auf feste Werte). Ohne Konfigurationsdatei unverändert. Zeilen mit '# v1.12'
#   1.13  2026-12-28  Issue 403: RemoveExistingExtensions entfernt alle Extensions und nur diese (vorher jede zweite, dafür das Makro Pattern). Zeilen mit '# v1.13'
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
import proggen.M25_Columns as M25
import proggen.M27_Sheet_Icons as M27
import proggen.M28_Diverse as M28
import proggen.M30_Tools as M30
import proggen.M31_Sound as M31
import proggen.M33_WebApi as M33
import proggen.M37_Inst_Libraries as M37
import proggen.M60_CheckColors as M60
import proggen.M70_Exp_Libraries as M70
import proggen.M80_Create_Multiplexer as M80
import proggen.clsExtension as clsext
import headless.headless_extensions as HE  # v1.04
import simulator_linux.sim_ext_gen as SEG  # v1.08: sim_extensions.cpp fuer den Simulator
import logging as _logging  # v1.03
import os  # v1.06
import re  # v1.12
import headless.headless_dyn_config as DC  # v1.12: EXT_SECTION, MAX_EXT_PAR
import headless.headless_macro_edit as ME  # v1.12: parse_call (Aufruf zerlegen)

import mlpyproggen.Prog_Generator as PG

import ExcelAPI.XLA_Application as P01

from ExcelAPI.XLC_Excel_Consts import *

from vb2py.vbfunctions import *
from vb2py.vbdebug import *

# ******************************
# *                            *
# *       M38_Extensions       *
# *                            *
# ******************************

Extensions = []
ExtensionKey = 'EX.'
__ExtensionsActive = {}
__ExtensionLines = {}
JSONData = {} 


class clsExtensionConstructor:
    
    def __init__(self):
        self.Arguments = []
        self.TypeName = ""
        self.LEDs = ""
        self.InCnt = 0
        self.OutCnt = 0
        self.Texts = {}
        

class clsExtensionParameter:
    def __init__(self):
        self.Name = ""
        self.TypeName = ""
        self.Min = 0
        self.Max = 0
        self.Default = 0
        self.Texts = {}
    
class clsExtensionMacro:
    def __init__(self):
        self.Name = ""
        self.Typ = "" # pyMLL specific
        self.Group = "" # pyMLL specific
        self.MacroString = "" # pyMLL specific
        self.Arguments = []
        self.TypeName = ""
        self.LEDs = ""
        self.InCnt = 0
        self.OutCnt = 0
        self.Texts = {}


def Load_Extensions():
    global Extensions
    
    OldEvents = Variant()

    ParamSheet = Variant()

    MacroSheet = Variant()

    Extension = clsext.clsExtension()

    Macro = clsExtensionMacro()

    Parameter = clsExtensionParameter()

    Constructor = clsExtensionConstructor()

    Argument = Variant()

    MacroRow = Integer()

    ParamRow = Integer()

    MacroStr = String()
    __CollectExtensions()
    RemoveExistingExtensions()
    OldEvents = P01.Application.EnableEvents
    P01.Application.EnableEvents = False
    ParamSheet = PG.ThisWorkbook.Sheets(M02.PAR_DESCR_SH)
    MacroSheet = PG.ThisWorkbook.Sheets(M02.LIBMACROS_SH)
    MacroRow = M30.LastUsedRowIn(MacroSheet) + 1
    ParamRow = M30.LastUsedRowIn(ParamSheet) + 1
    KnownNames, KnownFinds = __ExistingMacroNames(MacroSheet)  # v1.03
    SkippedMacros = []  # v1.03
    for Extension in Extensions:
        for Constructor in Extension.Constructors:
            # TODO translate
            MacroStr = ''
            for Argument in Constructor.Arguments:
                if MacroStr != '':
                    MacroStr = MacroStr + ', '
                # fully qualify the argument name if argument is defined withon the plugin
                if Extension.IsExtensionParameter(Argument):
                    MacroStr = MacroStr + ExtensionKey + Extension.Name + '.'
                MacroStr = MacroStr + Argument
            MacroStr = ExtensionKey + Constructor.TypeName + '(' + MacroStr + ')'
            MacroSheet.CellDict[MacroRow, M02.SM_Typ___COL] = 'EX.Constructor'
            MacroSheet.CellDict[MacroRow, M02.SM_Pic_N_COL] = 'Puzzle | IDE'
            MacroSheet.CellDict[MacroRow, M02.SM_LEDS__COL] = Constructor.LEDs
            MacroSheet.CellDict[MacroRow, M02.SM_InCnt_COL] = Constructor.InCnt
            MacroSheet.CellDict[MacroRow, M02.SM_OutCntCOL] = Constructor.OutCnt
            MacroSheet.CellDict[MacroRow, M02.SM_Macro_COL] = MacroStr
            MacroSheet.CellDict[MacroRow, M02.SM_FindN_COL] = ExtensionKey + Constructor.TypeName + '('
            MacroSheet.CellDict[MacroRow, M02.SM_Name__COL] = ExtensionKey + Constructor.TypeName
            MacroSheet.CellDict[MacroRow, M02.SM_Group_COL] = 'Erweiterungen'
            MacroSheet.CellDict[MacroRow, M02.SM_LName_COL] = Constructor.Texts.get('DisplayName')
            MacroSheet.CellDict[MacroRow, M02.SM_ShrtD_COL] = Constructor.Texts.get('ShortDescription')
            MacroSheet.CellDict[MacroRow, M02.SM_DetailCOL] = Constructor.Texts.get('DetailedDescription')
            MacroRow = MacroRow + 1
        for Parameter in Extension.Parameters:
            parname = 'EX.' + Extension.Name + '.' + Parameter.Name
            ParamSheet.CellDict[ParamRow, M10.ParName_COL] = parname
            ParamSheet.CellDict[ParamRow, M10.ParType_COL] = Parameter.TypeName
            ParamSheet.CellDict[ParamRow, M10.Par_Min_COL] = Parameter.Min
            ParamSheet.CellDict[ParamRow, M10.Par_Max_COL] = Parameter.Max
            ParamSheet.CellDict[ParamRow, M10.Par_Def_COL] = Parameter.Default
            ParamSheet.CellDict[ParamRow, M10.Par_Opt_COL] = Parameter.Options
            ParamSheet.CellDict[ParamRow, M10.ParInTx_COL] = Parameter.Texts.get('DisplayName')
            ParamSheet.CellDict[ParamRow, M10.ParHint_COL] = Parameter.Texts.get('ShortDescription')
            ParamRow = ParamRow + 1
        for Macro in Extension.Macros:
            # TODO translate
            if Macro.MacroString == "":  # pyMLL specific
                MacroStr = ''
                for Argument in Macro.Arguments:
                    # if ".#" in Argument:
                        # Argument = "#" + Argument
                    if MacroStr != '':
                        MacroStr = MacroStr + ','
                    MacroStr = MacroStr + Argument
                if MacroStr == '':
                    MacroStr = Macro.Name
                    FindName = Macro.Name
                else:
                    MacroStr = Macro.Name + '(' + MacroStr + ')'
                    FindName = Macro.Name + "("
            else:
                MacroStr = Macro.MacroString
                FindName = Macro.Name + "("
            if Macro.Typ == "": # pyMLL specific
                Macro.Typ = 'EX.Macro.' + str(Extension.Id)
            if Macro.Group == "": # pyMLL specific
                Macro.Group = 'Erweiterungen'
        
            Owner = __MacroConflict(KnownNames, KnownFinds, Macro.Name, FindName)  # v1.03
            if Owner is not None:  # v1.03: Name oder Suchname gibt es schon: das Makro der Erweiterung wird nicht eingetragen
                SkippedMacros.append((Extension.Name, Macro.Name, Owner))  # v1.03
                continue  # v1.03
            __RegisterMacro(KnownNames, KnownFinds, Macro.Name, FindName, "Erweiterung " + str(Extension.Name))  # v1.03
            MacroSheet.CellDict[MacroRow, M02.SM_Typ___COL] = Macro.Typ # EX.Macro.' + str(Extension.Id)
            MacroSheet.CellDict[MacroRow, M02.SM_Pic_N_COL] = 'Puzzle | IDE'
            MacroSheet.CellDict[MacroRow, M02.SM_LEDS__COL] = Macro.LEDs
            MacroSheet.CellDict[MacroRow, M02.SM_InCnt_COL] = Macro.InCnt
            MacroSheet.CellDict[MacroRow, M02.SM_OutCntCOL] = Macro.OutCnt
            MacroSheet.CellDict[MacroRow, M02.SM_Macro_COL] = MacroStr
            MacroSheet.CellDict[MacroRow, M02.SM_FindN_COL] = FindName
            
            MacroSheet.CellDict[MacroRow, M02.SM_Name__COL] = Macro.Name
            MacroSheet.CellDict[MacroRow, M02.SM_Group_COL] = Macro.Group
            MacroSheet.CellDict[MacroRow, M02.SM_LName_COL] = Macro.Texts.get('DisplayName')
            MacroSheet.CellDict[MacroRow, M02.SM_ShrtD_COL] = Macro.Texts.get('ShortDescription')
            MacroSheet.CellDict[MacroRow, M02.SM_DetailCOL] = Macro.Texts.get('DetailedDescription')
            MacroRow = MacroRow + 1
    __ReportSkippedMacros(SkippedMacros)  # v1.03
    P01.Application.EnableEvents = OldEvents
    
_ReportedConflicts = set()  # v1.03: Meldungen nur einmal je Erweiterung und Makro

def __ExistingMacroNames(MacroSheet):  # v1.03
    """Namen und Suchnamen der Makros, die schon in der Liste stehen (klein geschrieben): Wert '' = eingebaut"""
    Names = {}
    Finds = {}
    for r in range(M02.SM_DIALOGDATA_ROW1, M30.LastUsedRowIn(MacroSheet) + 1):
        Name = str(MacroSheet.Cells(r, M02.SM_Name__COL).Value or '').strip().lower()
        Find = str(MacroSheet.Cells(r, M02.SM_FindN_COL).Value or '').strip().lower()
        if Name != '':
            Names.setdefault(Name, '')
        if Find != '':
            Finds.setdefault(Find, '')
    return Names, Finds

def __MacroConflict(Names, Finds, MacroName, FindName):  # v1.03
    """None, wenn der Name und der Suchname noch frei sind, sonst wem sie gehoeren ('' = eingebautes Makro, sonst 'Erweiterung <Name>')"""
    Key = str(MacroName or '').strip().lower()
    FindKey = str(FindName or '').strip().lower()
    if Key != '' and Key in Names:
        return Names[Key]
    if FindKey != '' and FindKey in Finds:
        return Finds[FindKey]
    return None

def __RegisterMacro(Names, Finds, MacroName, FindName, Owner):  # v1.03
    Key = str(MacroName or '').strip().lower()
    FindKey = str(FindName or '').strip().lower()
    if Key != '':
        Names.setdefault(Key, Owner)
    if FindKey != '':
        Finds.setdefault(FindKey, Owner)

def __ReportSkippedMacros(SkippedMacros):  # v1.03
    """Meldung (und Eintrag im Protokoll) zu den abgewiesenen Makros; jede nur einmal je Programmlauf"""
    Lines = []
    for ExtName, MacroName, Owner in SkippedMacros:
        _logging.getLogger(__name__).warning("Extension '%s': Makro '%s' wird ignoriert, es gibt es schon (%s)", ExtName, MacroName, Owner or 'eingebaut')
        if (ExtName, MacroName) in _ReportedConflicts:
            continue
        _ReportedConflicts.add((ExtName, MacroName))
        if Owner == '':
            Text = M09.Get_Language_Str("Das Makro '#2#' der Erweiterung '#1#' ist schon eingebaut und wird ignoriert.")
        else:
            Text = M09.Get_Language_Str("Das Makro '#2#' der Erweiterung '#1#' ist schon in der '#3#' definiert und wird ignoriert.")
            Text = Replace(Text, '#3#', str(Owner))
        Lines.append(Replace(Replace(Text, '#1#', str(ExtName)), '#2#', str(MacroName)))
    if len(Lines) > 0:
        P01.MsgBox(str(vbCrLf).join(Lines) + vbCrLf + vbCrLf + M09.Get_Language_Str('Bitte die Erweiterung (Ordner im Ordner libraries) umbenennen oder entfernen.'), vbExclamation, 'MobaLedLib Extensions')

def ConvertFastbuild():
    # 04.11.23: Juergen:
    return #*HL
    ConvertToCrLf(M08.GetWorkbookPath() + '/' + M02.Ino_Dir_LED + 'fastbuild.cmd')
    ConvertToCrLf(M08.GetWorkbookPath() + '/' + M02.Ino_Dir_LED + 'fastbuild2.cmd') # 23.01.25: Juergen:

def ConvertToCrLf(fileName):
    fso = Variant()

    objTextFile = Variant()

    content = String()

    newContent = String()
    # 04.11.23: Juergen:
    fso = CreateObject('Scripting.FileSystemObject')
    objTextFile = fso.OpenTextFile(fileName, 1)
    content = objTextFile.ReadAll
    objTextFile.Close()
    newContent = Replace(content, vbLf, vbCrLf)
    newContent = Replace(newContent, vbCr + vbCr, vbCr)
    if newContent != content:
        objTextFile = fso.OpenTextFile(fileName, 2)
        objTextFile.Write(newContent)
        objTextFile.Close()

def __SimulatorCapable(JSONData):  # v1.08
    value = JSONData.get('simulator', False)  # v1.08
    return value is True or str(value).strip().lower() in ('true', '1', 'ja', 'yes')  # v1.08


def __CollectExtensions():
    global Extensions
    #return #*HL
    
    oFSO = Variant()

    DirName = Variant()

    Id = Integer()

    Libs = Collection()
    Extensions = []
    #oFSO = CreateObject('Scripting.FileSystemObject')
    if not M37.CheckArduinoHomeDir():
        return
    Libs = Collection()
    
    DirName = Dir(M02.Sketchbook_Path + '/libraries/*', vbDirectory)
    while DirName != '':
        if DirName != '.' and DirName != '..':
            if os.path.isdir(M02.Sketchbook_Path + '/libraries/' + DirName):
                if os.path.isfile(M02.Sketchbook_Path + '/libraries/' + DirName + '/MobaLedLib.properties'):
                        Libs.Add(M02.Sketchbook_Path + '/libraries/' + DirName + '/MobaLedLib.properties')
        DirName = Dir()
    for CachedProps in HE.cached_properties():  # v1.04: eingeschaltete Extensions, die nicht im Paket liegen, sondern im Datenordner
        if CachedProps not in Libs:  # v1.04
            Libs.Add(CachedProps)  # v1.04
                    
    # workbookpath =  M08.GetWorkbookPath()
    # DirName = Dir(workbookpath + '/libraries/*', vbDirectory)
    # while DirName != '':
        # if DirName != '.' and DirName != '..':
            # if os.path.isdir(workbookpath + '/libraries/' + DirName):
                # if os.path.isfile(M02.Sketchbook_Path + '/libraries/' + DirName + '/MobaLedLib.properties'):
                    # Libs.Add(workbookpath + '/libraries/' + DirName + '/MobaLedLib.properties')
        # DirName = Dir()

    Id = 1
    for DirName in Libs:
        try:
            Message = ""
            LibName = DirName
            JSONData = {}
            # VB2PY (UntranslatedCode) On Error Resume Next
            JSONData = HE.load_properties(LibName)  # v1.05: tolerant (Extensions sind oft kein strenges JSON)
            if JSONData is None:  # v1.05
                JSONData = M33.ParseJSONFile(LibName)  # v1.05
            # VB2PY (UntranslatedCode) On Error GoTo 0
            if JSONData != {} and not HE.is_enabled(os.path.basename(os.path.dirname(LibName))):  # v1.05: ausgeschaltete bekannte Extension (Schluessel = Ordnername)
                continue  # v1.04
            if JSONData != {}:
                Extension = clsext.clsExtension()
                Extension.Platforms = JSONData.get('platforms', [])
                Extension.Name = JSONData.get('id')
                Extension.Path = os.path.dirname(LibName) if os.path.basename(LibName) == 'MobaLedLib.properties' else LibName  # v1.07: Ordner der Erweiterung
                Extension.Includes = JSONData.get('includes')
                Extension.MacroIncludes = JSONData.get('macroIncludes')
                Extension.MinimumMobaLedLibVersion = JSONData.get('minimumMobaLedLibVersion', '')                # Version K: Extensions-Schnittstelle V2  # v1.01
                Extension.Simulator = __SimulatorCapable(JSONData)  # v1.08: fehlt die Angabe, ist die Extension nicht simulatortauglich
                typeslist = JSONData.get("types", [])
                #for Index in __ToIndexList('obj.types(#).TypeName'):
                for Index in range(0, len(typeslist)):
                    ctr = clsExtensionConstructor()
                    typedata = typeslist[Index]
                    ctr.TypeName = typedata.get('TypeName')
                    ctr.LEDs = typedata.get('LEDs')
                    ctr.InCnt = typedata.get('InCount')
                    ctr.OutCnt = typedata.get('OutCnt')
                    ctr.Texts['DisplayName'] = typedata.get('DisplayName')
                    ctr.Texts['ShortDescription'] = typedata.get('ShortDescription')
                    ctr.Texts['DetailedDescription'] = typedata.get('DetailedDescription')
                    ctr.Arguments = typedata.get('Arguments', [])  # Arguments for pyMobaLedLib with "#"-support
                    Extension.Constructors.append(ctr)
                macroslist = JSONData.get("macros", [])   
                for Index in range(0, len(macroslist)):
                    mac = clsExtensionMacro()
                    macrodata = macroslist[Index]
                    mac.Name = macrodata.get('Macro', "")
                    mac.Typ = macrodata.get('Type', "") # pyMLL specific
                    mac.Group = macrodata.get('Group', "") # pyMLL specific
                    mac.LEDs = macrodata.get('LEDs')
                    mac.InCnt = macrodata.get('InCount')
                    mac.Texts['DisplayName'] = macrodata.get('DisplayName')
                    mac.Texts['ShortDescription'] = macrodata.get('ShortDescription')
                    mac.Texts['DetailedDescription'] = macrodata.get('DetailedDescription')
                    mac.Arguments = macrodata.get('Arguments')
                    Extension.Macros.append(mac)
                parlist =  JSONData.get("parameters", [])
                for Index in range(0, len(parlist)):
                    par = clsExtensionParameter()
                    pardata = parlist[Index]
                    par.Name = pardata.get('ParameterName')
                    par.TypeName = pardata.get('Type')
                    par.Min = pardata.get('Min')
                    par.Max = pardata.get('Max')
                    par.Default = pardata.get('Default')
                    par.Options = pardata.get('Options')
                    par.Texts['DisplayName'] = pardata.get('DisplayName')
                    par.Texts['ShortDescription'] = pardata.get('ShortDescription')
                    Extension.Parameters.append(par)
                if Message == '':
                    Extension.Id = Id
                    Extensions.append(Extension)
                    Id = Id + 1
            else:
                P01.MsgBox(Replace('Extension \'#1#\' load error', '#1#', DirName) + vbCrLf + Message, vbExclamation, 'MobaLedLib Extensions')
        except BaseException as ex:
            logging.debug(ex, exc_info=True) 
            # Message = ex  # v1.14 (entfallen)
            Message = str(ex)  # v1.14
            P01.MsgBox(Replace('Extension \'#1#\' load error', '#1#', DirName) + vbCrLf + Message, vbExclamation, 'MobaLedLib Extensions')

def __ToList(Pattern):
    fn_return_value = None
    search = String()

    cnt = Integer()
    cnt = 0
    fn_return_value = Collection()
    while 1:
        search = Replace(Pattern, '#', cnt)
        if not JSONData.Exists(search):
            break
        fn_return_value.Add(JSONData(search))
        cnt = cnt + 1
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Index - ByVal 
def __GetDataAtIndex(Pattern, Index):
    fn_return_value = None
    search = String()
    fn_return_value = ''
    search = Replace(Pattern, '#', Index)
    if not __JSONData.Exists(search):
        return fn_return_value
    fn_return_value = __JSONData(search)
    return fn_return_value

def __ToIndexList(Pattern):
    fn_return_value = None
    search = String()

    cnt = Integer()
    cnt = 0
    fn_return_value = Collection()
    while 1:
        search = Replace(Pattern, '#', cnt)
        if not __JSONData.Exists(search):
            break
        fn_return_value.Add(cnt)
        cnt = cnt + 1
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Id - ByVal 
def GetExtension(Id):
    fn_return_value = None
    Extension = Variant()
    for Extension in Extensions:
        if Extension.Id == Id:
            fn_return_value = Extension
            return fn_return_value
    fn_return_value = None
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Key - ByVal 
def GetConstructor(Key):
    fn_return_value = None
    Splits = Variant()
    Splits = Split(Key, '.')
    if UBound(Splits) == 3 and Splits(0) == 'PI' and Splits(1) == 'Constructor':
        Extension = GetExtension(Splits(2))
        if not Extension is None:
            fn_return_value = Extension.GetConstructor(Splits(3))
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: TypeName - ByVal 
def GetExtensionByTypeName(TypeName):
    fn_return_value = None

    for Extension in Extensions:
        for Constructor in Extension.Constructors:
            if Constructor.TypeName == TypeName:
                fn_return_value = Extension
                return fn_return_value
    fn_return_value = None
    return fn_return_value

def IsExtensionKey(Key):
    fn_return_value = InStr(str(Key), ExtensionKey) == 1
    return fn_return_value

def Init_HeaderFile_Generation_Extension(firstSheet):
    global __ExtensionsActive, __ExtensionLines
    fn_return_value = None
    if firstSheet:
        __ExtensionsActive = {} #Scripting.Dictionary()
        __ExtensionLines = {} #Scripting.Dictionary()
        __CollectExtensions()
    fn_return_value = True
    return fn_return_value

def Add_Macro_Extension_Entry(cmd: str) -> bool:
    global __ExtensionsActive
    # Default return value
    result = False

    # Must start with "EX.Macro."
    if not cmd.startswith("EX.Macro."):
        return result

    # Extract numeric ID after prefix
    extension_id_text = cmd[9:]   # Mid(Cmd, 10) in VBA (1‑based → 0‑based)
    if not extension_id_text.isdigit():
        return result

    extension_id = int(extension_id_text)
    extension = GetExtension(extension_id)

    if extension is not None:
        # Equivalent to: If Not ExtensionsActive.Exists(Extension.Id)
        if extension.Id not in __ExtensionsActive:
            __ExtensionsActive[extension.Id] = extension

        result = True

    return result

    

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Cmd - ByRef 
def Add_Extension_Entry(Cmd):
    fn_return_value = None
    p_str = String()

    #Extension = clsExtension()
    Cmd = Mid(Cmd, Len(ExtensionKey) + 1)
    p_str = Cmd
    if InStr(Cmd, '(') > 0:
        p_str = Split(p_str, '(')(0)
    Extension = GetExtensionByTypeName(p_str)
    if Extension is None:
        P01.MsgBox(Replace('Extension \'#1#\' not found', '#1#', p_str), vbCritical, 'MobaLedLib Extensions')
        fn_return_value = False
        return fn_return_value, Cmd
    if __ExtensionsActive.get(Extension.Id, -1) == -1:
        __ExtensionsActive[Extension.Id] = Extension
    __ExtensionLines[len(__ExtensionLines) + 1] = Cmd
    fn_return_value = True
    return fn_return_value, Cmd #*HL ByRef

def __GetExtensionsMinimumMobaLedLibVersion():  # v1.01
    # hoechste Mindestversion der MobaLedLib aller aktiven Extensions (Version K)
    result = '0.0.0'  # v1.01
    for Extension in __ExtensionsActive.values():  # v1.01
        if M30.VersionStr_is_GreaterEqual(Extension.MinimumMobaLedLibVersion, result):  # v1.01
            result = Extension.MinimumMobaLedLibVersion  # v1.01
    return result  # v1.01

def Write_Header_File_Extension_Before_Config(fp):
    fn_return_value = None
    #Extension = clsExtension()

    p_str = Variant()

    HeaderWritten = Boolean()
    #------------------------------------------------------------------
    # here we write include all the header files, that have definitions already needed inside the config block
    # e.g. macros
    HeaderWritten = False
    if len(__ExtensionsActive) > 0:
        if M30.VersionStr_is_GreaterEqual(__GetExtensionsMinimumMobaLedLibVersion(), '3.5.0'):                # Version K: Extensions-Schnittstelle V2  # v1.01
            VBFiles.writeText(fp, '// ----- at least one extion uses Externions API V2 -----', '\n')  # v1.01
            VBFiles.writeText(fp, '#define USE_EXTENSIONS_V2', '\n')  # v1.01
            VBFiles.writeText(fp, '', '\n')  # v1.01
        for Extension in __ExtensionsActive.values():                  # nur die benutzten Extensions (wie im VBA-Original: ExtensionsActive.Items); vorher alle installierten  # v1.02
            if Extension.MacroIncludes != '':
                if HeaderWritten == False:
                    VBFiles.writeText(fp, '// ----- dynamic extensions section begin -----', '\n')
                    VBFiles.writeText(fp, '#define MLL_EXTENSIONS_ACTIVE', '\n')
                    VBFiles.writeText(fp, '#include <MLLExtension.h>', '\n')
                    VBFiles.writeText(fp, '', '\n')
                    HeaderWritten = True
                VBFiles.writeText(fp, '// Extension ' + Extension.Name, '\n')
                for p_str in Split(Extension.MacroIncludes, ','):
                    VBFiles.writeText(fp, '#include <' + p_str + '>')
                VBFiles.writeText(fp, '', '\n')
        if HeaderWritten:
            VBFiles.writeText(fp, '// ----- dynamic Extensions section end -----', '\n')
    fn_return_value = True
    return fn_return_value

# def Write_Header_File_Extension_After_Config(fp):  # v1.12 (entfallen)
def Write_Header_File_Extension_After_Config(fp, DynMode=False):  # v1.12: DynMode: Konfigurationsdatei (ESP32/Pico), siehe Write_Extension_Setup_Dynamic
    fn_return_value = None
    Extension = Variant()

    p_str = Variant()

    Index = Integer()
    #------------------------------------------------------------------
    if len(__ExtensionsActive) > 0:
        VBFiles.writeText(fp, '// ----- dynamic extensions section begin -----', '\n')
        VBFiles.writeText(fp, '#include <MLLExtension.h>', '\n')
        VBFiles.writeText(fp, '', '\n')
        for Extension in __ExtensionsActive.values():                  # nur die benutzten Extensions (wie im VBA-Original: ExtensionsActive.Items); vorher alle installierten  # v1.02
            if Extension.Includes != '':
                VBFiles.writeText(fp, '// Extension ' + Extension.Name, '\n')
                for p_str in Split(Extension.Includes, ','):
                    VBFiles.writeText(fp, '#include <' + p_str + '>')
                    VBFiles.writeText(fp, '', '\n')
            VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '', '\n')
        # if len(__ExtensionLines) > 0:  # v1.12 (entfallen)
        if DynMode and len(__ExtensionLines) > 0:  # v1.12
            Write_Extension_Setup_Dynamic(fp)  # v1.12
        elif len(__ExtensionLines) > 0:  # v1.12
            VBFiles.writeText(fp, '// ----- dynamic extensions section begin -----', '\n')
            VBFiles.writeText(fp, 'MLLExtension* mllExtensions[] = {', '\n')
            for Index in vbForRange(1, len(__ExtensionLines)):
                if Index == len(__ExtensionLines):
                    VBFiles.writeText(fp, '  new ' + __ExtensionLines.get(Index), '\n')
                else:
                    VBFiles.writeText(fp, '  new ' + __ExtensionLines.get(Index) + ',', '\n')
            VBFiles.writeText(fp, '} ;', '\n')
            VBFiles.writeText(fp, '#define MLL_EXTENSIONS_COUNT ' + str(len(__ExtensionLines)), '\n')
            VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '// ----- dynamic Extensions section end -----', '\n')
        VBFiles.writeText(fp, '', '\n')
    fn_return_value = True
    return fn_return_value

# ----------------------------------------------------------------------------------------------  # v1.12
# Konstruktorargumente der Extensions in der Konfigurationsdatei (ESP32/Pico, schnelles Update)  # v1.12
# Zahlen und Kanal-Namen (Var1, SI_1) stehen in der Tabelle Ext_Par_Tab der Konfigurationsdatei und im Programm nur als MllExtPar(n). Alle anderen Argumente  # v1.12
# (Zeichenketten, Ausdrücke, Parameter mit anderem Typ) bleiben im Programm: eine Änderung braucht dann ein neues Programm.  # v1.12
# ----------------------------------------------------------------------------------------------  # v1.12
DYN_NAME_TYPES = ('Var', 'InpVar', '#')  # v1.12: Typen aus Par_Description für Kanäle: Zahl oder Name
DYN_NUMBER_TYPES = ('', 'PinNr')  # v1.12: nur Zahlen (leer = numerisch). Namen bleiben im Programm: die Tabelle übersetzt der AVR-Compiler, dort ist A0 der Pin 14 des Nano


def Is_Dynamic_Argument(Extension, TypeName, Index, Arg):  # v1.12
    """True: das Argument kommt aus der Konfigurationsdatei. Es entscheidet der Typ des Parameters in Par_Description (dort stehen auch die Parameter der Extensions)."""
    Names = Extension.GetConstructor(TypeName).Arguments
    if Index >= len(Names):
        return False
    Name = Names[Index]
    if Extension.IsExtensionParameter(Name):
        Name = ExtensionKey + Extension.Name + '.' + Name                      # wie in Load_Extensions
    Typ = M10.Get_Par_Type(Name)
    if re.fullmatch(r'\d+|0[xX][0-9A-Fa-f]+', Arg):
        return Typ in DYN_NUMBER_TYPES + DYN_NAME_TYPES
    return Typ in DYN_NAME_TYPES and re.fullmatch(r'[A-Za-z_]\w*', Arg) is not None


def Get_Dynamic_Calls():  # v1.12
    """([(Konstruktoraufruf, benutzt MllExtPar), ...], [Wert, ...]): dynamische Argumente sind im Aufruf durch MllExtPar(n) ersetzt, n = Platz des Werts in Ext_Par_Tab."""
    calls, values = [], []
    for Key in sorted(__ExtensionLines.keys()):
        Call = __ExtensionLines[Key]
        try:
            Name, Args = ME.parse_call(Call)
        except ME.MacroSyntaxError:  # nicht zerlegbar: unverändert im Programm wie beim klassischen Weg
            calls.append((Call, False))
            continue
        Extension, First = GetExtensionByTypeName(Name), len(values)
        for Pos, Arg in enumerate(Args):
            if len(values) < DC.MAX_EXT_PAR and Is_Dynamic_Argument(Extension, Name, Pos, Arg):
                Args[Pos] = 'MllExtPar(' + str(len(values)) + ')'
                values.append(Arg)
        calls.append((Name + '(' + ', '.join(Args) + ')', len(values) > First))
    return calls, values


def Write_Extension_Setup_Dynamic(fp):  # v1.12
    """Statt des Feldes mit new ...: das Feld wird in SETUP_EXTENSIONS() gefüllt, nachdem die Konfigurationsdatei geladen ist (LEDs_AutoProg.ino)."""
    calls, values = Get_Dynamic_Calls()
    VBFiles.writeText(fp, '// ----- dynamic extensions section begin -----', '\n')
    VBFiles.writeText(fp, 'struct MllNoExtension : public MLLExtension { void setup(MobaLedLib_C& mobaLedLib) {} };   // replaces an extension if the configuration file is missing or does not fit', '\n')
    VBFiles.writeText(fp, 'static MllNoExtension mllNoExtension;', '\n')
    VBFiles.writeText(fp, 'MLLExtension* mllExtensions[' + str(len(calls)) + '];', '\n')
    VBFiles.writeText(fp, '#define MLL_EXTENSIONS_COUNT ' + str(len(calls)), '\n')
    VBFiles.writeText(fp, '#define MLL_EXT_PAR_COUNT ' + str(len(values)) + '                       // Number of constructor arguments which are read from the configuration file (MllExtPar)', '\n')
    Lines = ['#define SETUP_EXTENSIONS()']
    for n, (Call, Dynamic) in enumerate(calls):
        New = 'new ' + Call
        if Dynamic:
            New = 'MLL_EXT_PAR_OK(MLL_EXT_PAR_COUNT) ? (MLLExtension*)' + New + ' : (MLLExtension*)&mllNoExtension'
        Lines.append('  mllExtensions[' + str(n) + '] = ' + New + ';')
    VBFiles.writeText(fp, ' \\\n'.join(Lines), '\n')
    VBFiles.writeText(fp, '', '\n')


def Write_Extension_Par_Table(fp):  # v1.12
    """Tabelle der Argumente für die Konfigurationsdatei. M06 ruft die Funktion im Zweig CONFIG_ONLY zwischen den Marken auf. Die Werte sind die Texte aus dem
    Konstruktoraufruf: der AVR-Compiler setzt Namen wie Var1 oder SI_1 selbst ein."""
    values = Get_Dynamic_Calls()[1]
    if len(values) == 0:
        return
    VBFiles.writeText(fp, '#define MLL_HAS_EXT_PAR', '\n')
    # Die Konfiguration wird mit -fpermissive übersetzt: ohne diese Prüfung würde ein Name für eine Zeichenkette zur Adresse und ein Wert über 65535 abgeschnitten.  # v1.12
    # So gibt es einen Übersetzungsfehler, und M42 fällt auf die klassische Kopfdatei zurück (feste Werte im Programm).  # v1.12
    VBFiles.writeText(fp, 'template<long long V> struct MllExtVal { static_assert(V >= 0 && V <= 0xFFFF, "Extension argument must be a number from 0 to 65535"); static const uint16_t value = (uint16_t)V; };', '\n')
    VBFiles.writeText(fp, 'const uint16_t Ext_Par_Tab[] __attribute__ ((section ("' + DC.EXT_SECTION + '"))) = { ' + ', '.join('MllExtVal<(long long)(' + v + ')>::value' for v in values) + ' };', '\n')


def Write_PIO_Extension(fp):
    fn_return_value = False

    #for Index in vbForRange(0, len(__ExtensionsActive) - 1
    for Index in __ExtensionsActive.keys():
        # VBFiles.writeText(fp, '    ' + __ExtensionsActive[Index].Name + '=' + M08.Lib_Link_Scheme() + '://' + M08.GetShortPath(__ExtensionsActive[Index].Path), '\n')  # v1.07: symlink:// (eine Quelle, keine Kopie in .pio), sonst file://  # v1.14 (entfallen)
        VBFiles.writeText(fp, '    ' + re.sub(r'[^A-Za-z0-9_.-]', '_', str(__ExtensionsActive[Index].Name)) + '=' + M08.Lib_Link_Scheme() + '://' + M08.GetShortPath(__ExtensionsActive[Index].Path), '\n')  # v1.07: symlink:// (eine Quelle, keine Kopie in .pio), sonst file://  # v1.14
    written = set()  # v1.06
    for Index in __ExtensionsActive.keys():  # v1.06: Bibliotheken mit fester Version (lib_deps der Erweiterung in extensions_known.json); sonst holt PlatformIO die neueste, deren Schnittstelle nicht passt
        try:  # v1.06
            known_entry = HE.entry(os.path.basename(str(__ExtensionsActive[Index].Path).rstrip("/\\"))) or {}  # v1.06
        except Exception:                                  # noqa: BLE001  # v1.06
            known_entry = {}  # v1.06
        for dep in known_entry.get("lib_deps", []) or []:  # v1.06
            if dep not in written:  # v1.06
                written.add(dep)  # v1.06
                VBFiles.writeText(fp, '    ' + dep, '\n')  # v1.06
    fn_return_value = True
    return fn_return_value

def Get_Simulator_Problems():  # v1.08: Namen der aktiven Extensions, die im Simulator nicht lauffähig sind (keine Angabe "simulator": true)
    return [Extension.Name for Extension in __ExtensionsActive.values() if not Extension.Simulator]


def Get_Simulator_Extension_Info():  # v1.08
    """Fuer den Simulator: Konstruktor-Zeilen, Header und Include-Ordner der aktiven Extensions mit Angabe "simulator": true.
    problems = Namen aktiver Extensions ohne diese Angabe (sie werden im Simulator nicht ausgefuehrt)."""
    info = {'ctors': [], 'includes': [], 'dirs': [], 'problems': [], 'v2': False}  # v1.08
    for Index in sorted(__ExtensionLines.keys()):  # v1.08
        line = __ExtensionLines[Index]  # v1.08
        typename = line.split('(')[0].strip()  # v1.08
        Extension = GetExtensionByTypeName(typename)  # v1.08
        if Extension is None:  # v1.08
            continue  # v1.08
        if not Extension.Simulator:  # v1.08
            if Extension.Name not in info['problems']:  # v1.08
                info['problems'].append(Extension.Name)  # v1.08
            continue  # v1.08
        info['ctors'].append(line)  # v1.08
        for header in SEG.split_includes(Extension.Includes):  # v1.08
            if header not in info['includes']:  # v1.08
                info['includes'].append(header)  # v1.08
        src = os.path.join(Extension.Path, 'src')  # v1.08
        folder = src if os.path.isdir(src) else Extension.Path  # v1.08
        if folder not in info['dirs']:  # v1.08
            info['dirs'].append(folder)  # v1.08
        if M30.VersionStr_is_GreaterEqual(Extension.MinimumMobaLedLibVersion, '3.5.0'):  # v1.08
            info['v2'] = True  # v1.08
    return info  # v1.08

def Write_Simulator_Extensions_File(path, config_header=None):  # v1.08: liefert die Info (siehe Get_Simulator_Extension_Info)
    info = Get_Simulator_Extension_Info()  # v1.08
    header_text = ""  # v1.08
    if config_header and os.path.isfile(config_header):  # v1.08: erzeugte LEDs_AutoProg.h (Var1 ...)
        with open(config_header, "r", encoding="utf-8", errors="replace") as fh:  # v1.08
            header_text = fh.read()  # v1.08
    ext_texts = []  # v1.09: Header der Extensions, auf #ifdef-Schalter wie _PeterDebug pruefen
    for folder in info['dirs']:  # v1.09
        for header in info['includes']:  # v1.09
            if os.path.isfile(os.path.join(folder, header)):  # v1.09
                with open(os.path.join(folder, header), "r", encoding="utf-8", errors="replace") as fh:  # v1.09
                    ext_texts.append(fh.read())  # v1.09
    defines = SEG.collect_defines(header_text, info['ctors'], SEG.condition_names(ext_texts))  # v1.09
    daynight = SEG.collect_daynight(header_text)  # v1.08: DayAndNightTimer -> SimDayAndNightUpdate
    text = SEG.render_source(info['ctors'], info['includes'], info['v2'], defines, daynight)  # v1.08/v1.11
    os.makedirs(os.path.dirname(path), exist_ok=True)  # v1.08
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:  # v1.08
        fh.write(text)  # v1.08
    return info  # v1.08

def ExtensionsActiveCount():
    return len(__ExtensionsActive)

def RemoveExistingExtensions():

    MacroSheet = PG.ThisWorkbook.Sheets(M02.LIBMACROS_SH)
    ParamSheet = PG.ThisWorkbook.Sheets(M02.PAR_DESCR_SH)
    
    
    # for r in vbForRange(1, M30.LastUsedRowIn(ParamSheet)):  # v1.13 (entfallen)
    for r in range(M30.LastUsedRowIn(ParamSheet), 0, -1):  # v1.13: von unten nach oben, sonst wird nach jedem Loeschen eine Zeile uebersprungen
        if IsExtensionKey(ParamSheet.Cells(r, M10.ParName_COL)):
            ParamSheet.Rows(r).EntireRow.Delete()
            # r = r - 1
            # raise() #*HL diese For Schleifen funktionieren nicht, da die Schleifenvariable in der Schleife reduziert wird!!
    # for r in vbForRange(M02.SM_DIALOGDATA_ROW1, M30.LastUsedRowIn(MacroSheet)):  # v1.13 (entfallen)
    for r in range(M30.LastUsedRowIn(MacroSheet), M02.SM_DIALOGDATA_ROW1 - 1, -1):  # v1.13
        if IsExtensionKey(MacroSheet.Cells(r, M02.SM_Typ___COL)):
            MacroSheet.Rows(r).EntireRow.Delete()
            # r = r - 1
            # raise() #*HL diese For Schleifen funktionieren nicht, da die Schleifenvariable in der Schleife reduziert wird!!



