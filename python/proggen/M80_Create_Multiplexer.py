# Datei-Version: 1.23 (2026-12-30) - M80_Create_Multiplexer.py
# Name: M80_Create_Multiplexer.py
# Path: proggen/M80_Create_Multiplexer.py
# Version: 1.23
# Last Update: 2026-12-30
# Author: Harold Linke, Misha van der Stam, moosbewohner
# Licence: GPL V3
# History of Change:
#   1.23  2026-12-30  Issue 528: Bei „Single LEDs“ beginnt jede weitere Gruppe direkt hinter der vorigen, das Ausschalt-Muster umfasst alle LEDs der Gruppe. Zeilen mit '# v1.23'
#   1.22 2026-12-17 Originale Makroanbindung, RandMux-Steuerung und unabhängige Playlists reparieren.
# -*- coding: utf-8 -*-
#
#         Write header
#
# * Version: 1.21
# * Author: Harold Linke
# * Date: January 1st, 2020
# * Copyright: Harold Linke 2020
# *
# *
# * MobaLedCheckColors on Github: https://github.com/haroldlinke/MobaLedCheckColors
# *
# *
# * History of Change
# * V1.00 10.03.2020 - Harold Linke - first release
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

from vb2py.vbfunctions import *
from vb2py.vbdebug import *
from pathlib import Path  # v1.22
import ExcelAPI.XLA_Application as X02  # v1.22
import ExcelAPI.XLA_Application as P01  # v1.22
import proggen.M02_Public as M02  # v1.22
import proggen.M09_Language as M09  # v1.22
import proggen.M25_Columns as M25  # v1.22
import proggen.M30_Tools as M30  # v1.22
from headless import headless_multiplexer as MUX  # v1.22
def Cells(*args):  # v1.22
    return X02.Cells(*args)  # v1.22

def val(value):  # v1.22
    return P01.val(value)  # v1.22
def Get_Language_Str(value):  # v1.22
    return M09.Get_Language_Str(value)  # v1.22
def AddSpaceToLen(*args):  # v1.22
    return M30.AddSpaceToLen(*args)  # v1.22

def Add_Variable_to_DstVar_List(name):  # v1.22
    from proggen.M06_Write_Header_SW import Add_Variable_to_DstVar_List as register  # v1.22
    return register(name)  # v1.22

"""----------------------------------------------------------------
 Module made by Misha 21-4-2020, Bug 'Brightness' fixed 3-5-2020 by Misha.
 Updated 26-5-2020 by Misha. Now compatible with Multiplexer 0.99a.

 This code is used by the Multiplexer macros and needs integration in the MobaLedLib Program Generator.

----------------------------------------------------------------

 ToDo:
 - Support the LED_Channel
 - Control the Multiplexer by DCC/Switch/Variable
   - Change the displayed pattern
   - Enable/Disable the whole multiplexer
# VB2PY (CheckDirective) VB directive took path 1 on VBA7

"""

Version = 'v0.99'
Multiplexer_INI_FILE_NAME = 'Multiplexer.ini'
MltPlxr = int()
__FirstOneInGroup = Boolean()

def Get_Multiplexer_Group(Res, Description, Row):
#     _ret = ""  # v1.22 (entfallen)
#     LStr = String()  # v1.22 (entfallen)
    global __FirstOneInGroup  # v1.22
    _ret = ""
    LStr = String()  # v1.22

    RStr = String()

    p_str = String()

    Parts = vbObjectInitialize(objtype=String)

    LedsInGroup = Integer()

    Groups = Integer()

    Cmd = String()

    i = Integer()

    LEDCnt = Integer()

    Options = Integer()
    #----------------------------------------------------------------
    #   Added by Misha 29-03-2020
    #   Needed for multipling group of Leds with 'Multiplexer' commands
    # Multiplexer_<Value>(#LED, #InCh, #LocInCh, Brightness, Groups, Options, RndMinTime, RndMaxTime, #CtrMode, ControlNr, NumOfLEDs)
    # Param:                0      1      2         3           4       5          6           7          8         9        10
    LStr = Left(Res, InStr(Res, ')'))
    RStr = Mid(Res, InStr(Res, ')') + 1)
    Cmd = Left(Res, InStr(Res, '('))
    Parts = Split(Mid(LStr, Len(Cmd) + 1, Len(Res) - Len(RStr) - 1), ',')
    from multiplexer_parallel import MODE, Layout  # v1.22
    if Parts(8).strip() == MODE:  # v1.22
        _, params = MUX.split_call(Res)  # v1.22
        section = 'Multiplexer_' + str(Cells(Row,M25.Descrip_Col).Value)  # v1.22
        plan = Layout.load(MUX.read_ini(),section)  # v1.22
        if (int(params[5]),int(params[9]),int(params[10])) != (plan.inputs,int(plan.section()[1]['ControlNr']),plan.count):  # v1.22
            raise ValueError('Multiplexer: ' + section)  # v1.22
        if int(val(Cells(Row,M25.LocInCh_Col).Value)) != plan.inputs:  # v1.22
            raise ValueError('Multiplexer: LocInCh')  # v1.22
        enable = Parts(1).strip()  # v1.22
        if enable == '[Multiplexer]':  # v1.22
            enable = 'SI_1'  # v1.22
        return ''.join(__Add_Description('  '+line,section,True) for line in plan.commands(int(params[0]),params[2],enable))  # v1.22
    MUX.validate_selection(MUX.read_ini(), "Multiplexer_" + str(Cells(Row, M25.Descrip_Col).Value), int(val(Parts(5))))  # v1.22
    LEDCnt = val(Parts(0))
    Groups = val(Parts(4))
    Options = val(Parts(5))
#     LedsInGroup = val(__ReadIniFileString('Multiplexer_' + Cells(Row, Descrip_Col).Value, 'Number_Of_LEDs'))  # v1.22 (entfallen)
#     LedsInGroup = val(__ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'Number_Of_LEDs'))  # v1.22 (entfallen)
    LedsInGroup = val(ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'Number_Of_LEDs'))  # v1.22
    # Added: "val" to prevent crash
    Single = ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'LED_Type') == 'Single LEDs'  # v1.23
    Channels = int(LedsInGroup) * (1 if Single else 3)  # v1.23
    __FirstOneInGroup = True
    for i in vbForRange(1, Groups):
        # p_str = p_str + __Create_Multiplexer(Trim(LStr), LEDCnt +  ( i - 1 )  * LedsInGroup, Description, Row)  # v1.23 (entfallen)
        p_str = p_str + __Create_Multiplexer(Trim(LStr), LEDCnt if Single else LEDCnt + (i - 1) * LedsInGroup, Description, Row, (i - 1) * int(LedsInGroup) if Single else 0, Channels)  # v1.23
        __FirstOneInGroup = False
    _ret = p_str
    return _ret

# def __Create_Multiplexer(Res, LEDCnt, Description, Row):  # v1.23 (entfallen)
def _shift_start(LEDCnt, Meta, Shift):  # v1.23
    """Adresse und zweiter Parameter eines Musters, das um Shift einzelne LEDs verschoben ist (die unteren zwei Bit sind der Startkanal 0 bis 2)"""  # v1.23
    if Shift == 0:  # v1.23
        return str(LEDCnt), Meta  # v1.23
    Meta = int(val(Meta))  # v1.23
    Delta, Start = divmod(Shift + (Meta & 3), 3)  # v1.23
    return str(LEDCnt + Delta), str(Meta - (Meta & 3) + Start)  # v1.23

def _stop_pattern(Channels):  # v1.23
    """Muster, das alle Kanäle der Gruppe ausschaltet (2 Bit je Kanal)"""  # v1.23
    Bytes = (Channels * 2 + 7) // 8  # v1.23
    return 'XPatternT1(#LED,' + str(4 + (Bytes * 8 - Channels * 2) * 32) + ',LOC_INCH0+0,' + str(Channels) + ',0,128,0,PM_NORMAL,1 sec' + ',0' * Bytes + ')'  # v1.23
def __Create_Multiplexer(Res, LEDCnt, Description, Row, Shift=0, Channels=12):  # v1.23
    global MltPlxr  # v1.22
    _ret = ""
    ProgDir = Variant()

    Map = String()

    FileName = Variant()

    IniFileName = String()

    Nr = Integer()

    LStr = String()

    RStr = String()

    Cmd = String()

    RdCmd = String()

    Parts = vbObjectInitialize(objtype=String)

    MltplxrOptions = Integer()

    binOptions = String()

    ParOpt = Integer()

    DstVar = String()

    InCh = String()

    LocInCh = String()

    Brightness = Integer()

    RndMinTime = int()

    RndMaxTime = int()

    Tmp = String()

    ReadStr = String()

    RandomDescription = String()

    OptionName = Variant()

    OptionPattern = Variant()

    RestPartsFrom6 = String()

    PartsCount = Variant()

    PartNr = Integer()

    OptionNr = Integer()
    #---------------------------------------------------------------------------------------------------------------
    #  Dim INCH_RND As String, ReadLines() As String, Line As Variant, LastLine As Long, FoundCmd As Boolean
    #    IniFileName = Get_MyExampleDir() & "\" & Multiplexer_INI_FILE_NAME
#     Map = Environ(M02.Env_USERPROFILE) + '\\Documents\\' + 'MyPattern_Config_Examples'  # v1.22 (entfallen)
#     IniFileName = Map + '\\' + Multiplexer_INI_FILE_NAME  # v1.22 (entfallen)
    IniFileName = str(MUX.ini_path())  # v1.22
    ProgDir = IniFileName
#     if Dir(ProgDir, vbDirectory) == '':  # v1.22 (entfallen)
    if not Path(ProgDir).is_file():  # v1.22
        MsgBox(Get_Language_Str('Fehler das Verzeichnis existiert nicht:') + vbCr + '  \'' + ProgDir + '\'', vbCritical, Get_Language_Str('Multiplexer Verzeichnis nicht vorhanden'))
        return _ret
    if not Dir(IniFileName) != '':
        MsgBox(Get_Language_Str('Fehler die Datei existiert nicht:') + vbCr + '  \'' + IniFileName + '\'', vbCritical, Get_Language_Str('Multiplexer Datei nicht gefunden!'))
        return _ret
    LStr = Left(Res, InStr(Res, ')'))
    RStr = Mid(Res, InStr(Res, ')') + 1)
    Cmd = Left(Res, InStr(Res, '(') - 1)
    Parts = Split(Mid(Left(LStr, InStr(Res, ')') - 1), Len(Cmd) + 1, Len(Res) - Len(RStr) - 1), ',')
    # Multiplexer_<Value>(#LED, #InCh, #LocInCh, Brightness, Groups, Options, RndMinTime, RndMaxTime, CtrMode, ControlNr, NumOfLEDs)
    #                Param: 0      1      2         3           4       5          6           7         8         9        10
    InCh = Parts(1)
    # Input Channel
#     if InCh == ' [Multiplexer]':  # v1.22 (entfallen)
    if InCh.strip() == '[Multiplexer]':  # v1.22
        InCh = ' SI_1'
        # 10.02.21: Misha
    LocInCh = Parts(2)
    # local Input Channel
    Brightness = val(Trim(Parts(3)))
    MltplxrOptions = val(Trim(Parts(5)))
    # Which patterns should be seen on the LED display of the Multiplexer command. Decimal number represents a binary value.
    ParOpt = __Count_Ones(val(Parts(5)))
    # Number off 1's (binary number off patterns to display) needed to add the correct number of INCH parameters to counter.
    RndMinTime = val(Trim(Parts(6)))
    # Minimum Time for the Random Function to switch to next pattern
    RndMaxTime = val(Trim(Parts(7)))
    # Maximum Time for the Random Function to switch to next pattern
    if MltplxrOptions <= 0:
        # If there are zero Options then no patterns can be displayed.
        _ret = '  // No Patterns for command : ' + Res + vbCrLf
        return _ret
    # Syntax for reading INI file
    # Section = "Test_Multiplexer_RGB_Ext4"              ' Cmd
    # KeyName = "Option 1 Name"                     ' Variable Name
    # Value   = ReadIniFileString(Section, KeyName) ' Variable Value
    #---------------------------------------------------------------------------------------------------------------
    # Create Multiplexer Line with RandMux()  # v1.22
    #---------------------------------------------------------------------------------------------------------------
#     Description = __ReadIniFileString('Multiplexer_' + Cells(Row, Descrip_Col).Value, 'Description')  # v1.22 (entfallen)
#     ReadStr = ReadStr + vbCrLf + __Add_Description('  // ' + Res, '- Excel row ' + Row + ' - ' + Description, True)  # v1.22 (entfallen)
#     Description = __ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'Description')  # v1.22 (entfallen)
    Description = ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'Description')  # v1.22
    ReadStr = ReadStr + vbCrLf + __Add_Description('  // ' + Res, '- Excel row ' + str(Row) + ' - ' + Description, True)  # v1.22
    # Comment about Multiplexer
    if __FirstOneInGroup:
        # DstVar = 'MltPlxr' + MltPlxr  # v1.22 (entfallen)
#         DstVar = 'MltPlxr' + str(MltPlxr)  # v1.22  # v1.22 (entfallen)
#         MltPlxr = MltPlxr + 1  # v1.22 (entfallen)
#         Tmp = Add_Variable_to_DstVar_List(DstVar)  # v1.22 (entfallen)
#         RandomDescription = 'Trigger for Counter in ' + Cmd + ' with Destination Variable : ' + DstVar  # v1.22 (entfallen)
#         ReadStr = ReadStr + __Add_Description('  Random(' + DstVar + ',' + InCh + ', RF_SEQ,' + Parts(6) + ',' + Parts(7) + ', 5 Sec, 5 Sec)', RandomDescription, True)  # v1.22 (entfallen)
#         ReadStr = ReadStr + __Add_Description('  Counter(' + Trim(Parts(8)) + ',' + DstVar + ',' + InCh + ', 0 Sek' + __Options_INCH(LocInCh, ParOpt) + ')', RandomDescription, False)  # v1.22 (entfallen)
        # Ausgang 0 schaltet aus. Die gewählten Muster belegen lückenlos die Ausgänge 1 bis ParOpt.  # v1.22
        mode = '0' if 'CF_RANDOM' in Parts(8) else 'RF_SEQ'  # v1.22
        first = LocInCh.strip()  # v1.22
        line = f'  RandMux({first}+0, {first}+{int(ParOpt)}, {InCh.strip()}, {mode}, {Parts(6).strip()}, {Parts(7).strip()})'  # v1.22
        ReadStr += __Add_Description(line, Description, True)  # v1.22
    #---------------------------------------------------------------------------------------------------------------
    # Create Pattern Lines
    #---------------------------------------------------------------------------------------------------------------
    # PatternT(x)(Start LED, Brightness Level (bits), InCh, Number Output Channels, Min Brightness, Max Brightness, SwitchMode, CtrMode, < Patternconfig >)
    # Parts(y)        0               1                 2             3                   4               5             6          7          8 ...>
    # XPatternT1(9,4,LOC_INCH0+0,12,0,128,0,PM_NORMAL,1 sec,0,0,0)   /* 0_Pattern_to_stop_Multiplexer (pc)      ' 10.02.21: Misha: New block                                                                                                                                                    */
    OptionName = '0_Pattern_to_stop_Multiplexer (pc)'
    # OptionPattern = 'XPatternT1(#LED,4,LOC_INCH0+0,12,0,128,0,PM_NORMAL,1 sec,0,0,0)'  # v1.23 (entfallen)
    OptionPattern = _stop_pattern(Channels)  # v1.23
    RdCmd = Left(OptionPattern, InStr(OptionPattern, '('))
    Parts = Split(Mid(OptionPattern, InStr(OptionPattern, '(') + 1, Len(OptionPattern)), ',')
#     PartsCount = UBound(Parts())  # v1.22 (entfallen)
    PartsCount = UBound(Parts)  # v1.22
    RestPartsFrom6 = ''
    for PartNr in vbForRange(6, PartsCount):
        RestPartsFrom6 = RestPartsFrom6 + Parts(PartNr)
        if PartNr < PartsCount:
            RestPartsFrom6 = RestPartsFrom6 + ','
    ReadStr = ReadStr + __Add_Description('  /* ' + OptionName + ' */ ', Description, False)
#     ReadStr = ReadStr + __Add_Description(( '  ' + RdCmd + LEDCnt + ',' + Parts(1) + ',' + LocInCh + '+' + OptionNr + ',' + Parts(3) + ',' + Parts(4) + ',' + Brightness + ',' + RestPartsFrom6 ), Description, False)  # v1.22 (entfallen)
    # ReadStr = ReadStr + __Add_Description(( '  ' + RdCmd + str(LEDCnt) + ',' + Parts(1) + ',' + LocInCh + '+' + str(OptionNr) + ',' + Parts(3) + ',' + Parts(4) + ',' + str(Brightness) + ',' + RestPartsFrom6 ), Description, False)  # v1.22  # v1.23 (entfallen)
    LedStr, MetaStr = _shift_start(LEDCnt, Parts(1), Shift)  # v1.23
    ReadStr = ReadStr + __Add_Description(( '  ' + RdCmd + LedStr + ',' + MetaStr + ',' + LocInCh + '+' + str(OptionNr) + ',' + Parts(3) + ',' + Parts(4) + ',' + str(Brightness) + ',' + RestPartsFrom6 ), Description, False)  # v1.22  # v1.23
    OptionNr = OptionNr + 1
    for Nr in vbForRange(1, 8):
#         OptionName = __ReadIniFileString('Multiplexer_' + Cells(Row, Descrip_Col).Value, 'Option ' + Nr + ' Name')  # v1.22 (entfallen)
#         OptionPattern = __ReadIniFileString('Multiplexer_' + Cells(Row, Descrip_Col).Value, 'Option ' + Nr + ' Pattern')  # v1.22 (entfallen)
#         OptionName = __ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'Option ' + str(Nr) + ' Name')  # v1.22 (entfallen)
        OptionName = ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'Option ' + str(Nr) + ' Name')  # v1.22
#         OptionPattern = __ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'Option ' + str(Nr) + ' Pattern')  # v1.22 (entfallen)
        OptionPattern = ReadIniFileString('Multiplexer_' + str(Cells(Row, M25.Descrip_Col).Value), 'Option ' + str(Nr) + ' Pattern')  # v1.22
        RdCmd = Left(OptionPattern, InStr(OptionPattern, '('))
        Parts = Split(Mid(OptionPattern, InStr(OptionPattern, '(') + 1, Len(OptionPattern)), ',')
#         PartsCount = UBound(Parts())  # v1.22 (entfallen)
        PartsCount = UBound(Parts)  # v1.22
        RestPartsFrom6 = ''
        for PartNr in vbForRange(6, PartsCount):
            RestPartsFrom6 = RestPartsFrom6 + Parts(PartNr)
            if PartNr < PartsCount:
                RestPartsFrom6 = RestPartsFrom6 + ','
        binOptions = __DecToBin(MltplxrOptions)
#         if Right(binOptions, 1) == 1:  # v1.22 (entfallen)
        if Right(binOptions, 1) == "1":  # v1.22
            # LSB = 1
#             ReadStr = ReadStr + __Add_Description('  /* Option ' + Nr + ' - ' + OptionName + ' */ ', Description, False)  # v1.22 (entfallen)
#             ReadStr = ReadStr + __Add_Description(( '  ' + RdCmd + LEDCnt + ',' + Parts(1) + ',' + LocInCh + '+' + OptionNr + ',' + Parts(3) + ',' + Parts(4) + ',' + Brightness + ',' + RestPartsFrom6 ), Description, False)  # v1.22 (entfallen)
            ReadStr = ReadStr + __Add_Description('  /* Option ' + str(Nr) + ' - ' + OptionName + ' */ ', Description, False)  # v1.22
            # ReadStr = ReadStr + __Add_Description(( '  ' + RdCmd + str(LEDCnt) + ',' + Parts(1) + ',' + LocInCh + '+' + str(OptionNr) + ',' + Parts(3) + ',' + Parts(4) + ',' + str(Brightness) + ',' + RestPartsFrom6 ), Description, False)  # v1.22  # v1.23 (entfallen)
            LedStr, MetaStr = _shift_start(LEDCnt, Parts(1), Shift)  # v1.23
            ReadStr = ReadStr + __Add_Description(( '  ' + RdCmd + LedStr + ',' + MetaStr + ',' + LocInCh + '+' + str(OptionNr) + ',' + Parts(3) + ',' + Parts(4) + ',' + str(Brightness) + ',' + RestPartsFrom6 ), Description, False)  # v1.22  # v1.23
            OptionNr = OptionNr + 1
        else:
#             ReadStr = ReadStr + __Add_Description('  /* Option ' + Nr + ' - ' + OptionName + ' */ ', Description, False)  # v1.22 (entfallen)
#             ReadStr = ReadStr + __Add_Description('  /* Option ' + Nr + ' - NOT selected! */ ', Description, False)  # v1.22 (entfallen)
#         MltplxrOptions = Application.WorksheetFunction.Bitrshift(MltplxrOptions, 1)  # v1.22 (entfallen)
            ReadStr = ReadStr + __Add_Description('  /* Option ' + str(Nr) + ' - ' + OptionName + ' */ ', Description, False)  # v1.22
            ReadStr = ReadStr + __Add_Description('  /* Option ' + str(Nr) + ' - NOT selected! */ ', Description, False)  # v1.22
        MltplxrOptions = (int(MltplxrOptions) >> 1)  # v1.22
        # Shift to right for next bit (next Multiplexer option)
    _ret = ReadStr
    return _ret

def __Add_Description(Cmd, Description, AddDescription):
    if not AddDescription and Description == "":  # v1.22
        return Cmd + vbCr  # v1.22: Ohne zusätzlichen Kommentar kein zusätzliches Kommentar-Ende.
    _ret = ""
    #--------------------------------------------------------------------------------------------
    if AddDescription:
        # The description is only added to the first line
        Cmd = AddSpaceToLen(Cmd, 109) + ' /* ' + Description
    elif Description != '':
        Cmd = AddSpaceToLen(Cmd, 109) + ' /*     "'
    Cmd = AddSpaceToLen(Cmd, 300) + ' */'
    _ret = Cmd + vbCr
    return _ret

# def __Count_Ones(Waarde):  # v1.22 (entfallen)
#     _ret = 0  # v1.22 (entfallen)
#     t = Integer()  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     binOptions = String()  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     Count = Integer()  # v1.22 (entfallen)
#     #--------------------------------------------------------------------------------------------  # v1.22 (entfallen)
#     for t in vbForRange(1, 8):  # v1.22 (entfallen)
#         binOptions = __DecToBin(Waarde)  # v1.22 (entfallen)
#         #        Debug.Print Waarde, " / ", binOptions  # v1.22 (entfallen)
# #         if Right(binOptions, 1) == 1:  # v1.22 (entfallen)  # v1.22 (entfallen)
#         if Right(binOptions, 1) == "1":  # v1.22  # v1.22 (entfallen)
#             # LSB = 1  # v1.22 (entfallen)
#             Count = Count + 1  # v1.22 (entfallen)
#         Waarde = Application.WorksheetFunction.Bitrshift(Waarde, 1)  # v1.22 (entfallen)
#     _ret = Count  # v1.22 (entfallen)
#     #    Debug.Print "Count_Ones    = ", Count  # v1.22 (entfallen)
#     return _ret  # v1.22 (entfallen)
def __Count_Ones(Waarde):  # v1.22
    return (int(Waarde) & 255).bit_count()  # v1.22

def __Test_Count_Ones():
    Options = Integer()

    binOptions = String()

    Count = Integer()
    #--------------------------------------------------------------------------------------------
    Options = 225
    binOptions = __DecToBin(Options)
    Debug.Print('Options       = ', Options)
    Debug.Print('binOptions    = ', binOptions)
    Count = __Count_Ones(Options)
    #    Debug.Print "Count         = ", Count

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: DecimalIn - ByVal 
# def __DecToBin(DecimalIn):  # v1.22 (entfallen)
#     _ret = 0  # v1.22 (entfallen)
#     #--------------------------------------------------------------------------------------------  # v1.22 (entfallen)
#     # The DecimalIn argument is limited to 79228162514264337593543950245  # v1.22 (entfallen)
#     # (approximately 96-bits) - large numerical values must be entered  # v1.22 (entfallen)
#     # as a String value to prevent conversion to scientific notation.  # v1.22 (entfallen)
#     _ret = ''  # v1.22 (entfallen)
#     DecimalIn = CDec(DecimalIn)  # v1.22 (entfallen)
#     while DecimalIn != 0:  # v1.22 (entfallen)
#         _ret = Trim(Str(DecimalIn - 2 * Int(DecimalIn / 2))) + __DecToBin()  # v1.22 (entfallen)
#         DecimalIn = Int(DecimalIn / 2)  # v1.22 (entfallen)
#     return _ret  # v1.22 (entfallen)
def __DecToBin(DecimalIn):  # v1.22
    return format(int(DecimalIn), "b") if int(DecimalIn) else ""  # v1.22

def __Options_INCH(InCh, Options):
    _ret = ""
    i = Integer()

    p_str = String()
    #--------------------------------------------------------------------------------------------
    #    For i = 0 To Options - 1
    for i in vbForRange(0, Options):
        # 10.02.21: 20201028 Misha. Change for adding extra Pattern (Zero position) to hold the Multiplexer.
        p_str = p_str + ',' +  ( InCh + '+' + CStr(i) )
    _ret = p_str
    #    Debug.Print "Options_INCH = ", p_str
    return _ret

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Res - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: LEDs - ByRef 
def Special_Multiplexer_Ext(Res, LEDs):
    _ret = ""
    Parts = Variant()

    Param = Variant()

    Ret = String()

    Cmd = String()

    LedsInGroup = Integer()

    LedType = String()

    Temp = Integer()
    #--------------------------------------------------------------------------------------------
    #   Added by Misha 2020-3-29
    #   Calculate number of used LEDs for the Multiplexer command
    # Multiplexer_<Value>(#LED, #InCh, #LocInCh, Brightness, Groups, Options, RndMinTime, RndMaxTime, CtrMode, ControlNr, NumOfLEDs)
    #                Param: 0      1      2         3           4       5          6           7         8         9        10
#     Parts = Split(Replace(Res, ')', ''), '(')  # v1.22 (entfallen)
    Parts = Split(Replace(Res.partition('$')[0], ')', ''), '(')  # v1.22
    Param = Split(Parts(1), ',')
    #    Param = Split(Parts(1), " ")                                           ' 10.02.21: Misha
    # 10.02.21: Misha
    Cmd = Left(Res, InStr(Res, '('))
    Ret = Cmd + Trim(Param(0)) + ', ' + Trim(Param(1)) + ', ' + Trim(Param(2)) + ', ' + Trim(Param(3)) + ', ' + Trim(Param(4)) + ', ' + Trim(Param(5)) + ', ' + Trim(Param(6)) + ', ' + Trim(Param(7)) + ', ' + Trim(Param(8)) + ', ' + Trim(Param(9)) + ', ' + Trim(Param(10)) + ')'
#     if Cells(ActiveCell.Row, DCC_or_CAN_Add_Col).Value == '':  # v1.22 (entfallen)
#         P01.CellDict[ActiveCell.Row, DCC_or_CAN_Add_Col].Value = '[Multiplexer]'  # v1.22 (entfallen)
#     LedsInGroup = val(__ReadIniFileString('Multiplexer_' + Cells(ActiveCell.Row, Descrip_Col).Value, 'Number_Of_LEDs'))  # v1.22 (entfallen)
#     _ret = Ret  # v1.22 (entfallen)
#     if Cells  # v1.22 (entfallen)
    _ret = Ret + ("$" + Res.rsplit("$", 1)[1] if "$" in Res else "")  # v1.22
    if Cells(P01.ActiveCell().Row, M25.DCC_or_CAN_Add_Col).Value == '':  # v1.22
        P01.CellDict[P01.ActiveCell().Row, M25.DCC_or_CAN_Add_Col].Value = '[Multiplexer]'  # v1.22
#     LedsInGroup = val(__ReadIniFileString('Multiplexer_' + str(Cells(P01.ActiveCell().Row, M25.Descrip_Col).Value), 'Number_Of_LEDs'))  # v1.22 (entfallen)
    LedsInGroup = val(ReadIniFileString('Multiplexer_' + str(Cells(P01.ActiveCell().Row, M25.Descrip_Col).Value), 'Number_Of_LEDs'))  # v1.22
    # 14.06.20: Added "val" to prevent crash
    # 10.02.21: 20201025 Misha. Assingning the right number of LEDs for Single and RGB LEDs.
#     LedType = __ReadIniFileString('Multiplexer_' + Cells(ActiveCell.Row, Descrip_Col).Value, 'LED_Type')  # v1.22 (entfallen)
#     LedType = __ReadIniFileString('Multiplexer_' + str(Cells(P01.ActiveCell().Row, M25.Descrip_Col).Value), 'LED_Type')  # v1.22 (entfallen)
    LedType = ReadIniFileString('Multiplexer_' + str(Cells(P01.ActiveCell().Row, M25.Descrip_Col).Value), 'LED_Type')  # v1.22
    if LedType == 'Single LEDs':
        # LedType = "Single LEDs"
#         LEDs = 'C1-' + Trim(Param(4)) * LedsInGroup  # v1.22 (entfallen)
        LEDs = 'C1-' + str(int(val(Param(4))) * LedsInGroup)  # v1.22
        #   Calculate number of used Single LEDs for this command
    else:
        # LedType = "RGB LEDs"
#         LEDs = Trim(Param(4)) * LedsInGroup  # v1.22 (entfallen)
        LEDs = str(int(val(Param(4))) * LedsInGroup)  # v1.22
        #   Calculate number of used RGB LEDs for this command
    return _ret, LEDs #*HL ByRef

def LedCount(Cmd):
    _ret = ""
    OldSheet = X02.Worksheet

    SelRow = int()

    Row = int()
    #--------------------------------------------------------------------------------------------
    #   Added by Misha 2020-3-29
    #   Get number of LEDs used in this Multiplexer command
    OldSheet = P01.ActiveSheet
    ThisWorkbook.Worksheets(LIBMACROS_SH).Activate()
    Row = 3
    r = ThisWorkbook.Sheets(LIBMACROS_SH).Range(ThisWorkbook.Sheets(LIBMACROS_SH).Cells(Row, 1), ThisWorkbook.Sheets(LIBMACROS_SH).Cells(ActiveCell.SpecialCells(xlLastCell).Row, 13))
    f = r.Find(What= Cmd, after= r.Cells(1, 1), LookIn= xlValues, LookAt= xlPart, SearchOrder= xlByRows, SearchDirection= xlNext, MatchCase= False, SearchFormat= False)
    if f is None:
        MsgBox(Get_Language_Str('Fehler: Die Spalte \'') + Cmd + Get_Language_Str('\' wurde nicht im Sheet \'') + P01.ActiveSheet.Name + Get_Language_Str('\' gefunden!' + vbCr + vbCr + 'Die Spaltennamen dürfen nicht verändert werden'), vbCritical, Get_Language_Str('Fehler Spaltenname nicht gefunden'))
        EndProg()
    else:
        SelRow = f.Row
    _ret = val(ThisWorkbook.Sheets(LIBMACROS_SH).Cells(SelRow, SM_SngLEDCOL))
    OldSheet.Activate()
    return _ret

# def IniFileName():  # v1.22 (entfallen)
#     _ret = ""  # v1.22 (entfallen)
#     Dir = String()  # v1.22 (entfallen)
#     #--------------------------------------------------------------------------------------------  # v1.22 (entfallen)
#     #    IniFileName = ThisWorkbook.Path & "\" & Multiplexer_DIR & "\Multiplexer.ini"  # v1.22 (entfallen)
#     Dir = Environ(M02.Env_USERPROFILE) + '/Documents/' + 'MyPattern_Config_Examples'  # v1.22 (entfallen)
#     _ret = Dir + '/' + Multiplexer_INI_FILE_NAME  # v1.22 (entfallen)
#     return _ret  # v1.22 (entfallen)
def IniFileName():  # v1.22
    return str(MUX.ini_path())  # v1.22

def __Test_ReadIniFileString():
    Value = Variant()

    Section = Variant()

    KeyName = String()
    #--------------------------------------------------------------------------------------------
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Description'
#     Value = __ReadIniFileString(Section, KeyName)  # v1.22 (entfallen)
    Value = ReadIniFileString(Section, KeyName)  # v1.22
    Debug.Print(Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 1 Name'
#     Value = __ReadIniFileString(Section, KeyName)  # v1.22 (entfallen)
    Value = ReadIniFileString(Section, KeyName)  # v1.22
    Debug.Print(Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 7 Pattern'
#     Value = __ReadIniFileString(Section, KeyName)  # v1.22 (entfallen)
    Value = ReadIniFileString(Section, KeyName)  # v1.22
    Debug.Print(Value)

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Section - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: KeyName - ByVal 
# def ReadIniFileString(Section, KeyName):  # v1.22 (entfallen)
#     _ret = ""  # v1.22 (entfallen)
#     iNoOfCharInIni = int()  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     sIniString = Variant()  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     sProfileString = String()  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     Worked = int()  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     RetStr = FixedString(1500)  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     StrSize = int()  # v1.22 (entfallen)
#     #--------------------------------------------------------------------------------------------  # v1.22 (entfallen)
#     iNoOfCharInIni = 0  # v1.22 (entfallen)
#     sIniString = ''  # v1.22 (entfallen)
#     if Section == '' or KeyName == '':  # v1.22 (entfallen)
#         MsgBox('Section Or Key To Read Not Specified !!!', vbExclamation, 'INI')  # v1.22 (entfallen)
#     else:  # v1.22 (entfallen)
#         sProfileString = ''  # v1.22 (entfallen)
#         RetStr = Space(1500)  # v1.22 (entfallen)
#         StrSize = Len(RetStr)  # v1.22 (entfallen)
#         Worked = GetPrivateProfileString(Section, KeyName, '', RetStr, StrSize, IniFileName())  # v1.22 (entfallen)
#         if Worked:  # v1.22 (entfallen)
#             iNoOfCharInIni = Worked  # v1.22 (entfallen)
#             sIniString = Left(RetStr, Worked)  # v1.22 (entfallen)
#     _ret = sIniString  # v1.22 (entfallen)
#     return _ret  # v1.22 (entfallen)
def ReadIniFileString(Section, KeyName):  # v1.22
    return MUX.read_value(Section, KeyName)  # v1.22

def __Test_WriteIniFileString():
    Test = Variant()

    Section = Variant()

    KeyName = Variant()

    Value = String()
    #--------------------------------------------------------------------------------------------
    Section = 'Multiplexer_Macro'
    KeyName = 'INI File Production Date'
    Value = Now()
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Macro Syntax'
    Value = 'Multiplexer_RGB_Ext4(#LED, #InCh, #LocInCh, Brightness, Groups4, #Options, RndMinTime, RndMaxTime, #CtrMode)'
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 1 Name'
    Value = 'RGB_Multiplexer_3_4_Running_Blue (pc)'
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 2 Pattern'
    Value = 'PatternT2(LED,4,#LOC_INCH+1,12,0,Brightness,0,PM_NORMAL,0.1 sec,0.1 sec,0,0,0,195,48,12)'
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 3 Pattern'
    Value = 'PatternT1(LED,4,#LOC_INCH+2,12,0,Brightness,0,PM_NORMAL,100 ms,0,0,48,0,192,0,0,3,0,12,0,0)'
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 4 Pattern'
    Value = 'PatternT1(LED,4,#LOC_INCH+3,12,0,Brightness,0,PM_NORMAL,100 ms,0,240,255,255,15,0)'
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 5 Pattern'
    Value = 'To be filled!'
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 6 Pattern'
    Value = 'To be filled!'
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 7 Pattern'
    Value = 'PatternT1(LED,8,#LOC_INCH+6,24,0,Brightness,0,PM_PINGPONG,108 ms,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,224,0,0,0,0,0,0,0,112,224,0,0,0,0,0,0,56,112,224,0,0,0,0,0,28,56,112,224,0,0,0,0,14,28,56,112,224,0,0,0,7,14,28,56,112,224,0,128,3,7,14,28,56,112,224,192,129,3,7,14,28,56,112,224,192,129,3,7,14,28,56,112,0,192,129,3,7,14,28,56,0,0,192,129,3,7,14,28,0,0,0,192,129,3,7,14,0,0,0,0,192,129,3,7,0,0,0,0,0,192,129,3,0,0,0,0,0,0,192,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0)'
    Test = __WriteIniFileString(Section, KeyName, Value)
    Section = 'Test_Multiplexer_RGB_Ext4'
    KeyName = 'Option 8 Pattern'
    Value = 'To be filled!'
    Test = __WriteIniFileString(Section, KeyName, Value)

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Section - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: KeyName - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Wstr - ByVal 
# def __WriteIniFileString(Section, KeyName, Wstr):  # v1.22 (entfallen)
#     _ret = ""  # v1.22 (entfallen)
#     iNoOfCharInIni = Variant()  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     Worked = int()  # v1.22 (entfallen)
#   # v1.22 (entfallen)
#     sIniString = String()  # v1.22 (entfallen)
#     #--------------------------------------------------------------------------------------------  # v1.22 (entfallen)
#     iNoOfCharInIni = 0  # v1.22 (entfallen)
#     sIniString = ''  # v1.22 (entfallen)
#     if Section == '' or KeyName == '':  # v1.22 (entfallen)
#         MsgBox('Section Or Key To Write Not Specified !!!', vbExclamation, 'INI')  # v1.22 (entfallen)
#     else:  # v1.22 (entfallen)
#         Worked = WritePrivateProfileString(Section, KeyName, Wstr, IniFileName())  # v1.22 (entfallen)
#         if Worked:  # v1.22 (entfallen)
#             iNoOfCharInIni = Worked  # v1.22 (entfallen)
#             sIniString = Wstr  # v1.22 (entfallen)
#         _ret = sIniString  # v1.22 (entfallen)
#     return _ret  # v1.22 (entfallen)
def __WriteIniFileString(Section, KeyName, Wstr):  # v1.22
    return MUX.write_value(Section, KeyName, Wstr)  # v1.22

# VB2PY (UntranslatedCode) Option Explicit
# VB2PY (UntranslatedCode) Declare PtrSafe Function GetPrivateProfileString Lib "kernel32" Alias "GetPrivateProfileStringA" (ByVal lpApplicationName As String, ByVal lpKeyName As Any, ByVal lpDefault As String, ByVal lpReturnedString As String, ByVal nSize As Long, ByVal lpFileName As String) As Long
# VB2PY (UntranslatedCode) Declare PtrSafe Function WritePrivateProfileString Lib "kernel32" Alias "WritePrivateProfileStringA" (ByVal lpApplicationName As String, ByVal lpKeyName As Any, ByVal lpString As Any, ByVal lpFileName As String) As Long
# VB2PY (UntranslatedCode) Declare PtrSafe Function GetPrivateProfileInt Lib "kernel32" Alias "GetPrivateProfileIntA" (ByVal lpApplicationName As String, ByVal lpKeyName As String, ByVal nDefault As Long, ByVal lpFileName As String) As Long
# VB2PY (UntranslatedCode) Declare PtrSafe Function GetPrivateProfileSection Lib "kernel32" Alias "GetPrivateProfileSectionA" (ByVal lpAppName As String, ByVal lpReturnedString As String, ByVal nSize As Long, ByVal lpFileName As String) As Long
# VB2PY (UntranslatedCode) Declare PtrSafe Function GetPrivateProfileSectionNames Lib "kernel32" Alias "GetPrivateProfileSectionNamesA" (ByVal lpSectionNames As String, ByVal nSize As Long, ByVal lpFileName As String) As Long
# VB2PY (UntranslatedCode) Declare PtrSafe Function WritePrivateProfileSection Lib "kernel32" Alias "WritePrivateProfileSectionA" (ByVal lpAppName As String, ByVal lpString As String, ByVal lpFileName As String) As Long
