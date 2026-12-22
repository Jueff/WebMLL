# Datei-Version: 1.62 (2026-12-22) - M08_ARDUINO.py
# ----------------------------------------------------------------------------------------------
# Name:           M08_ARDUINO.py
# Path:           proggen/M08_ARDUINO.py
# Version:        1.62
# Last Update:    2026-12-22
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.62  2026-12-22  Eigene Programme für einen Nano ohne Blatt (Reiter Sicherungsverteiler PRO): Compile_and_Upload_Source_Project (Fenster Kompilieren und Hochladen, Fehlermeldungen wie beim Programm Generator), Create_PIO_Source_cmd; der gemeinsame Anfang von Create_PIO_Hex_cmd steht jetzt in PIO_Nano_Setup; Show_Build_Failed und Show_Upload_Failed nennen mit Device das Gerät. Zeilen mit '# v1.62'
#   1.61  2026-12-22  Check_Device_Type_For_Sheet: ein in der Geraeteauswahl bestaetigter Identitaetswechsel (M07_COM_Port_New.Is_Foreign_Confirmed) sperrt nicht noch einmal, die Meldung 'Geraetetyp passt nicht zum Blatt' kommt nicht mehr nach der Zustimmung. Zeilen mit '# v1.61'
#   1.60  2026-12-22  Meldung 'Hochladen fehlgeschlagen': antwortet am Anschluss kein ESP32 (esptool: Failed to connect to ESP32), nennt sie zusaetzlich die weiteren ESP32-Anschluesse am PC
#                     und die Taste BOOT (ESP32_Connect_Failed, Upload_Port_From_Output, Other_ESP32_Ports, ESP32_Connect_Hints). Der Ablauf des Hochladens ist unveraendert.
#                     Anlass: Forum 2026-12-22, zwei Geraete mit CP210x, im Blatt stand der falsche Anschluss. Zeilen mit '# v1.60'
#   1.59  2026-12-20 Nano (Classic, Mini) beim Hochladen: der Bootloader am Anschluss (57600 Baud alt, 115200 Baud neu oder Full) wird geprueft und die Board-Option passend gestellt, wenn sie nicht passt. Ein Uno bleibt immer ein Uno. Vorher blieb eine alte Nano-Variante stehen (Mini nach Classic: avrdude 'not in sync'). Zeilen mit '# v1.59'
#   1.58  2026-12-20  OTA-Upload per WLAN: Meldung, espota-Ausgabe und Ergebnis ('OTA-Upload fehlgeschlagen.') bekommen ein Zeilenende. Vorher endete die espota-Ausgabe ohne Zeilenende,
#                     das Protokollfenster hielt die letzte Zeile zurueck und die Fehlerzeile ('Error Uploading') samt Ergebnis fehlte in der Logdatei. Zeilen mit '# v1.58'
#   1.57 2026-12-19 ZZA-Gerätekennung vor LichtMaschinen-Upload prüfen; aktuelle Board-Erkennung bleibt erhalten.
#   1.56  2026-12-19  Geraetetyp-Pruefung vor dem Uebertragen (PR 224, Juergen Winkler): der Typ im Blatt (Nano, ESP32 mit ESP32-S3, Pico) muss zum Geraet am eingetragenen Anschluss passen, sonst wird nichts uebertragen (Check_Device_Type_For_Sheet, Device_Type_Of_Port). Fehlt das Geraet am Anschluss, erscheint die Meldung 'Es ist kein ... angeschlossen' mit Suchen (Geraeteauswahl oeffnen), Weiter und Abbrechen. Ein USB-Seriell-Wandler wie der CH340 gilt als unsicher (auch auf ESP32-Platinen): Blatt ESP32 und gefunden Nano sperrt nicht. Zeilen mit '# v1.56'
#   1.55  2026-12-18  FastLED in der platformio.ini mit Besitzer schreiben (fastled/FastLED@=...). Sonst meldet der Library Manager mehrere FastLED-Pakete (fastled, etidbury, jasonlzt) und bricht ab. Zeilen mit '# v1.55'
#   1.54  2026-12-18  Wird in der Geraeteauswahl beim Hochladen der Typ der LichtMaschine umgestellt (zum Beispiel Blatt fuer Pico, angeschlossen ist ein ESP32), wird die Kopfdatei fuer den neuen Typ neu erzeugt und noch einmal hochgeladen (Board_Changed_Restart, Restart_With_New_Board). Vorher baute PlatformIO die Kopfdatei des alten Typs (FastLED: 'Invalid pin specified'). Erkennt Show_Build_Failed einen Linkerfehler im ESP32-Paket von PlatformIO (undefined reference to esp_bt_controller_mem_release oder btdm_...), steht in der Meldung ein Hinweis, das Paket neu installieren zu lassen (Broken_ESP32_Framework). Zeilen mit '# v1.54'
#   1.53  2026-12-17  Schnelles Update (ESP32/Pico): ist die Konfiguration in der LichtMaschine schon aktuell (zweites Setup uebertragen ohne Aenderung), bleibt das Fenster Kompilieren und Hochladen mindestens 10 s offen und eine Meldung 'Schon übertragen' erscheint fuer 10 s (Show_Already_Current; USB und WLAN). Zeilen mit '# v1.53'
#   1.52  2026-12-15  ESP32-S3 als Untertyp der LichtMaschine Pro: PlatformIO-Umgebungen esp32s3 (Serial am UART-Anschluss) und esp32s3usb (Serial am nativen USB, CDC on boot) in der platformio.ini (Board esp32-s3-devkitc-1, erben von esp32), Wahl ueber BOARD_ESP32S3 und BOARD_ESP32S3_USB (Create_PIO_Build_cmd, PIO_Environment); Dateisystem zuruecksetzen mit dem Chip des Blattes (esptool --chip esp32s3); Block_ESP32S3_USB sperrt das Hochladen am USB-Stecker des ESP32-S3 (der UART-Stecker gilt); die S3-Umgebungen benutzen FastLED 3.10.10 (M02.FASTLED_VERSION_ESP32S3, eigene lib_deps); Adapt_ESP32_Chip_To_Port stellt vor dem Hochladen die Build-Optionen nach dem Chip des Anschlusses ein (USB-ID). Zeilen mit '# v1.52'
#   1.51  2026-12-14  Schneller Upload (nur Konfiguration): scheitert bei passender Firmware nur die Uebertragung (M42.Send_Failed), gibt es eine Meldung und keinen Build des ganzen Programms (USB und WLAN). Zeilen mit '# v1.51'
#   1.50  2026-12-14  Meldung nach einem Fehler beim Kompilieren oder Hochladen: es wird unterschieden, ob das Programm nicht gebaut werden konnte (Meldung mit Anzahl der Fehler und Knopf Fehlerliste anzeigen, Failure_Stage, Build_Error_Lines) oder ob nur das Hochladen scheiterte (Programm war gebaut, Upload_Error_Line); die allgemeine Meldung ohne den Hinweis auf den rechten Arduino ersetzt (Show_Failed_Generic). Die Ausgabe kommt aus Prog_Generator.last_output: _lines war seit web_log 1.16 immer leer, deshalb liefen Upload_Failed_Only_in_Verify, Upload_Failed_Not_In_Sync und Pico_Failed_Unable_To_Connect nie. Zeilen mit '# v1.50' Danach: Fehlerliste beim Kompilieren: rollbarer Dialog (P01.MsgBoxScroll, web_dialogs 1.19) mit allen Fehlerzeilen statt der ersten 12. Die Fehlerliste zeigt die Zeilen mit vollem Pfad der Datei. Zeilen mit '# v1.50'
#   1.49  2026-12-14  Hinweis im Anschluss ueber M07.Force_Port_Dialog (einheitlich *<Anschluss>). Zeilen mit '# v1.49'
#   1.48  2026-12-13  GetShortPath liefert die 8.3-Form von Dateien und Ordnern (Windows-API GetShortPathNameW, vorher unveraendert). PIO_SAC_Shim: pio.cmd enthielt bei einem Benutzerprofil mit Umlaut (ü) den Pfad zu python.exe mit '?' (Datei ASCII), pio.cmd fand python.exe nicht. Jetzt 8.3-Pfad des Ordners; ist er nicht ASCII-sicher, bleibt es bei pio und eine alte pio.cmd wird geloescht (Issue 151, PR 152 von Jueff, Loeschen ergaenzt in 6.27). Zeilen mit '# v1.48'
#   1.47  2026-12-12  Windows 11 Smart App Control blockt pio.exe (unsignierter Starter von pip, WinError 4551). Find_PIO liefert unter Windows eine selbst erzeugte Datei pio.cmd (Ordner mll_bin neben penv\Scripts), die "python.exe -m platformio" aufruft (python.exe ist signiert); der Ordner kommt im PATH nach vorn, die Start-Dateien rufen pio mit call auf. Zeilen mit '# v1.47'
#   1.46  2026-12-03  Issue 112: PlatformIO kannte die Platine nanoatmega328full nicht (UnknownBoard) unter Linux: PlatformIO sucht eigene Platinen im Ordner boards (klein), der Ordner heisst Boards (Windows unterscheidet die Schreibweise nicht). Die platformio.ini nennt jetzt boards_dir = Boards. Zeile mit '# v1.46'
#   1.45  2026-11-30  Pull Request 99 (Jueff, dort 1.44): Raspberry Pi Pico unter Windows: fehlt der USB-Treiber (WinUSB) fuer picotool, steht in der platformio.ini upload_protocol = mbed, und vor dem Hochladen wird der Pico in den Bootmodus versetzt (headless_pico.py boot); der Anwender merkt davon nichts, das Protokoll und die erste Zeile im Fenster nennen die Variante; Pruefung einmal je Programmlauf; nach 'picotool was unable to connect' gilt beim naechsten Mal mbed. Zeilen mit '# v1.44'
#   1.44  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.43  2026-11-27  Rueckfall vom schnellen Upload auf das ganze Programm: das Fenster wird dabei nicht mehr geleert und neu beschrieben (es war kurz leer), der Grund bleibt stehen; geleert wird nur, wenn der schnelle Weg nicht versucht wurde (M42.Fallback_Text leer). Zeilen mit '# v1.43'
#   1.42  2026-11-27  Rueckfall vom schnellen Upload auf das ganze Programm: der Grund (M42.Fallback_Text) wird an start_ARDUINO_program_cmd (preface) uebergeben und bleibt im Fenster sichtbar, auch wenn es geleert wird. Zeilen mit '# v1.42'
#   1.41  2026-11-27  Die Datei fuer den DCC Arduino enthaelt immer #define USE_SPI_SLAVE 0 (SPI wird nicht mehr unterstuetzt, Blatteinstellung USE_SPI_Communication entfaellt). Zeilen mit '# v1.41'
#   1.40  2026-11-27  Setup uebertragen mit schnellem Upload (M42): ist schon im EFFECT Mode mit demselben Anschluss verbunden, bleibt die Verbindung bestehen (Shared, M42.Reuse_Connection) statt sie zu schliessen und neu zu oeffnen. Zeilen mit '# v1.40'
#   1.39  2026-11-26  Kompilieren und Hochladen: Abbrechen in der Geraeteauswahl schliesst auch das Fenster Kompilieren und Hochladen sofort. Zeilen mit '# v1.39'
#   1.38  2026-11-26  Setup uebertragen per USB: Abbrechen in der Geraeteauswahl schliesst auch das Fenster der Uebertragung sofort (kein Fehlertext 'kein USB-Anschluss gewaehlt'). Zeilen mit '# v1.38'
#   1.37  2026-11-26  Release MobaLedLib 3.6.0: platformio.ini nennt die Bibliothek mit M02.Lib_Version_Nr (3.6.0) statt fest 3.5.0, passend zur library.properties
#   1.36  2026-11-25  Pull Request 71 (Juergen, Issue 70): Pico: Hat sich der COM Port nach dem Hochladen geaendert (Neustart), wird der neue Port ins Blatt eingetragen (__Write_Back_New_ComPort; Markierung '*' bleibt). Zeilen mit '# v1.36'
#   1.35  2026-11-25  Bibliothek MobaLedLib bei file://: veraltete Kopie in .pio/libdeps (PlatformIO nimmt sie bei gleicher Version 3.5.0 weiter) wird geloescht, wenn die src-Dateien von libraries/MobaLedLib abweichen (Refresh_Lib_Copy; Pico: showColor fehlte, Log von Harold)
#   1.34  2026-11-24  Identify (Jürgen Winkler, Pull Request 61): Pico: Seriennummer und Location des Anschlusses vor dem Hochladen ermitteln und an M42.After_Full_Flash geben (der Anschluss kann nach dem Neustart einen anderen Namen haben). Zeilen mit '# v1.34'
#   1.33  2026-11-24  Ensure_Git: fehlt git beim Uebersetzen fuer ESP32 oder Pico, bietet das Programm die Installation an (auch im Anfaenger Modus)
#   1.32  2026-11-24  ESP32: Nach dem vollstaendigen Hochladen per USB wird die Dateisystem-Partition (LittleFS) geloescht, bevor die Konfiguration kommt (Absturzschleife 'lfs_fs_grow_ assert failed' bei altem Dateisystem anderer Groesse)
#   1.31  2026-11-23  ESP32-Setup per USB: Der eingetragene Anschluss wird vor dem langen Build geprueft (M07.Ensure_Existing_USB_Port), sonst Meldung statt 'port doesn't exist' nach dem Build
#   1.30  2026-11-23  ESP32-Setup: statische IP-Adresse statt DHCP (network_settings), die Netzwerkwerte gehoeren zum Firmware-Schluessel
#   1.29  2026-11-22  ESP32-Setup nutzt dynamische Konfiguration auch ueber WLAN; nach OTA Konfiguration nachsenden
#   1.00  2026-10-12  Stand der Umstellung (nicht erfasst)
#   1.01  2026-10-20  ESP32: Hinweis auf die Taste BOOT in der Meldung vor dem Hochladen (Create_Cmd_file)
#   1.02  2026-10-26  Entwickler: PlatformIO (Create_PIO_Build_cmd, platformio.ini, Start_Arduino.cmd); Claude: PlatformIO auch fuer Linux, macOS und Raspberry Pi (Ordner bin statt Scripts, Find_PIO, PIO_Version), PATH nur einmal ergaenzt, verstaendliche Meldung wenn pio fehlt, platformio.ini wird beim Hochladen mit PlatformIO mit den aktuellen Einstellungen geschrieben
#   1.03  2026-10-26  PlatformIO unter Linux: pipx-Installation (~/.local/bin) wird gefunden, Installationshinweis je System, Hinweis und Einrichtung der udev-Regel fuer den Raspberry Pi Pico (picotool: unable to connect)
#   1.04  2026-10-27  Pico oder ESP32 eingestellt, am Anschluss haengt ein Arduino Nano: statt der Fehlermeldung 'kein PICO angeschlossen' wird angeboten, das Board auf Arduino Nano umzustellen
#   1.05  2026-10-28  Git_Installed, Git_Script, Setup_Git: git unter Linux mit pkexec installieren
#   1.06  2026-11-01  Git_Installed und Setup_Git auch fuer Windows und macOS (headless_git)
#   1.07  2026-11-01  PIO_Cache_Plan und PIO_Cache_Clean: Zwischenspeicher von PlatformIO loeschen; PIO_Projects merkt die Projekte, deren platformio.ini geschrieben wurde
#   1.08  2026-11-03  platformio.ini: Umgebung pico bekommt die benutzten Extensions (lib_deps), sonst fehlte ihr Header beim Uebersetzen fuer den Pico
#   1.09  2026-11-03  Prog. Installieren (DCC, Selectrix, LNet ARDUINO) mit PlatformIO: die fertige .hex-Datei aus libraries/MobaLedLib/firmware hochladen (pio run -t nobuild -t upload) statt die Quelldateien zu uebersetzen
#   1.10  2026-11-03  Compile_and_Upload_Prog_to_Arduino gibt nach erfolgreichem Hochladen True zurueck (wie im VBA-Original)
#   1.11  2026-11-03  Show_Hex_Missing: die Meldung 'fertig uebersetzte Datei fehlt' als eigene Funktion (auch fuer den schnellen Bootloader)
#   1.12  2026-11-03  StepTitle und Ueberschrift 'fertig uebersetzte Datei wird hochgeladen' statt 'Kompilieren und Hochladen gestartet ... Kaffee' beim Hochladen einer .hex-Datei
#   1.13  2026-11-10  Hochladen mit der ARDUINO IDE: Scheitert nur das Zuruecklesen des Speichers (Pruefung nach dem Schreiben: avrdude stk500_paged_load, failed to read all of flash memory), sagt die Meldung das ausdruecklich und nennt die Hilfen (Upload_Failed_Only_in_Verify); sonst unveraendert
#   1.14  2026-11-11  Pruefung des Arduino: eigene Meldung bei -2/-3 (Anschluss nicht ansprechbar) statt 'von einem anderen Programm benutzt'; das Board wird nur noch automatisch umgestellt, wenn die Einstellung DetectBootloader an ist (oder bei ESP32), mit Hinweis; Hochladen: Meldung 'Keine Antwort' bei stk500_getsync/not in sync (Upload_Failed_Not_In_Sync); Meldung 'Pruefung fehlgeschlagen' nennt beide Bootloader-Einstellungen
#   1.15  2026-11-12  Excel-Programm 3.5.0L3: Support fuer den Arduino Nano Every (ATmega4809) entfernt (Jürgen, 09.11.26); Pruefung des gewaehlten Anschlusses mit dem Board-Typ des Blatts (Check_If_Port_is_Available(_And_Get_Name)(Port, Board-Typ) wie im Excel-Programm)
#   1.16  2026-11-12  Excel-Programm 3.5.0L3: platformio.ini: die Bibliothek MobaLedLib wird mit symlink:// verknuepft statt kopiert (file://), wenn der Rechner symbolische Verknuepfungen erlaubt (Lib_Link_Scheme, sonst wie bisher file://); Write_PIO_Extension einmal im Abschnitt [env] statt in jedem Abschnitt (damit auch fuer den Pico); WriteGenButtonReleaseDefine: Text plus Zahl (TypeError bei GEN_BUTTON_RELEASE_COM 2 oder 3) behoben
#   1.17  2026-11-12  Einstellung 'Test ARDUINO Programm Creation' (ARDUINOTest): Die Fragen nach jedem Schritt kommen jetzt als Web-Dialog (P01.MsgBox) statt tk.messagebox (ohne Tk lieferte askyesno immer Nein: 'Headerfileerstellung abgebrochen - Die Headerdatei wurde nicht geschrieben', Windows 11, Log des Testers)
#   1.18  2026-11-14  Dialog 'Fehler bei der Ueberpruefung des angeschlossenen Arduino': Knoepfe Suchen / Weiter / Abbrechen (P01.MsgBoxLabelled), Text angepasst
#   1.19  2026-11-14  Write_PIO_Project und PlatformIO-Projekt fuer OTA (Beitrag von moosbewohner, Pull Request 11)
#   1.20  2026-11-15  Simulator-Betriebsart ueber M39.Get_Sim_Mode
#   1.21  2026-11-17  Pruefung vor dem Hochladen: das gespeicherte Flag 'AutoDet' wird nicht mehr ausgewertet (kein automatisches Umstellen des Boards mehr; das Board wird mit dem Knopf 'Board und USB Port erkennen' eingestellt)
#   1.22  2026-11-18  ESP32-Setup-Upload mit USB- und WLAN-Auswahl (Beitrag von moosbewohner, Pull Request 11)
#   1.23  2026-11-19  Nano-Untertyp nach der Bootloader-Pruefung: Firmware-Version und Signatur aus M07.Get_Last_Detect_Info (Issue 14)
#   1.24  2026-11-19  Last_Upload: merkt, ob das Hochladen der Lichtmaschine geklappt hat und ob per WLAN (Verbinden nach dem Hochladen, Issue 20)
#   1.25  2026-11-19  ESP32/Pico: Konfiguration getrennt von der Firmware (M42_Dyn_Config): nur die Konfiguration uebertragen, wenn die Firmware im Geraet passt; nach einem vollstaendigen Hochladen die Konfiguration nachschicken; LittleFS-Groesse fuer den Pico
#   1.26  2026-11-19  Schneller Weg (M42): Beim Rueckfall auf das ganze Programm bleibt die Begruendung im Ausgabefenster stehen (Fenster wird nicht geleert)
#   1.27  2026-11-20  Issue 50: ESP32-Setup per USB (Compile_and_Upload_ESP32_Setup): Anschluss wird vor dem Build mit Check_USB_Port_with_Dialog geprueft (aktive Verbindung uebernehmen oder Dialog), Anschluss danach neu aus der Tabelle gelesen
#   1.28  2026-11-21  Version 4.67: Hilfetexte nennen Hardware Optionen (vorher Optionen Werkzeuge)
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

import time
import platform
import logging  # v1.13
import re  # v1.14

upload_logger = logging.getLogger("webmobaledlib.arduino")  # v1.13: dasselbe Protokoll wie das Fenster Kompilieren und Hochladen

# fromx proggen.M02_Public import *
# fromx proggen.M06_Write_Header_LED2Var import *
# fromx proggen.M06_Write_Header_Sound import *
# fromx proggen.M06_Write_Header_SW import *
# fromx proggen.M09_Language import *
# fromx proggen.M09_Select_Macro import *
# fromx proggen.M20_PageEvents_a_Functions import *
# fromx proggen.M25_Columns import *
# fromx proggen.M28_Diverse import *
# fromx proggen.M30_Tools import *

# fromx proggen.M80_Create_Multiplexer import *


import proggen.M02_Public as M02
import proggen.M02a_Public as M02a
#import proggen.M02_Scripting as Scripting
#import proggen.M03_Dialog as M03
#import proggen.M06_Write_Header_LED2Var as M06LED
#import proggen.M06_Write_Header_Sound as M06Sound
#import proggen.M06_Write_Header_SW as M06SW
import proggen.M06_Write_Header as M06
import proggen.M07_COM_Port as M07
import proggen.M08_Fast_ARDUINO as M08FA
import proggen.M09_Language as M09
#import proggen.M09_Select_Macro as M09SM
#import proggen.M09_SelectMacro_Treeview as M09SMT
#import proggen.M10_Par_Description as M10
#import proggen.M20_PageEvents_a_Functions as M20
import proggen.M25_Columns as M25
import proggen.M27_Sheet_Icons as M27
import proggen.M28_Diverse as M28
import proggen.M30_Tools as M30
#import proggen.M31_Sound as M31
import proggen.M37_Inst_Libraries as M37
import proggen.M38_Extensions as M38
import proggen.M39_Simulator as M39
import proggen.M40_ShellandWait as M40
import proggen.M42_Dyn_Config as M42  # v1.25
import headless.headless_dyn_config as DC  # für Pico serial/location Ermittlung  # v1.34
import serial_transport as ST  # Testordner: eine Quelle der Anschlussliste (list_com_ports)
#import proggen.M60_CheckColors as M60
#import proggen.M70_Exp_Libraries as M70
#import proggen.M80_Create_Multiplexer as M80
import proggen.M98_Onedrive as M98
import proggen.M06_Write_MLLConfig as M06cfg

#import proggen.D08_Select_COM_Port_Userform as D08

import  proggen.F00_mainbuttons as F00

import ExcelAPI.XLA_Application as P01

import mlpyproggen.Prog_Generator as PG

import tkinter as tk

""" Die MobaLedLib wird nur dann Installiert wenn sie nicht vorhanden ist
 - Das Excel sheet würde sich selber überschreiben
 Comma separeted list of libraries (Case sensitive => check the library.property file
 The MCP_CAN lib can't be installed from the IDE because
  - it's not available in the library manager
  - the debug mode is enabled in the version on GitHub
 => It's included to the program directory

# VB2PY (CheckDirective) VB directive took path 1 on OLD_LIB_CHECK

"""
#Public Enum ActionOnBreak
IgnoreBreak = 0
AbandonWait = 1
PromptUser = 2
#End Enum
Start_Compile_Time = 0

AskBootPico = False
ArduName = ""

import os
import platform
import shutil  # v1.02
import tempfile  # v1.16
import subprocess  # v1.02
import sys  # v1.03
from pathlib import Path

def get_appdata_dir(appname):
    system = platform.system()

    if system == "Windows":
        base = os.getenv("APPDATA")
    elif system == "Darwin":  # macOS
        base = os.path.expanduser("~/Library/Application Support")
    else:  # Linux etc.
        base = os.path.expanduser("~/.local/share")

    return str(Path(base) / appname)


def SetArduName(CommunicationType = ""):
#---------------------------------------------
    global ArduName
    if M02a.Get_BoardTyp() == M02.HT_ESP32:
        ArduName = "ESP32"
    elif M02a.Get_BoardTyp() == M02.HT_PICO:
        ArduName = "PICO"
    elif M02a.Get_BoardTyp() == M02.HT_AM328:
        ArduName = CommunicationType + " Arduino"
    else:
        ArduName = "?"

def GetArduName():
    
    if ArduName == "":
        SetArduName()
    _fn_return_value = ArduName
    return _fn_return_value

def Use_Excel_Console():
    #---------------------------------------------
    fn_return_value = M28.Get_Bool_Config_Var('Use_Excel_Console')
    return fn_return_value

def LEDNr_Display_Type():
    #---------------------------------------------
    fn_return_value = M28.Get_Num_Config_Var('LEDNr_Display_Type')
    return fn_return_value

def Test_Cmd_Admin():
    #Shell('cmd runas /user:Administrator cmd /c')
    pass

def Find_ArduinoExe(data=False):
    private_startfile=PG.get_global_controller().getConfigData("startcmdcb")
    
    system_platform = platform.platform()
    Dirs = ""
    ARDUINO_EXE = ""
    
    if not "Windows" in system_platform:
        private_startfile = True
        
    if private_startfile == True:
        filename = PG.get_global_controller().getConfigData("startcmd_filename")
        Dirs=filename
        #logging.debug("Find ARDUINO exe - Individual Filename: %s",filename)
        if filename == " " or filename == "":
            filename = "No Filename provided"
        logging.debug("Find ARDUINO EXE - Platform: %s",platform.platform())
        
        macos = "macOS" in system_platform
        macos_fileending = "/Contents/MacOS/Arduino" 
        if macos:
            logging.debug("This is a MAC")
            if not filename.endswith(macos_fileending):
                filename = filename + "/Contents/MacOS/Arduino"
        
        if os.path.isfile(filename):
            logging.debug("Find ARDUINO exe - Individual Filename: %s",filename)
            if data and macos:
                filename=filename.replace("/MacOS/Arduino", "/Java/")
            return filename
        else:
            logging.debug("Find ARDUINO exe - No Filename provided")
            return ""
    else:
    
        ARDUINO_EXE = 'arduino_debug.exe'
    
        Dirs = '  C:\\Program Files (x86)\\Arduino\\' + ARDUINO_EXE + vbCr + '  C:\\Program Files\\Arduino\\' + ARDUINO_EXE
    
        FileName = Variant()
        #-------------------------------------------
        for FileName in Split(Dirs, vbCr):
            FileName = Trim(FileName)
            if Dir(FileName) != '':
                fn_return_value = FileName
                logging.debug("Find ARDUINO exe - Individual Filename: %s",FileName)
                return fn_return_value
    
    if P01.MsgBox(M09.Get_Language_Str('Fehler: Die Arduino Entwicklungsumgebung ist nicht oder nicht im Standard Verzeichnis installiert.' + 
                                       vbCr + 'Das Programm muss abhängig vom Betriebssystem hier installiert sein:') + vbCr + Dirs + vbCr + vbCr +
                  M09.Get_Language_Str('Achtung: Die \'App\' Version der Arduino IDE wird nicht unterstützt. ' + vbCr + 'Es muss die \'Windows Installer, for Windows XP and up\' Version installiert werden.') +
                                       vbCr + vbCr +
                                       'Auf der ARDUINO Einstellungsseite kann ein individueller Pfad zur ARDUINO-IDE <arduino_debug.exe> eingestellt werden.', 
                  vbCritical + vbYesNo, M09.Get_Language_Str('Fehler: \'') + ARDUINO_EXE + M09.Get_Language_Str('\' nicht gefunden')) == vbYes:
        logging.debug("Find ARDUINO exe - ARDUINO.Exe not found")
        #*HL Shell('Explorer "https://www.arduino.cc/en/main/software"')
    
    #M30.EndProg()
    return "" #fn_return_value

def SafeChDriveAndDir(path):
    _fn_return_value = False
    # 18.01.24: Jürgen
    if Left(path, 1) == '\\':
        P01.MsgBox(M09.Get_Language_Str('Netzwerkpfade werden nicht unterstützt! Das Programm muss auf einem lokalen Laufwerk ausgeführt werden. ' + 'Bitte beachten sie die Installationsanleitung.') + vbCrLf + vbCrLf + path, vbCritical, M09.Get_Language_Str('Benutzerfehler'))
        # 18.01.24:
        sys.exit(0)
    P01.ChDrive(path)
    ChDir(path)
    return _fn_return_value

def GetWorkbookPath():
    _fn_return_value = None
    # 06.02.23: Jürgen
    _fn_return_value = M98.GetLocalPath(PG.ThisWorkbook.Path)
    return _fn_return_value

def GetShortPath(Path):
    #fso = FileSystemObject()
    #-----------------------------------------------------
    fn_return_value = ""
    if Path == '':
        return fn_return_value
    #Add a reference to Microsoft Scripting Runtime
    # if fso is None:
    #     fso = FileSystemObject()
    #If the path is a file - Output the full path in 8.3 format
    #if fso.FileExists(Path):
    if os.path.isfile(Path):
        #*HLfn_return_value = fso.GetFile(Path).ShortPath
        fn_return_value = _Short_Path_API(Path)  # v1.48: 8.3-Form ueber die Windows-API (vorher unveraendert)
        return fn_return_value
    #If the path is a folder - Output the full path in 8.3 format
    #if fso.FolderExists(Path):
    if os.path.isdir(Path):
        #*HLfn_return_value = fso.GetFolder(Path).ShortPath
        fn_return_value = _Short_Path_API(Path)  # v1.48: 8.3-Form ueber die Windows-API (vorher unveraendert)
        return fn_return_value
    P01.MsgBox('Internal error: \'GetShortPath()\' was called with the invalid path: \'' + Path + '\'', vbCritical, 'Internal error')
    M30.EndProg()
    return fn_return_value

def Create_Start_Sub(BoardName, ResultName, ComPort, BuildOptions, InoName, SrcDir, CPUType):
    fp = Integer()

    Name = String()

    FindStr = String()

    CMD_Name = String()

    i = int()
    #---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    fn_return_value = ""
    
    if BoardName == M02.HT_PICO:
        Board_Version = M37.Get_Lib_Version('rp2040:rp2040')
        if Board_Version == '':
            P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + '  \'' + 'Raspberry Pico Board' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
            return fn_return_value
        if Board_Version != M37.Get_Required_Version('rp2040:rp2040'):
            P01.MsgBox(M09.Get_Language_Str('Fehler: Die notwendige Version der Arduino Erweiterung ist nicht installiert:') + '  \'' + 'Raspberry Pi Pico/RP2040 Board' + Get_Required_Version("rp2040:rp2040") + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
            return fn_return_value
        # else:
            # # patch PicoFastLed.cpp
            # if Dir(SrcDir + "patch/PicoFastLED.cpp") != '':
                # shutil.copyfile(SrcDir + "patch/PicoFastLED.cpp", M02.Sketchbook_Path + '/libraries/MobaLedLib/src/PicoFastLED.cpp', )
            
        
    CMD_Name = 'Start_' + BoardName + '_Sub.cmd'
    fp = FreeFile()
    Name = SrcDir + CMD_Name
    # VB2PY (UntranslatedCode) On Error GoTo WriteError
    try:
        VBFiles.openFile(fp, Name, 'w') 
        VBFiles.writeText(fp, '@ECHO OFF', '\n')
        VBFiles.writeText(fp, 'REM This file was generated by \'' + PG.ThisWorkbook.Name + '\'  ' + Time, '\n')
        if M30.Win10_or_newer():
        # 20.06.20: The find command dosn't work with this code page at Win7 for some reasons. It waits endless ?!?
            VBFiles.writeText(fp, 'CHCP 65001 >NUL', '\n')
        # change the code page to show the correct german umlauts (ä,ö,ü, ...)
        VBFiles.writeText(fp, '', '\n')
        
        if M28.Get_Bool_Config_Var("Use_PlatformIO") == False:
            FindStr = ' 2>&1 | find /v "Set log4j store directory" | find /v " StatusLogger " | find /v "serial.SerialDiscovery"'
        # Used "find /v" to hide unwanted debug messages
        # 23.07.20:
            #*** 14.07.20: Faster way to compile from Jürgen (10 sec instead of 22 sec) ***
            # Create_PrivateBuild_cmd_if_missing SrcDir                           ' 28.10.20: Jürgen: Disabled
            if True == M28.Get_Bool_Config_Var('Fast_Build_and_Upload'):
                Debug.Print("Fast Build and Upload")
                OptParts = Split(BuildOptions, ' ')
                if UBound(OptParts) >= 1:
                    BuildOptOnly=""
                    if OptParts(0) == '--board':
                        BuildOptOnly = OptParts(1)
                    elif OptParts(1) == '--board':
                        BuildOptOnly = OptParts(2)
                    if BuildOptOnly!="":
                        if InStr(BuildOptions, M02.BOARD_NANO_OLD) or InStr(BuildOptions, M02.BOARD_UNO_NORM) > 0:
                            BaudRate = '57600'
                        else:
                            BaudRate = '115200'
                        CommandStr = '"' + M30.FilePath(Find_ArduinoExe()) + '" "' + InoName + '" ' + ComPort + ' "' + BuildOptOnly + '" ' + BaudRate + '  "' + GetShortPath(M30.DelLast(M02a.Get_Ardu_LibDir())) + '" ' + CPUType
                        CommandStr = CommandStr + " %*"      # 19.12.21: Jürgen: Added noflash option
                        VBFiles.writeText(fp, 'if not exist MyPrivateBuildScript.cmd (', '\n')
                        VBFiles.writeText(fp, '  REM embedded Fast Build and Upload', '\n')
                        VBFiles.writeText(fp, '  call :build ' + CommandStr, '\n')
                        VBFiles.writeText(fp, ') else (', '\n')
                        VBFiles.writeText(fp, '  REM user defined Build and Upload', '\n')
                        VBFiles.writeText(fp, '  call MyPrivateBuildScript.cmd ' + CommandStr, '\n')
                        VBFiles.writeText(fp, ')', '\n')
                        #CommandStr = "call privateBuild.cmd """ & FilePath(Find_ArduinoExe) & """ """ & InoName & """ " & ComPort & " """ & BuildOptOnly & """ " & BaudRate & "  """ & DelLast(Get_Ardu_LibDir()) & """"
                        FindStr = ''
            else:
                ## VB2PY (CheckDirective) VB directive took path 1 on 1
                # Use a separate Build directory. => Speed up 12 sec instead of 18
                BuildDir = Replace(Environ('APPDATA'), 'Roaming', '') + 'Arduino_Build_' + Replace(InoName, '.ino', '')
                BuildDirForScript = '%APPDATA%\\..\\' + 'Arduino_Build_' + Replace(InoName, '.ino', '')
                # to avoid nonprintables
                if P01.Dir(BuildDir + '\\.') == '':
                    # VB2PY (UntranslatedCode) On Error Resume Next
                    # In case the directory is created but empty
                    MkDir(BuildDir)
                    # VB2PY (UntranslatedCode) On Error GoTo 0
                    BuildDirForScript = '%APPDATA%\\..\\' + 'Arduino_Build_' + Replace(InoName, '.ino', '')
                    #Debug.Print "BuildDir='" & BuildDir & "'"
                # Other options:  --verbose-build --verbose-upload"
                #   Boards  see: C:\Program Files (x86)\Arduino\hardware\arduino\avr\boards.txt
                #   New Bootloader: nano.menu.cpu.atmega328=ATmega328P
                CommandStr = '"' + Find_ArduinoExe() + '" "' + InoName + '" --upload --port ' + ComPort + ' ' + BuildOptions
                if BuildDirForScript != '':
                    CommandStr = CommandStr + ' --pref build.path="' + BuildDirForScript + '"' + ' --preserve-temp-files'
                VBFiles.writeText(fp, CommandStr, '\n')
            
            VBFiles.writeText(fp, 'IF ERRORLEVEL 1 ECHO Start_Arduino_Result: %ERRORLEVEL% > "' + ResultName + '"', '\n')
            VBFiles.writeText(fp, 'goto :eof', '\n')
            #for i in vbForRange(1, 100):
            #    VBFiles.writeText(fp, '', '\n') # generate empty lines to hide the following to courious people (Jürgen)
            VBFiles.writeText(fp, ':build', '\n')
            M08FA.Create_Build(BoardName, fp) # M08_Fast_ARDUINO
        else:
            __Environment = 'nano_new'
            OptParts = Split(BuildOptions, ' ')
            if UBound(OptParts) >= 1:
                if OptParts(0) == '--board':
                    BuildOptOnly = OptParts(1)
                    if InStr(BuildOptions, M02.BOARD_NANO_OLD):
                        __Environment = 'nano_old'
                    elif InStr(BuildOptions, M02.BOARD_NANO_FULL):
                        __Environment = 'nano_full'
                    elif InStr(BuildOptions, M02.BOARD_PICO):
                        __Environment = "pico"                        
            __Create_PIO_Build(fp, __Environment, ResultName, ComPort, SrcDir)            
        # 13.02.22: Juergen
        VBFiles.closeFile(fp)
        # VB2PY (UntranslatedCode) On Error GoTo 0
        fn_return_value = 'Call ' + CMD_Name + ' ' + FindStr
        return fn_return_value
    except BaseException as e:
        Debug.Print("Create_Start_Sub-Exception")
        Debug.Print(e)
        VBFiles.closeFile(fp)
        P01.MsgBox(M09.Get_Language_Str('Fehler beim schreiben der Datei \'') + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der Arduino Start Datei'))
        return fn_return_value

def Create_PIO_Build_cmd(ResultName, ComPort, BuildOptions, InoName, Mode, SrcDir, CPUType):
    __Environment = 'nano_new'
    OptParts = Split(BuildOptions, ' ')
    if UBound(OptParts) >= 1:
        if OptParts(0) == '--board':
            BuildOptOnly = OptParts(1)
            if InStr(BuildOptions, M02.BOARD_NANO_OLD):
                __Environment = 'nano_old'
            elif InStr(BuildOptions, M02.BOARD_NANO_FULL):
                __Environment = 'nano_full'
            elif InStr(BuildOptions, M02.BOARD_PICO):
                __Environment = "pico"
            elif M02.Is_ESP32S3_USB(BuildOptions):  # v1.52
                __Environment = "esp32s3usb"  # v1.52
            elif M02.Is_ESP32S3(BuildOptions):  # v1.52
                __Environment = "esp32s3"  # v1.52
            elif InStr(BuildOptions, M02.BOARD_ESP32) or 'esp32' in str(BuildOptions).lower():  # v1.52: auch eine S3-Option ohne die Einstellung ESP32-S3 Unterstuetzung
                __Environment = "esp32"                
    if __Environment == 'pico' and not Pico_Udev_Ok():  # v1.03
        if P01.MsgBox(__Pico_Udev_Message(), vbQuestion + vbYesNo + vbDefaultButton2, 'PlatformIO') != vbYes:  # v1.03
            return ''  # v1.03
    # if __Environment in ('pico', 'esp32') and not Ensure_Git(__Environment):  # v1.33  # v1.52 (entfallen)
    if __Environment in ('pico', 'esp32', 'esp32s3', 'esp32s3usb') and not Ensure_Git(__Environment):  # v1.33  # v1.52: PlatformIO braucht git fuer diese Platinen
        return ''  # v1.33
    # cmd = __Create_PIO_Build_cmd(__Environment, ResultName, ComPort, SrcDir)  # v1.44 (entfallen)
    Mbed = (__Environment == 'pico' and Pico_Use_Mbed())  # v1.44
    cmd = __Create_PIO_Build_cmd(__Environment, ResultName, ComPort, SrcDir, Mbed=Mbed)  # v1.44
    if cmd != '' and __Environment == 'pico':                                              # das Fenster Kompilieren und Hochladen zeigt zuerst, mit welcher Variante hochgeladen wird  # v1.44
        cmd = 'echo ' + Pico_Variant_Text(Mbed) + ' && ' + cmd  # v1.44
    return cmd
    

def PIO_Environment(BuildOptions):  # v1.09
    # Umgebung der platformio.ini zur Platine der Auswahl (BuildOptions: --board arduino:avr:nano:cpu=...); wie in Create_PIO_Build_cmd
    Environment = 'nano_new'  # v1.09
    OptParts = Split(BuildOptions, ' ')  # v1.09
    if UBound(OptParts) >= 1:  # v1.09
        if OptParts(0) == '--board':  # v1.09
            if InStr(BuildOptions, M02.BOARD_NANO_OLD):  # v1.09
                Environment = 'nano_old'  # v1.09
            elif InStr(BuildOptions, M02.BOARD_NANO_FULL):  # v1.09
                Environment = 'nano_full'  # v1.09
            elif InStr(BuildOptions, M02.BOARD_PICO):  # v1.09
                Environment = "pico"  # v1.09
            elif M02.Is_ESP32S3_USB(BuildOptions):  # v1.52
                Environment = "esp32s3usb"  # v1.52
            elif M02.Is_ESP32S3(BuildOptions):  # v1.52
                Environment = "esp32s3"  # v1.52
            elif InStr(BuildOptions, M02.BOARD_ESP32) or 'esp32' in str(BuildOptions).lower():  # v1.52
                Environment = "esp32"  # v1.09
    return Environment  # v1.09


def Right_Arduino_Hex(InoName):  # v1.09
    # Die fertig uebersetzte Datei (.hex) zum Programm des rechten Arduino (DCC, Selectrix, LNet): gleicher Name wie die Quelldatei, Ordner libraries/MobaLedLib/firmware
    # (unter dem Sketchbook-Pfad, bei PlatformIO der Python-Ordner), sonst der Ordner fuer fertige Firmware. '' wenn es sie nicht gibt.
    import headless.headless_hex_upload as HX  # v1.09
    return HX.find_hex(InoName, Right_Arduino_Hex_Dirs())  # v1.09


def Show_Hex_Missing(InoName):  # v1.11
    # Meldung: die fertig uebersetzte Datei (.hex) zum Programm fehlt (Name der Datei und die Ordner, in denen gesucht wurde)
    P01.MsgBox(Replace(M09.Get_Language_Str('Die fertig übersetzte Datei #1# wurde nicht gefunden.'), '#1#', Replace(InoName, '.ino', '.hex')) + vbCr + vbCr + M09.Get_Language_Str('Mit PlatformIO werden die fertigen Programme (.hex) hochgeladen, die Quelldateien werden nicht übersetzt. Die Datei muss in einem dieser Ordner liegen:') + vbCr + vbCr + Join(Right_Arduino_Hex_Dirs(), vbCr), vbCritical, M09.Get_Language_Str('Datei nicht gefunden'))  # v1.11


def Right_Arduino_Hex_Dirs():  # v1.09
    import headless.headless_hex_upload as HX  # v1.09
    return HX.firmware_dirs(M02a.Get_Sketchbook_Path(), M02a.Get_FirmwareDir())  # v1.09


def PIO_Nano_Setup(BuildOptions):  # v1.62
    # Gemeinsamer Anfang der PlatformIO-Befehle für einen Nano: pio finden und in den PATH, Benutzerprofil (Kurzform), Umgebung und Platinenordner. Rückgabe (HX, Environment, BoardsDir) oder None (PlatformIO fehlt, die Meldung ist gezeigt)
    import headless.headless_hex_upload as HX  # v1.62
    pio = Find_PIO()  # v1.62
    if pio == '':  # v1.62
        P01.MsgBox(__PIO_Missing_Message(), vbCritical, 'PlatformIO')  # v1.62
        return None  # v1.62
    PIO_Add_To_Path(pio)  # v1.62
    if os.name == 'nt':  # v1.62
        os.environ[M02.Env_USERPROFILE] = GetShortPath(Environ(M02.Env_USERPROFILE))  # v1.62
    Environment = PIO_Environment(BuildOptions)  # v1.62
    if Environment not in HX.BOARDS:                                                      # Pico und ESP32 haben keinen Nano  # v1.62
        Environment = HX.DEFAULT_ENV  # v1.62
    BoardsDir = None  # v1.62
    if Environment == 'nano_full':                                                        # die eigene Platine Boards/nanoatmega328full.json im Python-Ordner  # v1.62
        BoardsDir = HX._ci_child(M02a.Get_Project_Dir(), 'Boards') or None  # v1.62
    return HX, Environment, BoardsDir  # v1.62


def Create_PIO_Source_cmd(Name, SourceDir, Generated, LibDeps, ComPort, BuildOptions):  # v1.62
    # PlatformIO: ein eigenes Programm für einen Nano übersetzen und hochladen (Projekt aus SourceDir und den erzeugten Dateien Generated, Bibliotheken LibDeps); '' wenn PlatformIO fehlt
    Setup = PIO_Nano_Setup(BuildOptions)  # v1.62
    if Setup is None:  # v1.62
        return ''  # v1.62
    HX, Environment, BoardsDir = Setup  # v1.62
    Folder = 'webmobaledlib_' + re.sub(r'[^A-Za-z0-9]+', '_', str(Name)).strip('_')  # v1.62: Ordnername ohne Leer- und Sonderzeichen
    Tag = re.sub(r'[^a-z0-9]+', '_', str(Name).lower()).strip('_')  # v1.62: eigener Umgebungsname (nano_new_<name>): eigene Bibliotheken und eigener Build, auch wenn PLATFORMIO_WORKSPACE_DIR alle Projekte in einen Ordner legt
    Root = HX.prepare_source_project(Folder, SourceDir, Generated, Environment, LibDeps, BoardsDir, None, Tag)  # v1.62
    if os.name == 'nt':  # v1.62: Umlaut im Benutzerprofil (Issue 151): die Kurzform, wenn sie reines ASCII ist
        Short = GetShortPath(Root)  # v1.62
        if str(Short).isascii():  # v1.62
            Root = Short  # v1.62
    return HX.build_command(Environment, Root, ComPort, Tag)  # v1.62


def Create_PIO_Hex_cmd(ResultName, ComPort, BuildOptions, HexFile):  # v1.09
    # PlatformIO: die fertige Datei HexFile hochladen, ohne die Quelldateien zu uebersetzen (kleines Hilfsprojekt, Befehl: pio run -t nobuild -t upload)
    Setup = PIO_Nano_Setup(BuildOptions)  # v1.62
    if Setup is None:  # v1.62
        return ''  # v1.62
    HX, Environment, BoardsDir = Setup  # v1.62
    Root = HX.prepare_project(HexFile, Environment, BoardsDir)  # v1.62
    return HX.command(Environment, Root, ComPort)  # v1.09


def PIO_Scripts_Dir():  # v1.02
    # Ordner, in dem PlatformIO sein Programm pio ablegt: Windows ...\\.platformio\\penv\\Scripts, sonst ~/.platformio/penv/bin (Linux, macOS, Raspberry Pi)
    if os.name == 'nt':  # v1.02
        return GetShortPath(Environ(M02.Env_USERPROFILE)) + '\\.platformio\\penv\\Scripts'  # v1.02
    return os.path.join(os.path.expanduser('~'), '.platformio', 'penv', 'bin')  # v1.02


def Find_PIO():  # v1.02
    # Vollstaendiger Pfad von pio (erst im Ordner von PlatformIO, dann im PATH); '' wenn PlatformIO nicht installiert ist
    names = ('pio.exe', 'platformio.exe') if os.name == 'nt' else ('pio', 'platformio')  # v1.02
    # for name in names:  # v1.03 (entfallen)
        # p = os.path.join(PIO_Scripts_Dir(), name)  # v1.03 (entfallen)
        # if os.path.isfile(p):  # v1.03 (entfallen)
            # return p  # v1.03 (entfallen)
    folders = [PIO_Scripts_Dir()] + ([] if os.name == 'nt' else [os.path.join(os.path.expanduser('~'), '.local', 'bin')])      # pipx und pip --user legen pio nach ~/.local/bin  # v1.03
    for folder in folders:  # v1.03
        for name in names:  # v1.03
            p = os.path.join(folder, name)  # v1.03
            if os.path.isfile(p):  # v1.03
                # return p  # v1.03  # v1.47 (entfallen)
                return PIO_SAC_Shim(p)  # v1.47
    # for name in ('pio', 'platformio'):  # v1.47 (entfallen)
        # p = shutil.which(name)  # v1.47 (entfallen)
        # if p:  # v1.47 (entfallen)
            # return p  # v1.47 (entfallen)
    # return ''  # v1.47 (entfallen)
    for name in ('pio', 'platformio'):  # v1.47
        p = shutil.which(name)  # v1.47
        if p:  # v1.47
            return PIO_SAC_Shim(p)  # v1.47
    return ''  # v1.47


def _Short_Path_API(path):  # v1.48
    """Windows: 8.3-Form eines vorhandenen Ordners oder einer Datei (GetShortPathNameW); unveraendert, wenn es das nicht gibt."""  # v1.48
    try:  # v1.48
        import ctypes  # v1.48
        buf = ctypes.create_unicode_buffer(1024)  # v1.48
        n = ctypes.windll.kernel32.GetShortPathNameW(str(path), buf, 1024)  # v1.48
        return buf.value if 0 < n < 1024 else path  # v1.48
    except Exception:  # v1.48
        return path  # v1.48


def PIO_SAC_Shim(pio):  # v1.47
    """Windows: Smart App Control (Windows 11) blockt pio.exe und platformio.exe, die pip als unsignierte Starter anlegt (WinError 4551).
    Liegt neben pio.exe ein python.exe mit dem Paket platformio, wird die Datei <penv>\\mll_bin\\pio.cmd angelegt, die "python.exe -m platformio" aufruft
    (python.exe von python.org ist signiert). Ergebnis: Pfad von pio.cmd, sonst unveraendert pio. Andere Systeme: unveraendert."""  # v1.47
    if os.name != 'nt' or not pio or not pio.lower().endswith('.exe'):  # v1.47
        return pio  # v1.47
    try:  # v1.47
        scripts = os.path.dirname(pio)  # v1.47
        python = os.path.join(scripts, 'python.exe')  # v1.47
        penv = os.path.dirname(scripts)  # v1.47
        if not os.path.isfile(python) or not os.path.isdir(os.path.join(penv, 'Lib', 'site-packages', 'platformio')):  # v1.47
            return pio  # v1.47
        shim_dir = os.path.join(penv, 'mll_bin')  # v1.47
        shim = os.path.join(shim_dir, 'pio.cmd')  # v1.47
        python_8_3 = os.path.join(GetShortPath(scripts), 'python.exe')  # v1.48: 8.3-Form des Ordners (GetShortPath)
        if not python_8_3.isascii() or not os.path.isfile(python_8_3):  # v1.48: die Datei darf nur ASCII enthalten, sonst wird der Pfad im Stapel verfaelscht und pio.cmd findet python.exe nicht
            logging.warning("pio.cmd nicht angelegt: Pfad von python.exe nicht ASCII-sicher (%s), es bleibt bei %s", python_8_3, pio)  # v1.48
            if os.path.isfile(shim):  # v1.48: eine alte, fehlerhafte pio.cmd entfernen, sonst findet "pio" sie zuerst (mll_bin steht im PATH vorn)
                os.remove(shim)  # v1.48
            return pio  # v1.48
        text = '@echo off\r\nREM Erzeugt von MobaLedLib Studio (M08_ARDUINO.PIO_SAC_Shim): PlatformIO ohne pio.exe starten (Smart App Control)\r\n"' + python_8_3 + '" -m platformio %*\r\n'  # v1.47, v1.48
        old = ''  # v1.47
        if os.path.isfile(shim):  # v1.47
            with open(shim, 'r', encoding='ascii', errors='replace', newline='') as f:  # v1.47
                old = f.read()  # v1.47
        if old != text:  # v1.47
            os.makedirs(shim_dir, exist_ok=True)  # v1.47
            with open(shim, 'w', encoding='ascii', errors='replace', newline='') as f:  # v1.47
                f.write(text)  # v1.47
        return shim  # v1.47
    except Exception as ex:  # v1.47
        logging.warning("pio.cmd fuer Smart App Control nicht angelegt (%s), es bleibt bei %s", ex, pio)  # v1.47
        return pio  # v1.47


def PIO_Add_To_Path(pio):  # v1.47
    """Ordner von pio in den PATH. Windows: nach vorn, damit "pio" in Befehlen pio.cmd (mll_bin) findet und nicht ein pio.exe aus einem anderen Ordner im PATH."""  # v1.47
    scripts = os.path.dirname(pio)  # v1.47
    parts = os.environ.get('PATH', '').split(os.pathsep)  # v1.47
    if scripts == '':  # v1.47
        return  # v1.47
    if os.name == 'nt':  # v1.47
        if parts and parts[0] == scripts:  # v1.47
            return  # v1.47
        os.environ['PATH'] = os.pathsep.join([scripts] + [x for x in parts if x != scripts])  # v1.47
    elif scripts not in parts:  # v1.47
        os.environ['PATH'] += os.pathsep + scripts  # v1.47


def PIO_Version(pio=''):  # v1.02
    # Erste Zeile der Ausgabe von "pio --version" (zum Beispiel "PlatformIO Core, version 6.1.18"); '' wenn pio fehlt oder nicht antwortet
    pio = pio or Find_PIO()  # v1.02
    if pio == '':  # v1.02
        return ''  # v1.02
    try:  # v1.02
        res = subprocess.run([pio, '--version'], capture_output=True, text=True, timeout=30)  # v1.02
        return ((res.stdout or res.stderr or '').strip().split('\n') or [''])[0].strip()  # v1.02
    except Exception:  # v1.02
        return ''  # v1.02


def PIO_Install_Hint():  # v1.03
    # Hinweis zur Installation von PlatformIO je System (deutscher Text, wird uebersetzt). Debian, Ubuntu und Raspberry Pi OS erlauben pip install nicht ausserhalb einer virtuellen Umgebung (PEP 668): pipx.
    if os.name == 'nt':  # v1.03
        return 'https://platformio.org/install/cli (zum Beispiel mit: pip install platformio)'  # v1.03
    return 'https://platformio.org/install/cli (Linux, macOS: pipx install platformio, danach pipx ensurepath und neu anmelden; Debian, Ubuntu, Raspberry Pi OS: vorher sudo apt install pipx)'  # v1.03


def __PIO_Missing_Message():  # v1.02
    return (M09.Get_Language_Str("PlatformIO wurde nicht gefunden.") + vbCr + vbCr +  # v1.02
            M09.Get_Language_Str("PlatformIO ist als Entwicklungsumgebung eingestellt (Optionen, Entwicklungsumgebung), aber das Programm pio ist nicht installiert.") + vbCr + vbCr +  # v1.02
            # M09.Get_Language_Str("Installation: https://platformio.org/install/cli (zum Beispiel mit pip install platformio). Danach findet das Programm pio selbst.") + vbCr + vbCr +  # v1.03 (entfallen)
            M09.Get_Language_Str("Installation: ") + M09.Get_Language_Str(PIO_Install_Hint()) + M09.Get_Language_Str(". Danach findet das Programm pio selbst.") + vbCr + vbCr +  # v1.03
            M09.Get_Language_Str("Oder in den Optionen wieder die ARDUINO-IDE einstellen."))  # v1.02


UDEV_DIRS = ('/etc/udev/rules.d', '/lib/udev/rules.d', '/usr/lib/udev/rules.d')  # v1.03


def Pico_Udev_Ok(dirs=None):  # v1.03
    # Linux: Gibt es eine udev-Regel fuer Raspberry Pi (Hersteller 2e8a)? Ohne sie darf ein normaler Benutzer den Pico im BOOTSEL-Modus nicht ansprechen (picotool: unable to connect). Ausserhalb von Linux immer True.
    if not sys.platform.startswith('linux'):  # v1.03
        return True  # v1.03
    for folder in (dirs or UDEV_DIRS):  # v1.03
        try:  # v1.03
            names = os.listdir(folder)  # v1.03
        except OSError:  # v1.03
            continue  # v1.03
        for name in names:  # v1.03
            if name.endswith('.rules'):  # v1.03
                try:  # v1.03
                    with open(os.path.join(folder, name), encoding='utf-8', errors='replace') as fh:  # v1.03
                        if '2e8a' in fh.read().lower():  # v1.03
                            return True  # v1.03
                except OSError:  # v1.03
                    pass  # v1.03
    return False  # v1.03


def Git_Installed():  # v1.05
    # Gibt es den Git-Client (git)? PlatformIO braucht ihn fuer das Board Raspberry Pi Pico (die Plattform wird aus GitHub geklont).
    # return shutil.which('git') is not None  # v1.06 (entfallen)
    import headless.headless_git as HG                                             # Windows, macOS und Linux; trägt einen frisch installierten git in PATH ein  # v1.06
    return HG.git_installed()  # v1.06


def Ensure_Git(Environment=''):  # v1.33
    """ESP32 und Pico: PlatformIO laedt Bibliotheken und Plattform per git aus GitHub. Fehlt git, wird die Installation angeboten (kein Umweg ueber die Optionen noetig).
    Rueckgabe True: git ist vorhanden; False: es fehlt (abgelehnt oder nicht moeglich)"""  # v1.33
    if Git_Installed():  # v1.33
        return True  # v1.33
    if P01.MsgBox(M09.Get_Language_Str("Für diese Platine braucht PlatformIO den Git-Client (git), er ist auf diesem Rechner nicht installiert.") + vbCr + vbCr +
                  M09.Get_Language_Str("git jetzt installieren? Das Betriebssystem fragt dabei eventuell nach der Erlaubnis. Die Installation kann einige Minuten dauern."),
                  vbQuestion + vbYesNo, 'PlatformIO') != vbYes:  # v1.33
        return False  # v1.33
    try:  # v1.33
        ok, text = Setup_Git()  # v1.33
    except Exception as ex:                                # noqa: BLE001  # v1.33
        ok, text = False, str(ex)  # v1.33
    if ok is None:                                         # macOS: die Entwicklerwerkzeuge installieren im Hintergrund weiter  # v1.33
        P01.MsgBox(text, vbInformation, 'PlatformIO')  # v1.33
        return False  # v1.33
    if not ok or not Git_Installed():  # v1.33
        P01.MsgBox(M09.Get_Language_Str("git konnte nicht installiert werden.") + vbCr + vbCr + str(text), vbCritical, 'PlatformIO')  # v1.33
        return False  # v1.33
    return True  # v1.33


def Git_Script():  # v1.05
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'install', 'install_git.sh'))  # v1.05


def Setup_Git():  # v1.05
    # Linux: installiert git (install/install_git.sh) mit pkexec (fragt nach dem Passwort). Rueckgabe: (True/False, Text)
    script = Git_Script()  # v1.05
    # if not sys.platform.startswith('linux'):  # v1.06 (entfallen)
        # return False, M09.Get_Language_Str("Das gibt es nur unter Linux.")  # v1.06 (entfallen)
    if not sys.platform.startswith('linux'):                                       # Windows und macOS: winget, Installationsprogramm, Homebrew, Entwicklerwerkzeuge von Apple  # v1.06
        import headless.headless_git as HG  # v1.06
        return HG.setup_git(translate=M09.Get_Language_Str)  # v1.06
    if Git_Installed():  # v1.05
        return True, M09.Get_Language_Str("git ist schon installiert.")  # v1.05
    if not os.path.isfile(script):  # v1.05
        return False, M09.Get_Language_Str("Die Datei install_git.sh wurde nicht gefunden:") + ' ' + script  # v1.05
    runner = shutil.which('pkexec')  # v1.05
    if not runner:  # v1.05
        return False, M09.Get_Language_Str("pkexec ist nicht installiert. Bitte im Terminal ausführen:") + vbCr + "  sudo bash " + script  # v1.05
    try:  # v1.05
        res = subprocess.run([runner, '/bin/bash', script], capture_output=True, text=True, timeout=900)  # v1.05
    except Exception as ex:  # v1.05
        return False, str(ex)  # v1.05
    text = ((res.stdout or '') + (res.stderr or '')).strip()  # v1.05
    if res.returncode in (126, 127):  # v1.05
        return False, M09.Get_Language_Str("Die Einrichtung wurde abgebrochen oder ist nicht erlaubt. Bitte im Terminal ausführen:") + vbCr + "  sudo bash " + script  # v1.05
    return res.returncode == 0 and Git_Installed(), text  # v1.05


PIO_Projects = set()                                   # Ordner der PlatformIO-Projekte (dort liegt platformio.ini), die in dieser Sitzung geschrieben wurden  # v1.07


def PIO_Cache_Plan():  # v1.07
    # Was beim Loeschen des Zwischenspeichers von PlatformIO geloescht wuerde: Liste {kind, path, size} (siehe headless/headless_pio_cache.py).
    # Gesucht wird in den Projekten, die das Programm angelegt hat: in dieser Sitzung geschriebene und die ueblichen Orte (Beispiele der Bibliothek, Ordner der Arbeitsmappe).
    import headless.headless_pio_cache as HC  # v1.07
    from headless.headless_esp32_ota import platformio_ota_project
    candidates = list(PIO_Projects)  # v1.07
    candidates.append(str(platformio_ota_project()))
    for guess in (lambda: M02a.Get_SrcDirExamp(), lambda: GetWorkbookPath() + '/../examples', lambda: PG.ThisWorkbook.Path + '/..', lambda: PG.ThisWorkbook.Path):  # v1.07
        try:  # v1.07
            candidates.append(os.path.abspath(guess()))  # v1.07
        except Exception:                                  # noqa: BLE001  # v1.07
            pass  # v1.07
    return HC.plan_cleanup(HC.find_projects(candidates))  # v1.07


def PIO_Cache_Clean(plan):  # v1.07
    # Loescht den Zwischenspeicher nach dem Plan von PIO_Cache_Plan. Rueckgabe {removed, failed, freed}
    import headless.headless_pio_cache as HC  # v1.07
    return HC.clean(plan)  # v1.07


def Pico_Udev_Script():  # v1.03
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'install', 'install_pico_udev.sh'))  # v1.03


def __Pico_Udev_Message():  # v1.03
    return (M09.Get_Language_Str("Für den Raspberry Pi Pico braucht Linux einmalig eine Regel für den USB-Zugriff (udev), sonst meldet PlatformIO: picotool was unable to connect.") + vbCr + vbCr +  # v1.03
            M09.Get_Language_Str("Einrichten: Optionen, Entwicklungsumgebung, USB-Zugriff für den Pico einrichten, oder im Terminal:") + vbCr + "  sudo bash " + Pico_Udev_Script() + vbCr + vbCr +  # v1.03
            M09.Get_Language_Str("Danach den Pico neu anstecken (BOOTSEL-Taste gedrückt halten).") + vbCr + vbCr +  # v1.03
            M09.Get_Language_Str("Trotzdem hochladen?"))  # v1.03


def Setup_Pico_Udev():  # v1.03
    # Linux: richtet die udev-Regel fuer den Pico ein (install/install_pico_udev.sh) mit pkexec (fragt nach dem Passwort). Rueckgabe: (True/False, Text)
    script = Pico_Udev_Script()  # v1.03
    if not sys.platform.startswith('linux'):  # v1.03
        return False, M09.Get_Language_Str("Das gibt es nur unter Linux.")  # v1.03
    if not os.path.isfile(script):  # v1.03
        return False, M09.Get_Language_Str("Die Datei install_pico_udev.sh wurde nicht gefunden:") + ' ' + script  # v1.03
    runner = shutil.which('pkexec')  # v1.03
    if not runner:  # v1.03
        return False, M09.Get_Language_Str("pkexec ist nicht installiert. Bitte im Terminal ausführen:") + vbCr + "  sudo bash " + script  # v1.03
    try:  # v1.03
        res = subprocess.run([runner, '/bin/bash', script], capture_output=True, text=True, timeout=300)  # v1.03
    except Exception as ex:  # v1.03
        return False, str(ex)  # v1.03
    text = ((res.stdout or '') + (res.stderr or '')).strip()  # v1.03
    if res.returncode in (126, 127):  # v1.03
        return False, M09.Get_Language_Str("Die Einrichtung wurde abgebrochen oder ist nicht erlaubt. Bitte im Terminal ausführen:") + vbCr + "  sudo bash " + script  # v1.03
    return res.returncode == 0, text  # v1.03


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Windows: USB-Treiber fuer den Pico. picotool (PlatformIO) braucht WinUSB fuer 'RP2 Boot (Interface 1)'. Fehlt er (oder ist er nicht sicher da), steht in der platformio.ini
# 'upload_protocol = mbed': PlatformIO kopiert dann die Datei auf das Laufwerk RPI-RP2, das braucht keinen Treiber. Der Anwender merkt davon nichts, nur das Protokoll nennt die Variante.  # v1.44
_PICO_DRIVER = {"state": None, "force_mbed": False}  # v1.44: state = Ergebnis der Pruefung (einmal je Programmlauf), force_mbed = picotool ist gescheitert
PICO_UNABLE_MARKERS = ('unable to connect', 'unable to find pico')  # v1.44: Meldung von picotool ohne Treiber (WinUSB) bzw. ohne Zugriff


def Pico_Driver_State():  # v1.44
    # 'ok' (WinUSB ist da, oder nicht Windows), 'missing' (der Pico war schon im Bootmodus, aber ohne WinUSB) oder 'unknown' (noch nie im Bootmodus angeschlossen). Die Pruefung laeuft nur einmal je Programmlauf.
    if _PICO_DRIVER["state"] is None:  # v1.44
        try:  # v1.44
            import headless.headless_pico as HP  # v1.44
            _PICO_DRIVER["state"] = HP.usb_driver_state() if sys.platform.startswith('win') else 'ok'  # v1.44
        except Exception:                                  # noqa: BLE001  # v1.44
            _PICO_DRIVER["state"] = 'unknown'  # v1.44
        logging.info("Pico: USB-Treiber fuer picotool (WinUSB): %s", _PICO_DRIVER["state"])  # v1.44
    return _PICO_DRIVER["state"]  # v1.44


def Pico_Use_Mbed():  # v1.44
    # Windows: Hochladen mit upload_protocol = mbed (Laufwerk RPI-RP2, ohne Treiber), wenn WinUSB nicht sicher da ist oder picotool gescheitert ist. Mit gesichertem WinUSB bleibt es bei picotool.
    if not sys.platform.startswith('win'):  # v1.44
        return False  # v1.44
    return _PICO_DRIVER["force_mbed"] or Pico_Driver_State() != 'ok'  # v1.44


def Pico_Variant_Text(Mbed):  # v1.44
    # Zeile fuers Protokoll und fuer das Fenster Kompilieren und Hochladen: mit welcher Variante der Pico geladen wird. Nur ASCII ohne & | < > ( ) ^ %, sie steht in einem echo-Befehl.
    if not Mbed:  # v1.44
        text = 'Pico-Upload: Variante picotool mit PlatformIO' + (', USB-Treiber WinUSB vorhanden' if sys.platform.startswith('win') else '')  # v1.44
    else:  # v1.44
        reasons = {'missing': 'USB-Treiber WinUSB fehlt', 'unknown': 'USB-Treiber WinUSB nicht feststellbar'}  # v1.44
        reason = 'picotool war beim letzten Hochladen gescheitert' if _PICO_DRIVER['force_mbed'] else reasons.get(_PICO_DRIVER['state'], str(_PICO_DRIVER['state']))  # v1.44
        text = 'Pico-Upload: Variante mbed ueber das Laufwerk RPI-RP2, ohne Treiber, Grund: ' + reason  # v1.44
    upload_logger.info('%s', text)  # v1.44
    return text  # v1.44


def Pico_Failed_Unable_To_Connect(Lines):  # v1.44
    # True, wenn die Ausgabe des Hochladens zeigt, dass picotool den Pico nicht ansprechen konnte (unter Windows fehlt dann meist der Treiber WinUSB)
    text = '\n'.join(str(l[0] if isinstance(l, (tuple, list)) else l) for l in (Lines or [])).lower()  # v1.44
    return any(m in text for m in PICO_UNABLE_MARKERS)  # v1.44


def Pico_Boot_Command(ComPort):  # v1.44
    # Befehl: versetzt den Pico in den Bootmodus, wenn er nicht schon dort ist (headless_pico.py boot). Er steht zwischen dem Uebersetzen und dem Hochladen: der Pico laeuft so lange wie moeglich.
    script = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'headless', 'headless_pico.py'))  # v1.44
    python = sys.executable  # v1.44
    if os.name == 'nt':  # v1.44: Kurznamen wegen Umlauten und Leerzeichen in Pfaden
        script = GetShortPath(script)  # v1.44
        python = GetShortPath(python)  # v1.44
    cmd = '"' + python + '" "' + script + '" boot'  # v1.44
    if str(ComPort).strip() != '':  # v1.44
        cmd += ' --port ' + str(ComPort).strip()  # v1.44
    return cmd  # v1.44


# def __Create_PIO_Build_cmd(Environment, ResultName, ComPort, SrcDir):  # v1.44 (entfallen)
def __Create_PIO_Build_cmd(Environment, ResultName, ComPort, SrcDir, Mbed=False):  # v1.44
    # new_dir = Path(GetShortPath(Environ(M02.Env_USERPROFILE)) + '/.platformio/penv/Scripts')  # v1.02 (entfallen)
    # os.environ["PATH"] += os.pathsep + str(new_dir)  # v1.02 (entfallen)
    # os.environ[M02.Env_USERPROFILE] = GetShortPath(Environ(M02.Env_USERPROFILE))  # v1.02 (entfallen)
    pio = Find_PIO()  # v1.02
    if pio == '':  # v1.02
        P01.MsgBox(__PIO_Missing_Message(), vbCritical, 'PlatformIO')  # v1.02
        return ''  # v1.02
    # scripts = os.path.dirname(pio)  # v1.02  # v1.47 (entfallen)
    # if scripts != '' and scripts not in os.environ.get('PATH', '').split(os.pathsep):         # nur einmal in den PATH eintragen (vorher wuchs er bei jedem Aufruf)  # v1.02  # v1.47 (entfallen)
    # os.environ['PATH'] += os.pathsep + scripts  # v1.02  # v1.47 (entfallen)
    PIO_Add_To_Path(pio)  # v1.47
    if os.name == 'nt':  # v1.02
        os.environ[M02.Env_USERPROFILE] = GetShortPath(Environ(M02.Env_USERPROFILE))  # v1.02
    if not __Create_PIO_Build(None, Environment, ResultName, ComPort, SrcDir):               # die Datei platformio.ini mit den aktuellen Einstellungen schreiben  # v1.02
        return ''  # v1.02
    if Mbed:                                                                                 # Pico ohne Treiber: uebersetzen, in den Bootmodus versetzen, dann auf das Laufwerk RPI-RP2 kopieren (der Anschluss COMn gilt nicht fuer mbed: PlatformIO sucht das Laufwerk selbst)  # v1.44
        return 'cd .. && pio run -e ' + Environment + ' && ' + Pico_Boot_Command(ComPort) + ' && pio run -t upload -e ' + Environment  # v1.44
    cmd = 'cd .. && pio run -t upload -e ' + Environment + ' --upload-port ' + ComPort
    return cmd
    
_LIB_LINK_SCHEME = [None]  # v1.16


def Lib_Link_Scheme() -> str:  # v1.16
    """'symlink', wenn dieser Rechner symbolische Verknuepfungen anlegen darf (Linux, macOS, Windows mit Entwicklermodus oder Administratorrechten), sonst 'file'.
    Excel 3.5.0L3 schreibt in die platformio.ini 'MobaLedLib=symlink://...': PlatformIO verknuepft die Bibliothek, statt sie nach .pio/libdeps zu kopieren (schneller, und eine
    geaenderte Datei der Bibliothek gilt sofort). Wo Verknuepfungen nicht erlaubt sind, bleibt es bei 'file://' (Kopie), damit nichts scheitert. Das Ergebnis gilt je Programmlauf."""  # v1.16
    if _LIB_LINK_SCHEME[0] is None:  # v1.16
        try:  # v1.16
            with tempfile.TemporaryDirectory(prefix="mll_link_") as tmp:  # v1.16
                target = os.path.join(tmp, "target")  # v1.16
                os.mkdir(target)  # v1.16
                os.symlink(target, os.path.join(tmp, "link"), target_is_directory=True)  # v1.16
            _LIB_LINK_SCHEME[0] = "symlink"  # v1.16
        except (OSError, NotImplementedError, AttributeError):  # v1.16
            _LIB_LINK_SCHEME[0] = "file"  # v1.16
        logging.info("platformio.ini: Bibliothek MobaLedLib wird mit %s:// eingebunden", _LIB_LINK_SCHEME[0])  # v1.16
    return _LIB_LINK_SCHEME[0]  # v1.16


def Refresh_Lib_Copy(SrcDir):  # v1.35
    """Bei file:// (keine Verknuepfung moeglich, zum Beispiel Windows ohne Entwicklermodus) kopiert PlatformIO die Bibliothek MobaLedLib nach .pio/libdeps/<env>/ und benutzt die Kopie weiter, solange die Versionsangabe (3.5.0) gleich bleibt:
    eine geaenderte Datei der Bibliothek (zum Beispiel PicoFastLED.h mit showColor) kommt dann nie an. Hier wird eine Kopie, deren src-Dateien von der Bibliothek abweichen, geloescht; PlatformIO legt sie beim naechsten Lauf neu an.
    Geloescht wird nur .pio/libdeps/<env>/MobaLedLib* im Projekt dieses Programms (platformio.ini beginnt mit '; Created by'); Fehler werden nur protokolliert."""  # v1.35
    import filecmp  # v1.35
    import shutil  # v1.35
    try:  # v1.35
        project = os.path.abspath(os.path.join(SrcDir, '..'))  # v1.35
        libsrc = os.path.join(project, 'libraries', 'MobaLedLib', 'src')  # v1.35
        libdeps = os.path.join(project, '.pio', 'libdeps')  # v1.35
        if not os.path.isdir(libsrc) or not os.path.isdir(libdeps):  # v1.35
            return  # v1.35
        for env in os.listdir(libdeps):  # v1.35
            envdir = os.path.join(libdeps, env)  # v1.35
            if not os.path.isdir(envdir):  # v1.35
                continue  # v1.35
            for name in os.listdir(envdir):  # v1.35
                copy = os.path.join(envdir, name)  # v1.35
                if not name.startswith('MobaLedLib') or not os.path.isdir(copy) or os.path.islink(copy):  # v1.35: Verknuepfungen zeigen immer auf die aktuelle Bibliothek
                    continue  # v1.35
                csrc = os.path.join(copy, 'src')  # v1.35
                stale = not os.path.isdir(csrc)  # v1.35
                if not stale:  # v1.35
                    for f in os.listdir(libsrc):  # v1.35
                        a = os.path.join(libsrc, f)  # v1.35
                        if os.path.isfile(a) and not (os.path.isfile(os.path.join(csrc, f)) and filecmp.cmp(a, os.path.join(csrc, f), shallow=False)):  # v1.35
                            stale = True  # v1.35
                            break  # v1.35
                if stale:  # v1.35
                    shutil.rmtree(copy, ignore_errors=True)  # v1.35
                    logging.info("PlatformIO: veraltete Kopie der Bibliothek MobaLedLib geloescht (%s), sie wird neu angelegt", copy)  # v1.35
    except Exception:  # noqa: BLE001  # v1.35
        logging.getLogger(__name__).debug("Refresh_Lib_Copy fehlgeschlagen", exc_info=True)  # v1.35


def Write_PIO_Project(environment, sketch_dir):
    return __Create_PIO_Build(None, environment, "", "", sketch_dir, track_project=False)


def __Create_PIO_Build(fp, Environment, ResultName, ComPort, SrcDir, track_project=True):
    fn_return_value = False
    fp2 = Integer()
    #-------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    # if True:  # v1.02 (entfallen)
    if fp is None:  # v1.02
        pass                                                         # Hochladen mit PlatformIO: nur die Datei platformio.ini schreiben, keine Start-Datei  # v1.02
    elif True:  # v1.02
        VBFiles.writeText(fp, '', '\n')
        # VBFiles.writeText(fp, 'set path=%path%;' + GetShortPath(Environ(M02.Env_USERPROFILE)) + '\\.platformio\\penv\\Scripts', '\n')  # v1.47 (entfallen)
        VBFiles.writeText(fp, 'set path=' + GetShortPath(Environ(M02.Env_USERPROFILE)) + '\\.platformio\\penv\\mll_bin;%path%;' + GetShortPath(Environ(M02.Env_USERPROFILE)) + '\\.platformio\\penv\\Scripts', '\n')  # v1.47: pio.cmd (Smart App Control) vor pio.exe
        VBFiles.writeText(fp, 'set ' + M02.Env_USERPROFILE + '=' + GetShortPath(Environ(M02.Env_USERPROFILE)), '\n')
        VBFiles.writeText(fp, 'cd ..', '\n')
        # VBFiles.writeText(fp, 'pio run -t upload -e ' + Environment + ' --upload-port ' + ComPort, '\n')  # v1.47 (entfallen)
        VBFiles.writeText(fp, 'call pio run -t upload -e ' + Environment + ' --upload-port ' + ComPort, '\n')  # v1.47: call, pio kann pio.cmd sein
        VBFiles.writeText(fp, 'IF ERRORLEVEL 1 ECHO Start_Arduino_Result: %ERRORLEVEL% > "%~p0' + ResultName + '"', '\n')
        VBFiles.writeText(fp, 'cd "%~p0"', '\n')
        VBFiles.writeText(fp, '', '\n')
    else:
        VBFiles.writeText(fp, '', '\n')
        # VBFiles.writeText(fp, 'set path=%path%;' + GetShortPath(Environ(M02.Env_USERPROFILE)) + '\\.platformio\\penv\\Scripts', '\n')  # v1.47 (entfallen)
        VBFiles.writeText(fp, 'set path=' + GetShortPath(Environ(M02.Env_USERPROFILE)) + '\\.platformio\\penv\\mll_bin;%path%;' + GetShortPath(Environ(M02.Env_USERPROFILE)) + '\\.platformio\\penv\\Scripts', '\n')  # v1.47: pio.cmd (Smart App Control) vor pio.exe
        VBFiles.writeText(fp, 'set ' + M02.Env_USERPROFILE + '=' + GetShortPath(Environ(M02.Env_USERPROFILE)), '\n')
        VBFiles.writeText(fp, 'cd ..', '\n')
        # VBFiles.writeText(fp, 'if "%1"=="rebuild" pio run -t clean -e ' + Environment, '\n')  # v1.47 (entfallen)
        VBFiles.writeText(fp, 'if "%1"=="rebuild" call pio run -t clean -e ' + Environment, '\n')  # v1.47
        VBFiles.writeText(fp, 'set flash=-t upload', '\n')
        VBFiles.writeText(fp, 'if "%1"=="noflash" set flash=', '\n')
        # VBFiles.writeText(fp, 'pio run %flash% -e ' + Environment + ' --upload-port ' + ComPort, '\n')  # v1.47 (entfallen)
        VBFiles.writeText(fp, 'call pio run %flash% -e ' + Environment + ' --upload-port ' + ComPort, '\n')  # v1.47
        VBFiles.writeText(fp, 'IF ERRORLEVEL 1 ECHO Start_Arduino_Result: %ERRORLEVEL% > "%~p0' + ResultName + '"', '\n')
        VBFiles.writeText(fp, 'cd "%~p0"', '\n')
        VBFiles.writeText(fp, '', '\n')    
    
    fp2 = FreeFile()
    # VBFiles.openFile(fp2, SrcDir + '..//platformio.ini', 'w')  # v1.07 (entfallen)
    VBFiles.openFile(fp2, SrcDir + '..//platformio.ini', 'w')  # v1.07
    if track_project:
        PIO_Projects.add(os.path.abspath(os.path.join(SrcDir, '..')))                    # fuer PIO_Cache_Plan: dort liegt .pio   # v1.07
    #Open Replace(SrcDir, "\LEDs_AutoProg\", "\platformio.inx") For Output As #fp2
    VBFiles.writeText(fp2, '; Created by '+ PG.ThisWorkbook.Name, '\n')
    VBFiles.writeText(fp2, '[platformio]', '\n')
    VBFiles.writeText(fp2, 'src_dir = LEDs_AutoProg', '\n')
    VBFiles.writeText(fp2, 'boards_dir = Boards', '\n')  # v1.46 (eigene Platine nanoatmega328full; unter Linux zaehlt die Schreibweise)
    VBFiles.writeText(fp2, '    ', '\n')
    VBFiles.writeText(fp2, '[env]', '\n')
    VBFiles.writeText(fp2, 'framework = arduino', '\n')
    VBFiles.writeText(fp2, 'build_src_flags =', '\n')   # ' 24.09.24: Hardi: Old:  "src_build_flags = "
    VBFiles.writeText(fp2, 'lib_deps =', '\n')
    # VBFiles.writeText(fp2, '    FastLED@=3.9.13', '\n') # v1.55 (entfallen)
    VBFiles.writeText(fp2, '    fastled/FastLED@=3.9.13', '\n') # v1.55: mit Besitzer (Library Manager findet sonst mehrere FastLED-Pakete)  # ' 24.04.25: Jürgen: Change minimal version to 3.9.13 - a stable version without FastLED blocks
    VBFiles.writeText(fp2, '    NmraDcc', '\n')         # '                  Ini syntax see: https://docs.platformio.org/en/stable/core/userguide/lib/cmd_uninstall.html
    if M02.Test_Suffix == "":    
        #VBFiles.writeText(fp2, '    MobaLedLib=file://../../libraries/MobaLedLib@3.5.0', '\n')
        # VBFiles.writeText(fp2, '    MobaLedLib=file://libraries/MobaLedLib@3.5.0', '\n')  # v1.16 (entfallen)
        # VBFiles.writeText(fp2, '    MobaLedLib=' + Lib_Link_Scheme() + '://libraries/MobaLedLib@3.5.0', '\n')  # v1.16: symlink:// wie Excel 3.5.0L3 (sonst file://)  # v5.15 (entfallen)
        # VBFiles.writeText(fp2, '    MobaLedLib=' + Lib_Link_Scheme() + '://libraries/MobaLedLib@3.5.0', '\n'); Refresh_Lib_Copy(SrcDir) if Lib_Link_Scheme() == 'file' else None  # v1.16: symlink:// wie Excel 3.5.0L3 (sonst file://)  # v5.15  # v1.37 (entfallen)
        VBFiles.writeText(fp2, '    MobaLedLib=' + Lib_Link_Scheme() + '://libraries/MobaLedLib@' + M02.Lib_Version_Nr, '\n'); Refresh_Lib_Copy(SrcDir) if Lib_Link_Scheme() == 'file' else None  # v1.37: Version der Bibliothek 3.6.0 (Excel schreibt hier noch 3.5.0)
    else:
        # VBFiles.writeText(fp2, '    MobaLedLib=file://libraries/MobaLedLib@3.5.0-'+ M02.Test_Suffix, '\n')  # v1.16 (entfallen)
        VBFiles.writeText(fp2, '    MobaLedLib=' + Lib_Link_Scheme() + '://libraries/MobaLedLib@3.5.0-'+ M02.Test_Suffix, '\n')  # v1.16
    if not M38.Write_PIO_Extension(fp2):  # v1.16: die Erweiterungen stehen einmal in [env] (alle Abschnitte erben lib_deps, auch der Pico), wie in Excel 3.5.0L3
        VBFiles.closeFile(fp2)  # v1.16
        return fn_return_value  # v1.16
    VBFiles.writeText(fp2, '', '\n')
    VBFiles.writeText(fp2, "build_src_filter =", '\n') #                                                   '                  See: https://docs.platformio.org/en/latest/projectconf/sections/env/options/build/build_src_filter.html
    VBFiles.writeText(fp2, "  +<**/*.*>" , '\n') #                                                           '                  Add all files and directories
    VBFiles.writeText(fp2, "  -<pyMobaLedLib_cc/>" , '\n') #                                                 '                  but not this directory
    VBFiles.writeText(fp2, ""   , '\n') #  
    
    VBFiles.writeText(fp2, '[env:esp32]', '\n')
    VBFiles.writeText(fp2, 'Platform = espressif32 @ 6.9.0', '\n')  # ' 23.12.24: Jürgen upgrade to 6.9.0
    VBFiles.writeText(fp2, 'Board = esp32dev', '\n')
    VBFiles.writeText(fp2, 'build_src_filter = ${env.src_filter} -<pyProg_Generator_MobaLedLib/>', '\n')  # ' 24.09.24: Hardi: Added "build_" to this and the following lines because the "src_filter" is deprecated
    VBFiles.writeText(fp2, 'lib_deps = ${env.lib_deps}', '\n')
    VBFiles.writeText(fp2, '    WiFiManager=https://github.com/tzapu/WiFiManager.git', '\n')
    VBFiles.writeText(fp2, '    EspSoftwareSerial@^8.1.0', '\n')
    VBFiles.writeText(fp2, '    LocoNet2=https://github.com/Jueff/LocoNet2/archive/refs/tags/master.zip', '\n')
    # if not M38.Write_PIO_Extension(fp2):  # v1.16 (entfallen: einmal in [env])
    #     VBFiles.closeFile(fp2)  # v1.16 (entfallen)
    #     return fn_return_value  # v1.16 (entfallen)
    VBFiles.writeText(fp2, 'build_unflags = -Wall', '\n')
    VBFiles.writeText(fp2, '', '\n')
    
    if M02.S3_Enabled():  # v1.52: die Umgebungen fuer den ESP32-S3 nur mit der Einstellung ESP32-S3 Unterstuetzung (experimentell)
        VBFiles.writeText(fp2, '[env:esp32s3]', '\n')  # v1.52: LichtMaschine Pro mit ESP32-S3 (erbt Plattform, Bibliotheken und Optionen von esp32)
        VBFiles.writeText(fp2, 'extends = env:esp32', '\n')  # v1.52
        VBFiles.writeText(fp2, 'Board = esp32-s3-devkitc-1', '\n')  # v1.52
        VBFiles.writeText(fp2, 'lib_deps =', '\n')  # v1.52: eigene Liste (ersetzt die von esp32 geerbte): aktuelle FastLED-Version fuer den ESP32-S3, sonst dieselben Bibliotheken wie [env] und [env:esp32]
        # VBFiles.writeText(fp2, '    FastLED@=' + M02.FASTLED_VERSION_ESP32S3, '\n')  # v1.52 (entfallen)
        VBFiles.writeText(fp2, '    fastled/FastLED@=' + M02.FASTLED_VERSION_ESP32S3, '\n')  # v1.55: mit Besitzer
        VBFiles.writeText(fp2, '    NmraDcc', '\n')  # v1.52
        VBFiles.writeText(fp2, '    MobaLedLib=' + Lib_Link_Scheme() + '://libraries/MobaLedLib@' + (M02.Lib_Version_Nr if M02.Test_Suffix == '' else '3.5.0-' + M02.Test_Suffix), '\n')  # v1.52: wie in [env]
        if not M38.Write_PIO_Extension(fp2):  # v1.52: die Erweiterungen wie in [env]
            VBFiles.closeFile(fp2)  # v1.52
            return fn_return_value  # v1.52
        VBFiles.writeText(fp2, '    WiFiManager=https://github.com/tzapu/WiFiManager.git', '\n')  # v1.52: wie [env:esp32]
        VBFiles.writeText(fp2, '    EspSoftwareSerial@^8.1.0', '\n')  # v1.52
        VBFiles.writeText(fp2, '    LocoNet2=https://github.com/Jueff/LocoNet2/archive/refs/tags/master.zip', '\n')  # v1.52
        VBFiles.writeText(fp2, 'build_flags =', '\n')  # v1.52
        VBFiles.writeText(fp2, '    -DARDUINO_USB_MODE=1', '\n')  # v1.52
        VBFiles.writeText(fp2, '    -DARDUINO_USB_CDC_ON_BOOT=0', '\n')  # v1.52: Serial am UART-Anschluss (USB-UART-Bruecke)
        VBFiles.writeText(fp2, '', '\n')  # v1.52
        VBFiles.writeText(fp2, '[env:esp32s3usb]', '\n')  # v1.52: wie esp32s3, aber Serial am nativen USB-Anschluss (USB-Serial/JTAG, COM mit 303A)
        VBFiles.writeText(fp2, 'extends = env:esp32s3', '\n')  # v1.52
        VBFiles.writeText(fp2, 'build_flags =', '\n')  # v1.52
        VBFiles.writeText(fp2, '    -DARDUINO_USB_MODE=1', '\n')  # v1.52
        VBFiles.writeText(fp2, '    -DARDUINO_USB_CDC_ON_BOOT=1', '\n')  # v1.52
        VBFiles.writeText(fp2, '', '\n')  # v1.52
    VBFiles.writeText(fp2, "[env:pico]", '\n') # 
    VBFiles.writeText(fp2, "platform = https://github.com/maxgerhardt/platform-raspberrypi.git", '\n')
    VBFiles.writeText(fp2, "Board = pico", '\n')
    VBFiles.writeText(fp2, "framework = arduino", '\n')
    VBFiles.writeText(fp2, "board_build.core = earlephilhower", '\n')
    if Pico_Use_Mbed():                                                                      # Windows ohne Treiber WinUSB: PlatformIO kopiert die Datei auf das Laufwerk RPI-RP2  # v1.44
        VBFiles.writeText(fp2, "upload_protocol = mbed", '\n')  # v1.44
    if M42.Active():  # v1.25: Platz im Flash fuer die Konfigurationsdatei (LittleFS)
        VBFiles.writeText(fp2, "board_build.filesystem = littlefs", '\n')  # v1.25
        VBFiles.writeText(fp2, "board_build.filesystem_size = 0.5m", '\n')  # v1.25
    VBFiles.writeText(fp2, "build_src_filter = ${env.src_filter} -<pyProg_Generator_MobaLedLib/>", '\n') # 
    # if M38.ExtensionsActiveCount() > 0:                                                    # Extensions auch fuer den Pico (wie Nano und ESP32); ohne Extension bleibt die Umgebung unveraendert  # v1.08  # v1.16 (entfallen: der Pico erbt lib_deps mit den Erweiterungen aus [env])
    # VBFiles.writeText(fp2, "lib_deps = ${env.lib_deps}", '\n')  # v1.08  # v1.16 (entfallen: der Pico erbt lib_deps mit den Erweiterungen aus [env])
    # if not M38.Write_PIO_Extension(fp2):  # v1.08  # v1.16 (entfallen: der Pico erbt lib_deps mit den Erweiterungen aus [env])
    # VBFiles.closeFile(fp2)  # v1.08  # v1.16 (entfallen: der Pico erbt lib_deps mit den Erweiterungen aus [env])
    # return fn_return_value  # v1.08  # v1.16 (entfallen: der Pico erbt lib_deps mit den Erweiterungen aus [env])
    VBFiles.writeText(fp2, "lib_ignore =", '\n') # 
    VBFiles.writeText(fp2, "    FastLED", '\n') # )
    VBFiles.writeText(fp2, "    U8g2", '\n') # )
    VBFiles.writeText(fp2, "    ArduinoOTA", '\n') # )
    VBFiles.writeText(fp2, "", '\n') # )
    
    VBFiles.writeText(fp2, '[env:nano_new]', '\n')
    VBFiles.writeText(fp2, 'Platform = atmelavr', '\n')
    VBFiles.writeText(fp2, 'Board = nanoatmega328new', '\n')
    VBFiles.writeText(fp2, 'build_src_filter = ${env.src_filter} -<pyProg_Generator_MobaLedLib/>', '\n')
    VBFiles.writeText(fp2, 'lib_deps = ${env.lib_deps}', '\n')
    VBFiles.writeText(fp2, '    EEProm', '\n')
    VBFiles.writeText(fp2, '    SPI', '\n')
    VBFiles.writeText(fp2, '    AnalogScanner=https://github.com/merose/AnalogScanner/archive/master.zip', '\n')
    # if not M38.Write_PIO_Extension(fp2):  # v1.16 (entfallen: einmal in [env])
    #     VBFiles.closeFile(fp2)  # v1.16 (entfallen)
    #     return fn_return_value  # v1.16 (entfallen)
    VBFiles.writeText(fp2, '', '\n')
    VBFiles.writeText(fp2, 'build_unflags = -Wall', '\n')
    VBFiles.writeText(fp2, '', '\n')
    VBFiles.writeText(fp2, 'upload_flags =', '\n')
    VBFiles.writeText(fp2, '    -u', '\n')
    VBFiles.writeText(fp2, '    -V', '\n')
    
    VBFiles.writeText(fp2, '[env:nano_old]', '\n')
    VBFiles.writeText(fp2, 'Platform = atmelavr', '\n')
    VBFiles.writeText(fp2, 'Board = nanoatmega328', '\n')
    VBFiles.writeText(fp2, 'build_src_filter = ${env.src_filter} -<pyProg_Generator_MobaLedLib/>', '\n')
    VBFiles.writeText(fp2, 'lib_deps = ${env.lib_deps}', '\n')
    VBFiles.writeText(fp2, '    EEProm', '\n')
    VBFiles.writeText(fp2, '    SPI', '\n')
    VBFiles.writeText(fp2, '    AnalogScanner=https://github.com/merose/AnalogScanner/archive/master.zip', '\n')
    # if not M38.Write_PIO_Extension(fp2):  # v1.16 (entfallen: einmal in [env])
    #     VBFiles.closeFile(fp2)  # v1.16 (entfallen)
    #     return fn_return_value  # v1.16 (entfallen)
    VBFiles.writeText(fp2, '', '\n')
    VBFiles.writeText(fp2, 'build_unflags = -Wall', '\n')
    VBFiles.writeText(fp2, '', '\n')
    VBFiles.writeText(fp2, 'upload_flags =', '\n')
    VBFiles.writeText(fp2, '    -u', '\n')
    VBFiles.writeText(fp2, '    -V', '\n')
    # 15.02.22: Hardi
    
    VBFiles.writeText(fp2, '[env:nano_full]', '\n')
    VBFiles.writeText(fp2, 'Platform = atmelavr', '\n')
    VBFiles.writeText(fp2, 'Board = nanoatmega328full', '\n')
    VBFiles.writeText(fp2, 'build_src_filter = ${env.src_filter} -<pyProg_Generator_MobaLedLib/>', '\n')
    VBFiles.writeText(fp2, 'lib_deps = ${env.lib_deps}', '\n')
    VBFiles.writeText(fp2, '    EEProm', '\n')
    VBFiles.writeText(fp2, '    SPI', '\n')
    VBFiles.writeText(fp2, '    AnalogScanner=https://github.com/merose/AnalogScanner/archive/master.zip', '\n')
    # if not M38.Write_PIO_Extension(fp2):  # v1.16 (entfallen: einmal in [env])
    #     VBFiles.closeFile(fp2)  # v1.16 (entfallen)
    #     return fn_return_value  # v1.16 (entfallen)
    
    VBFiles.writeText(fp2, '', '\n')
    VBFiles.writeText(fp2, 'build_unflags = -Wall', '\n')
    VBFiles.writeText(fp2, '', '\n')
    VBFiles.writeText(fp2, 'upload_flags =', '\n')
    VBFiles.writeText(fp2, '    -u', '\n')
    VBFiles.writeText(fp2, '    -V', '\n')
    VBFiles.closeFile(fp2)
    fn_return_value = True
    return fn_return_value



def Create_Start_ESP32_Sub(ResultName, ComPort, BuildOptions, InoName, SrcDir, CPUType):
    CMD_Name = 'Start_ESP32_Sub.cmd'

    BuildOptOnly = String()

    OptParts = vbObjectInitialize(objtype=String)

    Board_Version = String()

    Tool_Version = String()

    fp = Integer()

    Name = String()

    kk = Integer()
    
    fn_return_value = ""
    #-------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    OptParts = Split(BuildOptions, ' ')
    if UBound(OptParts) >= 1:
        if OptParts(0) == '--board':
            BuildOptOnly = OptParts(1)
    if BuildOptOnly == '':
        P01.MsgBox(M09.Get_Language_Str('Fehler: die Build Optionen für den ESP32 sind ungültig:') + vbCr + '  \'' + BuildOptions + '\'', vbCritical, M09.Get_Language_Str('Ungültige Build Optionen'))
        return fn_return_value
    Board_Version = M37.Get_Lib_Version('esp32:esp32')
    if Board_Version == '':
        P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + '  \'' + 'ESP32 Board' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        return fn_return_value
    # don't check for this optional library only                          ' 12.11.21 Juergen
    # 12.11.21 Juergen
    #If Get_Lib_Version("U8g2") = "" Then
    #   MsgBox Get_Language_Str("Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:") & "  '" & "U8g2: Library for monochrome display" & "'", vbCritical, Get_Language_Str("Fehlende Erweiterung")
    #   Exit Function
    #End If
    #if M37.Get_Lib_Version('CAN') == '':    ' 01.08.22 Juergen - CAN is now embedded in src/MLL_CAN
    #    P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + '  \'' + 'CAN: Library for ESP32 CAN communication' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
    #    return fn_return_value
    # don't check for this optional library only                          ' 12.11.21 Juergen
    #If Get_Lib_Version("WifiManager") = "" Then
    #   MsgBox Get_Language_Str("Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:") & "  '" & "WifiManager: Library for ESP32 Wifi access" & "'", vbCritical, Get_Language_Str("Fehlende Erweiterung")
    #   Exit Function
    #End If
    if Board_Version != M37.Get_Required_Version('esp32:esp32'):
        P01.MsgBox(M09.Get_Language_Str('Fehler: Die notwendige Version der Arduino Erweiterung ist nicht installiert: ') + '  \'' + 'ESP32 Board ' + M37.Get_Required_Version('esp32:esp32') + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        return fn_return_value
    if M30.VersionStr_is_Greater(M37.Get_Required_Version('NmraDcc'), M37.Get_Lib_Version('NmraDcc')):
        P01.MsgBox(M09.Get_Language_Str('Fehler: Die notwendige Version der Arduino Erweiterung ist nicht installiert: ') + '  \'' + 'NmraDcc ' + M37.Get_Required_Version('NmraDcc') + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        return fn_return_value
    Tool_Version = M37.Get_Lib_Version('esp32:tools/esptool_py') #HLI 24.07.2024
    if Tool_Version == '':
        P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + vbCr + '  \'' + 'esptool_py' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        return fn_return_value
    fp = FreeFile()
    Name = SrcDir + CMD_Name
    # VB2PY (UntranslatedCode) On Error GoTo WriteError
    VBFiles.openFile(fp, Name, 'w') 
    VBFiles.writeText(fp, '@ECHO OFF', '\n')
    VBFiles.writeText(fp, 'REM This file was generated by \'' + PG.ThisWorkbook.Name + '\'  ' + Time, '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, 'REM Build script to compile an ESP32 for the MobaLedLib by Juergen', '\n')
    VBFiles.writeText(fp, 'REM', '\n')
    VBFiles.writeText(fp, 'REM When the script is called the first time all libraries have to be compiled', '\n')
    VBFiles.writeText(fp, 'REM This will take up to 3 minutes. When the ESP is updated the next time only', '\n')
    VBFiles.writeText(fp, 'REM the changed files have to be processed which will speed up the build process', '\n')
    VBFiles.writeText(fp, 'REM dramatically', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, 'REM Optional parameters:', '\n')
    VBFiles.writeText(fp, 'REM   rebuild     Rebuilds all (will take up to 3 minutes)', '\n')
    VBFiles.writeText(fp, 'REM   download    Send the hex file to the ESP', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, '', '\n')
    if M30.Win10_or_newer():
        VBFiles.writeText(fp, 'CHCP 65001 >NUL', '\n')
        
    if M28.Get_Bool_Config_Var("Use_PlatformIO") == False:
        M38.ConvertFastbuild()
        # 04.11.23: Juergen
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, "set ArduinoLib=" + GetShortPath(M30.DelLast(M02a.Get_Ardu_LibDir())), '\n')
        # 02.12.21: Juergen see forum post #7085
        VBFiles.writeText(fp, 'if not exist MyPrivateBuildScript.cmd (', '\n')
        VBFiles.writeText(fp, '       REM embedded Fast Build and Upload', '\n')
        # esp32:esp32:esp32:PSRAM=disabled,PartitionScheme=default,CPUFreq=240,FlashMode=qio,FlashFreq=80,FlashSize=4M,UploadSpeed=921600,DebugLevel=none -vid-pid=10C4_EA60
        VBFiles.writeText(fp, '       call :build "' + M30.FilePath(Find_ArduinoExe()) + '" "LEDs_AutoProg.ino" ' + ComPort + ' "' + BuildOptOnly + '" 115200  "%ArduinoLib%" esp32 %*', '\n')
        VBFiles.writeText(fp, ') else (', '\n')
        VBFiles.writeText(fp, '       REM user defined Build and Upload', '\n')
        VBFiles.writeText(fp, '       call MyPrivateBuildScript.cmd "' + M30.FilePath(Find_ArduinoExe()) + '" "LEDs_AutoProg.ino" ' + ComPort + ' "' + BuildOptions + '" 115200  "%ArduinoLib%" esp32 %*', '\n')
        VBFiles.writeText(fp, '       )', '\n')
        VBFiles.writeText(fp, 'IF ERRORLEVEL 1 ECHO Start_Arduino_Result: %ERRORLEVEL% > "Start_Arduino_Result.txt"', '\n')
        VBFiles.writeText(fp, 'goto :eof', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':build', '\n')
        VBFiles.writeText(fp, 'REM                                                                           **** ToDo: Aktualisieren ***', '\n')
        VBFiles.writeText(fp, 'REM Compile and flash time for ESP 14 sec on Hardis laptop', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, 'REM This file could be modified by the user to support special compiler switches', '\n')
        VBFiles.writeText(fp, 'REM It is called if the switch the "Schnelles Build und Upload verwenden:" in the \'Config\' sheet is enabled', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, 'REM Parameter:               Example', '\n')
        VBFiles.writeText(fp, 'REM  1: Arduino EXE Path:    "' + M30.FilePath(Find_ArduinoExe()) + '"', '\n')
        VBFiles.writeText(fp, 'REM  2: Ino Name:            "LEDs_AutoProg.ino"', '\n')
        VBFiles.writeText(fp, 'REM  3: Com port:            "COM3"', '\n')
        VBFiles.writeText(fp, 'REM  4: Build options:       "arduino:avr:nano:cpu=atmega328"', '\n')
        VBFiles.writeText(fp, 'REM  5: Baudrate:            "57600" or "115200"', '\n')
        VBFiles.writeText(fp, 'REM  6: Arduino Library path "%USERPROFILE%\\Documents\\Arduino\\libraries"', '\n')
        # VBFiles.writeText(fp, 'REM  7: CPU type:            "atmega328p, atmega4809, esp32"', '\n')  # v1.15 (entfallen)
        VBFiles.writeText(fp, 'REM  7: CPU type:            "atmega328p, esp32"', '\n')  # v1.15
        VBFiles.writeText(fp, 'REM  8: options:             "noflash|norebuild"', '\n')
        # 19.12.21: Jürgen: Added noflash option
        VBFiles.writeText(fp, 'REM  additional argument from caller', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, 'REM The program uses the captured and adapted command line from the Arduino IDE', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'SET aHome=%~1', '\n')
        VBFiles.writeText(fp, 'SET fqbn=%~4', '\n')
        VBFiles.writeText(fp, 'SET lib=%~6', '\n')
        VBFiles.writeText(fp, 'SET ESP32_BOARD_VERSION=' + Board_Version, '\n')
        VBFiles.writeText(fp, 'SET ESP32_TOOL_VERSION=' + Tool_Version, '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'call :short aTemp "%USERPROFILE%\\AppData\\Local\\Temp\\pyMobaLedLib_build\\ESP32"', '\n')
        VBFiles.writeText(fp, 'SET aCache=%aTemp%\\cache', '\n')
        VBFiles.writeText(fp, 'call :short packages "%USERPROFILE%' + M02.AppLoc_Ardu + 'packages"', '\n')
        VBFiles.writeText(fp, 'if not exist "%aTemp%\\Sketch"  md "%aTemp%\\Sketch"', '\n')
        VBFiles.writeText(fp, 'if not exist "%aCache%" md "%aCache%"', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'SetLocal EnableDelayedExpansion', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'copy "..\\LEDs_AutoProg\\LEDs_AutoProg.h" "%aTemp%\\Sketch" >nul:', '\n')
        VBFiles.writeText(fp, 'if errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '   echo can\'t copy ..\\LEDs_AutoProg\\LEDs_AutoProg.h to build folder', '\n')
        VBFiles.writeText(fp, '   exit /b 1', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'call ::getDirectory headerDir ..\\LEDs_AutoProg\\LEDs_AutoProg.h', '\n')
        VBFiles.writeText(fp, 'call ::getDirectory sketchDir %2', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if not "%headerDir%"=="%sketchDir%" (', '\n')
        VBFiles.writeText(fp, '   REM Necessary for rebuild         11.11.20:', '\n')
        VBFiles.writeText(fp, '   copy "..\\LEDs_AutoProg\\LEDs_AutoProg.h" . >nul:', '\n')
        VBFiles.writeText(fp, '   if errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '      echo can\'t copy ..\\LEDs_AutoProg\\LEDs_AutoProg.h to actual dir', '\n')
        VBFiles.writeText(fp, '      exit /b 1', '\n')
        VBFiles.writeText(fp, '      )', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, 'REM !! developer option copy additional files !!', '\n')
        VBFiles.writeText(fp, 'if exist AdditionalBuildFiles.txt (', '\n')
        VBFiles.writeText(fp, '   echo updating extra files', '\n')
        VBFiles.writeText(fp, '   for /F %%f in (AdditionalBuildFiles.txt) do (', '\n')
        VBFiles.writeText(fp, '      if exist "%%f" (', '\n')
        VBFiles.writeText(fp, '             echo update file %%f', '\n')
        VBFiles.writeText(fp, '             copy "%%f" "%aTemp%\\Sketch" >nul:', '\n')
        VBFiles.writeText(fp, '             if errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '                echo can\'t copy %%file to build folder', '\n')
        VBFiles.writeText(fp, '                exit /b 1', '\n')
        VBFiles.writeText(fp, '             )', '\n')
        VBFiles.writeText(fp, '      ) else (', '\n')
        VBFiles.writeText(fp, '             echo Additional build file \'%%f\' not found', '\n')
        VBFiles.writeText(fp, '             pause', '\n')
        VBFiles.writeText(fp, '             )', '\n')
        VBFiles.writeText(fp, '      )', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem check if prebuild targets exist and the current ino isn\'t newer', '\n')
        VBFiles.writeText(fp, 'set srcFile=%~2', '\n')
        VBFiles.writeText(fp, 'set cppFile=%aTemp%\\sketch\\%srcFile%.cpp', '\n')
        VBFiles.writeText(fp, '', '\n')
        ## VB2PY (CheckDirective) VB directive took path 1 on 1
        # 01.12.20: Copy the file therefore all functions must have a forward definition
        VBFiles.writeText(fp, 'copy "%srcFile%" "%cppFile%" /Y >nul:', '\n')
        #           Advantage: Changes in the ino file don't require a rebuild
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if exist "%aTemp%\\rebuildFailed.txt" (', '\n')
        VBFiles.writeText(fp, '   echo Last rebuild failed ;-(', '\n')
        #VBFiles.writeText(fp, '   echo Press ENTER to rebuild everything', '\n')
        # If the error is located in the .ino file Ctrl+C could be pressed here
        #VBFiles.writeText(fp, '   if "%8"=="" pause', '\n')
        VBFiles.writeText(fp, '   goto :rebuild', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem if the pre-build files are not there we need to do a complete new build', '\n')
        VBFiles.writeText(fp, 'if not exist "%cppFile%" (', '\n')
        VBFiles.writeText(fp, '   echo CPP File "%cppFile%" does\'n exist, rebuild ...', '\n')
        VBFiles.writeText(fp, '   goto :rebuild', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if "%8"=="rebuild" (', '\n')
        VBFiles.writeText(fp, '   echo Rebuild called from the command line', '\n')
        VBFiles.writeText(fp, '   goto :rebuild', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if "%8"=="flash" (', '\n')
        VBFiles.writeText(fp, '   goto :download', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem now get date/time of both files to see if time is equal', '\n')
        VBFiles.writeText(fp, 'FOR /F "tokens=* USEBACKQ" %%F IN (`forfiles /p "%atemp%\\sketch" /m "%srcFile%.cpp" /C "cmd /c echo @fdate @ftime"`) DO SET DATE1=%%F', '\n')
        VBFiles.writeText(fp, 'FOR /F "tokens=* USEBACKQ" %%F IN (`forfiles /m "%srcFile%" /C "cmd /c echo @fdate @ftime"`) DO SET DATE2=%%F', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'echo %srcFile%.cpp has date %date1%', '\n')
        VBFiles.writeText(fp, 'echo %srcFile% has date %date2%', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem if equal then srcfile isn\'t newer', '\n')
        VBFiles.writeText(fp, 'IF "%DATE1%"=="%DATE2%" goto fastbuild', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem now get the newest file', '\n')
        VBFiles.writeText(fp, 'rem to compare, both file must be in same directory', '\n')
        VBFiles.writeText(fp, 'copy "%srcFile%" "%aTemp%\\sketch\\" >nul:', '\n')
        VBFiles.writeText(fp, 'FOR /F %%i IN (\'DIR /B /O:D "%cppFile%" "%aTemp%\\sketch\\%srcFile%"\') DO SET NEWEST=%%i', '\n')
        VBFiles.writeText(fp, 'del "%aTemp%\\sketch\\%srcFile%" >nul:', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem check which file is newer, if source is new we need to run a arduino build to recreate the .ino.cpp file', '\n')
        VBFiles.writeText(fp, 'if "%NEWEST%"=="%srcFile%" (', '\n')
        VBFiles.writeText(fp, '   echo New file detected "%NEWEST%", rebuild...', '\n')
        VBFiles.writeText(fp, '   goto :rebuild', '\n')
        VBFiles.writeText(fp, '   ) ', '\n')
        VBFiles.writeText(fp, 'ECHO Newer file is %NEWEST%', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'goto :fastbuild', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':getDirectory <resultVar> <pathVar>', '\n')
        VBFiles.writeText(fp, '(', '\n')
        VBFiles.writeText(fp, '    set "%~1=%~d2%~p2"', '\n')
        VBFiles.writeText(fp, '    goto :eof', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':getShortName <resultVar> <filename>', '\n')
        VBFiles.writeText(fp, '(', '\n')
        VBFiles.writeText(fp, '    set %~1=%~s2', '\n')
        VBFiles.writeText(fp, '    goto :eof', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':fastbuild', '\n')
        VBFiles.writeText(fp, 'echo Running fastbuild', '\n')
        if Board_Version < "2.":
            VBFiles.writeText(fp, 'call Fastbuild.cmd %8', '\n')
        else:
            VBFiles.writeText(fp, 'call Fastbuild2.cmd %8', '\n')
        VBFiles.writeText(fp, 'if errorlevel 1 (', '\n')
        # 28.11.20: Additional check from Jürgen
        VBFiles.writeText(fp, '    rem use argument norebuild to avoid rebuild in this case of build error', '\n')
        VBFiles.writeText(fp, '    set rebuild=1') 
        VBFiles.writeText(fp, '    if ""%8""==""norebuild"" set rebuild=0') 
        VBFiles.writeText(fp, '    if ""%8""==""additional"" set rebuild=0') 
        VBFiles.writeText(fp, '') 
        VBFiles.writeText(fp, '    if "%rebuild%"=="1" (', '\n')                            #in case the librarys have been changed
        VBFiles.writeText(fp, '        rem in case that FastBuild.cmd returned errolevel 9 also a rebuild won\'t help', '\n')
        VBFiles.writeText(fp, '        if not errorlevel 9 (', '\n')
        VBFiles.writeText(fp, '            echo Fastbuild failed, trying a rebuild...', '\n')
        VBFiles.writeText(fp, '            goto rebuild', '\n')
        VBFiles.writeText(fp, '        )', '\n')
        VBFiles.writeText(fp, '    )', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'goto download', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':rebuild', '\n')
        VBFiles.writeText(fp, 'echo/', '\n')
        VBFiles.writeText(fp, 'echo Running rebuild... Be patient, this will take up to 3 minutes ;-(((', '\n')
        VBFiles.writeText(fp, 'echo/', '\n')
        VBFiles.writeText(fp, 'if exist "%aTemp%" del "%aTemp%" /s/q >nul:', '\n')
        VBFiles.writeText(fp, 'if exist "%aTemp%\\link.cmd" del "%aTemp%\\link.cmd"', '\n')
        VBFiles.writeText(fp, ':build', '\n')
        VBFiles.writeText(fp, 'echo %date% > "%aTemp%\\rebuildFailed.txt"', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'REM *** Call the arduino builder ***', '\n')
        VBFiles.writeText(fp, 'call :write "%aHome%\\arduino-builder" -compile -logger=human ^', '\n')
        VBFiles.writeText(fp, '     -hardware "%packages%" ^', '\n')
        VBFiles.writeText(fp, '     -tools "%aHome%\\tools-builder" ^', '\n')
        VBFiles.writeText(fp, '     -tools "%aHome%\\hardware\\tools\\avr" ^', '\n')
        VBFiles.writeText(fp, '     -built-in-libraries "%aHome%\\libraries" -libraries "%LIB%" ^', '\n')
        VBFiles.writeText(fp, '     -fqbn=%fqbn% -build-path "%aTemp%" ^', '\n')
        VBFiles.writeText(fp, '     -warnings=default ^', '\n')
        VBFiles.writeText(fp, '     -build-cache "%aCache%" ^', '\n')
        VBFiles.writeText(fp, '     -prefs=build.warn_data_percentage=75 ^', '\n')
        VBFiles.writeText(fp, '     -prefs=runtime.tools.avrdude.path="%aHome%\\hardware\\tools\\avr" ^', '\n')
        VBFiles.writeText(fp, '     -prefs=runtime.tools.avr-gcc.path="%aHome%\\hardware\\tools\\avr" >"%aTemp%\\compile.cmd"', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if exist AdditionalBuildOptions.txt (', '\n')
        VBFiles.writeText(fp, '  for /F "delims=" %%i in (AdditionalBuildOptions.txt) do call :write %%i >>"%aTemp%\\compile.cmd"', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, 'call :write %srcFile% >>"%aTemp%\\compile.cmd"', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'call "%aTemp%\\compile.cmd"', '\n')
        VBFiles.writeText(fp, 'if not errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '  if exist "%aTemp%\\rebuildFailed.txt" del "%aTemp%\\rebuildFailed.txt" >nul:', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':download', '\n')
        VBFiles.writeText(fp, 'if "%8"=="noflash" goto :EOF', '\n')                         #12.02.22: Juergen
        VBFiles.writeText(fp, 'if not errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '   set uploadTo=%3', '\n')
        VBFiles.writeText(fp, '   if not "%target%"=="" set uploadTo=%target%', '\n')
        VBFiles.writeText(fp, '   echo Uploading to !uploadTo!', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '   REM *** Flash program ***', '\n')
        VBFiles.writeText(fp, '   if "!uploadTo:~0,3!"=="COM" (', '\n')
        # 17.11.20: Added: 0x8000 ...
        # 11.03.21: Added: 0xE000 and 0x1000
        if Board_Version < "2.":
            VBFiles.writeText(fp, '          "%packages%\\esp32\\tools\\esptool_py\\%ESP32_TOOL_VERSION%/esptool.exe" --chip esp32 --port \\\\.\\!uploadTo! --baud 921600 --before default_reset --after hard_reset write_flash -z --flash_mode dio --flash_freq 80m --flash_size detect ' + ' 0xE000  "%packages%\\esp32\\hardware\\esp32\\%ESP32_BOARD_VERSION%/tools/partitions/boot_app0.bin"' + ' 0x1000  "%packages%\\esp32\\hardware\\esp32\\%ESP32_BOARD_VERSION%/tools/sdk/bin/bootloader_qio_80m.bin"' + ' 0x10000 "%aTemp%\\%srcFile%.bin"' + ' 0x8000  "%aTemp%\\%srcFile%.partitions.bin"', '\n')
        else:
            VBFiles.writeText(fp, '          "%packages%\\esp32\\tools\\esptool_py\\%ESP32_TOOL_VERSION%/esptool.exe" --chip esp32 --port \\\\.\\!uploadTo! --baud 921600 --before default_reset --after hard_reset write_flash -z --flash_mode dio --flash_freq 80m --flash_size detect ' + ' 0xE000  "%packages%\\esp32\\hardware\\esp32\\%ESP32_BOARD_VERSION%/tools/partitions/boot_app0.bin"' + ' 0x1000  "%aTemp%\\%srcFile%.bootloader.bin"' + ' 0x10000 "%aTemp%\\%srcFile%.bin"' + ' 0x8000  "%aTemp%\\%srcFile%.partitions.bin"', '\n')
                    
        VBFiles.writeText(fp, '   ) else (', '\n')
        VBFiles.writeText(fp, '          "%packages%\\esp32\\hardware\\esp32\\%ESP32_BOARD_VERSION%/tools/espota.exe" -i !uploadTo! -p 3232 --auth= -f "%aTemp%\\%srcFile%.bin"', '\n')
        VBFiles.writeText(fp, '          )', '\n')
        VBFiles.writeText(fp, '    REM *** caller expects a positive errorlevel in error case, but ESPTOOL returns errorlevel -1', '\n')
        VBFiles.writeText(fp, '    if not errorlevel 0 exit /b 1', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, 'Goto :EOF', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':: write a text without newline', '\n')
        VBFiles.writeText(fp, ':write', '\n')
        VBFiles.writeText(fp, 'echo | set /p x="%* "', '\n')
        VBFiles.writeText(fp, 'goto :eof', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':short', '\n')
        VBFiles.writeText(fp, 'set %1=%~s2', '\n')
        VBFiles.writeText(fp, 'goto :eof', '\n')
        VBFiles.writeText(fp, '', '\n')
    else:
        __Create_PIO_Build(fp, "esp32", ResultName, ComPort, SrcDir)     # 13.02.22: Juergen
    VBFiles.closeFile(fp)
    # VB2PY (UntranslatedCode) On Error GoTo 0
    fn_return_value = 'Call ' + CMD_Name
    #*HL if GetAsyncKeyState(VK_SHIFT) != 0:
    #*HL     fn_return_value = Create_Start_ESP32_Sub() + ' rebuild'
    return fn_return_value

    VBFiles.closeFile(fp)
    P01.MsgBox(M09.Get_Language_Str('Fehler beim schreiben der Datei \'') + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der Arduino Start Datei'))
    return fn_return_value

def Create_Start_ESP32_Sub_Linux(ResultName, ComPort, BuildOptions, InoName, SrcDir, CPUType):
    CMD_Name = 'Start_ESP32_Sub.cmd'

    BuildOptOnly = String()

    OptParts = vbObjectInitialize(objtype=String)

    Board_Version = String()

    Tool_Version = String()

    fp = Integer()

    Name = String()

    kk = Integer()
    #-------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    OptParts = Split(BuildOptions, ' ')
    if UBound(OptParts) >= 1:
        if OptParts(0) == '--board':
            BuildOptOnly = OptParts(1)
    if BuildOptOnly == '':
        P01.MsgBox(M09.Get_Language_Str('Fehler: die Build Optionen für den ESP32 sind ungültig:') + vbCr + '  \'' + BuildOptions + '\'', vbCritical, M09.Get_Language_Str('Ungültige Build Optionen'))
        return fn_return_value
    Board_Version = M37.Get_Lib_Version('esp32:esp32')
    if Board_Version == '':
        P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + '  \'' + 'ESP32 Board' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        return fn_return_value
    # don't check for this optional library only                          ' 12.11.21 Juergen
    # 12.11.21 Juergen
    #If Get_Lib_Version("U8g2") = "" Then
    #   MsgBox Get_Language_Str("Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:") & "  '" & "U8g2: Library for monochrome display" & "'", vbCritical, Get_Language_Str("Fehlende Erweiterung")
    #   Exit Function
    #End If
    #if M37.Get_Lib_Version('CAN') == '':    ' 01.08.22 Juergen - CAN is now embedded in src/MLL_CAN
    #    P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + '  \'' + 'CAN: Library for ESP32 CAN communication' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
    #    return fn_return_value
    # don't check for this optional library only                          ' 12.11.21 Juergen
    #If Get_Lib_Version("WifiManager") = "" Then
    #   MsgBox Get_Language_Str("Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:") & "  '" & "WifiManager: Library for ESP32 Wifi access" & "'", vbCritical, Get_Language_Str("Fehlende Erweiterung")
    #   Exit Function
    #End If
    if Board_Version != M37.Get_Required_Version('esp32:esp32'):
        P01.MsgBox(M09.Get_Language_Str('Fehler: Die notwendige Version der Arduino Erweiterung ist nicht installiert: ') + '  \'' + 'ESP32 Board ' + M37.Get_Required_Version('esp32:esp32') + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        return fn_return_value
    if M30.VersionStr_is_Greater(M37.Get_Required_Version('NmraDcc'), M37.Get_Lib_Version('NmraDcc')):
        P01.MsgBox(M09.Get_Language_Str('Fehler: Die notwendige Version der Arduino Erweiterung ist nicht installiert: ') + '  \'' + 'NmraDcc ' + M37.Get_Required_Version('NmraDcc') + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        return fn_return_value
    Tool_Version = M37.Get_Lib_Version('esp32:tools/esptool_py')
    if Tool_Version == '':
        P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + vbCr + '  \'' + 'esptool_py' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        return fn_return_value
    #fp = FreeFile()
    #Name = SrcDir + CMD_Name
    # VB2PY (UntranslatedCode) On Error GoTo WriteError
    #VBFiles.openFile(fp, Name, 'w') 
    #VBFiles.writeText(fp, '@ECHO OFF', '\n')
    #VBFiles.writeText(fp, 'REM This file was generated by \'' + PG.ThisWorkbook.Name + '\'  ' + Time, '\n')
    #VBFiles.writeText(fp, '', '\n')
    #VBFiles.writeText(fp, 'REM Build script to compile an ESP32 for the MobaLedLib by Juergen', '\n')
    #VBFiles.writeText(fp, 'REM', '\n')
    #VBFiles.writeText(fp, 'REM When the script is called the first time all libraries have to be compiled', '\n')
    #VBFiles.writeText(fp, 'REM This will tace up to 3 minutes. When the ESP is updated the next time only', '\n')
    #VBFiles.writeText(fp, 'REM the changed files have to be processed which will speed up the build process', '\n')
    #VBFiles.writeText(fp, 'REM dramatically', '\n')
    #VBFiles.writeText(fp, '', '\n')
    #VBFiles.writeText(fp, 'REM Optional parameters:', '\n')
    #VBFiles.writeText(fp, 'REM   rebuild     Rebuilds all (will take up to 3 minutes)', '\n')
    #VBFiles.writeText(fp, 'REM   download    Send the hex file to the ESP', '\n')
    #VBFiles.writeText(fp, '', '\n')
    #VBFiles.writeText(fp, '', '\n')
    #if M30.Win10_or_newer():
    #    VBFiles.writeText(fp, 'CHCP 65001 >NUL', '\n')
        
    if M28.Get_Bool_Config_Var("Use_PlatformIO") == False:
        M38.ConvertFastbuild()
        # 04.11.23: Juergen
        #VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, "set ArduinoLib=" + GetShortPath(M30.DelLast(M02a.Get_Ardu_LibDir())), '\n')
        # 02.12.21: Juergen see forum post #7085
        VBFiles.writeText(fp, 'if not exist MyPrivateBuildScript.cmd (', '\n')
        VBFiles.writeText(fp, '       REM embedded Fast Build and Upload', '\n')
        # esp32:esp32:esp32:PSRAM=disabled,PartitionScheme=default,CPUFreq=240,FlashMode=qio,FlashFreq=80,FlashSize=4M,UploadSpeed=921600,DebugLevel=none -vid-pid=10C4_EA60
        VBFiles.writeText(fp, '       call :build "' + M30.FilePath(Find_ArduinoExe()) + '" "LEDs_AutoProg.ino" ' + ComPort + ' "' + BuildOptOnly + '" 115200  "%ArduinoLib%" esp32 %*', '\n')
        VBFiles.writeText(fp, ') else (', '\n')
        VBFiles.writeText(fp, '       REM user defined Build and Upload', '\n')
        VBFiles.writeText(fp, '       call MyPrivateBuildScript.cmd "' + M30.FilePath(Find_ArduinoExe()) + '" "LEDs_AutoProg.ino" ' + ComPort + ' "' + BuildOptions + '" 115200  "%ArduinoLib%" esp32 %*', '\n')
        VBFiles.writeText(fp, '       )', '\n')
        VBFiles.writeText(fp, 'IF ERRORLEVEL 1 ECHO Start_Arduino_Result: %ERRORLEVEL% > "Start_Arduino_Result.txt"', '\n')
        VBFiles.writeText(fp, 'goto :eof', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':build', '\n')
        VBFiles.writeText(fp, 'REM                                                                           **** ToDo: Aktualisieren ***', '\n')
        VBFiles.writeText(fp, 'REM Compile and flash time for ESP 14 sec on Hardis laptop', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, 'REM This file could be modified by the user to support special compiler switches', '\n')
        VBFiles.writeText(fp, 'REM It is called if the switch the "Schnelles Build und Upload verwenden:" in the \'Config\' sheet is enabled', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, 'REM Parameter:               Example', '\n')
        VBFiles.writeText(fp, 'REM  1: Arduino EXE Path:    "' + M30.FilePath(Find_ArduinoExe()) + '"', '\n')
        VBFiles.writeText(fp, 'REM  2: Ino Name:            "LEDs_AutoProg.ino"', '\n')
        VBFiles.writeText(fp, 'REM  3: Com port:            "COM3"', '\n')
        VBFiles.writeText(fp, 'REM  4: Build options:       "arduino:avr:nano:cpu=atmega328"', '\n')
        VBFiles.writeText(fp, 'REM  5: Baudrate:            "57600" or "115200"', '\n')
        VBFiles.writeText(fp, 'REM  6: Arduino Library path "%USERPROFILE%\\Documents\\Arduino\\libraries"', '\n')
        # VBFiles.writeText(fp, 'REM  7: CPU type:            "atmega328p, atmega4809, esp32"', '\n')  # v1.15 (entfallen)
        VBFiles.writeText(fp, 'REM  7: CPU type:            "atmega328p, esp32"', '\n')  # v1.15
        VBFiles.writeText(fp, 'REM  8: options:             ""noflash|norebuild""', '\n')
        # 19.12.21: Jürgen: Added noflash option
        VBFiles.writeText(fp, 'REM  additional argument from caller', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, 'REM The program uses the captured and adapted command line from the Arduino IDE', '\n')
        VBFiles.writeText(fp, 'REM', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'SET aHome=%~1', '\n')
        VBFiles.writeText(fp, 'SET fqbn=%~4', '\n')
        VBFiles.writeText(fp, 'SET lib=%~6', '\n')
        VBFiles.writeText(fp, 'SET ESP32_BOARD_VERSION=' + Board_Version, '\n')
        VBFiles.writeText(fp, 'SET ESP32_TOOL_VERSION=' + Tool_Version, '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'call :short aTemp "%USERPROFILE%\\AppData\\Local\\Temp\\pyMobaLedLib_build\\ESP32"', '\n')
        VBFiles.writeText(fp, 'SET aCache=%aTemp%\\cache', '\n')
        VBFiles.writeText(fp, 'call :short packages "%USERPROFILE%' + M02.AppLoc_Ardu + 'packages"', '\n')
        VBFiles.writeText(fp, 'if not exist "%aTemp%\\Sketch"  md "%aTemp%\\Sketch"', '\n')
        VBFiles.writeText(fp, 'if not exist "%aCache%" md "%aCache%"', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'SetLocal EnableDelayedExpansion', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'copy "..\\LEDs_AutoProg\\LEDs_AutoProg.h" "%aTemp%\\Sketch" >nul:', '\n')
        VBFiles.writeText(fp, 'if errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '   echo can\'t copy ..\\LEDs_AutoProg\\LEDs_AutoProg.h to build folder', '\n')
        VBFiles.writeText(fp, '   exit /b 1', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'call ::getDirectory headerDir ..\\LEDs_AutoProg\\LEDs_AutoProg.h', '\n')
        VBFiles.writeText(fp, 'call ::getDirectory sketchDir %2', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if not "%headerDir%"=="%sketchDir%" (', '\n')
        VBFiles.writeText(fp, '   REM Necessary for rebuild         11.11.20:', '\n')
        VBFiles.writeText(fp, '   copy "..\\LEDs_AutoProg\\LEDs_AutoProg.h" . >nul:', '\n')
        VBFiles.writeText(fp, '   if errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '      echo can\'t copy ..\\LEDs_AutoProg\\LEDs_AutoProg.h to actual dir', '\n')
        VBFiles.writeText(fp, '      exit /b 1', '\n')
        VBFiles.writeText(fp, '      )', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, 'REM !! developer option copy additional files !!', '\n')
        VBFiles.writeText(fp, 'if exist AdditionalBuildFiles.txt (', '\n')
        VBFiles.writeText(fp, '   echo updating extra files', '\n')
        VBFiles.writeText(fp, '   for /F %%f in (AdditionalBuildFiles.txt) do (', '\n')
        VBFiles.writeText(fp, '      if exist "%%f" (', '\n')
        VBFiles.writeText(fp, '             echo update file %%f', '\n')
        VBFiles.writeText(fp, '             copy "%%f" "%aTemp%\\Sketch" >nul:', '\n')
        VBFiles.writeText(fp, '             if errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '                echo can\'t copy %%file to build folder', '\n')
        VBFiles.writeText(fp, '                exit /b 1', '\n')
        VBFiles.writeText(fp, '             )', '\n')
        VBFiles.writeText(fp, '      ) else (', '\n')
        VBFiles.writeText(fp, '             echo Additional build file \'%%f\' not found', '\n')
        VBFiles.writeText(fp, '             pause', '\n')
        VBFiles.writeText(fp, '             )', '\n')
        VBFiles.writeText(fp, '      )', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem check if prebuild targets exist and the current ino isn\'t newer', '\n')
        VBFiles.writeText(fp, 'set srcFile=%~2', '\n')
        VBFiles.writeText(fp, 'set cppFile=%aTemp%\\sketch\\%srcFile%.cpp', '\n')
        VBFiles.writeText(fp, '', '\n')
        ## VB2PY (CheckDirective) VB directive took path 1 on 1
        # 01.12.20: Copy the file therefore all functions must have a forward definition
        VBFiles.writeText(fp, 'copy "%srcFile%" "%cppFile%" /Y >nul:', '\n')
        #           Advantage: Changes in the ino file don't require a rebuild
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if exist "%aTemp%\\rebuildFailed.txt" (', '\n')
        VBFiles.writeText(fp, '   echo Last rebuild failed ;-(', '\n')
        VBFiles.writeText(fp, '   echo Press ENTER to rebuild everything', '\n')
        # If the error is located in the .ino file Ctrl+C could be pressed here
        VBFiles.writeText(fp, '   if ""%8""=="""" pause', '\n')
        VBFiles.writeText(fp, '   goto :rebuild', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem if the pre-build files are not there we need to do a complete new build', '\n')
        VBFiles.writeText(fp, 'if not exist "%cppFile%" (', '\n')
        VBFiles.writeText(fp, '   echo CPP File "%cppFile%" does\'n exist, rebuild ...', '\n')
        VBFiles.writeText(fp, '   goto :rebuild', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if "%8"=="rebuild" (', '\n')
        VBFiles.writeText(fp, '   echo Rebuild called from the command line', '\n')
        VBFiles.writeText(fp, '   goto :rebuild', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if "%8"=="flash" (', '\n')
        VBFiles.writeText(fp, '   goto :download', '\n')
        VBFiles.writeText(fp, '   )', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem now get date/time of both files to see if time is equal', '\n')
        VBFiles.writeText(fp, 'FOR /F "tokens=* USEBACKQ" %%F IN (`forfiles /p "%atemp%\\sketch" /m "%srcFile%.cpp" /C "cmd /c echo @fdate @ftime"`) DO SET DATE1=%%F', '\n')
        VBFiles.writeText(fp, 'FOR /F "tokens=* USEBACKQ" %%F IN (`forfiles /m "%srcFile%" /C "cmd /c echo @fdate @ftime"`) DO SET DATE2=%%F', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'echo %srcFile%.cpp has date %date1%', '\n')
        VBFiles.writeText(fp, 'echo %srcFile% has date %date2%', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem if equal then srcfile isn\'t newer', '\n')
        VBFiles.writeText(fp, 'IF "%DATE1%"=="%DATE2%" goto fastbuild', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem now get the newest file', '\n')
        VBFiles.writeText(fp, 'rem to compare, both file must be in same directory', '\n')
        VBFiles.writeText(fp, 'copy "%srcFile%" "%aTemp%\\sketch\\" >nul:', '\n')
        VBFiles.writeText(fp, 'FOR /F %%i IN (\'DIR /B /O:D "%cppFile%" "%aTemp%\\sketch\\%srcFile%"\') DO SET NEWEST=%%i', '\n')
        VBFiles.writeText(fp, 'del "%aTemp%\\sketch\\%srcFile%" >nul:', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'rem check which file is newer, if source is new we need to run a arduino build to recreate the .ino.cpp file', '\n')
        VBFiles.writeText(fp, 'if "%NEWEST%"=="%srcFile%" (', '\n')
        VBFiles.writeText(fp, '   echo New file detected "%NEWEST%", rebuild...', '\n')
        VBFiles.writeText(fp, '   goto :rebuild', '\n')
        VBFiles.writeText(fp, '   ) ', '\n')
        VBFiles.writeText(fp, 'ECHO Newer file is %NEWEST%', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'goto :fastbuild', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':getDirectory <resultVar> <pathVar>', '\n')
        VBFiles.writeText(fp, '(', '\n')
        VBFiles.writeText(fp, '    set "%~1=%~d2%~p2"', '\n')
        VBFiles.writeText(fp, '    goto :eof', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':getShortName <resultVar> <filename>', '\n')
        VBFiles.writeText(fp, '(', '\n')
        VBFiles.writeText(fp, '    set %~1=%~s2', '\n')
        VBFiles.writeText(fp, '    goto :eof', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':fastbuild', '\n')
        VBFiles.writeText(fp, 'echo Running fastbuild', '\n')
        VBFiles.writeText(fp, 'call Fastbuild.cmd %8', '\n')
        VBFiles.writeText(fp, 'if errorlevel 1 (', '\n')
        # 28.11.20: Additional check from Jürgen
        VBFiles.writeText(fp, '    rem use argument norebuild to avoid rebuild in this case of build error', '\n')
        VBFiles.writeText(fp, '    set rebuild=1') 
        VBFiles.writeText(fp, '    if ""%8""==""norebuild"" set rebuild=0') 
        VBFiles.writeText(fp, '    if ""%8""==""additional"" set rebuild=0') 
        VBFiles.writeText(fp, '') 
        VBFiles.writeText(fp, '    if "%rebuild%"=="1" (', '\n')                            #in case the librarys have been changed
        VBFiles.writeText(fp, '        rem in case that FastBuild.cmd returned errolevel 9 also a rebuild won\'t help', '\n')
        VBFiles.writeText(fp, '        if not errorlevel 9 (', '\n')
        VBFiles.writeText(fp, '            echo Fastbuild failed, trying a rebuild...', '\n')
        VBFiles.writeText(fp, '            goto rebuild', '\n')
        VBFiles.writeText(fp, '        )', '\n')
        VBFiles.writeText(fp, '    )', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'goto download', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':rebuild', '\n')
        VBFiles.writeText(fp, 'echo.', '\n')
        VBFiles.writeText(fp, 'echo Running rebuild... Be patient, this will take up to 3 minutes ;-(((', '\n')
        VBFiles.writeText(fp, 'echo.', '\n')
        VBFiles.writeText(fp, 'if exist "%aTemp%" del "%aTemp%" /s/q >nul:', '\n')
        VBFiles.writeText(fp, 'if exist "%aTemp%\\link.cmd" del "%aTemp%\\link.cmd"', '\n')
        VBFiles.writeText(fp, 'echo %date% > "%aTemp%\\rebuildFailed.txt"', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'REM *** Call the arduino builder ***', '\n')
        VBFiles.writeText(fp, 'call :write "%aHome%\\arduino-builder" -compile -logger=human ^', '\n')
        VBFiles.writeText(fp, '     -hardware "%packages%" ^', '\n')
        VBFiles.writeText(fp, '     -tools "%aHome%\\tools-builder" ^', '\n')
        VBFiles.writeText(fp, '     -tools "%aHome%\\hardware\\tools\\avr" ^', '\n')
        VBFiles.writeText(fp, '     -built-in-libraries "%aHome%\\libraries" -libraries "%LIB%" ^', '\n')
        VBFiles.writeText(fp, '     -fqbn=%fqbn% -build-path "%aTemp%" ^', '\n')
        VBFiles.writeText(fp, '     -warnings=default ^', '\n')
        VBFiles.writeText(fp, '     -build-cache "%aCache%" ^', '\n')
        VBFiles.writeText(fp, '     -prefs=build.warn_data_percentage=75 ^', '\n')
        VBFiles.writeText(fp, '     -prefs=runtime.tools.avrdude.path="%aHome%\\hardware\\tools\\avr" ^', '\n')
        VBFiles.writeText(fp, '     -prefs=runtime.tools.avr-gcc.path="%aHome%\\hardware\\tools\\avr" >"%aTemp%\\compile.cmd"', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'if exist AdditionalBuildOptions.txt (', '\n')
        VBFiles.writeText(fp, '  for /F "delims=" %%i in (AdditionalBuildOptions.txt) do call :write %%i >>"%aTemp%\\compile.cmd"', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, 'call :write %srcFile% >>"%aTemp%\\compile.cmd"', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, 'call "%aTemp%\\compile.cmd"', '\n')
        VBFiles.writeText(fp, 'if not errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '  if exist "%aTemp%\\rebuildFailed.txt" del "%aTemp%\\rebuildFailed.txt" >nul:', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':download', '\n')
        
        if PG.global_controller.execute_upload:
            VBFiles.writeText(fp, 'if "%8"=="noflash" goto :EOF', '\n')                         #12.02.22: Juergen
        else:
            VBFiles.writeText(fp, 'goto :EOF', '\n')                         #30.1.2025 Harold no flash 
        VBFiles.writeText(fp, 'if not errorlevel 1 (', '\n')
        VBFiles.writeText(fp, '   set uploadTo=%3', '\n')
        VBFiles.writeText(fp, '   if not "%target%"=="" set uploadTo=%target%', '\n')
        VBFiles.writeText(fp, '   echo Uploading to !uploadTo!', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, '   REM *** Flash program ***', '\n')
        VBFiles.writeText(fp, '   if "!uploadTo:~0,3!"=="COM" (', '\n')
        # 17.11.20: Added: 0x8000 ...
        # 11.03.21: Added: 0xE000 and 0x1000
        VBFiles.writeText(fp, '          "%packages%\\esp32\\tools\\esptool_py\\%ESP32_TOOL_VERSION%/esptool.exe" --chip esp32 --port \\\\.\\!uploadTo! --baud 921600 --before default_reset --after hard_reset write_flash -z --flash_mode dio --flash_freq 80m --flash_size detect ' + ' 0xE000  "%packages%\\esp32\\hardware\\esp32\\%ESP32_BOARD_VERSION%/tools/partitions/boot_app0.bin"' + ' 0x1000  "%packages%\\esp32\\hardware\\esp32\\%ESP32_BOARD_VERSION%/tools/sdk/bin/bootloader_qio_80m.bin"' + ' 0x10000 "%aTemp%\\%srcFile%.bin"' + ' 0x8000  "%aTemp%\\%srcFile%.partitions.bin"', '\n')
        VBFiles.writeText(fp, '   ) else (', '\n')
        VBFiles.writeText(fp, '          "%packages%\\esp32\\hardware\\esp32\\%ESP32_BOARD_VERSION%/tools/espota.exe" -i !uploadTo! -p 3232 --auth= -f "%aTemp%\\%srcFile%.bin"', '\n')
        VBFiles.writeText(fp, '          )', '\n')
        VBFiles.writeText(fp, '    REM *** caller expects a positive errorlevel in error case, but ESPTOOL returns errorlevel -1', '\n')
        VBFiles.writeText(fp, '    if not errorlevel 0 exit /b 1', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ')', '\n')
        VBFiles.writeText(fp, 'Goto :EOF', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':: write a text without newline', '\n')
        VBFiles.writeText(fp, ':write', '\n')
        VBFiles.writeText(fp, 'echo | set /p x="%* "', '\n')
        VBFiles.writeText(fp, 'goto :eof', '\n')
        VBFiles.writeText(fp, '', '\n')
        VBFiles.writeText(fp, ':short', '\n')
        VBFiles.writeText(fp, 'set %1=%~s2', '\n')
        VBFiles.writeText(fp, 'goto :eof', '\n')
        VBFiles.writeText(fp, '', '\n')
    else:
        __Create_PIO_Build(fp, "esp32", ResultName, ComPort, SrcDir)     # 13.02.22: Juergen
    VBFiles.closeFile(fp)
    # VB2PY (UntranslatedCode) On Error GoTo 0
    fn_return_value = 'Call ' + CMD_Name
    #*HL if GetAsyncKeyState(VK_SHIFT) != 0:
    #*HL     fn_return_value = Create_Start_ESP32_Sub() + ' rebuild'
    return fn_return_value

    VBFiles.closeFile(fp)
    P01.MsgBox(M09.Get_Language_Str('Fehler beim schreiben der Datei \'') + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der Arduino Start Datei'))
    return fn_return_value

def Create_Cmd_file(ResultName, ComPort, BuildOptions, InoName, Mode, SrcDir, CPUType):
    USE_SUBCOMMAND = True

    CommandStr = String()

    BuildDir = String()

    BuildDirForScript = Variant()

    fp = Integer()

    Name = String()

    i = Integer()
    
    fn_return_value = ""
    #----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    # Arduino start Parameters see:
    #   https://github.com/arduino/Arduino/blob/master/build/shared/manpage.adoc
    #   https://forum.arduino.cc/index.php?topic=550577.0
    #   http://inotool.org/
    # 26.09.19:
    # Manchmal Spinnt der Compiler. Er erzeugt seltsame Fehlermeldungen:
    #    " internal compiler error: Segmentation fault "
    # Wenn der Fehler ein mal komm, dann muss irgend was am Programm verädert werden,
    # dann geht es meißtens wieder. Dann kann man die Änderung auch wieder rückgängig
    # machen ohne das der Fehler wieder auftritt ;-(
    #
    # Wenn man das Verzeichnis "C:\Users\Hardi\AppData\Arduino_Build_23_B.LEDs_AutoProg"
    # löscht, dann geht es auch ohne Änderung am Programm.
    #
    # Das Weglassen des Kommandozeilenschalters "--preserve-temp-files" bringt nichts.
    # Das Problem ist hier beschrieben:
    #  https://github.com/arduino/Arduino/issues/8821
    #  https://github.com/arduino/Arduino/issues/7949
    # Im zweiten Post wird behauptet, dass der Fehler mit der Version 1.8.10 nicht mehr auftritt.
    # Dummerweise produziert diese sehr viele Debug Meldungen.
    #
    # Ich habe jetzt mal das Neueste Board Paket für den Nano (1.8.1) Installiert. Mal schauen ob es
    # jetzt besser ist. Dummerweise habe ich mir nicht gemerkt welches Board Paket ich vorher hatte.
    # Es war irgend was mit 1.6?
    # remove "'" in front of the --board options
    BuildOptions = BuildOptions.replace("'", "")    
    
    Debug.Print("Create_Cmd_file")
    if Dir(SrcDir + ResultName) != '':
        Kill(SrcDir + ResultName)
        # 16.03.20: Added Thisworkbook...
    ## VB2PY (CheckDirective) VB directive took path 1 on 1
    # Use a separate Build directory. => Speed up 12 sec instead of 18
    BuildDir = Replace(Environ('APPDATA'), 'Roaming', '') + 'Arduino_Build_' + Replace(InoName, '.ino', '')
    BuildDirForScript = '%APPDATA%/../' + 'Arduino_Build_' + Replace(InoName, '.ino', '')
    if Dir(BuildDir + '/.') == '':
        # VB2PY (UntranslatedCode) On Error Resume Next
        MkDir(BuildDir)
        # VB2PY (UntranslatedCode) On Error GoTo 0
        BuildDirForScript = '%APPDATA%/../' + 'Arduino_Build_' + Replace(InoName, '.ino', '')
        #Debug.Print "BuildDir='" & BuildDir & "'"
    # Other options:  --verbose-build --verbose-upload"
    #   Boards  see: C:\P<rogram Files (x86)\Arduino\hardware\arduino\avr\boards.txt
    #   New Bootloader: nano.menu.cpu.atmega328=ATmega328P
    CommandStr = '"' + Find_ArduinoExe() + '" "' + InoName + '" --upload --port \\\\.\\' + ComPort + ' ' + BuildOptions

    if BuildDirForScript != '':
        CommandStr = CommandStr + ' --pref build.path="' + BuildDirForScript + '"' + ' --preserve-temp-files'
    if USE_SUBCOMMAND:
        if M02a.Get_BoardTyp() == M02.HT_ESP32:
            CommandStr = Create_Start_ESP32_Sub(ResultName, ComPort, BuildOptions, InoName, SrcDir, CPUType)
        else:
            CommandStr = Create_Start_Sub(M02a.Get_BoardTyp(), ResultName, ComPort, BuildOptions, InoName, SrcDir, CPUType)
        if CommandStr == '':
            return fn_return_value
    # filter the SerialDiscovery messages                                     ' 16.03.20:
    #CommandStr = CommandStr & " 2>&1 | find /v "" StatusLogger "" | find /v ""serial.SerialDiscovery"" | find /v ""fungsvorgang..."""
    fp = FreeFile()
    Name = SrcDir + 'Start_Arduino.cmd'
    # VB2PY (UntranslatedCode) On Error GoTo WriteError
    VBFiles.openFile(fp, Name, 'w') 
    VBFiles.writeText(fp, '@ECHO OFF', '\n')
    VBFiles.writeText(fp, 'REM This file was generated by \'' + PG.ThisWorkbook.Name + '\'  ' + Time, '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, 'if exist "' + ResultName + '" del "' + ResultName + '"', '\n')
    if (Mode == 'Left'):
        VBFiles.writeText(fp, 'COLOR 1F', '\n')
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
        VBFiles.writeText(fp, 'ECHO    "    Zum                                                                  "', '\n')
        VBFiles.writeText(fp, 'ECHO    "     PC                    Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 20) + ' by Hardi  "', '\n')
        VBFiles.writeText(fp, 'ECHO    "      \\\\                                                                 "', '\n')
        VBFiles.writeText(fp, 'ECHO    "       \\\\                                                                "', '\n')
        VBFiles.writeText(fp, 'ECHO    "    ____\\\\___________________                                            "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  | [_] | | [_] |[oo]    |  ' + M09.Get_Language_Str('Achtung: Es muss der linke               "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('Arduino mit dem PC verbunden             "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('sein.                                    "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  | LED | |     |        |                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  | Nano| |     |        |  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |_____| |_____| [O]    |                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "                                                                         "', '\n')
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
    elif (Mode == 'Right'):
        VBFiles.writeText(fp, 'COLOR 2F', '\n')
        if (M25.Page_ID == 'DCC'):
            RightName = ' DCC '
        elif (M25.Page_ID == 'Selectrix'):
            RightName = ' S X '
        elif (M25.Page_ID == 'LNet'):
            RightName = 'LNET'
        else:
            P01.MsgBox('Interner Fehler: Unbekante M25.Page_ID: \'' + M25.Page_ID + '\'', vbCritical, 'Interner Fehler')
            M30.EndProg()
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
        VBFiles.writeText(fp, 'ECHO    "            Zum                                                          "', '\n')
        VBFiles.writeText(fp, 'ECHO    "             PC            Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 20) + ' by Hardi  "', '\n')
        VBFiles.writeText(fp, 'ECHO    "              \\\\                                                         "', '\n')
        VBFiles.writeText(fp, 'ECHO    "               \\\\                                                        "', '\n')
        VBFiles.writeText(fp, 'ECHO    "    ____________\\\\___________                                            "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  | [_] | | [_] |[oo]    |  ' + M09.Get_Language_Str('Achtung: Es muss der rechte              "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('Arduino mit dem PC verbunden             "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('sein.                                    "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |' + RightName + '|        |                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | | Nano|        |  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |_____| |_____| [O]    |                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "                                                                         "', '\n')
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
    elif (Mode == 'CAN'):
        VBFiles.writeText(fp, 'COLOR 3F', '\n')
        # White on Aqua
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
        VBFiles.writeText(fp, 'ECHO    "    Zum                                                                  "', '\n')
        VBFiles.writeText(fp, 'ECHO    "     PC                    Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 20) + ' by Hardi  "', '\n')
        VBFiles.writeText(fp, 'ECHO    "      \\\\                                                                 "', '\n')
        VBFiles.writeText(fp, 'ECHO    "       \\\\                                                                "', '\n')
        VBFiles.writeText(fp, 'ECHO    "    ____\\\\___________________                                            "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  | [_] |O _________    _|  ' + M09.Get_Language_Str('Achtung: Es wird nur der linke           "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |         |  |C|  ' + M09.Get_Language_Str('Arduino und ein MCP2515 CAN Modul        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | | MCP2515 |  |A|  ' + M09.Get_Language_Str('verwendet.                               "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  | LED | |   CAN   |  |N|                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  | Nano| |  Modul  |   ~|  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     | |_________|    |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |     |                |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |  |_____|         [O]    |                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "                                                                         "', '\n')
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
    elif (Mode == M02.HT_ESP32):
        # 13.11.20:
        VBFiles.writeText(fp, 'COLOR 1E', '\n')
        # Yellow on Blue
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
        VBFiles.writeText(fp, 'ECHO    "        Zum                                                              "', '\n')
        VBFiles.writeText(fp, 'ECHO    "         PC                Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 19) + ' by Juergen "', '\n')
        VBFiles.writeText(fp, 'ECHO    "          \\\\                                                   and Hardi "', '\n')
        VBFiles.writeText(fp, 'ECHO    "           \\\\                                                            "', '\n')
        VBFiles.writeText(fp, 'ECHO    "    ________\\\\_______________                                            "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | # [_] # |  [oo]   _|  ' + M09.Get_Language_Str('Achtung: Es wird nur ein ESP32           "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    |         |  DCC   |C|  ' + M09.Get_Language_Str('         Modul verwendet.                "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | ::::::: |        |A|                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    |  _____  |        |N|                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | |     | |         ~|  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | |ESP32| |          |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | |_____| |          |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    |_________|   [O]    |                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "                                                                         "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   ' + M30.AddSpaceToLen(M09.Get_Language_Str("Bleibt es bei 'Connecting....' stehen: am ESP32 die Taste BOOT"), 70) + '"', '\n')  # v1.01
        VBFiles.writeText(fp, 'ECHO    "   ' + M30.AddSpaceToLen(M09.Get_Language_Str("gedrueckt halten, bis 'Writing at ...' erscheint."), 70) + '"', '\n')  # v1.01
        VBFiles.writeText(fp, 'ECHO    "                                                                         "', '\n')  # v1.01
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
    elif (Mode == M02.HT_PICO):
        # 18.04.21:
        VBFiles.writeText(fp, 'COLOR 0E', '\n')
        # Yellow on Black
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
        VBFiles.writeText(fp, 'ECHO    "        Zum                                                              "', '\n')
        VBFiles.writeText(fp, 'ECHO    "         PC                Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 19) + ' by Juergen "', '\n')
        VBFiles.writeText(fp, 'ECHO    "          \\\\                                                   and Hardi "', '\n')
        VBFiles.writeText(fp, 'ECHO    "           \\\\                                                            "', '\n')
        VBFiles.writeText(fp, 'ECHO    "    ________\\\\_______________                                            "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | # [_] # |  [oo]   _|  ' + M09.Get_Language_Str('Achtung: Es wird nur ein Raspberry PICO  "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    |         |  DCC   |C|  ' + M09.Get_Language_Str('         Modul verwendet.                "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | ::::::: |        |A|                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    |  _____  |        |N|                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | |     | |         ~|  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | |PICO | |          |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    | |_____| |          |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    |_________|   [O]    |                                           "', '\n')
        VBFiles.writeText(fp, 'ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
        VBFiles.writeText(fp, 'ECHO    "                                                                         "', '\n')
        VBFiles.writeText(fp, 'ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
    VBFiles.writeText(fp, '', '\n')
    if M30.Win10_or_newer():
        # 28.06.20: The find command dosn't work with this code page at Win7 for some reasons. It waits endless ?!?
        VBFiles.writeText(fp, 'CHCP 65001 >NUL', '\n')
    VBFiles.writeText(fp, 'ECHO|SET /p="Verzeichnis: "', '\n')
    # Echo without linefeed
    VBFiles.writeText(fp, 'CD', '\n')
    # show the current directory for debugging
    VBFiles.writeText(fp, 'ECHO/', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, CommandStr, '\n')
    #Print #fp, "Pause"   ' Debug
    VBFiles.writeText(fp, 'ECHO/', '\n')
    VBFiles.writeText(fp, '', '\n')
    if USE_SUBCOMMAND:
        VBFiles.writeText(fp, 'IF EXIST "' + ResultName + '" (', '\n')
    else:
        VBFiles.writeText(fp, 'IF ERRORLEVEL 1 (', '\n')
        VBFiles.writeText(fp, '   ECHO Start_Arduino_Result: %ERRORLEVEL% > "' + ResultName + '"', '\n')
    if M28.Get_Bool_Config_Var("Use_PlatformIO") == False:    
        VBFiles.writeText(fp, '   COLOR 4F', '\n')
    VBFiles.writeText(fp, '   ECHO   ****************************************', '\n')
    VBFiles.writeText(fp, '   ECHO    ' + M09.Get_Language_Str('Da ist was schief gegangen ;-('), '\n')
    VBFiles.writeText(fp, '   ECHO   ****************************************', '\n')
    VBFiles.writeText(fp, '   Pause', '\n')
    VBFiles.writeText(fp, '   )', '\n')
    VBFiles.closeFile(fp)
    # VB2PY (UntranslatedCode) On Error GoTo 0
    fn_return_value = Name
    return fn_return_value
    VBFiles.closeFile(fp)
    P01.MsgBox(M09.Get_Language_Str('Fehler beim schreiben der Datei \'') + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der Arduino Start Datei'))
    return fn_return_value

def Create_ARDUINO_IDE_Cmd(ResultName, ComPort, BuildOptions, InoName, Mode, SrcDir, CPUType):
   
    CommandStr = String()

    BuildDir = String()

    BuildDirForScript = Variant()

    fp = Integer()

    Name = String()

    i = Integer()
    #----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    # Arduino start Parameters see:
    #   https://github.com/arduino/Arduino/blob/master/build/shared/manpage.adoc
    #   https://forum.arduino.cc/index.php?topic=550577.0
    #   http://inotool.org/
    # 26.09.19:
    # Manchmal Spinnt der Compiler. Er erzeugt seltsame Fehlermeldungen:
    #    " internal compiler error: Segmentation fault "
    # Wenn der Fehler ein mal komm, dann muss irgend was am Programm verädert werden,
    # dann geht es meißtens wieder. Dann kann man die Änderung auch wieder rückgängig
    # machen ohne das der Fehler wieder auftritt ;-(
    #
    # Wenn man das Verzeichnis "C:\Users\Hardi\AppData\Arduino_Build_23_B.LEDs_AutoProg"
    # löscht, dann geht es auch ohne Änderung am Programm.
    #
    # Das Weglassen des Kommandozeilenschalters "--preserve-temp-files" bringt nichts.
    # Das Problem ist hier beschrieben:
    #  https://github.com/arduino/Arduino/issues/8821
    #  https://github.com/arduino/Arduino/issues/7949
    # Im zweiten Post wird behauptet, dass der Fehler mit der Version 1.8.10 nicht mehr auftritt.
    # Dummerweise produziert diese sehr viele Debug Meldungen.
    #
    # Ich habe jetzt mal das Neueste Board Paket für den Nano (1.8.1) Installiert. Mal schauen ob es
    # jetzt besser ist. Dummerweise habe ich mir nicht gemerkt welches Board Paket ich vorher hatte.
    # Es war irgend was mit 1.6?
    fn_return_value = "" 
    
    if (M02a.Get_BoardTyp() == M02.HT_ESP32) and not P01.checkplatform("Darwin"): # use ESP32 path only when not on MAC
        OptParts = Split(BuildOptions, ' ')
        if UBound(OptParts) >= 1:
            if OptParts(0) == '--board':
                BuildOptOnly = OptParts(1)
        if BuildOptOnly == '':
            P01.MsgBox(M09.Get_Language_Str('Fehler: die Build Optionen für den ESP32 sind ungültig:') + vbCr + '  \'' + BuildOptions + '\'', vbCritical, M09.Get_Language_Str('Ungültige Build Optionen'))
            return fn_return_value
        Board_Version = M37.Get_Lib_Version('esp32:esp32')
        if Board_Version == '':
            P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + '  \'' + 'ESP32 Board' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
            return fn_return_value
        # don't check for this optional library only                          ' 12.11.21 Juergen
        # 12.11.21 Juergen
        #If Get_Lib_Version("U8g2") = "" Then
        #   MsgBox Get_Language_Str("Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:") & "  '" & "U8g2: Library for monochrome display" & "'", vbCritical, Get_Language_Str("Fehlende Erweiterung")
        #   Exit Function
        #End If
        #if M37.Get_Lib_Version('CAN') == '':    ' 01.08.22 Juergen - CAN is now embedded in src/MLL_CAN
        #    P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + '  \'' + 'CAN: Library for ESP32 CAN communication' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
        #    return fn_return_value
        # don't check for this optional library only                          ' 12.11.21 Juergen
        #If Get_Lib_Version("WifiManager") = "" Then
        #   MsgBox Get_Language_Str("Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:") & "  '" & "WifiManager: Library for ESP32 Wifi access" & "'", vbCritical, Get_Language_Str("Fehlende Erweiterung")
        #   Exit Function
        #End If
        arduino_packages_dir = Environ(M02.Env_USERPROFILE) + M02.AppLoc_Ardu + 'packages/' # 'C:\Users/Harold/AppData/Local/Arduino15/packages/'
                
        if Board_Version != M37.Get_Required_Version('esp32:esp32'):
            P01.MsgBox(M09.Get_Language_Str('Fehler: Die notwendige Version der Arduino Erweiterung ist nicht installiert: ') + '  \'' + 'ESP32 Board ' + M37.Get_Required_Version('esp32:esp32') + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
            return fn_return_value
        if M30.VersionStr_is_Greater(M37.Get_Required_Version('NmraDcc'), M37.Get_Lib_Version('NmraDcc')):
            P01.MsgBox(M09.Get_Language_Str('Fehler: Die notwendige Version der Arduino Erweiterung ist nicht installiert: ') + '  \'' + 'NmraDcc ' + M37.Get_Required_Version('NmraDcc') + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
            return fn_return_value
        system_platform = platform.platform()
        arduino_exe_dir = M30.FilePath(Find_ArduinoExe()) # r'C:\Program Files (x86)/Arduino/'
                
        if "Windows" in system_platform:
            arduino_builder_exe = r'"' + arduino_exe_dir + r'arduino-builder"'
            Tool_Version = M37.Get_Lib_Version('esp32:tools/esptool_py')
            if Tool_Version == '':
                P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + vbCr + '  \'' + 'esptool_py' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
                return fn_return_value
            arduino_esptool_exe = r'"' + arduino_packages_dir + 'esp32/tools/esptool_py/' + Tool_Version + r'/esptool.exe"' #r'"C:\Users/Harold/AppData/Local/Arduino15/packages/esp32/tools/esptool_py/' + Tool_Version + r'/esptool.exe"'
        else:
            arduino_builder_exe = r'"' + arduino_exe_dir + r'Arduino"'
            arduino_esptool_exe = r'python3 ' + arduino_packages_dir + 'esp32/hardware/esp32/' + Board_Version + r'/tools/esptool.py' # for Linux and Mac the python file has to be started
        
        Debug.Print("Create_ARDUINO_IDE_Cmd")
        arduino_exe_dir = M30.FilePath(Find_ArduinoExe()) # r'C:\Program Files (x86)/Arduino/'
        arduino_builder_exe = r'"' + arduino_exe_dir + r'arduino-builder"'
        arduino_hardware_tools_dir = arduino_packages_dir + 'esp32/hardware/esp32/' + Board_Version + r'/tools/' # r'C:\Users/Harold/AppData/Local/Arduino15/packages/esp32/hardware/esp32/' + Board_Version + r'/tools/'
        arduino_temp_dir = Environ(M02.Env_USERPROFILE) + M02.AppLoc_Ardu + '../Temp/pyMobaLedLib_build/' # r'C:\Users/Harold/AppData/Local/Temp/pyMobaLedLib_build/'
        arduino_user_lib_dir = M02.Sketchbook_Path + "/libraries/" # r'C:\Users\Harold\Documents\Arduino/libraries/'
        arduino_lib_dir = arduino_exe_dir + r'libraries/'
        arduino_avr_tools_dir = arduino_exe_dir + r'hardware/tools/avr/'
        arduino_esp32_tempdir = arduino_temp_dir + M02.HT_ESP32
        arduino_esp32cache_tempdir = arduino_temp_dir + 'ESP32/cache'
        
        #if not "Windows" in system_platform:
            #arduino_esptool_exe = r'"' + arduino_packages_dir + 'esp32/tools/esptool_py/' + Tool_Version + r'/esptool.py"' # for Linux and Mac the python file has to be started
        #    arduino_esptool_exe = r'"' + arduino_packages_dir + 'esp32/hardware/esp32/' + Board_Version + r'/tools/esptool.py"' # for Linux and Mac the python file has to be started

        
        M30.CreateFolder(arduino_esp32_tempdir+"/")
        M30.CreateFolder(arduino_esp32cache_tempdir+"/")

        CommandStr1 = arduino_builder_exe + ' -compile -logger=human' + \
                     r' -hardware "' + arduino_packages_dir + '"' + \
                     r' -tools "' + arduino_exe_dir + r'tools-builder"' + \
                     r' -tools "' + arduino_avr_tools_dir + '"' + \
                     r' -built-in-libraries "' + arduino_lib_dir + '"' + \
                     r' -libraries "' + arduino_user_lib_dir + '"' + \
                     r' -fqbn=esp32:esp32:esp32:PSRAM=disabled,PartitionScheme=default,CPUFreq=240,FlashMode=qio,FlashFreq=80,FlashSize=4M,UploadSpeed=921600,DebugLevel=none' + \
                     r' -build-path "' + arduino_temp_dir + 'ESP32"' + \
                     r' -warnings=default' + \
                     r' -build-cache "' + arduino_temp_dir + 'ESP32/cache"' + \
                     r' -prefs=build.warn_data_percentage=75' + \
                     r' -prefs=runtime.tools.avrdude.path="' + arduino_avr_tools_dir + '"' + \
                     r' -prefs=runtime.tools.avr-gcc.path="' + arduino_avr_tools_dir + '"' + \
                     r' ' + InoName
        
        CommandStr2 =  arduino_esptool_exe + \
                       r' --chip esp32' + \
                       r' --port '+ ComPort +\
                       r' --baud 921600' +\
                       r' --before default_reset' +\
                       r' --after hard_reset' +\
                       r' write_flash -z' +\
                       r' --flash_mode dio' +\
                       r' --flash_freq 80m' + \
                       r' --flash_size detect' +\
                       r'  0xE000  "' + arduino_hardware_tools_dir + r'partitions/boot_app0.bin"' +\
                       r'  0x1000  "' + arduino_hardware_tools_dir + r'sdk/bin/bootloader_qio_80m.bin"' +\
                       r'  0x10000 "' + arduino_temp_dir + r'ESP32/' + InoName + '.bin"' +\
                       r'  0x8000  "' + arduino_temp_dir + r'ESP32/' + InoName + '.partitions.bin"'
        
        if PG.global_controller.execute_upload:
            CommandStr = (CommandStr1, CommandStr2)
        else:
            CommandStr = CommandStr1
            
    elif (M02a.Get_BoardTyp() == M02.HT_PICO): # and not P01.checkplatform("Darwin"): # use ESP32 path only when not on MAC
        
        Board_Version = M37.Get_Lib_Version('rp2040:rp2040')
        if Board_Version == '':
            P01.MsgBox(M09.Get_Language_Str('Fehler: Eine notwendige Arduino Erweiterung ist nicht installiert:') + '  \'' + 'Raspberry Pico Board' + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
            return fn_return_value
        if Board_Version != M37.Get_Required_Version('rp2040:rp2040'):
            P01.MsgBox(M09.Get_Language_Str('Fehler: Die notwendige Version der Arduino Erweiterung ist nicht installiert:') + '  \'' + 'Raspberry Pi Pico/RP2040 Board' + M37.Get_Required_Version("rp2040:rp2040") + '\'', vbCritical, M09.Get_Language_Str('Fehlende Erweiterung'))
            return fn_return_value
        # else:
            # # patch PicoFastLed.cpp
            # if Dir(SrcDir + "patch/PicoFastLED.cpp") != '':
                # shutil.copyfile(SrcDir + "patch/PicoFastLED.cpp", M02.Sketchbook_Path + '/libraries/MobaLedLib/src/PicoFastLED.cpp', )
        
        arduino_packages_dir = Environ(M02.Env_USERPROFILE) + M02.AppLoc_Ardu + 'packages/' # 'C:\Users/Harold/AppData/Local/Arduino15/packages/'
        
        system_platform = platform.platform()
        arduino_exe_dir = M30.FilePath(Find_ArduinoExe()) # r'C:\Program Files (x86)/Arduino/'
                
        if "Windows" in system_platform:
            arduino_builder_exe = r'"' + arduino_exe_dir + r'arduino-builder"'
        else:
            arduino_builder_exe = r'"' + arduino_exe_dir + r'arduino-builder"'
        
        Debug.Print("Create_ARDUINO_IDE_Cmd")
        arduino_exe_dir = M30.FilePath(Find_ArduinoExe()) # r'C:\Program Files (x86)/Arduino/'
        arduino_builder_exe = r'"' + arduino_exe_dir + r'arduino-builder"'
        arduino_hardware_tools_dir = arduino_packages_dir + 'esp32/hardware/esp32/' + Board_Version + r'/tools/' # r'C:\Users/Harold/AppData/Local/Arduino15/packages/esp32/hardware/esp32/' + Board_Version + r'/tools/'
        arduino_temp_dir = Environ(M02.Env_USERPROFILE) + M02.AppLoc_Ardu + '../Temp/pyMobaLedLib_build/' # r'C:\Users/Harold/AppData/Local/Temp/pyMobaLedLib_build/'
        arduino_temp_dir = arduino_temp_dir.replace("/Arduino15/..", "")
        arduino_user_lib_dir = M02.Sketchbook_Path + "/libraries/" # r'C:\Users\Harold\Documents\Arduino/libraries/'
        arduino_lib_dir = arduino_exe_dir + r'libraries/'
        arduino_avr_tools_dir = arduino_exe_dir + r'hardware/tools/avr/'
                
        ahome = arduino_exe_dir
        atemp = arduino_temp_dir + "Pico/"
        fbqn = BuildOptions.replace("--board ", "")
        cache = atemp + 'cache/'
        runtime_platform_path = Environ(M02.Env_USERPROFILE) + M02.AppLoc_Ardu + "packages/rp2040/hardware/rp2040/" + Board_Version
        
        M30.CreateFolder(atemp)
        M30.CreateFolder(cache)

        CommandStr1 = arduino_builder_exe + ' -compile -logger=human' + \
                     r' -hardware "' + ahome + 'hardware"' + \
                     r' -hardware "' + arduino_packages_dir + '"' + \
                     r' -tools "' + ahome + r'tools-builder"' + \
                     r' -tools "' + arduino_avr_tools_dir + '"' + \
                     r' -built-in-libraries "' + arduino_lib_dir + '"' + \
                     r' -libraries "' + arduino_user_lib_dir + '"' + \
                     r' -fqbn="' + fbqn + '"'\
                     r' -build-path "' + atemp + '"' + \
                     r' -warnings=default' + \
                     r' -build-cache "' + cache + '"' + \
                     r' -prefs=build.warn_data_percentage=75' + \
                     r' -prefs=runtime.platform.path="' + runtime_platform_path + '"' + \
                     r' ' + InoName
        
        CommandStr2 = '"' + arduino_packages_dir + 'rp2040/tools/pqt-python3/1.0.1-base-3a57aed-1/python3" ' + '"'+ arduino_packages_dir + 'rp2040/hardware/rp2040/' + Board_Version + '/tools/uf2conv.py"' +\
                     r' --serial ' + ComPort +\
                     r' --family RP2040' +\
                     r' --deploy "' + atemp + 'LEDs_AutoProg.ino.uf2"'
        
        if PG.global_controller.execute_upload:
            CommandStr = (CommandStr1, CommandStr2)
        else:
            CommandStr = CommandStr1            
            
    else:
        if Dir(SrcDir + ResultName) != '':
            Kill(SrcDir + ResultName)
            # 16.03.20: Added Thisworkbook...
        ## VB2PY (CheckDirective) VB directive took path 1 on 1
        BuildDir = Replace(Environ('APPDATA'), 'Roaming', '') + 'Arduino_Build_' + Replace(InoName, '.ino', '')
        # BuildDirForScript = '%APPDATA%/../' + 'Arduino_Build_' + Replace(InoName, '.ino', '')
        BuildDirForScript = get_appdata_dir('../' + 'Arduino_Build_' + Replace(InoName, '.ino', ''))
        if Dir(BuildDir + '/.') == '':
            # VB2PY (UntranslatedCode) On Error Resume Next
            MkDir(BuildDir)
            # VB2PY (UntranslatedCode) On Error GoTo 0
            BuildDirForScript = get_appdata_dir('../' + 'Arduino_Build_' + Replace(InoName, '.ino', ''))
            #Debug.Print "BuildDir='" & BuildDir & "'"
        # Other options:  --verbose-build --verbose-upload"
        #   Boards  see: C:\P<rogram Files (x86)\Arduino\hardware\arduino\avr\boards.txt
        #   New Bootloader: nano.menu.cpu.atmega328=ATmega328P
        if PG.global_controller.execute_upload:
            CommandStr = '"' + Find_ArduinoExe() + '" "' + InoName + '" --upload --port ' + ComPort + ' ' + BuildOptions
        else:
            CommandStr = '"' + Find_ArduinoExe() + '" "' + InoName + ' ' + BuildOptions
            
        if BuildDirForScript != '':
            CommandStr = CommandStr + ' --pref build.path="' + BuildDirForScript + '"' + ' --preserve-temp-files'
            
        # remove "'" in front of the --board options
        #print(CommandStr)
        CommandStr = CommandStr.replace("'", "")
        #print(CommandStr)

        # filter the SerialDiscovery messages                                     ' 16.03.20:
        #CommandStr = CommandStr & " 2>&1 | find /v "" StatusLogger "" | find /v ""serial.SerialDiscovery"" | find /v ""fungsvorgang..."""

    logging.debug("Upload to ARDUINO - Commandstr:"+repr(CommandStr))
    
    fn_return_value = CommandStr
    return fn_return_value

    P01.MsgBox(M09.Get_Language_Str('Fehler beim schreiben der Datei \'') + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der Arduino Start Datei'))
    return fn_return_value

def Get_New_Board_Type(FirmwareVer, DeviceSignature):
    _fn_return_value = False
    # 09.12.23: Juergen
    #------------------------------------------------------------------
    # Problem:
    # There is no way to detect if the HFUSE is set to support a small (512 byte) boot loader
    # because the fueses can't be read over the serial port.
    # By default the Arduino dosn't change the HFUSE. Therefore a boot loader size of 2 KB is
    # reserved even thow the bootloader uses only 512 byte.
    # HFUSE: DA = 2K
    #        DE = 512 Byte
    #
    # We use a special optiboot firmeware version 108.1 to detect if the HFUSE is set to
    # support the full memory
    # also our self flashed firmware for ATMega328pb is an optiboot firmeware version 4.4 allowing full memory
    if FirmwareVer == '108.1':
        fn_return_value = M02.BOARD_NANO_FULL
    elif FirmwareVer == '4.4' and DeviceSignature == 0x1E9516:
        fn_return_value = M02.BOARD_NANO_FULL
    else:
        fn_return_value = M02.BOARD_NANO_NEW
    return fn_return_value

# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: BuildOptions - ByRef 
# VB2PY (UntranslatedCode) Argument Passing Semantics / Decorators not supported: DeviceSignature - ByRef 
def Check_If_Arduino_could_be_programmed_and_set_Board_type(ComPortColumn, BuildOptColumn, BuildOptions, DeviceSignature,CreateFilesOnly=False): # 20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files
    
    Start_Baudrate = int()

    BaudRate = int()

    ComPort = int()

    Msg = String()

    Retry = Boolean()

    AutoDetect = Boolean()
    fn_return_value=False
    #----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    # The "Buzy" check and the automatic board detection is only active if Autodetect is enabled
    # Otherwise the values in the BuildOptColumn are used
    # 17.06.20: ToDo: Das stimmt nicht. Die Routine wird immer aufgerufen ;-(
    # Result: BuildOptions
    while 1:
        if CreateFilesOnly:
            # 20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files
            BuildOptions = P01.Cells(M02.SH_VARS_ROW, BuildOptColumn)
            fn_return_value=True
            return fn_return_value, BuildOptions, DeviceSignature
        
        
        """ 21.01.2021 Optionally get IP Address from cell left to com port"""
        if M02a.Get_BoardTyp() == M02.HT_ESP32 and P01.Cells(M02.SH_VARS_ROW, ComPortColumn + 1) != '':
            BuildOptions = P01.Cells(M02.SH_VARS_ROW, BuildOptColumn)
            fn_return_value = True
            return fn_return_value, BuildOptions, DeviceSignature        
        
        Retry = False
        fn_return_value = False
        if PG.global_controller.execute_upload:
            if M07.Check_USB_Port_with_Dialog(ComPortColumn) == False:
                try:  # v1.39: Abbrechen in der Geraeteauswahl: das Fenster Kompilieren und Hochladen sofort schliessen
                    PG.global_controller.weblog.close_later(0)  # v1.39
                except Exception:                              # noqa: BLE001  # v1.39
                    upload_logger.debug("Log-Fenster nicht geschlossen", exc_info=True)  # v1.39
                return fn_return_value, BuildOptions, DeviceSignature
            
            # Display Dialog if the COM Port is negativ and ask the user to correct it
        # Now we are sure that the com port is positiv. Check if it could be accesed and get the Baud rate
        BuildOptions = P01.Cells(M02.SH_VARS_ROW, BuildOptColumn)
        # remove leading "'"
        if len(BuildOptions)>0 and BuildOptions[0]=="'":
            BuildOptions = BuildOptions[1:]
        # AutoDetect = InStr(BuildOptions, M02.AUTODETECT_STR) > 0  # v1.21 (entfallen)
        AutoDetect = False  # v1.21: das gespeicherte Flag AutoDet wird nur noch aus den Optionen entfernt, nicht mehr ausgewertet
        if InStr(BuildOptions, M02.AUTODETECT_STR) > 0:  # v1.21
            BuildOptions = Trim(Replace(BuildOptions, M02.AUTODETECT_STR, ''))  # v1.21
        if AutoDetect:
            BuildOptions = Trim(Replace(BuildOptions, M02.AUTODETECT_STR, ''))
            if InStr(BuildOptions, M02.BOARD_NANO_OLD) or InStr(BuildOptions, M02.BOARD_UNO_NORM) > 0:
                # Set the Default Baudrate to speed up the check
                Start_Baudrate = 57600
            else:
                Start_Baudrate = 115200
        ComPortStr = P01.Cells(M02.SH_VARS_ROW, ComPortColumn)
        if not PG.global_controller.execute_upload:
            ComPortStr = "Test"
        if IsNumeric(ComPortStr):
            ComPort = "COM"+ComPortStr
        else:
            ComPort = ComPortStr
        #ComPort = P01.val(P01.Cells(M02.SH_VARS_ROW, ComPortColumn))
        #if ComPort > 255:                                                       # 03.03.22: Juergen avoid overrun error
        #    ComPort = 0
        # CheckCOMPort_Txt = M07.Check_If_Port_is_Available_And_Get_Name(ComPort)  # v1.15 (entfallen)
        CheckCOMPort_Txt = M07.Check_If_Port_is_Available_And_Get_Name(ComPort, M02a.Get_BoardTyp())  # v1.15: Board-Typ wie im Excel-Programm 3.5.0L3
        if not PG.global_controller.execute_upload:
            CheckCOMPort_Txt = "Test"        
        FirmwareVer = ""
        BaudRate = 0
        if CheckCOMPort_Txt != '':
            if M02a.Get_BoardTyp() == M02.HT_ESP32:
                # 17.04.21: Juergen
                BaudRate = 921600
            elif M02a.Get_BoardTyp() == M02.HT_PICO:
                # 17.04.21: Juergen
                BaudRate = 921600
            else:
                BaudRate = M07.Get_Arduino_Baudrate(ComPort, Start_Baudrate, DeviceSignature, FirmwareVer)
        if BaudRate <= 0 and not ComPort.startswith("IP:") and PG.global_controller.execute_upload and M02a.Get_BoardTyp() == M02.HT_PICO:  # v1.04
            # Pico eingestellt (nicht ESP32: viele ESP32-Platinen haben ebenfalls einen CH340), am Anschluss haengt aber ein Arduino Nano (zum Beispiel, weil das Board von einer frueheren Sitzung stehen blieb): Umstellen anbieten
            NanoText = M07.Find_Nano_Like_Device(ComPort)  # v1.04
            if NanoText != '':  # v1.04
                AskMsg = Replace(Replace(Replace(M09.Get_Language_Str('Am COM Port #1# ist ein Arduino Nano (#3#) angeschlossen, eingestellt ist aber #2#.'), "#1#", ComPort), "#2#", GetArduName()), "#3#", NanoText) + vbCr + vbCr + M09.Get_Language_Str('Soll das Board auf Arduino Nano umgestellt werden?')  # v1.04
                if P01.MsgBox(AskMsg, vbYesNo + vbQuestion, M09.Get_Language_Str('Board stimmt nicht mit dem Anschluss überein')) == vbYes:  # v1.04
                    M28.Change_Board_Typ(ComPortColumn == M25.COMPort_COL, M02.BOARD_NANO_NEW)  # v1.04
                    Retry = True  # v1.04
                    continue  # v1.04
        if BaudRate <= 0 and not ComPort.startswith("IP:"):
            # if M07.Check_If_Port_is_Available(ComPort) == False:  # v1.15 (entfallen)
            if M07.Check_If_Port_is_Available(ComPort, M02a.Get_BoardTyp()) == False:  # v1.15
                Msg = M09.Get_Language_Str('Fehler: Es ist kein #2# an COM Port #1# angeschlossen.')
            elif BaudRate == 0:
                Msg = M09.Get_Language_Str('Fehler: Das Gerät am COM Port #1# wurde nicht als #2# erkannt.' + vbCr + 'Evtl. ist es ein defekter Arduino oder der Bootloader ist falsch.')
            elif BaudRate in (-2, -3):  # v1.14: Anschluss nicht zuweisbar oder Arduino nicht zurücksetzbar (nicht: von einem anderen Programm benutzt)
                Msg = M09.Get_Language_Str('Fehler: Der #2# am COM Port #1# lässt sich nicht ansprechen (Fehlercode #3#: Anschluss nicht zuweisbar oder Arduino nicht zurücksetzbar).\n\nDas Programm hat es mehrfach versucht. Bitte das USB-Kabel abziehen, wieder anstecken und noch einmal versuchen.')  # v1.14
            else:
                Msg = M09.Get_Language_Str('Fehler: Der COM Port #1# wird bereits von einem anderen Programm benutzt.' + vbCr + 'Das kann z.B. der serielle Monitor der Arduino IDE oder das Farbtestprogramm sein.' + vbCr + vbCr + 'Das entsprechende Programm muss geschlossen werden.')
            Msg = Replace(Msg, "#3#", str(BaudRate))  # v1.14: Fehlercode der Prüfung
            Msg = Replace(Replace(Msg, "#1#", ComPort), "#2#", GetArduName())  # v1.18
            Title_ = Replace(M09.Get_Language_Str("Fehler bei der Überprüfung des angeschlossenen #2#"), "#2#", GetArduName())  # v1.18
            if getattr(P01, "MsgBoxLabelled", None) is not None:  # v1.18: Web: beschriftete Knoepfe Suchen / Weiter / Abbrechen
                Msg = Msg + vbCr + vbCr + Replace(M09.Get_Language_Str("Mit 'Suchen' wird mit einem anderen #2# oder einem anderen COM Port noch einmal gesucht."), "#2#", GetArduName()) + vbCr + Replace(M09.Get_Language_Str("Mit 'Weiter' wird die Meldung ignoriert und versucht den #2# trotzdem zu programmieren."), "#2#", GetArduName()) + vbCr + M09.Get_Language_Str("Mit 'Abbrechen' wird der Vorgang beendet.")  # v1.18
                select_variable_ = P01.MsgBoxLabelled(Msg, vbYesNoCancel + vbQuestion, Title_, {vbYes: M09.Get_Language_Str("Suchen"), vbNo: M09.Get_Language_Str("Weiter"), vbCancel: M09.Get_Language_Str("Abbrechen")})  # v1.18
            else:  # v1.18 (Rueckfall: Excel-Fassung mit Ja / Nein / Abbrechen)
                Msg = Msg + vbCr + vbCr + Replace(M09.Get_Language_Str("Wollen sie es noch mal mit einem anderen #2# oder einem anderen COM Port versuchen?"), "#2#", GetArduName()) + vbCr + Replace(M09.Get_Language_Str("Mit 'Nein' wird die Meldung ignoriert und versucht den #2# trotzdem zu programmieren."), "#2#", GetArduName())  # v1.18
                select_variable_ = P01.MsgBox(Msg, vbYesNoCancel + vbQuestion, Title_)  # v1.18
            # Msg = Replace(Replace(Msg, "#1#", ComPort), "#2#", GetArduName()) + vbCr + vbCr + Replace(M09.Get_Language_Str("Wollen sie es noch mal mit einem anderen #2# oder einem anderen COM Port versuchen?"), "#2#", GetArduName()) + vbCr + vbCr + Replace(M09.Get_Language_Str("Mit 'Nein' wird die Meldung ignoriert und versucht den #2# trotzdem zu programmieren."), "#2#", GetArduName())  # v1.18 (entfallen: aufgeteilt)
            # select_variable_ = P01.MsgBox(Msg, vbYesNoCancel + vbQuestion, Replace(M09.Get_Language_Str("Fehler bei der Überprüfung des angeschlossenen #2#"), "#2#", GetArduName()))  # v1.18 (entfallen: aufgeteilt)
            if (select_variable_ == vbYes):
                Retry = True
                #P01.Cells(M02.SH_VARS_ROW, ComPortColumn).Value = - P01.val(P01.Cells(M02.SH_VARS_ROW, ComPortColumn).Value)
                M07.Force_Port_Dialog(ComPortColumn)  # v1.49: Hinweis *COM3, der Anwender waehlt das Geraet im Dialog
            elif (select_variable_ == vbCancel):
                return fn_return_value, BuildOptions, DeviceSignature
            elif (select_variable_ == vbNo):
                BaudRate = Start_Baudrate
        else:
            if AutoDetect or Nano_Bootloader_Check_Needed(M02a.Get_BoardTyp(), BuildOptions, CheckCOMPort_Txt):  # v1.59: auch ohne Automatisch erkennen den Bootloader eines Nano pruefen
                LeftArduino = ( ComPortColumn == M25.COMPort_COL )
                if InStr(CheckCOMPort_Txt, 'Silicon Labs CP210x') > 0:
                    NewBrd = M02.BOARD_ESP32
                else:
                    #If 1 Or BaudRate <> Start_Baudrate Or DeviceSignature = 2004561 Then ' Change the board type to speed up the check the next time ' 28.10.20: Jürgen: Added "Or DeviceSignature..."
                    # 28.10.20: Jürgen: Added "Or DeviceSignature..."
                    # if DeviceSignature == 2004561:  # v1.15 (entfallen: Nano Every)
                    #     NewBrd = M02.BOARD_NANO_EVERY  # v1.15 (entfallen)
                    # else:  # v1.15 (entfallen)
                    if BaudRate == 57600:  # v1.15 (eine Einrueckung weniger)
                        NewBrd = M02.BOARD_NANO_OLD
                    else:
                        # An UNO can't be detected every time, but it could be programmed like a Nano with the new bootloader
                        FirmwareVer, _Sig = M07.Get_Last_Detect_Info()  # v1.23: Firmware-Version und Signatur der Bootloader-Pruefung (Issue 14)
                        if _Sig:  # v1.23
                            DeviceSignature = _Sig  # v1.23
                        # NewBrd = Get_New_Board_Type(FirmwareVer, DeviceSignature)  # v1.23 (entfallen: FirmwareVer war immer leer)
                        NewBrd = Get_New_Board_Type(FirmwareVer, DeviceSignature)  # v1.23
                        # 09.12.23: Juergen 328PB support
                if NewBrd != M02.BOARD_ESP32 and not M07.Detect_Bootloader_Enabled():  # v1.14: ohne die Einstellung DetectBootloader bleibt die Wahl des Benutzers (alt oder neu) unverändert
                    NewBrd = ''  # v1.14
                if NewBrd != '':  # v1.14
                    _Old_Board = _Board_Option_of(P01.Cells(M02.SH_VARS_ROW, BuildOptColumn))  # v1.14
                    # M28.Change_Board_Typ(LeftArduino, NewBrd)  # v1.14 (entfallen: nur noch mit Einstellung oder bei ESP32, mit Hinweis)
                    M28.Change_Board_Typ(LeftArduino, NewBrd)  # v1.14
                    if _Old_Board != '' and _Old_Board != NewBrd:  # v1.14: Hinweis, damit die Umstellung nicht verwirrt
                        upload_logger.info('Board automatisch umgestellt: %s -> %s (COM Port %s)', _Old_Board, NewBrd, ComPort)  # v1.14
                        P01.MsgBox(Replace(Replace(M09.Get_Language_Str('Das Programm hat den Bootloader am COM Port #1# geprüft und das Board automatisch auf „#2#“ gestellt.'), '#1#', ComPort), '#2#', _Board_Text(NewBrd)), vbInformation, M09.Get_Language_Str('Board automatisch gestellt'))  # v1.14
                # Write the new board type
                BuildOptions = P01.Cells(M02.SH_VARS_ROW, BuildOptColumn)
                # remove leading "'"
                if len(BuildOptions)>0 and BuildOptions[0]=="'":
                    BuildOptions = BuildOptions[1:]                
                BuildOptions = Trim(Replace(BuildOptions, M02.AUTODETECT_STR, ''))
                # Remove the Autodetect flag
        if not (Retry):
            break
    fn_return_value = True
    return fn_return_value, BuildOptions, DeviceSignature

def Update_Compile_Time(Start=False):
    #---------------------------------------------------------
    global Start_Compile_Time
    # Is called by OnTime
    if Start_Compile_Time != 0 or Start:
        if Start:
            Start_Compile_Time = int(time.time())
        else:
            F00.StatusMsg_UserForm.Set_ActSheet_Label(P01.Format(int(time.time()) - Start_Compile_Time, 'hh:mm:ss'))
        P01.Application.OnTime(1000, Update_Compile_Time)


def Stop_Compile_Time_Display():
    #--------------------------------------
    global Start_Compile_Time
    Start_Compile_Time = 0
    P01.Unload(F00.StatusMsg_UserForm)

# def Compile_and_Upload_Prog_to_Arduino(InoName, ComPortColumn, BuildOptColumn, SrcDir,CreateFilesOnly=False, LEDsInUse=None): # 20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files  # v1.09 (entfallen)
# def Compile_and_Upload_Prog_to_Arduino(InoName, ComPortColumn, BuildOptColumn, SrcDir,CreateFilesOnly=False, LEDsInUse=None, HexFile=''): # 20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files  # v1.12 (entfallen)
def _Board_Option_of(BuildOptions):  # v1.14
    """Die Option '--board ...' aus den Build-Optionen einer Zelle (sonst '')"""  # v1.14
    found = re.search(r"--board\s+\S+", str(BuildOptions))  # v1.14
    return found.group(0) if found else ''  # v1.14


def _Board_Text(Board):  # v1.14
    """Anzeigetext eines Boards fuer den Hinweis nach der automatischen Umstellung"""  # v1.14
    names = {M02.BOARD_NANO_OLD: 'Nano Normal (old Bootloader)', M02.BOARD_NANO_NEW: 'Nano (neue Version)', M02.BOARD_NANO_FULL: 'Nano (Full memory)', M02.BOARD_ESP32: 'ESP32'}  # v1.14
    name = names.get(Board, Board)  # v1.14
    return M09.Get_Language_Str(name) if Board in names else name  # v1.14


def Nano_Bootloader_Check_Needed(BoardTyp, BuildOptions, PortText):  # v1.59
    """Soll der Bootloader des angeschlossenen Nano geprueft und die Board-Option (alt, neu, Full) passend gestellt werden?
    Ja bei einem Nano (Classic, Mini) mit einer Nano-Board-Option. Nein bei Uno, ESP32, Pico und bei einem CP210x (ESP32). Ein Uno bleibt immer ein Uno."""  # v1.59
    if BoardTyp != M02.HT_AM328 or 'Silicon Labs CP210x' in str(PortText):  # v1.59
        return False  # v1.59
    return _Board_Option_of(BuildOptions) in (M02.BOARD_NANO_OLD, M02.BOARD_NANO_NEW, M02.BOARD_NANO_FULL)  # v1.59


UPLOAD_NOSYNC_MARKERS = ('stk500_getsync', 'programmer is not responding')  # v1.14: der Bootloader antwortet nicht (falscher Bootloader, Kabel, Anschluss)


Last_Upload = {"ok": False, "host": ""}  # v1.24: Ergebnis des letzten Hochladens zur Lichtmaschine; host = Adresse bei einem Upload per WLAN, sonst ''


def Upload_Failed_Not_In_Sync(Lines):  # v1.14
    """True, wenn die Ausgabe des Hochladens zeigt, dass der Bootloader nicht antwortet (avrdude: stk500_getsync ... not in sync, programmer is not responding)"""  # v1.14
    text = '\n'.join(str(l[0] if isinstance(l, (tuple, list)) else l) for l in (Lines or []))  # v1.14
    return any(m in text for m in UPLOAD_NOSYNC_MARKERS)  # v1.14


# Ausgabe von avrdude beim Hochladen: Fehler beim ZURUECKLESEN des Speichers (Pruefung nach dem Schreiben) und Fehler, die VOR oder BEIM Schreiben auftreten  # v1.13
UPLOAD_READ_MARKERS = ('stk500_paged_load', 'failed to read all of flash memory', 'read operation not supported for memory "flash"')  # v1.13
UPLOAD_EARLY_MARKERS = ('stk500_getsync', 'stk500_paged_write', "can't open device", 'programmer is not responding', 'ser_open()')  # v1.13


def Upload_Failed_Only_in_Verify(Lines):  # v1.13
    """True, wenn die Ausgabe des Hochladens nur einen Fehler beim Zuruecklesen zeigt (das Programm ist dann geschrieben, nur die Pruefung scheiterte).
    Lines: Zeilen als Texte oder als Paare (Text, Klassen) wie in WebLog.lines. Fehler beim Verbinden oder Schreiben (stk500_getsync, stk500_paged_write, can't open device ...) zaehlen nicht."""  # v1.13
    text = '\n'.join(str(l[0] if isinstance(l, (tuple, list)) else l) for l in (Lines or []))  # v1.13
    return any(m in text for m in UPLOAD_READ_MARKERS) and not any(m in text for m in UPLOAD_EARLY_MARKERS)  # v1.13


# ---- Auswertung der Ausgabe eines gescheiterten Laufs: Kompilieren oder Hochladen? Welche Fehler hat der Compiler gemeldet?  # v1.50
_ANSI_RE = re.compile(r'\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b[()][0-9A-Za-z]')  # v1.50
BUILD_DONE_RE = re.compile(r'Checking size|Building\s+\S*firmware\.(hex|bin|uf2)|\[SUCCESS\]|^\s*(RAM|Flash):\s+\[|Sketch uses|Der Sketch verwendet', re.I)  # v1.50
UPLOAD_STAGE_RE = re.compile(r'^\s*(Configuring upload protocol|Looking for upload port|Uploading\s|Auto-detected:|Using manually specified:|Forcing reset|avrdude\b|esptool|picotool|Error during upload|Fehler beim Hochladen)', re.I)  # v1.50
BUILD_ERROR_RE = re.compile(r':\d+(:\d+)?: (fatal )?error:|undefined reference to|multiple definition of|cannot find -l|region\b.*\boverflowed|will not fit in region|^\s*(fatal )?error:|UnknownPackageError', re.I)  # v1.50
UPLOAD_ERROR_RE = re.compile(r"can'?t open|cannot open|could not open|unable to|failed|fatal|not in sync|not responding|timed out|timeout|no such|not found|permission denied|access is denied|error", re.I)  # v1.50
_ERROR_PATH_RE = re.compile(r'^(?:[A-Za-z]:)?(?:[^:\n]*[\\/])?(?=[^\\/:\n]+:\d+)')  # v1.50
ERROR_LIST_MAX = 12  # v1.50
ERROR_LINE_MAX = 240  # v1.50


def Output_Lines(Output):  # v1.50
    # Ausgabe eines Laufs (Text) als Liste von Zeilen im Klartext: ohne Farbcodes, bei Fortschrittsanzeigen (CR) gilt die letzte Fassung der Zeile  # v1.50
    Text = _ANSI_RE.sub('', str(Output or ''))  # v1.50
    Lines = []  # v1.50
    for Raw in Text.replace('\r\n', '\n').split('\n'):  # v1.50
        Parts = [p for p in Raw.split('\r') if p.strip()]  # v1.50
        Lines.append(Parts[-1].rstrip() if Parts else '')  # v1.50
    return Lines  # v1.50


def _As_Lines(Output):  # v1.50
    # Zeilen (Texte oder Paare wie frueher in WebLog.lines) oder die ganze Ausgabe als Text  # v1.50
    if isinstance(Output, (list, tuple)):  # v1.50
        return [str(l[0] if isinstance(l, (tuple, list)) else l) for l in Output]  # v1.50
    return Output_Lines(Output)  # v1.50


def Failure_Stage(Output, HexOnly=False):  # v1.50
    # Wo ist der Lauf gescheitert? 'build': das Programm konnte nicht gebaut werden (nichts wurde hochgeladen); 'upload': das Programm war gebaut, das Hochladen scheiterte;  # v1.50
    # '': in der Ausgabe ist nichts zu erkennen. HexOnly: eine fertige .hex-Datei wurde hochgeladen, es wurde nichts kompiliert.  # v1.50
    Lines = _As_Lines(Output)  # v1.50
    if HexOnly:  # v1.50
        return 'upload'  # v1.50
    if any(UPLOAD_STAGE_RE.search(l) or BUILD_DONE_RE.search(l) for l in Lines):  # v1.50
        return 'upload'  # v1.50
    return 'build' if any(l.strip() for l in Lines) else ''  # v1.50


def Short_Error_Line(Line):  # v1.50
    # Fehlerzeile ohne den langen Ordnerpfad vor dem Dateinamen (der volle Pfad steht im Protokoll)  # v1.50
    Short = _ERROR_PATH_RE.sub('', str(Line).strip(), count=1)  # v1.50
    return Short if len(Short) <= ERROR_LINE_MAX else Short[:ERROR_LINE_MAX - 3] + '...'  # v1.50


# def Build_Error_Lines(Output):  # v1.50 (entfallen)
def Build_Error_Lines(Output, Full=False):  # v1.50
    # Die Fehlerzeilen des Compilers und Linkers (Datei:Zeile: error: ..., undefined reference, Speicher zu klein, Error: von PlatformIO), jede nur einmal, in der Reihenfolge der Ausgabe  # v1.50
    Found = []  # v1.50
    for Line in _As_Lines(Output):  # v1.50
        if Line.strip() and BUILD_ERROR_RE.search(Line):  # v1.50
            # Short = Short_Error_Line(Line)  # v1.50 (entfallen)
            Short = Line.strip() if Full else Short_Error_Line(Line)  # v1.50
            if Short not in Found:  # v1.50
                Found.append(Short)  # v1.50
    return Found  # v1.50


def Upload_Error_Line(Output, HexOnly=False):  # v1.50
    # Die erste Fehlermeldung des Hochladens (nach dem Beginn des Hochladens bzw. nach dem fertigen Programm), '' wenn keine zu erkennen ist  # v1.50
    Started = HexOnly  # v1.50
    for Line in _As_Lines(Output):  # v1.50
        Started = Started or bool(UPLOAD_STAGE_RE.search(Line) or BUILD_DONE_RE.search(Line))  # v1.50
        if Started and Line.strip() and not Line.lstrip().startswith('***') and UPLOAD_ERROR_RE.search(Line):  # v1.50
            return Short_Error_Line(Line)  # v1.50
    return ''  # v1.50


# def Error_List_Text(Errors):  # v1.50 (entfallen)
def Error_List_Text(Errors, Limit=ERROR_LIST_MAX):  # v1.50
    # Text fuer den Dialog Fehlerliste: die ersten Fehler, danach die Anzahl der weiteren  # v1.50
    # Shown = Errors[:ERROR_LIST_MAX]  # v1.50 (entfallen)
    Shown = Errors[:Limit]  # v1.50
    Text = vbCr.join(Shown)  # v1.50
    if len(Errors) > len(Shown):  # v1.50
        Text += vbCr + vbCr + Replace(M09.Get_Language_Str('... und #1# weitere. Alle stehen im Protokoll (Hilfe → Logfile anzeigen).'), '#1#', str(len(Errors) - len(Shown)))  # v1.50
    return Text  # v1.50


def _Clear_Last_Output():  # v1.50
    try:  # v1.50
        PG.dialog_parent.last_output = ''  # v1.50
    except Exception:  # v1.50
        pass  # v1.50


def _Last_Output():  # v1.50
    return getattr(PG.dialog_parent, 'last_output', '') or ''  # v1.50


def Broken_ESP32_Framework(Output):  # v1.54
    """True, wenn der Linker Funktionen der Bluetooth-Bibliothek des ESP32-Pakets nicht findet (undefined reference to esp_bt_controller_mem_release, btdm_...).
    Das kommt aus dem Paket framework-arduinoespressif32 von PlatformIO (beschaedigt oder gemischt), nicht aus dem Programm."""  # v1.54
    for Line in _As_Lines(Output):  # v1.54
        if 'undefined reference to' in Line and ('esp_bt_controller' in Line or 'btdm_' in Line):  # v1.54
            return True  # v1.54
    return False  # v1.54


def Broken_ESP32_Framework_Dir():  # v1.54
    """Ordner des ESP32-Pakets von PlatformIO (zum Loeschen, PlatformIO installiert es beim naechsten Build neu)."""  # v1.54
    Core = os.environ.get('PLATFORMIO_CORE_DIR') or os.path.join(os.path.expanduser('~'), '.platformio')  # v1.54
    return os.path.join(Core, 'packages', 'framework-arduinoespressif32')  # v1.54


def Broken_ESP32_Framework_Hint():  # v1.54
    """Hinweis fuer den Anwender: das ESP32-Paket von PlatformIO neu installieren lassen."""  # v1.54
    return Replace(M09.Get_Language_Str('Der Fehler liegt nicht im Programm, sondern im ESP32-Paket von PlatformIO auf diesem PC (die Bluetooth-Bibliothek des Pakets passt nicht). Abhilfe: den Ordner #1# löschen und noch einmal hochladen. PlatformIO lädt das Paket dann neu herunter (einige Minuten).'), '#1#', Broken_ESP32_Framework_Dir())  # v1.54


class Build_Watch:  # v1.54
    """Gibt die Ausgabe des Builds weiter (report) und merkt sich, ob der Linkerfehler des ESP32-Pakets vorkam (broken)."""  # v1.54
    def __init__(self, report):  # v1.54
        self.report = report  # v1.54
        self.broken = False  # v1.54

    def __call__(self, text, *args, **kwargs):  # v1.54
        if not self.broken and Broken_ESP32_Framework(str(text)):  # v1.54
            self.broken = True  # v1.54
        return self.report(text, *args, **kwargs)  # v1.54


# def Show_Build_Failed(Output):  # v1.50  # v1.62 (entfallen)
def Show_Build_Failed(Output, Device=''):  # v1.62: Device: Gerät mit Artikel (zum Beispiel 'der Sicherungsverteiler PRO') statt 'die LichtMaschine'
    # Meldung: das Programm konnte nicht gebaut werden. Mit Anzahl der Fehler und (bei mehreren) dem Knopf Fehlerliste anzeigen.  # v1.50
    Errors = Build_Error_Lines(Output)  # v1.50
    Title = M09.Get_Language_Str('Kompilieren fehlgeschlagen')  # v1.50
    Tail = M09.Get_Language_Str('Das Programm konnte nicht gebaut werden. Es wurde nichts hochgeladen, die LichtMaschine arbeitet weiter mit dem bisherigen Programm.') + vbCr + vbCr + M09.Get_Language_Str('Die vollständige Ausgabe steht im Fenster Kompilieren und Hochladen und im Protokoll (Hilfe → Logfile anzeigen).')  # v1.50
    if Device != '':  # v1.62
        Tail = Replace(Tail, 'die LichtMaschine', Device)  # v1.62
    if Broken_ESP32_Framework(Output):  # v1.54: Linkerfehler im ESP32-Paket von PlatformIO (nicht im Programm)
        upload_logger.warning('Kompilieren fehlgeschlagen: Linkerfehler im ESP32-Paket von PlatformIO (esp_bt_controller/btdm), das Paket ist vermutlich beschaedigt')  # v1.54
        Tail = Broken_ESP32_Framework_Hint() + vbCr + vbCr + Tail  # v1.54
    Forum = M09.Get_Language_Str('Wenn sich der Fehler nicht finden lässt und immer wieder auftritt, bitte die Ausgabe im Fenster Kompilieren und Hochladen (nach oben scrollen bis zur ersten Meldung) zusammen mit einer ausführlichen Beschreibung an https://forum.mobaledlib.de schicken.')  # v1.50
    if len(Errors) == 0:  # v1.50
        upload_logger.warning('Kompilieren fehlgeschlagen: in der Ausgabe wurde keine Fehlerzeile erkannt.')  # v1.50
        P01.MsgBox(M09.Get_Language_Str('Das Kompilieren ist fehlgeschlagen.') + vbCr + M09.Get_Language_Str('In der Ausgabe wurde keine einzelne Fehlerzeile erkannt.') + vbCr + vbCr + Tail + vbCr + vbCr + Forum, vbCritical, Title)  # v1.50
        return  # v1.50
    upload_logger.warning('Kompilieren fehlgeschlagen: %d Fehler, der erste: %s', len(Errors), Errors[0])  # v1.50
    if len(Errors) == 1:  # v1.50
        Head = M09.Get_Language_Str('Beim Kompilieren wurde 1 Fehler gefunden.')  # v1.50
    else:  # v1.50
        Head = Replace(M09.Get_Language_Str('Beim Kompilieren wurden #1# Fehler gefunden.'), '#1#', str(len(Errors)))  # v1.50
    Msg = Head + vbCr + vbCr + M09.Get_Language_Str('Erster Fehler:') + vbCr + Errors[0] + vbCr + vbCr + Tail + vbCr + vbCr + Forum  # v1.50
    Labelled = getattr(P01, 'MsgBoxLabelled', None)  # v1.50
    Full = Build_Error_Lines(Output, True)  # v1.50
    if len(Errors) == 1:  # v1.50
        P01.MsgBox(Msg, vbCritical, Title)  # v1.50
    elif Labelled is None:  # v1.50
        P01.MsgBox(Msg + vbCr + vbCr + Error_List_Text(Full), vbCritical, Title)  # v1.50
    elif Labelled(Msg, vbOKCancel + vbCritical, Title, {vbOK: M09.Get_Language_Str('Fehlerliste anzeigen'), vbCancel: M09.Get_Language_Str('Schließen')}) == vbOK:  # v1.50
        # P01.MsgBox(Error_List_Text(Errors), vbInformation, M09.Get_Language_Str('Fehlerliste'))  # v1.50 (entfallen)
        Scroll = getattr(P01, 'MsgBoxScroll', None)  # v1.50
        if Scroll is not None:  # v1.50
            Scroll(Error_List_Text(Full, len(Full)), vbInformation, M09.Get_Language_Str('Fehlerliste'))  # v1.50
        else:  # v1.50
            P01.MsgBox(Error_List_Text(Full), vbInformation, M09.Get_Language_Str('Fehlerliste'))  # v1.50


ESP32_NO_CONNECT_RE = re.compile(r'Failed to connect to (ESP32|Espressif)', re.I)  # v1.60
UPLOAD_PORT_RE = re.compile(r'^\s*Serial port\s+(\S+?):?\s*$', re.I)  # v1.60


def ESP32_Connect_Failed(Output):  # v1.60
    # True, wenn esptool am Anschluss keinen ESP32 erreicht hat (falscher Anschluss oder der Chip ist nicht im Bootloader)  # v1.60
    return any(ESP32_NO_CONNECT_RE.search(Line) for Line in _As_Lines(Output))  # v1.60


def Upload_Port_From_Output(Output):  # v1.60
    # Der Anschluss, den esptool benutzt hat (Zeile 'Serial port COM7'), '' wenn er nicht in der Ausgabe steht  # v1.60
    Port = ''  # v1.60
    for Line in _As_Lines(Output):  # v1.60
        Match = UPLOAD_PORT_RE.search(Line)  # v1.60
        if Match:  # v1.60
            Port = Match.group(1)  # v1.60
    return Port  # v1.60


def Other_ESP32_Ports(Port):  # v1.60
    # Weitere Anschluesse am PC, die nach dem USB-Chip ein ESP32 sind (ohne Port). Oeffnet keinen Anschluss. Bei einem Fehler: leere Liste (die Meldung kommt trotzdem)  # v1.60
    try:  # v1.60
        import proggen.M07_COM_Port as M07  # v1.60: lokal wegen des Kreisimports
        Devices = [str(cp.device) for cp in ST.list_com_ports()]  # v1.60  # Testwerkzeug: eine Quelle der Anschlussliste
        return [d for d in Devices if d.upper() != str(Port).upper() and Device_Type_Of_Port(d) == 'ESP32']  # v1.60
    except Exception:                                      # noqa: BLE001  # v1.60
        upload_logger.debug('Weitere ESP32-Anschluesse nicht ermittelt', exc_info=True)  # v1.60
        return []  # v1.60


def ESP32_Connect_Hints(Output):  # v1.60
    # Zusaetzliche Hinweise der Meldung 'Hochladen fehlgeschlagen', wenn kein ESP32 geantwortet hat, sonst ''  # v1.60
    if not ESP32_Connect_Failed(Output):  # v1.60
        return ''  # v1.60
    Hints = ''  # v1.60
    Port = Upload_Port_From_Output(Output)  # v1.60
    Others = Other_ESP32_Ports(Port) if Port != '' else []  # v1.60
    if Others:  # v1.60
        Hints += Replace(Replace(M09.Get_Language_Str('- Am Anschluss #1# hat kein ESP32 geantwortet. Weiterer ESP32 gefunden an: #2#. Ist das die LichtMaschine, bitte diesen Anschluss im Blatt wählen.'), '#1#', Port), '#2#', ', '.join(Others)) + vbCr  # v1.60
        upload_logger.warning('Am Anschluss %s hat kein ESP32 geantwortet, weitere ESP32-Anschluesse: %s', Port, ', '.join(Others))  # v1.60
    Hints += M09.Get_Language_Str('- Am ESP32 die Taste BOOT gedrückt halten, sobald im Fenster „Connecting...“ erscheint, bis „Writing at ...“ kommt.') + vbCr  # v1.60
    return Hints  # v1.60


# def Show_Upload_Failed(Output, HexOnly=False, Right=False):  # v1.50  # v1.62 (entfallen)
def Show_Upload_Failed(Output, HexOnly=False, Right=False, Device=''):  # v1.62: Device: Gerät mit Artikel statt der LichtMaschine
    # Meldung: das Programm war gebaut (oder fertig), das Hochladen scheiterte. Right: der Arduino fuer DCC, Selectrix oder LNet.  # v1.50
    Line = Output and Upload_Error_Line(Output, HexOnly) or ''  # v1.50
    Msg = M09.Get_Language_Str('Das Programm konnte nicht hochgeladen werden.' if HexOnly else 'Das Programm wurde erfolgreich kompiliert, konnte aber nicht hochgeladen werden.')  # v1.50
    if Line != '':  # v1.50
        Msg += vbCr + vbCr + M09.Get_Language_Str('Meldung des Hochladens:') + vbCr + Line  # v1.50
    Msg += vbCr + vbCr + M09.Get_Language_Str('Mögliche Ursachen und Hilfen:') + vbCr  # v1.50
    Msg += ESP32_Connect_Hints(Output)  # v1.60: kein ESP32 am Anschluss: weitere ESP32-Anschluesse und die Taste BOOT nennen
    if Device != '':  # v1.62
        Msg += Replace(M09.Get_Language_Str('- Ist #1# angeschlossen (und nur dieser) und der richtige USB-Anschluss gewählt?'), '#1#', Device) + vbCr  # v1.62
        if Upload_Failed_Not_In_Sync(Output):  # v1.62: der Bootloader antwortet nicht (USB-Kabel, Anschluss oder Stromversorgung)
            Msg += M09.Get_Language_Str('- Der Bootloader des Nano antwortet nicht: USB-Kabel und Anschluss prüfen, dann noch einmal übertragen.') + vbCr  # v1.62
    else:  # v1.62
      Msg += M09.Get_Language_Str('- Ist der Arduino für DCC, Selectrix oder LNet angeschlossen (und nur dieser) und der richtige USB-Anschluss gewählt?' if Right else '- Ist die LichtMaschine angeschlossen und der richtige USB-Anschluss gewählt? Mit „Board und USB Port erkennen“ lässt er sich suchen.') + vbCr  # v1.50
    Msg += M09.Get_Language_Str('- Ein anderes USB-Kabel (es muss Daten übertragen) und einen anderen USB-Anschluss probieren.') + vbCr  # v1.50
    Msg += M09.Get_Language_Str('- Der Anschluss darf nicht von einem anderen Programm benutzt werden (zum Beispiel vom Seriellen Monitor).')  # v1.50
    Msg += vbCr + vbCr + M09.Get_Language_Str('Die vollständige Ausgabe steht im Fenster Kompilieren und Hochladen und im Protokoll (Hilfe → Logfile anzeigen).')  # v1.50
    Msg += vbCr + vbCr + M09.Get_Language_Str('Wenn sich der Fehler nicht finden lässt und immer wieder auftritt, bitte die Ausgabe im Fenster Kompilieren und Hochladen (nach oben scrollen bis zur ersten Meldung) zusammen mit einer ausführlichen Beschreibung an https://forum.mobaledlib.de schicken.')  # v1.50
    upload_logger.warning('Hochladen fehlgeschlagen (das Programm war gebaut): %s', Line)  # v1.50
    P01.MsgBox(Msg, vbInformation, M09.Get_Language_Str('Hochladen fehlgeschlagen'))  # v1.50


def Show_Failed_Generic():  # v1.50
    # Meldung, wenn in der Ausgabe nichts zu erkennen ist (zum Beispiel wurde der Befehl nicht gestartet)  # v1.50
    upload_logger.warning('Kompilieren oder Hochladen fehlgeschlagen: keine Ausgabe zum Auswerten.')  # v1.50
    P01.MsgBox(M09.Get_Language_Str('Es ist ein Fehler aufgetreten ;-(') + vbCr + vbCr + M09.Get_Language_Str('Das Kompilieren oder Hochladen ist fehlgeschlagen, in der Ausgabe war keine Meldung zu erkennen. Zur Fehlersuche kann man die letzten Änderungen rückgängig machen und es noch einmal versuchen.') + vbCr + vbCr + M09.Get_Language_Str('Wenn sich der Fehler nicht finden lässt und immer wieder auftritt, bitte die Ausgabe im Fenster Kompilieren und Hochladen (nach oben scrollen bis zur ersten Meldung) zusammen mit einer ausführlichen Beschreibung an https://forum.mobaledlib.de schicken.'), vbInformation, M09.Get_Language_Str('Fehler beim Hochladen des Programms'))  # v1.50


def Block_ESP32S3_USB():  # v1.52
    """ESP32-S3 am USB-Stecker (303A, Serial am USB): dort verliert der Treiber des Chips (HWCDC) Daten. Hochladen und Verbinden sind gesperrt, der Anwender muss den UART-Stecker waehlen.
    True (mit Meldung), wenn der Anschluss im Blatt der USB-Stecker eines ESP32-S3 ist; dann darf nicht hochgeladen werden."""  # v1.52
    try:  # v1.52
        if M02a.Get_BoardTyp() != M02.HT_ESP32:  # v1.52
            return False  # v1.52
        port = str(F00.port_check_format(str(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value or '').strip().lstrip('*')) or '').strip()  # v1.52
        if port == '' or InStr(port, 'IP:') > 0:  # v1.52
            return False  # v1.52
        import headless.headless_usb_detect as UD  # v1.52
        import proggen.M07_COM_Port as M07  # v1.52
        if UD.chip_for_device(port, comports=ST.list_com_ports) != 'ESP32S3_USB':  # v1.52
            return False  # v1.52
    except Exception:                                      # noqa: BLE001  # v1.52
        logging.getLogger(__name__).debug('Chip des ESP32 nicht ermittelt', exc_info=True)  # v1.52
        return False  # v1.52
    logging.warning('Hochladen gesperrt: ESP32-S3 am USB-Stecker (%s)', port)  # v1.52
    P01.MsgBox(Replace(M09.Get_Language_Str('Der ESP32-S3 ist über den USB-Stecker (#1#) verbunden. Am USB-Stecker gehen Daten verloren, Hochladen und Verbinden sind dort gesperrt. Bitte den anderen USB-Stecker des Boards verwenden und den Port neu wählen.'), '#1#', str(port)), vbExclamation, M09.Get_Language_Str('ESP32-S3: USB-Stecker'))  # v1.52
    return True  # v1.52


def Device_Type_Of_Port(port):  # v1.56: Typ des Geraets an einem Anschluss: 'Nano', 'ESP32' (ESP32 und ESP32-S3), 'Pico', 'Servo' oder '' (kein Geraet)
    import headless.headless_usb_detect as UD  # v1.56
    import proggen.M07_COM_Port as M07  # v1.56
    for cp in ST.list_com_ports():  # v1.56  # Testordner: eine Quelle der Anschlussliste
        if str(cp.device).upper() == str(port).upper():  # v1.56
            if str(getattr(cp, "hwid", "")).lower() == "com0com":  # Testordner: Fake-Anschluss ohne esptool; Typ wie in der Geraeteauswahl (v1.59)
                return M07.Classify_Port(cp) or ''  # v1.59: ein Nano-Fake ist 'Nano'; eine Stelle fuer den Typ
            chip = UD.apply_verified(cp.device, UD.chip_for_port(cp))  # v1.56: ESP32 oder ESP32-S3 (esptool-Pruefung eingeschlossen)
            if chip in ('ESP32', 'ESP32S3', 'ESP32S3_USB'):  # v1.56
                return 'ESP32'  # v1.56
            return M07.Classify_Port(cp) or ''  # v1.56
    return ''  # v1.56


def Check_Device_Type_For_Sheet():  # v1.56: Der Typ des Blattes muss zum Geraet am eingetragenen Anschluss passen (ESP32 und ESP32-S3 sind beide ESP32). Falsch: Meldung, False
    if M02a.Get_BoardTyp() == M02.HT_PICO:  # v1.56
        sheet_type = 'Pico'  # v1.56
    elif M02a.Get_BoardTyp() == M02.HT_ESP32:  # v1.56
        sheet_type = 'ESP32'  # v1.56
    else:  # v1.56
        sheet_type = 'Nano'  # v1.56
    port = str(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value or '').strip().lstrip('*').strip()  # v1.56
    if port == '' or InStr(port, 'IP:') > 0 or InStr(str(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value or ''), 'WLAN') > 0:  # v1.56: WLAN und IP sind nicht pruefbar
        return True  # v1.56
    port = str(F00.port_check_format(port) or '').strip()  # v1.56
    found = Device_Type_Of_Port(port)  # v1.56
    if found == sheet_type:  # v1.56
        return True  # v1.56
    import proggen.M07_COM_Port_New as M07New_  # v1.61: lokal wegen des Kreisimports (M07_COM_Port_New importiert M08)
    if found != '' and M07New_.Is_Foreign_Confirmed(port):  # v1.61: der Anwender hat dieses Geraet in der Geraeteauswahl als Ziel bestaetigt (Identitaetswechsel): nicht noch einmal sperren
        logging.info('Typpruefung: %s am Anschluss %s, vom Anwender in der Geraeteauswahl bestaetigt', found, port)  # v1.61
        return True  # v1.61
    if sheet_type == 'ESP32' and found == 'Nano':  # v1.56: USB-Seriell-Wandler (CH340, FTDI) gibt es auch auf ESP32-Platinen: Erkennung unsicher, nicht sperren (wie vor 6.45)
        return True  # v1.56
    if found == '':  # v1.56: kein Geraet am Anschluss: die bisherige Meldung mit Suchen / Weiter / Abbrechen (wie in Check_If_Arduino_could_be_programmed_and_set_Board_type)
        Msg = Replace(Replace(M09.Get_Language_Str('Fehler: Es ist kein #2# an COM Port #1# angeschlossen.'), '#1#', port), '#2#', sheet_type)  # v1.56
        Title_ = Replace(M09.Get_Language_Str('Fehler bei der Überprüfung des angeschlossenen #2#'), '#2#', sheet_type)  # v1.56
        if getattr(P01, 'MsgBoxLabelled', None) is not None:  # v1.56
            Msg = Msg + vbCr + vbCr + Replace(M09.Get_Language_Str("Mit 'Suchen' wird mit einem anderen #2# oder einem anderen COM Port noch einmal gesucht."), '#2#', sheet_type) + vbCr + Replace(M09.Get_Language_Str("Mit 'Weiter' wird die Meldung ignoriert und versucht den #2# trotzdem zu programmieren."), '#2#', sheet_type) + vbCr + M09.Get_Language_Str("Mit 'Abbrechen' wird der Vorgang beendet.")  # v1.56
            answer = P01.MsgBoxLabelled(Msg, vbYesNoCancel + vbQuestion, Title_, {vbYes: M09.Get_Language_Str('Suchen'), vbNo: M09.Get_Language_Str('Weiter'), vbCancel: M09.Get_Language_Str('Abbrechen')})  # v1.56
        else:  # v1.56
            Msg = Msg + vbCr + vbCr + Replace(M09.Get_Language_Str("Wollen sie es noch mal mit einem anderen #2# oder einem anderen COM Port versuchen?"), '#2#', sheet_type) + vbCr + Replace(M09.Get_Language_Str("Mit 'Nein' wird die Meldung ignoriert und versucht den #2# trotzdem zu programmieren."), '#2#', sheet_type)  # v1.56
            answer = P01.MsgBox(Msg, vbYesNoCancel + vbQuestion, Title_)  # v1.56
        if answer == vbYes:  # v1.56: Suchen: den Suchdialog (Geraeteauswahl) oeffnen, danach Typ erneut pruefen
            import proggen.M07_COM_Port_New as M07New  # v1.56: lokal wegen des Kreisimports (M07_COM_Port_New importiert M08)
            if M07New.USB_Port_Dialog(M25.COMPort_COL):  # v1.56
                return Check_Device_Type_For_Sheet()  # v1.56
            return False  # v1.56: Dialog abgebrochen
        return answer == vbNo  # v1.56: Weiter: ohne Geraet mit dem Typ des Blattes weiter; Abbrechen: Vorgang beendet
    msg = M09.Get_Language_Str('Der Typ im Blatt (#1#) passt nicht zum Gerät am Anschluss #2#. Gefunden: #3#. Bitte ein Gerät des Typs #1# anschließen oder den passenden Anschluss wählen und dann erneut übertragen.')  # v1.56
    msg = Replace(msg, '#1#', sheet_type)  # v1.56
    msg = Replace(msg, '#2#', port)  # v1.56
    msg = Replace(msg, '#3#', found)  # v1.56
    P01.MsgBox(msg, vbCritical, M09.Get_Language_Str('Gerätetyp passt nicht zum Blatt'))  # v1.56
    return False  # v1.56


def Adapt_ESP32_Chip_To_Port():  # v1.52
    """Vor dem Erzeugen der Kopfdatei und dem Hochladen: Ist der Anschluss im Blatt ein ESP32-S3 (USB-ID, headless_usb_detect.chip_for_port), stellt es die Build-Optionen auf den S3 ein,
    am nativen USB-Anschluss (303A) mit Serial ueber USB, an einer USB-UART-Bruecke (CH343) mit Serial ueber UART; ein klassischer ESP32 (CP210x) bekommt BOARD_ESP32. Der Anwender waehlt
    immer nur LichtMaschine Pro. Unbekannter Chip, WLAN oder kein ESP32 im Blatt: nichts aendern. True, wenn die Build-Optionen geaendert wurden."""  # v1.52
    try:  # v1.52
        if M02a.Get_BoardTyp() != M02.HT_ESP32:  # v1.52
            return False  # v1.52
        _cur0 = str(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value or '')  # v1.52
        if 'esp32s3' in _cur0.lower() and not M02.S3_Enabled():  # v1.52: Einstellung ESP32-S3 Unterstuetzung aus: das Blatt geht zurueck auf den klassischen ESP32
            P01.CellDict[M02.SH_VARS_ROW, M25.BUILDOP_COL] = M02.BOARD_ESP32  # v1.52
            logging.info('ESP32-S3 Unterstuetzung ist aus: Build Optionen %r -> ESP32', _cur0)  # v1.52
        port = str(F00.port_check_format(str(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value or '').strip().lstrip('*')) or '').strip()  # v1.52: '*' = belegt, 24 -> COM24
        if port == '' or InStr(port, 'IP:') > 0:  # v1.52
            return False  # v1.52
        import headless.headless_usb_detect as UD  # v1.52
        import proggen.M07_COM_Port as M07  # v1.52
        want = M02.ESP32_Board_for_chip(UD.chip_for_device(port, comports=ST.list_com_ports))  # v1.52
        cur = P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value  # v1.52
        if not want or M02.Same_ESP32_Option(cur, want):  # v1.52
            return False  # v1.52
        P01.CellDict[M02.SH_VARS_ROW, M25.BUILDOP_COL] = want  # v1.52
        logging.info('Hochladen: Chip an %s, Build Optionen %r (vorher %r)', port, want, cur)  # v1.52
        return True  # v1.52
    except Exception:                                      # noqa: BLE001  # v1.52
        logging.getLogger(__name__).debug('Chip des ESP32 nicht ermittelt', exc_info=True)  # v1.52
        return False  # v1.52



_Board_Restart_Running = False  # v1.54: verhindert eine Schleife beim Neuerzeugen der Kopfdatei


def Board_Changed_Restart(BoardBefore, ComPortColumn, CreateFilesOnly=False, HexFile=''):  # v1.54
    """True, wenn in der Geraeteauswahl der Typ der LichtMaschine umgestellt wurde (zum Beispiel Pico -> ESP32).
    Die Kopfdatei (Pins, Konfigurationsdatei, Signatur) gehoert dann zum alten Typ und muss neu erzeugt werden;
    sonst baut PlatformIO die Pico-Kopfdatei fuer den ESP32 (FastLED: 'Invalid pin specified')."""  # v1.54
    if CreateFilesOnly or HexFile != '' or ComPortColumn != M25.COMPort_COL or _Board_Restart_Running:  # v1.54
        return False  # v1.54
    return M02a.Get_BoardTyp() != BoardBefore  # v1.54


def Restart_With_New_Board(BoardBefore):  # v1.54
    """Kopfdatei fuer den neuen Typ erzeugen und noch einmal hochladen (M06.Create_HeaderFile ruft wieder Compile_and_Upload_Prog_to_Arduino)."""  # v1.54
    global _Board_Restart_Running  # v1.54
    upload_logger.info('Typ der LichtMaschine in der Geraeteauswahl von %s auf %s umgestellt: die Kopfdatei wird fuer den neuen Typ neu erzeugt', BoardBefore, M02a.Get_BoardTyp())  # v1.54
    _Board_Restart_Running = True  # v1.54
    try:  # v1.54
        return bool(M06.Create_HeaderFile())  # v1.54
    finally:  # v1.54
        _Board_Restart_Running = False  # v1.54


def Compile_and_Upload_Prog_to_Arduino(InoName, ComPortColumn, BuildOptColumn, SrcDir,CreateFilesOnly=False, LEDsInUse=None, HexFile='', StepTitle=''): # 20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files  # v1.12
    ComPort = String()

    BuildOptions = String()

    CommandStr = String()

    ResFile = String()

    Mode = String()

    DeviceSignature = int()

    CPUType = String()

    #*HL hwnd = LongPtr()

    #*HL ArduName = String()

    #*HL TextColor = int()

    #*HL Res = ShellAndWaitResult()
    PG.global_controller.execute_upload = True
    if PG.global_controller.ARDUINOTest:
        # answer = tk.messagebox.askyesnocancel ('ARDUINOTest','Kompilieren und Hochladen (ja)\nNur Kompilieren (Nein)\nAbbrechen',default='yes')  # v1.17 (entfallen)
        answer = P01.MsgBox('Kompilieren und Hochladen (Ja)\nNur Kompilieren (Nein)\nAbbrechen', vbQuestion + vbYesNoCancel, 'ARDUINOTest')  # v1.17: Web-Dialog
        if answer == vbCancel:  # v1.17
            return False# cancelation return to "ConfigurationOage"
        PG.global_controller.execute_upload = (answer == vbYes) # True=compile and upload - False = only compile  # v1.17
            

    Start = Variant()
    fn_return_value=False
    # 20.12.21: Jürgen add CreateFilesOnly for programatically generation of header files
    #------------------------------------------------------------------------------------------------------------------------------------------------
    ## VB2PY (CheckDirective) VB directive took path 1 on VBA7
    # 05.06.20:
    #*HL hwnd = Application.hwnd
    ## VB2PY (CheckDirective) VB directive took path 1 on OLD_LIB_CHECK
    Check_Required_Libs_and_Install_missing()
    if ComPortColumn == M25.COMPort_COL:
        SetArduName('LED')
    else:
        SetArduName(M25.Page_ID)
        
    #P01.Unload(UserForm_Options) # already done
    F00.StatusMsg_UserForm.ShowDialog(Replace(M09.Get_Language_Str('Programmiere #1#'), "#1#", GetArduName()) + vbCr + M30.FileNameExt(InoName), '...')
    
    BoardBefore = M02a.Get_BoardTyp()  # v1.54: Typ der LichtMaschine, fuer den die Kopfdatei erzeugt wurde
    Fn_result, BuildOptions, DeviceSignature = Check_If_Arduino_could_be_programmed_and_set_Board_type(ComPortColumn, BuildOptColumn, BuildOptions, DeviceSignature,CreateFilesOnly=CreateFilesOnly)
    if Fn_result == False:
        Stop_Compile_Time_Display()
        return fn_return_value
    if Board_Changed_Restart(BoardBefore, ComPortColumn, CreateFilesOnly, HexFile):  # v1.54: in der Geraeteauswahl auf einen anderen Typ umgestellt: Kopfdatei neu erzeugen
        Stop_Compile_Time_Display()  # v1.54
        return Restart_With_New_Board(BoardBefore)  # v1.54
    CPUType = GetCPUTypeFromSignature(DeviceSignature, '')
    if CPUType != '':
        F00.StatusMsg_UserForm.ShowDialog(Replace(M09.Get_Language_Str('Programmiere #1# '), '#1#', GetArduName()) + vbCr + M30.FileNameExt(InoName) + vbCr + CPUType, '...')
    ComPort = P01.Cells(M02.SH_VARS_ROW, ComPortColumn)
    ComPort = F00.port_check_format(ComPort)
    Update_Compile_Time(True)
    
    # 21.01.2021 Optionally get IP Address from cell left to com port
    if M02a.Get_BoardTyp() == M02.HT_ESP32 and P01.Cells(M02.SH_VARS_ROW, ComPortColumn + 1) != "":
        ComPort = P01.Cells(M02.SH_VARS_ROW, ComPortColumn + 1)
        ComPort = F00.port_check_format(ComPort)
    
    if (M02a.Get_BoardTyp() == M02.HT_ESP32 and not CreateFilesOnly
            and getattr(PG.global_controller, 'execute_upload', True) and ComPortColumn == M25.COMPort_COL):  # v1.57
        from headless.headless_firmware_identity import ensure_target  # v1.57
        try:  # v1.57
            ensure_target(str(ComPort), 'LICHTMASCHINE')  # v1.57
        except ValueError as error:  # v1.57
            from _web.web_i18n import tr  # v1.57
            P01.MsgBox(tr(str(error)), vbCritical)  # v1.57
            Stop_Compile_Time_Display()  # v1.57
            return False  # v1.57
    ResFile = 'Start_Arduino_Result.txt'
    if ComPortColumn == M25.COMPort_COL:
        if M25.Page_ID == 'CAN':
            Mode = 'CAN'
        else:
            Mode = 'Left'
        SetArduName("LED")
    else:
        Mode = 'Right'
        SetArduName("Page_ID")
    TextColor = vbWhite
    if M02a.Get_BoardTyp() == M02.HT_ESP32 or M02a.Get_BoardTyp() == M02.HT_PICO:
        if Mode == 'Right':
            P01.MsgBox(M09.Get_Language_Str('Wenn der ESP32 verwendet wird, dann wird kein rechter Arduino benötigt'), vbInformation, M09.Get_Language_Str('Rechter Arduino nicht benötigt'))
            return fn_return_value
        else:
            Mode = M02a.Get_BoardTyp()
            if Mode==M02.HT_PICO and M25.Page_ID == 'Selectrix':
                P01.MsgBox(Replace('Error: The #1# support for \'' + M25.Page_ID + '\' is not finished yet',"#1#",Mode), vbInformation, Replace("#1# support not finished","#1#",Mode))
                return fn_return_value
        TextColor = vbYellow
        # 27.11.20: Juergen
    CPUType = GetCPUTypeFromSignature(DeviceSignature, 'atmega328p')
    # 08.12.23: Jürgen
    #CommandStr = '"' + Create_Cmd_file(ResFile, ComPort, BuildOptions, InoName, Mode, SrcDir, CPUType) + '"'
    # added support for Linux and Mac
    system_platform = platform.platform()
    if not "Windows" in system_platform or M02a.Get_BoardTyp() == M02.HT_PICO:
        useARDUINO_IDE=True
    else:
        useARDUINO_IDE=False
        
    if PG.global_controller.ARDUINOTest:
        # answer = tk.messagebox.askyesnocancel ('ARDUINOTest','Use ARDUINO IDE (ja)\nuse ARDUINO Builder (Nein)\nAbbrechen',default='yes')  # v1.17 (entfallen)
        answer = P01.MsgBox('Use ARDUINO IDE (Ja)\nuse ARDUINO Builder (Nein)\nAbbrechen', vbQuestion + vbYesNoCancel, 'ARDUINOTest')  # v1.17: Web-Dialog
        if answer == vbCancel:  # v1.17
            return False# cancelation return
        useARDUINO_IDE = (answer == vbYes)  # v1.17
    
    if PG.get_global_controller().useARDUINO_IDE==True or (M02a.Get_BoardTyp() == M02.HT_ESP32 and PG.get_global_controller().useESP32WinBat==False) or M02a.Get_BoardTyp() == M02.HT_PICO:
        useARDUINO_IDE = True
        
    if type(ComPort) == str and InStr(ComPort, 'IP:') > 0 and M02a.Get_BoardTyp() == M02.HT_PICO:
        Start = P01.Time()
        res = M06cfg.create_MLLconfig_and_upload_to_PICO(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL), "", LEDsInUse)
        #P01.Unload(F00.StatusMsg_UserForm)
        Stop_Compile_Time_Display()
        Debug.Print('Compile and upload duration: ' + P01.Format(P01.Time() - Start, 'hh:mm:ss'))
        if res:
            M30.Show_Status_for_a_while(M09.Get_Language_Str('Programm erfolgreich hochgeladen. Konfig erstellen und Hochladen dauerte ') + P01.Format(P01.Time() - Start, 'hh:mm:ss'), '00:02:00')
            PG.global_controller.showFramebyName("ProgGeneratorPage")
        else:
            arduinoMonitorPage=PG.global_controller.getFramebyName ("ARDUINOMonitorPage")
            arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="Error")
            Failed = True
        return
    if M28.Get_Bool_Config_Var("Use_PlatformIO") == False:
        if not useARDUINO_IDE: 
            CommandStr = '"' + Create_Cmd_file(ResFile, ComPort, BuildOptions, InoName, Mode, SrcDir, CPUType) + '"'
        else:
            CommandStr = Create_ARDUINO_IDE_Cmd(ResFile, ComPort, BuildOptions, InoName, Mode, SrcDir, CPUType)
    else:
        # CommandStr = Create_PIO_Build_cmd(ResFile, ComPort, BuildOptions, InoName, Mode, SrcDir, CPUType)  # v1.09 (entfallen)
        if HexFile != '':                                                                  # fertige Datei hochladen, nichts uebersetzen  # v1.09
            CommandStr = Create_PIO_Hex_cmd(ResFile, ComPort, BuildOptions, HexFile)  # v1.09
        else:  # v1.09
            CommandStr = Create_PIO_Build_cmd(ResFile, ComPort, BuildOptions, InoName, Mode, SrcDir, CPUType)  # v1.09
    
    
    # 02.11.19: Added Quotation marks to prevent Problems with special characters in the path like '&'
    # Disable "serial.SerialDiscovery" trial 2
    # 16.03.20:
    # Problem: Change the background color to Red is not working
    #CommandStr = CommandStr & " 2>&1 | find /v "" StatusLogger "" | find /v ""serial.SerialDiscovery"" | find /v ""fungsvorgang...
    
    
    if CommandStr == '' or CommandStr == '""':
        P01.Unload(F00.StatusMsg_UserForm)
        M30.EndProg()
        return False
    
    if CreateFilesOnly:
        Stop_Compile_Time_Display()
        fn_return_value = True
        return fn_return_value
    
    Start = P01.Time()
    Last_Upload.update(ok=False, host='')  # v1.24
    _Clear_Last_Output()  # v1.50
    # if Dir(SrcDir + InoName) == '':  # v1.09 (entfallen)
    if HexFile == '' and Dir(SrcDir + InoName) == '':  # v1.09
        P01.Unload(F00.StatusMsg_UserForm)
        P01.MsgBox(M09.Get_Language_Str('Fehler das Programm ') + InoName + M09.Get_Language_Str(' ist nicht vorhanden in: ') + vbCr + '  \'' + SrcDir + '\'', vbCritical, M09.Get_Language_Str('Fehler Ino-Programm nicht vorhanden'))
        M30.EndProg()
    #*HL Failed = Not UpdateSimulatorIfNeeded(False, Get_Num_Config_Var_Range("SimAutostart", 0, 3, 0) = 2 Or Get_Num_Config_Var_Range("SimAutostart", 0, 3, 0) = 3)
    
    # Failed = not M39.UpdateSimulatorIfNeeded(False, (M28.Get_Num_Config_Var_Range("SimAutostart", 0, 3, 0) in (2,3)))  # v1.20 (entfallen)
    DynDone = False  # v1.25: nur die Konfiguration wurde uebertragen (ESP32/Pico, Option serial_cfg)
    if HexFile == '' and M42.Upload_Possible(Mode, ComPort):  # v1.25
        Shared = M42.Reuse_Connection(ComPort)  # v1.40: schon im EFFECT Mode mit diesem Anschluss verbunden: Verbindung nicht schliessen und neu oeffnen
        if not Shared:  # v1.40
            PG.global_controller.disconnect()  # v1.25
        DynDone = M42.Try_Config_Only(ComPort, shared=Shared)  # v1.25, v1.40
        SendFailed = '' if DynDone else M42.Send_Failed()  # v1.51: Firmware passt, nur die Uebertragung scheiterte: kein Build
        if SendFailed:  # v1.51
            Stop_Compile_Time_Display()  # v1.51
            P01.MsgBox(SendFailed, vbInformation, M09.Get_Language_Str('Konfiguration nicht übertragen'))  # v1.51
            PG.global_controller.showFramebyName("ProgGeneratorPage")  # v1.51
            return False  # v1.51: Last_Upload.ok ist schon False
        if not DynDone and M02a.Get_BoardTyp() == M02.HT_PICO and str(ComPort).strip().upper() in ST.testfake_ports():  # Testordner: am Fake-Pico nie das ganze Programm hochladen (picotool gibt es dort nicht)
            upload_logger.warning("Testfake-Pico %s: Konfiguration nicht übertragen, kein Hochladen des ganzen Programms.", ComPort)
            Stop_Compile_Time_Display()
            return False
    Failed = not M39.UpdateSimulatorIfNeeded(False, (M39.Get_Sim_Mode() in (2,3)))  # v1.20

    if not Failed and not DynDone:  # v1.25
        # Change to the directory because the Arduino compiler doesn't like special characters like "ä" in the path
        SafeChDriveAndDir(SrcDir)
        # 18.01.24: Jürgen
        if Use_Excel_Console():
            # 27.11.20 Juergen: use modal ShellExecute user form
            #*HL needs to be reworked
            pass
            Stop_Compile_Time_Display()
            F00.notimplemented("Excel Console")
            #Res = UserForm_RunProgram.ShellExecute(CommandStr, 0, Replace(Get_Language_Str('Programmiere #1# Arduino'), "#1#", ArduName) + ' - ' + FileNameExt(InoName), PromptUser, 0x800000, TextColor, Get_Language_Str('Senden zum Arduino abbrechen?'))
        else:
            # Pico: serial/location VOR dem Upload ermitteln (für After_Full_Flash nach Reboot)  # v1.34
            pico_serial = None  # v1.34
            pico_location = None  # v1.34
            if M02a.Get_BoardTyp() == M02.HT_PICO:  # v1.34
                for d, vid, pid, serial, location in DC.list_port_names():  # v1.34
                    if d == ComPort:  # v1.34
                        pico_serial = serial  # v1.34
                        pico_location = location  # v1.34
                        break  # v1.34
            PG.global_controller.disconnect()
            #Res = M40.ShellAndWait(CommandStr, 0, vbNormalFocus, PromptUser)
            FastReason = M42.Fallback_Text()  # v1.43: nach einem Rueckfall vom schnellen Upload steht der Grund im Fenster: nicht leeren
            if type(CommandStr) == str:
                # Res = PG.dialog_parent.start_ARDUINO_program_cmd(CommandStr,arduino_type=Mode)  # v1.12 (entfallen)
                Title = StepTitle  # v1.12
                if Title == '' and HexFile != '':                                              # fertige Datei: nichts wird kompiliert, es dauert nur Sekunden  # v1.12
                    Title = M09.Get_Language_Str('Hochladen gestartet. Die fertig übersetzte Datei wird hochgeladen (es wird nichts übersetzt).')  # v1.12
                if Title != '':  # v1.12
                    # Res = PG.dialog_parent.start_ARDUINO_program_cmd(CommandStr,arduino_type=Mode, title=Title, empty_text=not M42.Output_Written())  # v1.26  # v1.42 (entfallen)
                    # Res = PG.dialog_parent.start_ARDUINO_program_cmd(CommandStr,arduino_type=Mode, title=Title, empty_text=True, preface=M42.Fallback_Text())  # v1.42  # v1.43 (entfallen)
                    Res = PG.dialog_parent.start_ARDUINO_program_cmd(CommandStr,arduino_type=Mode, title=Title, empty_text=(FastReason == ""))  # v1.43
                else:  # v1.12
                    # Res = PG.dialog_parent.start_ARDUINO_program_cmd(CommandStr,arduino_type=Mode, empty_text=not M42.Output_Written())  # v1.26  # v1.42 (entfallen)
                    # Res = PG.dialog_parent.start_ARDUINO_program_cmd(CommandStr,arduino_type=Mode, empty_text=True, preface=M42.Fallback_Text())  # v1.42  # v1.43 (entfallen)
                    Res = PG.dialog_parent.start_ARDUINO_program_cmd(CommandStr,arduino_type=Mode, empty_text=(FastReason == ""))  # v1.43
            else:
                show_intro = True
                for command in CommandStr:
                    Res = PG.dialog_parent.start_ARDUINO_program_cmd(command,arduino_type=Mode, empty_text=False, show_intro=show_intro)
                    if Res != 0:
                        break
                    show_intro = False
                    #Stop_Compile_Time_Display()
        # Bring Excel to the top                                                ' 19.05.20:
        # Is not working if an other application has be moved above Excel with Alt+Tab
        # But this is a feature of Windows.
        #   See: https://docs.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setforegroundwindow
        # But it brings up excel again after the upload to the Arduino
        # Without this funchion an other program was activated after the upload for some reasons
        #Bring_to_front(hwnd)
        if (Res == M40.Success) or (Res == M40.Timeout) or (Res == M40.UserBreak):
            pass
        else:
            Failed = True
        #    P01.Unload(F00.StatusMsg_UserForm)
        #    P01.MsgBox(M09.Get_Language_Str('Fehler ') + Res + M09.Get_Language_Str(' beim Starten des Arduino Programms \'') + CommandStr + '\'', vbCritical, M09.Get_Language_Str('Fehler beim Starten des Arduino programms'))
        
        if Dir(ResFile) != '':
            arduinoMonitorPage=PG.global_controller.getFramebyName ("ARDUINOMonitorPage")
            arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="Error")
            Failed = True
    
    if Failed:
        # _lines = getattr(PG.global_controller.getFramebyName("ARDUINOMonitorPage"), 'lines', [])  # v1.13: Ausgabe dieses Laufs (Web); sonst leer  # v1.50 (entfallen)
        _lines = Output_Lines(_Last_Output())  # v1.50: Ausgabe dieses Laufs (Prog_Generator.last_output)
        if sys.platform.startswith('win') and M02a.Get_BoardTyp() == M02.HT_PICO and Pico_Failed_Unable_To_Connect(_lines):  # v1.44: picotool findet den Pico nicht (Treiber WinUSB): beim naechsten Hochladen mbed, ohne Meldung
            _PICO_DRIVER["force_mbed"] = True  # v1.44
            upload_logger.warning('Hochladen: picotool konnte den Pico nicht ansprechen (unter Windows fehlt meist der Treiber WinUSB). Beim naechsten Hochladen wird mit upload_protocol = mbed ueber das Laufwerk RPI-RP2 hochgeladen.')  # v1.44
        if Upload_Failed_Only_in_Verify(_lines):  # v1.13: nur die Pruefung nach dem Schreiben ist gescheitert
            upload_logger.warning('Hochladen: Das Programm wurde geschrieben, nur die Pruefung (Zuruecklesen des Speichers) ist gescheitert. Moegliche Ursachen: falscher Bootloader (Hardware Optionen, Knopf Suchen), USB-Kabel oder Anschluss, Stromversorgung.')  # v1.13
            P01.MsgBox(M09.Get_Language_Str('Das Programm wurde auf die LichtMaschine geschrieben, aber die anschließende Prüfung (Rücklesen des Speichers) ist fehlgeschlagen.\n\nDie LichtMaschine arbeitet meist trotzdem mit dem neuen Programm: Blinkt die Heartbeat LED?\n\nMögliche Ursachen und Hilfen:\n- Verbindung zur LichtMaschine trennen, dann in den Hardware Optionen den Knopf „Suchen“ drücken. Dabei wird der Bootloader neu erkannt.\n- Ein anderes USB-Kabel und einen anderen USB-Anschluss probieren.\n- Die LEDs nicht über den USB-Anschluss des Computers versorgen.\n\nDie Einzelheiten stehen im Protokoll (Hilfe → Logfile anzeigen).'), vbInformation, M09.Get_Language_Str('Hochladen: Prüfung fehlgeschlagen'))  # v1.13  # v4.67  # v5.74
        elif Upload_Failed_Not_In_Sync(_lines):  # v1.14: der Bootloader antwortet nicht
            upload_logger.warning('Hochladen: Der Bootloader antwortet nicht (avrdude: not in sync). Moegliche Ursachen: falscher Bootloader am Gerät, USB-Kabel oder Anschluss.')  # v1.14
            P01.MsgBox(M09.Get_Language_Str('Die LichtMaschine antwortet beim Hochladen nicht (avrdude: not in sync).\n\nMögliche Ursachen und Hilfen:\n- Der Bootloader passt nicht zum Gerät: Verbindung zur LichtMaschine trennen, dann in den Hardware Optionen den Knopf „Suchen“ drücken. Dabei wird der Bootloader neu erkannt.\n- Ein anderes USB-Kabel (es muss Daten übertragen) und einen anderen USB-Anschluss probieren.\n- Der Anschluss darf nicht von einem anderen Programm benutzt werden (zum Beispiel vom Seriellen Monitor).\n\nDie Einzelheiten stehen im Protokoll (Hilfe → Logfile anzeigen).'), vbInformation, M09.Get_Language_Str('Hochladen: Keine Antwort'))  # v1.14  # v4.67  # v5.74
        else:  # v1.13
            # P01.MsgBox(M09.Get_Language_Str('Es ist ein Fehler aufgetreten ;-(' + vbCr + vbCr + 'Zur Fehlersuche kann man die letzten Änderungen wieder rückgängig machen und es noch mal versuchen. ' + vbCr + vbCr + 'Kommunikationsprobleme erkennt man an dieser Meldung: ' + vbCr + '   avrdude: ser_open(): can\'t open device "\\\\.\\') + P01.Cells(M02.SH_VARS_ROW, ComPortColumn) + '":' + vbCr + M09.Get_Language_Str('   Das System kann die angegebene Datei nicht finden.' + vbCr + 'In diesem Fall müssen die Verbindungen überprüft und der Arduino durch einen neuen ersetzt werden.' + vbCr + vbCr + 'Der Fehler kann auch auftreten wenn der DCC/LNet/Selextrix Arduino noch nicht programmiert wurde.' + vbCr + 'Am besten man steckt den rechten Arduino erst dann ein wenn er benötigt wird.' + vbCr + vbCr + 'Wenn der Fehler nicht zu finden ist und immer wieder auftritt, dann kann ein Screenshot des ' + 'vorangegangenen Bildschirms (Nach oben scrollen so dass die erste Meldung nach dem Arduino Bild zu sehen ist) ' + 'zusammen mit dem Excel Programm und einer ausführlichen Beschreibung an ' + vbCr + '  https://forum.mobaledlib.de' + vbCr + 'geschickt werden.'), vbInformation, M09.Get_Language_Str('Fehler beim Hochladen des Programms'))  # v1.13 (eingerueckt, unveraendert)  # v1.50 (entfallen)
            _stage = Failure_Stage(_lines, HexFile != '')  # v1.50
            if _stage == 'build':  # v1.50
                Show_Build_Failed(_lines)  # v1.50
            elif _stage == 'upload':  # v1.50
                Show_Upload_Failed(_lines, HexFile != '', Mode == 'Right')  # v1.50
            else:  # v1.50
                Show_Failed_Generic()  # v1.50
        M30.EndProg()
        return False
    else:
        Stop_Compile_Time_Display()
        Debug.Print('Compile and upload duration: ' + P01.Format(P01.Time() - Start, 'hh:mm:ss'))
        if DynDone:  # v1.25
            if M42.Already_Current():  # v1.53: nichts uebertragen: Hinweis und Fenster laenger offen
                Show_Already_Current()  # v1.53
            M30.Show_Status_for_a_while(M09.Get_Language_Str('Nur die Konfiguration wurde übertragen. Das Programm in der LichtMaschine ist unverändert. Dauer ') + P01.Format(P01.Time() - Start, 'hh:mm:ss'), '00:02:00')  # v1.25  # v5.74
        else:  # v1.25
            # if HexFile == '' and M42.Upload_Possible(Mode, ComPort) and not M42.After_Full_Flash(ComPort):  # v1.25: die Konfiguration kommt nach dem Programm  # v1.34 (entfallen)
            if HexFile == '' and M02a.Get_BoardTyp() == M02.HT_ESP32 and M42.Upload_Possible(Mode, ComPort):  # v1.32: altes Dateisystem loeschen
                __Erase_ESP32_Filesystem(ComPort)  # v1.32
            M42.Clear_Found_Port()  # v1.36: kein Anschluss aus einem frueheren Upload (anderes Board) ins Blatt schreiben
            if HexFile == '' and M42.Upload_Possible(Mode, ComPort) and not M42.After_Full_Flash(ComPort, expected_serial=pico_serial, expected_location=pico_location):  # v1.25: die Konfiguration kommt nach dem Programm  # v1.34
                P01.MsgBox(M09.Get_Language_Str('Das Programm wurde hochgeladen, die Konfiguration konnte aber nicht übertragen werden.\n\nDie LichtMaschine hat noch keine Konfiguration. Bitte noch einmal hochladen (Einzelheiten im Protokoll).'), vbInformation, M09.Get_Language_Str('Konfiguration nicht übertragen'))  # v1.25  # v5.74
            __Write_Back_New_ComPort(ComPortColumn, ComPort)  # v1.36: Pico meldet sich nach dem Neustart evtl. an einem anderen COM Port
            M30.Show_Status_for_a_while(M09.Get_Language_Str('Programm erfolgreich hochgeladen. Kompilieren und Hochladen dauerte ') + P01.Format(P01.Time() - Start, 'hh:mm:ss'), '00:02:00')
        PG.global_controller.showFramebyName("ProgGeneratorPage")
        Last_Upload.update(ok=(not CreateFilesOnly), host='')  # v1.24: Hochladen per USB geklappt
        fn_return_value = True                                                         # VBA: Compile_and_Upload_Prog_to_Arduino = True (fehlte in der Umstellung: 'R OK' wurde nie gesetzt)  # v1.10
        return fn_return_value  # v1.10
        
def Compile_and_Upload_Source_Project(Name, SourceDir, Generated, LibDeps, ComPort, BuildOptions, Device='', StepTitle=''):  # v1.62
    """Ein eigenes Programm (PlatformIO-Projekt aus SourceDir und den erzeugten Dateien Generated) für einen Nano übersetzen und hochladen, ohne Blatt: Anschluss (ComPort) und Board (BuildOptions,
    '--board arduino:avr:nano:cpu=...') kommen vom Aufrufer, der sie mit der Geräteauswahl des Programm Generators bestimmt hat. Fenster Kompilieren und Hochladen und Fehlermeldungen sind dieselben wie
    beim Programm Generator (Create_PIO_*, start_ARDUINO_program_cmd, Failure_Stage, Show_Build_Failed, Show_Upload_Failed). Device: Name des Geräts mit Artikel für die Meldungen. Rückgabe True bei Erfolg."""  # v1.62
    PG.global_controller.execute_upload = True  # v1.62
    CommandStr = Create_PIO_Source_cmd(Name, SourceDir, Generated, LibDeps, ComPort, BuildOptions)  # v1.62
    if CommandStr == '':  # v1.62
        return False  # v1.62
    Start = P01.Time()  # v1.62
    F00.StatusMsg_UserForm.ShowDialog(Replace(M09.Get_Language_Str('Programmiere #1#'), '#1#', Name), '...')  # v1.62
    Update_Compile_Time(True)  # v1.62
    PG.global_controller.disconnect()  # v1.62: der Anschluss muss frei sein (die Ausgabe des Laufs setzt execute_shell_cmd selbst zurück)
    Res = PG.dialog_parent.start_ARDUINO_program_cmd(CommandStr, arduino_type='Nano', title=StepTitle, empty_text=True, show_intro=False)  # v1.62
    Failed = Res not in (M40.Success, M40.Timeout, M40.UserBreak)  # v1.62
    if Failed:  # v1.62
        _lines = Output_Lines(_Last_Output())  # v1.62
        _stage = Failure_Stage(_lines, False)  # v1.62
        if _stage == 'build':  # v1.62
            Show_Build_Failed(_lines, Device)  # v1.62
        elif _stage == 'upload':  # v1.62
            Show_Upload_Failed(_lines, False, False, Device)  # v1.62
        else:  # v1.62
            Show_Failed_Generic()  # v1.62
        Stop_Compile_Time_Display()  # v1.62
        return False  # v1.62
    Stop_Compile_Time_Display()  # v1.62
    M30.Show_Status_for_a_while(M09.Get_Language_Str('Programm erfolgreich hochgeladen. Kompilieren und Hochladen dauerte ') + P01.Format(P01.Time() - Start, 'hh:mm:ss'), '00:02:00')  # v1.62
    return True  # v1.62


ALREADY_CURRENT_SECONDS = 10  # v1.53: so lange bleiben Hinweis und Fenster stehen


def Show_Already_Current():  # v1.53
    """Schnelles Update: die Konfiguration in der LichtMaschine war schon aktuell. Das Fenster Kompilieren und Hochladen bleibt
    ALREADY_CURRENT_SECONDS offen (auch wenn es nach Erfolg sofort schliessen soll) und eine Meldung 'Schon übertragen' erscheint so lange."""  # v1.53
    text = M09.Get_Language_Str('Schon übertragen: Die Konfiguration in der LichtMaschine ist schon aktuell. Es wurde nichts übertragen.')  # v1.53
    upload_logger.info('Schnelles Update: die Konfiguration im Geraet ist schon aktuell, nichts uebertragen')  # v1.53
    try:  # v1.53
        weblog = getattr(PG.global_controller, "weblog", None)  # v1.53
        if weblog is not None and hasattr(weblog, "hold_open"):  # v1.53
            weblog.hold_open(ALREADY_CURRENT_SECONDS)  # v1.53
        from _web import web_dialogs  # v1.53
        web_dialogs.notify(text, type="positive", seconds=ALREADY_CURRENT_SECONDS)  # v1.53
    except Exception:                                      # noqa: BLE001  # v1.53: ein fehlender Hinweis darf das Hochladen nicht stoeren
        upload_logger.debug("Hinweis 'Schon übertragen' nicht anzeigbar", exc_info=True)  # v1.53


def __Write_Back_New_ComPort(ComPortColumn, OldPort):  # v1.36
    """Pico: Nach dem Hochladen den neu gefundenen COM Port ins Blatt eintragen (nur Windows-Namen COMn). Eine Markierung '*' (belegt) bleibt erhalten."""  # v1.36
    new_port = M42.Found_Port()  # v1.36
    if not new_port:  # v1.36
        return  # v1.36
    s = str(new_port).strip()  # v1.36
    if not (s.upper().startswith("COM") and s[3:].isdigit()):  # v1.36: Linux/macOS-Pfade werden nicht geschrieben
        return  # v1.36
    digits = s[3:]  # v1.36
    cell = P01.Cells(M02.SH_VARS_ROW, ComPortColumn)  # v1.36
    old = str(cell.Value)  # v1.36
    if old.lstrip("*") == digits:  # v1.36: unveraendert
        return  # v1.36
    if old.startswith("*"):  # v1.36
        cell.Value = "*" + digits  # v1.36
    else:  # v1.36
        cell.Value = int(digits)  # v1.36
    Debug.Print('Neuer COM Port nach dem Hochladen: ' + str(OldPort) + ' -> ' + s)  # v1.36

def __Erase_ESP32_Filesystem(ComPort):  # v1.32
    """Nach dem vollstaendigen USB-Upload: Dateisystem-Partition des ESP32 loeschen. Ein altes LittleFS anderer Groesse (zum Beispiel von einem frueheren Projekt)
    laesst die neue Firmware beim Mounten abstuerzen und endlos neu starten. Die Konfiguration wird danach uebertragen; WLAN-Zugangsdaten bleiben."""  # v1.32
    try:  # v1.32
        from headless import headless_esp32_ota  # v1.32
        pio = Find_PIO() if M28.Is_PlatformIO() else None  # v1.32
        M42._out(M42._t("Das Dateisystem des ESP32 wird zurückgesetzt ..."))  # v1.32
        # if not headless_esp32_ota.erase_filesystem(ComPort, lambda text: upload_logger.info("%s", str(text).strip()), pio=pio):  # v1.32  # v1.52 (entfallen)
        if not headless_esp32_ota.erase_filesystem(ComPort, lambda text: upload_logger.info("%s", str(text).strip()), pio=pio,
                                                   chip="esp32s3" if M02.Is_ESP32S3(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value) else "esp32"):  # v1.52: esptool braucht den Chip
            upload_logger.warning("Dateisystem des ESP32 nicht geloescht")  # v1.32
    except Exception:                                      # noqa: BLE001  # v1.32
        upload_logger.warning("Dateisystem des ESP32 nicht geloescht", exc_info=True)  # v1.32


def GetCPUTypeFromSignature(DeviceSignature, DefaultType='ATMega328P'):
    _fn_return_value = False
    #------------------------------------------------------------------
    #Table 1. Device Signature Bytes differences
    # ATmega328   0x1E  0x95  0x14
    # ATmega328P  0x1E  0x95  0x0F
    _select73 = DeviceSignature
    if (_select73 == 0x1E950F):
        _fn_return_value = 'atmega328p'
    elif (_select73 == 0x1E9514):
        _fn_return_value = 'atmega328'
    elif (_select73 == 0x1E9516):
        _fn_return_value = 'atmega328pb'
    # elif (_select73 == 0x1E9651):  # v1.15 (entfallen: Nano Every)
    #     _fn_return_value = 'atmega4809'  # v1.15 (entfallen)
    else:
        _fn_return_value = DefaultType
    return _fn_return_value

# def Compile_and_Upload_ESP32_Setup(ctrl, board, port, *, host, upload_password, password, hostname, ota, firewall_hint):  # v1.22  # v1.30 (entfallen)
def Compile_and_Upload_ESP32_Setup(ctrl, board, port, *, host, upload_password, password, hostname, ota, firewall_hint, network_settings=None):  # v1.22  # v1.30
    """Build the active ESP32 project and transfer it using the selected transport."""  # v1.22
    from _web.web_i18n import tr  # v1.22
    from headless import headless_esp32_ota  # v1.22
    import proggen.M06_Write_Header as M06  # v1.22

    Last_Upload.update(ok=False, host='')  # v1.24
    log = ctrl.weblog  # v1.22
    log.set_title(tr("ESP32-Setup über WLAN übertragen") if host else tr("ESP32-Setup über USB übertragen"))  # v1.22
    log.delete_text_from_textwindow()  # v1.22
    log.show()  # v1.22
    watch = Build_Watch(log.add_text_to_textwindow)  # v1.54: Ausgabe des Builds ins Fenster, merkt sich den Linkerfehler des ESP32-Pakets
    try:  # v1.22
        if not host:  # v1.27 (Issue 50): USB: Anschluss vor dem langen Build pruefen; leer: aktive Verbindung uebernehmen oder Dialog Board und USB Port erkennen
            if not M07.Check_USB_Port_with_Dialog(M25.COMPort_COL):  # v1.27
                # raise ValueError(tr("Es ist kein USB-Anschluss gewählt."))  # v1.27  # v1.38 (entfallen)
                log.close_later(0)  # v1.38: Abbrechen in der Geraeteauswahl: das Uebertragungsfenster sofort schliessen
                return  # v1.38
            _raw = str(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL)).strip().lstrip("*").strip()  # v1.27
            port = ("COM" + _raw) if (_raw.isdigit() and os.name == "nt") else _raw  # v1.27
            _found = M07.Ensure_Existing_USB_Port(M25.COMPort_COL)  # v1.31: der Anschluss muss am Rechner existieren
            if not _found:  # v1.31
                raise ValueError(tr("Der USB-Anschluss {port} ist nicht vorhanden. Bitte „Board und USB Port erkennen“ ausführen.").replace("{port}", port))  # v1.31
            port = _found  # v1.31
        # if not M06.Create_HeaderFile(HeaderOnly=True):  # v1.22  # v1.29 (entfallen)
        import hashlib, json  # v1.29
        network = headless_esp32_ota.network_of(network_settings) if network_settings else None  # v1.30: statische IP (None = DHCP)
        # firmware_key = hashlib.sha256(json.dumps([hostname, password, bool(ota)], ensure_ascii=True).encode("utf-8")).hexdigest()  # v1.29  # v1.30 (entfallen)
        firmware_key = hashlib.sha256(json.dumps([hostname, password, bool(ota)] + ([network] if network else []), ensure_ascii=True, sort_keys=True).encode("utf-8")).hexdigest()  # v1.30 (DHCP: Schluessel wie bisher)
        if not M06.Create_HeaderFile(HeaderOnly=True, DynamicConfig=True, DynFirmwareKey=firmware_key):  # v1.22  # v1.29
            raise ValueError(tr("Die Projektkonfiguration konnte nicht erzeugt werden."))  # v1.22
        sketch = os.path.join(GetWorkbookPath(), M02.Ino_Dir_LED)  # v1.22
        if M42.Active() and getattr(ctrl, "execute_upload", True):  # v1.29
            ctrl.disconnect()  # v1.29
            if M42.Try_Config_Only(host or port, host=host, password=upload_password):  # v1.29
                if M42.Already_Current():  # v1.53: nichts uebertragen: Hinweis und Fenster laenger offen
                    Show_Already_Current()  # v1.53
                Last_Upload.update(ok=True, host=host or '')  # v1.29
                return  # v1.29
            if M42.Send_Failed():  # v1.51: Firmware passt, nur die Uebertragung scheiterte (Meldung steht im Protokoll): kein Build
                Last_Upload.update(ok=False, host='')  # v1.51
                return  # v1.51
        log.add_text_to_textwindow(tr("ESP32-Firmware wird kompiliert …"))  # v1.22
        pio = None  # v1.22
        if M28.Is_PlatformIO():  # v1.22
            pio = Find_PIO()  # v1.22
            if not Ensure_Git('esp32'):  # v1.33
                raise RuntimeError(tr("git fehlt. Bitte git installieren und den Vorgang wiederholen."))  # v1.33
            log.add_text_to_textwindow(tr("Build-Umgebung: PlatformIO"))  # v1.22
            image, partitions = headless_esp32_ota.build_platformio_project(  # v1.22
                # sketch, pio, password, log.add_text_to_textwindow,  # v1.22  # v1.54 (entfallen)
                sketch, pio, password, watch,  # v1.54: wie bisher ins Fenster, erkennt den Linkerfehler des ESP32-Pakets
                lambda path: Write_PIO_Project("esp32", path),  # v1.22
                hostname=hostname, ota=ota, network=network,  # v1.22  # v1.30
            )  # v1.22
        else:  # v1.22
            log.add_text_to_textwindow(tr("Build-Umgebung: Arduino Builder"))  # v1.22
            image, partitions = headless_esp32_ota.build_project(  # v1.22
                sketch, Find_ArduinoExe(), M02a.Get_Sketchbook_Path(),  # v1.22
                board, password, log.add_text_to_textwindow,  # v1.22
                hostname=hostname, ota=ota, network=network,  # v1.22  # v1.30
            )  # v1.22
        if ctrl.is_connection_open():  # v1.22
            ctrl.disconnect()  # v1.22
        if not host:  # v1.22
            log.add_text_to_textwindow(tr("Firmware wird per USB übertragen …"))  # v1.22
            headless_esp32_ota.flash_usb(port, image, partitions, log.add_text_to_textwindow, pio=pio)  # v1.22
            log.add_text_to_textwindow(tr("USB-Upload erfolgreich."), highlight="OK")  # v1.22
            # Last_Upload.update(ok=True, host='')  # v1.24  # v1.29 (entfallen)
            config_ok = not M42.Active() or M42.After_Full_Flash(port)  # v1.29
            Last_Upload.update(ok=config_ok, host='')  # v1.29
            return  # v1.22
        # log.add_text_to_textwindow(tr("Firmware wird per WLAN übertragen …"))  # v1.22  # v1.58 (entfallen)
        log.add_text_to_textwindow(tr("Firmware wird per WLAN übertragen …"), "\n")  # v1.58: eigene Zeile, nicht an die espota-Ausgabe angehaengt
        result, output = headless_esp32_ota.upload(host, upload_password, "LEDs_AutoProg.ino.bin", image, pio=pio)  # v1.22
        # log.add_text_to_textwindow(output)  # v1.22  # v1.58 (entfallen)
        log.add_text_to_textwindow(output, "\n")  # v1.58: mit Zeilenende, sonst erreicht die letzte Zeile (z. B. 'Error Uploading') die Logdatei nicht
        if result and headless_esp32_ota.NO_RESPONSE in output:  # v3.38  # v1.22
            # log.add_text_to_textwindow(tr(firewall_hint, port=headless_esp32_ota.HOST_PORT), highlight="Error")  # v1.22  # v1.58 (entfallen)
            log.add_text_to_textwindow(tr(firewall_hint, port=headless_esp32_ota.HOST_PORT), "\n", highlight="Error")  # v1.58
        log.add_text_to_textwindow(  # v1.22
            tr("OTA-Upload erfolgreich.") if result == 0 else tr("OTA-Upload fehlgeschlagen."),  # v1.22
            "\n",  # v1.58: Ergebniszeile mit Zeilenende, damit sie sofort in der Logdatei steht
            highlight="OK" if result == 0 else "Error",  # v1.22
        )  # v1.22
        # Last_Upload.update(ok=(result == 0), host=host if result == 0 else '')  # v1.24  # v1.29 (entfallen)
        config_ok = result == 0 and (not M42.Active() or M42.After_Full_Flash(host, host=host, password=password))  # v1.29
        Last_Upload.update(ok=config_ok, host=host if config_ok else '')  # v1.24  # v1.29
    except ValueError as error:  # v1.22
        log.add_text_to_textwindow(tr(str(error)), highlight="Error")  # v1.22
        if watch is not None and watch.broken:  # v1.54: Linkerfehler im ESP32-Paket von PlatformIO
            log.add_text_to_textwindow(Broken_ESP32_Framework_Hint(), highlight="Error")  # v1.54
    except (OSError, subprocess.TimeoutExpired):  # v1.22
        log.add_text_to_textwindow(tr("Build oder Upload konnte nicht abgeschlossen werden."), highlight="Error")  # v1.22


def Compile_and_Upload_LED_Prog_to_Arduino(CreateFilesOnly=False, LEDsInUse=None):
    #------------------------------------------------------------------
    fn_return_value = False
    Doit = Boolean()
    #------------------------------------------------------------------
    Doit = CreateFilesOnly
    if CreateFilesOnly == False:
        Doit = Upload_the_Right_Arduino_Prog_if_needed()
    if Doit:
        fn_return_value = Compile_and_Upload_Prog_to_Arduino(M02.InoName_LED, M25.COMPort_COL, M25.BUILDOP_COL, GetWorkbookPath() + '/' + M02.Ino_Dir_LED, CreateFilesOnly=CreateFilesOnly, LEDsInUse=LEDsInUse)
    return fn_return_value


def Create_Config_Header_File(Name):
    fp = Integer()
    #--------------------------------------------------------------------
    fp = FreeFile()
    fn_return_value=False
    try:
        
        # VB2PY (UntranslatedCode) On Error GoTo WriteError
        VBFiles.openFile(fp, Name, 'w') 
        VBFiles.writeText(fp, '// This file was generated by \'' + PG.ThisWorkbook.Name + '\'  ' + Time, '\n')
        VBFiles.writeText(fp, '', '\n')
        # VBFiles.writeText(fp, '// Eanble / disable the SPI mode according to the config sheet in Excel', '\n')  # v1.41 (entfallen)
        # if M28.Get_Bool_Config_Var('USE_SPI_Communication'):  # v1.41 (entfallen)
            # VBFiles.writeText(fp, '#define USE_SPI_SLAVE 1', '\n')  # v1.41 (entfallen)
        # else:  # v1.41 (entfallen)
            # VBFiles.writeText(fp, '#define USE_SPI_SLAVE 0', '\n')  # v1.41 (entfallen)
        VBFiles.writeText(fp, '// The SPI mode is no longer supported', '\n')  # v1.41
        VBFiles.writeText(fp, '#define USE_SPI_SLAVE 0', '\n')  # v1.41
        WriteGenButtonReleaseDefine(( fp ))
        # 09.04.23: GEN BUTTON RELEASE HANDLING
    
        VBFiles.closeFile(fp)
        # VB2PY (UntranslatedCode) On Error GoTo 0
        fn_return_value = True
        return fn_return_value
    except BaseException as e:
        logging.debug("Create_Config_Header_File - exception")
        logging.debug(e, exc_info=True) 
        P01.MsgBox(M09.Get_Language_Str('Fehler beim schreiben der Datei \'') + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der Arduino Header Datei'))
        fn_return_value = False
        return fn_return_value
    
def WriteGenButtonReleaseDefine(fp):
    GenOption = Integer()
    # 09.04.23: GEN BUTTON RELEASE HANDLING
    #--------------------------------------------------------------------
    GenOption = M28.Get_Num_Config_Var('GEN_BUTTON_RELEASE_COM')
    if GenOption < 2 or GenOption > 3:
        # legacy behavior, off or invalid value
        VBFiles.writeText(fp, '#define GEN_BUTTON_RELEASE_COM GEN_OFF', '\n')
    else:
        # VBFiles.writeText(fp, '#define GEN_BUTTON_RELEASE_COM ' + GenOption - 1, '\n')  # v1.16 (entfallen: Text plus Zahl ergab einen TypeError bei den Werten 2 und 3)
        VBFiles.writeText(fp, '#define GEN_BUTTON_RELEASE_COM ' + str(int(GenOption) - 1), '\n')  # v1.16

def Compile_and_Upload_Prog_to_Right_Arduino(SkipPortSelection=False):
    InoName = String()

    SrcDir = String()
    fn_return_value=False
    #--------------------------------------------------------------------
    M25.Make_sure_that_Col_Variables_match()
    if M25.Page_ID == 'LNet':
        # 18.05.23 Juergen - confirm private use
        if not F00.UserForm_ConfirmLicense.ShowForm():
            _fn_return_value = False
            return _fn_return_value
    _select74 = M25.Page_ID
    if (_select74 == 'DCC'):
        InoName = M02.InoName_DCC
    elif (_select74 == 'Selectrix'):
        InoName = M02.InoName__SX
    elif (_select74 == 'LNet'):
        InoName = M02.InoName__LNET
    elif (_select74 == 'CAN'):
        P01.MsgBox(M09.Get_Language_Str('Für die Steuerung per CAN Bus wird kein zweiter Arduino benötigt.' + vbCr + vbCr + 'Anstelle des rechen Arduinos muss ein CAN Modul (MCP2515) eingesteckt werden'), vbInformation, M09.Get_Language_Str('Kein Programm für rechten Arduino benötigt'))
        return fn_return_value
    else:
        P01.MsgBox('Interner Fehler: Undefined M25.Page_ID \'' + M25.Page_ID + '\' in Compile_and_Upload_Prog_to_Right_Arduino', vbCritical, 'Interner Fehler')
        Debug.Print('Compile_and_Upload_Prog_to_Right_Arduino: Interner Fehler: Undefined M25.Page_ID: ' + M25.Page_ID)
        M30.EndProg()
    SrcDir = GetWorkbookPath() + '/../examples/' + M30.FileName(InoName) + '/'
    if Dir(SrcDir + InoName) != '':
        Debug.Print('Programm aus lokalem Verzeichnis wird zum Upload verwendet: ' + SrcDir)
        P01.Application.StatusBar = 'Programm aus lokalem Verzeichnis wird zum Upload verwendet: ' + SrcDir
    else:
        SrcDir = M02a.Get_SrcDirExamp() + M30.FileName(InoName) + '/'
    if SkipPortSelection == False:
        pass
        # 09.12.23: Juergen
    #*HL if M07.ComPortPage().Cells(M02.SH_VARS_ROW, M25.COMPrtR_COL).Value > 0:
    if F00.port_is_available(M07.ComPortPage().Cells(M02.SH_VARS_ROW, M25.COMPrtR_COL).Value):
        #M07.ComPortPage().Cells(M02.SH_VARS_ROW, M25.COMPrtR_COL).Value = - P01.val(M07.ComPortPage().Cells(M02.SH_VARS_ROW, M25.COMPrtR_COL).Value)
        M07.Force_Port_Dialog(M25.COMPrtR_COL)  # v1.49
        # Force to show the new COM Port dialog
    if M28.Is_PlatformIO():                                                                # PlatformIO: die fertige .hex-Datei hochladen, die Quelldateien werden nicht uebersetzt  # v1.09
        HexFile = Right_Arduino_Hex(InoName)  # v1.09
        if HexFile == '':  # v1.09
            # P01.MsgBox(Replace(M09.Get_Language_Str('Die fertig übersetzte Datei #1# wurde nicht gefunden.'), '#1#', Replace(InoName, '.ino', '.hex')) + vbCr + vbCr + M09.Get_Language_Str('Mit PlatformIO werden die fertigen Programme (.hex) hochgeladen, die Quelldateien werden nicht übersetzt. Die Datei muss in einem dieser Ordner liegen:') + vbCr + vbCr + Join(Right_Arduino_Hex_Dirs(), vbCr), vbCritical, M09.Get_Language_Str('Datei nicht gefunden'))  # v1.11 (entfallen)
            Show_Hex_Missing(InoName)  # v1.11
            return fn_return_value  # v1.09
        if Compile_and_Upload_Prog_to_Arduino(InoName, M25.COMPrtR_COL, M25.BUILDOpRCOL, os.path.dirname(HexFile) + '/', HexFile=HexFile):  # v1.09
            P01.CellDict[M02.SH_VARS_ROW, M25.R_UPLOD_COL] = 'R OK'  # v1.09
            fn_return_value = True  # v1.09
        return fn_return_value  # v1.09
    if Create_Config_Header_File(SrcDir + Replace(InoName, '.ino', '.h')) == False:
        return fn_return_value
        # 14.05.20:
    if Compile_and_Upload_Prog_to_Arduino(InoName, M25.COMPrtR_COL, M25.BUILDOpRCOL, SrcDir):
        P01.CellDict[M02.SH_VARS_ROW, M25.R_UPLOD_COL] = 'R OK'
        fn_return_value = True
    return fn_return_value

def Ask_To_Upload_the_Right_Arduino_Prog(Focus_Button):
    Other_Prog = String()

    ComPortUnused = int()
    
    #--------------------------------------------------------------------------------------
    # If the cell COMPrtR_COL is "COM?" the user is asked if the program for the
    # right arduino is already uploaded.
    fn_return_value = False
    if not M30.Get_Current_Platform_Bool('NeedLedArduino'):
        fn_return_value = False
        return fn_return_value
    Other_Prog = Replace(Trim(Replace(M02.Prog_for_Right_Ardu, M25.Page_ID + ' ', '')), ' ', ', ')
    select_variable_ = F00.Select_COM_Port_UserForm.ShowDialog(M09.Get_Language_Str('Ist das Programm für den rechten Arduino installiert?'), M09.Get_Language_Str('Programm für ') + M25.Page_ID + ' Arduino', Replace(Replace(M09.Get_Language_Str('Wurde das Programm des rechten #DCC# Arduinos bereits ' + 'installiert?' + vbCr + vbCr + 'Das Programm muss nur beim ersten mal auf den Arduino hochgeladen werden. ' + 'Danach muss es nicht mehr verändert werden solange es keine neue Version der ' + 'MobaLedLib gibt (oder auf #SELECTRIX# umgestellt wird).' + vbCr + vbCr + 'Ja: Diese Frage wird nicht mehr gestellt.' + vbCr + 'Installieren: Das Programm wird installiert.'), '#DCC#', M25.Page_ID), '#SELECTRIX#', Other_Prog), 'DCC_Image', 'I Installieren; A Abbrechen; J Ja', Focus_Button, False, Replace(M09.Get_Language_Str('#DCC# Programm für aktuelle MobaLedLib Version installiert?'), '#DCC#', M25.Page_ID), ComPortUnused)
    if (select_variable_[0] == 1):
        fn_return_value = True
    elif (select_variable_[0] == 2):
        M30.EndProg()
    elif (select_variable_[0] == 3):
        fn_return_value = False
    return fn_return_value

def Display_Connect_to_Left_Arduino():
    #------------------------------------------------------------
    M25.Make_sure_that_Col_Variables_match()
    fn_return_value=False
    if 3 == F00.Select_COM_Port_UserForm.ShowDialog(M09.Get_Language_Str('Linken Arduino anschließen'), M09.Get_Language_Str('Linken (LED) Arduino anstecken'), M09.Get_Language_Str('Das Programm wurde erfolgreich auf den rechten Arduino geladen.' + vbCr + vbCr + 'Dieser Vorgang muss nur ein mal durchgeführt werden. In Zukunft ' + 'wird nur noch das Programm des linken (LED) Arduinos verändert.' + vbCr + vbCr + 'Das USB Kabel muss jetzt an den linken Arduino angeschlossen werden.' + vbCr + vbCr + 'Wenn das geschehen ist die "OK" Taste betätigen'), 'LED_Image', M09.Get_Language_Str('; A Abbrechen; O OK'), 'Default_Button', False, M09.Get_Language_Str('Umstecken zum Linken Arduino'), 0):
        fn_return_value = True
    return fn_return_value

def Upload_the_Right_Arduino_Prog_if_needed():
    #--------------------------------------------------------------------
    # Uploade the program to the right arduino if
    # it's not the CAN page
    # and not uploadeded before (R_OK)
    # and the the sheet uses the right arduino (DCC Adresses/ SX Channels entered)
    M25.Make_sure_that_Col_Variables_match()
    fn_return_value=False
    if M25.Page_ID != 'CAN' and P01.Cells(M02.SH_VARS_ROW, M25.R_UPLOD_COL) != 'R OK' and M06.Ext_AddrTxt_Used():
        if Ask_To_Upload_the_Right_Arduino_Prog('Default_Button'):
            if F00.port_is_available(P01.Cells(M02.SH_VARS_ROW, M25.COMPrtR_COL).Value): # > 0:
                M07.Force_Port_Dialog(M25.COMPrtR_COL)  # v1.49
                #*HL P01.Cells(M02.SH_VARS_ROW, M25.COMPrtR_COL).Value = - P01.val(P01.Cells(M02.SH_VARS_ROW, M25.COMPrtR_COL).Value)
                # Force to show the COM port dialog for the right Arduino
            if Compile_and_Upload_Prog_to_Right_Arduino() == False:
                return fn_return_value
            if Display_Connect_to_Left_Arduino() == False:
                return fn_return_value
            #if P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value > 0:
            #    P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value = - P01.val(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value)
            #    # Force to show the COM port dialog for the left Arduino
            if F00.port_is_available(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value):
                M07.Force_Port_Dialog(M25.COMPort_COL)  # v1.49
                # Force to show the COM port dialog for the left Arduino            
        else:
            P01.CellDict[M02.SH_VARS_ROW, M25.R_UPLOD_COL] = 'R OK'
    fn_return_value = True
    return fn_return_value

def Ask_to_Upload_and_Compile_and_Upload_Prog_to_Right_Arduino():
    #----------------------------------------------------------------------
    M25.Make_sure_that_Col_Variables_match()
    if Ask_To_Upload_the_Right_Arduino_Prog('Check_Button'):
        Compile_and_Upload_Prog_to_Right_Arduino()

def Create_InstalLib_Cmd_file(LibNames=""):
    ResultName = String()

    CommandStr = String()

    fp = Integer()

    Name = String()
    #--------------------------------------------------------------------------------
    # Arduino start Parameters see:
    #   https://github.com/arduino/Arduino/blob/master/build/shared/manpage.adoc
    # Extract:
    #  --install-library library name[:version]
    #       Fetches available libraries list and install the specified one. If version is omitted, the latest is installed.
    #       If a library with the same version is already installed, nothing is installed and program exits with exit code 1.
    #       If a library with a different version is already installed, it’s replaced. Multiple libraries can be specified, separated by a comma.
    # Ein mal habe ich beobachtet, dass die MobaLedLin in ein anderes Verzeichnis installiert wurde
    # Evtl. lag das daran, das der Library manager offen war
    # Das problem tritt nicht auf wenn nur die Arduino IDE offen
    ResultName = 'Start_Arduino_Result.txt'
    if Dir(ResultName) != '':
        Kill(ResultName)
    if LibNames == '':
        LibNames = M28.Get_String_Config_Var('AddLibNames')
    CommandStr = '"' + Find_ArduinoExe() + '" --install-library "' + LibNames + '"'
    fp = FreeFile()
    Name = PG.ThisWorkbook.Path + '/Start_Arduino.cmd'
    # VB2PY (UntranslatedCode) On Error GoTo WriteError
    VBFiles.openFile(fp, Name, 'w') 
    VBFiles.writeText(fp, '@ECHO OFF', '\n')
    VBFiles.writeText(fp, 'COLOR 5F', '\n')
    VBFiles.writeText(fp, 'REM This file was generated by \'' + PG.ThisWorkbook.Name + '\'  ' + Time, '\n')
    VBFiles.writeText(fp, 'ECHO --------------------------------------------------------------------------', '\n')
    VBFiles.writeText(fp, 'ECHO ' + M09.Get_Language_Str('Aktualisiere die Bibliotheken ') + LibNames + ' ...', '\n')
    VBFiles.writeText(fp, 'ECHO --------------------------------------------------------------------------', '\n')
    VBFiles.writeText(fp, 'ECHO/', '\n')
    VBFiles.writeText(fp, '', '\n')
    VBFiles.writeText(fp, CommandStr, '\n')
    VBFiles.writeText(fp, 'ECHO/', '\n')
    VBFiles.writeText(fp, '', '\n')
    #Print #fp, "Pause"
    VBFiles.writeText(fp, 'IF ERRORLEVEL 1 (', '\n')
    VBFiles.writeText(fp, '   COLOR 4F', '\n')
    VBFiles.writeText(fp, '   ECHO Start_Arduino_Result: %ERRORLEVEL% > "' + ResultName + '"', '\n')
    VBFiles.writeText(fp, '   ECHO   ********************************************', '\n')
    VBFiles.writeText(fp, '   ECHO     ' + M09.Get_Language_Str('Da ist was schief gegangen ;-(') + '             ERRORLEVEL %ERRORLEVEL%', '\n')
    VBFiles.writeText(fp, '   ECHO   ********************************************', '\n')
    VBFiles.writeText(fp, '   Pause', '\n')
    VBFiles.writeText(fp, '   )', '\n')
    VBFiles.closeFile(fp)
    # VB2PY (UntranslatedCode) On Error GoTo 0
    fn_return_value = Name
    return fn_return_value
    P01.MsgBox(M09.Get_Language_Str('Fehler beim schreiben der Datei \'') + Name + '\'', vbCritical, M09.Get_Language_Str('Fehler beim erzeugen der Arduino Start Datei'))
    return fn_return_value

def Install_Libraries(LibNames=[]):
    CommandStr = String()

    Res = False # ShellAndWaitResult()

    Start = Variant()

    SrcDir = String()

    ResFile = 'Start_Arduino_Result.txt'
    #---------------------------------------------------------
    CommandStr = Create_InstalLib_Cmd_file(LibNames)
    Start = Time
    Res = M40.ShellAndWait(CommandStr, 0, vbNormalFocus, M40.PromptUser)
    if (Res == M40.Success) or (Res == M40.Timeout):
        pass
    else:
        P01.MsgBox(M09.Get_Language_Str('Fehler ') + Res + M09.Get_Language_Str(' beim starten des Arduino Programms \'') + CommandStr + '\'', vbCritical, M09.Get_Language_Str('Fehler beim Starten des Arduino programms'))
    SrcDir = PG.ThisWorkbook.Path + '/'
    P01.ChDrive(SrcDir)
    ChDir(SrcDir)
    if Dir(ResFile) != '':
        P01.MsgBox(M09.Get_Language_Str('Es ist ein Fehler aufgetreten ;-(' + vbCr + vbCr + 'Wenn der Fehler immer wieder auftritt, dann kann ein Screenshot des ' + 'vorangegangenen Bildschirms und einer ausführlichen Beschreibung an ' + vbCr + '  https://forum.mobaledlib.de' + vbCr + 'geschickt werden.'), vbInformation, M09.Get_Language_Str('Fehler beim Installieren der Bibliotheken'))
        M30.EndProg()
    else:
        Debug.Print('Compile and upload duration: ' + P01.Format(Time - Start, 'hh:mm:ss'))
        M30.Show_Status_for_a_while(M09.Get_Language_Str('Bibliotheken erfolgreich installiert. (Dauer: ') + P01.Format(Time - Start, 'hh:mm:ss') + ')', '00:00:30')

def Check_Required_Libs():
    Debug.Print(Check_Required_Libs)
    return "" #*HL
    LibPath = '/Arduino/libraries/MobaLedLib/examples/00.Overview'

    LibDir = String()

    Name = Variant()

    LibNames = String()
    #-----------------------------------------------
    # Return a list of missing libraries
    #
    # ToDo: Check the required version of existing libraries
    LibDir = Replace(Environ('APPDATA'), 'AppData/Roaming', '') + 'Documents/Arduino/libraries\\'
    # VB2PY (UntranslatedCode) On Error GoTo LibDirMissing
    if Dir(LibDir, vbDirectory) == '':
        # VB2PY (UntranslatedCode) GoTo LibDirMissing
        # 06.10.19: Added: vbDirectory to detect also directories without files
        pass
    # VB2PY (UntranslatedCode) On Error GoTo 0
    LibNames = M28.Get_String_Config_Var('AddLibNames')
    for Name in Split(LibNames, ','):
        if Dir(LibDir + Name + '/', vbDirectory) == '':
            fn_return_value = Check_Required_Libs() + Name + ','
    fn_return_value = M30.DelLast(Check_Required_Libs())
    return fn_return_value
    P01.MsgBox(M09.Get_Language_Str('Fehler: Das Arduino Bibliotheksverzeichnis wurde nicht gefunden:') + vbCr + '  \'' + LibDir + '\'', vbCritical, M09.Get_Language_Str('Fehler Bibliotheksverzeichnis nicht vorhanden'))
    M30.EndProg()
    return fn_return_value

def Test_Check_Required_Libs():
    #UT-----------------------------------
    Debug.Print('Check_Required_Libs: ' + Check_Required_Libs())

def Check_Required_Libs_and_Install_missing():
    Debug.Print("Check_Required_Libs_and_Install_missing")
    MissingLibs = String()
    #---------------------------------------------------
    if M28.Get_Bool_Config_Var('Lib_Installed_other'):
        return
    MissingLibs = Check_Required_Libs()
    if MissingLibs == '':
        return
    select_variable_ = P01.MsgBox(M09.Get_Language_Str('Achtung: Die folgenden Bibliotheken wurden nicht im ' + 'Standardverzeichnis von Arduino gefunden:') + vbCr + '  ' + MissingLibs + vbCr + vbCr + M09.Get_Language_Str('Sollen die Bibliotheken jetzt installiert werden?' + vbCr + vbCr + 'Ja: Die Bibliotheken werden aus dem Internet installiert' + vbCr + vbCr + 'Nein: Es wird davon ausgegangen, dass die Bibliotheken in ' + vbCr + 'einem anderen Verzeichnis verfügbar sind (Für Experten):' + vbCr + 'Wenn beim kompilieren eine fehlende Datei gemeldet wird, dann liegt ' + 'das vermutlich an einer fehlenden oder veralteten Bibliothek. ' + 'In dem Fall muss das Programm neu gestartet werden und die Bibliotheken ' + 'installiert werden.'), vbYesNoCancel + vbQuestion, M09.Get_Language_Str('Fehlende Bibliotheken erkannt'))
    if (select_variable_ == vbYes):
        # one library exists in the same version. => Looks like an error.
        # This very is importand tor the MobaLedLib because otherwise the running Excel
        # sheed may be overwritten
        Install_Libraries(MissingLibs)
    elif (select_variable_ == vbNo):
        M28.Set_Bool_Config_Var('Lib_Installed_other', True)
    elif (select_variable_ == vbCancel):
        M30.EndProg()

# VB2PY (UntranslatedCode) Option Explicit

