# Datei-Version: 1.02 (2026-12-24) - Pattern_Generator.py
# -*- coding: utf-8 -*-
# ----------------------------------------------------------------------------------------------
# Name:           Pattern_Generator.py
# Path:           mlpyproggen/Pattern_Generator.py
# Version:        1.02
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-24  Tk-Seite Pattern_GeneratorPage entfernt (Issue 241, Schritt B); hier bleiben die gemeinsamen Variablen, die Befehle der Knoepfe, die Beschreibung der Arbeitsmappe und die Rueckrufe. Alte Fassung: Git, Stand 6.62
#   1.00  2026-10-17  Arbeitsmappe aus __init__ in build_workbook_dict() herausgeloest (gemeinsame Quelle fuer headless/headless_pattgen.py); davor Version 4.03 des Originals, nicht erfasst
#   1.01  2026-11-08  Calc_Worksheet wird erst in wscalculationcallback importiert (nicht beim Laden des Moduls): Der Ringimport ExcelAPI.XLA_Application -> P01_Worksheetcalc -> pattgen ... -> Pattern_Generator -> P01_Worksheetcalc hing von der Ladereihenfolge ab und brach mit 'cannot import name Calc_Worksheet from partially initialized module' ab, wenn XLF_FormGenerator vorher nicht geladen werden konnte
# ----------------------------------------------------------------------------------------------
#
#         Pattern_Generator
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

import pattgen.M02_Main as M02
import pattgen.M08_Load_Sheet_Data as M08
import pattgen.M16_Add_Del_Columns as M16
import pattgen.M20_Morsecode as M20
import pattgen.M80_Multiplexer_INI_Handling as M80
import pattgen.DieseArbeitsmappe as AM
import pattgen.Tabelle9 as T09
import pattgen.Tabelle9 as PAT09
import ExcelAPI.XLA_Application as X02

logger=logging.getLogger(__name__)

global_controller = None
dialog_parent = None

def set_global_controller(controller):
    global global_controller
    global_controller=controller
    X02.global_controller = controller

def get_global_controller():
    return global_controller

def get_dialog_parent():
    return dialog_parent

def Del_Col_Button_Click():
    M16.Del_Columns_from_Pattern()
    X02.ActiveSheet.Redraw_table()

def Add_Col_Button_Click():
    M16.Add_Columns_to_Pattern()
    X02.ActiveSheet.Redraw_table()
    
def button_testen_cmd():
    X02.Application.Caller="Test_Leds_M99O01"
    M80.Button_Pressed()
    
def button_aktualisieren_cmd():
    X02.Application.Caller="Update"
    X02.ActiveSheet.EventWSchanged(X02.Cells(5,5))
    #M03.Update_Grafik()
    
def button_newsheet_cmd():
    M08.New_Sheet()
    
def button_Neuberechnen_cmd():
    X02.ActiveSheet.EventWSchanged(X02.ActiveCell())
    #Global_Worksheet_Change(P01.ActiveCell())

start_sheet = "Main"

# Beschreibung der Arbeitsmappe PatternWorkbook, benutzt von headless/headless_pattgen.py. workbook_open: Rueckruf fuer das Ereignis Workbook_Open.
def build_workbook_dict(default_font, default_smallfont, default_boldfont, workbook_open=None):
    globalprocs= {"Make_Morsecode_Init"                    : M20.Make_Morsecode_Init,
                  "Make_Morsecode"                         : M20.Make_Morsecode,
                  "Add_Col_Button_Click"                   : Add_Col_Button_Click,
                  "Del_Col_Button_Click"                   : Del_Col_Button_Click,
                  "M02.Main_Menu"                          : M02.Main_Menu,
                  "PAT09.Import_from_ProgGen_Button_Click" : PAT09.Import_from_ProgGen_Button_Click,
                  "PAT09.Prog_Generator_Button_Click"      : PAT09.Prog_Generator_Button_Click,
                  "PAT09.Send2Module_Button_Click"      : PAT09.Send2Module_Button_Click,
                  "PAT09.InsertPicture_Button_Click"       : PAT09.InsertPicture_Button_Click,
                  "button_testen_cmd"                      : button_testen_cmd,
                  "button_aktualisieren_cmd"               : button_aktualisieren_cmd,
                  "button_newsheet_cmd"                    : button_newsheet_cmd}
        
        
    sheetdict_sheetevents = {"Activate": T09.Worksheet_Activate,
                             "Calculate": None,
                             "Change": T09.Worksheet_Change,
                             "Deactivate": T09.Worksheet_Deactivate,
                             "DoubleClick": AM.Workbook_SheetBeforeDoubleClick,
                             "SelectionChange": T09.Worksheet_SelectionChange,
                             "Redraw" : M02.worksheet_redraw,
                             "ReturnKey" : M02.Global_On_Enter_Proc,
                            }
        
    workbook_events = {"Open": workbook_open,
                       "NewSheet": None,
                       "BeforeSave": None,
                       "BeforeClose": AM.Workbook_BeforeClose,
                       "SheetBeforeDoubleClick": AM.Workbook_SheetBeforeDoubleClick,
                    }
                   
    sheetdict_PatternGEN={"Main":
                {"Name":"Main",
                 "Filename"  : "csv/PA_Main.csv",
                 "Fieldnames": "A;B;C;D;E;F;G;H;I;J;K;L;M;N;O;P;Q;R;S;T;U;V;W;X;Y;Z;AA;AB;AC;AD;AE;AF;AG;AH;AI;AJ;AK;AL;AM;AN;AO;AP;AQ;AR;AS;AT;AU;AV;AW;AX,AY;AZ;BA;BB;BC;BD;BE;BF;BG;BH;BI;BJ;BK;BL;BM;BN;BO;BP;BQ;BR;BS;BT;BU;BV;BW;BX,BY;BZ",
                 "Formating" : {"HideCells"       : (("A1"), ),
                                "HideRows"        : [12,15,16,17,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,46],
                                #"HideRows"        : [],
                                "ProtectedCells"  : (("A:D"), ),
                                "GridList"        : {"1": ((28,4),(28,63)),
                                                     "2": ((49,4),(51,63)),
                                                     "3": ((2, 5), (15, 5)), 
                                                     "4": ((47, 4), (47, 63)),
                                                     },
                                "GridFormat"      : {"fg": "#808080",
                                                     "show_horizontal_grid": False,
                                                     "show_vertical_grid": False,
                                                     },                                    
                                "ColumnWidth"     : (40,136,8,64,176,56,56,56,56,56,56,56,56,56),  #(5,17,1,8,22,7),
                                "ColumnAlignment" : {"ex": ("D"), 
                                                     "wx": ("E", "F")
                                                     }, 
                                "RowHeight"       : 20,
                                "FontColor"       : { "1": {
                                                            "font"     : default_font,
                                                            "fg"       : "#000000",
                                                            "bg"       : "#FFFF00",
                                                            "Cells"    : ("E2:E15", "E22",) #"F28:BQ28", "D50:BQ60")
                                                            },
                                                    "default": {
                                                           "font"     : default_font,
                                                           "fg"       : "#000000",
                                                           "bg"       : "#FFFFFF"
                                                           }
                                                    }
                                },
                 "SheetType" : "Datasheet",
                 "SaveShapes": True,
                 "RefreshShapesafterLoad": True,
                 "Events" : sheetdict_sheetevents,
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
                                 "Form1": { "Name"           : "RGB_LED_CheckBox",
                                            "AlternativeText":"Add_Del_Button",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : 14,
                                            "Left"          : None,
                                            "Col"           : 5,
                                            "Top"           : None,
                                            "Row"           : 48,
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : 140,
                                            "Components"    : [{"Name":"Add_Col","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone",
                                                                "Caption":"+",
                                                                "Command": "Add_Col_Button_Click" ,"ControlTipText":"","ForeColor":"#000012","Height":12,"Left":0,"Top":1,"Type":"CommandButton","Visible":True,"Width":12,"AlternativeText":"Add_Del_Button"},
                                                               {"Name":"Del_Button","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone",
                                                                "Caption":"-",
                                                                "Command": "Del_Col_Button_Click","ControlTipText":"","ForeColor":"#000012","Height":12,"Left":14,"Top":1,"Type":"CommandButton","Visible":True,"Width":12,"AlternativeText":"Add_Del_Button"},
                                                               {"Name":"RGB_LED_CheckBox","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","Persistent":True,
                                                                "Caption":"RGB LED",
                                                                "ControlTipText":"","ForeColor":"#000012","Height":12,"Left":28,"Top":1,"Type":"CheckBox","Visible":True,"Width":100,"AlternativeText":"Add_Del_Button"},
                                                             ]},
                                "Form2": {  "Name"          : "Options_Button",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : "50",
                                            "Left"          : None,
                                            "Col"           : 1,
                                            "Top"           : None,
                                            "Row"           : 1,
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : "50",
                                            "Components"    : [{"Name":"Options","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"Btn_PA_Options.png",
                                                                "Caption":"Options",
                                                                "Command": "M02.Main_Menu" ,"ControlTipText":"Optionen","ForeColor":"#000012","Height":"50","Left":0,"Top":0,"Type":"CommandButton","Visible":True,"Width":"50"},
                                                              ]},
                                "Form3": {  "Name"          : "Import",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : "50",
                                             "Left"          : None,
                                            "Col"           : 2,
                                            "Top"           : None,
                                            "Row"           : 23,                                        
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : "50",
                                            "Components"    : [{"Name":"Import_from_ProgGen_Button","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"Btn_PA_Import_from_Prog_Gen.png",
                                                                "Caption":"Import from ProgGen",
                                                                "Command": "PAT09.Import_from_ProgGen_Button_Click" ,"ControlTipText":"Import von ProgGen","ForeColor":"#000012","Height":"50","Left":0,"Top":0,"Type":"CommandButton","Visible":True,"Width":"50"},
                                                              ]},
                                "Form4": {  "Name"          : "Export",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : "50",
                                            "Left"          : None,
                                            "Col"           : 2,
                                            "Top"           : None,
                                            "Row"           : 49,
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : "50",
                                            "Components"    : [{"Name":"Prog_Generator_Button","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"Btn_PA_Prog_Gen.png",
                                                                "Caption":"Export zu ProgGen",
                                                                "Command": "PAT09.Prog_Generator_Button_Click" ,"ControlTipText":"Export zu ProgGen","ForeColor":"#000012","Height":"50","Left":0,"Top":0,"Type":"CommandButton","Visible":True,"Width":"50"},
                                                              ]},
                                "Form11": {  "Name"          : "Send2Attiny",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : "50",
                                            "Left"          : None,
                                            "Col"           : 2,
                                            "Top"           : None,
                                            "Row"           : 52,
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : "50",
                                            "Components"    : [{"Name":"Send2Module_Button","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"Btn_PA_Send2Module.png",
                                                                "Caption":"Zum Modul schicken",
                                                                "Command": "PAT09.Send2Module_Button_Click" ,"ControlTipText":"zum Attiny schicken","ForeColor":"#000012","Height":"50","Left":0,"Top":0,"Type":"CommandButton","Visible":True,"Width":"50"},
                                                              ]},                                    
                                "Form5": {  "Name"          : "Insert",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : "50",
                                            "Left"          : None,
                                            "Col"           : 2,
                                            "Top"           : None,
                                            "Row"           : 56,                                        
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : "50",
                                            "Components"    : [{"Name":"InsertPicture_Button","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"Btn_PA_insert_image.png",
                                                                "Caption":"Bild einfügen",
                                                                "Command": "PAT09.InsertPicture_Button_Click" ,"ControlTipText":"Bild einfügen","ForeColor":"#000012","Height":"50","Left":0,"Top":0,"Type":"CommandButton","Visible":True,"Width":"50"},
                                                              ]},
                                "Form6": {  "Name"          : "Test_Leds_M99O01",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : 24,
                                            "Left"          : None,
                                            "Col"           : 9,
                                            "Top"           : None,
                                            "Row"           : 14,                                        
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : 74,
                                            "Components"    : [{"Name":"Test_Leds_M99O01","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"",
                                                                "Caption":"Test Pattern",
                                                                "Command": "button_testen_cmd" ,"ControlTipText":"Pattern Testen","ForeColor":"#000012","Height":20,"Left":2,"Top":2,"Type":"CommandButton","Visible":True,"Width":70},
                                                              ]},
                                "Form7": {  "Name"          : "ReCalc",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : 24,
                                            "Left"          : None,
                                            "Col"           : 6,
                                            "Top"           : None,
                                            "Row"           : 14,                                        
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : 74,
                                            "Components"    : [{"Name":"ReCalc","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"",
                                                                "Caption":"Aktualisieren",
                                                                "Command": "button_aktualisieren_cmd" ,"ControlTipText":"Grafik aktualisieren und Neuberechnen","ForeColor":"#000012","Height":20,"Left":2,"Top":2,"Type":"CommandButton","Visible":True,"Width":70},
                                                              ]},
                                "Form8": {  "Name"          : "New_Sheet",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : 24,
                                            "Left"          : None,
                                            "Col"           : 6,
                                            "Top"           : None,
                                            "Row"           : 1,                                        
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : 74,
                                            "Components"    : [{"Name":"New_Sheet","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"",
                                                                "Caption":"Neues Blatt",
                                                                "Command": "button_newsheet_cmd" ,"ControlTipText":"Ein neues Blatt hinzufügen","ForeColor":"#000012","Height":20,"Left":2,"Top":2,"Type":"CommandButton","Visible":True,"Width":70},
                                                              ]},
                                "Form9": {  "Name"          : "TextBox1",
                                            "BackColor"     : "#FFFFFF",
                                            "BorderColor"   : "#000012",
                                            "Caption"       : "",
                                            "Height"        : 148,
                                            "Left"          : None,
                                            "Col"           : 12,
                                            "Top"           : None,
                                            "Row"           : 1,
                                            "Type"          : "FormWindow",
                                            "Visible"       : True,
                                            "Width"         : 600,
                                            "Components"    : [{"Name":"Text_Box1","BackColor":"#00000F",
                                                                "Caption": "Mit diesem Blatt kann die Konfiguration eines LED Musters erstellt werden.\nDie Gelb hinterlegten Felder und die Tabellen können verändert werden.\nDie Spalten der Tabelle beschreiben einen Abschnitt des Musters welches für eine bestimmte Zeit angezeigt wird. Die Dauer wird in der ersten Tabelle eingetragen."+
                                                                           "Die Zeiten können in Minuten ('Min') oder Sekunden ('Sec'= angegeben werden. Wird keine Einheit angegeben dann ist die Zeitangabe in Millisekunden ('ms').\n"+
                                                                           "Achtung zwischen Zahl und Einheit muss ein Leerzeichen stehen und die Groß- und Kleinschreibung muss exakt stimmen. Wenn Spalten die gleiche Anzeigedauer haben, dann sollte die Zeit nur in den ersten Spalten angegeben werden zur Minimierung des Speicherverbrauchs. Die Folgenden Zeilen können als Formel Angegeben werden damit man sieht wie lange der Abschnitt dauert. Im Beispiel unten ist das bei den Spalten 4 bis 8 gemacht.\n"+
                                                                           "In der zweiten Tabelle wird mit einem x markiert welche LED in dem Abschnitt leuchten soll. Wenn mehrere Helligkeiststufen benutzt werden, dann wird die Helligkeit als Zahl eingetragen. Die Anzahl der Abschnitte wird automatisch anhand der eingetragenen Markierungen bestimmt. Wenn am Ende leere Abschnitte verwendet werden sollen, dann muss in die letzte Spalte ein Punkt eingefügt werden.",
                                                                "ForeColor":"#000012","Height":148,"Left":0,"Top":0,"Type":"TextBox","Visible":True,"Width":600}, # ,"CharFormat":{("1.0","1.end"): default_boldfont}},
                                                              ]},                                           
                            }
                 },
                 "PG-Temp": {
                    "Name":"PG-Temp",
                                         "Filename"  : "csv/PA_Main.csv",
                                         "Fieldnames": "A;B;C;D;E;F;G;H;I;J;K;L;M;N;O;P;Q;R;S;T;U;V;W;X;Y;Z;AA;AB;AC;AD;AE;AF;AG;AH;AI;AJ;AK;AL;AM;AN;AO;AP;AQ;AR;AS;AT;AU;AV;AW;AX,AY;AZ;BA;BB;BC;BD;BE;BF;BG;BH;BI;BJ;BK;BL;BM;BN;BO;BP;BQ;BR;BS;BT;BU;BV;BW;BX,BY;BZ",
                                         "Events" : sheetdict_sheetevents,
                                         "Formating" : {"HideCells"       : (("A1"), ),
                                                        "HideRows"        : [12,15,16,17,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,46],
                                                        #"HideRows"        : [],
                                                        "ProtectedCells"  : (("A:D"), ),
                                                        "GridList"        : {"1": ((28,4),(28,63)),
                                                                             "2": ((49,4),(51,63)),
                                                                             "3": ((2, 5), (15, 5)),
                                                                             },
                                                        "GridFormat"      : {"fg": "#808080",
                                                                             "show_horizontal_grid": False,
                                                                             "show_vertical_grid": False,
                                                                             },                                                             
                                                        "ColumnWidth"     : (40,136,8,64,176,56,56,56,56,56,56,56,56,56),  #(5,17,1,8,22,7),
                                                        "ColumnAlignment" : {"ex": ("D"), 
                                                                             "wx": ("E", "F")
                                                                             }, 
                                                        "RowHeight"       : 20,
                                                        "FontColor"       : { "1": {
                                                                                    "font"     : default_font,
                                                                                    "fg"       : "#000000",
                                                                                    "bg"       : "#FFFF00",
                                                                                    "Cells"    : ("E2:E15", "E22")
                                                                                    },
                                                                            "default": {
                                                                                   "font"     : default_font,
                                                                                   "fg"       : "#000000",
                                                                                   "bg"       : "#FFFFFF"
                                                                                   }
                                                                            }
                                                        },
                                         "SheetType" : "Datasheet",
                                         "SaveShapes": False,
                                         "RefreshShapesafterLoad": True,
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
                                                         "Form1": { "Name"           : "RGB_LED_CheckBox",
                                                                    "AlternativeText":"Add_Del_Button",
                                                                    "BackColor"     : "#FFFFFF",
                                                                    "BorderColor"   : "#000012",
                                                                    "Caption"       : "",
                                                                    "Height"        : 12,
                                                                    "Left"          : None,
                                                                    "Col"           : 5,
                                                                    "Top"           : None,
                                                                    "Row"           : 48,
                                                                    "Type"          : "FormWindow",
                                                                    "Visible"       : True,
                                                                    "Width"         : 100,
                                                                    "Components"    : [{"Name":"Add_Col","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone",
                                                                                        "Caption":"+",
                                                                                        "Command": "Add_Col_Button_Click" ,"ControlTipText":"","ForeColor":"#000012","Height":12,"Left":0,"Top":1,"Type":"CommandButton","Visible":True,"Width":12,"AlternativeText":"Add_Del_Button"},
                                                                                       {"Name":"Del_Button","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone",
                                                                                        "Caption":"-",
                                                                                        "Command": "Del_Col_Button_Click","ControlTipText":"","ForeColor":"#000012","Height":12,"Left":14,"Top":1,"Type":"CommandButton","Visible":True,"Width":12,"AlternativeText":"Add_Del_Button"},
                                                                                       {"Name":"RGB_LED_CheckBox","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","Persistent":True,
                                                                                        "Caption":"RGB LED",
                                                                                        "ControlTipText":"","ForeColor":"#000012","Height":12,"Left":28,"Top":1,"Type":"CheckBox","Visible":True,"Width":60,"AlternativeText":"Add_Del_Button"},
                                                                                     ]},
                                                        "Form4": {  "Name"          : "Export",
                                                                    "BackColor"     : "#FFFFFF",
                                                                    "BorderColor"   : "#000012",
                                                                    "Caption"       : "",
                                                                    "Height"        : "50",
                                                                    "Left"          : None,
                                                                    "Col"           : 2,
                                                                    "Top"           : None,
                                                                    "Row"           : 49,
                                                                    "Type"          : "FormWindow",
                                                                    "Visible"       : True,
                                                                    "Width"         : "50",
                                                                    "Components"    : [{"Name":"Export","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"Btn_PA_Prog_Gen.png",
                                                                                        "Caption":"Zurück zum ProgrammGenerator",
                                                                                        "Command": "PAT09.Prog_Generator_Button_Click" ,"ControlTipText":"Zurück zum ProgrammGenerator","ForeColor":"#000012","Height":"50","Left":0,"Top":0,"Type":"CommandButton","Visible":True,"Width":"50"},
                                                                                      ]},
                                                        "Form6": {  "Name"          : "Test_Leds_M99O01",
                                                                    "BackColor"     : "#FFFFFF",
                                                                    "BorderColor"   : "#000012",
                                                                    "Caption"       : "",
                                                                    "Height"        : 24,
                                                                    "Left"          : None,
                                                                    "Col"           : 9,
                                                                    "Top"           : None,
                                                                    "Row"           : 14,                                        
                                                                    "Type"          : "FormWindow",
                                                                    "Visible"       : True,
                                                                    "Width"         : 74,
                                                                    "Components"    : [{"Name":"Test_Leds_M99O01","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"",
                                                                                        "Caption":"Test Pattern",
                                                                                        "Command": "button_testen_cmd" ,"ControlTipText":"Pattern Testen","ForeColor":"#000012","Height":20,"Left":2,"Top":2,"Type":"CommandButton","Visible":True,"Width":70},
                                                                                      ]},
                                                        "Form7": {  "Name"          : "ReCalc",
                                                                    "BackColor"     : "#FFFFFF",
                                                                    "BorderColor"   : "#000012",
                                                                    "Caption"       : "",
                                                                    "Height"        : 24,
                                                                    "Left"          : None,
                                                                    "Col"           : 6,
                                                                    "Top"           : None,
                                                                    "Row"           : 14,                                        
                                                                    "Type"          : "FormWindow",
                                                                    "Visible"       : True,
                                                                    "Width"         : 74,
                                                                    "Components"    : [{"Name":"ReCalc","Accelerator":"","BackColor":"#00000F","BorderColor":"#000006","BorderStyle":"fmBorderStyleNone","IconName":"",
                                                                                        "Caption":"Aktualisieren",
                                                                                        "Command": "button_aktualisieren_cmd" ,"ControlTipText":"Grafik aktualisieren und Neuberechnen","ForeColor":"#000012","Height":20,"Left":2,"Top":2,"Type":"CommandButton","Visible":True,"Width":70},
                                                                                      ]},
                                                        "Form9": {  "Name"          : "TextBox1",
                                                                    "BackColor"     : "#FFFFFF",
                                                                    "BorderColor"   : "#000012",
                                                                    "Caption"       : "",
                                                                    "Height"        : 148,
                                                                    "Left"          : None,
                                                                    "Col"           : 12,
                                                                    "Top"           : None,
                                                                    "Row"           : 1,
                                                                    "Type"          : "FormWindow",
                                                                    "Visible"       : True,
                                                                    "Width"         : 600,
                                                                    "Components"    : [{"Name":"Text_Box1","BackColor":"#00000F",
                                                                                        "Caption": "Mit diesem Blatt kann die Konfiguration eines LED Musters, übernommen vom Programm-Generator, bearbeitet werden.\nDie Gelb hinterlegten Felder und die Tabellen können verändert werden.\nDie Spalten der Tabelle beschreiben einen Abschnitt des Musters welches für eine bestimmte Zeit angezeigt wird. Die Dauer wird in der ersten Tabelle eingetragen."+
                                                                                                   "Die Zeiten können in Minuten ('Min') oder Sekunden ('Sec'= angegeben werden. Wird keine Einheit angegeben dann ist die Zeitangabe in Millisekunden ('ms').\n"+
                                                                                                   "Achtung zwischen Zahl und Einheit muss ein Leerzeichen stehen und die Groß- und Kleinschreibung muss exakt stimmen. Wenn Spalten die gleiche Anzeigedauer haben, dann sollte die Zeit nur in den ersten Spalten angegeben werden zur Minimierung des Speicherverbrauchs. Die Folgenden Zeilen können als Formel Angegeben werden damit man sieht wie lange der Abschnitt dauert. Im Beispiel unten ist das bei den Spalten 4 bis 8 gemacht.\n"+
                                                                                                   "In der zweiten Tabelle wird mit einem x markiert welche LED in dem Abschnitt leuchten soll. Wenn mehrere Helligkeiststufen benutzt werden, dann wird die Helligkeit als Zahl eingetragen. Die Anzahl der Abschnitte wird automatisch anhand der eingetragenen Markierungen bestimmt. Wenn am Ende leere Abschnitte verwendet werden sollen, dann muss in die letzte Spalte ein Punkt eingefügt werden.\n" +
                                                                                                   "Zurück zum ProgrammGenerator gelangt man mit dem -ProgrammGenerator-Button. Die Änderungen werden dann automatisch übernomen.",
                                                                                        "ForeColor":"#000012","Height":148,"Left":0,"Top":0,"Type":"TextBox","Visible":True,"Width":600}, #"CharFormat":{("1.0","1.end"): default_boldfont}},
                                                                                      ]},
                                                        }
                    },                    
                "Languages":
                  {"Name":"Languages",
                   "Filename"  : "csv/PA_Languages.csv",
                   "Fieldnames": "A;B;C;D;E;F",
                   "Formating" : {}
                   },                             
               "Goto_Activation_Entries":
                {"Name":"Goto_Activation_Entries",
                 "Filename"  : "csv/PA_Goto_Activation_Entries.csv",
                 "Fieldnames": "A;B;C;D;E;F;G;H;I;J;K;L;M;N;O;P;Q;R;S;T;U;V;W;X;Y;Z",
                 "Formating" : {},
                 },
               "Special_Mode_Dlg":
                {"Name":"Special_Mode_Dlg",
                 "Filename"  : "csv/PA_Special_Mode_Dlg.csv",
                 "Fieldnames": "A;B;C;D;E;F",
                 "Formating" : {},
                 },
               "Par_Description":
                {"Name":"Par_Description",
                 "Filename":"csv/PA_Par_Description.csv",
                  "Fieldnames": "A;B;C;D;E;F;G;H;I;J;K"
                },
               "Named_Ranges":
                {"Name":"Named_Ranges",
                 "Filename":"csv/PA_Named_Ranges.csv",
                 "Fieldnames": "A;B;C;D"
                },
            }
        
    workbook_dict = {"Name": "PatternWorkbook",
                     "Events": workbook_events,
                     "SheetDict" : sheetdict_PatternGEN, 
                     "JumpTable" : globalprocs,
                     }        
    return workbook_dict


# ----------------------------------------------------------------
# Callback procedures
# ---------------------------------------------------------------- 

def wschangedcallback(changedcell):    
    #print ("wschangedcallback ",changedcell.Row,":",changedcell.Column)
    M02.Global_Worksheet_Change(changedcell)
    
def wsselectedcallback(changedcell):
    
    #print ("wsselectedcallback ",changedcell.Row,":",changedcell.Column)
    M02.Global_Worksheet_SelectionChange(changedcell)    
   
def wscalculationcallback(worksheet,cell=None):
    from ExcelAPI.P01_Worksheetcalc import Calc_Worksheet  # v1.01: hier statt beim Laden des Moduls (Ringimport)
    Calc_Worksheet(worksheet,cell=cell)
    
def SheetInitDataProc(sheet):
    Target=X02.CRange(5,5,ws=sheet)
    M02.Global_Worksheet_Change(Target)
    sheet.Redraw_table()
    
    
    
ThisWorkbook=None