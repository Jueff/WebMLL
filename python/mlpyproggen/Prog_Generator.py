# Datei-Version: 1.19 (2026-12-28) - Prog_Generator.py
# ----------------------------------------------------------------------------------------------
# Name:           Prog_Generator.py
# Path:           mlpyproggen/Prog_Generator.py
# Version:        1.19
# Last Update:    2026-12-28
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.19  2026-12-28  Lib_Macros_ext.csv ist in Lib_Macros.csv enthalten (Filename2 entfällt), Languages.csv enthält auch die Texte der Web-Oberfläche (SkipType: diese Zeilen kommen nicht in das Blatt). Zeilen mit '# v1.19'
#   1.18  2026-12-28  Die übrigen sieben Tabellen (DCC, Selectrix, CAN, LNet, Examples, Config, Named_Ranges) aus CSV, die Excel-Datei entfällt. Zeilen mit '# v1.18'
#   1.17  2026-12-28  Issues 400 bis 404: Languages, Lib_Macros, Par_Description, Platform_Parameters und Libraries aus CSV statt aus der Excel-Datei. Zeilen mit '# v1.17'
#   1.16  2026-12-27  Issue 332: IPUploadTimeout (WLAN-Pico) entfernt
#   1.15  2026-12-24  Tk-Seite Prog_GeneratorPage entfernt (Issue 241, Schritt B). Kompilieren und Hochladen stehen in headless/headless_upload.py, der Zugriff auf die Einstellungen in headless/headless_page.py; hier bleiben die gemeinsamen Variablen (ThisWorkbook, global_controller, dialog_parent), die Beschreibung der Arbeitsmappe und die Rueckrufe. Alte Fassung: Git, Stand 6.62
#   1.14  2026-12-14  execute_shell_cmd merkt die Ausgabe des letzten Befehls in last_output (Klartext). M08 wertet sie aus, um Fehler beim Kompilieren und beim Hochladen zu unterscheiden (das Log-Fenster hat seit web_log 1.16 keine Zeilenliste mehr). Zeilen mit '# v1.14'
#   1.00  2026-10-12  Stand der Umstellung (nicht erfasst)
#   1.01  2026-10-20  ESP32: Hinweis auf die Taste BOOT in der Meldung vor dem Hochladen (start_ARDUINO_program_cmd)
#   1.02  2026-10-21  execute_shell_cmd: Ausgabe vollstaendig lesen (der Rest nach dem Ende des Prozesses ging verloren, zum Beispiel der Traceback von esptool); Zeichen, die nicht UTF-8 sind, ersetzen statt die Zeile zu verlieren
#   1.03  2026-10-28  execute_shell_cmd: bei PlatformIO UnknownPackageError einmal wiederholen, danach Hinweis auf die Diagnose
#   1.04  2026-10-28  _drain_output gibt die letzten Zeilen an die Auswertung weiter: UnknownPackageError steht meist in den letzten Zeilen, die erst nach dem Ende des Prozesses gelesen werden
#   1.05  2026-10-28  Meldung mit Anleitung, wenn PlatformIO den Git-Client braucht (Pico) und er fehlt
#   1.06  2026-10-28  Hinweis nennt den Knopf Git installieren
#   1.07  2026-11-01  Hinweis bei fehlendem git nennt den Knopf Git installieren fuer alle Betriebssysteme und winget fuer Windows
#   1.08  2026-11-03  start_ARDUINO_program_cmd: Parameter title ersetzt die Ueberschrift 'Kompilieren und Hochladen gestartet' (fertige Dateien werden nicht kompiliert)
#   1.09  2026-11-15  Knopfleiste: Umschalttaste beim Klick merken (Simulator: Umschalt + Zum Arduino schicken)
#   1.13  2026-11-27  start_ARDUINO_program_cmd: der Parameter preface (1.12) entfaellt wieder, M08 leert das Fenster nach einem Rueckfall vom schnellen Upload gar nicht mehr. Zeilen mit '# v1.13'
#   1.12  2026-11-27  Setup uebertragen: der Text am Anfang des Log-Fensters ('Preparation of Program Started') ist uebersetzt (csv/Web_Languages.csv); start_ARDUINO_program_cmd: neuer Parameter preface (der Grund fuer das ganze Programm nach einem Rueckfall vom schnellen Upload wird auch angezeigt, wenn das Fenster geleert wird). Zeilen mit '# v1.12'
#   1.11  2026-11-27  Farben und Cursor im Log-Fenster: PlatformIO bekommt PLATFORMIO_FORCE_ANSI=true (_pio_env); die Ausgabe wird blockweise gelesen (read1, UTF-8) statt zeilenweise, damit Fortschrittsanzeigen sofort erscheinen. Zeilen mit '# v1.11'
#   1.10  2026-11-19  Vorgang abbrechen beendet den ganzen Prozessbaum (Shell und arduino-cli/avrdude/pio), der COM-Port wird sofort frei (Issue 15)
# ----------------------------------------------------------------------------------------------
# -*- coding: utf-8 -*-
#
#         Prog_Generator
#
# * Version: 4.03
# * Author: Harold Linke
# * Date: January 8, 2022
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
# 2021-01-07 v4.02 HL: - Else:, ByRef check done - first PoC release
# 2021-01-08 V4.03 HL: - added Workbook Save and Load

import logging

import proggen.DieseArbeitsmappe as AM
import proggen.F00_mainbuttons as F00
import proggen.M20_PageEvents_a_Functions as M20
import proggen.M37_Inst_Libraries as M37
import proggen.Tabelle2 as T02

def _T(text):
    """Translate text."""
    tr_text = text # M09.Get_Language_Str(text)
    return tr_text

global_controller = None
dialog_parent = None

logger=logging.getLogger(__name__)


def set_global_controller(controller):
    global global_controller
    global_controller=controller

def get_global_controller():
    return global_controller

def get_dialog_parent():
    return dialog_parent

start_sheet  = "DCC"
ThisWorkbook = None

def button_check_actual_versions_cmd():
    M37.Check_Actual_Versions()

def button_install_selected_cmd():
    M37.Install_Selected()

def button_delete_selected_cmd():
    M37.Delete_Selected()
            
# Beschreibung der Arbeitsmappe ProgGenerator, benutzt von headless/headless_proggen.py  # v1.15
def build_workbook_dict(default_font, default_smallfont, default_boldfont):
    globalprocs= {"button_check_actual_versions_cmd"       : button_check_actual_versions_cmd,
                  "button_install_selected_cmd"            : button_install_selected_cmd,
                  "button_delete_selected_cmd"             : button_delete_selected_cmd}
    
    datasheet_fieldnames = "A;Aktiv;Filter;Adresse oder Name;Typ;Start-\nwert;Beschreibung;Verteiler-\nNummer;Stecker\nNummer;Icon;Name;Beleuchtung, Sound, oder andere Effekte;Start LedNr;LEDs;InCnt;Loc InCh;LED\nSound\nKanal;CV_Adress;CV_Used;Comment"
    datasheet_formating = { "HideCells" : ("A1:C1", "E1"), #((0,1),(0,2),(0,3),(0,5),(0,7),(0,12),(0,13),(0,14),(0,15),(0,16)),
                            "ProtectedCells"  : (("1:2","M:R") ),
                            "ColumnWidth"     : (10,68,68,132,132,68,240,136,136,68,240,240,68,68,68, 68), #(5,17,17,34,17,17,60,34,34,17,60,60,17,17,17,17,17),
                            "ColumnAlignment" : {"c": ("B")
                                                 },                                 
                            "left_click_callertype": "cell",
                            "FontColor"       : {#"1": {
                                                 #       "font"     : ("Wingdings",10),
                                                 #       "fg"       : "#000000",
                                                 #       "bg"       : "#FFFFFF",
                                                 #       "Cells"    : ("B", ),
                                                 #       },                                
                                                 "2": {
                                                        "font"     : default_smallfont,
                                                        "fg"       : "#FFFF00",
                                                        "bg"       : "#0000FF",
                                                        "Cells"    : ("1", ), 
                                                        },
                                                 "3": {
                                                        "font"     : default_font,
                                                        "fg"       : "#FFFF00",
                                                        "bg"       : "#0000FF",
                                                        "Cells"    : ("2", ),
                                                        },                                                      
                      
                                                "default": {
                                                       "font"     : default_font,
                                                       "fg"       : "#000000",
                                                       "bg"       : "#FFFFFF",
                                                       }
                                    }
                        }
    
    sheetdict_sheetevents = {"Activate": T02.Worksheet_Activate,
                             "Calculate": T02.Worksheet_Calculate,
                             "Change": T02.Worksheet_Change,
                             "BeforeDoubleClick": None,
                             "SelectionChange": T02.Worksheet_SelectionChange,
                             "Redraw" : F00.worksheet_redraw,
                             "ConditionalFormating": T02.Worksheet_ConditionalFormating,
                            }
    
    workbook_events = {"Open": AM.Workbook_Open,
                       "NewSheet": None,
                       "BeforeSave": None,
                       "BeforeClose": AM.Workbook_BeforeClose,
                       "SheetBeforeDoubleClick": AM.Workbook_SheetBeforeDoubleClick,
                    }

    sheetdict_PROGGEN={"DCC":
                {"Name":"DCC",
                 # "Filename"  : "csv/Prog_Generator_MobaLedLib.xlsm",  # v1.18 (entfallen)
                 "Filename"  : "csv/DCC.csv",  # v1.18
                 "Fieldnames": datasheet_fieldnames,
                 "Formating" : datasheet_formating,
                 "SheetType" : "Datasheet", 
                 "Events" : sheetdict_sheetevents,
                 },
               "Selectrix":
                {"Name":"Selectrix",
                 # "Filenamex"  : "csv/Selectrix.csv",  # v1.18 (entfallen)
                 "Filename"  : "csv/Selectrix.csv",  # v1.18
                 "Fieldnames": "A;Aktiv;Filter;Channel oder\nName[1..99];Bitposition\n[1..8];Typ;Start-\nwert;Beschreibung;Verteiler-\nNummer;Stecker\nNummer;Icon;Name;Beleuchtung, Sound, oder andere Effekte;Start LedNr;LEDs;InCnt;Loc InCh;LED\nSound\nKanal;Comment",
                 "Formating" : datasheet_formating,
                 "SheetType" : "Datasheet",
                 "Events" : sheetdict_sheetevents,
                 },
               "CAN":
                {"Name":"CAN",
                 # "Filenamex"  : "csv/CAN.csv",  # v1.18 (entfallen)
                 "Filename"  : "csv/CAN.csv",  # v1.18
                 "Fieldnames": datasheet_fieldnames,
                 "Formating" : datasheet_formating,
                 "SheetType" : "Datasheet",
                 "Events" : sheetdict_sheetevents,
                 },
               "LNet":
                {"Name":"LNet",
                 # "Filenamex"  : "csv/LNet.csv",  # v1.18 (entfallen)
                 "Filename"  : "csv/LNet.csv",  # v1.18
                 "Fieldnames": datasheet_fieldnames,
                 "Formating" : datasheet_formating,
                 "SheetType" : "Datasheet",
                 "Events" : sheetdict_sheetevents,
                 },                   
               "Examples":
                {"Name":"Examples",
                 # "Filenamex"  : "csv/Examples.csv",  # v1.18 (entfallen)
                 "Filename"  : "csv/Examples.csv",  # v1.18
                 "Fieldnames": datasheet_fieldnames,
                 "Formating" : datasheet_formating,
                 "SheetType" : "Datasheet",
                 "Events" : sheetdict_sheetevents,
                 },
               "Config":
                {"Name":"Config",
                 # "Filenamex":"csv/Config.csv",  # v1.18 (entfallen)
                 "Filename"  : "csv/Config.csv",  # v1.18
                 "Fieldnames": "A;B;C;D",
                 "SheetType" : "Config",
                 "Formating" : { "HideCells"       : ((None,3),),
                                "ProtectedCells"  : ( (None,1),(None,3)),
                                "FontColor"       : { "1": {
                                                            "font"     : default_font ,
                                                            "fg"       : "#0000FF",
                                                            "bg"       : "#FFFFFF",
                                                            "Cells"    : ((0,None),),
                                                            },
                                                    "default": {
                                                           "font"     : default_font ,
                                                           "fg"       : "#000000",
                                                           "bg"       : "#FFFFFF"
                                                           }
                                                    }
                                }
                },
               "Languages":
                {"Name":"Languages",
                 # "Filenamex":"csv/Languages.csv",  # v1.17 (entfallen)
                 "Filename":"csv/Languages.csv",  # v1.17
                 "SkipType":"Web",  # v1.19: Zeilen der Web-Oberfläche (web_i18n) gehören nicht in das Blatt
                 "Fieldnames": "A;B;C;D;E;F;G;H;I"
                },
               "Lib_Macros":
                {"Name":"Lib_Macros",
                 "Filename":"csv/Lib_Macros.csv",  # v1.17
                 # "Filename2":"csv/Lib_Macros_ext.csv",  # v1.19 (entfallen)
                 "Fieldnames": "A;B;C;D;E;F;G;H;I;J;K;L;M;N;O;P;Q;R;S;T;U;V;W;X;Y;Z;AA;AB;AC;AD;AE;AF;AG;AH;AI;AJ;AK;AL;AM;AN;AO;AP;AQ;AR;AS"
                },
               "Libraries":
                {"Name":"Libraries",
                 "SheetType" : "Libraries",
                 # "Filenamex":"csv/Libraries.csv",  # v1.17 (entfallen)
                 "Filename":"csv/Libraries.csv",  # v1.17
                 "Fieldnames": "A;B;C;D;E;F;G;H;I;J",
                 "Formating" : {"ProtectedCells"  : #((0,"*"),(1,"*"),(2,"*"),(3,"*"),(4,"*"),(5,"*"),(6,"*"),(7,"*")),
                                                    ["1:8"], 
                                "FontColor"       : { "1": {
                                                            "font"     : default_font ,
                                                            "fg"       : "#FFFF00",
                                                            "bg"       : "#0000FF",
                                                            "Cells"    : ((6,None), ),
                                                            },
                                                    "default": {
                                                           "font"     : default_font ,
                                                           "fg"       : "#000000",
                                                           "bg"       : "#FFFFFF",
                                                           }
                                                    },
                                "left_click_callertype": "cell"
                                },
                 "Controls" :  { "Default":{ "Components" : [{"Name":"Default",
                                                              "Accelerator":"",
                                                              "BackColor":"#00000F",
                                                              "BorderColor":"#000006",
                                                              "BorderStyle":"fmBorderStyleNone",
                                                              "IconName":"",
                                                              "Caption":"",
                                                              "Command": None ,
                                                              "ControlTipText":"",
                                                              "ForeColor":"#000012",
                                                              "Height":12,
                                                              "Left":0,
                                                              "Top":0,
                                                              "Type":"",
                                                              "Visible":True,
                                                              "Width":12,
                                                              "AlternativeText":"",
                                                              "Font" : default_font,
                                                              "CharFormat":{("1.0","1.end"): default_boldfont}}
                                                             ]},
                                "Form1": {  "Name"          : "Check_Actual_Versions",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : 24,
                                            "Left"          : None,
                                            "Col"           : 2,
                                            "Top"           : None,
                                            "Row"           : 2, 
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : 74,
                                            "Components"    : [{"Name":"Check_Actual_Versions","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"",
                                                                "Caption":"Check actual versions",
                                                                "Command": "button_check_actual_versions_cmd" ,"ControlTipText":"","ForeColor":"#000012","Height":20,"Left":2,"Top":2,"Type":"CommandButton","Visible":True,"Width":70},
                                                              ]},
                                "Form2": {  "Name"          : "Install_Selected",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : 24,
                                            "Left"          : None,
                                            "Col"           : 2,
                                            "Top"           : None,
                                            "Row"           : 4,
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : 74,
                                            "Components"    : [{"Name":"Install_Selected","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"",
                                                                "Caption":"Install selected",
                                                                "Command": "button_install_selected_cmd" ,"ControlTipText":"","ForeColor":"#000012","Height":20,"Left":2,"Top":2,"Type":"CommandButton","Visible":True,"Width":70},
                                                              ]},
                                "Form3": {  "Name"          : "Delete_Selected",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : 24,
                                            "Left"          : None,
                                            "Col"           : 2,
                                            "Top"           : None,
                                            "Row"           : 6,
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : 74,
                                            "Components"    : [{"Name":"Delete_Selected","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"",
                                                                "Caption":"Delete selected",
                                                                "Command": "button_delete_selected_cmd" ,"ControlTipText":"","ForeColor":"#000012","Height":20,"Left":2,"Top":2,"Type":"CommandButton","Visible":True,"Width":70},
                                                              ]},
                            },                     
                },
               "Par_Description":
                {"Name":"Par_Description",
                 # "Filenamex":"csv/Par_Description.csv",  # v1.17 (entfallen)
                 "Filename":"csv/Par_Description.csv",  # v1.17
                  # "Fieldnames": "A;B;C;D;E;F;G;H;I;J;K"  # v1.17 (entfallen)
                  "Fieldnames": "A;B;C;D;E;F;G;H;I;J;K;L;M;N;O;P;Q;R;S;T;U;V;W;X"  # v1.17
                },
               "Platform_Parameters":
                {"Name":"Platform_Parameters",
                 # "Filenamex":"csv/Platform_Parameters.csv",  # v1.17 (entfallen)
                 "Filename":"csv/Platform_Parameters.csv",  # v1.17
                 # "Fieldnames": "A;B;C;D;E"  # v1.17 (entfallen)
                 "Fieldnames": "A;B;C;D;E;F;G;H;I;J;K;L;M;N;O;P;Q;R;S;T;U"  # v1.17
                },
               "Named_Ranges":
                {"Name":"Named_Ranges",
                 # "Filenamex":"csv/Named_Ranges.csv",  # v1.18 (entfallen)
                 "Filename"  : "csv/Named_Ranges.csv",  # v1.18
                 "Fieldnames": "A;B;C;D"
                }
            }
    
    workbook_dict = {"Name": "ProgGenerator",
                     "Events": workbook_events,
                     "SheetDict" : sheetdict_PROGGEN,
                     "JumpTable" : globalprocs
                     }
    return workbook_dict


def wschangedcallback(changedcell):
    #print ("wschangedcallback ",changedcell.Row,":",changedcell.Column)
    M20.Global_Worksheet_Change(changedcell)
    
def wsselectedcallback(changedcell):
    #print ("wsselectedcallback ",changedcell.Row,":",changedcell.Column)
    M20.Global_Worksheet_SelectionChange(changedcell)
    
def wscalculationcallback(worksheet,cell=None):
   pass
    


