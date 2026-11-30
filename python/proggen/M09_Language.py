# Datei-Version: 1.10 (2026-11-30) - M09_Language.py
# ----------------------------------------------------------------------------------------------
# Name:           M09_Language.py
# Path:           proggen/M09_Language.py
# Version:        1.10
# Last Update:    2026-11-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.10  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.00  2026-10-12  Stand der Umstellung (nicht erfasst)
#   1.01  2026-10-21  Neu: Get_Language_Identifier (Sprachnummer -> DE, EN, NL, FR, IT, ES; Version K des Excel-Programms)
#   1.02  2026-10-23  Language_Changed (Zwischenspeicher nach einem Sprachwechsel leeren); Probe neutrale Tokens: CANONICAL_TOKENS (Standard aus), Token_Display, Token_Canonical
#   1.03  2026-10-23  Get_Display_Cells: Spaltenkoepfe (mit Tooltip aus den Zeilen Cell und Comment der Tabelle Languages) und Namensspalte (aus Lib_Macros) in der eingestellten Sprache anzeigen, ohne die Zellen zu aendern
#   1.04  2026-10-26  Get_Language_Str: Fehlt der Text in der Tabelle Languages, wird im Katalog der Web-Oberflaeche (csv/Web_Languages.csv) nachgeschlagen
#   1.05  2026-11-04  Kopfzeilen der Datenblaetter: die Uebersetzung wird ueber den TEXT der Ueberschrift gefunden, nicht ueber die Adresse in der Tabelle Languages (J2 ...): im Web sind die Spalten Icon und Name eingefuegt, die Adressen stimmten nicht mehr (Name, Beleuchtung ..., Start LedNr ... und ihre Tooltips blieben deutsch); Spalten ohne Eintrag (Name, LED/ Sound Kanal) aus dem Katalog der Web-Oberflaeche
#   1.06  2026-11-09  Tooltips der Kopfzeilen (Text nach dem §): Ohne Eintrag in der Tabelle Languages wird der Text im Katalog der Web-Oberflaeche gesucht (Name, LED/ Sound Kanal, LNet, Selectrix); vorher blieben sie deutsch
#   1.07  2026-11-14  Testrest entfernt: Zeilen 939/940 setzten den Namen 'Pico Config' fuer Pins LED Bus, LED Nummer definieren, NextLED, Reserve LED (Meldung Tester Win11)
#   1.08  2026-11-27  Version 5.55: Anzeige der Spalte LED/ Sound Kanal als LM-Anschluss (Ueberschrift und Tooltip, alle Sprachen); die Zelle in der Datei bleibt unveraendert (Spalten werden am Text der Ueberschrift erkannt)
#   1.09  2026-11-27  Version 5.56: LM-Anschluss heisst jetzt LM-Ausgang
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


import re  # v1.03
from vb2py.vbfunctions import *
from vb2py.vbdebug import *
from vb2py.vbconstants import *

# fromx proggen.M02_Public import *

# fromx proggen.M28_Diverse import *
# fromx proggen.M30_Tools import *
# fromx proggen.M09_Translate_Examples import *

# fromx proggen.M80_Create_Multiplexer import *

from ExcelAPI.XLC_Excel_Consts import *

import ExcelAPI.XLA_Application as P01

#import proggen.M09_Translate_Examples as M09TL

import proggen.M02_Public as M02
#import proggen.M02_Scripting as Scripting
#import proggen.M03_Dialog as M03
#import proggen.M06_Write_Header_LED2Var as M06LED
#import proggen.M06_Write_Header_Sound as M06Sound
#import proggen.M06_Write_Header_SW as M06SW
#import proggen.M06_Write_Header as M06
#import proggen.M07_COM_Port as M07
#import proggen.M08_ARDUINO as M08
#import proggen.M09_Language as M09
import proggen.M09_Translate_Examples as M09TE
#import proggen.M09_Select_Macro as M09SM
#import proggen.M09_SelectMacro_Treeview as M09SMT
#import proggen.M10_Par_Description as M10
#import proggen.M20_PageEvents_a_Functions as M20
import proggen.M25_Columns as M25
import proggen.M27_Sheet_Icons as M27
import proggen.M28_Diverse as M28
import proggen.M30_Tools as M30
#import proggen.M31_Sound as M31
#import proggen.M37_Inst_Libraries as M37
#import proggen.M40_ShellandWait as M40
#import proggen.M60_CheckColors as M60
#import proggen.M70_Exp_Libraries as M70
#import proggen.M80_Create_Multiplexer as M80
import mlpyproggen.Prog_Generator as PG
import pgcommon.G00_common as G00


""" Attention: One of the following preprcessor constants have to be defined in
 "Extras / Eigenschafteb VBA Projekt"'
   PATTERN_CONFIG_PROG
   PROG_GENERATOR_PROG

 Other languages could be added in the hidden sheet LANGUAGES_SH = "Languages"
 In addition Get_ExcelLanguage() must be adapted
 Current languages:
  0 = German
  1 = English
  2 = Dutch
  3 = French
  4 = Italian  (Prog_Generator only)
  5 = Spain        "
  6 = Danish       "
 Strings which have not been translated could be found with
 The seach expression '[!r]("'  and ' "'   (Without ')
 and enabled "Mit Mustervergleich"
   See also: https://docs.microsoft.com/de-de/office/vba/language/reference/user-interface-help/wildcard-characters-used-in-string-comparisons
 They could be translated by inserting 'Get_Language_Str'


 There are a lot of different locations where text messages are used:
 - In the sheets
 - Error messages in the sheets which are shown on certain condition
 - Hints in the sheets
 - Dialog boxes
   - Some of them are changed from the program code
   - Some messages are located in separate sheets: Special_Mode_Dlg, Par_Description
 - In the program code
 - Buttons
 - The Hotkeys have also to be adapted in the dialogs and single buttons
 - In the configuration files *.MLL_pcf
   - Variable names
   - Text messages
 - ...

 Some messages in the program are only called in case of an error.
 => They are not added automatically to the 'Languages' sheet
 ==> This is done by calling Add_All_VBA_Strings_to_the_Languages_Sheet()

 Location for the translations
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 - The most translations are stored in the hidden "Languages"
 - Some translations are stored in different locations
   - The start page contains one text box for each language.
     This is used because here several colors and fonts are used.
     Normaly only the box which contains the current language
     is visible. The language number is stored in the field
     "Alternativtext" which could be changed using the right mouse
     and the menu "Größe und Eigneschaften".
     The "Alternativtext" mut contain the keyword "Language:"
     Example: "Language: 0"
     If a new language is created one text box has to be copied
     and translated and the "Alternativtext" has to be changed to
     the new number.
   - The text messages in the example sheets in the Pattern_Configurator
     have an own text box for each language. Here only the text box
     for the actual language is visible. This method is used to be
     independand from the Excel program. The number after the
     keyword "msoTextBox" defines the language number. Old *.MLL_pcf
     don't have a tailing number they are always shown.
   - The buttons in the "Morsecode" sheet use a button for each
     language fo the same reason as the text boxes.
     (See Activate_Language_in_Example_Sheet(ByVal sh As Worksheet)
     The Language number is stored in the "AlternativeText".
   - Dialog functions which select their data form an Excel sheet
     like the "SelectMacros_Form" or the "UserForm_Other" use
     separate columns in the sheets "Lib_Macros" and "Par_Description



 Language specific messages in the example sheets                          ' 11.02.20:
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 Different languages could be used in the "msoTextBox" lines in the example sheets.
 The language number is added to the token:
  "msoTextBox0" = German
  "msoTextBox1" = Englisch
  "msoTextBox2" = Dutch
  "msoTextBox3" = French
 All Lines starting with "msoTextBox" are loaded to the sheet, but only the
 text box with the current language is visible. The Language is stored in
 ShapeRange.AlternativeText = "Language: 0"
 If the line line starts with "msoTextBox" it's an old file without different languages.
 This textbox is always shown.
 If the token has a tailing number it's assumed that there are matching lines for all languages.
 If the current language is missing nothing is displayed ;-( => It's importand to update
 the examples if a new language is added


"""

FirstLangRow = 3
LangType_Col = 1
LangParamCol = 2
FirstLangCol = 3
__Simulate_Language = - 1
__Check_Languages = Boolean()
__Test_Language = Integer()
Red_T = String()
Green_T = String()
OnOff_T = String()
Tast_T = String()

Virtual_Channel_T = "V"         # 18.02.22 Juergen


# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Sh - ByVal 
def __Update_Language_in_Sheet(Sh, DestLang):
    _ret = False
    LSh:P01.CWorksheet() = None
    #--------------------------------------------------------------------------------------------------------------
    ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
    M25.Make_sure_that_Col_Variables_match(Sh)
    #Set OldSel = Selection
    LSh = PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH)
    _with0 = Sh
    # Check if the language has to be changed by comparing the first string
    # Check the actual used language in the sheet
    ActLang = - 1
    FirstMsg = _with0.Range(LSh.Cells(FirstLangRow, LangParamCol))
    for c in vbForRange(FirstLangCol, M30.LastUsedColumnInRow(LSh, FirstLangRow)):
        if FirstMsg == LSh.Cells(FirstLangRow, c):
            ActLang = c - FirstLangCol
            break
    if ActLang == - 1:
        P01.MsgBox(r'Error:"'  + FirstMsg + r'" not found in the "Languages" sheet', vbCritical, r'Language Error')
        return _ret
    if ( ActLang == DestLang ) :
        return _ret
        # Language is correct
    # Unprotect the sheet
    WasProtected = Sh.ProtectContents
    if WasProtected:
        Sh.Unprotect()
    # Debug
    MaxLang = M30.LastUsedColumnInRow(LSh, FirstLangRow) - FirstLangCol
    if DestLang == - 1:
        DestLang = ActLang + 1
        if ActLang >= MaxLang:
            DestLang = 0
    # Replace the texts
    LangCol = FirstLangCol + DestLang
    for r in vbForRange(FirstLangRow, M30.LastUsedRowIn(LSh)):
        Param = LSh.Cells(r, LangParamCol)
        if Param != r'':
            Tmp = LSh.Cells(r, LangCol)
            _select0 = LSh.Cells(r, LangType_Col)
            if (_select0 == r''):
                pass
            elif (_select0 == r'Cell'):
                _with0.Range[Param].FormulaR1C1 = Tmp
                ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
            elif (_select0 == r'Cell_DCC'):
                if M25.Page_ID == r'DCC':
                    _with0.Range[Param].FormulaR1C1 = Tmp
                    # Cell values and formulas
            elif (_select0 == 'Cell_LNET'):
                if M25.Page_ID == 'LNet':
                    _with25.Range[Param].FormulaR1C1 = Tmp
                # Cell values and formulas
            elif (_select0 == r'Cell_SX'):
                if M25.Page_ID == r'Selectrix':
                    _with0.Range[Param].FormulaR1C1 = Tmp
                    # Cell values and formulas
            elif (_select0 == r'Cell_CAN'):
                if M25.Page_ID == r'CAN':
                    _with0.Range[Param].FormulaR1C1 = Tmp
                    # Cell values and formulas
            elif (_select0 == r'NumberFormat'):
                _with0.Range[Param].NumberFormat = Tmp
            elif (_select0 == r'Button'):
                ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
                _with0.Shapes.Range(Array(Param)).Select()
                P01.Selection.Characters.Text = Tmp
            elif (_select0 == r'Comment'):
                # Comments
                _with1 = _with0.Range(Param).Comment
                _with1.Text(Text=Replace(Tmp, vbLf, Chr(10)))
                _with1.Shape.TextFrame.Characters[1, Len(Tmp)].Font.Bold = False
                # ToDo: Bold aus Sheet lesen
                ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
            elif (_select0 == r'Comment_DCC'):
                # Comments DCC
                if M25.Page_ID == r'DCC':
                    if not _with0.Range(Param).Comment is None:
                        _with2 = _with0.Range(Param).Comment
                        _with2.Text(Text=Replace(Tmp, vbLf, Chr(10)))
                        _with2.Shape.TextFrame.Characters[1, Len(Tmp)].Font.Bold = False
                        # ToDo: Bold aus Sheet lesen
            elif (_select0 == 'Comment_LNet'):
                # Comments LNet
                # 24.04.23: Juergen
                if M25.Page_ID == 'LNet':
                    if not _with0.Range(Param).Comment is None:
                        # 26.10.21:
                        _with28 = _with0.Range(Param).Comment
                        _with28.Text(Text=Replace(Tmp, vbLf, Chr(10)))
                        _with28.Shape.TextFrame.Characters[1, Len(Tmp)].Font.Bold = False
                        # ToDo: Bold aus Sheet lesen
            elif (_select0 == r'Comment_SX'):
                # Comments Selectrix
                if M25.Page_ID == r'Selectrix':
                    if not _with0.Range(Param).Comment is None:
                        _with3 = _with0.Range(Param).Comment
                        _with3.Text(Text=Replace(Tmp, vbLf, Chr(10)))
                        _with3.Shape.TextFrame.Characters[1, Len(Tmp)].Font.Bold = False
            elif (_select0 == r'Comment_CAN'):
                # Comments CAN
                if M25.Page_ID == r'CAN':
                    if not _with0.Range(Param).Comment is None:
                        _with4 = _with0.Range(Param).Comment
                        _with4.Text(Text=Replace(Tmp, vbLf, Chr(10)))
                        _with4.Shape.TextFrame.Characters[1, Len(Tmp)].Font.Bold = False
            elif (_select0 == r'ErrorMessage'):
                _with0.Range[Param].Validation.ErrorMessage = Tmp
            elif (_select0 == r'ErrorTitle'):
                _with0.Range[Param].Validation.ErrorTitle = Tmp
                # ToDo Warnungen
    if WasProtected:
        M30.Protect_Active_Sheet()
    #OldSel.Select
    _ret = True
    #Debug.Print "Updated Language in " & Sh.Name ' Debug
    return _ret

def __Test_Update_Language_in_Sheet():
    OldEvents = Boolean()

    OldUpdate = Boolean()
    #UT-------------------------------------------------------
    # Switches to the next language
    OldEvents = P01.Application.EnableEvents
    OldUpdate = P01.Application.ScreenUpdating
    P01.Application.EnableEvents = False
    P01.Application.ScreenUpdating = False
    __Update_Language_in_Sheet(P01.ActiveSheet, - 1)
    P01.Application.EnableEvents = OldEvents
    P01.Application.ScreenUpdating = OldUpdate

def __Update_Language_in_Config_Sheet(DestLang):
    _ret = False
    Row = int()

    Col = int()

    Sh = P01.CWorksheet()
    #-------------------------------------------------------------------------------
    Col = 2
    Sh = PG.ThisWorkbook.Sheets(M02.ConfigSheet)
    _with5 = Sh
    if _with5.Range(r'A1') == DestLang:
        return _ret
        # Pos A1 contains the actual language number (White text on white ground)
    for Row in vbForRange(1, M30.LastUsedRowIn(Sh)):
        _with6 = _with5.Cells(Row, Col)
        if _with6.Value != r'':
            _with6.Value = Get_Language_Str(_with6.Value)
        if not _with6.Comment is None:
            _with6.Comment.Text(Text=Get_Language_Str(_with6.Comment.Text))
    # Special cells
    _with7 = _with5.Range(r'Lib_Installed_other')
    if _with7.Value != r'':
        _with7.Value = Get_Language_Str(_with7.Value)
    _with5.Range[r'A1'] = DestLang
    _ret = True
    return _ret

def __Test_Update_Language_in_Config_Sheet():
    #-------------------------------------------------
    global __Test_Language, __Check_Languages
    __Test_Language = 0
    __Check_Languages = 1
    Debug.Print(__Update_Language_in_Config_Sheet(__Test_Language))

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Sh - ByVal 
def __Activate_Language_in_Example_Sheet(Sh):
    #o = Variant()

    #ActLanguage = Integer()

    #LanguageNr = Integer()
    #--------------------------------------------------------------------
    ActLanguage = Get_ExcelLanguage()
    for o in Sh.Shapes:
        _select1 = o.Type
        if (_select1 == msoTextBox):
            if Left(o.Name, Len(r'Goto_Graph')) != r'Goto_Graph' and o.Name != r'InternalTextBox':
                if Left(o.AlternativeText, Len(r'Language: ')) == r'Language: ':
                    LanguageNr = P01.val(Mid(o.AlternativeText, Len(r'Language: ') + 1))
                    o.Visible = ( LanguageNr == ActLanguage )
        elif (_select1 == msoFormControl):
            if o.AlternativeText != r'_Internal_Button_' and o.AlternativeText != r'Add_Del_Button':
                if Left(o.AlternativeText, Len(r'Language: ')) == r'Language: ':
                    LanguageNr = P01.val(Mid(o.AlternativeText, Len(r'Language: ') + 1))
                    o.Visible = ( LanguageNr == ActLanguage )
                #ToDo     Print_Typ_and_Pos FileNr, "msoFormControl", o, o.AlternativeText & Chr(pcfSep) & Replace(o.OnAction, ThisWorkbook.Name & "!", "")
            ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
            # Translate the buttons.
            # Attention: This part is not working in the Pattern_Configurator.
            #            ==> It overwrites the Button texts ;-(
            #            The problem is, that the buttons already had an alternative text. (05.06.20: Deleted the text)
            #            => At the moment (05.06.20) the Buttons "Import vom Prog. Gen.",
            #               "Programm Genarator" and "Zum Modul schicken" are not translated
        elif (_select1 == msoOLEControlObject):
            if o.AlternativeText == r'':
                o.AlternativeText = o.DrawingObject.Object.Caption
                # Store the original text
            o.DrawingObject.Object.Caption = Get_Language_Str(o.AlternativeText)
            # Todo: Change also the activation key

def __Activate_Language_in_Active_Sheet():
    #UT--------------------------------------------
    __Activate_Language_in_Example_Sheet(P01.ActiveSheet)

def __Update_Language_in_All_Sheets():
    return #*HL
    OldEvents = Boolean()

    OldUpdate = Boolean()

    OldSheet = P01.CWorksheet()

    Sh = P01.CWorksheet("")

    DestLang = Integer()

    Initialized = Boolean()
    #----------------------------------
    # Set the language of all sheets to the active display language in excel
    OldSheet = P01.ActiveSheet
    OldEvents = P01.Application.EnableEvents
    OldUpdate = P01.Application.ScreenUpdating
    P01.Application.EnableEvents = False
    P01.Application.ScreenUpdating = False
    DestLang = Get_ExcelLanguage()
    #DestLang = 1 ' debug
    for Sh in PG.ThisWorkbook.sheets:
        #If sh.Name <> LANGUAGES_SH And sh.Name <> GOTO_ACTIVATION_SH And sh.Name <> PAR_DESCRIPTION_SH Then ' 20.01.20: Old
        ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
        if Sh.Name == M02.START_SH or M28.Is_Data_Sheet(Sh.Name, Get_Language_Str(r'übersetzt')):
            if not Initialized:
                StatusMsg_UserForm.Set_Label(Get_Language_Str(r'Umstellung der Sprache'))
                #12.02.20:
            StatusMsg_UserForm.Set_ActSheet_Label(Sh.Name)
            if not Initialized:
                StatusMsg_UserForm.Show()
            Initialized = True
            # 07.03.20: sh.Activate ' Necessary for the button names ;-(
            ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
            if M28.Is_Data_Sheet(Sh):
                if __Update_Language_in_Sheet(Sh, DestLang):
                    M09TE.Translate_Example_Texts_in_Sheet(Sh)
                    M27.Update_Language_Name_Column_in_Sheet(Sh)
            __Activate_Language_in_Example_Sheet(Sh)
    ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
    __Update_Language_in_Config_Sheet(DestLang)
    #M27.Update_Language_Name_Column_in_all_Sheets()
    #*HL U01.Unload(StatusMsg_UserForm)
    if not OldSheet is None:
        OldSheet.Activate()
    P01.Application.EnableEvents = OldEvents
    P01.Application.ScreenUpdating = OldUpdate

def Check_SIMULATE_LANGUAGE():
    #-----------------------------------
    global __Simulate_Language
    if __Simulate_Language >= 0:
        P01.MsgBox(r'Attention the compiler switch "SIMULATE_LANGUAGE" is set to ' + __Simulate_Language + vbCr + r'This is used to test the languages. It must be disabled in the release version!', vbInformation)

def __Get_Language_Def():
    _ret = False
    LangStr = String()
    #------------------------------------------
    LangStr = str(PG.ThisWorkbook.Sheets(M02.ConfigSheet).Range(r'Language_Def'))
    if IsNumeric(LangStr):
        _ret = P01.val(LangStr)
    else:
        _ret = - 1
    return _ret

def Set_Language_Def(LanguageNr):
    #----------------------------------------------
    PG.ThisWorkbook.Sheets[M02.ConfigSheet].Range[r'Language_Def'] = LanguageNr

def Get_Language_Identifier(language):  # v1.01
    # Kuerzel der Sprache aus der Nummer von Get_ExcelLanguage (Version K, fuer den Firmware-Dialog: Beschreibungen DE oder EN)
    return {0: 'DE', 1: 'EN', 2: 'NL', 3: 'FR', 4: 'IT', 5: 'ES'}.get(language, 'EN')  # v1.01

def Get_ExcelLanguage():
    global __Simulate_Language,__Check_Languages
    _ret = 0
    #---------------------------------------------
    # Return a number corrosponding to the actual language used in excel
    #  0 = German
    #  1 = English and all other languages
    #  2 = Dutch
    #  3 = French
    #  4 = Italian    (Only in the Prog_Generator)
    #  5 = Spain        "
    # The number must match to the position in the language strings in M6_Language_Constants
    #
    # Is working if the office language is changed or the Window language
    ## VB2PY (CheckDirective) VB directive took path 1 on PATTERN_CONFIG_PROG
    
    if __Simulate_Language >= 0:
        _ret = __Simulate_Language
        return _ret
    if __Check_Languages:
        _ret = __Test_Language
        return _ret
    _ret = 1
    ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
    __Simulate_Language = __Get_Language_Def()
    if __Simulate_Language >= 0:
        _ret = __Simulate_Language
        return _ret
    #Debug.Print "Achtung: Get_ExcelLanguage() liefert immer 1"
    #Exit Function
    _select2 = P01.Application.LanguageSettings.LanguageID(msoLanguageIDUI)
# Language ID's: https://docs.microsoft.com/en-us/previous-versions/office/developer/office-2007/aa432635(v=office.12)
    if (_select2 == msoLanguageIDGerman) or (_select2 == msoLanguageIDGermanAustria) or (_select2 == msoLanguageIDGermanLiechtenstein) or (_select2 == msoLanguageIDGermanLuxembourg) or (_select2 == msoLanguageIDSwissGerman):
        _ret = 0
    elif (_select2 == msoLanguageIDDutch) or (_select2 == msoLanguageIDBelgianDutch):
        _ret = 2
    elif (_select2 == msoLanguageIDFrench) or (_select2 == msoLanguageIDBelgianFrench) or (_select2 == msoLanguageIDFrenchCameroon) or (_select2 == msoLanguageIDFrenchCanadian) or (_select2 == msoLanguageIDFrenchCotedIvoire) or (_select2 == msoLanguageIDFrenchHaiti) or (_select2 == msoLanguageIDFrenchLuxembourg) or (_select2 == msoLanguageIDFrenchMali) or (_select2 == msoLanguageIDFrenchMonaco) or (_select2 == msoLanguageIDFrenchMorocco) or (_select2 == msoLanguageIDFrenchReunion) or (_select2 == msoLanguageIDFrenchSenegal) or (_select2 == msoLanguageIDFrenchWestIndies) or (_select2 == msoLanguageIDSwissFrench):
        _ret = 3
    elif (_select2 == msoLanguageIDItalian) or (_select2 == msoLanguageIDSwissItalian):
        _ret = 4
    elif (_select2 == msoLanguageIDSpanish) or (_select2 == msoLanguageIDSpanishArgentina) or (_select2 == msoLanguageIDSpanishBolivia) or (_select2 == msoLanguageIDSpanishChile) or (_select2 == msoLanguageIDSpanishColombia) or (_select2 == msoLanguageIDSpanishCostaRica) or (_select2 == msoLanguageIDSpanishDominicanRepublic) or (_select2 == msoLanguageIDSpanishEcuador) or (_select2 == msoLanguageIDSpanishElSalvador) or (_select2 == msoLanguageIDSpanishGuatemala) or (_select2 == msoLanguageIDSpanishHonduras) or (_select2 == msoLanguageIDSpanishModernSort) or (_select2 == msoLanguageIDSpanishNicaragua) or (_select2 == msoLanguageIDSpanishPanama) or (_select2 == msoLanguageIDSpanishParaguay) or (_select2 == msoLanguageIDSpanishPeru) or (_select2 == msoLanguageIDSpanishPuertoRico) or (_select2 == msoLanguageIDSpanishUruguay) or (_select2 == msoLanguageIDSpanishVenezuela) or (_select2 == msoLanguageIDMexicanSpanish):
        _ret = 5
    elif (_select2 == msoLanguageIDDanish):
        _ret = 6
    return _ret

def __Test_Get_ExcelLanguage():
    #UT---------------------------------
    Debug.Print(r'Get_ExcelLanguage()=' + Get_ExcelLanguage())

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Desc - ByVal 
def __Find_Cell_Pos_by_Name(Desc):
    _ret = False
    #LSh = P01.CWorksheet()

    #Res = Variant()
    #-------------------------------------------------------------
    # Find the given Desc in the language sheet and return the
    # destination position as string.
    #
    # If Desc is not found "" is returned
    LSh = PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH)
    _with8 = LSh
    Res = LSh.Cells.Find(What= Desc, after= _with8.Range(r'A1'), LookIn= xlFormulas, LookAt= xlPart, SearchOrder= xlByRows, SearchDirection= xlNext, MatchCase= True, SearchFormat= False)
    if not Res is None:
        _ret = _with8.Cells(Res.Row, LangParamCol).Value
    return _ret

def __Test_Find_Cell_Pos_by_Name():
    #UT-------------------------------------
    #Debug.Print(r'Find_Cell_Pos_by_Name("Bits pro Wert:")='' + __Find_Cell_Pos_by_Name(r'Bits pro Wert:') + r''')
    #Debug.Print(r'Find_Cell_Pos_by_Name("Bits per value:")='' + __Find_Cell_Pos_by_Name(r'Bits per value:') + r''')
    pass

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Desc - ByVal 
def __Get_German_Name(Desc):
    _ret = ""
    #LSh = P01.CWorksheet()

    #Res = Variant()
    #-------------------------------------------------------
    LSh = PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH)
    _with9 = LSh
    Res = LSh.Cells.Find(What= Desc, after= _with9.Range(r'A1'), LookIn= xlFormulas, LookAt= xlPart, SearchOrder= xlByRows, SearchDirection= xlNext, MatchCase= True, SearchFormat= False)
    if not Res is None:
        _ret = _with9.Cells(Res.Row, FirstLangCol).Value
    else:
        P01.MsgBox(r'Error ' + Desc + r' not found in "Get_German_Name"', vbCritical, r'Error')
    return _ret

def __Add_Entry_to_Languages_Sheet(GermanTxt):
    #------------------------------------------------------------
    if Get_ExcelLanguage() == 0:
        LSh = PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH)
        _with10 = LSh
        Row = M30.LastUsedRowIn(LSh) + 1
        _with10.CellDict[Row, FirstLangCol] = GermanTxt

def __Debug_Find_Diff(s1, s2):
    i = int()
    #------------------------------------------------------
    Debug.Print(r'Len:' + Len(s1) + r'  ' + Len(s2))
    for i in vbForRange(1, Len(s1)):
        if Mid(s1, i, 1) != Mid(s2, i, 1):
            Debug.Print(r'Different pos: ' + i)
            i = i - 3
            if i < 1:
                i = 1
            Debug.Print(Mid(s1, i - 3, 7))
            Debug.Print(Mid(s2, i - 3, 7))
            Debug.Print(Space(i - 1) + r'^')
            return
    Debug.Print(r'Strings are equal')

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Desc - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Look_At=xlPart - ByVal 
def Find_Language_Str_Row(Desc, Look_At=xlPart):
    _ret = ""
    #LSh = X02.Worksheet

    #Res = Variant()
    #--------------------------------------------------------------------------------------------------------------
    LSh = PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH)
    _with11 = LSh
    # VB2PY (UntranslatedCode) On Error Resume Next
    # Maximal length for the find command: 255
    Start = LSh.Cells(1,1) #_with11.Range(r'A1')
    Desc = RTrim(Desc)
    #while 1:
    if Len(Desc) > 90:
        Look_At = xlPart
        Desc = Left(Desc, 90)
    #Res = LSh.Cells.Find(What= Left(Desc, 90), after= Start, LookIn= xlFormulas, LookAt= Look_At, SearchOrder= xlByRows, SearchDirection= xlNext, MatchCase= True, SearchFormat= True)
    Res=LSh.find_in_col_ret_row(Desc,FirstLangCol)
    #if Look_At == xlPart and not P01.IsEmpty(Res):
    #    Retry = ( RTrim(Res.Value) != RTrim(Desc) )  
    #    #Debug_Find_Diff Res.Value, Desc ' Debug
    #    if Retry:
            #If Len(Desc) >= 255 Then
            #   Debug.Print "Debug long string in Get_Language_Str"
            #End If
    #        Start = Res
    #        if FirstPos is None:
    #            FirstPos = Res
    #        else:
    #            if Res.Address == FirstPos.Address:
    #                Retry = False
    #                Res = None
    #if not (Retry):
    #    break
    if Res != None:
        return int(Res)
    else:
        return 0
        
    # VB2PY (UntranslatedCode) On Error GoTo 0
    if not P01.IsEmpty(Res):
        if not Res is None:
            _ret = Res.Row
            ## VB2PY (CheckDirective) VB directive took path 1 on 0
            _with12 = Res.Interior
            _with12.PatternColorIndex = xlAutomatic
            _with12.Color = 5296274
    return _ret

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Desc - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Look_At=xlPart - ByVal 
def Get_Language_Str(Desc, GenError=False, Look_At=xlPart):
    
    #------------------------------------------------------------------------------------------------------------------------------------------------
    # Replace the vbCr in the input string to be able to find in in the "Languages" sheet      ' 30.01.20:
    # Problem:
    # vbCr cant be used in an excel table (Languages sheet)
    # => It is replaced by '|' in the sheet
    # To identify the structure of the message an vbLf is also used.
    # - If the original string is stored in a dialog it contains cvCr & vbLf
    #   only the vbCr has to be replaced
    # - If the original string is stored in the VB code only vbCr is used
    #   therefore the cvLf is added in "Add_All_VBA_Strings_to_the_Languages_Sheet()"
    #   to get the visual line breaks.
    #   In this case the cvLf must also be added in this function
    Use_CrLf = False
    _ret = Desc
    if Desc == r'':
        return _ret
        # 23.01.20:
    Orig = Desc  # v1.04
    Desc = Replace(Desc, "\n",vbCr)
    Desc = Replace(Desc, r'| ', r'|')
    if InStr(Desc, vbCr + vbLf) > 0:
        Use_CrLf = True
        Desc = Replace(Desc, vbCr, r'|')
    else:
        Desc = Replace(Desc, vbCr, r'|' + vbLf)
    Res = __Get_Language_Str_Sub(Desc, GenError, Look_At)
    if Use_CrLf:
        _ret = Replace(Res, r'|', vbCr)
    else:
        _ret = Replace(Replace(Res, r'|' + vbLf, vbCr), r'| ' + vbLf, vbCr)
    if Res == Desc and Get_ExcelLanguage() != 0:                      # nicht in der Tabelle Languages: im Katalog der Web-Oberflaeche (csv/Web_Languages.csv) nachsehen  # v1.04
        try:  # v1.04
            from _web import web_i18n  # v1.04
            cat = web_i18n.catalog_text(Orig)  # v1.04
            if cat:  # v1.04
                _ret = cat.replace('\r\n', vbCr).replace('\n', vbCr)  # v1.04
        except Exception:  # v1.04
            pass  # v1.04
    return _ret

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Desc - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Look_At - ByVal 
def __Get_Language_Str_Sub(Desc, GenError, Look_At):
    _ret = ""
    
    #-------------------------------------------------------------------------------------------------------------------
    # Find the given Desc in the language sheet and return the
    # string in the actual language
    #
    if IsNumeric(Desc):
        _ret = Desc
        return _ret
    
    LSh = PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH)
    
    # test fast access to translation
    
    trans = LSh.find_in_col_ret_col_val(Desc,FirstLangCol,FirstLangCol + Get_ExcelLanguage(),cache=True)
    
    if trans != None:
        if trans!="":
            return trans
    
    _with13 = LSh
    Row = Find_Language_Str_Row(Desc, Look_At)
    if Row > 0:
        _ret = _with13.Cells(Row, FirstLangCol + Get_ExcelLanguage()).Value
        if _ret != r'':
            return _ret
    # The language string was not found
    if GenError:
        P01.MsgBox(r'Error translation missing in sheet "Languages" for:' + vbCr + r'  '' + Desc + r''', vbCritical, r'Error: Translation missing')
    else:
        #Debug.Print(r'*** Translation not found for:' + vbCr + Desc)
        pass

    if Row > 0:
        _ret = _with13.Cells(Row, FirstLangCol + 1).Value
        # Use the Enlish text if available  ' 26.01.20:
    if _ret == r'':
        _ret = Desc
    __Add_Entry_to_Languages_Sheet(Desc)
    # Add the german text to the 'Languages' sheet
        # 24.01.20:    
    return _ret

def __Change_Lang_in_MultiPage(o):
    Pg = Variant()
    #-------------------------------------------------
    for Pg in o.Pages:
        #Pg.Caption = Replace(Get_Language_Str(Replace(Pg.Caption, vbCr, "|"), False, xlWhole), "|", vbCr)   ' Old 30.01.20:
        Pg.Caption = Get_Language_Str(Pg.Caption, False, xlWhole)

def __Change_Language_in_Dialog(dlg):
    #o = Variant()
    #-------------------------------------------
    dlg.Caption = Get_Language_Str(dlg.Caption)
    for o in dlg.Controls:
        if o.ControlTipText != r'':
            o.ControlTipText = Get_Language_Str(o.ControlTipText)
        #Debug.Print o.Name
        #If o.Name = "Label12" Then
        #   Debug.Print "Debug"
        #End If
        # VB2PY (UntranslatedCode) On Error Resume Next
        if Left(o.Name, Len(r'MultiPage')) == r'MultiPage':
            __Change_Lang_in_MultiPage(o)
        elif Left(o.Name, Len(r'ListBox')) == r'ListBox':
            # There is no constant text in the ListBox dialog. It is loaded dymanicaly
            pass
        elif o.Caption != r'by Hardi' and Left(o.Caption, 4) != r'http' and o.Caption != r'*' and o.Caption != r'J':
            #o.Caption = Replace(Get_Language_Str(Replace(o.Caption, vbCr, "|"), False, xlWhole), "|", vbCr)   ' 30.01.20: Old:
            o.Caption = Get_Language_Str(o.Caption, False, xlWhole)
        # VB2PY (UntranslatedCode) On Error GoTo 0

def __Test_Change_Language_in_Dialog():
    #UT---------------------------------
    ## VB2PY (CheckDirective) VB directive took path 1 on PATTERN_CONFIG_PROG
    Copy_Select_GotoAct_Form.Show()

# Neutrale Speicherung der Tokens (siehe HOC_intern.md, Version 2.14): Ist CANONICAL_TOKENS an (Standard), stehen in den Zellen immer die deutschen Tokens (Rot, Gruen, AnAus, Tast);
# die Anzeige im Raster uebersetzt (Token_Display), eine Eingabe wird zurueckuebersetzt (Token_Canonical), beim Laden einer Datei wird jede Sprache umgewandelt (Token_Canonical_Any).
# Grund: Die Umstellung der Blaetter auf die Sprache (Update_Language_in_All_Sheets, oben mit return abgeschaltet) findet im Port nicht statt, die Zellen bleiben deutsch, der Code verglich sie
# aber mit den Tokens der gewaehlten Sprache: bei Nederlands (und jeder Sprache ausser Deutsch) passte nichts mehr.
CANONICAL_TOKENS = True  # v1.02
Token_Keys = ('Rot', 'Grün', 'AnAus', 'Tast')  # v1.02


def Token_Display(Value):  # v1.02
    # Anzeige eines gespeicherten Tokens in der eingestellten Sprache (nur mit CANONICAL_TOKENS; sonst unveraendert)
    if CANONICAL_TOKENS and isinstance(Value, str) and Value in Token_Keys:  # v1.02
        return Get_Language_Str(Value)  # v1.02
    return Value  # v1.02


def Token_Canonical(Value):  # v1.02
    # Eingabe oder Anzeigetext eines Tokens in einer Sprache -> das neutrale (deutsche) Token. Wie bisher zaehlt der erste Buchstabe (UCase(Left(Target, 1))). Anderer Text bleibt unveraendert.
    if not CANONICAL_TOKENS or not isinstance(Value, str):  # v1.02
        return Value  # v1.02
    text = Value.strip()  # v1.02
    if text == '' or text in Token_Keys:  # v1.02
        return Value  # v1.02
    shown = {key: Get_Language_Str(key) for key in Token_Keys}  # v1.02
    for key, display in shown.items():                                     # ganzes Wort in der eingestellten Sprache (oder deutsch)  # v1.02
        if text.upper() == display.upper() or text.upper() == key.upper():  # v1.02
            return key  # v1.02
    firsts = [key for key, display in shown.items() if display[:1].upper() == text[:1].upper()]  # v1.02
    if len(firsts) == 1 and len(text) <= max(len(shown[firsts[0]]), 1):     # eindeutiger erster Buchstabe, nicht laenger als das Token  # v1.02
        return firsts[0]  # v1.02
    return Value  # v1.02


DISPLAY_TRANSLATION = True      # Spaltenkoepfe und Namensspalte in der Anzeige uebersetzen (die Zellen bleiben unveraendert)  # v1.03
__NameCache = {}  # v1.03
__LibRowCache = {}                 # Zeile eines Makros in Lib_Macros (unabhaengig von der Sprache: bleibt beim Sprachwechsel erhalten, damit die Suche nicht noch einmal laeuft)  # v1.03
# Zeilentypen der Tabelle Languages je Seitenart: (Zelle, Kommentar)
__PageTypes = {'DCC': ('Cell_DCC', 'Comment_DCC'), 'LNet': ('Cell_LNET', 'Comment_LNet'), 'Selectrix': ('Cell_SX', 'Comment_SX'), 'CAN': ('Cell_CAN', 'Comment_CAN')}  # v1.03


def __Norm(Txt):  # v1.03
    return re.sub(r'\s+', ' ', str(Txt)).strip().lower()  # v1.03


def __Pick(Row, Lang):  # v1.03
    # Text einer Zeile der Tabelle Languages in der Sprache; fehlt er (oder steht ToDo darin): English, dann Deutsch. Der Anteil nach dem Kennzeichen (Paragraphenzeichen) gehoert nicht dazu.
    for c in (Lang, 1, 0):  # v1.03
        if c < len(Row) - 2:  # v1.03
            txt = str(Row[2 + c]).split('§')[0]  # v1.03
            if txt.strip() != '' and not txt.strip().lower().startswith('todo'):  # v1.03
                return txt  # v1.03
    return ''  # v1.03


def __Cell_Pos(Addr):  # v1.03
    m = re.match(r'^([A-Za-z]+)(\d+)$', str(Addr).split('§')[0].strip())  # v1.03
    if not m:  # v1.03
        return None  # v1.03
    col = 0  # v1.03
    for ch in m.group(1).upper():  # v1.03
        col = col * 26 + ord(ch) - 64  # v1.03
    return int(m.group(2)) - 1, col - 1  # v1.03


def __Find_Header_Pos(Data, Pos, Texts, Used):  # v1.05
    # Position der Ueberschrift: die Adresse der Tabelle Languages, wenn dort der Text steht; sonst die erste Zelle der Zeile mit diesem Text (im Web sind Spalten eingefuegt: Icon, Name)  # v1.05
    row = Data[Pos[0]]  # v1.05
    candidates = [Pos[1]] + [c for c in range(len(row)) if c != Pos[1]]  # v1.05
    for c in candidates:  # v1.05
        if c < len(row) and (Pos[0], c) not in Used and __Norm(str(row[c]).partition('§')[0]) in Texts:  # v1.05
            return (Pos[0], c)  # v1.05
    return None  # v1.05


def __Tip_From_Catalog(Tip, Lang):  # v1.06
    # Tooltip einer Ueberschrift in der Sprache Lang aus dem Katalog der Web-Oberflaeche (Schluessel: der Text mit einfachen Leerzeichen); sonst unveraendert  # v1.06
    try:  # v1.06
        from _web.web_i18n import catalog_text  # v1.06
        flat = re.sub(r'\s+', ' ', str(Tip)).strip()  # v1.06
        if flat == '':  # v1.06
            return Tip  # v1.06
        found = catalog_text(flat, Lang)  # v1.06
        return found if found and found != flat else Tip  # v1.06
    except Exception:  # noqa: BLE001  # v1.06
        return Tip  # v1.06


def __Header_Cells(Sh, Lang):  # v1.03
    # {(Zeile, Spalte): Text} der Kopfzeilen eines Datenblatts in der Sprache Lang (0-basiert). Nur Zellen, deren Text noch einer der Texte der Tabelle Languages ist (nicht vom Anwender geaendert).
    result = {}  # v1.03
    pid = str(M25.Page_ID)  # v1.03
    cell_types = ('Cell',) + __PageTypes.get(pid, ('', ''))[:1]  # v1.03
    comment_types = ('Comment',) + __PageTypes.get(pid, ('', ''))[1:]  # v1.03
    rows = PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH).tksheet.data  # v1.03
    comments = {}  # v1.03
    for row in rows[FirstLangRow - 1:]:  # v1.03
        if len(row) > 3 and str(row[0]) in comment_types and str(row[1]).strip() != '':  # v1.03
            comments[str(row[1]).split('§')[0].strip().upper()] = row  # v1.03
    data = Sh.tksheet.data  # v1.03
    used = set()  # v1.05
    for row in rows[FirstLangRow - 1:]:  # v1.03
        if len(row) > 3 and str(row[0]) in cell_types and str(row[1]).strip() != '':  # v1.03
            pos = __Cell_Pos(row[1])  # v1.03
            # if pos is None or pos[0] >= len(data) or pos[1] >= len(data[pos[0]]):  # v1.05 (entfallen)
            if pos is None or pos[0] >= len(data):  # v1.05
                continue  # v1.03
            texts = {__Norm(str(row[2 + i]).split('§')[0]) for i in range(len(row) - 2)}  # v1.05
            pos = __Find_Header_Pos(data, pos, texts, used)  # v1.05
            if pos is None:  # v1.05
                continue  # v1.05
            used.add(pos)  # v1.05
            cur = str(data[pos[0]][pos[1]])  # v1.03
            label, _, tip = cur.partition('§')  # v1.03
            # if label.strip() == '' or __Norm(label) not in {__Norm(str(row[2 + i]).split('§')[0]) for i in range(len(row) - 2)}:  # v1.05 (entfallen)
            if label.strip() == '':  # v1.05
                continue  # v1.03
            new = __Pick(row, Lang)  # v1.03
            if new == '':  # v1.03
                continue  # v1.03
            if '§' in cur:  # v1.03
                crow = comments.get(str(row[1]).split('§')[0].strip().upper())  # v1.03
                new_tip = __Pick(crow, Lang) if crow is not None else ''  # v1.03
                # new = new + '§' + (new_tip if new_tip != '' else tip)  # v1.03 (entfallen)
                new = new + '§' + (new_tip if new_tip != '' else __Tip_From_Catalog(tip, Lang))  # v1.06: ohne Eintrag in Languages der Text aus dem Katalog
            result[pos] = new  # v1.03
    try:  # v1.05: Ueberschriften ohne Eintrag in der Tabelle Languages (Name, LED/ Sound Kanal ...): Katalog der Web-Oberflaeche
        from _web.web_i18n import catalog_text  # v1.05
        for r in ({p[0] for p in result} or {1}):  # v1.05
            for c in range(len(data[r]) if r < len(data) else 0):  # v1.05
                if (r, c) in result:  # v1.05
                    continue  # v1.05
                cur = str(data[r][c])  # v1.05
                label, _, tip = cur.partition('§')  # v1.05
                flat = re.sub(r'\s+', ' ', label).strip()  # v1.05
                if flat == '':  # v1.05
                    continue  # v1.05
                new = catalog_text(flat, Lang)  # v1.05
                new_tip = __Tip_From_Catalog(tip, Lang) if '§' in cur else tip  # v1.06
                if (new and new != flat) or (new_tip != tip):  # v1.06: die Ueberschrift und/oder der Tooltip stehen im Katalog
                    # result[(r, c)] = new + ('§' + tip if '§' in cur else '')  # v1.05 (entfallen)
                    result[(r, c)] = (new if new and new != flat else label) + ('§' + new_tip if '§' in cur else '')  # v1.06
    except Exception:  # noqa: BLE001  # v1.05
        pass  # v1.05
    return result  # v1.03


def __Display_Name(Config, Lang):  # v1.03
    key = (Config, Lang)  # v1.03
    if key not in __NameCache:  # v1.03
        name = ''  # v1.03
        try:  # v1.03
            import proggen.M09_Select_Macro as M09SM  # v1.03
            if Config not in __LibRowCache:  # v1.03
                __LibRowCache[Config] = M09SM.Find_Macro_in_Lib_Macros_Sheet(Config)  # v1.03
            LibMacRow = __LibRowCache[Config]  # v1.03
            if LibMacRow > 0:  # v1.03
                name = M09SM.Get_Language_Text(LibMacRow, M02.SM_LName_COL, Lang)  # v1.03
                if name == '':  # v1.03
                    name = PG.ThisWorkbook.Sheets(M02.LIBMACROS_SH).Cells(LibMacRow, M02.SM_Name__COL)  # v1.03
            # elif str(Config).startswith('//'):  # v1.03 (entfallen v1.07)
                # name = 'Pico Config'  # v1.03 (entfallen v1.07: Testrest, setzte bei Pins LED Bus, LED Nummer, NextLED, Reserve LED nach dem PGF-Import den Namen Pico Config)
            elif 'Pattern' in str(Config):  # v1.03
                name = Get_Language_Str('Muster') + ' Pattern_Configurator'  # v1.03
        except Exception:  # v1.03
            name = ''  # v1.03
        __NameCache[key] = str(name) if name is not None else ''  # v1.03
    return __NameCache[key]  # v1.03


# LM_COLUMN_LABEL = 'LM-Anschluss'  # v1.08: neuer Name der Spalte LED/ Sound Kanal (Anzeige)  # v1.09 (entfallen)
LM_COLUMN_LABEL = 'LM-Ausgang'  # v1.08: neuer Name der Spalte LED/ Sound Kanal (Anzeige)  # v1.09
# LM_COLUMN_TIP = 'Benutzter LM-Ausgang (Lichtmaschine Ausgang). 0 = Standard, 1 = Taster. Wird automatisch vom Programm geschrieben. Achtung: Nur ändern, wenn die Einstellung „Spalte LM-Anschluss in der Tabelle änderbar“ eingeschaltet ist.'  # v1.08  # v1.09 (entfallen)
LM_COLUMN_TIP = 'Benutzter LM-Ausgang (LichtMaschine Ausgang). 0 = Standard, 1 = Taster. Wird automatisch vom Programm geschrieben. Achtung: Nur ändern, wenn die Einstellung „Spalte LM-Ausgang in der Tabelle änderbar“ eingeschaltet ist.'  # v1.09  # v5.74


def Get_Display_Cells(Sh):  # v1.03
    # Anzeige der Kopfzeilen und der Namensspalte eines Datenblatts in der eingestellten Sprache: {(Zeile, Spalte): Text} (0-basiert). Die Zellen selbst bleiben unveraendert (wie bei den Tokens).
    # Die Namen werden aus den Makros der Spalte Config neu bestimmt (wie Update_Language_Name_Column_in_Sheet in Excel), auch in Deutsch: Ein Name kann beim Laden in einer anderen Sprache entstanden sein.
    result = {}  # v1.03
    if not DISPLAY_TRANSLATION:  # v1.03
        return result  # v1.03
    try:  # v1.03
        import proggen.M28_Diverse as M28  # v1.03
        if not M28.Is_Data_Sheet(Sh):  # v1.03
            return result  # v1.03
        M25.Make_sure_that_Col_Variables_match(Sh)  # v1.03
        lang = Get_ExcelLanguage()  # v1.03
        if lang != 0:  # v1.03
            result.update(__Header_Cells(Sh, lang))  # v1.03
        if M25.LanName_Col > 0 and M25.Config__Col > 0:  # v1.03
            data = Sh.tksheet.data  # v1.03
            for r in range(M02.FirstDat_Row - 1, len(data)):  # v1.03
                row = data[r]  # v1.03
                if M25.Config__Col - 1 < len(row) and M25.LanName_Col - 1 < len(row):  # v1.03
                    cfg = str(row[M25.Config__Col - 1])  # v1.03
                    if cfg.strip() != '':  # v1.03
                        name = __Display_Name(cfg, lang)  # v1.03
                        if name != '' and name != str(row[M25.LanName_Col - 1]):  # v1.03
                            result[(r, M25.LanName_Col - 1)] = name  # v1.03
        # v1.08: Die Spalte LED/ Sound Kanal heisst jetzt LM-Anschluss (Anzeige; die Zelle bleibt unveraendert)
        c = M25.LED_Cha_Col - 1  # v1.08
        hr = M02.Header_Row - 1  # v1.08
        data = Sh.tksheet.data  # v1.08
        if c >= 0 and hr < len(data) and c < len(data[hr]):  # v1.08
            cur = str(result.get((hr, c), data[hr][c]))  # v1.08
            label, sep, tip = cur.partition('§')  # v1.08
            if label.strip() != '':  # v1.08
                new_label = LM_COLUMN_LABEL  # v1.08
                new_tip = tip  # v1.08
                if sep:  # v1.08
                    flat_tip = re.sub(r'\s+', ' ', tip).strip()  # v1.08
                    if lang == 0:  # v1.08
                        new_tip = LM_COLUMN_TIP if flat_tip.startswith('Benutzter LED Kanal') else tip  # v1.08
                if lang != 0:  # v1.08
                    try:  # v1.08
                        from _web.web_i18n import catalog_text  # v1.08
                        new_label = catalog_text(LM_COLUMN_LABEL, lang) or LM_COLUMN_LABEL  # v1.08
                        if sep:  # v1.08
                            new_tip = catalog_text(LM_COLUMN_TIP, lang) or tip  # v1.08
                    except Exception:  # noqa: BLE001  # v1.08
                        pass  # v1.08
                result[(hr, c)] = new_label + (sep + new_tip if sep else '')  # v1.08
    except Exception:  # v1.03
        return {}  # v1.03
    return result  # v1.03

__AnyTokenMap = {}  # v1.02


def Token_Canonical_Any(Value):  # v1.02
    # Beim Laden einer Datei: ein Token in IRGENDEINER Sprache der Tabelle Languages (zum Beispiel "Aan uit" aus einer niederlaendischen Datei) -> das neutrale (deutsche) Token. Anderer Text bleibt.
    if not CANONICAL_TOKENS or not isinstance(Value, str) or Value.strip() == '' or Value in Token_Keys:  # v1.02
        return Value  # v1.02
    if not __AnyTokenMap:  # v1.02
        try:  # v1.02
            LSh = PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH)  # v1.02
            for key in Token_Keys:  # v1.02
                Row = Find_Language_Str_Row(key)  # v1.02
                if Row:  # v1.02
                    for c in range(FirstLangCol, FirstLangCol + 7):                          # die 7 Sprachen der Tabelle Languages (M30.LastUsedColumnInRow geht im Port nicht)  # v1.02
                        txt = str(LSh.Cells(Row, c))  # v1.02
                        if txt.strip() != '':  # v1.02
                            __AnyTokenMap.setdefault(txt.strip().upper(), key)  # v1.02
                __AnyTokenMap.setdefault(key.upper(), key)  # v1.02
        except Exception:  # v1.02
            return Value  # v1.02
    return __AnyTokenMap.get(Value.strip().upper(), Value)  # v1.02


def Language_Changed():  # v1.02
    # Nach einem Wechsel der Sprache (Programm Einstellungen): die von der Sprache abhaengigen Zwischenspeicher leeren
    global Red_T, Green_T, OnOff_T, Tast_T  # v1.02
    Red_T = Green_T = OnOff_T = Tast_T = r''                               # Set_Tast_Txt_Var bestimmt sie neu  # v1.02
    __AnyTokenMap.clear()  # v1.02
    __NameCache.clear()  # v1.03
    try:  # v1.02
        for Sh in PG.ThisWorkbook.sheets:  # v1.02
            if getattr(Sh, 'searchcache', None) is not None:  # v1.02
                Sh.searchcache = {}                                        # Suchergebnisse der Tabelle Languages usw.  # v1.02
    except Exception:  # v1.02
        pass  # v1.02
    try:  # v1.02
        import proggen.M10_Par_Description as M10  # v1.02
        M10.Reset_Par_Prefix_Cache()  # v1.02
    except Exception:  # v1.02
        pass  # v1.02


def Set_Tast_Txt_Var(ForceUpdate=False):
    #-----------------------------------------------------------
    global Red_T,Green_T,OnOff_T,Tast_T
    
    if ForceUpdate or Red_T == r'':
        if CANONICAL_TOKENS:  # v1.02
            Red_T, Green_T, OnOff_T, Tast_T = r'Rot', r'Grün', r'AnAus', r'Tast'  # v1.02
            return  # v1.02
        Red_T = Get_Language_Str(r'Rot')
        Green_T = Get_Language_Str(r'Grün')
        OnOff_T = Get_Language_Str(r'AnAus')
        Tast_T = Get_Language_Str(r'Tast')

def __Test_Translations():
    global __Check_Languages, __Test_Language
    
    Res = String()
    #UT----------------------------
    # Check it the translation works correct
    __Check_Languages = True
    Debug.Print(vbCr + r'-------------------------------------------')
    Res = G00.InputBox(r'Input the Language number' + vbCr + r' 0 = German' + vbCr + r' 1 = English' + vbCr + r' 2 = Dutch' + vbCr + r' 3 = French' + vbCr + r' 4 = Italian' + vbCr + r' 5 = Spain' + vbCr + r' 6 = Danish')
    if not IsNumeric(Res):
        return
    __Test_Language = P01.val(Res)
    __Update_Language_in_All_Sheets()

    ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
    __Change_Language_in_Dialog(Select_ProgGen_Dest_Form)
    __Change_Language_in_Dialog(Select_ProgGen_Src_Form)
    __Change_Language_in_Dialog(SelectMacros_Form)
    __Change_Language_in_Dialog(SelectMacrosTreeForm)
    __Change_Language_in_Dialog(StatusMsg_UserForm)
    __Change_Language_in_Dialog(UserForm_Connector)
    __Change_Language_in_Dialog(UserForm_Description)
    __Change_Language_in_Dialog(UserForm_DialogGuide1)
    __Change_Language_in_Dialog(UserForm_Header_Created)
    __Change_Language_in_Dialog(UserForm_House)
    __Change_Language_in_Dialog(UserForm_Options)
    __Change_Language_in_Dialog(UserForm_Other)
    __Change_Language_in_Dialog(UserForm_Protokoll_Auswahl)
    __Change_Language_in_Dialog(UserForm_Select_Typ_DCC)
    __Change_Language_in_Dialog(UserForm_Select_Typ_SX)
    __Change_Language_in_Dialog(Wait_CheckColors_Form)
    __Change_Language_in_Dialog(Import_Hide_Unhide)
    __Change_Language_in_Dialog(Select_COM_Port_UserForm)
    Set_Tast_Txt_Var(ForceUpdate=True)
    #UserForm_DialogGuide1.Show ' Debug

# VB2PY (UntranslatedCode) Option Explicit
# Attention: One of the following preprcessor constants have to be defined in
# "Extras / Eigenschafteb VBA Projekt"'
#   PATTERN_CONFIG_PROG
#   PROG_GENERATOR_PROG
#
# Other languages could be added in the hidden sheet LANGUAGES_SH = "Languages"
# In addition Get_ExcelLanguage() must be adapted
# Current languages:
#  0 = German
#  1 = English
#  2 = Dutch
#  3 = French
#  4 = Italian  (Prog_Generator only)
#  5 = Spain        "
#  6 = Danish       "
# Strings which have not been translated could be found with
# The seach expression '[!r]("'  and ' "'   (Without ')
# and enabled "Mit Mustervergleich"
#   See also: https://docs.microsoft.com/de-de/office/vba/language/reference/user-interface-help/wildcard-characters-used-in-string-comparisons
# They could be translated by inserting 'Get_Language_Str'
#
#
# There are a lot of different locations where text messages are used:
# - In the sheets
# - Error messages in the sheets which are shown on certain condition
# - Hints in the sheets
# - Dialog boxes
#   - Some of them are changed from the program code
#   - Some messages are located in separate sheets: Special_Mode_Dlg, Par_Description
# - In the program code
# - Buttons
# - The Hotkeys have also to be adapted in the dialogs and single buttons
# - In the configuration files *.MLL_pcf
#   - Variable names
#   - Text messages
# - ...
#
# Some messages in the program are only called in case of an error.
# => They are not added automatically to the 'Languages' sheet
# ==> This is done by calling Add_All_VBA_Strings_to_the_Languages_Sheet()
#
# Location for the translations
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# - The most translations are stored in the hidden "Languages"
# - Some translations are stored in different locations
#   - The start page contains one text box for each language.
#     This is used because here several colors and fonts are used.
#     Normaly only the box which contains the current language
#     is visible. The language number is stored in the field
#     "Alternativtext" which could be changed using the right mouse
#     and the menu "Größe und Eigneschaften".
#     The "Alternativtext" mut contain the keyword "Language:"
#     Example: "Language: 0"
#     If a new language is created one text box has to be copied
#     and translated and the "Alternativtext" has to be changed to
#     the new number.
#   - The text messages in the example sheets in the Pattern_Configurator
#     have an own text box for each language. Here only the text box
#     for the actual language is visible. This method is used to be
#     independand from the Excel program. The number after the
#     keyword "msoTextBox" defines the language number. Old *.MLL_pcf
#     don't have a tailing number they are always shown.
#   - The buttons in the "Morsecode" sheet use a button for each
#     language fo the same reason as the text boxes.
#     (See Activate_Language_in_Example_Sheet(ByVal sh As Worksheet)
#     The Language number is stored in the "AlternativeText".
#   - Dialog functions which select their data form an Excel sheet
#     like the "SelectMacros_Form" or the "UserForm_Other" use
#     separate columns in the sheets "Lib_Macros" and "Par_Description
#
#
#
# Language specific messages in the example sheets                          ' 11.02.20:
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# Different languages could be used in the "msoTextBox" lines in the example sheets.
# The language number is added to the token:
#  "msoTextBox0" = German
#  "msoTextBox1" = Englisch
#  "msoTextBox2" = Dutch
#  "msoTextBox3" = French
# All Lines starting with "msoTextBox" are loaded to the sheet, but only the
# text box with the current language is visible. The Language is stored in
# ShapeRange.AlternativeText = "Language: 0"
# If the line line starts with "msoTextBox" it's an old file without different languages.
# This textbox is always shown.
# If the token has a tailing number it's assumed that there are matching lines for all languages.
# If the current language is missing nothing is displayed ;-( => It's importand to update
# the examples if a new language is added
#
#
#
# Debuging with othwer languages
# If this flag is not set the language could be changed
# temporary with the function "Test_Translations()"
#--------------------------------------------------------------------------------------------------------------
#UT-------------------------------------------------------
## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
#-------------------------------------------------------------------------------
## VB2PY (CheckDirective) VB directive took path 1 on 0
#-------------------------------------------------
#--------------------------------------------------------------------
#UT--------------------------------------------
#----------------------------------
## VB2PY (CheckDirective) VB directive took path 1 on PATTERN_CONFIG_PROG
#-----------------------------------
## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
#------------------------------------------
#----------------------------------------------
#---------------------------------------------
#UT---------------------------------
#-------------------------------------------------------------
#UT-------------------------------------
#-------------------------------------------------------
#------------------------------------------------------------
#------------------------------------------------------
#--------------------------------------------------------------------------------------------------------------
## VB2PY (CheckDirective) VB directive took path 1 on True
#------------------------------------------------------------------------------------------------------------------------------------------------
#-------------------------------------------------------------------------------------------------------------------
#-------------------------------------------------
#-------------------------------------------
#UT---------------------------------
#-----------------------------------------------------------
#UT----------------------------
