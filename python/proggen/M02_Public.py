# Datei-Version: 1.08 (2026-12-18) - M02_Public.py
# ----------------------------------------------------------------------------------------------
# Name:           M02_Public.py
# Path:           proggen/M02_Public.py
# Version:        1.08
# Last Update:    2026-12-18
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-10-12  Stand der Umstellung (nicht erfasst)
#   1.01  2026-10-21  Version K des Excel-Programms: Test_Suffix K; neue Konstanten (DEFAULT_TX_PAUSE, FirmwareDir, MLLFORUM_*, MLLSHOP_LINK, SF_PRO_SOUND_LED, SF_NAME_LED_NUMBER, SF_NAME_LED_OFFSET, SCT_*, SMT_*, PAT_ExtensionName, PAT_LEDVariableName, VT_LEDOrName, VT_LEDName)
#   1.02  2026-10-26  Excel-Programm 3.5.0-K-long (bis zu 2048 Eingaenge): Test_Suffix K-long (Aenderung des Entwicklers)
#   1.03  2026-11-01  Excel-Programm 3.5.0-L: Test_Suffix L (Aenderung des Entwicklers, Zeile 77)
#   1.04  2026-11-12  Excel-Programm 3.5.0L3: Support fuer den Arduino Nano Every (ATmega4809) entfernt (Jürgen, 09.11.26)
#   1.05  2026-11-12  Excel-Programm 3.5.0L3: Test_Suffix L3 (Bibliothek MobaLedLib 3.5.0-L3)
#   1.06  2026-11-26  Offizielles Release MobaLedLib 3.6.0: Lib_Version_Nr 3.6.0, Test_Suffix leer
#   1.07  2026-12-14  ESP32-S3 als Untertyp der LichtMaschine Pro: BOARD_ESP32S3 (Serial am UART-Anschluss), BOARD_ESP32S3_USB (Serial am nativen USB-Anschluss, CDCOnBoot=cdc), Is_ESP32S3, Is_ESP32S3_USB, Same_ESP32_Option, ESP32_Board_for_chip, FASTLED_VERSION_ESP32S3. Zeilen mit '# v1.07'
#   1.08  2026-12-18  FastLED fuer den ESP32-S3 auf 3.9.13 wie fuer alle Plattformen (3.10.10 loescht mit clearLeds(256) den Speicher hinter leds[]). Zeilen mit '# v1.08'
# ----------------------------------------------------------------------------------------------
# -*- coding: utf-8 -*-
#
#         M02_Public
#
# * Version: 4.02
# * Author: Harold Linke
# * Date: January 7, 2022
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
# 2021-12-23 v4.01 HL: - Inital Version converted by VB2PY based on MLL V3.1.0
# 2022-01-07 v4.02 HL: - Else:. ByRef check done  - first PoC release


from vb2py.vbfunctions import *
#from vb2py.vbdebug import *
#from vb2py.vbconstants import *

from ExcelAPI.XLC_Excel_Consts import *
#import ExcelAPI.XLA_Application as P01

from ExcelAPI.XLC_Excel_Consts import *

#import proggen.M02_Public as M02
#import proggen.M09_Language as M09
#import proggen.M25_Columns as M25
#import proggen.M30_Tools as M30


"""# VB2PY (CheckDirective) VB directive took path 1 on USE_SKETCHBOOK_DIR
"""
# ####################################################
#
# Public Const
#
# ##################################################### Public Const

# Lib_Version_Nr = '3.5.0'  # v1.06 (entfallen)
Lib_Version_Nr = '3.6.0'  # v1.06                                 # If changed check also "Exp_Prog_Gen_Version" in Pattern_Configurator
# Test_Suffix = 'C1'                                          # The Excel programs use the same version number than the library to avoid confusion  # v1.01 (entfallen)
# Test_Suffix = 'K'                                           # The Excel programs use the same version number than the library to avoid confusion  # v1.02 (entfallen)
# Test_Suffix = 'L'                                           # The Excel programs use the same version number than the library to avoid confusion  # v2.65  # v1.05 (entfallen)
# Test_Suffix = 'L3'  # v1.06 (entfallen)
Test_Suffix = ''  # v1.06 Release 3.6.0: kein Zusatz                                        # The Excel programs use the same version number than the library to avoid confusion  # v1.05
Prog_Version = 'Ver. ' + Lib_Version_Nr + Test_Suffix       # A sufix could be used for beta version
Prog_Version_Nr = Lib_Version_Nr + Test_Suffix              # Call Gen_Release_Version() to update all sheets
DEBUG_CHANGEEVENT = False
DEBUG_DCCSEND = False
DEFAULT_TX_PAUSE = 5000                                     # 5ms pause between chars when trasmitting to ATMEGA (Windows, in us)  # v1.01

InoName_DCC = '23_A.DCC_Interface.ino'
InoName__SX = '23_A.Selectrix_Interface.ino'
InoName__LNET = '23_A.LNet_Interface.ino'
Ino_Dir_LED = 'LEDs_AutoProg/'
InoName_LED = 'LEDs_AutoProg.ino'
Cfg_Dir_LED = "Configuration/"
CfgName_LED = "Configuration.cpp"
CfgBuild_Script = "build.cmd"

USE_SKETCHBOOK_DIR = True

SrcDirInLib = '/libraries/MobaLedLib/extras/'
DestDir_All = '/MobaLedLib/Ver_' + Lib_Version_Nr + '/'
MobaUserDir = '/'
Ardu_LibDir = '/libraries/'
SrcDirExamp = '/libraries/MobaLedLib/examples/'
FirmwareDir = '/MobaLedLib/firmware/'                        # 01.02.26: here the ProgGenerator looks for pre build firmware files (below the sketchbook)  # v1.01

MyExampleDir = 'Prog_Generator_Data'

AppLoc_Ardu = '/AppData/Local/Arduino15/'

DestDir_LED = DestDir_All + 'LEDs_AutoProg'

INTPROGNAME = 'Prog_Generator'
DSKLINKNAME = 'Prog_Generator MobaLedLib'
DefaultIcon = 'Icons/05_Gerald_Prog.ico'
DEFAULTICON2 = 'Icons/06_Michael_Prog.ico'
SECOND_PROG = 'Pattern_Configurator'
SECOND_LINK = 'MobaLedLib Pattern_Configurator'
SECOND_ICON1 = 'Icons/05_Gerald_Patt.ico'
SECOND_ICON2 = 'Icons/06_Michael_Patt.ico'
WIKIPG_ICON1 = 'Icons/WikiMLL_v5.ico'
WIKIPG_ICON2 = 'Icons/06_Michael_Wiki.ico'
WikiPg_Link = 'https://wiki.mobaledlib.de/'

SUCHE_ICON = "Icons/06_Michael_Suche.ico"
SUCHE_LINK = "https://suche.mobaledlib.de"

MLLSHOP_ICON = 'Icons/06_Michael_Shop.ico'
# MLLSHOP_LINK = 'https://eberwein.shop/'  # v1.01 (entfallen)
MLLSHOP_LINK = 'https://shop.mobaledlib.de'                    # url updated  # v1.01
MLLFORUM_ICON = 'Icons/06_Michael_Forum.ico'  # v1.01
MLLFORUM_LINK = 'https://forum.mobaledlib.de'  # v1.01
Env_USERPROFILE = 'USERPROFILE'

Include_FileName = 'LEDs_AutoProg.h'

LED_CHANNELS = 10                                       #*HL 18.02.22: increase to 10 (8 Led, 1 DMX, 1 virtuell)
SERIAL_CHANNELS = 8
SerialChannelPrefix = 'S'
INTERNAL_COL_CNT = 1 + 4                                # 03.04.21: Juergen Internal used columns in case of compact LedNr display, which should not be modified

# Special function prefixes
SF_LED_TO_VAR = 'LED_to_Var('
SF_SERIAL_SOUND_PIN = 'SOUND_CHANNEL_DEFINITON('
SF_PRO_SOUND_LED = 'SOUND_PRO_DEFINITON('  # v1.01
SF_NAME_LED_NUMBER = 'Name_LED_Number'  # v1.01
SF_NAME_LED_OFFSET = 'Name_LED_Offset'  # v1.01

# Sound commnication types
SCT_SERIAL = 'serial'  # v1.01
SCT_PRO = 'pro'  # v1.01

# Sound module types
SMT_JQ6500 = 1  # v1.01
SMT_JQ6500_AA = 2  # v1.01
SMT_MP3_TF_16P = 3  # v1.01
SMT_MP3_TF_16P_NO_CRC = 4  # v1.01

# search patterns
# the name of an extension must contain only basic letters (A-Z or a-z) and numbers (0-9), underscores (_)and dashes (-).
# They must start with a letter or number. They must contain at least one letter.
PAT_ExtensionName = r'^[A-Za-z0-9][A-Za-z0-9_\-]*$'  # v1.01

# the name of a LED variable must contain only basic letters (A-Z or a-z) and numbers (0-9) and underscores (_).
# They must start with a letter.
PAT_LEDVariableName = r'^[A-Za-z][A-Za-z0-9_]*$'  # v1.01

# predefined variable type name (Sheet Par_Description)
VT_LEDOrName = 'LED#OrName'  # v1.01
VT_LEDName = 'LEDName'  # v1.01

# Sheet Lib_Macros: (The Sheet can not be changed by the USER => We keep the constants)
SM_DIALOGDATA_ROW1 = 4

SM_Typ___COL = 1
SM_Mode__COL = 2
SM_LEDS__COL = 3
SM_InCnt_COL = 4
SM_OutCntCOL = 5
SM_LocInCCOL = 6
SM_Tmp8BtCOL = 7
SM_SngLEDCOL = 8
SM_DefCh_COL = 9
SM_Type__COL = 10
SM_ListS_COL = 11
SM_TreeS_COL = 12
SM_TMode_COL = 13
SM_Pic_N_COL = 14
SM_Macro_COL = 15
SM_FindN_COL = 16
SM_Name__COL = 17
SM_Group_COL = 18
SM_LName_COL = 19
SM_ShrtD_COL = 20
SM_DetailCOL = 21

DeltaCol_Lib_Macro_Lang = 4

# Macro Store Types
MST_None = 0
MST_CTR_NONE = 1
MST_CTR_ON = 2
MST_CTR_OFF = 3
MST_PREVENT_STORE = 4

# Status Storage Types
SST_NONE = 0
SST_COUNTER_ON = 1
SST_COUNTER_OFF = 2
SST_S_ONOFF = 3
SST_TRIGGER = 4
SST_DISABLED = 5

AUTOSTORE_ON = '*'
AUTOSTORE_OFF = '0'

# Valid for all sheets
Enable_Col = 2

Header_Row = 2
FirstDat_Row = Header_Row + 1

SH_VARS_ROW = 1                                 # This row contains some sheet specific varaibles. The text uses white color => It' not visible
PAGE_ID_COL = 2                                 # This cell contains a page ID to idetify the sheet

AllData_PgIDs = ' DCC Selectrix CAN LNet '
Prog_for_Right_Ardu = ' DCC Selectrix LNet '

MAX_ROWS = 1048576
MAX_COLUMNS = 16384

Hook_CHAR = xlhookchar # 252 #61692 # replace hook with "*"

SPARE_ROWS = 3                                  # Number of spare rows which are generated if data are entered in a new line

#' Hardware types:
HT_AM328 = "AM328"
HT_ESP32 = "ESP32"
HT_PICO = "PICO"


# Sheet names:
LANGUAGES_SH = 'Languages'
LIBMACROS_SH = 'Lib_Macros'
PAR_DESCR_SH = 'Par_Description'
LIBRARYS__SH = 'Libraries'
PLATFORMS_SH = 'Platform_Parameters'
START_SH = 'Start'
ConfigSheet = 'Config'

# Variables
SelectMacro_Res = String()
Userform_Res = String()
Userform_Res_Address = String()

DialogGuideRes = Long()
#*HL HouseForm_Pos = WinPos_T()
#*HL OtherForm_Pos = WinPos_T()

Last_SelectedNr_Valid = Boolean()
Last_SelectedNr = Long()
Previous_LEDChannel = Long() #     ' 13.02.25 Juergen store latest LEDChannel to have it avaiable for lines with empty StartLedNr cell, fix for ToDo's #27

ComPortfromOnePage = ''

MouseHook_Store_Page = 'Start'                      # This page is used to store the MouseHook. There must be a named range called "MouseHook".

BOARD_NANO_OLD = '--board arduino:avr:nano:cpu=atmega328old'
BOARD_NANO_FULL = '--board arduino:avr:nano:cpu=atmega328fullmem'
BOARD_NANO_NEW = '--board arduino:avr:nano:cpu=atmega328'
# BOARD_NANO_EVERY = '--board arduino:megaavr:nona4809:mode=off'  # v1.04 (entfallen: Nano Every wird nicht mehr unterstuetzt, Excel 3.5.0L3)
BOARD_UNO_NORM = '--board arduino:avr:uno'
BOARD_ESP32 = '--board esp32:esp32:esp32:PSRAM=disabled,PartitionScheme=default,CPUFreq=240,FlashMode=qio,FlashFreq=80,FlashSize=4M,UploadSpeed=921600,DebugLevel=none'
BOARD_PICO = '--board rp2040:rp2040:rpipico:flash=2097152_0,freq=125,dbgport=Disabled,dbglvl=None'
BOARD_PICO_WL = '--board rp2040:rp2040:rpipico:flash=2097152_0,freq=125,dbgport=Disabled,dbglvl=None,WLAN=Yes'
BOARD_ESP32S3 = '--board esp32:esp32:esp32s3:PSRAM=disabled,PartitionScheme=default,CPUFreq=240,FlashMode=qio,FlashSize=8M,UploadSpeed=921600,DebugLevel=none'  # v1.07: nur ueber PlatformIO (Umgebung esp32s3); die Platine esp32:esp32 1.0.4 der ARDUINO IDE kennt den S3 nicht
PLATFORM_KEY_ESP32S3 = 'ESP32S3'  # v1.07: Spalte der Tabelle Platform_Parameters (Get_BoardTyp liefert fuer den S3 weiter HT_ESP32)
# FASTLED_VERSION_ESP32S3 = '3.10.10'  # v1.07 (entfallen)  # v1.08 (entfallen)
FASTLED_VERSION_ESP32S3 = '3.9.13'  # v1.08: FastLED fuer den ESP32-S3 wie fuer alle Plattformen 3.9.13 (3.10.10 loescht mit clearLeds(256) den Speicher hinter leds[]; Fix showColor)
BOARD_ESP32S3_USB = BOARD_ESP32S3 + ',CDCOnBoot=cdc'  # v1.07: wie BOARD_ESP32S3, aber Serial am nativen USB-Anschluss (PlatformIO-Umgebung esp32s3usb, -DARDUINO_USB_CDC_ON_BOOT=1); BOARD_ESP32S3 ist der Anfang dieser Zeichenkette


def S3_Enabled():  # v1.07
    # Einstellung ESP32-S3 Unterstuetzung (experimentell, Programm Einstellungen, Spezialeinstellungen); ohne die Einstellung (Standard) gibt es keine ESP32-S3-Funktionen
    import headless.headless_usb_detect as UD  # v1.07
    return UD.s3_enabled()  # v1.07


def Is_ESP32S3(buildopt):  # v1.07: nur mit eingeschalteter Einstellung ESP32-S3 Unterstuetzung, sonst gilt eine S3-Option wie der klassische ESP32
    return 'esp32s3' in str(buildopt or '').lower() and S3_Enabled()  # v1.07


def Is_ESP32S3_USB(buildopt):  # v1.07: ESP32-S3 mit Serial am nativen USB-Anschluss (CDCOnBoot=cdc)
    return Is_ESP32S3(buildopt) and 'cdconboot=cdc' in str(buildopt or '').lower()  # v1.07


def ESP32_Board_for_chip(chip):  # v1.07: Build-Option zum Chip eines Anschlusses (headless_usb_detect.chip_for_port: ESP32, ESP32S3, ESP32S3_USB); None, wenn der Chip unbekannt ist
    return {'ESP32S3_USB': BOARD_ESP32S3_USB, 'ESP32S3': BOARD_ESP32S3, 'ESP32': BOARD_ESP32}.get(chip)  # v1.07


def Same_ESP32_Option(a, b):  # v1.07: gleicher Chip und gleicher Weg der seriellen Schnittstelle (klassischer ESP32, ESP32-S3 am UART-Anschluss, ESP32-S3 am USB-Anschluss)
    return ('esp32' in str(a or '').lower() and 'esp32' in str(b or '').lower() and Is_ESP32S3(a) == Is_ESP32S3(b) and Is_ESP32S3_USB(a) == Is_ESP32S3_USB(b))  # v1.07
AUTODETECT_STR = 'AutoDet'
DEFARDPROG_STR = '--pref programmer=arduino:arduinoisp'

Sketchbook_Path = String()

L2V_COM_OPERATORS = '< > = != & !&'
MB_LED_NR_STR = 'D2 D3 D4 D5 A3 A2 A1 D7 D8 D9 D10 D11 D12 D13 A4 A5 A0'
MB_LED_PIN_NR = '0  1  2  3  4  5  6  7  8  9  10  11  12  13  14 15 16'

"""
# ####################################################
#
# Public Functions
#
# ####################################################
def Read_Sketchbook_Path_from_preferences_txt():
    
    Sketchbook_Path = ""
    
    Name = String()

    FileStr = String()
    #-------------------
    fn_return_value = False
    #-------------------------------------------------
    # Attention: The file uses UTF8
    Name = Environ(Env_USERPROFILE) + AppLoc_Ardu + 'preferences.txt'
    Debug.Print("Read_Sketchbook_Path_from_preference_txt - Name:"+Name)
    FileStr = M30.Read_File_to_String(Name)
    if FileStr != '#ERROR#':
        Sketchbook_Path = M30.Get_Ini_Entry(FileStr, 'sketchbook.path=')
        logging.debug("Sketchbookpath="+Sketchbook_Path)
        #*HL Sketchbook_Path = M30.ConvertUTF8Str(M30.Get_Ini_Entry(FileStr, 'sketchbook.path='))
        #ThisWorkbook.Sheets(LIBRARYS__SH).Range("Sketchbook_Path") = Sketchbook_Path
        if Sketchbook_Path == '#ERROR#':
            Debug.Print("Fehler beim Lesen der Datei: preferences.txt")
            P01.MsgBox(Replace(M09.Get_Language_Str('Fehler: beim lesen des \'sketchbook.path\' in \'#1#\''), "#1#", Name), vbCritical, M09.Get_Language_Str('Fehler beim Lesen der Datei:') + ' \'preferences.txt\'')
            return fn_return_value
        if Left(Sketchbook_Path, 2) == '\\\\':
            P01.MsgBox(M09.Get_Language_Str('Fehler: Der Arduino \'sketchbook.path\' darf kein Netzlaufwerk sein:') + vbCr + '  \'' + Sketchbook_Path + '\'', vbCritical, M09.Get_Language_Str('Ungültiger Arduino \'sketchbook.path\''))
            return fn_return_value
        M30.CreateFolder(Sketchbook_Path + '/')
        fn_return_value = True
    return fn_return_value

def Get_Sketchbook_Path():
    
    #----------------------------------------------
    Debug.Print('Get_Sketchbook_Path called')
    if Sketchbook_Path == '':
        Read_Sketchbook_Path_from_preferences_txt()
    fn_return_value = Sketchbook_Path
    logging.debug("Get_Sketchbook_Path="+ fn_return_value)
    return fn_return_value

def Get_SrcDirInLib():
    fn_return_value = Get_Sketchbook_Path() + SrcDirInLib
    logging.debug("Get_SrcDirInLib="+ fn_return_value)
    return fn_return_value

def Get_DestDir_All():
    fn_return_value = Get_Sketchbook_Path() + DestDir_All
    logging.debug("Get_DestDir_All="+ fn_return_value)
    return fn_return_value

def Get_MobaUserDir():
    fn_return_value = Get_Sketchbook_Path() + MobaUserDir
    logging.debug("Get_MobaUserDir="+ fn_return_value)
    return fn_return_value

def Get_Ardu_LibDir():
    fn_return_value = Get_Sketchbook_Path() + Ardu_LibDir
    if P01.checkplatform("Darwin"): # Mac
        ARDU_ResPath_cb = P01.get_global_controller().getConfigData("resourcePathcb")
        if ARDU_ResPath_cb:
            ARDU_ResPath = P01.get_global_controller().getConfigData("resourcePath_filename")
        else:
            ARDU_ResPath = Get_Sketchbook_Path()
        #Arduino_Exe_dir = M08.Find_ArduinoExe()
        #test_str = "Contents/"
        #Arduino_Exe_dir_part1 = Arduino_Exe_dir[:Arduino_Exe_dir.index(test_str) + len(test_str)] # remove /MacOS/Arduino from path
        #fn_return_value = Arduino_Exe_dir_part1 + "Java/" + "libraries/"
        fn_return_value = ARDU_ResPath + "/libraries/"
    logging.debug("Get_Ardu_LibDir="+ fn_return_value)
    return fn_return_value

def Get_SrcDirExamp():
    fn_return_value = Get_Sketchbook_Path() + SrcDirExamp
    #if P01.checkplatform("Darwin"): # Mac
    #    ARDU_ResPath_cb = PG.get_global_controller().getConfigData("resourcePathcb")
    #    if ARDU_ResPath_cb:
    #        ARDU_ResPath = PG.get_global_controller().getConfigData("resourcePath_filename")
    #    else:
    #        ARDU_ResPath = ""        
        #Arduino_Exe_dir = M08.Find_ArduinoExe()
        #test_str = "Contents/"
        #Arduino_Exe_dir_part1 = Arduino_Exe_dir[:Arduino_Exe_dir.index(test_str) + len(test_str)] # remove /MacOS/Arduino from path
        #fn_return_value = Arduino_Exe_dir_part1 + "Java/" + "examples/"
    #    fn_return_value = ARDU_ResPath + "/examples/"
    logging.debug("Get_SrcDirExamp="+ fn_return_value)
    return fn_return_value

def Get_BoardTyp():
    #---------------------------------------
    # The build options for the ESP32 are something like "esp32:esp32:esp32..."
    fn_return_value = M02.HT_AM328
    if InStr(P01.Cells(SH_VARS_ROW, M25.BUILDOP_COL), 'esp32') > 0:
        fn_return_value = M02.HT_ESP32
    elif InStr(P01.Cells(SH_VARS_ROW, M25.BUILDOP_COL), 'rp2040') > 0:
        fn_return_value = M02.HT_PICO
    else:
        fn_return_value = M02.HT_AM328
    # Other types:
    # "Every"           ' Nano Every
    return fn_return_value

# VB2PY (UntranslatedCode) Option Explicit
"""
""" Used Cmd colors:                 (See: https://ss64.com/nt/color.html)
 ~~~~~~~~~~~~~~~~
 1F" ' White on Blue                     Arduino Comile DCC
 2F" ' White on Green                    Arduino Comile SX
 3F" ' White on Aqua                     Arduino Comile CAN
 4F" ' Yellow on Red                     Error
 5F" ' White on Purple                   Create_InstalLib_Cmd_file              Wird das noch gebraucht ? => Nein ==> Ist deaktiviert
 80  ' Black on bright Gray              Do_Update_Script
 79" ' Blue  on bright Gray              Restart_Cmd
 Links for 32 and 64 Bit Windows:
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 - General description: https://codekabinett.com/rdumps.php?Lang=2&targetDoc=windows-api-declaration-vba-64-bit
   "Also new with VBA7 are the two new compiler constants Win64 and VBA7.
    VBA7 is true if your code runs in the VBA7-Environment (Access/Office 2010 and above).
    Win64 is true if your code actually runs in the 64-bit VBA environment.
    Win64 is not true if you run a 32-Bit VBA Application on a 64-bit system."
 - Overview 32 / 64 Bit functions: https://jkp-ads.com/Articles/apideclarations.asp
 Following parts use declared external functions                 (List is not updated)
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 - M06_Write_Header:
    - Detect if CTRL is pressed when the "Arduino" button is pressed
      Public Sub Write_Header_File_and_Upload_to_Arduino()
 - M40_Mouse_Scroll
    - Uses a lot of functions to be able to use the scroll wheel
 - M31_Sound
    - Play a windows sound if the hook is enabled/disabled
      BeepThis2()
 - M24_Mouse_Insert_Pos
    - Mouse cursor if lines are moved (Mouse or Keyboard)
 - M40_ShellAndWait
    - Start the Arduino Compiler
 - M30_Tools
    - Sleep         => Some locatons
    - ShellExecute  => EditFile_Click
    - GetKeyState   => Not used
"""
