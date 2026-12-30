# Datei-Version: 1.05 (2026-12-30) - headless_upload.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_upload.py
# Path:           headless/headless_upload.py
# Version:        1.05
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.05  2026-12-30  Issue 498: nach einem gescheiterten Download zweiter Versuch mit den Zertifikaten von Windows. Zeilen mit '# v1.05'
#   1.04  2026-12-29  Setup übertragen merkt sich den eben geleerten Lauf im Log-Fenster (prepared_run), M08 leert ihn dann nicht noch einmal. Zeilen mit '# v1.04'
#   1.03  2026-12-28  Issue 65, Schritt 1: Starten, Lesen und Beenden der Befehle stehen in headless_process.py (alle Upload-Wege). Abbrechen wirkt auch in der Pause vor dem zweiten Versuch. Zeilen mit '# v1.03 (6.96)'
#   1.02  2026-12-27  Issue 331: Schreibfehler in einer Fehlermeldung. Zeile mit '# v1.02'
#   1.01  2026-12-27  PlatformIO schreibt seine Ausgabe in UTF-8: Umlaute in Pfaden (C:/Users/Jürgen) erschienen als Ersatzzeichen (_pio_env). Zeilen mit '# v1.01'
#   1.00  2026-12-24  Neu (Issue 241, Schritt B): Methoden zum Kompilieren und Hochladen, unverändert aus mlpyproggen/Prog_Generator.py 1.14 (Klasse Prog_GeneratorPage) übernommen. Markierungen '# v1.xx' in den Zeilen meinen die Versionen von Prog_Generator.py
# ----------------------------------------------------------------------------------------------
"""Kompilieren und Hochladen: Befehle ausfuehren und ihre Ausgabe im Log-Fenster zeigen.

M08_ARDUINO, M37_Inst_Libraries, M08_Install_FastBootLoader und pattgen/M65_Special_Modules rufen die Methoden ueber PG.dialog_parent auf
(start_ARDUINO_program_cmd, execute_shell_cmd). Das Log-Fenster liefert controller.getFramebyName("ARDUINOMonitorPage")."""
from __future__ import annotations

import logging
import time

from vb2py.vbconstants import *                                 # noqa: F401,F403  (vbCritical)

import ExcelAPI.XLA_Application as P01
import proggen.F00_mainbuttons as F00
import proggen.M02_Public as M02
import proggen.M09_Language as M09
import proggen.M25_Columns as M25
import proggen.M30_Tools as M30
import proggen.M40_ShellandWait as M40
from headless import headless_process as HPR  # v1.03 (6.96)
from headless import headless_certs  # v1.05


def _tr(text, **values):  # v1.12
    """Text in der eingestellten Sprache (Katalog csv/Web_Languages.csv); ohne die Web-Uebersetzung bleibt er deutsch"""  # v1.12
    try:  # v1.12
        from _web.web_i18n import tr  # v1.12
        return tr(text, **values)  # v1.12
    except Exception:                                      # noqa: BLE001  # v1.12
        return text.format(**values) if values else text  # v1.12


class UploadMethods:
    """Erwartet self.controller und self.Start_Compile_Time (siehe HeadlessProgGeneratorPage)"""

    def Update_Compile_Time(self, Start=False):
        #---------------------------------------------------------
        #global Start_Compile_Time
        # Is called by OnTime

        #print(P01.Format(int(time.time()), 'hh:mm:ss')," write_update_compile_time")
        if self.Start_Compile_Time != 0 or Start:
            if Start:
                self.Start_Compile_Time = int(time.time())
                F00.StatusMsg_UserForm.Set_ActSheet_Label(P01.Format(int(time.time()) - self.Start_Compile_Time, 'hh:mm:ss'))
            else:
                F00.StatusMsg_UserForm.Set_ActSheet_Label(P01.Format(int(time.time()) - self.Start_Compile_Time, 'hh:mm:ss'))
            P01.Application.OnTime(1000, self.Update_Compile_Time)

    def Stop_Compile_Time_Display(self):
        #--------------------------------------
        global Start_Compile_Time
        self.upload_duration = int(time.time()) - self.Start_Compile_Time
        self.Start_Compile_Time = 0
        P01.Unload(F00.StatusMsg_UserForm)

    def RowFormat_Button_click(self, event=None):
        P01.ActiveSheet.apply_formatting()

    def upload_to_ARDUINO_Button_click(self, event=None):
        self.arduinoMonitorPage=self.controller.getFramebyName ("ARDUINOMonitorPage")
        self.arduinoMonitorPage.delete_text_from_textwindow()        
        self.prepared_run = getattr(self.arduinoMonitorPage, "run_id", None)  # v1.04: M08.Begin_Upload_Log leert diesen Lauf nicht noch einmal
        # self.arduinoMonitorPage.add_text_to_textwindow("\n\n*******************************************************\n"+ "Preparation of Program Started" +"\n*******************************************************\n\n")  # v1.12 (entfallen)
        self.arduinoMonitorPage.add_text_to_textwindow("\n\n*******************************************************\n"+ _tr("Vorbereitung des Programms gestartet") +"\n*******************************************************\n\n")  # v1.12
        self.controller.showFramebyName("ARDUINOMonitorPage")
        self.arduinoMonitorPage.update()
        F00.Arduino_Button_Click()

    def start_ARDUINO_program_cmd(self,startfile,arduino_type="Left", empty_text=True, show_intro=True, title=""):  # v1.13
        self.Update_Compile_Time(Start=True)
        macrodata = self.controller.MacroDef.data.get("ARDUINOMonitorPage",{})
        self.ARDUINO_message1 = macrodata.get("Message_1","")
        self.ARDUINO_message2 = macrodata.get("Message_2","")
        self.ARDUINO_message3 = macrodata.get("Message_3","")        
        self.arduinoMonitorPage=self.controller.getFramebyName ("ARDUINOMonitorPage")
        if empty_text:
            self.arduinoMonitorPage.delete_text_from_textwindow()
        # if preface:  # v1.12: Grund fuer das ganze Programm (Rueckfall vom schnellen Upload) steht auch nach dem Leeren im Fenster  # v1.13 (entfallen)
            # self.arduinoMonitorPage.add_text_to_textwindow(preface if preface.endswith('\n') else preface + "\n")  # v1.12  # v1.13 (entfallen)
        self.controller.showFramebyName("ARDUINOMonitorPage")
        logging.debug(repr(startfile))
        
        Mode = arduino_type
        
        # self.arduinoMonitorPage.add_text_to_textwindow("\n\n*******************************************************\n"+self.ARDUINO_message1+"\n*******************************************************\n\n")  # v1.08 (entfallen)
        self.arduinoMonitorPage.add_text_to_textwindow("\n\n*******************************************************\n"+(title if title else self.ARDUINO_message1)+"\n*******************************************************\n\n")        # eigene Ueberschrift statt "Kompilieren und Hochladen gestartet ... Kaffee" (zum Beispiel fuer einen Schritt des schnellen Bootloaders oder das Hochladen einer fertigen Datei)  # v1.08
        
        if show_intro:
            if (Mode == 'Left'):
                self.arduinoMonitorPage.add_text_to_textwindow('COLOR 1F', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "    Zum                                                                  "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "     PC                    Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 20) + ' by Hardi  "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "      \\\\                                                                 "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "       \\\\                                                                "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "    ____\\\\___________________                                            "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  | [_] | | [_] |[oo]    |  ' + M09.Get_Language_Str('Achtung: Es muss der linke               "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('Arduino mit dem PC verbunden             "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('sein.                                    "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  | LED | |     |        |                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  | Nano| |     |        |  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |_____| |_____| [O]    |                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "                                                                         "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
            elif (Mode == 'Right'):
                #self.arduinoMonitorPage.add_text_to_textwindow('COLOR 2F', '\n')
                if (M25.Page_ID == 'DCC'):
                    RightName = ' DCC '
                elif (M25.Page_ID == 'Selectrix'):
                    RightName = ' S X '
                elif (M25.Page_ID == 'LNet'):
                    RightName = 'LNET'
                else:
                    P01.MsgBox('Interner Fehler: Unbekannte M25.Page_ID: \'' + M25.Page_ID + '\'', vbCritical, 'Interner Fehler')  # v1.02
                    M30.EndProg()
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "            Zum                                                          "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "             PC            Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 20) + ' by Hardi  "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "              \\\\                                                         "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "               \\\\                                                        "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "    ____________\\\\___________                                            "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  | [_] | | [_] |[oo]    |  ' + M09.Get_Language_Str('Achtung: Es muss der rechte              "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('Arduino mit dem PC verbunden             "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('sein.                                    "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |' + RightName + '|        |                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | | Nano|        |  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |     |        |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |_____| |_____| [O]    |                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "                                                                         "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
            elif (Mode == 'CAN'):
                #self.arduinoMonitorPage.add_text_to_textwindow('COLOR 3F', '\n')
                # White on Aqua
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "    Zum                                                                  "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "     PC                    Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 20) + ' by Hardi  "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "      \\\\                                                                 "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "       \\\\                                                                "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "    ____\\\\___________________                                            "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  | [_] |O _________    _|  ' + M09.Get_Language_Str('Achtung: Es wird nur der linke           "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |         |  |C|  ' + M09.Get_Language_Str('Arduino und ein MCP2515 CAN Modul        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | | MCP2515 |  |A|  ' + M09.Get_Language_Str('verwendet.                               "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  | LED | |   CAN   |  |N|                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  | Nano| |  Modul  |   ~|  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     | |_________|    |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |     |                |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |  |_____|         [O]    |                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "                                                                         "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
            elif (Mode == M02.HT_ESP32):
                # 13.11.20:
                #self.arduinoMonitorPage.add_text_to_textwindow('COLOR 1E', '\n')
                # Yellow on Blue
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "        Zum                                                              "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "         PC                Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 19) + ' by Juergen "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "          \\\\                                                   and Hardi "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "           \\\\                                                            "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "    ________\\\\_______________                                            "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | # [_] # |  [oo]   _|  ' + M09.Get_Language_Str('Achtung: Es wird nur ein ESP32           "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    |         |  DCC   |C|  ' + M09.Get_Language_Str('         Modul verwendet.                "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | ::::::: |        |A|                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    |  _____  |        |N|                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | |     | |         ~|  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | |ESP32| |          |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | |_____| |          |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    |_________|   [O]    |                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "                                                                         "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   ' + M30.AddSpaceToLen(M09.Get_Language_Str("Bleibt es bei 'Connecting....' stehen: am ESP32 die Taste BOOT"), 70) + '"', '\n')  # v1.01
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   ' + M30.AddSpaceToLen(M09.Get_Language_Str("gedrueckt halten, bis 'Writing at ...' erscheint."), 70) + '"', '\n')  # v1.01
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "                                                                         "', '\n')  # v1.01
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
            elif (Mode == M02.HT_PICO):
                # 18.04.21:
                #self.arduinoMonitorPage.add_text_to_textwindow('COLOR 0E', '\n')
                # Yellow on Black
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "        Zum                                                              "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "         PC                Prog_Generator ' + M30.AddSpaceToLen(M02.Prog_Version, 19) + ' by Juergen "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "          \\\\                                                   and Hardi "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "           \\\\                                                            "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "    ________\\\\_______________                                            "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | # [_] # |  [oo]   _|  ' + M09.Get_Language_Str('Achtung: Es wird nur ein Raspberry PICO  "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    |         |  DCC   |C|  ' + M09.Get_Language_Str('         Modul verwendet.                "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | ::::::: |        |A|                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    |  _____  |        |N|                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | |     | |         ~|  ' + M09.Get_Language_Str('Wenn alles gut geht, dann wird das       "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | |PICO | |          |  ' + M09.Get_Language_Str('Fenster ohne eine weitere Meldung        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    | |_____| |          |  ' + M09.Get_Language_Str('geschlossen (Liest ja eh keiner).        "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    |_________|   [O]    |                                           "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |    [@] [@] [@]          |  ' + M09.Get_Language_Str('Falls Probleme auftreten, dann wird      "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "   |__________________[:::]__|  ' + M09.Get_Language_Str('das angezeigt.                           "'), '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    "                                                                         "', '\n')
                self.arduinoMonitorPage.add_text_to_textwindow('ECHO    " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " " "', '\n')
                
            self.arduinoMonitorPage.add_text_to_textwindow('', '\n')

        res = self.execute_shell_cmd(startfile,"", empty_text=False)
        self.Stop_Compile_Time_Display()
        return res

    def terminate_process(self,event=None):
        self.arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="Error")
        self.arduinoMonitorPage.add_text_to_textwindow("\n* Program Terminated by User\n",highlight="Error")
        self.arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="Error")
        # self.process.terminate()  # v1.10 (entfallen: beendete nur die Shell, nicht arduino-cli/avrdude)
        self.userbreak = True  # v1.10 (vor dem Beenden setzen)
        # _kill_tree(getattr(self, "process", None))  # v1.03 (6.96, entfallen)
        job = getattr(self, "shell_job", None)  # v1.03 (6.96)
        if job is not None:  # v1.03 (6.96)
            job.cancel()  # v1.03 (6.96): beendet auch die Kindprozesse

    def execute_shell_cmd(self,cmd_str,message1,empty_text=True):
        self.userbreak = False
        self.shell_job = HPR.Job()  # v1.03 (6.96): diesen Vorgang bricht terminate_process ab
        self.last_output = ""  # v1.14: Ausgabe dieses Befehls (fuer die Auswertung nach einem Fehler, M08.Failure_Stage)
        self.arduinoMonitorPage=self.controller.getFramebyName ("ARDUINOMonitorPage")
        if empty_text:
            self.arduinoMonitorPage.delete_text_from_textwindow()
        self.controller.bind("Control-c",self.terminate_process)
        self.controller.bind("c",self.terminate_process)
        
        logging.debug("execute_shell_cmd:"+cmd_str)
        
        self.arduinoMonitorPage.add_text_to_textwindow("\n\n*******************************************************\n"+ message1 +"\n*******************************************************\n\n")
        
        self.controller.showFramebyName("ARDUINOMonitorPage")
        self.arduinoMonitorPage.update()
        
        def show_output(text_part):  # v1.03 (6.96)
            collected.append(text_part)  # v1.03 (6.96)
            try:  # v1.03 (6.96)
                self.arduinoMonitorPage.add_text_to_textwindow(text_part)  # v1.03 (6.96)
            except Exception as e:  # v1.03 (6.96)
                logging.debug("execute_shell_cmd-output:"+str(e))  # v1.03 (6.96)
            self.arduinoMonitorPage.update()  # v1.03 (6.96)

        collected = []                                                 # Ausgabezeilen (fuer die Erkennung von UnknownPackageError)  # v1.03
        try:
            for attempt in (1, 2):  # v1.03
                collected.clear()  # v1.03
                rc = HPR.run(cmd_str, show_output, shell=True, job=self.shell_job)  # v1.03 (6.96): Text geht mit Farben und Cursor durch den Terminal-Emulator des Log-Fensters
                # PlatformIO: Die Paketverwaltung (Registry im Netz) meldet manchmal fuer ein Paket UnknownPackageError, das es gibt. Dann einmal wiederholen:
                # die schon geladenen Pakete bleiben, es wird nur noch das Fehlende geholt.
                if rc != 0 and attempt == 1 and not self.userbreak and "pio " in cmd_str and "UnknownPackageError" in "".join(collected):  # v1.03, v1.11: Text zusammengefuegt (ein Wort kann zwei Bloecke teilen)
                    self.arduinoMonitorPage.add_text_to_textwindow("\n" + M09.Get_Language_Str("PlatformIO konnte ein Paket nicht finden (UnknownPackageError). Zweiter Versuch ...") + "\n")  # v1.03
                    logging.info("PlatformIO: UnknownPackageError, zweiter Versuch")  # v1.03
                    # time.sleep(3)  # v1.03 (6.96, entfallen)
                    self.shell_job.wait(3)  # v1.03 (6.96): Abbrechen beendet auch die Pause
                    continue  # v1.03
                if rc != 0 and attempt == 1 and not self.userbreak and headless_certs.use_windows_store("".join(collected)):  # v1.05
                    self.arduinoMonitorPage.add_text_to_textwindow("\n" + M09.Get_Language_Str("PlatformIO konnte nichts herunterladen. Zweiter Versuch mit den Zertifikaten von Windows ...") + "\n")  # v1.05
                    continue  # v1.05
                break  # v1.03

            self.last_output = "".join(collected)  # v1.14: Ausgabe des letzten Versuchs
            self.arduinoMonitorPage.update()

            # if self.userbreak:  # v1.03 (6.96, entfallen): ein Abbruch kommt als ValueError aus HPR.run
            #     rc = M40.UserBreak  # v1.03 (6.96, entfallen)

            if rc != 0:
                self.arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="Error")
                if any("Please install Git" in l or "GitNotFound" in l for l in collected):                  # PlatformIO holt die Plattform des Pico aus GitHub und braucht dafuer den Git-Client  # v1.05
                    # self.arduinoMonitorPage.add_text_to_textwindow("\n" + M09.Get_Language_Str("PlatformIO braucht für dieses Board den Git-Client (git), er ist auf diesem Rechner nicht installiert. Linux (Mint, Ubuntu, Debian, Raspberry Pi OS): im Terminal  sudo apt install git  eingeben. macOS: im Terminal  xcode-select --install  eingeben. Windows: Git von https://git-scm.com/download/win installieren und das Programm danach neu starten. Dann noch einmal übersetzen.") + "\n", highlight="Error")  # v1.06 (entfallen)
                    # self.arduinoMonitorPage.add_text_to_textwindow("\n" + M09.Get_Language_Str("PlatformIO braucht für dieses Board den Git-Client (git), er ist auf diesem Rechner nicht installiert. Linux (Mint, Ubuntu, Debian, Raspberry Pi OS): in den Optionen (Entwicklungsumgebung) den Knopf Git installieren drücken oder im Terminal  sudo apt install git  eingeben. macOS: im Terminal  xcode-select --install  eingeben. Windows: Git von https://git-scm.com/download/win installieren und das Programm danach neu starten. Dann noch einmal übersetzen.") + "\n", highlight="Error")  # v1.07 (entfallen)
                    self.arduinoMonitorPage.add_text_to_textwindow("\n" + M09.Get_Language_Str("PlatformIO braucht für dieses Board den Git-Client (git), er ist auf diesem Rechner nicht installiert. In den Optionen (Entwicklungsumgebung) den Knopf Git installieren drücken (Linux, Windows, macOS). Von Hand: Linux (Mint, Ubuntu, Debian, Raspberry Pi OS): im Terminal  sudo apt install git  eingeben. macOS: im Terminal  xcode-select --install  eingeben. Windows: im Terminal  winget install --id Git.Git -e  eingeben oder Git von https://git-scm.com/download/win installieren; danach das Programm neu starten. Dann noch einmal übersetzen.") + "\n", highlight="Error")  # v1.07
                if any("UnknownPackageError" in l for l in collected):  # v1.03
                    self.arduinoMonitorPage.add_text_to_textwindow("\n" + M09.Get_Language_Str("Die Paketverwaltung von PlatformIO findet ein Paket nicht (UnknownPackageError, siehe oben). Das hilft meist: Internetverbindung prüfen und das Hochladen später noch einmal versuchen. Bleibt es dabei, bitte in einem Terminal 'pio pkg show' mit dem oben genannten Paket und 'pio --version' ausführen und die Ausgabe mit der Protokolldatei melden.") + "\n")  # v1.03
                return M40.Failure
            else:
                self.arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="OK")
                return M40.Success
        
        except BaseException as e:
            if self.userbreak:  # v1.03 (6.96): vom Anwender abgebrochen, die Meldung steht schon im Fenster (terminate_process)
                self.last_output = "".join(collected)  # v1.03 (6.96)
                self.arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="Error")  # v1.03 (6.96)
                return M40.Failure  # v1.03 (6.96): wie bisher
            #self.Stop_Compile_Time_Display()
            #P01.Unload(F00.StatusMsg_UserForm)
            logging.debug("ProgGenerator - execute_shell_cmd:"+str(e))
            #logging.error("Exception in start_ARDUINO_program_Popen %s - %s",e,self.startfile[0])
            self.arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="Error")
            self.arduinoMonitorPage.add_text_to_textwindow("\n* Exception in start_ARDUINO_program_Popen "+ str(e) + "-" + "\n",highlight="Error")
            self.arduinoMonitorPage.add_text_to_textwindow("\n*****************************************************\n",highlight="Error")            
            return M40.Failure
        return rc

    def checkcolor(self,ColorTable,callback=None):
        self.controller.coltab = ColorTable
        self.controller.checkcolor_callback = callback
        self.controller.showFramebyName("ColorCheckPage")
