# Datei-Version: 1.61 (2026-12-30) - M07_COM_Port_New.py
# ----------------------------------------------------------------------------------------------
# Name:           M07_COM_Port_New.py
# Path:           proggen/M07_COM_Port_New.py
# Version:        1.61
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.61  2026-12-30  _Note_Open_Error setzt die drei Anschlussmengen über _Port_Opened zurück statt an mehreren Stellen. Zeilen mit '# v1.61'
#   1.60  2026-12-29  Issue 500: Meldet das Gerät unter Windows einen Fehler, steht der Anschluss in DEVICE_ERROR_PORTS statt in BLOCKED_PORTS. No_Access_Ports. Zeilen mit '# v1.60'
#   1.59  2026-12-29  Pico: Während die Start-Firmware geschrieben wird, steht ein Wartefenster (web_dialogs.busy_window), bis der Pico wieder als Anschluss da ist (statt der festen Pause von 3 s). Zeilen mit '# v1.59'
#   1.58  2026-12-29  Pico: Start-Firmware mit picotool (headless_pico.flash_uf2) statt Kopieren auf das Laufwerk RPI-RP2. Zeilen mit '# v1.58'
#   1.57  2026-12-29  Geräteauswahl und Prüfung der Firmware: startet ein ESP32 beim Öffnen neu (Linux, macOS), wird bis zu 4 s weiter gefragt (vorher 'keine Antwort'). Zeilen mit '# v1.57'
#   1.56  2026-12-29  Issue 330: Fehlt unter Linux oder macOS das Recht auf den Anschluss, steht er in NO_RIGHTS_PORTS statt in BLOCKED_PORTS. _Is_Blocked entfällt. Zeilen mit '# v1.56'
#   1.55  2026-12-28  Kommunikations-Arduino: key COMM statt DCC, platform Classic. Zeilen mit '# v1.55'
#   1.54  2026-12-27  Der rechte Arduino (DCC, Selectrix, LNet) antwortet auf '#?' mit ~MLLINFO; eine Zeile mit gestörten Zeichen wird verworfen (_Nano_Ask).
#   1.53  2026-12-26  _Main_Ask wartet mit serial_transport.wait_for_line (gemeinsam mit der Abfrage des rechten Arduino). Zeilen mit '# v1.53'
#   1.52  2026-12-28  Issue 290: CH340, CH341 und FTDI als möglicher ESP32; Nano-Bootloader vor der ESP32-Prüfung, modales Wartefenster (Zusammenführung mit main)
#   1.51  2026-12-27  Einstellung 'Bootloader des Nano beim Prüfen erkennen' entfallen: der Bootloader wird immer geprüft
#   1.50  2026-12-27  Issue 334: Die Bestätigung eines anderen Geräts wird beim Abziehen vergessen (Forget_Stale_Confirmed). Zeilen mit '# v1.50'
#   1.49  2026-12-27  Pull Request 378 (Jürgen Winkler, geändert): Eine Bestätigung gilt nur für das Gerät, für das sie gegeben wurde (Set_Foreign_Confirmed mit targets), und nur bis zum gelungenen
#                     Hochladen (Foreign_Upload_Done). Zeilen mit '# v1.49'
#   1.48  2026-12-27  Issue 282: Show_USB_Port_Dialog öffnet für den rechten Arduino (COMPrtR_COL: DCC, Selectrix, LNet) die generische Geräteauswahl (SelectDevice, key DCC in csv/Lichtmaschinen_prop.json) statt des alten COM-Port-Dialogs. Zeilen mit '# v1.48'
#                     Der rechte Arduino liest nichts, meldet sich aber beim Start mit seinem Namen (DCC_Rail_Decoder, LNet_Decoder, Selectrix_Interface). Neu: _Parse_Right_Arduino, Query_Start_Message (Reset per DTR, dann Startmeldung lesen).
#                     Das Board (Bootloader) des gewählten Nano kommt in die Build Optionen des rechten Arduino. _Port_Session: gemeinsames Öffnen, Schließen und Protokollieren für Query_Info, _Nano_Ask und Query_Start_Message.
#   1.47  2026-12-27  Die erste Abfrage eines Anschlusses in der Geräteauswahl wiederholt die Frage: bis zu fünfmal im Abstand von 300 ms, höchstens 1,5 s (Query_Info und Query_Nano_Device mit first=True).
#                     Doppelten Code zusammengefasst: _Exchange (eine Sende- und Leseschleife für '#?' und '~MLL...'), _Port_Or_Main und _Port_Session, _Match_Reply. Zeilen mit '# v1.47'
#   1.45  2026-12-27  Issue 332: WLAN-Pico entfernt (Meldung, Bild, Verbinden über die IP-Adresse im Zeitgeber)
#   1.44  2026-12-26  Issue 328: Query_ESP32_Chip sucht den Anschluss über headless_ports. Zeilen mit '# v1.44'
#   1.43  2026-12-26  Parse_Kv: ein Feld ohne Wert (type= platform=ESP32) bleibt leer. Bisher wurde das nächste Feld als Wert gelesen (Typ PLATFORM=ESP32), dessen Angabe fehlte dann. Zeilen mit '# v1.43'
#   1.42  2026-12-25  Blinken der Geräteauswahl: ist der Dialog während eines Takts geschlossen worden (Update_SpinButton setzt den Anschluss auf ' '), endet der Takt; bisher wurde ' ' als Anschluss geöffnet. Zeilen mit '# v1.42'
#   1.41  2026-12-25  ESP32 oder ESP32-S3 aus der Antwort ~MLLINFO: die Angabe gilt als bestätigter Chip des Anschlusses (_Finish_Info). Neu: Query_ESP32_Chip fragt die Firmware danach, ohne
#                     Reset. Neue Form der Firmware (platform=PRO hw=ESP32S3) und alte Form (platform=ESP32S3) werden gleich ausgewertet (Parse_Kv). Zeilen mit '# v1.41'
#   1.40  2026-12-25  Startmeldung des Nano mit High-Fuse und Bootloader, 'AM328(DE)', 'AM328(DA:O)' (alt) oder 'AM328(DA:N)' (neu): _Parse_Nano trennt Typ ('board'), Fuse ('hfuse') und
#                     Bootloader ('boot'), None bei älterer Firmware. Bootloader_From_Startmessage leitet daraus den Bootloader ab, Query_Nano_Bootloader nutzt das auch bei aktiver Verbindung.
#                     Distrust_Startmessage: nach einem gescheiterten Hochladen wird der Bootloader wieder über den Reset abgefragt.
#                     Andere Geräte mit einem Nano (Sicherungsverteiler PRO) melden dieselbe Kennung in der Antwort ~MLLINFO als hw=AM328(DA:O). Neu: Nano_Board_From_Reply für die Geräteauswahl. Zeilen mit '# v1.40'
#   1.39  2026-12-24  Version 6.65 (Issue 241, Schritt C): Verweis auf _web/forms/select_com_port.py
#   1.38  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt, History auf 30 Einträge begrenzt
#   1.37  2026-12-23  Query_Nano_Device und Query_Nano_Info: die Frist von 100 ms gilt nur unter Windows. Unter Linux und macOS setzt der Treiber DTR beim Oeffnen kurz selbst, der Nano startet
#                     neu und antwortet erst nach dem Bootloader: dort wieder 1,5 s (_Nano_Timeout). Set_Foreign_Confirmed merkt sich das Board des Blatts: die Bestaetigung gilt nicht mehr,
#                     wenn das Blatt danach auf ein anderes Board umgestellt wird. Zeilen mit '# v1.37'
#   1.36  2026-12-21  Geraetesuche: Query_Info(with_cfg=False) fragt nur '~MLLINFO' (kein '~MLLCFG INFO'; bei einem Nano galt die zweite der zwei '~MLLERR COMMAND'-Antworten auf '~MLLCFG INFO' als Antwort auf '~MLLINFO'); Query_Nano_Device sendet an einen Nano nur '#?' und nimmt die klassische Antwort '#?LEDs_AutoProg ...' oder eine Zeile '~MLLINFO ...' (Frist 100 ms ab dem Senden, Lesefrist 20 ms); Blink_Port_No_Reset: Blinken mit 50 Baud ohne Reset (DTR/RTS vor open() aus, ein Nullbyte) statt DetectArduino mit DTR-Puls; Ident_Set_Device und Ident_Board_For: ~MLLIDENT nach der Hardware des gewaehlten Geraets (auch ein Nano mit ~MLLINFO-Antwort); Set_Foreign_Confirmed und Is_Foreign_Confirmed: ein in der Geraeteauswahl bestaetigter Identitaetswechsel wird gemerkt (Typpruefung M08 1.60). Die firmwareseitige Pruefung vor dem Hochladen fragt weiter mit '~MLLCFG INFO' (Vorgabe with_cfg=True). Zeilen mit '# v1.36'
#   1.35  2026-12-17  ~MLLIDENT wird nur an ESP32 und Pico gesendet (MLL_IDENTIFY), nicht an einen Nano oder ein unbekanntes Geraet (auch ohne Board aus dem Dialog). Zeilen mit '# v1.35'
#   1.34  2026-12-15  Plattformparameter aus csv/Platform_Parameters.csv: AskBootPico im Anschlussdialog (serial_transport 1.01). Zeilen mit '# v1.34'
#   1.33  2026-12-14  Abfragen der Geräteauswahl halten die Sperre nicht mehr ewig: flush() und close() laufen mit Frist (_Limited), wenn der Treiber (ESP32-S3 am nativen USB) sie nie beendet. Zeilen mit '# v1.33'
#   1.32  2026-12-13  _Open_Serial öffnet über serial_transport.open_port, _Send (policy_for_board_name, write_item) sendet ~MLLIDENT, ~MLLCFG INFO, ~MLLINFO, '#?' und '#X' wie die DCC-Befehle (gemeinsam mit web_serial und headless_dyn_config: DTR und RTS vor open(), nur der Pico behält DTR; 'pico' und 'PICO' gleich). Zeilen mit '# v1.32' Gelöscht: ungenutzte _test_is_pico_in_boot_mode_alt
#   1.31  2026-12-11  Issue 129: _Open_Serial schreibt die Steuerleitungen (DTR, RTS, CTS ...) vor und nach open() ins Protokoll (die Abfragen der Geräteauswahl öffnen den Anschluss, das kann einen ESP32 zurücksetzen; nur Protokoll, Verhalten unverändert). Zeilen mit '# v1.31'
#   1.30  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.29  2026-11-26  Die Einordnung als 'Andere MobaLedLib Geraete' entscheidet wieder der type (nicht LICHTMASCHINE und keine Konfiguration); Platform_Is_Central und Is_Other_Device (v1.26, isCentral) entfallen. Zeilen mit '# v1.29'
#   1.28  2026-11-26  Die Liste in csv/Lichtmaschinen_prop.json heisst devices (der alte Name Lichtmaschinen wird noch gelesen). Zeile mit '# v1.28'
#   1.27  2026-11-26  Toleranteres Lesen der Antwort auf ~MLLINFO und ~MLLCFG INFO (Parse_Kv): unbekannte Schluessel werden uebergangen, Schluessel in Gross-/Kleinschreibung, Werte in Anfuehrungszeichen, Trenner Leerzeichen, Komma oder Semikolon, Zeichen vor der Kennung, Eintraege ohne =; type immer in Grossbuchstaben. Zeilen mit '# v1.27'
# ----------------------------------------------------------------------------------------------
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
from vb2py.vbconstants import *
import contextlib  # v1.47
import logging  # v1.05
import threading  # v1.11
import time  # v1.11
import serial  # v1.17: schon beim Start laden (nicht erst bei der ersten Abfrage)

#import proggen.M02_Public as M02
#import ExcelAPI.X02_Workbook as P01
#import proggen.M08_ARDUINO as M08
#import proggen.M09_Language as M09
#import proggen.M25_Columns as M25
#import proggen.M30_Tools as M30
#import mlpyproggen.U01_userform as U01

import proggen.M02_Public as M02
import proggen.M02a_Public as M02a

#import proggen.M03_Dialog as M03
#import proggen.M06_Write_Header_LED2Var as M06LED
#import proggen.M06_Write_Header_Sound as M06Sound
#import proggen.M06_Write_Header as M06
import proggen.M07_COM_Port as M07
import proggen.M08_ARDUINO as M08
import proggen.M09_Language as M09
#import proggen.M09_Select_Macro as M09SM
#import proggen.M09_SelectMacro_Treeview as M09SMT
#import proggen.M10_Par_Description as M10
#import proggen.M20_PageEvents_a_Functions as M20
import proggen.M25_Columns as M25
#import proggen.M27_Sheet_Icons as M27
#import proggen.M28_Diverse as M28
import proggen.M30_Tools as M30
#import proggen.M31_Sound as M31
#import proggen.M37_Inst_Libraries as M37
#import proggen.M60_CheckColors as M60
#import proggen.M70_Exp_Libraries as M70
#import proggen.M80_Create_Multiplexer as M80

import mlpyproggen.Prog_Generator as PG

import ExcelAPI.XLA_Application as P01

import proggen.M07_COM_Port as M07
import proggen.F00_mainbuttons as F00

from vb2py.vbfunctions import *
from vb2py.vbdebug import *


""" Select the Arduino COM Port
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~

 Uses the Modules
 - M07_COM_Port
 - Select_COM_Port_UserForm
------------------------------
--------------------------------------------------------------------------------------
UT-----------------------------------------------------
---------------------------------------------------------------------------------------------
----------------------------------------------------------------
UT-------------------------------
--------------------------------------------------------------------------------------------------------
-------------------------------------------------------------------------
 For some reasons this function was available two times.                              30.10.20:
 The second which is located in "M08_Arduino" was defined as "Private"
 Since the functions are nearely equal only one is active now
'---------------------------------------------------------------------------------------------------------------------------------------------------------------
Public Function Check_If_Arduino_could_be_programmed_and_set_Board_type(ComPortColumn As Long, BuildOptColumn As Long, ByRef BuildOptions As String) As Boolean ' 04.05.20:
'---------------------------------------------------------------------------------------------------------------------------------------------------------------
' The "Buzy" check and the automatic board detection is only active if Autodetect is enabled
' Otherwise the values in the BuildOptColumn are used
' Result: BuildOptions
  Dim Start_Baudrate As Long, BaudRate As Long, ComPort As Long, Msg As String, Retry As Boolean, AutoDetect As Boolean

  Do
    Retry = False
    If Check_USB_Port_with_Dialog(ComPortColumn) = False Then Exit Function ' Display Dialog if the COM Port is negativ and ask the user to correct it

    ' Now we are sure that the com port is positiv. Check if it could be accesed and get the Baud rate
    BuildOptions = Cells(SH_VARS_ROW, BuildOptColumn)
    AutoDetect = InStr(BuildOptions, AUTODETECT_STR) > 0
    If AutoDetect Then
       BuildOptions = Trim(Replace(BuildOptions, AUTODETECT_STR, ""))
       If InStr(BuildOptions, BOARD_NANO_OLD) Or InStr(BuildOptions, BOARD_UNO_NORM) > 0 Then  ' Set the Default Baudrate to speed up the check
             Start_Baudrate = 57600
       Else: Start_Baudrate = 115200
       End If
    End If
    ComPort = val(Cells(SH_VARS_ROW, ComPortColumn))
    Dim DeviceSignatur As Long, FirmwareVer As String
    BaudRate = Get_Arduino_Baudrate(ComPort, Start_Baudrate, DeviceSignatur, FirmwareVer)  ' 28.10.20: Jürgen: Added: DeviceSignatur
    If BaudRate <= 0 Then
          If Check_If_Port_is_Available(ComPort) = False Then
                Msg = Get_Language_Str("Fehler: Es ist kein Arduino an COM Port #1# angeschlossen.")
          ElseIf BaudRate = 0 Then
                Msg = Get_Language_Str("Fehler: Das Gerät am COM Port #1# wurde nicht als Arduino erkannt." & vbCr & _
'                                       "Evtl. ist es ein defekter Arduino oder der Bootloader ist falsch.")
          Else: Msg = Get_Language_Str("Fehler: Der COM Port #1# wird bereits von einem anderen Programm benutzt." & vbCr & _
'                                       "Das kann z.B. der serielle Monitor der Arduino IDE oder das Farbtestprogramm sein." & vbCr & _
'                                       vbCr & _
'                                       "Das entsprechende Programm muss geschlossen werden.")
          End If
          Msg = Replace(Msg, "#1#", ComPort) & vbCr & vbCr & Get_Language_Str("Wollen sie es noch mal mit einem anderen Arduino oder einem anderen COM Port versuchen?")
          If MsgBox(Msg, vbYesNo + vbQuestion, Get_Language_Str("Fehler bei der Überprüfung des angeschlossenen Arduinos")) = vbYes Then
                Retry = True
                With Cells(SH_VARS_ROW, ComPortColumn)
                   .Value = -val(.Value) ' Set to a negativ number to show the COM Port dialog
                End With
          Else: Exit Function
          End If
    Else
          If AutoDetect Then
             'If BaudRate <> Start_Baudrate Then ' Change the board type to speed up the check the next time ' 30.10.20: Always update the board type and Baud rate
                Dim NewBrd As String, LeftArduino As Boolean
                If BaudRate = 57600 Then
                      NewBrd = BOARD_NANO_OLD
                Else: ' An UNO can't be detected every time, but it could be programmed like a Nano with the new bootloader
                      NewBrd = Get_New_Board_Type(FirmwareVer)              ' 29.10.20:
                End If

                LeftArduino = (ComPortColumn = COMPort_COL)
                Change_Board_Typ LeftArduino, NewBrd ' Write the new board type
                BuildOptions = Cells(SH_VARS_ROW, BuildOptColumn) ' Reread the Build options in case the board type was adapted
                BuildOptions = Trim(Replace(BuildOptions, AUTODETECT_STR, "")) ' Remove the Autodetect flag
             'End If
          End If
    End If
  Loop While Retry

  Check_If_Arduino_could_be_programmed_and_set_Board_type = True
End Function
"""

__PRINT_DEBUG = False
#CheckCOMPort = Long()
#CheckCOMPort_Txt = String()
__CheckCOMPort_Res = Long()
OTHER_TYPES = {}                                               # v1.22: Anschluss -> type aus '~MLLINFO' fuer Geraete der Kategorie 'Andere MobaLedLib Geraete' (alles ausser LICHTMASCHINE)
BLOCKED_PORTS = set()                                          # v1.20: Anschluesse, die ein anderes Programm belegt (Oeffnen schlug mit 'Zugriff verweigert' fehl); gilt fuer den Dialog Geraeteauswahl
NO_RIGHTS_PORTS = set()  # v1.56: Anschlüsse, auf die der Benutzer nicht zugreifen darf (Linux: Gruppe dialout fehlt)
DEVICE_ERROR_PORTS = {}  # v1.60: Anschluss -> Windows-Fehlernummer: nicht belegt, das Gerät oder sein Treiber meldet einen Fehler
Device_Dialog_Open = False                                    # v1.15: der Dialog Geraeteauswahl ist offen (setzt _web/forms/select_com_port.py): stilles Verbinden ruht
_Dialog_for_Arduino = True                                    # der Dialog gehoert zu einem Arduino (blinkende LEDs): nur dann wird der Anschluss jede Sekunde geoeffnet und geprueft  # v1.03
_Ident_Active = False                                          # v1.05: MLLIDENT aktiv (Dialog offen, MainBoard, Pico/ESP)


def _Probe_Port_by_Opening():  # v1.03
    """Soll der Zeitgeber den gewaehlten Anschluss jede Sekunde oeffnen (DetectArduino: DTR umschalten, Antwort abwarten)? Fuer einen Arduino ja; fuer Pico und ESP32 unter
    Linux und macOS nein: Das Oeffnen und Schliessen jede Sekunde stoert deren USB-Anschluss (Pico: verschwindet, bis man ihn neu einsteckt; ESP32: Zugriff verweigert)."""
    return bool(_Dialog_for_Arduino) or P01.checkplatform("Windows") is True  # v1.03


# _FOREIGN_CONFIRMED = set()  # v1.36  # v1.37 (entfallen)
_FOREIGN_CONFIRMED = {}  # v1.49: Anschluss -> {targets, board, done}  # v1.37: Board des Blatts bei der Bestaetigung  # v1.36: Anschluesse (gross), an denen der Anwender in der Geraeteauswahl ein anderes MobaLedLib Geraet als das gesuchte bestaetigt hat


# def Set_Foreign_Confirmed(Port, Confirmed=True):  # v1.36  # v1.49 (entfallen)
def Set_Foreign_Confirmed(Port, Confirmed=True, targets=None):  # v1.36  # v1.49: targets
    """Merkt sich (Confirmed=True) oder vergisst (False), dass der Anwender den Identitaetswechsel am Anschluss bestaetigt hat; die Typpruefung vor dem Hochladen fragt nicht noch einmal.
    targets (v1.49): Kennungen des Geraets, zu dem der Anschluss werden soll (SelectSpec.identities, zum Beispiel SVP), bei einem Dialog ohne Blatt; None: LichtMaschine des Blatts, solange es dasselbe Board hat."""
    key = str(Port or "").strip().upper()
    if not key:
        return
    if Confirmed:
        # _FOREIGN_CONFIRMED.add(key)  # v1.36  # v1.37 (entfallen)
        # _FOREIGN_CONFIRMED[key] = str(M02a.Get_BoardTyp())  # v1.37  # v1.49 (entfallen)
        from headless import headless_ports as HP  # v1.50
        from headless import headless_usb_detect as UD  # v1.50
        found = HP.find_port(key)  # v1.50: vor dem Eintragen: das Lesen der Liste vergisst Veraltetes
        _FOREIGN_CONFIRMED[key] = {"targets": {"LICHTMASCHINE"} if targets is None else {str(t).upper() for t in targets},  # v1.49
                                   "board": str(M02a.Get_BoardTyp()) if targets is None else None, "done": False}  # v1.49: board None: ohne Blatt bestaetigt
        _FOREIGN_CONFIRMED[key]["usb"] = UD.usb_signature(found) if found is not None else None  # v1.50
    else:
        # _FOREIGN_CONFIRMED.discard(key)  # v1.36  # v1.37 (entfallen)
        _FOREIGN_CONFIRMED.pop(key, None)  # v1.37


def Forget_Stale_Confirmed(present):  # v1.50
    """Bestaetigungen zu Anschluessen vergessen, die es nicht mehr gibt oder an denen ein anderes Geraet steckt (headless_usb_detect.is_stale)."""  # v1.50
    from headless import headless_usb_detect as UD  # v1.50
    for key, entry in list(_FOREIGN_CONFIRMED.items()):  # v1.50
        if UD.is_stale(key, entry.get("usb"), present):  # v1.50
            _FOREIGN_CONFIRMED.pop(key, None)  # v1.50


def Foreign_Upload_Done(Port):  # v1.49
    """Das Hochladen am Anschluss ist gelungen (oder das gesuchte Geraet hat sich gemeldet): die Bestaetigung ist verbraucht. Meldet sich dort spaeter wieder ein anderes Geraet, sperrt ensure_target.
    Die Typpruefung ueber die USB-Kennung (M08.Check_Device_Type_For_Sheet) fragt weiterhin nicht noch einmal: die USB-Kennung aendert sich durch das Hochladen nicht."""
    entry = _FOREIGN_CONFIRMED.get(str(Port or "").strip().upper())
    if entry is not None:
        entry["done"] = True


# def Is_Foreign_Confirmed(Port):  # v1.36  # v1.49 (entfallen)
def Is_Foreign_Confirmed(Port, target="LICHTMASCHINE", before_upload=False):  # v1.36  # v1.49
    """Hat der Anwender bestaetigt, dass das andere Geraet am Anschluss zum Geraet target werden soll? before_upload (v1.49, ensure_target): nur, solange noch nicht hochgeladen wurde."""
    # return str(Port or "").strip().upper() in _FOREIGN_CONFIRMED  # v1.36  # v1.37 (entfallen)
    # board = _FOREIGN_CONFIRMED.get(str(Port or "").strip().upper())  # v1.37  # v1.49 (entfallen)
    # return board is not None and board == str(M02a.Get_BoardTyp())  # v1.37: nur, solange das Blatt dasselbe Board hat  # v1.49 (entfallen)
    entry = _FOREIGN_CONFIRMED.get(str(Port or "").strip().upper())  # v1.49
    if entry is None or str(target).upper() not in entry["targets"] or (before_upload and entry["done"]):  # v1.49
        return False  # v1.49
    return entry["board"] is None or entry["board"] == str(M02a.Get_BoardTyp())  # v1.37: nur, solange das Blatt dasselbe Board hat  # v1.49


_IDENT_DEVICE = {"port": None, "board": None}  # v1.36: das ausgewaehlte Geraet, das ~MLLIDENT kennt, obwohl es kein ESP32/Pico der LED-Zentrale ist (zum Beispiel ein Nano-Geraet mit Studio-Protokoll)


def Blink_Port_No_Reset(Port, Baud=50):  # v1.36
    """Blinken zur Identifikation eines Nano ohne Reset (der Zeitgeber ruft es jede Sekunde auf): der Anschluss wird mit DTR und RTS aus geoeffnet (wie bei jeder Abfrage der Geraeteauswahl) und
    sendet ein Nullbyte mit 50 Baud (200 ms lang): die TX-LED des Geraets leuchtet, die Firmware sieht nur einen Rahmenfehler. Kein DTR-Puls wie bei DetectArduino.
    Ergebnis wie DetectArduino: 1 (Anschluss laesst sich oeffnen) oder -1 (belegt oder nicht zu oeffnen); 1 auch, wenn gerade eine Abfrage den Anschluss hat."""
    if not _SERIAL_LOCK.acquire(timeout=0.2):  # waehrend einer Abfrage von Typ/Version nicht gleichzeitig am Anschluss
        return 1
    ser = None
    try:
        con, _ser = _Main_Connection(Port)
        if con is not None:  # aktive Verbindung des Hauptprogramms: nicht stoeren
            return 1
        ser = _Open_Serial(Port, "nano", 0.1, Baud)
        _Port_Opened(Port)  # v1.56
        ser.write(b"\x00")
        _Limited(ser.flush)
        return 1
    except Exception as e:  # noqa: BLE001
        _Note_Open_Error(Port, e)  # v1.56
        logging.getLogger(__name__).debug("Blinken an %s fehlgeschlagen: %s", Port, e)
        return -1
    finally:
        if ser is not None:
            try:
                _Limited(ser.close)
            except Exception:  # noqa: BLE001
                pass
        _SERIAL_LOCK.release()


def Ident_Set_Device(Port, Board):  # v1.36
    """Merkt sich das ausgewaehlte Geraet, das ~MLLIDENT zum Blinken versteht (Board 'nano_ident'); Port=None: keines. Der Zeitgeber sendet dann '~MLLIDENT 1' und setzt es nicht mehr per DTR zurueck."""
    _IDENT_DEVICE["port"], _IDENT_DEVICE["board"] = (Port, Board) if (Port and Board) else (None, None)


def Ident_Board_For(Port):  # v1.36
    """Board, mit dem ~MLLIDENT an Port gesendet wird: 'nano_ident' fuer das gemerkte Geraet (Ident_Set_Device), sonst wie _Ident_Board (ESP32/Pico der LED-Zentrale oder None)."""
    p = _IDENT_DEVICE["port"]
    if p and Port and str(p).upper() == str(Port).upper():
        return _IDENT_DEVICE["board"]
    return _Ident_Board()


def _Ident_Board():  # v1.05
    """'esp32' oder 'pico', wenn der Dialog der LED-Zentrale gehoert und sie ein ESP32 oder Pico ist, sonst None. Der Typ kann im Dialog umgestellt werden."""
    if not _Ident_Active:  # v1.05
        return None  # v1.05
    try:  # v1.05
        Board = M02a.Get_BoardTyp()  # v1.05
    except Exception:                                                  # noqa: BLE001  # v1.05
        return None  # v1.05
    if Board == M02.HT_ESP32:  # v1.05
        return "esp32"  # v1.05
    if Board == M02.HT_PICO:  # v1.05
        return "pico"  # v1.05
    return None  # v1.05


def _Release_Main_Connection(Port):  # v1.10
    """Trennt die Verbindung des Hauptprogramms, wenn sie an diesem Anschluss haengt. Ueber close_arduino_connection_after_write_error,
    damit der Empfangsthread vorher sauber beendet wird; sonst meldet er 'Handle ist ungueltig' (GetOverlappedResult)."""
    try:
        con = PG.global_controller
        old = con.arduino
        if old is not None and getattr(old, "port", None) == Port:
            con.close_arduino_connection_after_write_error(expected_port=old, lock_timeout=0)  # v1.25: wir halten schon die Anschluss-Sperre: nicht auf _conn_lock warten (Reihenfolge der Sperren)
    except Exception:                                          # noqa: BLE001
        logging.getLogger(__name__).debug("Verbindung des Hauptprogramms nicht getrennt", exc_info=True)


try:  # v1.25: dieselbe Sperre wie beim Verbinden des Hauptprogramms (web_serial._open_and_handshake) und der Erkennung (M07.DetectArduino): ein Zugriff auf Anschluesse gleichzeitig
    from _web.web_serial import PORT_ACCESS_LOCK as _SERIAL_LOCK  # v1.25
except Exception:                                                  # noqa: BLE001  # v1.25
    _SERIAL_LOCK = threading.RLock()  # v1.25
_IDENT_LOCK = threading.Lock()    # v1.11: schuetzt _IDENT_WANTED
_IDENT_WANTED = {}                # v1.11: Anschluss -> (Board, Cmd): zuletzt gewuenschter Befehl; der MLLIdent-Thread sendet ihn
_IDENT_WAKE = threading.Event()   # v1.11
_IDENT_THREAD = None              # v1.11


def _Ident_Send_Cmd(Port, Board, Cmd):  # v1.05; v1.11: synchron (Stop beim Schliessen des Dialogs); ein noch wartender Befehl fuer den Anschluss entfaellt
    """Sendet '~MLLIDENT 1' (Start) oder '~MLLIDENT 0' (Stop) an Port und wartet, bis er gesendet ist.
    Oeffnet den Anschluss kurz, sendet, schliesst wieder. Kein dauerhaft offener Port."""
    if Port is None:  # v1.05
        return  # v1.05
    with _IDENT_LOCK:  # v1.11
        _IDENT_WANTED.pop(Port, None)  # v1.11
    _Ident_Send_Now(Port, Board, Cmd)  # v1.11


def _Open_Serial(Port, Board, Timeout, Baudrate=None):  # v1.13  # v1.36: Baudrate (Vorgabe: Parameter SerialBaudrate)
    """Oeffnet den Anschluss ohne CPU-Reset, wie _open_serial in web_serial.py: die Eigenschaften werden VOR open() gesetzt.
    ESP32/Nano (alles ausser 'pico'): DTR und RTS aus (sonst starten sie neu). Pico: DTR bleibt an (sein serieller USB-Anschluss sendet nur mit DTR)."""
    import serial_transport as T  # v1.32: Öffnen mit DTR und RTS vor open() wie in web_serial (eine gemeinsame Stelle)
    log = logging.getLogger(__name__)  # v1.32

    def before_open(ser):  # v1.32
        log.info("Geräteauswahl öffnet %s (Board %s): Steuerleitungen vor open(): %s", Port, Board, T.signal_text(ser))  # v1.31

    def after_open(ser, millis):  # v1.32
        log.info("Geräteauswahl hat %s geöffnet: Steuerleitungen: %s", Port, T.signal_text(ser))  # v1.31

    return T.open_port(serial, Port, T.board_needs_dtr(Board), baudrate=Baudrate, timeout=Timeout, write_timeout=0.5, before_open=before_open, after_open=after_open)  # v1.32: nur der Pico behält DTR  # v1.36


def _Limited(func, seconds=2.0):  # v1.33
    """func() mit Frist aufrufen (flush() und close() koennen im Treiber nie zurueckkehren und die Sperre _SERIAL_LOCK ewig halten). Fehler und Fristende werden nur protokolliert."""  # v1.33
    try:  # v1.33
        from _web.web_serial import _call_limited  # v1.33
        done, err = _call_limited(func, seconds)  # v1.33
    except ImportError:                                        # noqa: BLE001  # v1.33
        func()  # v1.33
        return  # v1.33
    if not done:  # v1.33
        logging.getLogger(__name__).info("%s nach %.1f s nicht beendet, der Treiber nimmt keine Daten an oder gibt den Anschluss nicht frei", getattr(func, "__name__", "Aufruf"), seconds)  # v1.33
    elif err is not None:  # v1.33
        raise err  # v1.33


@contextlib.contextmanager
def _Port_Session(Port, What):  # v1.47
    """Rahmen einer Abfrage am Anschluss Port (der Aufrufer hält _SERIAL_LOCK): with _Port_Session(Port, What) as Open: ser = Open(Board, Timeout).
    Ein Fehler beim Öffnen oder Abfragen beendet den Block, wird mit What protokolliert und nicht weitergegeben; ein belegter Anschluss kommt in BLOCKED_PORTS. Geschlossen wird immer (mit Frist)."""
    ser = None

    def Open(Board, Timeout):
        nonlocal ser
        ser = _Open_Serial(Port, Board, Timeout)
        _Port_Opened(Port)  # v1.56
        return ser

    try:
        yield Open
    except Exception as e:  # noqa: BLE001
        _Note_Open_Error(Port, e)  # v1.56
        logging.getLogger(__name__).info("%s: Fehler beim Öffnen oder Abfragen: %r", What, e)
    finally:
        if ser is not None:
            try:
                _Limited(ser.close)
            except Exception:  # noqa: BLE001
                pass


@contextlib.contextmanager
def _Port_Or_Main(Port, What, marks=None):  # v1.47 (vorher je in Query_Info und _Nano_Ask)
    """Der gemeinsame Rahmen der Abfragen: with _Port_Or_Main(Port, What) as (con, Open). Ist der Anschluss mit dem Hauptprogramm verbunden, ist con die Verbindung und Open None
    (die Sperre ist dann schon frei). Sonst ist con None, der Block läuft unter _SERIAL_LOCK, und Open(Board, Timeout) öffnet wie bei _Port_Session.
    marks: Liste für die Zeiten (Name, Sekunden) im Protokoll."""
    con, _ser = _Main_Connection(Port)
    if con is None:
        t0 = time.monotonic()
        with _SERIAL_LOCK:
            waited = time.monotonic() - t0
            con, _ser = _Main_Connection(Port)  # v1.25: das Hauptprogramm kann waehrend des Wartens auf die Sperre verbunden haben
            if con is None:  # v1.25
                t1 = time.monotonic()
                _Release_Main_Connection(Port)
                if marks is not None:
                    marks += [("Sperre", waited), ("Hauptverbindung", time.monotonic() - t1)]
                with _Port_Session(Port, What) as Open:  # v1.47
                    yield None, Open
                return
    yield con, None


def _Send(ser, text, Board, repeat=None):  # v1.32
    """Schreibt text wie die DCC-Befehle (Excel TransactMLLCommand): Wiederholung und Pause je Zeichen nach dem Typ des Geraets ('nano', 'esp32', 'pico'): Nano zweimal mit 5 ms
    je Zeichen, ESP32 und Pico einmal die ganze Zeile. repeat=1: nur einmal (wenn der Aufrufer auf eine Antwort wartet und bei Bedarf selbst wiederholt). Danach flush."""
    import serial_transport as T  # v1.32
    T.write_item(T.policy_for_board_name(Board).item(ser, text, repeat))  # v1.32
    # ser.flush()  # v1.32  # v1.33 (entfallen)
    _Limited(ser.flush)  # v1.33: ohne Ende im Treiber haelt sonst die Sperre fest


def _Ident_Send_Now(Port, Board, Cmd):  # v1.11
    """Sendet Cmd an Port (Anschluss exklusiv, _SERIAL_LOCK). Fehler werden nur protokolliert."""
    if str(Board or "").strip().lower() not in ("esp32", "pico", "nano_ident"):  # v1.35: MLLIDENT gibt es nur bei ESP32 und Pico (MLL_IDENTIFY); Nano oder unbekannt bekommt nichts  # v1.36: ausser einem Geraet, das es kennt (Ident_Set_Device)
        return  # v1.35
    con, _ser = _Main_Connection(Port)
    if con is not None:  # v1.18: der Anschluss ist mit dem Hauptprogramm verbunden: ueber diese Verbindung senden, nicht trennen
        con.send_to_ARDUINO(Cmd + "\n")
        return
    with _SERIAL_LOCK:
        con, _ser = _Main_Connection(Port)  # v1.25: das Hauptprogramm kann waehrend des Wartens verbunden haben: ueber diese Verbindung senden
        if con is not None:  # v1.25
            con.send_to_ARDUINO(Cmd + "\n")  # v1.25
            return  # v1.25
        _Release_Main_Connection(Port)  # v1.10
        ser = None
        try:
            ser = _Open_Serial(Port, Board, 0)  # v1.13
            ser.reset_input_buffer()
            _Send(ser, Cmd + "\n", Board)  # v1.32: ~MLLIDENT folgt denselben Regeln wie die DCC-Befehle (Wiederholung und Pause je Zeichen je Plattform)
        except Exception as e:  # noqa: BLE001
            logging.getLogger(__name__).debug("Ident_Send_Cmd: %s fehlgeschlagen: %s", Port, e)
        finally:
            if ser is not None:
                try:
                    _Limited(ser.close)  # v1.33
                except Exception:  # noqa: BLE001
                    pass


def _Ident_Worker():  # v1.11: Hintergrund-Thread: sendet die wartenden MLLIDENT-Befehle, der Zeitgeber blockiert nicht
    while True:
        _IDENT_WAKE.wait()
        _IDENT_WAKE.clear()
        with _IDENT_LOCK:
            items = list(_IDENT_WANTED.items())
            _IDENT_WANTED.clear()
        for Port, (Board, Cmd) in items:
            _Ident_Send_Now(Port, Board, Cmd)


def _Ident_Post(Port, Board, Cmd):  # v1.11: nicht blockierend; der Thread sendet den Befehl kurz danach
    global _IDENT_THREAD
    if Port is None:
        return
    with _IDENT_LOCK:
        _IDENT_WANTED[Port] = (Board, Cmd)
    if _IDENT_THREAD is None or not _IDENT_THREAD.is_alive():
        _IDENT_THREAD = threading.Thread(target=_Ident_Worker, name="MLLIdent", daemon=True)
        _IDENT_THREAD.start()
    _IDENT_WAKE.set()


def Ident_Enable(MainBoard):  # v1.05
    """Aktiviert MLLIDENT fuer den Dialog."""
    global _Ident_Active  # v1.05
    _Ident_Active = bool(MainBoard)  # v1.05


def Ident_Stop():  # v1.05
    """Sendet Stop und deaktiviert MLLIDENT (bei OK, Abbruch, Port-Wechsel, vor Upload)."""
    global _Ident_Active  # v1.05
    if _Ident_Active:  # v1.05
        # Port zum Senden des Stop-Commands: aktueller CheckCOMPort (wenn gueltig)  # v1.05
        Port = M07.CheckCOMPort  # v1.05
        if Port and Port not in (" ", "999", -1):  # v1.05
            Board = _Ident_Board()  # v1.05
            if Board:  # v1.05
                _Ident_Send_Cmd(Port, Board, "~MLLIDENT 0")  # v1.05
    _Ident_Active = False  # v1.05
    Ident_Set_Device(None, None)  # v1.36


def Ident_Send_Keepalive(Port):  # v1.05
    """Sendet '~MLLIDENT 1' waehrend der Polling-Schleife (__Blink_Arduino_LED)."""
    if not Port or Port in (" ", "999", -1):  # v1.05
        return  # v1.05
    Board = Ident_Board_For(Port)  # v1.05  # v1.36: auch das gemerkte Geraet mit ~MLLIDENT (ohne _Ident_Active)
    if Board:  # v1.05
        _Ident_Post(Port, Board, "~MLLIDENT 1")  # v1.11: nicht blockierend (Zeitgeber)

def _Note_Open_Error(Port, e):  # v1.56
    """Nach einem Fehler beim Öffnen merken, ob ein anderes Programm den Anschluss belegt, das Recht fehlt oder das Gerät einen Fehler meldet"""  # v1.60
    import serial_transport
    kind = serial_transport.open_error_kind(e, Port)
    if kind not in ("busy", "rights", "device"):  # v1.61: andere Arten merken nichts
        return
    _Port_Opened(Port)  # v1.61: es gilt nur der letzte Grund, alle drei Mengen zurücksetzen
    if kind == "busy":
        BLOCKED_PORTS.add(str(Port))
    elif kind == "rights":
        NO_RIGHTS_PORTS.add(str(Port))
    else:
        DEVICE_ERROR_PORTS[str(Port)] = serial_transport.windows_error_number(e)  # v1.60


def _Port_Opened(Port):  # v1.56
    BLOCKED_PORTS.discard(str(Port))
    NO_RIGHTS_PORTS.discard(str(Port))
    DEVICE_ERROR_PORTS.pop(str(Port), None)  # v1.60


def No_Access_Ports():  # v1.60
    """Anschlüsse, die sich zuletzt nicht öffnen ließen: belegt, ohne Rechte oder mit einem Fehler des Geräts"""
    return BLOCKED_PORTS | NO_RIGHTS_PORTS | set(DEVICE_ERROR_PORTS)


def _Main_Connection(Port):  # v1.18
    """Aktive Verbindung des Hauptprogramms (zum Beispiel Autoconnect der LichtMaschine) an diesem Anschluss: (Controller, Port-Objekt), sonst (None, None).
    Ein verbundener Anschluss wird nicht getrennt, sondern ueber diese Verbindung abgefragt und angesprochen."""
    try:
        con = PG.global_controller
        ser = con.arduino
        if (ser is not None and getattr(ser, "is_open", False) and str(getattr(ser, "port", "") or "").upper() == str(Port).upper() and con.is_connection_open()
                and str(getattr(con, "ARDUINO_current_portname", "") or "").upper() == str(Port).upper()):  # v1.25: erst nach dem Handshake (sonst stoert eine Abfrage den Verbindungsaufbau)
            _Port_Opened(Port)  # v1.56
            return con, ser
    except Exception:  # noqa: BLE001
        logging.getLogger(__name__).debug("Hauptverbindung nicht lesbar", exc_info=True)
    return None, None


_KV_RE = None  # v1.27


ESP32_CHIPS = ("ESP32", "ESP32S3")  # v1.41: Chips, die die Firmware der LichtMaschine Pro meldet


def Parse_Kv(text):  # v1.27
    """'k=v'-Paare eines Textes (hinter der Kennung einer Antwort) als Dict. Tolerant: Schluessel werden klein geschrieben, unbekannte Schluessel bleiben im Dict und stoeren
    nicht (die Auswertung fragt nur nach den Schluesseln, die sie kennt); Werte duerfen in Anfuehrungszeichen stehen; getrennt wird mit Leerzeichen, Komma oder Semikolon;
    Eintraege ohne = und Steuerzeichen werden uebergangen; bei doppelten Schluesseln gilt der erste; type steht immer in Grossbuchstaben (PICOSERVO)."""
    global _KV_RE
    if _KV_RE is None:
        import re
        # _KV_RE = re.compile(r"""([A-Za-z_][A-Za-z0-9_.\-]*)\s*=\s*("[^"]*"|'[^']*'|[^\s,;]*)""")  # v1.43 (entfallen)
        _KV_RE = re.compile(r"""([A-Za-z_][A-Za-z0-9_.\-]*)\s*=(?:\s+(?![A-Za-z_][A-Za-z0-9_.\-]*\s*=)|)("[^"]*"|'[^']*'|[^\s,;]*)""")  # v1.43: ein leerer Wert bleibt leer (type= platform=ESP32), das nächste Feld gehört nicht dazu
    info = {}
    clean = "".join(ch if ch >= " " else " " for ch in str(text or ""))
    for m in _KV_RE.finditer(clean):
        k, v = m.group(1).lower(), m.group(2).strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1].strip()
        if k == "type":
            v = v.upper()
        info.setdefault(k, v)
    if info.get("platform", "").upper() == "PRO" and info.get("hw", "").upper() in ESP32_CHIPS:  # v1.41: neue Form (platform=PRO hw=ESP32S3) wie die alte (platform=ESP32S3)
        info["platform"] = info["hw"].upper()  # v1.41: im Programm steht in platform die Hardware; ein unbekannter Chip bleibt PRO und gilt nicht als bestätigt
    return info


def _Kv(line, Prefix):  # v1.18
    """'k=v'-Paare hinter Prefix als Dict; None, wenn Prefix nicht in der Zeile steht."""
    p = line.find(Prefix)
    if p < 0:
        return None
    return Parse_Kv(line[p + len(Prefix):])  # v1.27


def _Match_Reply(line, Prefix):  # v1.47
    """Antwortzeile auswerten: ({'k': 'v'},), bei '~MLLERR' ({'_err': '1'},), sonst None. Als Tupel, denn auch eine Antwort ohne Werte ({}) zählt."""
    info = {"_err": "1"} if "~MLLERR" in line else _Kv(line, Prefix)
    return None if info is None else (info,)


def _Main_Ask(con, lines, Cmd, Prefix, Timeout):  # v1.18
    from serial_transport import wait_for_line  # v1.53
    """Schickt Cmd ueber die Hauptverbindung und wartet auf die Zeile mit Prefix (die Empfangszeilen sammelt ein rx_listener in lines). None bei '~MLLERR' oder ohne Antwort."""
    mark = len(lines)
    con.send_to_ARDUINO(Cmd + "\n")
    answer = wait_for_line(lines, lambda line: _Match_Reply(line, Prefix), Timeout, mark)  # v1.53
    return answer[0] if answer else None  # v1.53


def _Finish_Info(Port, cfg_raw, fw):  # v1.18
    """Antworten von '~MLLCFG INFO' und '~MLLINFO' auswerten: (cfg, fw); ein Servo-Modul wird in M07.SERVO_PORTS eingetragen."""
    cfg = None
    if cfg_raw and "sig" in cfg_raw:
        cfg = {"proto": cfg_raw.get("proto", ""), "sig": cfg_raw["sig"], "valid": cfg_raw.get("valid") == "1", "free": cfg_raw.get("free", "")}
    t = fw.get("type") if fw else None
    if t and t != "LICHTMASCHINE" and cfg is None:  # v1.22: jeder andere type ist ein Geraet der Kategorie 'Andere MobaLedLib Geraete' (nicht als Lichtmaschine waehlbar)
        M07.SERVO_PORTS[Port] = fw.get("ver", "")  # (Name historisch: Liste aller 'anderen' Geraete)
        OTHER_TYPES[Port] = t
    elif cfg is not None or t == "LICHTMASCHINE":
        M07.SERVO_PORTS.pop(Port, None)
        OTHER_TYPES.pop(Port, None)
    _Remember_ESP32_Chip(Port, fw)  # v1.41
    return cfg, fw


def _Remember_ESP32_Chip(Port, fw):  # v1.41
    """Chip aus hw= oder (alte Form) platform= (ESP32 oder ESP32S3) für den Anschluss merken, wie nach der Prüfung mit esptool. Die Firmware läuft nur auf dem Chip, für den sie übersetzt ist, die Angabe ist deshalb sicher
    und ersetzt auch einen früheren Wert (anderes Gerät am selben Anschluss). Andere Angaben (PICO, ZZA) sagen nichts über den Chip. Liefert den Chip oder ''."""
    chip = str((fw or {}).get("hw") or (fw or {}).get("platform") or "").upper()
    if chip not in ESP32_CHIPS:
        return ""
    from headless import headless_usb_detect as UD
    if UD.VERIFIED.get(str(Port).upper()) != chip:
        logging.getLogger(__name__).info("Chip am %s laut ~MLLINFO: %s", Port, chip)
    UD.set_verified_chip(Port, chip)
    return chip


def Query_ESP32_Chip(Port):  # v1.41
    """Die Firmware am Anschluss nach ihrem Chip fragen (~MLLINFO, ohne Reset): 'ESP32', 'ESP32S3' oder '' (keine Antwort, andere Firmware, Anschluss nicht vorhanden oder WLAN).
    Eine aktive Verbindung des Hauptprogramms wird dafür benutzt und bleibt bestehen."""
    try:
        port = str(Port or "").strip()
        # if not any(str(cp.device).upper() == port.upper() for cp in M07.portlist.comports(include_links=False)):  # v1.44 (entfallen)
        from headless import headless_ports as HP  # v1.44
        if not HP.is_present(port):  # v1.44: gemeinsame Anschlussliste (Issue 328)
            return ""
        return _Remember_ESP32_Chip(port, Query_Info(port, "esp32", with_cfg=False)[1])
    except Exception:  # noqa: BLE001
        logging.getLogger(__name__).debug("Chip am %s nicht über ~MLLINFO ermittelt", Port, exc_info=True)
        return ""


def _Query_Info_Main(con, Port, Timeout, with_cfg=True):  # v1.18  # v1.36: with_cfg
    """Wie Query_Info, aber ueber die aktive Verbindung des Hauptprogramms (kein Trennen, kein Oeffnen des Anschlusses)."""
    lines = []

    def listener(text):
        lines.append(str(text).strip())
    cfg_raw = None
    fw = None
    t0 = time.monotonic()
    con.rx_listeners.append(listener)
    try:
        if with_cfg:  # v1.36
            cfg_raw = _Main_Ask(con, lines, "~MLLCFG INFO", "~MLLCFG INFO ", Timeout)
        t1 = time.monotonic()
        fw = _Main_Ask(con, lines, "~MLLINFO", "~MLLINFO ", Timeout if (cfg_raw is not None or not with_cfg) else 0.4)  # v1.36: ohne ~MLLCFG INFO gilt die volle Frist
    except Exception as e:  # noqa: BLE001
        logging.getLogger(__name__).debug("Query_Info (aktive Verbindung) an %s: %s", Port, e)
        t1 = time.monotonic()
    finally:
        try:
            con.rx_listeners.remove(listener)
        except ValueError:
            pass
    logging.getLogger(__name__).info("Query_Info %s: ueber die aktive Verbindung, CFG %.0f ms, INFO %.0f ms", Port, (t1 - t0) * 1000, (time.monotonic() - t1) * 1000)
    return _Finish_Info(Port, cfg_raw, fw)


def _Main_Nano_Text(con):  # v1.18
    """Startmeldung des Arduinos der aktiven Verbindung ('LEDs_AutoProg Ver 3: ...', beim Verbinden mit '#?' gelesen), sonst None."""
    t = str(getattr(con, "ARDUINO_startmessage", "") or "").strip()
    if t.startswith("#?"):
        t = t[2:]
    return t if t.startswith("LEDs_AutoProg") else None


def _Split_Hardware(text):  # v1.40
    """Hardware mit Zusatz, zum Beispiel 'AM328(DE)', 'AM328(DA:O)' oder 'AM328(DA:N)': (Typ, High-Fuse als Zahl, Bootloader 'O', 'N' oder ''). Ohne gültigen Zusatz (text, None, '')."""
    import re
    f = re.fullmatch(r"(.+)\(([0-9A-Fa-f]{1,2})(?::([ON]))?\)", text)
    return (f.group(1), int(f.group(2), 16), f.group(3) or "") if f else (text, None, "")


def _Parse_Nano(text):  # v1.18
    """Startmeldung 'LEDs_AutoProg Ver 3: <Board> <MobaLedLib-Version> <Datum> <Zeit>,<LEDs je Kanal>' auswerten: {'ver','board','date','text','hfuse','boot'} oder None.
    Ein Nano meldet hinter dem Typ sein High-Fuse als Hex, zum Beispiel AM328(DE): 'hfuse' ist die Zahl (0xDE = 512 Byte, 0xDA = 2048 Byte für den Bootloader), sonst None.
    Bei 2048 Byte steht dahinter der Bootloader, AM328(DA:O) oder AM328(DA:N): 'boot' ist 'O' (alt) oder 'N' (neu), sonst ''."""  # v1.40
    import re
    if not text:
        return None
    m = re.search(r"Ver (\d+):\s*(.*)", text)
    rest = (m.group(2) if m else text).split(",")[0]
    v = re.search(r"\b(\d+\.\d+(?:\.\d+)?[A-Za-z0-9]*)\b", rest)
    toks = rest.split()
    board, hfuse, boot = _Split_Hardware(toks[0] if toks else "")  # v1.40
    return {"ver": v.group(1) if v else "", "board": board, "date": " ".join(toks[-2:]) if len(toks) >= 3 else "", "text": text,  # v1.40
            "hfuse": hfuse, "boot": boot}  # v1.40


FIRST_ASK_INTERVAL = 0.3  # v1.47: erste Abfrage eines Anschlusses: Wartezeit auf die Antwort je Versuch
FIRST_ASK_TIMEOUT = 5 * FIRST_ASK_INTERVAL  # v1.47: ein Versuch und vier Wiederholungen


# def _Exchange(ser, Request, Board, Parse, Timeout, Interval=None, Repeat=None):  # v1.47  # v1.57 (entfallen)
def _Exchange(ser, Request, Board, Parse, Timeout, Interval=None, Repeat=None, Boot_Timeout=None):  # v1.47  # v1.57: Boot_Timeout
    """Die eine Sende- und Leseschleife aller Abfragen: sendet Request und liest, bis Parse(Zeile als bytes) etwas anderes als None liefert oder Timeout Sekunden (ab dem Ende des ersten
    Sendens) um sind. Interval: nach so vielen Sekunden ohne Antwort erneut senden (None: nur einmal). Ergebnis (Antwort oder None, alles Empfangene als bytes).
    Boot_Timeout (v1.57): kommt eine Bootmeldung, startet das Gerät gerade: dann gilt diese Frist, und die Anfrage wird wiederholt (während des Starts geht sie verloren)."""
    from serial_transport import boot_seen  # v1.57
    received = bytearray()
    done = 0  # bis hierher sind die vollständigen Zeilen ausgewertet
    _Send(ser, Request, Board, Repeat)
    now = time.monotonic()
    deadline = now + Timeout
    next_send = None if Interval is None else now + Interval
    while time.monotonic() < deadline:
        if next_send is not None and time.monotonic() >= next_send:
            _Send(ser, Request, Board, Repeat)
            next_send = time.monotonic() + Interval
        received += ser.read(ser.in_waiting or 1)
        if Boot_Timeout is not None and boot_seen(received[-512:]):  # v1.57
            deadline = max(deadline, now + Boot_Timeout)  # v1.57
            Interval = Interval or FIRST_ASK_INTERVAL  # v1.57
            next_send = next_send or time.monotonic() + Interval  # v1.57
            Boot_Timeout = None  # v1.57: nur einmal verlängern
        end = received.find(b"\n", done)
        while end >= 0:
            result = Parse(bytes(received[done:end + 1]))
            done = end + 1
            if result is not None:
                return result, bytes(received)
            end = received.find(b"\n", done)
    return None, bytes(received)


def _Printable(raw):  # v1.47 (vorher in _Ask und _Nano_Ask)
    """Empfangenes für das Protokoll: die ersten Bytes, mit Hinweis auf ungültige Zeichen"""
    bad = any(b > 126 or (b < 32 and b not in (9, 10, 13)) for b in raw)
    return ("UNGUELTIGE ZEICHEN " if bad else "") + repr(bytes(raw[:80]))


def _Ask(ser, Cmd, Prefix, Timeout, seen=None, Board=None, first=False):  # v1.11; v1.16: seen sammelt ueberlesene Zeilen (Bootmeldungen)  # v1.32: Board (Typ des Geraets) bestimmt Wiederholung und Pause je Zeichen  # v1.47: first
    """Schickt Cmd und liest bis zur Antwortzeile mit Prefix. Ergebnis: 'k=v'-Paare hinter Prefix als Dict; None bei '~MLLERR' oder ohne Antwort innerhalb Timeout Sekunden.
    first (v1.47, erste Abfrage des Anschlusses): alle 300 ms neu fragen, höchstens FIRST_ASK_TIMEOUT."""
    def parse(raw):
        answer = _Match_Reply(raw.decode("ascii", errors="replace"), Prefix)
        if answer and any("\ufffd" in str(v) for v in answer[0].values()):  # gestörte Zeichen in den Werten: verwerfen
            return None
        return answer

    ser.reset_input_buffer()
    from serial_transport import RESET_ANSWER_TIMEOUT  # v1.57
    boot = RESET_ANSWER_TIMEOUT if "esp32" in str(Board or "").lower() else None  # v1.57
    if first:
        # answer, received = _Exchange(ser, Cmd + "\n", Board, parse, FIRST_ASK_TIMEOUT, FIRST_ASK_INTERVAL, Repeat=1)  # v1.57 (entfallen)
        answer, received = _Exchange(ser, Cmd + "\n", Board, parse, FIRST_ASK_TIMEOUT, FIRST_ASK_INTERVAL, Repeat=1, Boot_Timeout=boot)  # v1.57
    else:
        # answer, received = _Exchange(ser, Cmd + "\n", Board, parse, Timeout)  # v1.57 (entfallen)
        answer, received = _Exchange(ser, Cmd + "\n", Board, parse, Timeout, Boot_Timeout=boot)  # v1.57
    if seen is not None:  # v1.21: alles Empfangene merken (auch ungueltige Zeichen), Query_Info protokolliert es ohne Antwort
        seen.extend([_Printable(line) for line in received.splitlines(keepends=True) if line.strip()][:max(0, 10 - len(seen))])
    return answer[0] if answer else None  # '~MLLERR' ({'_err': '1'}): die Firmware kennt den Befehl nicht (antwortet aber)


def Query_Info(Port, Board, Timeout=1.2, with_cfg=True, first=False):  # v1.11  # v1.36: with_cfg  # v1.47: first
    """Fragt ESP32/Pico/Servo-Modul in EINER Sitzung ab (ein Oeffnen des Anschlusses): '~MLLCFG INFO' und '~MLLINFO'. with_cfg=False (Geraetesuche): nur '~MLLINFO', cfg ist dann None (v1.36).
    Ein Nano wartet hoechstens 0,6 s auf die Antwort (er antwortet sofort oder gar nicht).
    Liefert (cfg, fw): cfg = {'proto','sig','valid','free'} (LichtMaschine mit MLLDynConfig) oder None;
    fw = {'type','platform','ver'} (type=LICHTMASCHINE oder PICOSERVO) oder None.
    Ein Servo-Modul wird in M07.SERVO_PORTS eingetragen: es ist dann nicht als LichtMaschine waehlbar.
    v1.16: Die Zeiten der einzelnen Schritte (Sperre, Hauptverbindung trennen, Oeffnen, Antworten) stehen im Protokoll; Bootmeldungen, die nach dem Oeffnen kommen
    (ESP32: 'rst:', 'ets ', 'ESP-ROM'), zeigen einen Reset durch das Oeffnen.
    first (v1.47, erste Abfrage des Anschlusses): '~MLLINFO' alle 300 ms neu fragen, höchstens FIRST_ASK_TIMEOUT."""
    cfg_raw = None
    fw = None
    if not Port or Port in (" ", "999", -1):
        return None, None
    seen = []
    marks = []
    with _Port_Or_Main(Port, "Query_Info %s (%s)" % (Port, Board), marks) as (con, Open):  # v1.47
        if Open is not None:
            t1 = time.monotonic()
            ser = Open(Board, 0.1)  # v1.13  # v1.47
            marks.append(("open", time.monotonic() - t1))
            t1 = time.monotonic()
            if with_cfg:  # v1.36
                cfg_raw = _Ask(ser, "~MLLCFG INFO", "~MLLCFG INFO ", Timeout, seen, Board)  # v1.32
                marks.append(("CFG", time.monotonic() - t1))
                t1 = time.monotonic()
            info_timeout = Timeout if (cfg_raw is not None or not with_cfg) else 0.4  # v1.36: ohne ~MLLCFG INFO gilt die volle Frist
            if not with_cfg and str(Board or "").strip().lower() == "nano":  # v1.36: ein Nano antwortet sofort oder gar nicht (kein Reset beim Oeffnen)
                info_timeout = min(info_timeout, 0.6)  # v1.36
            fw = _Ask(ser, "~MLLINFO", "~MLLINFO ", info_timeout, seen, Board, first)  # v1.32  # v1.47: first
            marks.append(("INFO", time.monotonic() - t1))
    if con is not None:  # v1.18: aktive Verbindung des Hauptprogramms benutzen (ausserhalb der Sperre: die Antwort dauert)
        return _Query_Info_Main(con, Port, Timeout, with_cfg)  # v1.25  # v1.36
    boot = next((l for l in seen if "rst:" in l or "ets " in l or "ESP-ROM" in l or "boot:" in l), None)  # v1.16
    positive = bool(fw and fw.get("type")) or bool(cfg_raw and "sig" in cfg_raw)  # v1.21
    extra = "" if positive or not seen else ", Empfangen: " + " | ".join(seen)  # v1.21: ohne gueltige Antwort alles Empfangene zeigen
    logging.getLogger(__name__).info("Query_Info %s (%s): %s%s%s", Port, Board, ", ".join("%s %.0f ms" % (k, v * 1000) for k, v in marks),
                                     (", RESET beim Oeffnen erkannt (Bootmeldung: %s)" % boot) if boot else "", extra)  # v1.16
    return _Finish_Info(Port, cfg_raw, fw)


def _Nano_Timeout():  # v1.37
    """Frist fuer die Antwort eines Nano auf '#?'. Windows: 100 ms, das Oeffnen setzt ihn nicht zurueck. Linux und macOS: 1,5 s, der Treiber setzt DTR beim Oeffnen kurz selbst
    (siehe serial_transport), der Nano startet neu und antwortet erst nach dem Bootloader."""
    return 0.1 if P01.checkplatform("Windows") is True else 1.5


RIGHT_ARDUINO_MESSAGES = (("DCC_Rail_Decoder", "DCC_INTERFACE"), ("LNet_Decoder", "LNET_INTERFACE"), ("LNet_Interface", "LNET_INTERFACE"), ("Selectrix_Interface", "SX_INTERFACE"))  # v1.48: Name in der Startmeldung -> type
START_MESSAGE_TIMEOUT = 3.0  # v1.48: Frist (s) nach dem Reset: der alte Bootloader wartet bis zu 2 s, bevor er das Programm startet


def _Parse_Right_Arduino(text):  # v1.48
    """Startmeldung des rechten Arduino, zum Beispiel 'DCC_Rail_Decoder Serial Version 1.61', 'LNet_Decoder Serial Version 1.2' oder 'Selectrix_Interface 1.5'. Ergebnis wie bei einer Antwort auf
    ~MLLINFO: {'type','platform','ver','start'} oder None. platform wie in der Antwort auf ~MLLINFO, start: aus der Startmeldung (das Gerät versteht keine Befehle)."""
    import re
    for line in str(text or "").split("\n")[:-1]:  # nur vollständige Zeilen
        for name, typ in RIGHT_ARDUINO_MESSAGES:
            m = re.search(re.escape(name) + r"(?:\s+Serial Version)?(?:\s+(\d[\w.]*))?(?:\s+AM328\S*)?\s*$", line)
            if m:
                return {"type": typ, "platform": RIGHT_ARDUINO_PLATFORM, "ver": m.group(1) or "", "start": True}
    return None


def Query_Start_Message(Port, Timeout=START_MESSAGE_TIMEOUT):  # v1.48
    """Setzt den Nano an Port per DTR zurück und liest seine Startmeldung, für ein Gerät, das auf '#?' nicht antwortet. Gesendet wird nichts. Nur für den vom Anwender gewählten Anschluss aufrufen.
    Ergebnis (nano, fw) wie bei Query_Nano_Device; beide None ohne bekannte Startmeldung (leerer Nano, fremdes Programm), bei belegtem Anschluss. Eine aktive Verbindung des Hauptprogramms wird nicht angefasst."""
    import serial_transport as T
    text, fw, buf = None, None, ""
    with _SERIAL_LOCK:
        con, _ser = _Main_Connection(Port)
        if con is not None:
            return _Parse_Nano(_Main_Nano_Text(con)), None
        _Release_Main_Connection(Port)
        with _Port_Session(Port, "Startmeldung %s" % Port) as Open:
            ser = Open("nano", 0.05)
            ser.reset_input_buffer()
            try:
                T.pulse_nano_reset(ser)
                deadline = time.monotonic() + Timeout
                while text is None and fw is None and time.monotonic() < deadline:
                    buf += ser.read(ser.in_waiting or 1).decode("ascii", errors="replace")
                    fw = _Parse_Right_Arduino(buf)
                    text = next((line[line.find("LEDs_AutoProg"):].strip() for line in buf.split("\n")[:-1] if "LEDs_AutoProg Ver" in line), None)
            finally:
                T.lines_off(ser)  # nach dem Reset-Puls ist RTS an
            logging.getLogger(__name__).info("Startmeldung %s: %s, empfangen: %r", Port, (fw or {}).get("type") or ("LichtMaschine" if text else "nicht erkannt"), buf[:120])
    if fw is not None:
        _Finish_Info(Port, None, fw)
    return _Parse_Nano(text), fw


def _Parse_Hash_Line(raw):  # v1.47
    """Eine Zeile der Antwort auf '#?' auswerten: (text, fw) wie bei _Nano_Ask, None für alle anderen Zeilen"""
    line = raw.decode("ascii", errors="replace")
    p = line.find("#?LEDs_AutoProg")
    if p >= 0:
        return line[p + 2:].strip(), None
    info = _Kv(line, "~MLLINFO ")  # v1.36: ~MLLINFO-Zeile
    if info and info.get("type") and "\ufffd" not in line:  # gestörte Zeichen: verwerfen, die Schleife fragt erneut
        return None, info
    fw = _Parse_Right_Arduino(line)  # v1.48: Linux und macOS setzen den Nano beim Öffnen zurück: die Startmeldung des rechten Arduino kommt dann ohne weiteren Reset
    return (None, fw) if fw else None  # v1.48


def _Nano_Ask(Port, Timeout, first=False):  # v1.36  # v1.47: first
    """Sendet '#?' (nur diese eine Abfrage) an einen Nano und liest die Antwort: entweder die klassische Startmeldung '#?LEDs_AutoProg Ver 3: ...' (LichtMaschine) oder eine Zeile
    '~MLLINFO type=... platform=... ver=...' (Studio-Protokoll). Ergebnis (text, fw): text = Startmeldung ohne '#?' oder None,
    fw = {'type','platform','ver'} oder None; beide None bei keiner Antwort oder belegtem Anschluss. Die Frist Timeout (Vorgabe 100 ms) beginnt nach dem Senden.
    first (v1.47, erste Abfrage des Anschlusses): alle 300 ms neu fragen, höchstens FIRST_ASK_TIMEOUT."""
    if Timeout is None:  # v1.37
        Timeout = _Nano_Timeout()  # v1.37
    interval = 0.7  # v1.47
    if first:  # v1.47
        interval, Timeout = FIRST_ASK_INTERVAL, max(Timeout, FIRST_ASK_TIMEOUT)
    text = None
    fw = None
    with _Port_Or_Main(Port, "Query_Nano_Info %s" % Port) as (con, Open):  # v1.47
        if Open is not None:
            ser = Open("nano", 0.02)  # v1.47  # v1.36: Lesefrist 20 ms statt 100 ms, sonst blockiert ein Lesen ohne Daten so lange wie die ganze Frist
            ser.reset_input_buffer()
            answer, received = _Exchange(ser, "#?\r\n", "nano", _Parse_Hash_Line, Timeout, interval, Repeat=1)  # v1.32: 5 ms je Zeichen wie die DCC-Befehle  # v1.47
            if answer is not None:
                text, fw = answer
            elif received:  # v1.21: keine gueltige Antwort: Empfangenes protokollieren
                logging.getLogger(__name__).info("Query_Nano_Info %s: keine gueltige Antwort, empfangen: %s", Port, _Printable(received))
            if fw is None:  # v1.36: bei einer Antwort im Studio-Protokoll ist der Farbmodus der LichtMaschine kein Thema
                _Send(ser, "#X\r\n", "nano")                      # Farbmodus beenden (auch ohne Antwort: harmlos)  # v1.32
    if con is not None:  # v1.18: aktive Verbindung: die beim Verbinden gelesene Startmeldung auswerten, nichts senden
        return (_Main_Nano_Text(con) or None), None
    return text, fw


# def Query_Nano_Device(Port, Timeout=0.1):  # v1.36  # v1.37 (entfallen)
def Query_Nano_Device(Port, Timeout=None, first=False):  # v1.36  # v1.37: None: _Nano_Timeout  # v1.47: first, siehe _Nano_Ask
    """Geraetesuche fuer einen Nano: nur '#?' (siehe _Nano_Ask). Liefert (nano, fw): nano = {'ver','board','date','text'} bei der klassischen Antwort der LichtMaschine, fw = {'type','platform','ver'}
    bei einer Antwort im Studio-Protokoll (~MLLINFO); ein anderes Geraet als die LichtMaschine wird wie bei Query_Info in M07.SERVO_PORTS eingetragen."""
    text, fw = _Nano_Ask(Port, Timeout, first)  # v1.47
    if fw is not None:
        _Finish_Info(Port, None, fw)
    return _Parse_Nano(text), fw


# def Query_Nano_Info(Port, Timeout=0.1):  # v1.36  # v1.37 (entfallen)
def Query_Nano_Info(Port, Timeout=None):  # v1.14  # v1.37: None: _Nano_Timeout  # v1.36: 100 ms (Frist ab dem Ende des Sendens) statt 1,5 s
    """Klassischer Arduino (Nano/Uno) mit LEDs_AutoProg: '#?' (LEDs_AutoProg.ino, Receive_LED_Color_per_RS232; wie web_serial: '#?' mehrmals, danach '#X').
    Antwort: '#?LEDs_AutoProg Ver 3: <Board> <MobaLedLib-Version> <Datum> <Zeit>,<LEDs je Kanal>'. Danach wird '#X' gesendet (verlaesst den Farbmodus ohne Neustart).
    Der Anschluss wird ohne Reset geoeffnet (DTR/RTS aus, _Open_Serial). Liefert {'ver','board','date','text'} oder None (keine Antwort, belegt)."""
    return _Parse_Nano(_Nano_Ask(Port, Timeout)[0])


BOOT_INFO_TIMEOUT = 0.3  # v1.40: Frist (s) für die Antwort mit der Kennung des Bootloaders; ohne Antwort folgt die Abfrage über den Reset, die mehrere Sekunden dauert
_STARTMESSAGE_TRUSTED = True  # v1.40: False nach einem Hochladen, bei dem der Bootloader nicht geantwortet hat


def Distrust_Startmessage():  # v1.40
    """Der Bootloader hat beim Hochladen nicht geantwortet: seine Angaben in der Startmeldung bis zum Neustart des Programms nicht mehr benutzen, sondern ihn über den Reset abfragen.
    Sonst bliebe ein Nano mit einem abgewandelten Bootloader, der falsch gemeldet wird, für immer auf der falschen Einstellung."""
    global _STARTMESSAGE_TRUSTED
    _STARTMESSAGE_TRUSTED = False


def Bootloader_From_Fuse(HFuse, Boot=""):  # v1.40
    """Bootloader aus High-Fuse und Kennung der Startmeldung: (Baudrate, Firmware) wie bei der Abfrage des Bootloaders, None wenn er daraus nicht eindeutig folgt.
    Bit 0 = 0: Start im Bootloader. Bits 2 und 1 = 11: 512 Byte (0xDE). So klein ist nur Optiboot (115200 Baud), das Board ist dann Nano Full (Firmware 108.1).
    Bits 2 und 1 = 01: 2048 Byte (0xDA), alter (Boot 'O', 57600 Baud) oder neuer Bootloader (Boot 'N', 115200 Baud)."""
    size = None if HFuse is None else HFuse & 0x07
    if size == 0x06:
        return 115200, "108.1"
    if size == 0x02:
        return {"O": (57600, ""), "N": (115200, "")}.get(Boot)
    return None


def _Reply_Boot_Code(Nano, Fw):  # v1.40
    """(High-Fuse, Kennung) aus der Antwort auf '#?': Nano aus _Parse_Nano (LichtMaschine) oder Fw aus ~MLLINFO (andere Geräte, hw=AM328(DA:O)); (None, '') ohne Kennung"""
    if Fw is not None:
        board, hfuse, boot = _Split_Hardware(Fw.get("hw", ""))
    else:
        board, hfuse, boot = (Nano.get("board"), Nano.get("hfuse"), Nano.get("boot", "")) if Nano else ("", None, "")
    return (hfuse, boot) if board == "AM328" else (None, "")


def Nano_Board_From_Reply(Nano, Fw):  # v1.40
    """Board-Option des Nano (BOARD_NANO_OLD, BOARD_NANO_NEW, BOARD_NANO_FULL) aus dem Ergebnis von Query_Nano_Device, ohne weitere Abfrage. None ohne eindeutige Kennung,
    nach Distrust_Startmessage : dann gilt der Weg über Query_Nano_Bootloader."""
    if not _STARTMESSAGE_TRUSTED:  # v1.51
        return None
    known = Bootloader_From_Fuse(*_Reply_Boot_Code(Nano, Fw))
    return _Nano_Board(known[0], known[1], 0) if known else None


def Bootloader_From_Startmessage(Port):  # v1.40
    """Bootloader des Nano an Port aus der Antwort auf '#?' (115200 Baud, ohne Reset; bei aktiver Verbindung die schon gelesene Startmeldung): (Baudrate, Firmware).
    Die LichtMaschine meldet ihn in der Startmeldung (AM328(DA:O)), andere Geräte wie der Sicherungsverteiler PRO in der Zeile ~MLLINFO (hw=AM328(DA:O)).
    None ohne Antwort, bei einer Startmeldung ohne Kennung (ältere Firmware), bei einer nicht eindeutigen Kennung und nach Distrust_Startmessage: dann den Bootloader abfragen."""
    log = logging.getLogger(__name__)
    if not _STARTMESSAGE_TRUSTED:
        log.info("Bootloader %s: nach einem gescheiterten Hochladen wird er über den Reset abgefragt", Port)
        return None
    # Der Sicherungsverteiler PRO misst und zeichnet zwischen zwei Abfragen (rund 50 bis 100 ms), die 100 ms der Gerätesuche sind dafür zu knapp
    text, fw = _Nano_Ask(Port, max(_Nano_Timeout(), BOOT_INFO_TIMEOUT))
    hfuse, boot = _Reply_Boot_Code(_Parse_Nano(text), fw)
    if hfuse is None:
        log.info("Bootloader aus der Startmeldung %s: keine Kennung, Bootloader wird abgefragt", Port)
        return None
    known = Bootloader_From_Fuse(hfuse, boot)
    log.info("Bootloader aus der Startmeldung %s: High-Fuse %02X, Kennung '%s', %s", Port, hfuse, boot,
             "%s Baud, keine Abfrage über den Reset" % known[0] if known else "nicht eindeutig, Bootloader wird abgefragt")
    return known


def _Nano_Board(Baud, Firmware, Signature):  # v1.40: Board-Option zu Baudrate, Firmware und Signatur des Bootloaders, None wenn er nicht erkannt ist
    if Baud == 57600:
        return M02.BOARD_NANO_OLD
    return M08.Get_New_Board_Type(Firmware, Signature) if Baud == 115200 else None


def Query_Nano_Bootloader(Port):  # v1.23
    """Bootloader eines Nano ermitteln (STK500 wie 'Board und USB Port erkennen': 57600 Baud = alter, 115200 Baud = neuer Bootloader, optiboot 108.1 = Full memory).
    Liefert die Board-Option (M02.BOARD_NANO_OLD, BOARD_NANO_NEW, BOARD_NANO_FULL) oder None (keine Antwort, belegt, aktive Verbindung).
    Folgt der Bootloader schon aus der Startmeldung (Bootloader_From_Startmessage), wird der Arduino nicht zurueckgesetzt.
    Sonst wird er per DTR zurueckgesetzt (so spricht man den Bootloader an); eine aktive Verbindung des Hauptprogramms wird deshalb nicht angefasst."""  # v1.40
    log = logging.getLogger(__name__)
    if not Port or Port in (" ", "999", -1):
        return None
    con, _ser = _Main_Connection(Port)
    if con is not None:
        known = Bootloader_From_Startmessage(Port)  # v1.40
        if known is not None:  # v1.40
            return _Nano_Board(known[0], known[1], 0)  # v1.40
        log.info("Bootloader-Abfrage %s: aktive Verbindung des Hauptprogramms, nicht abgefragt", Port)
        return None
    t0 = time.monotonic()
    with _SERIAL_LOCK:
        con, _ser = _Main_Connection(Port)  # v1.25: das Hauptprogramm kann waehrend des Wartens auf die Sperre verbunden haben
        if con is not None:  # v1.25
            log.info("Bootloader-Abfrage %s: aktive Verbindung des Hauptprogramms, nicht abgefragt", Port)  # v1.25
            return None  # v1.25
        M07.BOOTLOADER_CACHE.pop(str(Port).upper(), None)  # v1.24: frisch abfragen, kein alter Wert
        baud = M07.Get_Arduino_Baudrate(Port, 115200, 0, "")
        fw, sig = M07.Get_Last_Detect_Info()
        if baud and baud > 0:  # v1.24: die Pruefung nach OK (Check_If_Arduino_could_be_programmed...) nutzt dieses Ergebnis, ohne den Nano noch einmal zurueckzusetzen
            M07.BOOTLOADER_CACHE[str(Port).upper()] = (time.monotonic(), baud, fw, sig)
    board = _Nano_Board(baud, fw, sig)  # v1.40
    if board:  # v1.52
        M07._UD().set_verified_chip(Port, 'AM328')  # v1.52: der Typ ist jetzt bekannt
    log.info("Bootloader-Abfrage %s: Baudrate %s, Firmware '%s', Signatur 0x%06X, Board %s, %.0f ms", Port, baud, fw, sig or 0, board, (time.monotonic() - t0) * 1000)
    return board


def __Blink_Arduino_LED():
    global __CheckCOMPort_Res
    
    SWMajorVersion = Byte()

    SWMinorVersion = Byte()

    HWVersion = Byte()

    DeviceSignatur = Long()

    BaudRate = Long()
    #------------------------------
    # Is called by OnTime and flashes the LEDs of the Arduino connected to
    # the port stored in the global variable "CheckCOMPort"
    # It's aborted if CheckCOMPort = "-1 "
    # Attention: This function doesn't check if the connected device is an Arduino
    # because this would be to slow. In addition the blinking frequence is more visible if
    # A baudrate of 50 is used.
    BaudRate = 50
    
    #if M07.CheckCOMPort > 0:
    Debug.Print("__Blink_Arduino_LED - CheckComPort:"+str(M07.CheckCOMPort))
    if F00.port_is_available(M07.CheckCOMPort):    
        Debug.Print("Blink_LED start")
        F00.Select_COM_Port_UserForm.Update_SpinButton(0)
        if not F00.port_is_available(M07.CheckCOMPort):  # v1.42: Dialog inzwischen zu (CheckCOMPort = ' '): nichts öffnen, Zeitgeber endet
            return  # v1.42
        # Rescan COM Ports
        if M07.CheckCOMPort != "999":
            # v1.05: ESP32/Pico (LED-Zentrale): MLLIDENT statt DetectArduino.
            # Fuer Pico/ESP (Zentrale): MLLIDENT KeepAlive ueber Polling senden (Ident_Send_Keepalive),  # v1.05
            # KEIN DetectArduino (Port-Konflikt vermeiden).  # v1.05
            # Fuer Arduino (klassisch): DetectArduino mit 50 Baud fuer Blinken.  # v1.05
            Ident_Send_Keepalive(M07.CheckCOMPort)  # v1.05: MLLIDENT 1 senden falls aktiv
            IdentBoard = Ident_Board_For(M07.CheckCOMPort)  # v1.05  # v1.36: ein Geraet mit ~MLLIDENT wird nicht per DTR zurueckgesetzt
            if IdentBoard is None:  # Arduino (klassisch): DetectArduino mit 50 Baud fuer Blinken  # v1.05
                if _Probe_Port_by_Opening():  # v1.03  # v1.05
                    # if _SERIAL_LOCK.acquire(timeout=0.2):  # v1.14  # v1.36 (entfallen: Blink_Port_No_Reset nimmt die Sperre selbst)
                    #     try:  # v1.36 (entfallen)
                    #         __CheckCOMPort_Res, DeviceSignatur = M07.DetectArduino(M07.CheckCOMPort, BaudRate, HWVersion, SWMajorVersion, SWMinorVersion, DeviceSignatur, 1, PrintDebug= __PRINT_DEBUG)  # v1.03  # v1.05  # v1.36 (entfallen)
                    #     finally:  # v1.36 (entfallen)
                    #         _SERIAL_LOCK.release()  # v1.36 (entfallen)
                    # else:  # v1.36 (entfallen)
                    #     __CheckCOMPort_Res = 1  # v1.14: Abfrage laeuft: diesmal nicht blinken  # v1.36 (entfallen)
                    __CheckCOMPort_Res = Blink_Port_No_Reset(M07.CheckCOMPort, BaudRate)  # v1.36: 50 Baud ohne Reset (kein DTR-Puls)
                else:  # v1.03  # v1.05
                    __CheckCOMPort_Res = 1                                   # Pico, ESP32 (Linux, macOS): der Anschluss steht in der Liste, mehr wird nicht geprueft  # v1.03  # v1.05
            else:  # v1.03
                __CheckCOMPort_Res = 1  # Pico/ESP: MLLIDENT laeuft, Erkennung ok  # v1.05
        else:
            Ident_Send_Keepalive(None)  # v1.05: 999 = kein Port gewaehlt
            __CheckCOMPort_Res = - 9
        #*HLApplication.Cursor = xlNorthwestArrow
        #Debug.Print "CheckCOMPort_Res=" & CheckCOMPort_Res & "  CheckCOMPort=" & CheckCOMPort
        if __CheckCOMPort_Res < 0:
            if M07.CheckCOMPort == "999": #999:
                F00.Select_COM_Port_UserForm.Show_Status(True, M09.Get_Language_Str("Kein COM Port erkannt.", False, M09.xlWhole) + vbCr + M09.Get_Language_Str("Bitte Gerät an einen USB Anschluss des Computers anschließen", False, M09.xlWhole))  # v1.06: Gerät statt 'LED Arduino'
            else:
                F00.Select_COM_Port_UserForm.Show_Status(True, M09.Get_Language_Str("Achtung: Das Gerät wird von einem anderen Programm benutzt.", False, M09.xlWhole) + vbCr  # v1.07: Gerät statt 'LED Arduino'
                                                         + M09.Get_Language_Str("(Serieller Monitor?)", False, M09.xlWhole) + vbCr + M09.Get_Language_Str("Das Programm muss geschlossen werden!", False, M09.xlWhole))  # v1.07
        else:
            F00.Select_COM_Port_UserForm.Show_Status(False, M07.CheckCOMPort_Txt)
        try:                                                               # eine Ausnahme darf den Zeitgeber nicht beenden: er aktualisiert auch die Liste der Anschluesse  # v1.03
            Test_IsPicoInBootMode()  # v1.03
        except Exception:                                              # noqa: BLE001  # v1.03
            logging.getLogger(__name__).exception("Pruefung auf einen Pico im Bootmodus fehlgeschlagen")  # v1.03
        #*HL Sleep(10)
        P01.DoEvents()
        if M07.CheckCOMPort != -1:  
            P01.Application.OnTime(1000, __Blink_Arduino_LED)
        Debug.Print("Blink_LED end")

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: ComPort_IO - ByRef 
def Select_Arduino_w_Blinking_LEDs_Dialog(Caption, Title, Text, Picture, IsArduino, Buttons, ComPort_IO, MainBoard=False):  # v1.05: MainBoard: der Dialog gehoert zur LED-Zentrale (ESP32/Pico: Erkennen per MLLIdentify)
    global __CheckCOMPort_Res, _Dialog_for_Arduino  # v1.03
    fn_return_value = None
    Res = Long()
    hint = String()
    _Dialog_for_Arduino = bool(IsArduino)  # v1.03
    #--------------------------------------------------------------------------------------
    # This function is called if several Arduinos have been detected
    # or if the COM port of the actual Arduino is buzy
    # Variables:
    #  Caption     Dialog Caption
    #  Title       Dialog Title
    #  Text        Message in the text box on the top left side
    #  Picture     Name of the picture to be shown. Available pictures: "LED_Image", "CAN_Image", "Tiny_Image", "DCC_Image"
    #  Buttons     List of 3 buttons with Accelerator. Example "H Hallo; A Abort; O Ok"  Two Buttons: " ; A Abort; "O Ok"
    #  ComPort_IO  is used as input and output. Negativ numbe if it's buzy (Used by an other program)
    # Return:
    #  1: If the left   Button is pressed  (Install, ...)
    #  2: If the middle Button is pressed  (Abort)
    #  3: If the right  Button is pressed  (OK)
    M07.CheckCOMPort = "999" #999
    Ident_Enable(MainBoard)  # v1.05
    P01.Application.OnTime(1000, __Blink_Arduino_LED)
    #__Blink_Arduino_LED()
    # Return values of Select_COM_Port_UserForm.ShowDialog:
    #  -1: If Abort is pressed
    #   0: If No COM Port is available
    #  >0: Selected COM Port
    # The variable "CheckCOMPort_Res" is >= 0 if the Port is available
    if IsArduino:
        hint = ''  # v1.06
    else:
        hint = ''
    fn_return_value, ComPort_IO = F00.Select_COM_Port_UserForm.ShowDialog(Caption, Title, Text, Picture, Buttons, '', True, hint, ComPort_IO, __PRINT_DEBUG)
    Ident_Stop()  # v1.05: Blinken beenden und den Anschluss freigeben (z.B. fuer das Hochladen)
    if __CheckCOMPort_Res < 0:
        ComPort_IO = F00.port_set_busy(ComPort_IO)
        # Port is buzy
    P01.Application.Cursor = 0 #*HL xlDefault
    try:
        
        PG.global_controller.send_ledcolor_to_ARDUINO(1, 1, "#000000")
    except:
        pass
    return fn_return_value, ComPort_IO

def __Test_Select_Arduino_w_Blinking_LEDs_Dialog():
    ComPort = Long()
    #UT-----------------------------------------------------
    ComPort = 3
    Debug.Print('Res=' + Select_Arduino_w_Blinking_LEDs_Dialog('LED_Image"Auswahl des Com Ports', 'New Title', 'Mit diesem Dialog wird der COM Port gewählt an den der Arduino angeschlossen ist.', 'LED_Image', 'H Hallo;T Test;O O', ComPort))
    Debug.Print('ComPort=' + ComPort)

RIGHT_ARDUINO_PLATFORM = "Classic"  # v1.55: platform, die der rechte Arduino auf ~MLLINFO meldet (Right_Arduino_Serial.h)
RIGHT_ARDUINO_KEY = "COMM"  # v1.55: key des rechten Arduino in csv/Lichtmaschinen_prop.json (devices)


def _Show_Right_Arduino_Dialog():  # v1.48
    """Geräteauswahl für den rechten Arduino (DCC, Selectrix, LNet): SelectDevice mit dem key DCC (csv/Lichtmaschinen_prop.json). Vorgewählt ist der Anschluss des Blatts, auch wenn er als
    Hinweis markiert ist (*COM3, siehe M07.Force_Port_Dialog). Bei OK kommt das Board (Bootloader) des gewählten Nano in die Build Optionen des rechten Arduino; ohne erkannten Bootloader bleibt
    die eingetragene Nano-Variante, sonst gilt der neue Bootloader (ihn benutzt auch ein Uno). Den Anschluss trägt der Aufrufer ein. Rückgabe: (True, Anschluss) oder (False, '')."""
    import proggen.M28_Diverse as M28
    M08.SetArduName(M25.Page_ID)
    Text = Replace(M09.Get_Language_Str("Es wird der COM Port überprüft bzw. ausgewählt, an den der #1# angeschlossen ist."), "#1#", M08.GetArduName())
    Stored = M07.Port_Hint(M25.COMPrtR_COL) or M07._Sheet_USB_Port(M25.COMPrtR_COL)
    Port, Board = F00.Select_COM_Port_UserForm.SelectDevice(M09.Get_Language_Str("Geräteauswahl", False, M09.xlWhole), RIGHT_ARDUINO_KEY, Stored, text=Text)
    if Port != "":
        Old_Board = M28.Get_Old_Board(False)
        if Board == "":
            Board = Old_Board if Old_Board in (M02.BOARD_NANO_OLD, M02.BOARD_NANO_NEW, M02.BOARD_NANO_FULL) else M02.BOARD_NANO_NEW
        if Board != Old_Board:
            M28.Change_Board_Typ(False, Board)
            logging.getLogger(__name__).info("Rechter Arduino an %s: Board %s eingetragen (vorher %r)", Port, Board, Old_Board)
    return Port != "", Port


# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: ComPort - ByRef 
def Show_USB_Port_Dialog(ComPortColumn, ComPort):
    import serial_transport as T  # v1.34
    # M08.AskBootPico = True                         # wie im Excel-Programm: solange der Dialog offen ist, nach einem Pico im Bootmodus fragen  # v1.01  # v1.34 (entfallen)
    M08.AskBootPico = T.ask_boot_pico()            # v1.34: solange der Dialog offen ist, nach einem Pico im Bootmodus fragen (Parameter AskBootPico, Platform_Parameters.csv)
    if ComPortColumn == M25.COMPrtR_COL:           # v1.48: rechter Arduino: generische Geräteauswahl
        return _Show_Right_Arduino_Dialog()        # v1.48
    fn_return_value = False
    Res = Long()

    Picture = String()

    ArduName = String()
    #---------------------------------------------------------------------------------------------
    #ComPort = P01.val(P01.Cells(M02.SH_VARS_ROW, ComPortColumn))
    ComPort = P01.Cells(M02.SH_VARS_ROW, ComPortColumn)
    IsArduino = True    # 06.03.23: Juergen for better ESP selection
    if F00.port_is_busy(ComPort):
        F00.port_reset(ComPort)
    #if ComPort < 0:
    #    ComPort = - ComPort
    #if ComPort > 255:                       # 03.03.22: Juergen avoid overrun error
    #    ComPort = 0
    if (ComPortColumn == M25.COMPort_COL):
        if M02a.Get_BoardTyp() == M02.HT_ESP32:
            Picture = 'ESP32_Image'
            M08.SetArduName()
            IsArduino = False
        elif M02a.Get_BoardTyp() == M02.HT_PICO:
            Picture = "PICO_Image"
            M08.SetArduName()
            IsArduino = False            
        else:
            Picture = 'LED_Image'
            M08.SetArduName('LED')  # v1.04
    # elif (ComPortColumn == M25.COMPrtR_COL):  # v1.48 (entfallen)
    #     Picture = 'DCC_image'  # v1.48 (entfallen)
    #     M08.SetArduName(M25.Page_ID)  # v1.48 (entfallen)
    elif (ComPortColumn == M25.COMPrtT_COL):
        Picture = 'Tiny_image'
        M08.SetArduName('ISP')
    else:
        P01.MsgBox('Internal Error: Unsupported  ComPortColumn=' + str(ComPortColumn) + ' in \'USB_Port_Dialog()\'', vbCritical, 'Internal Error')
        M30.EndProg()
        
    Text = Replace(M09.Get_Language_Str("Es wird der COM Port überprüft " + "bzw. ausgewählt, an den der #1# angeschlossen ist."), "#1#", M08.GetArduName())
               
    if IsArduino:
        Text = Text + vbCr + vbCr + M09.Get_Language_Str("OK, wenn die LEDs am richtigen Gerät schnell blinken.", False, M09.xlWhole)  # v1.07: Gerät statt Arduino
    elif Picture in ('ESP32_Image', 'PICO_Image'):  # v1.05
        Text = Text + vbCr + vbCr + Replace(M09.Get_Language_Str("OK, wenn die LEDs auf der Hauptplatine des richtigen #1# schnell blinken."), "#1#", M08.GetArduName())  # v1.05
      
    Res, ComPort = Select_Arduino_w_Blinking_LEDs_Dialog(M09.Get_Language_Str("Überprüfung des USB Ports"), M09.Get_Language_Str("Geräteauswahl", False, M09.xlWhole), Text, Picture, IsArduino, M09.Get_Language_Str(' ; A Abbruch; O Ok'), ComPort, MainBoard=(ComPortColumn == M25.COMPort_COL))  # v1.05  # v1.06: Titel Geräteauswahl
    fn_return_value = ( Res == 3 )
    return fn_return_value, ComPort

def USB_Port_Dialog(ComPortColumn):
    fn_return_value = False
    ComPort = Long()
    #----------------------------------------------------------------
    res, ComPort= Show_USB_Port_Dialog(ComPortColumn, ComPort)
    if res:
        #if IsNumeric(ComPort):
        if F00.port_is_available(ComPort):
            #if int(ComPort) > 0:
            fn_return_value = True
        M07.ComPortPage().CellDict[M02.SH_VARS_ROW, ComPortColumn] = ComPort
        P01.ActiveSheet.Redraw_table()
    return fn_return_value

def __Test_USB_Port_Dialog():
    #UT-------------------------------
    ## VB2PY (CheckDirective) VB directive took path 1 on PROG_GENERATOR_PROG
    M25.Make_sure_that_Col_Variables_match()
    USB_Port_Dialog(M25.COMPort_COL)
    #USB_Port_Dialog COMPrtR_COL
    #USB_Port_Dialog COMPrtT_COL  ' Could only be used im the Pattern_COnfigurator

def Detect_Com_Port(RightSide=False, Pic_ID='DCC'):
    fn_return_value = " "#None
    Res = Boolean()

    ComPortColumn = Long()

    ComPort = Long()
    #--------------------------------------------------------------------------------------------------------
    if RightSide:
        ComPortColumn = M25.COMPrtR_COL
    else:
        ComPortColumn = M25.COMPort_COL
    
    #if __Show_USB_Port_Dialog(ComPortColumn, ComPort):
    res, ComPort= Show_USB_Port_Dialog(ComPortColumn, ComPort)
    if res:        
        fn_return_value = ComPort
    return fn_return_value

def __Test_Check_If_Arduino_could_be_programmed_and_set_Board_type():
    BuildOptions = String()

    DeviceSignature = Long()
    #-------------------------------------------------------------------------
    ## VB2PY (CheckDirective) VB directive took path 1 on PATTERN_CONFIG_PROG
    # TinyUniProg
    with_0 = P01.Cells(M02.SH_VARS_ROW, M25.BuildOT_COL)
    if with_0.Value == '':
        with_0.Value = 115200
    Debug.Print(M08.Check_If_Arduino_could_be_programmed_and_set_Board_type(M25.COMPrtT_COL, M08.BuildOT_COL, BuildOptions, DeviceSignature) + ' BuildOptions: ' + BuildOptions)
    
def Test_IsPicoInBootMode():                                                          # 28.11.2025 Juergen
    """Ist ein Pico im Bootmodus (Laufwerk RPI-RP2) angeschlossen? Dann fragen, ob er mit der Start-Firmware (Boards/Heartbeat.uf2) initialisiert werden soll."""  # v1.01
    import time  # v1.01
    if not M08.AskBootPico:
        return
    drive_letters, drive_names, cnt = M30.enum_disk_drives(False)  # v1.01
    for i in range(cnt):  # v1.01
        message = M09.Get_Language_Str("PICO im Bootmodus gefunden\nSoll der PICO mit einer Start-Firmware initialisiert werden?")  # v1.01
        title = M09.Get_Language_Str("Aktualisieren der MobaLedLib")  # v1.01
        if P01.MsgBox(message, vbQuestion + vbYesNo, title) != vbYes:  # v1.01
            M08.AskBootPico = False  # v1.01
            return  # v1.01
        M08.AskBootPico = False                                                       # nur einmal fragen; das Laufwerk verschwindet, wenn der Pico neu startet  # v1.01
        import headless.headless_pico as HP_  # v1.58  # hier, nicht oben: sonst ein Kreis der Importe
        from _web import web_dialogs as wd_  # v1.59
        from _web.web_i18n import tr  # v1.59
        try:  # v1.01
            with wd_.busy_window(tr("Die Start-Firmware wird auf den Pico geschrieben und der Pico neu gestartet. Bitte warten und den Pico nicht abziehen ..."), title):  # v1.59
                before = set(HP_.find_pico_serial_ports())  # v1.59: ein anderer, schon laufender Pico zählt nicht
                HP_.flash_uf2(M08.GetWorkbookPath() + "/Boards/Heartbeat.uf2")  # v1.58  immer picotool, kein Kopieren auf das Laufwerk RPI-RP2  # v1.59
                # time.sleep(3)  # v1.59 (entfallen)
                deadline = time.monotonic() + 20  # v1.59
                while not set(HP_.find_pico_serial_ports()) - before and time.monotonic() < deadline:  # v1.59: warten, bis der Pico neu gestartet hat
                    time.sleep(0.25)  # v1.59
                time.sleep(1)  # v1.59: der neue Anschluss braucht noch einen Moment, bis er sich öffnen lässt
        except RuntimeError as ex:  # v1.52
            P01.MsgBox(M09.Get_Language_Str("Die Start-Firmware konnte nicht geschrieben werden: ") + str(ex), vbCritical, title)  # v1.01
            return  # v1.01
        return  # v1.01

      # Dim DriveLetters() As String, DriveNames() As String
      # Dim cnt As Long, i As Long
      # cnt = EnumDiskDrives(DriveLetters, DriveNames, True)
      # Debug.Print "Anzahl gefundener USB-Laufwerke: " & cnt
      # For i = 0 To cnt - 1
        # Debug.Print "Laufwerk " & DriveLetters(i) & " - " & DriveNames(i)
        # If MsgBox(Get_Language_Str("PICO im Bootmodus gefunden" & vbCr & _
                                 # "Soll der PICO mit einer Start-Firmware initialisiert werden?"), _
                                 # vbQuestion + vbYesNo, Get_Language_Str("Aktualisieren der MobaLedLib")) <> vbYes Then
          # AskBootPico = False
          # Exit Sub
       # End If
       # FileCopy_with_Check DriveLetters(i) & "\", "Heartbeat.uf2", GetWorkbookPath() & "\Boards\Heartbeat.uf2"
       # ' wait until CPU resets
       # Sleep (3000)
      # Next
    # End Sub

# VB2PY (UntranslatedCode) Option Explicit

