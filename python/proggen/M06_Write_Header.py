# Datei-Version: 1.53 (2026-12-31) - M06_Write_Header.py
# ----------------------------------------------------------------------------------------------
# Name:           M06_Write_Header.py
# Path:           proggen/M06_Write_Header.py
# Version:        1.53
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.53  2026-12-31  Pico: Mainboard_LED(GPIO16) bleibt möglich, der Kanal für die Identifikation entfällt dann (Ident_Pin_Conflict). MLL_LED_BUS_PINS und MLL_IDENT_NO_MAINBOARD_LEDS unabhängig von den RGB-LEDs. Zeilen mit '# v1.53'
#   1.52  2026-12-31  Pico: Identifikation auch über die RGB-LED der Platine (LED-Kanal 6 = GPIO 16), MoLLi zusätzlich LED-Bus 0 und ohne Mainboard LEDs; Add_Status_LED_Macro benutzt Ensure_LED_Channel. Zeilen mit '# v1.52'
#   1.51  2026-12-31  Makro SOUND_PRO_DEFINITON (Soundmodul Pro am LED-Bus). Zeilen mit '# v1.51'
#   1.50  2026-12-30  Create_HeaderFile liefert False, wenn das Hochladen scheitert oder abgebrochen wird (bisher immer True). Zeilen mit '# v1.50'
#   1.49  2026-12-30  Issues 534 (5.3), 535 (6.5): Fehlermeldungen stürzen nicht mehr ab, CAN-Adressen nur bis 16383. Zeilen mit '# v1.49'
#   1.48  2026-12-30  Zeitstempel der Startmeldung festhalten: bei unveränderter Konfiguration bleibt die Kopfdatei gleich (_Stable_Start_Stamp). Zeilen mit '# v1.48'
#   1.47  2026-12-27  Taste losgelassen selbst erzeugen (GEN_BUTTON_RELEASE_COM) in den Hardware Optionen wählbar, Vorgabe GEN_AUTOMATIC (Get_Button_Release_Option)
#   1.46  2026-12-28  Konfiguration getrennt von der Firmware: USE_EXT_ADDR und die Typen der Adresstabelle stehen immer in der Kopfdatei, ohne Adressen ist Ext_Addr leer (Ausnahme: CAN-Blatt mit ESP32-S3, dort gibt es keinen CAN-Treiber). Die erste Adresse ändert die Signatur nicht mehr (schnelles Update). Zeilen mit '# v1.46'
#   1.45  2026-12-28  Konfiguration getrennt von der Firmware: die Typen und Konstanten für Store_Values stehen immer in der Kopfdatei, nur MLL_HAS_STORE_VALUES und die Tabelle (zwischen den Marken) hängen vom Inhalt ab. ENABLE_STORE_STATUS wird dort nicht mehr mit #undef abgeschaltet. Der erste Speicherwert ändert die Signatur nicht mehr (schnelles Update). Zeilen mit '# v1.45'
#   1.44  2026-12-28  Mainboard_LED: Pin-Alias (zum Beispiel KEY80_P1) auf allen Plattformen und GPIO17 auf ESP32 und Pico, aufgelöst über Platform_Parameters (Mainboard_LED_Pins, Write_Mainboard_Pin_List). Zeilen mit '# v1.44'
#   1.43  2026-12-28  Issue 443: Hinweis, wenn der Nano den Zustand von mehr als 8 Ein/Aus-Eingängen einer Zeile speichern soll. Zeilen mit '# v1.43'
#   1.42  2026-12-28  Issue 380: Write_Header_File_and_Upload_to_Arduino in kleinere Funktionen geteilt, Verhalten unverändert. Zeilen mit '# v1.42'
#   1.41  2026-12-28  Alle Makros, die auf leds[] zugreifen (auch LED_to_Var), müssen innerhalb von leds[] bleiben, die Anzahl bei CopyNLEDs zwischen -127 und 127, sonst Fehler (kein Header file). Prüfung in M06_LED_Range. include: Zeilen mit mehr als 6 Einzelkanälen belegen mehr als 2 RGB LEDs. Zeilen mit '# v1.41'
#   1.36  2026-12-27  Store_Channel_T: Channel mit inch_t, auf ESP32 und Pico 16 Bit für Eingangskanäle über 255 (Issue 335). Zeilen mit '# v1.36'
#   1.35  2026-12-27  Issue 332: Aufrufe von M06_Write_MLLConfig (WLAN-Pico) entfernt
#   1.34  2026-12-25  Beim Hochladen fragt Adapt_ESP32_Chip_To_Port die Firmware nach dem Chip (ESP32 oder ESP32-S3), beim reinen Erzeugen der Dateien nicht. Zeilen mit '# v1.34'
#   1.33  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt, History auf 30 Einträge begrenzt
#   1.32  2026-12-24  nicht benutzter Import von tkinter entfernt (Issue 241, Schritt B)
#   1.31  2026-12-18  Gerätetyp-Prüfung vor dem Hochladen: M08.Check_Device_Type_For_Sheet vor dem Erzeugen der Kopfdatei (nicht beim Erzeugen nur der Dateien). Zeilen mit '# v1.31'
#   1.30 2026-12-17 Multiplexer-Zähler beim Erzeugen jeder Kopfdatei zurücksetzen.
#   1.29  2026-12-16  Startmeldung des ESP32-S3 mit dem Typ ESP32S3 ('LEDs_AutoProg Ver 3: ESP32S3 ...'), sonst wie bisher (ESP32 oder PICO). Zeilen mit '# v1.29'
#   1.28  2026-12-14  Write_Header_File_and_Upload_to_Arduino: vor dem Erzeugen der Kopfdatei stellt M08.Adapt_ESP32_Chip_To_Port die Build-Optionen nach dem Chip des Anschlusses ein (ESP32 oder ESP32-S3, USB-ID). Zeilen mit '# v1.28'
#   1.27  2026-12-11  ESP32/Pico ohne schnelles Update (Konfiguration in der Firmware): die Zeilen #define Mainboard_LEDn bleiben in der Kopfdatei (Remove_Mainboard_LED_Defines nur noch bei Konfigurationsdatei), ausserdem schreibt Write_Identify_Defines #define MLL_IDENTIFY (bisher nur mit Konfigurationsdatei), MLL_FW_VERSION, beim ESP32 MLL_STATUS_LED_OFFSET (Pixel der Status LEDs) und beim Pico MLL_LED_BUS_PINS (Pins der LED Busse). Zeilen mit '# v1.27'
#   1.26  2026-11-27  Pico: auch hier keine Mainboard_LED Defines in der Kopfdatei (Firmware): Remove_Mainboard_LED_Defines gilt fuer ESP32 und Pico, Write_Pico_Mainboard_LED_Defines (SI_0) entfaellt. Die Pins kommen aus der Tabelle der Konfigurationsdatei, das Blinken (MLLIdentify.h 1.01) setzt die Pins selbst als Ausgang. Zeilen mit '# v1.26'
#   1.25  2026-11-27  SPI (USE_SPI_COM) entfernt: die Blatteinstellung USE_SPI_Communication wird nicht mehr gelesen, #define USE_SPI_COM und Check_Switch_Lists_for_SPI_Pins entfallen. Zeilen mit '# v1.25'
#   1.24  2026-11-27  ESP32/Pico mit Konfigurationsdatei: Pico schreibt MLL_P_MB_PIN1..3 (Pins der Mainboard LEDs 13, 12, 11) fuer die Tabelle der Konfigurationsdatei. Die Mainboard_LED Defines stehen auch beim ESP32 im Zweig CONFIG_ONLY (Tabelle .mllmb, headless_dyn_config 1.09), nur nicht mehr im Preprozessor-Teil der Firmware. Zeilen mit '# v1.24'
#   1.23  2026-11-27  ESP32: die Zeilen '#undef Mainboard_LEDn' und '#define Mainboard_LEDn ...' (Makro Mainboard_LED) werden nicht in die Kopfdatei geschrieben (Remove_Mainboard_LED_Defines); der ESP32 hat keine Mainboard LEDs an diesen Pins. Zeilen mit '# v1.23'
#   1.22  2026-11-27  Im Modus MLL_DYNAMIC_CONFIG stehen die Zeilen 'Input channel defines for local inputs and expert users' (INCH_xxx) zwischen //MLLDYN_BEGIN und //MLLDYN_END (wie die Tabelle der externen Adressen), M06_Write_Header_SW 1.16 ebenso TOTAL_SWITCHES_A bis D und TOTAL_VARIABLES. Zeilen mit '# v1.22'
#   1.21  2026-11-26  Selectrix: Channel 1 bis 99 und Bitposition 1 bis 8 sind erlaubt (Channel 0 und alles andere ist ein Fehler, das Header file wird nicht erzeugt); eine Zeile mit Channel aber ohne Bitposition ist ebenfalls ein Fehler. DCC, LNet, CAN: Adresse 0 ist nicht erlaubt (Fehler wie in M20 1.19), die Sonderbehandlung der Adresse 0 (v1.03) entfaellt. AddressExists: die Liste der Adressen beginnt leer (vorher mit dem Element 0, Erase setzte nur Nullen). Zeilen mit '# v1.21'
#   1.20  2026-11-26  ESP32: Displaytyp aus den Blatteinstellungen (esp32_options['oled_typ']) als '#define OLED_TYP 1|2' zusammen mit UI_MLLTime. Zeilen mit '# v1.20'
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
# 2021-12-23 v4.01 HL: - Inital Version converted by VB2PY based on MLL V3.1.0
# 2022-01-07 v4.02 HL: - Else:, ByRef check done - first PoC release
# 2022-03-13 v4.15 HL: - Update to MLL 3.1.0D


import string  # v1.39
from vb2py.vbfunctions import *
from vb2py.vbdebug import *
from vb2py.vbconstants import *
# fromx proggen.M02_Public import *
# fromx proggen.M06_Write_Header_LED2Var import *
# fromx proggen.M06_Write_Header_Sound import *
# fromx proggen.M06_Write_Header_SW import *
# fromx proggen.M08_ARDUINO import *
# fromx proggen.M09_Language import *
# fromx proggen.M09_Select_Macro import *
# fromx proggen.M20_PageEvents_a_Functions import Update_Start_LedNr
# fromx proggen.M25_Columns import *
# fromx proggen.M28_Diverse import *
# fromx proggen.M30_Tools import *
# fromx proggen.M80_Create_Multiplexer import *

# fromx ExcelAPI.X02_Workbook import *
# fromx mlpyproggen.F_UserForm_Header_Created import *

import proggen.M02_Public as M02
import proggen.M02a_Public as M02a
#import proggen.M03_Dialog as M03
import proggen.M06_Write_Header_LED2Var as M06LED
import proggen.M06_LED_Range as M06R  # v1.41
import proggen.M06_Write_Header_Sound as M06Sound
import proggen.M06_Write_Header_SW as M06SW
#import proggen.M07_COM_Port as M07
import proggen.M08_ARDUINO as M08
import proggen.M09_Language as M09
import proggen.M09_Select_Macro as M09SM
#import proggen.M09_SelectMacro_Treeview as M09SMT
#import proggen.M10_Par_Description as M10
import proggen.M20_PageEvents_a_Functions as M20
import proggen.M25_Columns as M25
#import proggen.M27_Sheet_Icons as M27
import proggen.M28_Diverse as M28
import proggen.M30_Tools as M30
#import proggen.M31_Sound as M31
import proggen.M37_Inst_Libraries as M37
import proggen.M38_Extensions as M38
import proggen.M39_Simulator as M39
import proggen.M42_Dyn_Config as M42  # v1.07


def WebMLL_Version():  # v1.19: Version von webMLL (webmobaledlib.py: VERSION = "5.28 (2026-11-25)") -> "5.28"; sie geht als MLL_FW_VERSION in die Firmware (Antwort auf ~MLLINFO)
    import os
    import re
    try:
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(here, "webmobaledlib.py"), encoding="utf-8") as f:
            m = re.search(r'^VERSION = "([0-9.]+)', f.read(), re.M)
        if m:
            return m.group(1)
    except OSError:
        pass
    return "unknown"
import headless.headless_dyn_config as DC  # v1.07
#import proggen.M60_CheckColors as M60
#import proggen.M70_Exp_Libraries as M70
import proggen.M80_Create_Multiplexer as M80
import mlpyproggen.Prog_Generator as PG

import ExcelAPI.XLA_Application as P01
from ExcelAPI.XLC_Excel_Consts import *
import ExcelAPI.XLWF_Worksheetfunction as XLWF

import urllib.request
try:
    import requests
    requests_imported = True
except:
    requests_imported = False
    
""" Todo:

 - Wichtig: Die Schalter müssen auch in den Inputs der Macros erkannt werden sonst werden sie nur dann definiert wenn
   sie in der Adress Spalte stehen
 - Warnung generieren wenn Switch C und D Gleichzeitig verwendet werden und die gleichen Pins verwendet werden für C und D
"""

InChTxt = String()                                      # List of all defined DCC (SX or CAN) input channels in the form: "#defines INCH_DCC_1_ONOFF <Nr>"
Undefined_Input_Var = String()                          # List of all undefined input variables in the first step
Undef_Input_Var_Row = String()

AddrList = []                                          # v1.21: bereits belegte Eingangsadressen (siehe AddressExists)
LocInChNr = Long()
CurrentCounterId = Long()
Ext_AddrTxt = String()
ConfigTxt = String()
ErrorText = String()
Channel = Long()
LEDNr = Long()
includeCount = Long()
AddrComment = String()
Start_Values = String()
Store_ValuesTxt = String()
Store_Wide_Rows = []                  # Zeilen mit mehr als 8 Ein/Aus-Eingängen, deren Zustand gespeichert wird  # v1.43
_Store_Warned = set()                 # schon gezeigte Hinweise von _Warn_Nano_Store (einmal je Programmlauf)  # v1.43
Store_Val_Written = String()
MaxLEDNr = vbObjectInitialize((M02.LED_CHANNELS - 1,), Long) # 08.02.23 Juergen (include feature)
IncludeStack = Collection()                 # 10.03.23 Juergen (include feature)

Start_LED_Channel = vbObjectInitialize((M02.LED_CHANNELS - 1,), Long)
LEDs_per_Channel = vbObjectInitialize((M02.LED_CHANNELS - 1,), Long)
Max_Channels = Long()
LEDs_per_ChannelList = String()
Mainboard_LED_Pins = {}                                    # über einen Pin-Alias benutzte Pins des Makros Mainboard_LED: Pin -> Alias  # v1.44
Previous_LEDChannel = 0               # LED Kanal der zuletzt verarbeiteten Zeile (Zeilen ohne Eintrag in der Spalte LED Kanal benutzen ihn), 13.02.2025 Juergen  # v1.01

DayAndNightTimer = String()

MINLEDs = 20

STATUS_LED_CHANNEL = 7                # ESP32: LED Kanal, an dem die drei Status LEDs der Hauptplatine (WS2811) als erste Bytes haengen  # v1.17
STATUS_LED_MACRO = 'ConstRGB(#LED, #InCh, 0, 0, 0, 0, 0, 0)'   # v1.17: Makro, das LED Kanal 7 anlegt, wenn der Anwender ihn nicht benutzt (eine LED, immer aus)
Status_LED_Extra = 0                  # 1: der Generator hat fuer die Status LEDs eine LED auf LED Kanal 7 ergaenzt (der Anwender hat dort keine LEDs)  # v1.17
Ident_LED_Offsets = []                # Pico mit RGB-LEDs auf der Platine: Indizes dieser LEDs in leds[]  # v1.52
Ident_LED_Added = []                  # Pico: davon die Kanäle, die der Generator selbst ergänzt hat  # v1.53
Ident_LED_Skip = False                # Pico: True: keine Kanäle ergänzen, der Pin wird schon benutzt  # v1.53
Status_LED_Offset = -1                # Index der ersten LED von LED Kanal 7 in leds[] (dort sind die Status LEDs); -1: keine Status LEDs  # v1.17
#-------------------------------------------------------
def Init_HeaderFile_Generation():
#-------------------------------------------------------
    global LocInChNr, CurrentCounterId, Ext_AddrTxt, Store_ValuesTxt, Store_Val_Written, InChTxt, ConfigTxt, ErrorText, Channel, LEDNr, AddrComment, Start_Values, Undefined_Input_Var, Undef_Input_Var_Row, DayAndNightTimer, includeCount, Start_LED_Channel, LEDs_per_Channel, Max_Channels, LEDs_per_ChannelList  # v1.03
    _fn_return_value = False
    
    ReserveLeds = Long()

    NumLeds = Long()

    Nr = Long()
    
    del AddrList[:]  # v1.21
    M80.MltPlxr = 0  # v1.30
    M25.Make_sure_that_Col_Variables_match()
    LocInChNr = 0
    CurrentCounterId = 0
    Ext_AddrTxt = ''
    Store_ValuesTxt = ''
    del Store_Wide_Rows[:]  # v1.43
    Store_Val_Written = ''
    InChTxt = ''
    ConfigTxt = ''
    ErrorText = ''
    Channel = 0
    LEDNr = 0
    AddrComment = ''
    Start_Values = ''
    Undefined_Input_Var = ''
    Undef_Input_Var_Row = ''                                                                          # 08.12.25: Juergen fix detection of undefined input row  # v1.03
    DayAndNightTimer = ''
    includeCount = 0
    M06SW.ATTINY_GBM_CHECK_ERROR = False                                            # 13.02.23:
    M06SW.USE_ATTiny_CAN_GBM = False
    M06SW.ATTINY_GBM_SW_Filter = ""
    M06SW.Alias_Names_List = ""    
    Mainboard_LED_Pins.clear()  # v1.44
    
    # Fill the array Start_LED_Channel()
    for Nr in vbForRange(0, M02.LED_CHANNELS - 1):
        NumLeds = NumLeds + P01.val(P01.Cells(M02.SH_VARS_ROW, M20.Get_LED_Nr_Column(Nr))) #*HL
    if NumLeds < MINLEDs:
        ReserveLeds = MINLEDs - NumLeds
        NumLeds = MINLEDs
    Start_LED_Channel[0] = 0
    for Nr in vbForRange(0, M02.LED_CHANNELS - 1):
        LEDs_per_Channel[Nr] = P01.val(P01.Cells(M02.SH_VARS_ROW, M20.Get_LED_Nr_Column(Nr))) #*HL
        if Nr == 0 and ReserveLeds > 0:
            LEDs_per_Channel[0] = LEDs_per_Channel(0) + ReserveLeds
            # To be able to test at least 20 LEDs with the color test program ' 26.10.20:
        if Nr > 0:
            Start_LED_Channel[Nr] = Start_LED_Channel(Nr - 1) + LEDs_per_Channel(Nr - 1)
    for Nr in vbForRange(M02.LED_CHANNELS - 1, 0, - 1):
        if LEDs_per_Channel(Nr) > 0:
            Max_Channels = Nr
            break
    LEDs_per_ChannelList = ''
    for Nr in vbForRange(0, Max_Channels):
        LEDs_per_ChannelList = LEDs_per_ChannelList + str(LEDs_per_Channel(Nr)) #*HL
        if Nr != Max_Channels:
            LEDs_per_ChannelList = LEDs_per_ChannelList + ','
    _fn_return_value = True
    return _fn_return_value
#-------------------------------------------------------  # v1.52
def Get_Ident_LEDs():  # v1.52
#-------------------------------------------------------  # v1.52
    """Pico: (LED-Kanäle mit RGB-LEDs auf der Platine, Mainboard LEDs vorhanden) der im Blatt gewählten LichtMaschine, zum Beispiel
    Pico Zero: ([6], True), MoLLi: ([0, 6], False). Andere Boards: ([], True)."""  # v1.52
    if M02a.Get_BoardTyp() != M02.HT_PICO:  # v1.52
        return [], True  # v1.52
    from _web import web_startpage as SP  # v1.52
    opts = getattr(P01.ActiveSheet, "esp32_options", None) or {}  # v1.52
    return SP.ident_leds(opts.get("device"))  # v1.52
#-------------------------------------------------------  # v1.52
def Ensure_LED_Channel(Ch, Comment):  # v1.17  # v1.52
#-------------------------------------------------------  # v1.52
    """Die Firmware braucht fuer LED Kanal Ch einen Controller mit mindestens einer LED (Status LEDs des ESP32, RGB-LEDs der Pico Platinen).
    Benutzt der Anwender den Kanal nicht, wird das Makro STATUS_LED_MACRO (ConstRGB, eine LED, immer aus) wie eine Zeile ohne Adresse auf dem Kanal
    verarbeitet: Die LED Zahl des Kanals, Start_LED_Channel der folgenden Kanaele, NUM_LEDS und die Controller Tabelle ergeben sich daraus, der
    Kanal entsteht automatisch. Ist der Kanal schon konfiguriert, bleibt alles wie es ist.
    Rueckgabe: Index der ersten LED des Kanals in leds[], -1 wenn der Kanal keinen eigenen Ausgang hat."""  # v1.52
    global ConfigTxt, Status_LED_Extra, Max_Channels, LEDs_per_ChannelList  # v1.17  # v1.52
    if Ch > M02.LED_CHANNELS - 1:  # v1.17
        return -1  # v1.17  # v1.52
    LED_PINNr_Arr = Split(M06SW.LED_PINNr_List, ' ')  # v1.17
    if Ch > UBound(LED_PINNr_Arr) or LED_PINNr_Arr(Ch) == M09.Virtual_Channel_T or Ch == M06SW.DMX_LedChan:  # v1.17
        return -1                                                                                       # Kanal hat keinen eigenen LED Ausgang (virtuell oder DMX)  # v1.17  # v1.52
    if LEDs_per_Channel(Ch) <= 0:  # v1.17
        # Das Makro wie die Makros der Tabelle verarbeiten (siehe Generate_Config_Line): #LED = LED Nummer, #InCh = SI_1 (Zeile ohne Adresse)  # v1.17
        Status_LED_Extra = Status_LED_Extra + 1                                                         # ConstRGB hat eine LED  # v1.17  # v1.52
        LEDs_per_Channel[Ch] = 1  # v1.17  # v1.52
        for Nr in vbForRange(Ch + 1, M02.LED_CHANNELS - 1):  # v1.17
            Start_LED_Channel[Nr] = Start_LED_Channel(Nr - 1) + LEDs_per_Channel(Nr - 1)  # v1.17
        for Nr in vbForRange(M02.LED_CHANNELS - 1, 0, - 1):  # v1.17
            if LEDs_per_Channel(Nr) > 0:  # v1.17
                Max_Channels = Nr  # v1.17
                break  # v1.17
        LEDs_per_ChannelList = ''  # v1.17
        for Nr in vbForRange(0, Max_Channels):  # v1.17
            LEDs_per_ChannelList = LEDs_per_ChannelList + str(LEDs_per_Channel(Nr))  # v1.17
            if Nr != Max_Channels:  # v1.17
                LEDs_per_ChannelList = LEDs_per_ChannelList + ','  # v1.17
        Cmd = Replace(STATUS_LED_MACRO, '#LED', str(Start_LED_Channel(Ch)))  # v1.17
        Cmd = Replace(Cmd, '#InCh', 'SI_1')  # v1.17
        Cmd = M30.AddSpaceToLen('  ' + Cmd, 109) + ' /* ' + Comment + ' ' + str(Ch)  # v1.17  # v1.52
        ConfigTxt = ConfigTxt + M30.AddSpaceToLen(Cmd, 300) + ' */' + vbCrLf  # v1.17
    return Start_LED_Channel(Ch)  # v1.52
#-------------------------------------------------------  # v1.17
def Add_Status_LED_Macro():  # v1.17
#-------------------------------------------------------  # v1.17
    """ESP32: Die drei Status LEDs der Hauptplatine (gelb, weiss, blau) haengen als WS2811 am Anfang von LED Kanal 7: die ersten drei Bytes des Kanals
    sind die LEDs (Firmware: MLLIdentify.h). Status_LED_Offset ist der Index dieses Pixels in leds[] (-1: kein Status Pixel).
    Pico mit RGB-LEDs auf der Platine: Ident_LED_Offsets sind die Indizes dieser LEDs in leds[].
    Muss nach dem Einlesen der Zeilen (DMX Kanal, LED Pins) und vor ProcessLine() aufgerufen werden."""  # v1.52
    global Status_LED_Extra, Status_LED_Offset  # v1.17  # v1.52
    Status_LED_Extra = 0  # v1.17
    Status_LED_Offset = -1  # v1.17
    del Ident_LED_Offsets[:]  # v1.52
    del Ident_LED_Added[:]  # v1.53
    if M02a.Get_BoardTyp() == M02.HT_ESP32:  # v1.17  # v1.52
        Status_LED_Offset = Ensure_LED_Channel(STATUS_LED_CHANNEL, 'Status LEDs (ESP32): yellow, white, blue = first 3 bytes of LED channel')  # v1.52
        return  # v1.52
    for Ch in sorted(Get_Ident_LEDs()[0]):  # v1.52
        New = LEDs_per_Channel(Ch) <= 0  # v1.53
        if New and Ident_LED_Skip:  # v1.53
            continue  # v1.53
        Offset = Ensure_LED_Channel(Ch, 'Identify: onboard RGB LED = first LED of LED channel')  # v1.52
        if Offset >= 0:  # v1.52
            Ident_LED_Offsets.append(Offset)  # v1.52
            if New:  # v1.53
                Ident_LED_Added.append(Ch)  # v1.53
#-------------------------------------------------------  # v1.53
def Ident_Pin_Conflict():  # v1.53
#-------------------------------------------------------  # v1.53
    """Pico: True, wenn Mainboard_LED den Pin eines Kanals benutzt, den nur Add_Status_LED_Macro ergänzt hat. Die Zeile des Anwenders geht vor."""  # v1.53
    Pins = Split(M06SW.LED_PINNr_List, ' ')  # v1.53
    return any(Pins(Ch) in Mainboard_LED_Pins for Ch in Ident_LED_Added)  # v1.53
#-------------------------------------------------------  # v1.17
#-------------------------------------------------------  # v1.17
# def Remove_Mainboard_LED_Defines(Config_Txt):  # v1.23  # v1.27 (entfallen)
def Remove_Mainboard_LED_Defines(Config_Txt, DynMode=True):  # v1.27
#-------------------------------------------------------  # v1.23
    """ESP32 und Pico (Pins und Status LEDs stehen in der Tabelle der Konfigurationsdatei): die Zeilen '#undef Mainboard_LEDn' und '#define Mainboard_LEDn <Kanal>' aus dem Makro Mainboard_LED() gehoeren nicht in die Kopfdatei (der ESP32 hat keine Mainboard LEDs an diesen Pins,
    die Defines verwiesen ausserdem auf Eingangskanaele). Andere Boards: der Text bleibt unveraendert. Die uebrigen Zeilen, auch '#undef LED_HEARTBEAT_PIN', bleiben."""
    import re  # v1.23
    if not DynMode:  # v1.27: ohne Konfigurationsdatei liest die Firmware Mainboard_LEDn aus der Kopfdatei (LEDs_AutoProg.ino)
        return Config_Txt  # v1.27
    if M02a.Get_BoardTyp() not in (M02.HT_ESP32, M02.HT_PICO):  # v1.26
        return Config_Txt  # v1.23
    return re.sub(r'(?m)^[ \t]*#[ \t]*(?:undef|define)[ \t]+Mainboard_LED\w*\b[^\r\n]*(?:\r?\n|\Z)', '', Config_Txt)  # v1.23
#-------------------------------------------------------  # v1.44
def Write_Mainboard_Pin_List(fp):  # v1.44
#-------------------------------------------------------  # v1.44
    """ESP32 und Pico: Liste der über einen Pin-Alias benutzten GPIOs als Makro MLL_MB_PINS(X) mit X(GPIO, Eingangskanal) je Pin. Mit Konfigurationsdatei steht sie im Zweig CONFIG_ONLY
    (Tabelle .mllmb), sonst liest sie LEDs_AutoProg.ino."""  # v1.44
    if not Mainboard_LED_Pins or M02a.Get_BoardTyp() == M02.HT_AM328:  # v1.44
        return  # v1.44
    VBFiles.writeText(fp, '#define MLL_MB_PINS(X) ' + ' '.join('X(' + Pin + ', Mainboard_LED_GPIO' + Pin + ')' for Pin in Mainboard_LED_Pins), '\n')  # v1.44
#-------------------------------------------------------  # v1.27
def Write_Identify_Defines(fp, DynMode):  # v1.27
#-------------------------------------------------------  # v1.27
    """ESP32 und Pico: #define MLL_IDENTIFY schaltet ~MLLIDENT und ~MLLINFO ein (MLLAdminCommunication.h, MLLIdentify.h), mit und ohne Konfigurationsdatei.
    Ohne Konfigurationsdatei (DynMode falsch) kennt die Firmware keine Tabelle und braucht dazu noch: MLL_FW_VERSION (Antwort auf ~MLLINFO),
    ESP32: MLL_STATUS_LED_OFFSET (Index des Pixels mit den Status LEDs auf LED Kanal 7 in leds[], fehlt es, bleiben die Status LEDs aus),
    Pico: MLL_LED_BUS_PINS (Pins der LED Busse, diese Pins blinken nicht). Andere Boards: nichts."""
    BoardTyp = M02a.Get_BoardTyp()  # v1.27
    if BoardTyp != M02.HT_ESP32 and BoardTyp != M02.HT_PICO:  # v1.27
        return  # v1.27
    if not DynMode:  # v1.27
        VBFiles.writeText(fp, '#define MLL_FW_VERSION "' + WebMLL_Version() + '"', '\n')  # v1.27
    VBFiles.writeText(fp, '#define MLL_IDENTIFY              // Enable MLLIdentify: blink mainboard LEDs during COM port search (~MLLIDENT)', '\n')  # v1.17  # v1.27
    if DynMode:  # v1.27
        Channels = Get_Ident_LEDs()[0]  # v1.52
        if Channels:                                                                                   # die Firmware sucht die LEDs in der Konfigurationsdatei  # v1.52
            VBFiles.writeText(fp, '#define MLL_IDENT_LED_CHANNELS ' + ', '.join(str(Ch) for Ch in Channels) + '   // LED channels with onboard RGB LEDs, used for identification', '\n')  # v1.52
        Write_No_Mainboard_LEDs(fp)  # v1.52
        return  # v1.27
    if BoardTyp == M02.HT_ESP32:  # v1.27
        if Status_LED_Offset >= 0:  # v1.27
            VBFiles.writeText(fp, '#define MLL_STATUS_LED_OFFSET ' + str(Status_LED_Offset) + '   // Index of the pixel with the status LEDs (LED channel ' + str(STATUS_LED_CHANNEL) + ') in leds[]', '\n')  # v1.27
    # elif Ident_LED_Offsets:  # v1.52  # v1.53 (entfallen)
    else:  # v1.27  # v1.53
        if Ident_LED_Offsets:  # v1.53
            VBFiles.writeText(fp, '#define MLL_IDENT_LED_OFFSETS ' + ', '.join(str(Offset) for Offset in Ident_LED_Offsets) + '   // Indices of the onboard RGB LEDs in leds[], used for identification', '\n')  # v1.52
        Write_No_Mainboard_LEDs(fp)  # v1.52
    # else:  # v1.27  # v1.53 (entfallen)
        Pins = sorted(set(int(Pin) for _Ch, Pin, _Off, _Cnt in M06SW.Get_LED_Controller_List() if str(Pin).isdigit()))  # v1.27
        if Pins:  # v1.27
            VBFiles.writeText(fp, '#define MLL_LED_BUS_PINS ' + ', '.join(str(Pin) for Pin in Pins) + '   // Pins of the LED buses (not used for blinking)', '\n')  # v1.27
    VBFiles.writeText(fp, '', '\n')  # v1.27
#-------------------------------------------------------  # v1.52
def Write_No_Mainboard_LEDs(fp):  # v1.52
#-------------------------------------------------------  # v1.52
    """MLL_IDENT_NO_MAINBOARD_LEDS: die Platine hat keine Mainboard LEDs (MoLLi), die Firmware steuert deren Pins nicht an."""  # v1.52
    if not Get_Ident_LEDs()[1]:  # v1.52
        VBFiles.writeText(fp, '#define MLL_IDENT_NO_MAINBOARD_LEDS   // this board has no mainboard LEDs', '\n')  # v1.52
#-------------------------------------------------------
def ExpandName(Variablename):
#-------------------------------------------------------
    _fn_return_value = ""
    # 03.03.23 Juergen new function
    if Left(Variablename, 1) == '$':
        #ExpandName = Replace(Variablename, "$", "I" + Trim(Str(includeCount)) + "_")
        _fn_return_value = 'I' + Trim(Str(includeCount)) + '_' + Mid(Variablename, 2)
    else:
        _fn_return_value = Variablename
    return _fn_return_value

#-------------------------------------------------------
def AddressExists(Addr):
#-------------------------------------------------------
    # ToDo: Überlappungen prüfen wenn InCnt > 1
    # v1.21: einfache Liste. Vorher begann sie mit dem Element 0 (vbObjectInitialize, Erase setzte nur Nullen): die Adresse 0 (Selectrix Channel 0, Bitposition 1) galt als schon vorhanden
    if Addr in AddrList:
        return True
    AddrList.append(Addr)
    return False

#-------------------------------------------------------
def Clear_MaxLEDNr():
#-------------------------------------------------------
    global MaxLEDNr
    idx = Long()
    for idx in vbForRange(0, M02.LED_CHANNELS - 1):
        MaxLEDNr[idx] = 0

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: InpTyp - ByVal 
#-------------------------------------------------------
def AddressRangeExists(Addr, cnt, InpTyp):
#-------------------------------------------------------
    _fn_return_value = False
    Ad = Long()
    InpTypMod = Long()

    i = Long()
    #-------------------------------------------------------------------------------------
    # If the InpTyp is a button (Red / Green) two virtual adresses are used.
    # One for each button.
    # For OnOff switches one address is used twice
    # To destinguish the two cases the address is multiplied by 2 and 0/1 is added
    #
    
    M09.Set_Tast_Txt_Var()
    # Set the global variables Red_T, Green_T, ...          06.03.20:
    _select58 = InpTyp
    if (_select58 == M09.Red_T):
        InpTypMod = 1
    elif (_select58 == M09.Green_T):
        InpTypMod = 2
    elif (_select58 == M09.OnOff_T):
        InpTypMod = 3
    elif (_select58 == M09.Tast_T):
        InpTypMod = 3
    else:
        P01.MsgBox('Internal Error: Unknown InpTyp in AddressRangeExists', vbCritical,"Error")
        M30.EndProg()
    Ad = Addr
    for i in vbForRange(1, cnt):
        if InpTypMod & 1:
            if AddressExists(Ad * 2):
                _fn_return_value = True
                return _fn_return_value
        if InpTypMod & 2:
            if AddressExists(Ad * 2 + 1):
                _fn_return_value = True
                return _fn_return_value
        _select59 = InpTypMod
        if (_select59 == 1):
            InpTypMod = 2
        elif (_select59 == 2):
            InpTypMod = 1
            Ad = Ad + 1
        elif (_select59 == 3):
            Ad = Ad + 1
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Inp_Typ - ByVal 
#-------------------------------------------------------
def Get_Next_Typ(Inp_Typ):
#-------------------------------------------------------
    _fn_return_value = ""
    M09.Set_Tast_Txt_Var()
    # Set the global variables Red_T, Green_T, ...          06.03.20:
    _select60 = Inp_Typ    
    if (_select60 == M09.OnOff_T):
        _fn_return_value = M09.OnOff_T
    elif (_select60 == M09.Red_T):
        _fn_return_value = M09.Green_T
    elif (_select60 == M09.Green_T):
        _fn_return_value = M09.Red_T
    elif (_select60 == M09.Tast_T):
        _fn_return_value = M09.Tast_T
    elif (_select60 == 'O_RET_MSG'):
        _fn_return_value = 'O_RET_MSG'
        # 12.02.23:    
    else:
        P01.MsgBox('Internal error: Undefined Inp_Typ: \'' + Inp_Typ + '\' in Get_Next_Typ()', vbCritical, 'Internal error in Get_Next_Typ()')
        M30.EndProg()
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Addr - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: InTyp - ByVal 
#----------------------------------------------------------------------------------
def Gen_Address_Define_Name(Addr, InTyp):
#----------------------------------------------------------------------------------
    _fn_return_value = ""
    if M25.Page_ID == 'Selectrix':
        _fn_return_value = 'INCH_SX_' + str(Int(Addr / 8)) + '_' +  str(( Addr % 8 )  + 1 )+ Replace(Mid(Get_Typ_Const(InTyp), 2, 255), ',', '')
    else:
        # 13.02.23: Hardi
        if InTyp == 'O_RET_MSG':
            NrStr = str(Hex(Addr + 0x3000))
            NrStr = Left(NrStr, Len(NrStr) - 1) + '_' + Right(NrStr, 1)
        else:
            NrStr = str(Addr)        
        _fn_return_value = 'INCH_' + M25.Page_ID + '_' + NrStr + Replace(Mid(Get_Typ_Const(InTyp), 2, 255), ',', '')
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Addr - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Channel - ByVal 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Comment - ByVal 
#----------------------------------------------------------------------------------
def Generate_Define_Line(Addr, row, Channel, Comment, IsRM):
#----------------------------------------------------------------------------------
    _fn_return_value = ""
    
    COMMENT_DEFINE = '   // '

    Name = String()
    
    i = Long()

    InTyp = String()
    
    MacroName = String()
    
    AliasName = String() 
    # 12.02.23: Hardi: Added IsRM
    
    # Generate defines for the input channels for expert users
    if IsRM:
        # 12.02.23: Hardi
        InTyp = 'O_RET_MSG'
    else:    
        InTyp = P01.Cells(row, M25.Inp_Typ_Col)
    M09.Set_Tast_Txt_Var()
    for i in vbForRange(1, P01.val(P01.Cells(row, M25.InCnt___Col))):
        #Name = "INCH_" & M25.Page_ID & "_" & Addr & Replace(Mid(Get_Typ_Const(InTyp), 2, 255), ",", "")
        Name = Gen_Address_Define_Name(Addr, InTyp)
        _fn_return_value = _fn_return_value + '#define ' + M30.AddSpaceToLen(Name, 22) + '  ' + M30.AddSpaceToLen(str(Channel), 4) + COMMENT_DEFINE + Comment + vbCrLf
        # 21.12.22 replace vbcr with vbcrlf
        if InTyp != M09.Red_T:
            Addr = Addr + 1
        InTyp = Get_Next_Typ(InTyp)
        Channel = Channel + 1
        Comment = '    "'
    # Generate Alias name if "// Define Input(" is used
    # 14.02.23: Hardi
    MacroName = P01.Cells(row, M25.Config__Col)
    if Left(MacroName, Len('// Define Input(')) == '// Define Input(':
        AliasName = Split(Mid(MacroName, Len('// Define Input(') + 1), ')')(0)
        if AliasName != '':
            if M06SW.Alias_Names_List == '':
                M06SW.Alias_Names_List = vbCrLf + '// Alias definitions defined with \'Define Input()\'' + vbCrLf
            M06SW.Alias_Names_List = M06SW.Alias_Names_List + '#define ' + M30.AddSpaceToLen(AliasName, 20) + ' ' + Name + vbCrLf
    
    return _fn_return_value

#----------------------------------------------------
def Get_Description(r):
#----------------------------------------------------
    _fn_return_value = Trim(P01.Cells(r, M25.Descrip_Col))
    # If Get_Description = "" Then Get_Description = Cells(r, Config__Col) ' 02.03.20: Old: Why should the macro be repeated? It gets verry long if "#define" lines are used
    if _fn_return_value == '':
        _fn_return_value = 'Excel row ' + str(r)
        # 02.03.20: New
    _fn_return_value = Replace(_fn_return_value, vbLf, '| ')
    return _fn_return_value

#----------------------------------------------------
def Activate_DayAndNightTimer(Cmd):
#----------------------------------------------------
    global DayAndNightTimer #"HL
    
    args = vbObjectInitialize(objtype=String)

    Period = Double()
    #--------------------------------------------------------
    args = Split(Trim(Replace(Replace(Cmd, 'DayAndNightTimer(', ''), ')', '')), ',')
    Period = P01.val(Trim(args(1)))
    DayAndNightTimer = vbCrLf + '#define DayAndNightTimer_Period    ' + str(Round(Period * 60 * 1000 / 512, 0)) + vbCrLf
    # 21.12.22 replace vbcr with vbcrlf
    if Trim(args(0)) != 'SI_1':
        DayAndNightTimer = DayAndNightTimer + '#define DayAndNightTimer_InCh      ' + Trim(args(0)) + vbCrLf
        # 21.12.22 replace vbcr with vbcrlf
    _fn_return_value = True
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Cmd - ByVal 
#----------------------------------------------------
def Do_Replace_Sym_Pin_Name(Cmd, PinStr):
#----------------------------------------------------

    MB_LED_Nr_Str_Arr = vbObjectInitialize(objtype=String)

    MB_LED_Pin_Nr_Arr = vbObjectInitialize(objtype=String)

    i = Long()
    #----------------------------------------------------------------------------------------
    MB_LED_Nr_Str_Arr = Split(M02.MB_LED_NR_STR, ' ')
    MB_LED_Pin_Nr_Arr = Split(Replace(M02.MB_LED_PIN_NR, '  ', ' '), ' ')
    if UBound(MB_LED_Nr_Str_Arr) != UBound(MB_LED_Pin_Nr_Arr):
        P01.MsgBox('Internal Error: Array hafe different size in \'Do_Replace_Sym_Pin_Name()\'', vbCritical, 'Internal Error')
        M30.EndProg()
    for i in vbForRange(0, UBound(MB_LED_Nr_Str_Arr)):
        if PinStr == MB_LED_Nr_Str_Arr(i):
            _fn_return_value = Replace(Cmd, '(' + MB_LED_Nr_Str_Arr(i) + ',', '(' + MB_LED_Pin_Nr_Arr(i) + ',')
            return _fn_return_value
    P01.MsgBox('Internal Error: PinStr not found in \'Do_Replace_Sym_Pin_Name()\'', vbCritical, 'Internal Error')
    M30.EndProg()
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Cmd - ByRef 
#----------------------------------------------------
def Proc_Special_Functions(Row, Cmd, LEDNr, ChannelBaseOffset, Channel):  # v1.03
#----------------------------------------------------
    _fn_return_value = False
    Replace_Sym_Pin_Name = False
    if Left(Cmd, Len('Mainboard_LED(')) == 'Mainboard_LED(':
        PinOrNr = Split(Replace(Cmd, 'Mainboard_LED(', ''), ',')(0)
        if InStr(' ' + M02.MB_LED_NR_STR + ' ', ' ' + PinOrNr + ' ') > 0:
            Replace_Sym_Pin_Name = True
        elif not IsNumeric(PinOrNr):  # v1.44: Pin-Alias, zum Beispiel KEY80_P1
            Alias = Trim(PinOrNr)  # v1.44
            Pin = M06SW.Alias_To_Output_Pin(Alias)  # v1.44
            if Pin == '':  # v1.44
                M06SW.Show_Invalid_Mainboard_Pin(Alias)  # v1.44
                return _fn_return_value, Cmd  # v1.44
            Mainboard_LED_Pins[Pin] = Alias  # v1.44
            if M02a.Get_BoardTyp() == M02.HT_AM328:  # v1.44: der Nano hat für jeden Ausgang eine LED-Nummer, weiter wie bei D2, A1 ...
                NewName = Pin if Left(Pin, 1) == 'A' else 'D' + Pin  # v1.44
                Replace_Sym_Pin_Name = True  # v1.44
            else:  # v1.44: ESP32, ESP32-S3, Pico: GPIO direkt (Mainboard_LED_GPIO17)
                NewName = '_GPIO' + Pin  # v1.44
            Cmd = 'Mainboard_LED(' + NewName + Cmd[Cmd.index(','):]  # v1.44
            PinOrNr = NewName  # v1.44
        if ( PinOrNr == '4' or PinOrNr == 'D4' )  and M06SW.PIN_A3_Is_Used():
            # Problem if the SwitchB or C is used. If the CAN mode is used the Mainboard LED may be used. It will overwrite the HB
            P01.MsgBox(M09.Get_Language_Str('Achtung: Die Mainboard LED 4 kann nicht benutzt werden wenn der PIN A3 an anderer Stelle benutzt wird (CAN, SwitchB oder SwitchC).'), vbCritical,M09.Get_Language_Str('Pin A3 ist bereits benutzt'))
            return _fn_return_value, Cmd
        if PinOrNr == '13' or PinOrNr == 'D13':
            # The heartbeat LED can't be used if Mainboard LED 13 is used. Attention: Don't use the Mainboard LEDs 10-13 together with the CAN
            # 09.10.20:
            Cmd = Cmd + vbCrLf + '  #undef  LED_HEARTBEAT_PIN  /* Use the heartbeat LED at pin A3 */' + vbCrLf + '  #define LED_HEARTBEAT_PIN A3' + Space(79)
            # 21.12.22 replace vbcr with vbcrlf
        if Replace_Sym_Pin_Name:
            Cmd = Do_Replace_Sym_Pin_Name(Cmd, PinOrNr)
        Cmd = Replace(Replace(Replace(Cmd, 'Mainboard_LED(', '#define Mainboard_LED'), ',', ' '), ')', '')
        MB_LED_Name = Cmd.split()[1]                                                                  # v1.17: z.B. Mainboard_LED1 (D3 ist schon durch 1 ersetzt)
        Cmd = '#undef  ' + MB_LED_Name + '   /* no warning "redefined" if the LED is used more than once */' + vbCrLf + '  ' + Cmd  # v1.17
    if Left(Cmd, Len('DayAndNightTimer(')) == 'DayAndNightTimer(':
        if not Activate_DayAndNightTimer(Cmd):
            return _fn_return_value, Cmd
        Cmd = '// ' + Cmd
    if InStr(Cmd, M02.SF_LED_TO_VAR) > 0:
        fret, Cmd = M06LED.Add_LED2Var_Entry(Cmd, LEDNr)
        if not fret:
            return _fn_return_value, Cmd
    if InStr(Cmd, M02.SF_NAME_LED_NUMBER + '(') > 0:                                                  # 08.12.25:  # v1.03
        fret, Cmd = M06LED.Add_LED_Name_Entry(Row, Cmd, LEDNr, M02.SF_NAME_LED_NUMBER)  # v1.03
        if not fret:  # v1.03
            return _fn_return_value, Cmd  # v1.03
    if InStr(Cmd, M02.SF_NAME_LED_OFFSET + '(') > 0:                                                  # 08.12.25:  # v1.03
        fret, Cmd = M06LED.Add_LED_Name_Entry(Row, Cmd, LEDNr - ChannelBaseOffset, M02.SF_NAME_LED_OFFSET)  # v1.03
        if not fret:  # v1.03
            return _fn_return_value, Cmd  # v1.03
    if InStr(Cmd, M02.SF_SERIAL_SOUND_PIN) > 0:
        # 08.10.21: Juergen
        fret, Cmd = M06Sound.Add_SoundPin_Entry(Row, Cmd, LEDNr)
        if not fret:
            return _fn_return_value, Cmd
    if InStr(Cmd, M02.SF_PRO_SOUND_LED) > 0:  # v1.51
        fret, Cmd = M06Sound.Add_ProSound_Entry(Row, Cmd, LEDNr)  # v1.51
        if not fret:  # v1.51
            return _fn_return_value, Cmd  # v1.51
    _fn_return_value = True
    return _fn_return_value, Cmd

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Channel_or_define - ByVal 
#----------------------------------------------------
def Generate_Config_Line(LEDNr, ChannelBaseOffset, Channel_or_define, r, Config_Col, Addr):  # v1.03
#----------------------------------------------------
    
    global LocInChNr
    _fn_return_value = ""
    
    Txt = String()

    lines = Variant()

    line = Variant()

    Res = String()

    AddDescription = Boolean()

    Description = String()

    Inc_LocInChNr = False #Boolean()
    #-----------------------------------------------------------------------------------------------------------------------------------
    # ToDo: Add checks like
    # - open/closing braket test
    # - characters after #LED, #InCh
    Txt = P01.Cells(r, Config_Col)
    if Trim(Txt) == '':
        return _fn_return_value
    lines = Split(Txt, vbLf)
    Description = Get_Description(r)
    AddDescription = Description != ''
    for line in lines:
        Comment = ''
        Cmd = ''
        CommentStart = InStr(line, '//')
        if CommentStart == 0:
            Cmd = line
        elif CommentStart == 1:
            Comment = line
        else:
            #Cmd = Left(line, CommentStart)
            #Comment = Mid(line, CommentStart + 1, 1000)
            Cmd = Left(line, CommentStart-1) # Comment starts at CommentStart -1
            Comment = Mid(line, CommentStart, 1000)
        # search for macros having $ Args
        if InStr(Cmd, '(') != 0 and InStr(Cmd, '$') != 0:
            # 28.01.24 Juergen
            Arg_List = M06SW.Get_Arguments(Cmd)
            for ArgNr in vbForRange(0, UBound(Arg_List)):
                Arg = Arg_List(ArgNr)
                ExpandArg = ExpandName(Arg)
                if ExpandArg != Arg:
                    Cmd = Replace(Cmd, Arg + ')', ExpandArg + ')')
                    Cmd = Replace(Cmd, Arg + ',', ExpandArg + ',')
        if LEDNr < 0:
            P01.Cells(r, M25.Config__Col).Select()
            P01.MsgBox(M09.Get_Language_Str('Fehler: Die LED Nummer darf nicht negativ werden. Das kann durch eine falsche Angabe bei einem vorangegangenen "Next_LED" Befehl passieren.'), vbCritical, M09.Get_Language_Str('Fehler: Negative LED Nummer'))
            _fn_return_value = '#ERROR#'
            return _fn_return_value
        Cmd = Replace(Cmd, '#LED', str(LEDNr))
        if Addr >= 0 or Addr == - 2:
            Cmd = Replace(Cmd, '#InCh', str(Channel_or_define))
        else:
            Cmd = Replace(Cmd, '#InCh', 'SI_1')
        if InStr(Cmd, '#LocInCh') > 0:
            if P01.Cells(r, M25.LocInCh_Col) == 0:
                # P01.MsgBox('Interner Fehler: \'#LocInCh\' wird verwendet aber \'Loc InCh\' ist 0 oder leer in Zeile ' + r, vbCritical, 'Interner Fehler')  # v1.49 (entfallen)
                P01.MsgBox('Interner Fehler: \'#LocInCh\' wird verwendet aber \'Loc InCh\' ist 0 oder leer in Zeile ' + str(r), vbCritical, 'Interner Fehler')  # v1.49
                M30.EndProg()
            Cmd = Replace(Cmd, '#LocInCh', 'LOC_INCH' + str(LocInChNr))
            Inc_LocInChNr = True
            # 18.11.19:
            
        if InStr(Cmd, '#ChannelOffset') > 0:                                                         # 08.12.25: Juergen introduce variable #ChannelOffset  # v1.03
            Cmd = Replace(Cmd, '#ChannelOffset', str(ChannelBaseOffset))  # v1.03
        fret,Cmd = Proc_Special_Functions(r, Cmd, LEDNr, ChannelBaseOffset, Channel_or_define) #*HL  # v1.03
        if fret == False:
            _fn_return_value = '#ERROR#'
            P01.Cells(r, M25.Config__Col).Select()
            return _fn_return_value
        
        if M38.IsExtensionKey(Cmd):
            # 31.01.22: Juergen
            res,Cmd = M38.Add_Extension_Entry(Cmd) #*HL ByRef
            if not res:
                _fn_return_value = '#ERROR#'
                P01.Cells(r, M25.Config__Col).Select()
            return _fn_return_value        
        
        if P01.Cells(r, M25.LEDs____Col) == M02.SerialChannelPrefix:
            # 08.10.20: 08.10.21: Juergen
            if not M06Sound.CheckSoundChannelDefined(LEDNr):
                _fn_return_value = '#ERROR#'
                P01.Cells(r, M25.Config__Col).Select()
                return _fn_return_value
            
        if Right(RTrim(Cmd), 1) == '/':
            Add_Backslash_to_End = True
            Cmd = RTrim(Cmd)
            Cmd = Left(Cmd, Len(Cmd) - 1)
        else:
            Add_Backslash_to_End = False
            # Don't add a '\' to all following lines
            # 02.03.20:
        Cmd = '  ' + Cmd + Comment
        
        if AddDescription:
            Cmd = M30.AddSpaceToLen(Cmd, 109) + ' /* ' + Description
        elif Description != '':
            Cmd = M30.AddSpaceToLen(Cmd, 109) + ' /*     "'
        Cmd = M30.AddSpaceToLen(Cmd, 300) + ' */'
        
        if Add_Backslash_to_End:
            Cmd = Cmd + ' /'
            # 25.11.19:
            
        AddDescription = False
        Res = Res + Cmd + vbCrLf 
        # 21.12.22 replace vbcr with vbcrlf
    # Added by Misha 29-03-2020
    # 14.06.20: Added from Mishas version
    # Changed by Misha 20-04-2020
    if InStr(Left(Res, InStr(Res, ')')), 'Multiplexer') > 0:
        Res = vbCrLf + M80.Get_Multiplexer_Group(Res, Description, r) + vbCrLf 
        # 21.12.22 replace vbcr with vbcrlf
    # End Changes by Misha
    if Inc_LocInChNr:
        LocInChNr = LocInChNr + P01.val(P01.Cells(r, M25.LocInCh_Col))
        # 18.11.19: Moved down
    _fn_return_value = Res
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Inp_Typ - ByVal 
#----------------------------------------------------------------
def Get_Typ_Const(Inp_Typ):
#----------------------------------------------------------------
    _fn_return_value=""
    M09.Set_Tast_Txt_Var()
    _select61 = str(Inp_Typ)
    if (_select61 == M09.OnOff_T):
        _fn_return_value = 'S_ONOFF,'
    elif (_select61 == M09.Red_T):
        _fn_return_value = 'B_RED,  '
    elif (_select61 == M09.Green_T):
        _fn_return_value = 'B_GREEN,'
    elif (_select61 == M09.Tast_T):
        _fn_return_value = 'B_TAST, '
    elif (_select61 == 'O_RET_MSG'):
        _fn_return_value = 'O_RET_MSG,'  # 12.03.23: Hardi    
    else:
        P01.MsgBox('Internal error: Undefined Inp_Typ: \'' + str(Inp_Typ) + '\' in Get_Typ_Const()', vbCritical, 'Internal error in Get_Typ_Const()')
        M30.EndProg()
    return _fn_return_value

#----------------------------------------------------------------  # v1.41
def Check_LED_Ranges(r, Config_Txt, NumLeds, LEDNr):  # v1.41
    """Die Firmware prüft nicht, ob ein Makro leds[] verlässt: Fehler für jeden Zugriff der Zeile außerhalb von leds[0 .. NumLeds-1] (M06_LED_Range)."""
    if Trim(P01.Cells(r, M25.LEDs____Col)) == M02.SerialChannelPrefix:                                  # Sound Kanal: keine LEDs
        return
    Texts = {'count': "Fehler: Die LED Anzahl #2# bei '#3#' in Zeile #1# ist ungültig. Erlaubt sind -127 bis 127.",
             'write': "Fehler: '#2#' in Zeile #1# schreibt auf die LEDs #3# bis #4#. Vorhanden sind nur die LEDs 0 bis #5# (über alle LED Kanäle gezählt).",
             'read': "Fehler: '#2#' in Zeile #1# liest die LEDs #3# bis #4#. Vorhanden sind nur die LEDs 0 bis #5# (über alle LED Kanäle gezählt)."}
    for Kind, Name, First, Last in M06R.Check(Config_Txt, str(P01.Cells(r, M25.Config__Col)), ConfigTxt, LEDNr, NumLeds):
        Msg = M09.Get_Language_Str(Texts[Kind])
        Values = (('#2#', First), ('#3#', Name)) if Kind == 'count' else (('#2#', Name), ('#3#', First), ('#4#', Last), ('#5#', NumLeds - 1))
        for Key, Value in (('#1#', r),) + Values:
            Msg = Msg.replace(Key, str(Value))
        Add_to_Err(P01.Cells(r, M25.Config__Col), Msg)

#----------------------------------------------------------------
def Add_to_Err(r, Txt):
#----------------------------------------------------------------
    global ErrorText
    
    if ErrorText == '':
        r.Select()
        # Marc the first error location
    ErrorText = ErrorText + Txt + vbCr

#--------------------------------------------------------------------------------------------
def Add_Start_Value_Line(r, Mask, Pos, Description):
    global Start_Values, Channel
#--------------------------------------------------------------------------------------------
    Start_Values = Start_Values + M30.AddSpaceToLen('  MobaLedLib.Set_Input(' + str(Channel + Pos) + ', 1);', 109) + ' // ' + Description + vbCrLf 
    # 21.12.22 replace vbcr with vbcrlf

#--------------------------------------------------------------------------------------------
def Create_Start_Value_Entry(r):
#--------------------------------------------------------------------------------------------
    sv = Long()

    i = Long()

    Mask = Long()

    Description = String()
    #----------------------------------------------
    # Fill the global string "Start_Values"
    sv = P01.val(P01.Cells(r, M25.Start_V_Col))
    if sv == 0:
        return
    if sv < 0:
        # Add_to_Err(P01.Cells(r, M25.Start_V_Col), M09.Get_Language_Str('Negativer Startwert in Zeile ') + r)  # v1.49 (entfallen)
        Add_to_Err(P01.Cells(r, M25.Start_V_Col), M09.Get_Language_Str('Negativer Startwert in Zeile ') + str(r))  # v1.49
    Description = Get_Description(r)
    Mask = 1
    for i in vbForRange(0, P01.val(P01.Cells(r, M25.InCnt___Col)) - 1):
        if ( sv & Mask )  > 0:
            Add_Start_Value_Line(r, Mask, i, Description)
            Description = '   "'
        Mask = Mask * 2
    if sv > Mask - 1:
        Add_to_Err(P01.Cells(r, M25.Start_V_Col), M09.Get_Language_Str('Startwert in Zeile ') + str(r) + M09.Get_Language_Str(' ist zu groß. Maximal möglicher Wert: ') + str(Mask - 1))


# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: AddrStr - ByRef 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: LEDsInUse - ByRef 
#--------------------------------------------------------------------------------------------
def Create_Header_Entry(r, AddrStr, IsRM, LEDOffset, LEDsInUse, MaxLEDNrInSheet):
#--------------------------------------------------------------------------------------------
    global LEDNr, ConfigTxt, CurrentCounterId, Store_ValuesTxt, Store_Val_Written, InChTxt, Ext_AddrTxt, Channel,Start_Values,AddrComment, Channel, Previous_LEDChannel  # v1.01
    
    _fn_return_value = False
    ADDR_BORDER = '           { '

    COMMENT_START = '      // '

    STORE_BORDER = '           { '

    Comment = String()

    AddrTxt_Line = String()

    Inp_Typ = String()

    InCnt = Long()

    Channel_or_define = String()

    Addr = Long()

    LEDs_Channel = Long()

    LEDs = String()

    ErrorMessage = String()

    ErrorTitle = String()

    Res = String()

    storeStatusType = Integer()

    TextLine = String()
    
    LEDCnt = Long()
    
    Inp_TypR = None
    #-----------------------------------------------------------------------------------
    # Fills the global strings
    # - "ConfigTxt":    Configuration array "MobaLedLib_Configuration()"
    # - "Ext_AddrTxt":  addresses for DCC, Selextrix or CAN: (Array Ext_Addr[])
    # - "Start_Values": Initial values for DCC, Selextrix or CAN
    # - "InChTxt":      defines like "#defines INCH_DCC_1_ONOFF " for expert user
    # Calculate "Channel" = the next input channel number
    Comment = Get_Description(r)
    Excel_row = r
    InCnt = P01.val(P01.Cells(r, M25.InCnt___Col))
    # 08.10.21: avoid error is cell is empty
    if IsNumeric(AddrStr):
        Addr = P01.val(AddrStr)
    else:
        Addr = - 2
        # it's a variable
        Channel_or_define = AddrStr
    if Addr >= 1:                                                                                    # 08.12.25: Juergen special handling for address 0  # v1.03
        Inp_TypR = P01.Cells(r, M25.Inp_Typ_Col)
        if IsRM == False:  
            # 12.02.23: Hardi        
            M20.Complete_Typ(Inp_TypR, True)
            # Check Inp_Typ. If not valid call the dialog
            if Inp_TypR == '':
                return _fn_return_value
            Inp_Typ = Inp_TypR
            # 12.02.23: Hardi
        else:
            M09.Set_Tast_Txt_Var()
            # Set the global variables Red_T, Green_T, ...
            # 12.02.23: Hardi
            Inp_Typ = M09.OnOff_T
            # 12.02.23: Hardi
            
        if AddressRangeExists(Addr, InCnt, Inp_Typ):
            # 12.02.23: Old: Inp_TypR
            Channel_or_define = Gen_Address_Define_Name(Addr, Inp_Typ)
            # 12.02.23: Old: Inp_TypR
            if InStr(InChTxt, Channel_or_define) == 0:
                Add_to_Err(P01.Cells(r, M25.Inp_Typ_Col), M09.Get_Language_Str('Die Adresse \'') + str(Addr) + M09.Get_Language_Str('\' in Zeile ') + str(r) + M09.Get_Language_Str(' wird bereits mit einem anderen Typ benutzt.'))
            Addr = - 2
        else:
            Channel_or_define = Channel
            
    # Trim(Val(Zelle)) ist nie leer (Val('') ist 0): Zeilen ohne LED Kanal bekamen immer Kanal 0 und den Offset von Kanal 0 (z. B. LED_to_Var in einem eingebundenen Blatt)
    # if Trim(P01.val(P01.Cells(r, M25.LED_Cha_Col))) == "": # Then                                  ' 13.02.2025 Juergen  fix ToDo's #27
    if Trim(P01.Cells(r, M25.LED_Cha_Col)) == "": # Then                                  ' 13.02.2025 Juergen  fix ToDo's #27  # v1.01
        LEDs_Channel = Previous_LEDChannel
    else:
        LEDs_Channel = P01.val(P01.Cells(r, M25.LED_Cha_Col))
        Previous_LEDChannel = LEDs_Channel
    
    LEDs = P01.Cells(r, M25.LEDs____Col)
    if Trim(LEDs) == M02.SerialChannelPrefix:
        # 10.08.21: Juergen add sound channel
        if LEDs_Channel < 0 or LEDs_Channel >= M02.SERIAL_CHANNELS:
            ErrorMessage = Replace(Replace(M09.Get_Language_Str('Fehler: Der \'Sound Kanal\' in Zeile #1# ist ungültig.' + vbCr + 'Es sind die Sound Kanäle 0-#2# erlaubt.'), "#1#", r), '#2#', Str(M02.SERIAL_CHANNELS - 1))
            ErrorTitle = M09.Get_Language_Str('Ungültiger Sound Kanal')
    else:
        if LEDs_Channel < 0 or LEDs_Channel >= M02.LED_CHANNELS:
            ErrorMessage = Replace(Replace(M09.Get_Language_Str('Fehler: Der \'LED Kanal\' in Zeile #1# ist ungültig.' + vbCr + 'Es sind die Led Kanäle 0-#2# erlaubt.'), "#1#", r), '#2#', Str(M02.LED_CHANNELS - 1))
            ErrorTitle = M09.Get_Language_Str('Ungültiger LED Channel')
    if ErrorMessage != '':
        OldEvents = P01.Application.EnableEvents
        P01.Application.EnableEvents = False
        P01.Cells(r, M25.LED_Cha_Col).Select()
        P01.Application.EnableEvents = OldEvents
        P01.MsgBox(ErrorMessage, vbCritical, ErrorTitle)
        return _fn_return_value
    LEDNr = M20.Get_LED_Nr(LEDNr, r, LEDs_Channel)
    # Entry for the configuration array which contains the macros
    Res = Generate_Config_Line(LEDNr + LEDOffset[LEDs_Channel], Start_LED_Channel[LEDs_Channel], Channel_or_define, r, M25.Config__Col, Addr)   # v1.03
    # 17.04.23 Juergen
    if Res == '#ERROR#':
        return _fn_return_value
    Check_LED_Ranges(r, Res, int(sum(LEDs_per_Channel(Nr) for Nr in range(M02.LED_CHANNELS))), LEDNr + LEDOffset[LEDs_Channel])  # NUM_LEDS  # v1.41
    ConfigTxt = ConfigTxt + Res
    #begin change 01.05.20: Jürgen
    _select62 = GetMacroStoreType(r)
    if (_select62 == M02.MST_CTR_NONE) or (_select62 == M02.MST_CTR_ON) or (_select62 == M02.MST_CTR_OFF):
        CurrentCounterId = CurrentCounterId + 1
    if IsRM:
        # 12.02.23: Hardi
        storeStatusType = M02.SST_S_ONOFF  
        # Eigentlich muss der Status nicht gespeichert werden
    else:    
        storeStatusType = Check_And_Get_Store_Status(r, Addr, Inp_TypR, Channel_or_define) 
        #ERROR? Inp_TypR might be Inp_Typ
    if storeStatusType < M02.MST_None:
        return _fn_return_value
    if IsRM:
        Inp_Typ = 'O_RET_MSG'
        # Very dirty
        # 12.02.23: Hardi
        # ToDo: Kann nur dann aktiviert werden wenn zusätzlich eine Zubehör Adresse empfangen wird
        #       Wenn die Zeile nicht aktiviert ist, dann wird das Store_Values[] array angelegt
        #       Das ist zunächst nicht schlimm solange "#define ENABLE_STORE_STATUS()" nicht verwendet wird
        #       Es gefällt mir aber nicht dass, wenn es benutzt wird, die Rückmelder im EEPROM gespeichert werden.
        storeStatusType = M02.SST_DISABLED    
    
    if storeStatusType > M02.MST_None:
        # get lastet translated name of channel
        if not Inp_TypR is None and Addr >= 0:
            Channel_or_define = Gen_Address_Define_Name(Addr, Inp_Typ)
        # 12.02.23: Old: Inp_TypR ToDo: Braucht man das "Not Inp_TypR Is Nothing" überhaupt
        if storeStatusType == M02.SST_S_ONOFF or storeStatusType == M02.SST_TRIGGER:
            # avoid duplicate entries
            if ( InStr(Store_Val_Written, ' ' + Channel_or_define + ' ') )  == 0:
                if storeStatusType == M02.SST_S_ONOFF:
                    TextLine = STORE_BORDER + 'IS_TOGGLE + '
                    if InCnt > 8:  # v1.43
                        Store_Wide_Rows.append(r)  # v1.43
                else:
                    TextLine = STORE_BORDER + 'IS_PULSE  + '
                    
                if InCnt > 63:
                    # 05.01.23: Hardi
                    P01.MsgBox(Replace(M09.Get_Language_Str('Fehler: Die Anzahl der zu speichernden Eingänge in Zeile #1# ist zu groß (> 63)'), '#1#', r), vbCritical, M09.Get_Language_Str('Fehler: Anzahl der Eingänge zu groß'))
            
                TextLine = TextLine + M30.AddSpaceToLen(str(InCnt), 2) + ', '
                TextLine = TextLine + M30.AddSpaceToLen(Channel_or_define, 20) + '},'
                TextLine = TextLine + COMMENT_START + Comment
                Store_ValuesTxt = Store_ValuesTxt + TextLine + vbCrLf
                # 21.12.22 replace vbcr with vbcrlf
                Store_Val_Written = Store_Val_Written + ' ' + Channel_or_define + ' '
                #end change 01.05.20: Jürgen
    if storeStatusType == M02.SST_COUNTER_ON:
        # diese Variante würde nur ein Byte pro Counter verwenden,
        # allerdings is der zusätzliche code zum Behandeln der zusätlzichen Liste
        # in den häufigsten Fällen größer als jene Bytes, die man mit dieser Variante einsparen könnte
        #TextLine = TextLine & AddSpaceToLen(CurrentCounterId, 4) & "},"
        #TextLine = TextLine & COMMENT_START & Comment
        #Store_CountersTxt = Store_CountersTxt & TextLine & vbCrLf
        TextLine = STORE_BORDER + 'IS_COUNTER    , '
        TextLine = TextLine + M30.AddSpaceToLen('COUNTER_ID ' + str(CurrentCounterId), 20) + '},'
        TextLine = TextLine + COMMENT_START + Comment
        Store_ValuesTxt = Store_ValuesTxt + TextLine + vbCrLf
        # 21.12.22 replace vbcr with vbcrlf
    #end change 01.05.20: Jürgen
    if Addr >= 1:                                                                                    # 08.12.25: Juergen allow only addresses >0  # v1.03
        # Defines for expert users and duplicate adresses
        InChTxt = InChTxt + Generate_Define_Line(Addr, r, Channel, Comment, IsRM)
        # Definition of the array with the external adresses for DCC, Selecrix and CAN
        AddrTxt_Line = ADDR_BORDER + M30.AddSpaceToLen(str(Addr), 5)
        #AddrTxt_Line = AddrTxt_Line + '+ ' + Get_Typ_Const(Inp_TypR) + ' ' + M30.AddSpaceToLen(InCnt, 2) + '},'
        AddrTxt_Line = AddrTxt_Line + '+ ' + M30.AddSpaceToLen(Get_Typ_Const(Inp_Typ), 11) + M30.AddSpaceToLen(str(InCnt), 2) + '},'
        # 13.02.23: Hardi: Added AddSpaceToLen(..11)
        Ext_AddrTxt = Ext_AddrTxt + AddrTxt_Line + COMMENT_START
        if AddrComment != '':
            Ext_AddrTxt = Ext_AddrTxt + M30.AddSpaceToLen(AddrComment, 10)
        Ext_AddrTxt = Ext_AddrTxt + Comment + vbCrLf
        # 21.12.22 replace vbcr with vbcrlf
        Create_Start_Value_Entry(r)
        # Calculate the next input channel number
        _with109 = P01.Cells(r, M25.InCnt___Col)
        if _with109.Value != '':
            if not IsNumeric(_with109.Value) or P01.val(_with109.Value) < 0 or P01.val(_with109.Value) > 100:
                _with109.Select()
                # P01.MsgBox(M09.Get_Language_Str('Fehler: Eintrag \'') + _with109.Value + M09.Get_Language_Str('\' in InCnt Spalte ist ungültig'), vbCritical, M09.Get_Language_Str('Falscher InCnt Eintrag'))  # v1.38 (entfallen)
                P01.MsgBox(M09.Get_Language_Str('Fehler: Eintrag \'') + str(_with109.Value) + M09.Get_Language_Str('\' in InCnt Spalte ist ungültig'), vbCritical, M09.Get_Language_Str('Falscher InCnt Eintrag'))  # v1.38: str()
                # M30.EndProg()  # v1.38 (entfallen)
                return _fn_return_value  # v1.38: ProcessSheet bricht ab, es wird nicht hochgeladen
            else:
                Channel = Channel + int(_with109.Value)
                # ToDo: Unterstützung für mehrere Zeilen in einer Zelle ?
    _fn_return_value = True
    # 20.10.23 Juergen: Fix 'Fehler bei der Funktion "include"  #10763'
    if P01.Cells(r, M25.LED_Nr__Col) != '':
        # has the line a LEdNr?
        # 03.03.23 Juergen: include feature
        if M20.Check_IsSingleChannelCmd(LEDs):
            LEDCnt = max(1, M20.UsedModules(M20.Get_Parameter_from_Leds_Line(LEDs, 1)))                    # C1-9 sind 3 RGB LEDs, nicht 2  # v1.41
        else:
            LEDCnt = M30.CellLinesSum(LEDs)
        if LEDNr > MaxLEDNrInSheet(LEDs_Channel):
            LEDsInUse[LEDs_Channel] = LEDsInUse(LEDs_Channel) +  ( LEDNr - Start_LED_Channel(LEDs_Channel) - MaxLEDNrInSheet(LEDs_Channel) )  + LEDCnt - 1
            MaxLEDNrInSheet[LEDs_Channel] = LEDNr - Start_LED_Channel(LEDs_Channel) + LEDCnt - 1
    return _fn_return_value

#--------------------------------------------------------------------------------------------
def Check_And_Get_Store_Status(r, Addr, Inp_TypR, Channel_or_define):
#--------------------------------------------------------------------------------------------
    # return
    # -1 for error
    # 0 for Store Status not enabled
    # 1 for Counter with status, Default on
    # 2 for Counter with status, Default off
    # 3 for Channel S_ONOFF
    # 4 for Channel TRIGGER
    _fn_return_value = M02.SST_NONE
    _with110 = P01.Cells(r, M25.Start_V_Col)
    _fn_return_value = Get_Store_Status(r, Addr, Inp_TypR, Channel_or_define)
    _select63 = _fn_return_value
    if (_select63 == M02.SST_COUNTER_OFF):
        # user forces status store to on
        if _with110.Value == M02.AUTOSTORE_ON:
            _fn_return_value = M02.SST_COUNTER_ON
        return _fn_return_value
    elif (_select63 == M02.SST_COUNTER_ON):
        if _with110.Value == M02.AUTOSTORE_OFF or  ( _with110.Value != '' and IsNumeric(_with110.Value) ) :
            _fn_return_value = M02.SST_COUNTER_OFF
            # 01.05.20: Added from Mail: or IsNumeric(.value)
        return _fn_return_value
    elif (_select63 == M02.SST_S_ONOFF) or (_select63 == M02.SST_TRIGGER):
        if _with110.Value == M02.AUTOSTORE_OFF or  (_with110.Value != '' and IsNumeric(_with110.Value) ) :
            _fn_return_value = M02.SST_NONE
            # 01.05.20: Added from Mail: or IsNumeric(.value)
        return _fn_return_value
    # user is not allow to force status store for functions that don't support this
    if _with110.Value == M02.AUTOSTORE_ON:
        _with110.Select()
        P01.MsgBox(M09.Get_Language_Str('Fehler: Eintrag \'') + _with110.Value + M09.Get_Language_Str('\' in Startwert Spalte ist ungültig'), vbCritical, 'Statusspeicherung für diese Funktion nicht möglich')
        _fn_return_value = - 1
    return _fn_return_value
#--------------------------------------------------------------------------------------------
def Get_Store_Status(r, Addr, Inp_TypR, Channel_or_define):
#--------------------------------------------------------------------------------------------
    # return
    # -1 for error
    # 0 for Store Status not enabled
    # 1 for Counter with status, Default on
    # 2 for Counter with status, Default off
    # 3 for Channel S_ONOFF
    # 4 for Channel TRIGGER
    fn_return_value = M02.SST_NONE
    storeType = GetMacroStoreType(r)
    if storeType == M02.MST_CTR_OFF:
        fn_return_value = M02.SST_COUNTER_OFF
        return fn_return_value
    if storeType == M02.MST_CTR_ON:
        fn_return_value = M02.SST_COUNTER_ON
        return fn_return_value
    if storeType == M02.MST_PREVENT_STORE:
        # 01.05.20: From Mail
        fn_return_value = M02.SST_NONE
        return fn_return_value
    fn_return_value = GetOnOffStoreType(r, Addr, Inp_TypR, Channel_or_define)
    return fn_return_value

#--------------------------------------------------------------------------------------------
def GetMacroStoreType(r):
#--------------------------------------------------------------------------------------------
    # 17.12.21: Jürgen Split into single line and multi line implementation
    return GetMacroStoreTypeLine(P01.Cells(r, M25.Config__Col))

#--------------------------------------------------------------------------------------------
def GetMacroStoreTypeLine(Config_Entry):
#--------------------------------------------------------------------------------------------
    Org_Macro_Row = Long()

    Parts = vbObjectInitialize(objtype=String)

    p = Long()

    OutCntStr = String()

    Org_Macro = String()

    Org_Arguments = String()
    #---------------------------------------------------
    _fn_return_value = M02.MST_None
    # 01.05.20: From Mail Old: GetMacroStoreType = 0
    if Trim(Config_Entry) == '':
        return _fn_return_value
    # no macro assigned
    Parts = Split(Config_Entry, vbLf)
    if ( LBound(Parts) != UBound(Parts) ) :
        _fn_return_value = GetMultilineMacroStoreType(Parts)
        return _fn_return_value 
    Parts = Split(Config_Entry, vbCr)
    if ( LBound(Parts) != UBound(Parts) ) :
        _fn_return_value = GetMultilineMacroStoreType(Parts)
        return _fn_return_value
    Parts = Split(Config_Entry, '(')
    if Trim(Parts(0)) == '':
        return _fn_return_value
    # no macro assigned
    Org_Macro_Row = M09SM.Find_Macro_in_Lib_Macros_Sheet(Parts(0) + '(')
    if Org_Macro_Row == 0:
        return _fn_return_value
    # macro not found
    _with112 = PG.ThisWorkbook.Sheets(M02.LIBMACROS_SH)
    _fn_return_value = P01.val(_with112.Cells(Org_Macro_Row, M02.SM_Type__COL))
    # 01.05.20: From Mail Old: GetMacroStoreType = Val(.Cells(Org_Macro_Row, SM_CountrCOL))
    return _fn_return_value

#--------------------------------------------------------------------------------------------
def GetMultilineMacroStoreType(lines):
#--------------------------------------------------------------------------------------------
    _fn_return_value = None
    line = Variant()
    #---------------------------------------------------
    # find the first macro have a defined store type
    # otherwise 0 = undefined
    _fn_return_value = M02.MST_None
    for line in lines:
        s = line
        _fn_return_value = GetMacroStoreTypeLine(s)
        if _fn_return_value != M02.MST_None:
            return _fn_return_value
    return _fn_return_value


#--------------------------------------------------------------------------------------------
def GetOnOffStoreType(r, Addr, Inp_TypR, Channel_or_define):
#--------------------------------------------------------------------------------------------
    TypConst = String()
    _fn_return_value = M02.SST_NONE
    if not Inp_TypR is None:
        if Inp_TypR != '':
            # 11.10.20: Prevent error message it the Userform_Selext_Typ* is aborted with ESC
            TypConst = Get_Typ_Const(Inp_TypR)
            if Addr >= 0:
                Channel_or_define = Gen_Address_Define_Name(Addr, Inp_TypR)
    else:
        TypConst = ''
    if Channel_or_define == '':
        return _fn_return_value
    # or all functions having Adress
    if Addr >= 0 and TypConst == 'S_ONOFF,':
        _fn_return_value = M02.SST_S_ONOFF
        return _fn_return_value
    value = P01.Cells(r, M25.InCnt___Col).Value #HL
    if  P01.Cells(r, M25.LED_Nr__Col) != '' and  value !='':
        if int(value) > 1:
            _fn_return_value = M02.SST_TRIGGER
            return _fn_return_value
    return _fn_return_value

def Get_RM_Addr(VarName, r):
    _fn_return_value = None
    # 12.02.23: Hardi
    #-----------------------------------------------------------------
    # VarName: "RM 300.1"
    _fn_return_value = - 1
    # Error
    if M06SW.USE_ATTiny_CAN_GBM:
        Parts = Split(Trim(Mid(VarName, 4)), '.')  # v1.39
        Nr = 0  # v1.39: 0 = ungueltiges Format, wird unten als Fehler gemeldet
        if UBound(Parts) == 1 and len(Parts(1)) == 1 and all(c in string.hexdigits for c in Parts(0) + Parts(1)):  # v1.39: Modul.Port, beides hexadezimal, Port einstellig
            Nr = int(Parts(0) + Parts(1), 16)  # v1.39
        # Achtung die Adresse kann maximal 3FFF sein (Siehe "#define ADDR_MSK  0x3FFF  // 14 Bits are used for the Address")
        # Damit könnten bis GBM Messages 6FF verarbeitet werde.
        # Zunächst sollen aber 255 GBM Module reichen (Siehe Write_ATTINY_GBM_H_if_used)
        if Nr <= 0x3000 or Nr > 0x3FFF:  # v1.39
            Add_to_Err(P01.Cells(r, M25.DCC_or_CAN_Add_Col), Replace(M09.Get_Language_Str('Die Rückmelder Adresse #1# ist nicht ungültig'), '#1#', VarName))
            return _fn_return_value
        if int(Parts(1), 16) >= 8:  # v1.39
            M06SW.ATTINY_GBM_CHECK_ERROR = True
        _fn_return_value = Nr - 0x3000
        # Add to ATTINY_GBM_SW_Filter
        SW_Filter_Byte = '0x' + Right(UCase(Parts(0)), 2) + ', '
        if InStr(M06SW.ATTINY_GBM_SW_Filter, SW_Filter_Byte) == 0:
            M06SW.ATTINY_GBM_SW_Filter = M06SW.ATTINY_GBM_SW_Filter + SW_Filter_Byte
    else:
        Add_to_Err(P01.Cells(r, M25.DCC_or_CAN_Add_Col), M09.Get_Language_Str('Der Rückmelder Typ ist nicht definiert. Dazu muss z.B. die Zeile \'#define USE_ATTiny_CAN_GBM\' in die Konfiguration eingetragen werden'))
    return _fn_return_value

    Add_to_Err(P01.Cells(r, M25.DCC_or_CAN_Add_Col), Replace(M09.Get_Language_Str('Die Rückmelder Adresse #1# ist nicht ungültig'), '#1#', VarName))
    return _fn_return_value

def Write_ATTINY_GBM_H_if_used(fp):
    # 13.02.23: Hardi
    #----------------------------------------------------
    if not M06SW.USE_ATTiny_CAN_GBM:
        return
    if M06SW.ATTINY_GBM_CHECK_ERROR:
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '#define ATTINY_GBM_CHECK_ERROR         // Check the error flags of the Arduino CAN GBM also', '\n')
    if M06SW.ATTINY_GBM_SW_Filter != '':
        # Wenn maximal 4 GBM Module verwendet werden, dann kann man den CAN Filter ganz exakt setzen
        # da der MCP2515 4 Filter für den Message Buffer 1 hat
        # Der Message Buffer 0 wird zum empfangen der 29 Bit Märklin messages genutzt.
        if UBound(Split(M06SW.ATTINY_GBM_SW_Filter, ',')) <= 4:
            VBFiles.writeText(fp, '', '\n')
            VBFiles.writeText(fp, '#define Is_in_ATTINY_GBM_SW_Filter(x) 1 // Dummy macro because the SW filter is not used', '\n')
            VBFiles.writeText(fp, '', '\n')
            Nr = 1
            for ByteStr in Split(M06SW.ATTINY_GBM_SW_Filter, ','):
                ByteStr = Trim(ByteStr)
                if ByteStr != '':
                    VBFiles.writeText(fp, '#define ATTINY_GBM_FILTER' + str(Nr) + Replace(ByteStr, '0x', ' 0x3'), '\n')  # v1.39
                Nr = Nr + 1
        else:
            # Wenn mehr als 4 GBM Module verwendet werden, dann kann man den Filter nicht mehr exakt
            # setzen. Darum wird ein zusätzlicher SW Filter eingebaut. Das erhöht zwar die CPU last,
            # läst sich aber nicht verhindern.
            # Zunächst nehmen wir an, das nur 255 GBM Module = 2040 Belegtmelder vorhanden sind
            # => MsgId 300 - 3FF
            # Dann muss der SW Filter nur das letzte Byte der MsgID prüfen.
            VBFiles.writeText(fp, '', '\n')
            VBFiles.writeText(fp, '// Set message filter to pass all 0x03xx messages', '\n')
            VBFiles.writeText(fp, '#define ATTINY_GBM_MASK_BUFF1     0x1300  // Bits to check', '\n')
            VBFiles.writeText(fp, '#define ATTINY_GBM_FILTER_BUFF1   0x0300', '\n')
            VBFiles.writeText(fp, '', '\n')
            VBFiles.writeText(fp, '#define ATTINY_GBM_SW_FILTER              // Using an additional software CAN filter', '\n')
            VBFiles.writeText(fp, '', '\n')
            VBFiles.writeText(fp, 'const PROGMEM uint8_t ATTINY_GBM_SW_Filter[] =', '\n')
            VBFiles.writeText(fp, '       {', '\n')
            VBFiles.writeText(fp, '       ' + M06SW.ATTINY_GBM_SW_Filter, '\n')
            VBFiles.writeText(fp, '       };', '\n')
            VBFiles.writeText(fp, '', '\n')
            VBFiles.writeText(fp, '//------------------------------------------------', '\n')
            VBFiles.writeText(fp, 'uint8_t Is_in_ATTINY_GBM_SW_Filter(uint32_t MsgId)', '\n')
            VBFiles.writeText(fp, '//------------------------------------------------', '\n')
            VBFiles.writeText(fp, '{', '\n')
            VBFiles.writeText(fp, '  uint8_t MsgID_Byte = MsgId & 0xFF; // Check only the lower byte. The upper byte is always 0x03)', '\n')
            #Print #fp, "  Serial.print(MsgId,HEX); Serial.print("" SW_Filter:""); Serial.print(sizeof(ATTINY_GBM_SW_Filter));Serial.print(""  "");"
            VBFiles.writeText(fp, '  for (const uint8_t *p = (const uint8_t*)ATTINY_GBM_SW_Filter, *e = p + sizeof(ATTINY_GBM_SW_Filter); p < e; )', '\n')
            VBFiles.writeText(fp, '      {', '\n')
            VBFiles.writeText(fp, '      uint8_t b = pgm_read_byte_near(p);', '\n')
            #Print #fp, "      Serial.print(b,HEX); Serial.print("" "");"
            VBFiles.writeText(fp, '      if (MsgID_Byte == b) return 1;', '\n')
            VBFiles.writeText(fp, '      p++;', '\n')
            VBFiles.writeText(fp, '      }', '\n')
            #Print #fp, "  Serial.println("""");"
            VBFiles.writeText(fp, '  return 0;', '\n')
            VBFiles.writeText(fp, '}', '\n')
            VBFiles.writeText(fp, '', '\n')



#--------------------------------------------------------------------------------------------
def Create_HeaderFile(CreateFilesOnly = False, *, HeaderOnly=False, DynamicConfig=False, DynFirmwareKey=""):  # v1.14 #20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files
#--------------------------------------------------------------------------------------------
    global Ident_LED_Skip  # v1.53
    _fn_return_value = False
    Ctrl_Pressed = False
    SimulatorOnly = False
    r = Long()
    
    LED_Offset = vbObjectInitialize((M02.LED_CHANNELS - 1,), Long)
    
    if PG.global_controller.ARDUINOTest:
        answer = P01.MsgBox('Erzeugen der Headerdatei wird gestartet', vbQuestion + vbYesNo, 'ARDUINOTest') == vbYes  # v1.05: Web-Dialog
        if answer == False:
            P01.set_statusmessage("Headerfileerstellung abgebrochen - Die Headerdatei wurde nicht geschrieben")
            return False # no continuation          

    LEDsInUse = vbObjectInitialize((M02.LED_CHANNELS - 1,), Long)
    # 20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files
    #-----------------------------
    # Is called if the "Z. Arduino schicken" button is pressed
    P01.set_statusmessage(M09.Get_Language_Str("Analyse der Programmzeilen"))
    _fn_return_value = False
     # 20.12.21: Jürgen
    M30.Check_Version()
    # Alle Blaetter neu rechnen: Die Zeile 1 der eingebundenen Blaetter (LED-Zahlen je Kanal) muss aktuell sein. Gespeicherte oder frueher
    # geladene Blaetter koennen veraltete Werte haben; Update_Start_LedNr unten rechnet nur das aktive Blatt.
    ActSh = P01.ActiveSheet  # v1.02
    M20.Update_All_Start_LedNr()  # v1.02
    ActSh.Select()  # v1.02
    M25.Make_sure_that_Col_Variables_match()  # v1.02
    # 21.11.21: Juergen
    M20.Update_Start_LedNr()
    # 11.10.20: To prevent problems if the calculation was not called before for some reasons
    M30.Clear_Platform_Parameter_Cache()  # 14.10.2021: Juergen force reload of Platofmr Paramters every time a new header is created
    
    ##HLI needs to be added as Python code
    #if Not Get_Current_Platform_Bool("Supports" & Page_ID) Then                               ' 18.05.23: check if Protocol is supported
    #    MsgBox Replace(Get_Language_Str("Das Protokoll #1# wird auf dieser Plattform nicht unterstützt."), "#1#", Page_ID), vbOK, Get_Language_Str("Steuerung über ") & Page_ID
    #    Exit Function
    #  End If    
    
    
    #removed by HaLi 9.12.2021
    #Ctrl_Pressed = GetAsyncKeyState(VK_CONTROL) != 0
    #if Ctrl_Pressed:
    #    UserForm_Header_Created.DontShowAgain = False
    M25.Make_sure_that_Col_Variables_match()
    #P01.set_statusmessage(M09.Get_Language_Str("Headerfile wird erstellt. Init Headerfile Generation"))
    
    #if not Init_HeaderFile_Generation():
    #    return _fn_return_value
    
    # 04.03.22 Juergen: If shift key is pressed to configuration is sent to the simulator only, also if Autostart Option 3  = simulatorOnly
    shift_pressed = bool(P01.GetAsyncKeyState(P01.VK_SHIFT))  # v1.07
    Debug.Print("Shift_pressed: %s",shift_pressed)
    
    # 17.03.22 Juergen: shift key is reverses simualtor option
    #SimulatorOnly = Get_Num_Config_Var_Range("SimAutostart", 0, 3, 0) = 3 and GetAsyncKeyState(VK_SHIFT) = 0
    SimulatorOnly = M39.Get_Sim_Mode() == 3 and not shift_pressed  # v1.07 wie VBA: Umschalttaste kehrt die Option um  # v1.08
        
    if not SimulatorOnly:
        SimulatorOnly = M39.Get_Sim_Mode() != 3 and shift_pressed  # v1.08
       
    if SimulatorOnly and not (CreateFilesOnly or HeaderOnly):                                                  # 08.12.25: Juergen remove platform check  # v1.03
        Debug.Print(" go to UploadToSimulator")
        _fn_return_value = M39.UploadToSimulator(True)
        return _fn_return_value
    # if not Init_HeaderFile_Generation():  # v1.53 (entfallen)
    #     return _fn_return_value  # v1.53 (entfallen)
    # if not ProcessSheet(P01.ActiveSheet.Name, True, 0, LED_Offset, LEDsInUse):  # v1.53 (entfallen)
    #     return _fn_return_value  # v1.53 (entfallen)
    for Ident_LED_Skip in (False, True):  # v1.53: zweiter Durchlauf nur, wenn Mainboard_LED den Pin der RGB-LED benutzt
        LED_Offset = vbObjectInitialize((M02.LED_CHANNELS - 1,), Long)  # v1.53
        LEDsInUse = vbObjectInitialize((M02.LED_CHANNELS - 1,), Long)  # v1.53
        if not Init_HeaderFile_Generation():  # v1.53
            return _fn_return_value  # v1.53
        if not ProcessSheet(P01.ActiveSheet.Name, True, 0, LED_Offset, LEDsInUse):  # v1.53
            return _fn_return_value  # v1.53
        if not Ident_Pin_Conflict():  # v1.53
            break  # v1.53
    if M06SW.Check_Detected_Variables() == False:
        return _fn_return_value
    if not M06SW.Check_Mainboard_LED_Pins(Mainboard_LED_Pins):  # v1.44
        return _fn_return_value  # v1.44
    if M37.CheckArduinoHomeDir() == False:
        return _fn_return_value
    _fn_return_value = Write_Header_File_and_Upload_to_Arduino(CreateFilesOnly, LEDsInUse=LEDs_per_Channel, HeaderOnly=HeaderOnly, DynamicConfig=DynamicConfig, DynFirmwareKey=DynFirmwareKey)  # v1.15
    # 20.12.21: Jürgen return result of called function
    return _fn_return_value

def CheckIncludeSheet(SheetName, row):
    _fn_return_value = None
    item = Variant()
    # 10.03.23 Juergen - include feature
    _fn_return_value = M30.WorksheetExists(SheetName)
    if not _fn_return_value:
        # P01.MsgBox(M09.Get_Language_Str('Es wurde versucht, ein Blatt einzubinden, welches nicht existiert. Der Blattname lautet: \'') + P01.ActiveSheet.Name + ' -> ' + SheetName + '\'' + M09.Get_Language_Str('\' in Zeile ') + row, vbCritical, M09.Get_Language_Str('Fehler beim Einbinden eines Blattes'))  # v1.49 (entfallen)
        P01.MsgBox(M09.Get_Language_Str('Es wurde versucht, ein Blatt einzubinden, welches nicht existiert. Der Blattname lautet: \'') + P01.ActiveSheet.Name + ' -> ' + SheetName + '\'' + M09.Get_Language_Str('\' in Zeile ') + str(row), vbCritical, M09.Get_Language_Str('Fehler beim Einbinden eines Blattes'))  # v1.49
        return _fn_return_value
    for item in IncludeStack:
        if UCase(item) == UCase(SheetName):
            # P01.MsgBox(M09.Get_Language_Str('Beim Einbinden eines Blattes wurde ein Zirkelbezug festgestellt. Der Blattname lautet: \'') + P01.ActiveSheet.Name + ' -> ' + SheetName + '\'' + M09.Get_Language_Str('\' in Zeile ') + row, vbCritical, M09.Get_Language_Str('Fehler beim Einbinden eines Blattes'))  # v1.49 (entfallen)
            P01.MsgBox(M09.Get_Language_Str('Beim Einbinden eines Blattes wurde ein Zirkelbezug festgestellt. Der Blattname lautet: \'') + P01.ActiveSheet.Name + ' -> ' + SheetName + '\'' + M09.Get_Language_Str('\' in Zeile ') + str(row), vbCritical, M09.Get_Language_Str('Fehler beim Einbinden eines Blattes'))  # v1.49
            _fn_return_value = False
            return _fn_return_value
    if M25.Page_ID != P01.ThisWorkbook.Worksheets(SheetName).Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL).Value:
        # P01.MsgBox(M09.Get_Language_Str('Das Einbinden eines Blattes mit einem unterschiedlichen Steuerungstyps ist nicht möglich: Der Blattname lautet: \'') + P01.ActiveSheet.Name + ' -> ' + SheetName + '\'' + M09.Get_Language_Str('\' in Zeile ') + Row + ' ' + P01.ThisWorkbook.Worksheets(SheetName).Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL).Value, vbCritical, M09.Get_Language_Str('Fehler beim Einbinden eines Blattes'))  # v1.49 (entfallen)
        P01.MsgBox(M09.Get_Language_Str('Das Einbinden eines Blattes mit einem unterschiedlichen Steuerungstyps ist nicht möglich: Der Blattname lautet: \'') + P01.ActiveSheet.Name + ' -> ' + SheetName + '\'' + M09.Get_Language_Str('\' in Zeile ') + str(row) + ' ' + P01.ThisWorkbook.Worksheets(SheetName).Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL).Value, vbCritical, M09.Get_Language_Str('Fehler beim Einbinden eines Blattes'))  # v1.49
        _fn_return_value = False
        return _fn_return_value
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: LEDsInUse - ByRef 
def ProcessSheet(SheetName, firstSheet, addressOffset, LEDsOffset, LEDsInUse):
    global Previous_LEDChannel  # v1.01
    _fn_return_value = None
    r = Long()
    sx = Boolean()
    MaxLEDNrInSheet = vbObjectInitialize((M02.LED_CHANNELS - 1,), Integer)
    _fn_return_value = False
    # 20.10.23: Juergen fix #10763
    
    Previous_LEDChannel = 0 # ' 13.02.2025 Juergen  fix ToDo's #27  # v1.01
    for idx in vbForRange(0, M02.LED_CHANNELS - 1):
        MaxLEDNrInSheet[idx] = - 1
    if not M30.WorksheetExists(SheetName):
        return _fn_return_value
    PG.ThisWorkbook.Worksheets(SheetName).Activate()
    M25.Make_sure_that_Col_Variables_match()
    if M38.Init_HeaderFile_Generation_Extension(firstSheet) == False:
        return _fn_return_value
    # 31.01.22: Juergen     
    if M06SW.Init_HeaderFile_Generation_SW(firstSheet) == False:
        return _fn_return_value
    if M06LED.Init_HeaderFile_Generation_LED2Var(firstSheet) == False:
        return _fn_return_value
    # 08.10.20:
    if M06Sound.Init_HeaderFile_Generation_Sound(firstSheet) == False:
        return _fn_return_value
    # 08.10.21: Juergen
       
    if firstSheet:                                                                                    # v1.17: ESP32: Status LEDs (WS2811) = erste Bytes auf LED Kanal 7
        Add_Status_LED_Macro()  # v1.17
    sx = M25.Page_ID == 'Selectrix'
    for r in vbForRange(M02.FirstDat_Row, M30.LastUsedRow()): #*HL
        if not ProcessLine(r, sx, addressOffset, LEDsOffset, LEDsInUse, MaxLEDNrInSheet):
            return _fn_return_value
    _fn_return_value = True
    return _fn_return_value
    
def IsIncludeMacro(Cmd):
    _fn_return_value = None
    SheetName = String()

    addressOffset = Long()
    SheetName=""
    addressOffset = 0
    _fn_return_value, SheetName, addressOffset = GetIncludeArgs(Cmd,SheetName, addressOffset)
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: SheetName - ByRef 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: addressOffset - ByRef 
def GetIncludeArgs(Cmd, SheetName, addressOffset):

    _fn_return_value = None
    if Left(Cmd, 8) == 'include(':
        args = Split(Mid(Cmd, 9, Len(Cmd) - 9), ',')
        #todo error handling
        if UBound(args) - LBound(args) == 1:
            if Len(args(0)) > 0 and IsNumeric(args(1)):
                SheetName = args(0)
                addressOffset = P01.val(args(1))
                _fn_return_value = True
                return _fn_return_value, SheetName, addressOffset
    _fn_return_value = False
    return _fn_return_value, SheetName, addressOffset

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: LEDsInUse - ByRef 
def ProcessLine(r, sx, addressOffset, LEDsOffset, LEDsInUse, MaxLEDNrInSheet):
    global includeCount, AddrComment, IsRM
    
    oldOffset = {}
    newOffset = {}
    SheetName = ""
    Offset = 0
    _fn_return_value = False        
    if not P01.Rows(r).EntireRow.Hidden and P01.Cells(r, M02.Enable_Col) != '':
        P01.set_statusmessage(M09.Get_Language_Str("Programmzeilen werden verarbeitet. 2nd round - Macrozeile: "+str(r)), monitor_message=True)
        
        Cmd = Trim(P01.Cells(r, M25.Config__Col))
        if IsIncludeMacro(Cmd):
            res, SheetName, Offset=GetIncludeArgs(Cmd, SheetName, Offset)
            for idx in vbForRange(0, M02.LED_CHANNELS - 1):
                oldOffset[idx] = LEDsOffset(idx)
                newOffset[idx] = LEDsOffset(idx) + LEDsInUse(idx)
            _fn_return_value = CheckIncludeSheet(SheetName, r)
            if _fn_return_value:
                currentSheet = P01.ActiveSheet.Name
                IncludeStack.Add(( SheetName ))
                P01.Application.ScreenUpdating = False
                _fn_return_value = ProcessSheet(SheetName, False, addressOffset + Offset, newOffset, LEDsInUse)
                includeCount = includeCount + 1
                PG.ThisWorkbook.Worksheets(currentSheet).Activate()
                P01.Application.ScreenUpdating = True
                IncludeStack.Remove(( IncludeStack.Count() ))
            return _fn_return_value
        Addr = - 1
        IsRM = False
        # 12.02.23: Hardi        
        if M25.Address_starts_with_a_Number(r):
            if sx: 
                # *** Selectrix ***
                Bit_P = P01.Cells(r, M25.SX_Bitposi_Col)
                if P01.val(P01.Cells(r, M25.InCnt___Col)) > 0:  # v1.21: Zeilen ohne Eingang (InCnt 0) werden nicht geprueft
                    # Channel 1 bis 99 und Bitposition 1 bis 8; alles andere ist ein Fehler (das Header file wird nicht erzeugt)
                    SX_Ch = M25.Get_First_Number_of_Range(r, M25.SX_Channel_Col)  # v1.21
                    Bit_Txt = Trim(str(Bit_P))  # v1.21
                    if not (IsNumeric(SX_Ch) and SX_Ch == int(SX_Ch) and 1 <= SX_Ch <= 99):  # v1.21
                        Add_to_Err(P01.Cells(r, M25.SX_Channel_Col), M09.Get_Language_Str('Der Selectrix Channel in Zeile ') + str(r) + M09.Get_Language_Str(' ist ungültig. Erlaubt sind die Channel 1 bis 99.'))  # v1.21
                    elif not (Bit_Txt.isdigit() and 1 <= int(Bit_Txt) <= 8):  # v1.21
                        Add_to_Err(P01.Cells(r, M25.SX_Bitposi_Col), M09.Get_Language_Str('Die Bitposition in Zeile ') + str(r) + M09.Get_Language_Str(' ist ungültig oder fehlt. Erlaubt sind die Bitpositionen 1 bis 8.'))  # v1.21
                    else:
                        SX_Ch = int(SX_Ch)  # v1.21
                        Addr = SX_Ch * 8 + int(Bit_Txt) - 1
                        Addr = Addr + addressOffset
                        AddrComment = 'SX ' + M30.AddSpaceToLenLeft(SX_Ch, 2) + ',' + str(Bit_P) + ': '
            else:
                # *** DCC, LNet or CAN ***
                if M25.Page_ID == 'DCC':
                    MaxAddr = 10240
                    # Attention some stations only support adresses up to 9999 => Don't generate a warning. The central station will generate an error
                elif M25.Page_ID == 'LNet':
                    # 24.04.23: Juergen
                    MaxAddr = 2048
                else:
                    # MaxAddr = 65535  # v1.49 (entfallen)
                    MaxAddr = 16383  # v1.49
                    # 2048? MS2 only 320 ?
                Addr = M25.Get_First_Number_of_Range(r, M25.DCC_or_CAN_Add_Col)
                if Addr == '' or P01.val(P01.Cells(r, M25.InCnt___Col)) <= 0:
                    if Addr != '':
                        Add_to_Err(P01.Cells(r, M25.DCC_or_CAN_Add_Col), M09.Get_Language_Str('Die Ausgewählte Funktion in Zeile ') + str(r) + M09.Get_Language_Str(' ist immer aktiv und kann nicht über DCC, LNet oder CAN geschaltet werden.'))
                    Addr = - 1
                    # No address given of InCnt <= 0 or empty
                elif Addr >= 1 and Addr + addressOffset <= MaxAddr:                                    # v1.21: Adresse 0 ist nicht erlaubt
                    # Valid adress range
                    Addr = Addr + addressOffset
                else:
                    Add_to_Err(P01.Cells(r, M25.DCC_or_CAN_Add_Col), M09.Get_Language_Str('Die Adresse \'') + Replace(P01.Cells(r, M25.DCC_or_CAN_Add_Col), vbLf, ' ') + M09.Get_Language_Str('\' in Zeile ') + str(r) + M09.Get_Language_Str(' ist ungültig.'))
        else:
            # Address or selectrix channel entry doesn't start with a number
            # 03.04.20:
            VarName = M25.Get_Address_String(r)
            if VarName != '':
                if Left(VarName, Len('RM ')) == 'RM ':
                    # Rückmelder Adresse
                    # 12.02.23:
                    Addr = Get_RM_Addr(VarName, r)
                    IsRM = True
                else:                
                    if not M06SW.Valid_Var_Name(VarName, r):
                        return _fn_return_value
                    Addr = VarName
        if not Create_Header_Entry(r, Addr, IsRM, LEDsOffset, LEDsInUse, MaxLEDNrInSheet):
            _fn_return_value = False
            return _fn_return_value
    _fn_return_value = True
    return _fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: Txt - ByRef 
def DelTailingEmptyLines(Txt):
    #----------------------------------------------------
    while Right(Txt, 4) == vbCrLf + vbCrLf:
        # 21.12.22 replace vbcr with vbcrlf
        Txt = Left(Txt, Len(Txt) - 3)    
    while Right(Txt, 2) == vbCr + vbCr:
        Txt = Left(Txt, Len(Txt) - 1)
    return Txt

def Ext_AddrTxt_Used():
    global Ext_AddrTxt
    
    #--------------------------------------------
    # Check if DCC, SX or CAN is used
    _fn_return_value = ( Ext_AddrTxt != '' )
    return _fn_return_value

def Store_ValuesTxt_Used():
    global Store_ValuesTxt
    
    #--------------------------------------------
    _fn_return_value = ( Store_ValuesTxt != '' )
    return _fn_return_value

def _Prepare_Target(CreateFilesOnly, HeaderOnly):  # v1.42
    """Zielgeraet pruefen und Build-Optionen einstellen; False: nicht weitermachen"""
    if PG.global_controller.ARDUINOTest:
        answer = P01.MsgBox('Schreiben der Headerdatei wird gestartet', vbQuestion + vbYesNo, 'ARDUINOTest') == vbYes  # v1.05: Web-Dialog
        if answer == False:
            P01.set_statusmessage("Headerfileerstellung abgebrochen - Die Headerdatei wurde nicht geschrieben")
            return False # no continuation      
    if M08.Block_ESP32S3_USB():  # v1.28: ESP32-S3 am USB-Stecker: gesperrt (Meldung kommt von M08), der Anwender muss den UART-Stecker waehlen
        return False  # v1.28
    if not CreateFilesOnly and not HeaderOnly and not M08.Check_Device_Type_For_Sheet():  # v1.31: Typ des Blattes passt nicht zum Geraet am Anschluss: nichts uebertragen (Meldung kommt von M08)
        return False  # v1.31
    # M08.Adapt_ESP32_Chip_To_Port()  # v1.28  # v1.34 (entfallen)
    M08.Adapt_ESP32_Chip_To_Port(AskFirmware=not CreateFilesOnly and not HeaderOnly)  # v1.28  # v1.34: ESP32 oder ESP32-S3 (beides LichtMaschine Pro) nach der USB-ID des Anschlusses; davon haengen Pins, Build und Schnittstelle ab
    return True

def _Count_LEDs(MaxLed):  # v1.42
    """Anzahl der LEDs aller Kanaele; None nach der Meldung der gesammelten Fehler"""
    global ErrorText
    NumLeds = Long()
    for Nr in vbForRange(0, M02.LED_CHANNELS - 1):
        NumLeds = NumLeds + P01.val(P01.Cells(M02.SH_VARS_ROW, M20.Get_LED_Nr_Column(Nr)))
        # 26.04.20: Old: NumLeds = Cells(SH_VARS_ROW, LED_Nr__Col)
    if NumLeds < MINLEDs:
        # To be able to test at least 20 LEDs with the color test program
        # 26.10.20:        
        NumLeds = MINLEDs
    NumLeds = NumLeds + Status_LED_Extra                                                              # v1.17: LED fuer die Status LEDs auf LED Kanal 7 (ESP32)
    if NumLeds > MaxLed:
        ErrorText = ErrorText + M09.Get_Language_Str('Maximale LED Anzahl überschritten: ') + str(NumLeds) + vbCr + M09.Get_Language_Str('Es sind maximal #1# RGB LEDs möglich') + vbCr
        # Don't check before to be able to temprory add more than 256 LES
        ErrorText = Replace(ErrorText, "#1#", str(MaxLed))
        # 03.04.21 Juergen replace with actual number
    if ErrorText != '':
        P01.MsgBox(ErrorText + vbCr + vbCr + M09.Get_Language_Str('Ein neues Header file wurde nicht generiert!'), vbCritical, M09.Get_Language_Str('Es sind Fehler aufgetreten'))
        return None
    return NumLeds

def _Check_House_Times():  # v1.42
    """Haus-Zeiten pruefen, bevor die Datei entsteht (Issue 381)"""
    House_Min_T = M28.Get_String_Config_Var('MinTime_House')  # v1.38: vor dem Öffnen prüfen, die vorhandene Datei bleibt erhalten
    House_Max_T = M28.Get_String_Config_Var('MaxTime_House')  # v1.38
    _min_t = P01.val(House_Min_T) if House_Min_T != '' else 50  # v1.38: 50/150 sind die Werte der Library
    _max_t = P01.val(House_Max_T) if House_Max_T != '' else 150  # v1.38
    if _min_t > _max_t or _max_t == 0:  # v1.38
        P01.MsgBox(M09.Get_Language_Str('Fehler in den Programm Einstellungen (Programm Generator):' + vbCr + 'Die \'Minimale Zeit bis zur nächsten Änderung\' muss kleiner ' + 'oder gleich groß wie die Maximale Zeit sein.' + vbCr + 'Achtung: Wenn nichts eingegeben ist werden die Standard Werte vom 50/150 verwendet. ' + 'Dadurch kann es ebenfalls zu einem Konflikt kommen.'), vbCritical, M09.Get_Language_Str('Falsche Zeiten für die House() Funktion'))  # v1.09
        return False  # v1.38: nicht hochladen
    return True

def _Get_Header_FileName():  # v1.42
    """Pfad der LEDs_AutoProg.h"""
    Name =  M02.Ino_Dir_LED + M02.Include_FileName # 26.12.24: Jürgen set the unchanged name - used in messagebox if detection of local onedrive path fails
    try:
        Name = M08.GetWorkbookPath() + '/' + M02.Ino_Dir_LED + M02.Include_FileName
    except:
        pass
    Debug.Print("Write_Header - Filename:"+Name)
    return Name

def _Prepare_Header_Texts():  # v1.42
    """Die in ProcessSheet gesammelten Texte fuer das Schreiben aufbereiten"""
    global Ext_AddrTxt, Store_ValuesTxt, InChTxt, Channel
    Ext_AddrTxt=DelTailingEmptyLines(Ext_AddrTxt)
    Store_ValuesTxt=DelTailingEmptyLines(Store_ValuesTxt)
    # 01.05.20: Jürgen
    InChTxt=DelTailingEmptyLines(InChTxt)
    InChTxt, Channel = M06SW.Create_Loc_InCh_Defines(InChTxt, Channel, LocInChNr)
    p = InStrRev(M08.GetWorkbookPath(), '/')
    if p == 0:
        p = InStrRev(M08.GetWorkbookPath(), '/')
    if p > 0:
        ShortPath = Mid(M08.GetWorkbookPath(), p + 1, 255) + ' '
    #ShortPath = "Ver_"+ M02.Lib_Version_Nr+" "

def _Write_File_Head(fp, DynMode):  # v1.42
    """Kommentarkopf, Include-Schutz und Bibliotheken"""
    VBFiles.writeText(fp, '// This file contains the ' + M25.Page_ID + ' and LED definitions.', '\n')
    VBFiles.writeText(fp, '//', '\n')
    VBFiles.writeText(fp, '// It was automatically generated by the program ' + PG.ThisWorkbook.Name + ' ' + M02.Prog_Version + '      by Hardi', '\n')
    VBFiles.writeText(fp, '// File creation: ' + P01.Date_str() + ' ' + P01.Time_str(), '\n')
    VBFiles.writeText(fp, '// (Attention: The display in the Arduino IDE is not updated if Options/External Editor is disabled)', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '#ifndef __LEDS_AUTOPROG_H__', '\n')
    VBFiles.writeText(fp, '#define __LEDS_AUTOPROG_H__', '\n')
    VBFiles.writeText(fp, '', '\n')
    if DynMode:  # v1.07
        VBFiles.writeText(fp, '#define MLL_DYNAMIC_CONFIG            // The data tables are not part of the firmware. They are loaded from the file system (see MLLDynConfig.h)', '\n')  # v1.07
        VBFiles.writeText(fp, '#define MLL_FIRMWARE_SIG "' + DC.SIG_PLACEHOLDER + '"', '\n')  # v1.07
        VBFiles.writeText(fp, '#define MLL_FW_VERSION "' + WebMLL_Version() + '"', '\n')  # v1.19: webMLL-Version, mit der die Firmware gebaut wird (~MLLINFO): webMLL-Version, mit der die Firmware gebaut wird (~MLLINFO)
        # MLL_IDENTIFY: Enable MLLIdentify feature for ESP32/Pico with dynamic config (blink mainboard LEDs during COM port search)  # v1.17  # v1.27 (jetzt Write_Identify_Defines, auch ohne Konfigurationsdatei)
        Write_Identify_Defines(fp, DynMode)  # v1.27
        VBFiles.writeText(fp, '', '\n')  # v1.07
    else:  # v1.27: Konfiguration in der Firmware (kein schnelles Update): ESP32/Pico bekommen MLL_IDENTIFY und was die Firmware dazu braucht
        Write_Identify_Defines(fp, DynMode)  # v1.27
    VBFiles.writeText(fp, '#ifndef CONFIG_ONLY', '\n')
    # 04.03.22 Juergen: add Simulator feature
    VBFiles.writeText(fp, '#ifndef ARDUINO_RASPBERRY_PI_PICO', '\n')
    VBFiles.writeText(fp, "#ifndef FASTLED_ESP32_I2S", '\n')
    VBFiles.writeText(fp, '#define FASTLED_INTERNAL       // Disable version number message in FastLED library (looks like an error)', '\n')
    VBFiles.writeText(fp, "#endif", '\n')
    # 11.01.20: Added Block
    VBFiles.writeText(fp, '#include <FastLED.h>           // The FastLED library must be installed in addition if you got the error message "..fatal error: FastLED.h: No such file or directory"', '\n')
    VBFiles.writeText(fp, '                               // Arduino IDE: Sketch / Include library / Manage libraries                    Deutsche IDE: Sketch / Bibliothek einbinden / Bibliothek verwalten', '\n')
    VBFiles.writeText(fp, '                               //              Type "FastLED" in the "Filter your search..." field                          "FastLED" in das "Grenzen Sie ihre Suche ein" Feld eingeben', '\n')
    VBFiles.writeText(fp, '                               //              Select the entry and click "Install"                                         Gefundenen Eintrag auswaehlen und "Install" anklicken', '\n')
    VBFiles.writeText(fp, '#else', '\n')
    VBFiles.writeText(fp, '#include <PicoFastLED.h>       // Juergens minimum version or FastLED for Raspberry Pico', '\n')
    VBFiles.writeText(fp, '#endif', '\n')
    VBFiles.writeText(fp, '#endif // CONFIG_ONLY', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '#include <MobaLedLib.h>', '\n')
    VBFiles.writeText(fp, '', '\n')

def _Write_LED_Defines(fp, Name, NumLeds, DynMode):  # v1.42
    """Startmeldung, Protokollart, LED-Anzahl und Kanaele"""
    # 30.03.25 Juergen/Harold: add board type to version information
    import datetime as _dt  # v1.16
    Start_Typ = 'ESP32S3' if M02.Is_ESP32S3(str(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value or '')) else M02a.Get_BoardTyp()  # v1.29: ESP32-S3 meldet sich als ESP32S3
    # Start_Msg = 'LEDs_AutoProg Ver 3: ' + M02a.Get_BoardTyp() + " " + M37.Get_Lib_Version("MobaLedLib") + " " + _dt.datetime.now().strftime("%d.%m.%y %H:%M")  # v1.16  # v1.29 (entfallen)
    Start_Msg = 'LEDs_AutoProg Ver 3: ' + Start_Typ + " " + M37.Get_Lib_Version("MobaLedLib") + " " + _dt.datetime.now().strftime("%d.%m.%y %H:%M")  # v1.16: TT.MM.JJ hh:mm, unabhaengig von der Sprache des Rechners  # v1.29: Start_Typ
    if not DynMode:  # v1.12: ESP32/Pico mit Konfigurationsdatei: der Text steht in der Konfigurationsdatei (siehe unten)
        VBFiles.writeText(fp, '#define START_MSG "' + Start_Msg + '"', '\n')  # v1.03
    # The version could be read out in a future version of this tool
    VBFiles.writeText(fp, '', '\n')
    if M25.Page_ID == 'Selectrix':
        VBFiles.writeText(fp, '#define TWO_BUTTONS_PER_ADDRESS 0      // One button is used (Selectrix)', '\n')
        VBFiles.writeText(fp, '#define USE_SX_INTERFACE               // enable Selectrix protocol on single CPU mainboards', '\n') # 22.09.24: Hardi: Added line again  06.12.2021 Juergen add SX for ESP
    else:
        VBFiles.writeText(fp, '#define TWO_BUTTONS_PER_ADDRESS 1      // Two buttons (Red/Green) are used (DCC/LNet/CAN)', '\n')
    VBFiles.writeText(fp, '#ifdef NUM_LEDS', '\n')
    if DynMode:  # v1.12: die LED Anzahl darf nicht im Text stehen (Firmware-Signatur)
        VBFiles.writeText(fp, '  #warning "\'NUM_LEDS\' definition in the main program is replaced by the included \'' + M30.FileNameExt(Name) + '\'"', '\n')  # v1.12
    else:  # v1.12
        VBFiles.writeText(fp, '  #warning "\'NUM_LEDS\' definition in the main program is replaced by the included \'' + M30.FileNameExt(Name) + '\' with ' + str(NumLeds) + '"', '\n')
    VBFiles.writeText(fp, '  #undef NUM_LEDS', '\n')
    VBFiles.writeText(fp, '#endif', '\n')
    VBFiles.writeText(fp, '', '\n')
    if DynMode:  # v1.12: LED Anzahl, LEDs je Kanal, Pins und Starttext gehen in die Konfigurationsdatei (Abschnitt Parameter), nicht in die Firmware
        VBFiles.writeText(fp, DC.MARK_BEGIN, '\n')  # v1.12
        VBFiles.writeText(fp, '#define MLL_P_START_MSG "' + Start_Msg + '"', '\n')  # v1.12
        VBFiles.writeText(fp, '#define MLL_P_LEDS_PER_CHANNEL ",' + str(LEDs_per_ChannelList) + '"', '\n')  # v1.12
        VBFiles.writeText(fp, '#define MLL_P_CHANNEL_LEDS ' + ','.join(str(int(LEDs_per_Channel(Nr))) for Nr in range(M02.LED_CHANNELS)), '\n')  # v1.12
        Controllers = M06SW.Get_LED_Controller_List()  # v1.12: je FastLED-Controller Pin, erste LED, LED-Anzahl (SETUP_FASTLED, mllControllerConfig)
        VBFiles.writeText(fp, '#define MLL_P_CONTROLLER_COUNT ' + str(len(Controllers)), '\n')  # v1.12
        VBFiles.writeText(fp, '#define MLL_P_CONTROLLER_CONFIG ' + ', '.join(str(Pin) + ',' + str(Ch) + ',' + str(Off) + ',' + str(Cnt) for Ch, Pin, Off, Cnt in Controllers) + '   // Pin,LEDChannel,LEDOffset,LEDCount per controller', '\n')  # v1.17
        if M02a.Get_BoardTyp() == M02.HT_PICO:  # v1.24: Pins der Mainboard LEDs (Tabelle MLL_MB_TAB in der Konfigurationsdatei, headless_dyn_config.py)
            for Nr, Pin in ((1, 13), (2, 12), (3, 11)):  # v1.24: wie LED1_PIN..LED3_PIN in LEDs_AutoProg.ino (Pico)
                VBFiles.writeText(fp, '#define MLL_P_MB_PIN' + str(Nr) + ' ' + str(Pin), '\n')  # v1.24
        VBFiles.writeText(fp, '#ifdef CONFIG_ONLY', '\n')  # v1.12
        VBFiles.writeText(fp, '#define NUM_LEDS ' + str(NumLeds) + '                      // Number of LEDs: only used to check the LED numbers when the configuration is compiled', '\n')  # v1.12
        VBFiles.writeText(fp, '#endif', '\n')  # v1.12
        VBFiles.writeText(fp, DC.MARK_END, '\n')  # v1.12
        VBFiles.writeText(fp, '#ifndef CONFIG_ONLY', '\n')  # v1.12
        VBFiles.writeText(fp, '#define NUM_LEDS mllNumLeds                // Number of LEDs: read from the configuration file (variable in MLLDynConfig.h)', '\n')  # v1.12
        VBFiles.writeText(fp, '#define LEDS_PER_CHANNEL MllLedsPerChannel()', '\n')  # v1.12
        VBFiles.writeText(fp, '#define START_MSG MllStartMsg()', '\n')  # v1.12
        VBFiles.writeText(fp, '#endif', '\n')  # v1.12
    else:  # v1.12
        VBFiles.writeText(fp, '#define NUM_LEDS ' + M30.AddSpaceToLen(str(NumLeds), 22) + '// Number of LEDs (Maximal 256 RGB LEDs could be used)', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '#define LEDS_PER_CHANNEL ",' + str(LEDs_per_ChannelList) + '"', '\n')
    # 13.03.21 Juergen - for new Farbtest initialisation
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '#define USE_PROTOCOL_' + UCase(M25.Page_ID), '\n')
    # 25.04.23 Juergen - defined for currently active protocol
    Write_ATTINY_GBM_H_if_used(fp)
    # 13.02.23: Hardi
    if M06SW.Alias_Names_List != '':
        VBFiles.writeText(fp, M06SW.Alias_Names_List, '\n')

def _Write_House_Times(fp):  # v1.42
    """HOUSE_MIN_T und HOUSE_MAX_T"""
    # 14.02.23: Hardi
    # Set HOUSE_MIN_T and HOUSE_MAX_T
    # 26.09.19:
    House_Min_T = M28.Get_String_Config_Var('MinTime_House')
    if House_Min_T != '':
        VBFiles.writeText(fp, '#undef  HOUSE_MIN_T', '\n')
        VBFiles.writeText(fp, '#define HOUSE_MIN_T  ' + str(P01.val(House_Min_T)), '\n')
    else:
        House_Min_T = 50
        # Default value used in the library
    House_Max_T = M28.Get_String_Config_Var('MaxTime_House')
    if House_Max_T != '':
        VBFiles.writeText(fp, '#undef  HOUSE_MAX_T', '\n')
        VBFiles.writeText(fp, '#define HOUSE_MAX_T ' + str(P01.val(House_Max_T)), '\n')
    else:
        House_Max_T = 150
        # Default value used in the library
    # Die Prüfung der Haus-Zeiten steht seit v1.38 vor dem Öffnen der Datei  # v1.38
    # if P01.val(House_Min_T) > P01.val(House_Max_T) or P01.val(House_Max_T) == 0:  # v1.38 (entfallen)
        # P01.MsgBox(...), M30.EndProg()  # v1.38 (entfallen)

def _Write_Protocol_Defines(fp):  # v1.42
    """Farbtest, Heartbeat und Tasten-Freigabe"""
    VBFiles.writeText(fp, '', '\n')
    Color_Test_Mode = M28.Get_String_Config_Var('Color_Test_Mode')
    _select64 = Left(UCase(Color_Test_Mode), 1)
    if (_select64 == 'J') or (_select64 == 'Y') or (_select64 == '1'):
        VBFiles.writeText(fp, '#define RECEIVE_LED_COLOR_PER_RS232' + vbCrLf, '\n')
        # 21.12.22 replace vbcr with vbcrlf
    if M25.Page_ID == 'CAN':  # v1.25: SPI (USE_SPI_COM) wird nicht mehr unterstuetzt
        # 14.05.20: Change the heartbeat LED pin
        # 04.10.20: Added: Page_ID = "CAN"
        if M02a.Get_BoardTyp() == M02.HT_AM328: # ' 23.12.24 Jürgen: A3 is only in use with Nano board
            if M06SW.PIN_A3_Is_Used():
                VBFiles.writeText(fp, '#define LED_HEARTBEAT_PIN -1           // Disable the heartbeat pin because it\'s used for the SwitchB or SwitchC', '\n')
            else:
                VBFiles.writeText(fp, '#define LED_HEARTBEAT_PIN A3           // Don\'t use the internal heartbeat LED because the D13 pins between LED and DCC arduin are connected together', '\n')
    if M28.Get_Button_Release_Option() == 0 or M25.Page_ID == 'SX':
        # 09.04.23: GEN BUTTON RELEASE HANDLING if set to 0 (=legacy) or SX as input
        VBFiles.writeText(fp, '#define GEN_BUTTON_RELEASE', '\n')
    M08.WriteGenButtonReleaseDefine(( fp ))

def _Write_Ext_Addr_Table(fp, DynMode):  # v1.42
    """Tabelle der externen Adressen (DCC, Selectrix, LNet, CAN)"""
    # if Ext_AddrTxt_Used():  # v1.46 (entfallen)
    # Der ESP32-S3 hat keinen CAN-Treiber: USE_CAN_AS_INPUT ohne Adressen ließe ein CAN-Blatt nicht mehr bauen  # v1.46
    NoDriver = M25.Page_ID == 'CAN' and M02.Is_ESP32S3(str(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value or ''))  # v1.46
    if (DynMode and not NoDriver) or Ext_AddrTxt_Used():  # v1.46: mit Konfigurationsdatei immer (ohne Adressen leere Tabelle): sonst ändert die erste Adresse die Signatur der Firmware
        VBFiles.writeText(fp, '#define USE_EXT_ADDR', '\n')
        if InStr(M02.Prog_for_Right_Ardu, ' ' + M25.Page_ID + ' ') > 0:
            VBFiles.writeText(fp, '#define USE_RS232_OR_SPI_AS_INPUT      // Use the RS232 or SPI Input to read DCC/SX commands from the second Arduino and from the PC (The SPI is only used if enabled with USE_SPI_COM)', '\n')
        #    If Get_Bool_Config_Var("USE_SPI_Communication") Then
        # 14.05.20:
        #       Print #fp, "#define USE_SPI_COM                    // Use the SPI bus for the communication in addition to the RS232 if J13 is closed"
        #    End If
        # Set DCC Offset
        # 26.09.19:
        
        if M25.Page_ID == 'DCC':
            VBFiles.writeText(fp, '#define ADDR_OFFSET ' + str(P01.val(M28.Get_String_Config_Var('DCC_Offset'))), '\n')
        else:
            VBFiles.writeText(fp, '#define ADDR_OFFSET 0', '\n')
        
        if M25.Page_ID == 'CAN':
            VBFiles.writeText(fp, '#define USE_CAN_AS_INPUT', '\n')
        
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '#define ADDR_MSK  0x3FFF  // 14 Bits are used for the Address', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '#define S_ONOFF   (uint16_t)0', '\n')
        VBFiles.writeText(fp, '#define B_RED     (uint16_t)(1<<14)', '\n')
        VBFiles.writeText(fp, '#define B_GREEN   (uint16_t)(2<<14)', '\n')
        VBFiles.writeText(fp, '#define O_RET_MSG (uint16_t)(3<<14)    // Return messages (Rueckmelder)', '\n')
        #Print #fp, "#define B_RESERVE (uint16_t)(3<<14)    // Not used at the moment"
        VBFiles.writeText(fp, '#define B_TAST    B_RED', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'typedef struct', '\n')
        VBFiles.writeText(fp, '    {', '\n')
        VBFiles.writeText(fp, '    uint16_t AddrAndTyp; // Addr range: 0..16383. The upper two bytes are used for the type', '\n')
        VBFiles.writeText(fp, '    uint8_t  InCnt;', '\n')
        VBFiles.writeText(fp, '    } __attribute__ ((packed)) Ext_Addr_T;', '\n')
        # 05.11.20: Added: __attribute__ ((packed)) to be able to use it on oa 32 Bit platform
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '// Definition of external adresses', '\n')
        if DynMode:  # v1.07: die Tabelle gibt es nur fuer das Uebersetzen der Konfiguration
            VBFiles.writeText(fp, DC.MARK_BEGIN, '\n')  # v1.07
            VBFiles.writeText(fp, '#ifdef CONFIG_ONLY', '\n')  # v1.07
            VBFiles.writeText(fp, 'const Ext_Addr_T Ext_Addr[] __attribute__ ((section (".MLLAddressConfig"))) =', '\n')  # v1.07
        else:  # v1.07
            VBFiles.writeText(fp, '#ifdef CONFIG_ONLY', '\n')
            # 04.03.22 Juergen: add Simulator feature
            VBFiles.writeText(fp, 'const Ext_Addr_T Ext_Addr[] __attribute__ ((section (".MLLAddressConfig"))) =', '\n')
            VBFiles.writeText(fp, '#else', '\n')
            VBFiles.writeText(fp, 'const PROGMEM Ext_Addr_T Ext_Addr[] =', '\n')
            VBFiles.writeText(fp, '#endif', '\n')
        VBFiles.writeText(fp, '         { // Addr & Typ    InCnt', '\n')
        VBFiles.writeText(fp, Ext_AddrTxt)
        VBFiles.writeText(fp, '         };', '\n')
        if DynMode:  # v1.07
            VBFiles.writeText(fp, '#endif', '\n')  # v1.07
            VBFiles.writeText(fp, DC.MARK_END, '\n')  # v1.07
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '', '\n')
    # Ext_AddrTxt_Used

def _Write_Input_Channel_Defines(fp, DynMode):  # v1.42
    """Defines der Eingangskanaele"""
    if DynMode:  # v1.22: die Eingangskanaele gehoeren zur Konfiguration, nicht zur Firmware
        VBFiles.writeText(fp, DC.MARK_BEGIN, '\n')  # v1.22
    VBFiles.writeText(fp, '// Input channel defines for local inputs and expert users', '\n')
    # 05.10.19: Moved out of the if because the local inputs are also stored here
    VBFiles.writeText(fp, InChTxt, '\n')
    if DynMode:  # v1.22
        VBFiles.writeText(fp, DC.MARK_END, '\n')  # v1.22
    VBFiles.writeText(fp, '', '\n')

def _Write_Blocks_Before_Config(fp):  # v1.42
    """Schalter, Sound, Erweiterungen und Timer; False: Abbruch"""
    global Channel
    fret, Channel = M06SW.Write_Switches_Header_File_Part_A(fp, Channel)
    if fret == False:
        return False
    if M06SW.Write_LowProrityLoop_Header_File(fp) == False:
        return False
    if M06LED.Write_Header_File_LED2Var(fp) == False:
        # 08.10.20:
        return False
    # 15.10.21: Juergen split creation of sound extensions to ensure that preprocessor defines are corretly compiled
    if M06Sound.Write_Header_File_Sound_Before_Config(fp) == False:
        return False
    # 31.01.22: Juergen add extension support
    if M38.Write_Header_File_Extension_Before_Config(fp) == False:
        return False
    VBFiles.writeText(fp, DayAndNightTimer, '\n')
    # 07.10.20:
    VBFiles.writeText(fp, '', '\n')
    return True

def _Write_Configuration(fp, DynMode):  # v1.42
    """Konfigurationstabelle MobaLedLib_Configuration()"""
    global ConfigTxt
    import re
    # Browser cell editing can collapse the ESP32 display block onto one line.
    display_block = (r"(?m)^([ \t]*)#ifdef[ \t]+ESP32[ \t]+"
                     r"#define[ \t]+USE_ESP32_EXTENSIONS[ \t]+"
                     r"#define[ \t]+USE_UI[ \t]+"
                     r"#define[ \t]+UI_MLLTime[ \t]+([0-5])[ \t]*#endif\b")  # v1.10
    ConfigTxt = re.sub(display_block,
                       r"\1#ifdef ESP32\n\1#define USE_ESP32_EXTENSIONS\n\1#define USE_UI\n"
                       r"\1#define UI_MLLTime \2\n\1#endif", ConfigTxt)
    options = getattr(P01.ActiveSheet, "esp32_options", None)  # v1.10

    def write_esp32_options():  # v1.07 (vorher direkt im Ablauf, unveraendert)
        if options:  # v1.10
            VBFiles.writeText(fp, '#ifdef ESP32', '\n')  # v1.10
            mode = options.get("oled", 0)  # v1.10
            if type(mode) is int and 1 <= mode <= 5:  # v1.10
                for symbol in ("USE_ESP32_EXTENSIONS", "USE_UI"):  # v1.10
                    VBFiles.writeText(fp, f'#ifndef {symbol}\n#define {symbol}\n#endif', '\n')  # v1.10
                VBFiles.writeText(fp, f'#undef UI_MLLTime\n#define UI_MLLTime {mode}', '\n')  # v1.10
                typ = options.get("oled_typ", 2)  # v1.20: Displaytyp (OLED_TYP in ESP32Extensions.h: 1 = 1,3 Zoll Adapterplatine, 2 = 0,96 Zoll Hauptplatine)
                if type(typ) is int and typ in (1, 2):  # v1.20
                    VBFiles.writeText(fp, f'#undef OLED_TYP\n#define OLED_TYP {typ}', '\n')  # v1.20
            VBFiles.writeText(fp, '#endif', '\n')  # v1.18: nur die Display-Einstellung gehoert zum ESP32
            for key, symbol, define in (  # v1.10  # v1.18: Lichtsensor und Schaltzustaende fuer alle Plattformen (vorher innerhalb von #ifdef ESP32)
                ("ldr", "READ_LDR", "READ_LDR"),  # v1.10
                ("store_status", "ENABLE_STORE_STATUS", "ENABLE_STORE_STATUS()"),  # v1.10
            ):  # v1.10
                if options.get(key) is True:  # v1.10
                    VBFiles.writeText(fp, f'#ifndef {symbol}\n#define {define}\n#endif', '\n')  # v1.10

    ConfigTxt_Full = ConfigTxt  # v1.24: mit den Mainboard LED Defines (Zweig CONFIG_ONLY, Tabelle .mllmb)
    # ConfigTxt = Remove_Mainboard_LED_Defines(ConfigTxt)  # v1.23: ESP32: keine Mainboard LED Defines in der Kopfdatei (Firmware)  # v1.27 (entfallen)
    ConfigTxt = Remove_Mainboard_LED_Defines(ConfigTxt, DynMode)  # v1.23: ESP32/Pico mit Konfigurationsdatei: keine Mainboard LED Defines in der Kopfdatei (Firmware)  # v1.27: nur mit Konfigurationsdatei
    if DynMode:  # v1.07: die Firmware sieht nur die Praeprozessor-Zeilen der Konfiguration, die Makros stehen im Zweig CONFIG_ONLY
        VBFiles.writeText(fp, '// Preprocessor settings from the configuration', '\n')  # v1.07
        for cfgline in ConfigTxt.splitlines():  # v1.07
            if re.match(r'\s*#\s*(if|ifdef|ifndef|elif|else|endif|define|undef|include)\b', cfgline):  # v1.07
                VBFiles.writeText(fp, cfgline, '\n')  # v1.07
        write_esp32_options()  # v1.07
        VBFiles.writeText(fp, '', '\n')  # v1.07
        VBFiles.writeText(fp, DC.MARK_BEGIN, '\n')  # v1.07
        VBFiles.writeText(fp, '#ifdef CONFIG_ONLY', '\n')  # v1.07
        VBFiles.writeText(fp, 'enum { MLL_CNT_BEGIN = __COUNTER__ };            // The RAM size is the number of __COUNTER__ steps used by the macros / 2', '\n')  # v1.07
    VBFiles.writeText(fp, '//*******************************************************************', '\n')
    VBFiles.writeText(fp, '// *** Configuration array which defines the behavior of the LEDs ***', '\n')
    VBFiles.writeText(fp, 'MobaLedLib_Configuration()', '\n')
    VBFiles.writeText(fp, '  {', '\n')
    VBFiles.writeText(fp, ConfigTxt_Full if DynMode else ConfigTxt, '\n')  # v1.24: im Modus MLL_DYNAMIC_CONFIG steht der volle Text nur im Zweig CONFIG_ONLY
    if not DynMode:  # v1.07
        write_esp32_options()  # v1.07
    VBFiles.writeText(fp, '  EndCfg // End of the configuration', '\n')
    VBFiles.writeText(fp, '  };', '\n')
    VBFiles.writeText(fp, '//*******************************************************************', '\n')
    Write_Mainboard_Pin_List(fp)  # v1.44
    if DynMode:  # v1.07
        VBFiles.writeText(fp, 'const uint16_t MLL_ConfigRamSize __attribute__ ((section (".MLLRamSize"))) = (__COUNTER__ - MLL_CNT_BEGIN - 1) / 2;', '\n')  # v1.07
        VBFiles.writeText(fp, '#endif', '\n')  # v1.07
        VBFiles.writeText(fp, DC.MARK_END, '\n')  # v1.07
    VBFiles.writeText(fp, '', '\n')

def _Write_Start_Values(fp, DynMode):  # v1.42
    """Startwerte der Eingaenge"""
    VBFiles.writeText(fp, '#ifndef COPYLED_OFF', '\n')
    # 23.05.23:
    VBFiles.writeText(fp, '#define COPYLED_OFF 0', '\n')
    VBFiles.writeText(fp, '#endif', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '#ifndef COPYLED_OFF_ONCE', '\n')
    VBFiles.writeText(fp, '#define COPYLED_OFF_ONCE 1', '\n')
    VBFiles.writeText(fp, '#endif', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '//---------------------------------------------', '\n')
    if DynMode:  # v1.07: die Startwerte gehen als Tabelle in die Konfigurationsdatei, die Firmware setzt sie mit MllDynSetStartValues()
        VBFiles.writeText(fp, DC.MARK_BEGIN, '\n')  # v1.07
        VBFiles.writeText(fp, '#ifdef CONFIG_ONLY', '\n')  # v1.07
        import re  # v1.07
        StartList = re.findall(r'Set_Input\(\s*(\d+)\s*,\s*(\d+)\s*\)', Start_Values)  # v1.07
        if len(StartList) > 0:  # v1.07
            VBFiles.writeText(fp, '#define MLL_HAS_START_VALUES', '\n')  # v1.07
            VBFiles.writeText(fp, 'typedef struct { uint16_t Channel; uint8_t Value; } __attribute__ ((packed)) Start_Value_T;', '\n')  # v1.07
            VBFiles.writeText(fp, 'const Start_Value_T Start_Values_Tab[] __attribute__ ((section (".MLLStartConfig"))) =', '\n')  # v1.07
            VBFiles.writeText(fp, '         {' + ', '.join('{' + c + ', ' + v + '}' for c, v in StartList) + '};', '\n')  # v1.07
        M38.Write_Extension_Par_Table(fp)  # v1.40: Konstruktorargumente der Extensions
        VBFiles.writeText(fp, '#endif', '\n')  # v1.07
        VBFiles.writeText(fp, DC.MARK_END, '\n')  # v1.07
    else:  # v1.07
        VBFiles.writeText(fp, 'void Set_Start_Values(MobaLedLib_C &MobaLedLib)', '\n')
        VBFiles.writeText(fp, '//---------------------------------------------', '\n')
        VBFiles.writeText(fp, '{', '\n')
        VBFiles.writeText(fp, Start_Values)
        VBFiles.writeText(fp, '}', '\n')
    VBFiles.writeText(fp, '', '\n')

def _Warn_Nano_Store():  # v1.43
    """Der Nano speichert je Zeile ein Byte, also den Zustand der ersten 8 Eingänge. ESP32 und Pico speichern alle (Issue 335)."""  # v1.43
    if not Store_Wide_Rows or M02a.Get_BoardTyp() in (M02.HT_ESP32, M02.HT_PICO):  # v1.43
        return  # v1.43
    if not (M06SW.Store_Status_Enabled or 'define ENABLE_STORE_STATUS' in ConfigTxt):  # v1.43
        return  # v1.43
    key = (str(P01.ActiveSheet.Name), tuple(Store_Wide_Rows))  # v1.43
    if key in _Store_Warned:  # v1.43
        return  # v1.43
    _Store_Warned.add(key)  # v1.43
    P01.MsgBox(Replace(M09.Get_Language_Str('Der Nano speichert je Zeile nur den Zustand der ersten 8 Ein/Aus-Eingänge. Nach dem Einschalten sind die übrigen aus. Betroffene Zeilen: #1#. Abhilfe: die Eingänge auf mehrere Zeilen verteilen oder einen ESP32 oder Pico benutzen.'), '#1#', ', '.join(str(n) for n in Store_Wide_Rows)), vbInformation, M09.Get_Language_Str('Schaltzustände speichern'))  # v1.43

def _Write_Store_Values(fp, DynMode):  # v1.42
    """Kanaele, deren Zustand im EEPROM gespeichert wird"""
    #begin change 01.05.20: Jürgen
    # if Store_ValuesTxt_Used():  # v1.45 (entfallen)
    if DynMode or Store_ValuesTxt_Used():  # v1.45: mit Konfigurationsdatei immer: sonst ändert der erste Speicherwert die Signatur der Firmware
        # 01.05.20: Juergen
        #Print #fp, "#define ENABLE_STORE_STATUS"
        # 01.05.20: disabled in Mail from Juergen
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '// if function returns TRUE the calling loop stops', '\n')
        VBFiles.writeText(fp, 'typedef bool(*HandleValue_t) (uint8_t CallbackType, inch_t ValueId, uint8_t* Value, uint16_t EEPromAddr, inch_t TargetValueId, uint8_t Options);', '\n')  # v1.03
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '#define InCnt_MSK  0x003F  // 6 bits are used for the InCnt, 2 bits for the type ttcc cccc => Max InCnt=63', '\n')
        # 05.01.23: Hardi: Old : InCnt_MSK  0x0007
        VBFiles.writeText(fp, '#define IS_COUNTER (uint8_t)0x80', '\n')
        VBFiles.writeText(fp, '#define IS_PULSE   (uint8_t)0x40', '\n')
        VBFiles.writeText(fp, '#define IS_TOGGLE  (uint8_t)0x00', '\n')
        VBFiles.writeText(fp, '#define COUNTER_ID', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'typedef struct', '\n')
        VBFiles.writeText(fp, '    {', '\n')
        VBFiles.writeText(fp, '    uint8_t TypAndInCnt; // Type bits 7 & 6, InCnt 0..5', '\n')
        # 05.01.23: Hardi: Changed commemt
        VBFiles.writeText(fp, '    inch_t  Channel;     // Nano 8 Bit, ESP32 und Pico 16 Bit', '\n')  # v1.36
        VBFiles.writeText(fp, '    } __attribute__ ((packed)) Store_Channel_T;', '\n')
        # 05.11.20: Added: __attribute__ ((packed)) to be able to use it on oa 32 Bit platform
        VBFiles.writeText(fp, '', '\n')
        if DynMode:  # v1.07
            VBFiles.writeText(fp, '// Definition of channels and counters that need to store state in EEProm', '\n')  # v1.07
            # VBFiles.writeText(fp, '#define MLL_HAS_STORE_VALUES', '\n')  # v1.07  # v1.45 (entfallen)
            VBFiles.writeText(fp, DC.MARK_BEGIN, '\n')  # v1.07
            if Store_ValuesTxt_Used():  # v1.45: nur die Tabelle hängt vom Inhalt ab; ohne Einträge gibt es kein Store_Values (Länge 0 in der Konfigurationsdatei)
                VBFiles.writeText(fp, '#define MLL_HAS_STORE_VALUES', '\n')  # v1.45
                VBFiles.writeText(fp, '#ifdef CONFIG_ONLY', '\n')  # v1.07  # v1.45
                VBFiles.writeText(fp, 'const Store_Channel_T Store_Values[] __attribute__ ((section (".MLLStoreConfig"))) =' + vbCrLf + '         { // Mode + InCnt , Channel', '\n')  # v1.07  # v1.45
        else:  # v1.07
            VBFiles.writeText(fp, '// Definition of channels and counters that need to store state in EEProm' + vbCrLf + 'const PROGMEM Store_Channel_T Store_Values[] =' + vbCrLf + '         { // Mode + InCnt , Channel', '\n')
        # 21.12.22 replace vbcr with vbcrlf
        if Store_ValuesTxt_Used():  # v1.45
            VBFiles.writeText(fp, Store_ValuesTxt)  # v1.45
            VBFiles.writeText(fp, '         };', '\n')  # v1.45
            if DynMode:  # v1.07  # v1.45
                VBFiles.writeText(fp, '#endif', '\n')  # v1.07  # v1.45
        if DynMode:  # v1.07
            VBFiles.writeText(fp, DC.MARK_END, '\n')  # v1.07
        VBFiles.writeText(fp, '', '\n')
    else:
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '// No macros used which are stored to the EEPROM => Disable the ENABLE_STORE_STATUS flag in case it was set in the excel sheet', '\n')
        VBFiles.writeText(fp, '#ifdef ENABLE_STORE_STATUS', '\n')
        # 01.05.20: New block in Mail from Juergen
        VBFiles.writeText(fp, '  #undef ENABLE_STORE_STATUS', '\n')
        VBFiles.writeText(fp, '#endif', '\n')
        VBFiles.writeText(fp, '', '\n')
    # Store_ValuesTxt_Used
    #end change 19.04.20 Jürgen

def _Write_File_End(fp, DynMode):  # v1.42
    """Onboard-Sound, Erweiterungen und Ende des Include-Schutzes; False: Abbruch"""
    VBFiles.writeText(fp, '#ifndef CONFIG_ONLY', '\n')
    # 04.03.22 Juergen: add Simulator feature
    # 15.10.21: Juergen move creation of onboard sound code after the configuration struture to ensue that #defines from ProgGenerator are effective
    if M06Sound.Write_Header_File_Sound_After_Config(fp) == False:
        return False
    # 31.01.22: Juergen add extension support
    # if M38.Write_Header_File_Extension_After_Config(fp) == False:  # v1.40 (entfallen)
    if M38.Write_Header_File_Extension_After_Config(fp, DynMode) == False:  # v1.40
        return False
    VBFiles.writeText(fp, '#endif // CONFIG_ONLY', '\n')
    # 04.03.22 Juergen: add Simulator feature
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '#endif // __LEDS_AUTOPROG_H__', '\n')
    return True

def _Write_Header_Content(fp, Name, NumLeds, DynMode):  # v1.42
    """Inhalt der Kopfdatei in den Kanal fp; False: Abbruch"""
    _Write_File_Head(fp, DynMode)
    _Write_LED_Defines(fp, Name, NumLeds, DynMode)
    _Write_House_Times(fp)
    _Write_Protocol_Defines(fp)
    _Write_Ext_Addr_Table(fp, DynMode)
    _Write_Input_Channel_Defines(fp, DynMode)
    if not _Write_Blocks_Before_Config(fp):
        return False
    _Write_Configuration(fp, DynMode)
    _Write_Start_Values(fp, DynMode)
    _Warn_Nano_Store()  # v1.43
    _Write_Store_Values(fp, DynMode)
    return _Write_File_End(fp, DynMode)

def _Stable_Start_Stamp(Name):  # v1.48
    """Zeitstempel der Startmeldung festhalten (headless_dyn_config.apply_start_stamp): bei unveraenderter Konfiguration bleibt die Kopfdatei gleich. Gilt fuer jede erzeugte Kopfdatei, alle Plattformen, USB, WLAN und OTA."""
    import os  # v1.48
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(Name)))  # v1.48: der Ordner LEDs_AutoProg liegt im Projekt
    stamp_file = os.path.join(project_dir, M02.Cfg_Dir_LED.strip("/\\"), "dyn", "startmeldung.json")  # v1.48
    with open(Name, "rb") as fh:  # v1.48
        raw = fh.read()
    stamped = DC.apply_start_stamp(raw, stamp_file)  # v1.48
    if stamped != raw:  # v1.48
        with open(Name, "wb") as fh:  # v1.48
            fh.write(stamped)

def _Save_Header_File(fp, Name):  # v1.42
    """Kopfdatei in einem Schritt ersetzen und den Kanal schliessen (Issue 382)"""
    # VBFiles.closeFile(fp)  # v1.37 (entfallen)
    try:  # v1.37
        VBFiles.saveMemory(fp, Name)  # v1.37
        _Stable_Start_Stamp(Name)  # v1.48
    except OSError as err:  # v1.37: Datentraeger voll, Datei gesperrt, keine Rechte: die bisherige Kopfdatei bleibt, nichts wird hochgeladen
        P01.MsgBox(M09.Get_Language_Str('Fehler beim schreiben der Datei \'') + Name + '\'' + vbCr + str(err), vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der MobaLedLib Header Datei'))  # v1.37
        return False  # v1.37
    finally:  # v1.37
        VBFiles.closeFile(fp)  # v1.37
    return True

def _Check_Input_Channels(MaxInput):  # v1.42
    """False nach der Meldung, wenn zu viele Eingangskanaele benutzt werden"""
    if Channel - 1 > MaxInput:
        #P01.MsgBox(M09.Get_Language_Str('Fehler: Die Anzahl der verwendeten Eingangskanäle ist zu groß!' + vbCr + 'Es sind maximal 250 verfügbar. Die Konfiguration enthält aber ') + str(Channel - 1) + '.' + vbCr + vbCr + M09.Get_Language_Str('Die Eingangskanäle werden zum einlesen von DCC, LNet, Selectrix und CAN Daten benutzt. ' + vbCr + 'Außerdem werden sie als interne Zwischenspeicher benötigt.'), vbCritical, M09.Get_Language_Str('Anzahl der InCh Variablen überschritten'))
        P01.MsgBox(Replace(M09.Get_Language_Str("Fehler: Die Anzahl der verwendeten Eingangskanäle ist zu groß!" + vbCr + "Es sind maximal #1# verfügbar. Die Konfiguration enthält aber "), "#1#", str(MaxInput)) + str(Channel) + "." + vbCr + vbCr + M09.Get_Language_Str("Die Eingangskanäle werden zum einlesen von DCC, LNet, Selectrix und CAN Daten benutzt. " + vbCr + "Außerdem werden sie als interne Zwischenspeicher benötigt."), vbCritical, M09.Get_Language_Str("Anzahl der InCh Variablen überschritten"))  # v1.04
        # M30.EndProg()  # v1.38 (entfallen)
        return False  # v1.38: EndProg bricht nicht ab; nicht hochladen
    return True

def _Report_Header_Created(Name):  # v1.42
    """Warnung bei leerer Konfiguration und Statuszeile"""
    if ConfigTxt == "": #*HL and M38.ExtensionsActiveCount == 0:                       # 17.04.22: Juergen improve empty configuration warning
        P01.MsgBox(M09.Get_Language_Str('Achtung: Es ist keine einzige Zeile in der Spalte "Beleuchtung, Sound, oder andere Effekte" aktiv!' + vbCr + '=> Das Programm wird keine LEDs ansteuern'), vbCritical, M09.Get_Language_Str('Achtung: Die Konfiguration ist leer'))
        #*HLUserForm_Header_Created.DontShowAgain = False
    P01.Application.StatusBar = Time + M09.Get_Language_Str(': Header Datei \'') + Name + M09.Get_Language_Str('\' wurde erzeugt')
    # 14.07.20: Don't use Show_Status_for_a_while because the compile time is shorter with Jürgens new PrivateBuild command
    #Show_Status_for_a_while Time & Get_Language_Str(": Header Datei '") & Name & Get_Language_Str("' wurde erzeugt")
    #*HL if CreateFilesOnly == False and UserForm_Header_Created.DontShowAgain == False:
    #*HL    UserForm_Header_Created.FileName = Name
    #*HL    UserForm_Header_Created.Show()
    
    # 02.12.21: Juergen see forum post #7085
    comport = P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value

def _Finish_and_Upload(Name, DynMode, CreateFilesOnly, LEDsInUse, HeaderOnly, DynamicConfig, DynFirmwareKey):  # v1.42
    """Konfigurationsdatei abschliessen, uebersetzen und hochladen"""
    if HeaderOnly and not DynamicConfig:  # v1.14
        return True

    if DynMode and not M42.Finalize(Name):  # v1.07: Konfigurationsdatei und Signatur; sonst die Kopfdatei klassisch (mit allen Tabellen) neu schreiben
        M42.Disable_Once("die Konfigurationsdatei konnte nicht erzeugt werden")  # v1.07
        return Create_HeaderFile(CreateFilesOnly, HeaderOnly=HeaderOnly, DynamicConfig=DynamicConfig, DynFirmwareKey=DynFirmwareKey)  # v1.07  # v1.14
    if HeaderOnly:  # v1.14
        return True  # v1.14

    # M08.Compile_and_Upload_LED_Prog_to_Arduino(CreateFilesOnly, LEDsInUse=LEDsInUse)  # v1.50 (entfallen)
    uploaded = M08.Compile_and_Upload_LED_Prog_to_Arduino(CreateFilesOnly, LEDsInUse=LEDsInUse)  # v1.50
    M20.ResetTestButtons(M06SW.Store_Status_Enabled)
    # _fn_return_value = True  # v1.50 (entfallen)
    # return _fn_return_value  # v1.50 (entfallen)
    return bool(CreateFilesOnly or uploaded)  # v1.50: nur Dateien erzeugen: die Kopfdatei ist geschrieben (Simulator, M30.CreateHeaderFile)

def Write_Header_File_and_Upload_to_Arduino(CreateFilesOnly=False, LEDsInUse=None, *, HeaderOnly=False, DynamicConfig=False, DynFirmwareKey=""):  # v1.15 #20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files
    if not _Prepare_Target(CreateFilesOnly, HeaderOnly):  # v1.42
        return False
    # Nie gelesene VB-Deklarationen (Nr, MaxLed, MaxInput, Name, ShortPath, p, fp, House_Min_T, House_Max_T, Color_Test_Mode) (entfallen)  # v1.42
    MaxLed = M30.Get_Current_Platform_Int('MaxLed')
    MaxInput = M30.Get_Current_Platform_Int("MaxInput")            #26.11.25: Juergen, max Inputs depends on board type
    NumLeds = _Count_LEDs(MaxLed)
    if NumLeds is None:
        return False
    if not _Check_House_Times():
        return False
    Name = _Get_Header_FileName()
    DynMode = M42.Decide(CreateFilesOnly, HeaderOnly and not DynamicConfig, DynFirmwareKey)                                                          # v1.07: ESP32/Pico: Konfiguration getrennt von der Firmware  # v1.14
    _Prepare_Header_Texts()
    fp = FreeFile()
    # VBFiles.openFile(fp, Name, 'w')  # v1.37 (entfallen)
    VBFiles.openMemory(fp)  # v1.37: erst im Speicher sammeln, die Datei wird am Ende in einem Schritt ersetzt (Issue 382)
    if not _Write_Header_Content(fp, Name, NumLeds, DynMode):
        VBFiles.closeFile(fp)
        return False
    if not _Save_Header_File(fp, Name):
        return False
    if not _Check_Input_Channels(MaxInput):
        return False
    _Report_Header_Created(Name)
    return _Finish_and_Upload(Name, DynMode, CreateFilesOnly, LEDsInUse, HeaderOnly, DynamicConfig, DynFirmwareKey)

# VB2PY (UntranslatedCode) Option Explicit
