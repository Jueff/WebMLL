# Datei-Version: 1.12 (2026-12-24) - headless_proggen.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_proggen.py
# Path:           headless/headless_proggen.py
# Version:        1.12
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.12  2026-12-24  Die 21 Methoden der Tk-Seite werden nicht mehr zur Laufzeit uebernommen (_BORROWED): Die Seite erbt sie aus headless_upload.UploadMethods und headless_page.GeneratorPageBase (Issue 241, Schritt B). Zeilen mit '# v1.12'
#   1.08  2026-10-17  Web-Formulare Select_ProgGen_Dest_Form und Select_ProgGen_Src_Form (Export/Import des Patterngenerators) installieren; davor bis 1.07 (2026-10-15), nicht erfasst
#   1.09  2026-11-05  Erster Start einer Neuinstallation (noch keine gespeicherte Tabelle im Datenordner): PlatformIO wird als Entwicklungsumgebung eingestellt, wenn es gefunden wird (neue Funktion new_install_defaults)
#   1.10  2026-11-05  Erster Start einer Neuinstallation: zusaetzlich Anfaenger Modus einschalten (new_install_defaults(controller) setzt BeginnerMode = 1)
#   1.11  2026-11-08  Erster Start einer Neuinstallation: Die Voreinstellungen (PlatformIO, Anfaenger Modus) werden schon in Workbook_Open gesetzt (Haken first_start_hook), vor der Pruefung der ARDUINO IDE; vorher kam beim ersten Start die Meldung 'Die ARDUINO IDE wurde nicht gefunden', obwohl PlatformIO installiert war
# ----------------------------------------------------------------------------------------------
"""Seite Programm Generator: baut die Arbeitsmappe "ProgGenerator".

Das workbook_dict kommt aus Prog_Generator.build_workbook_dict. Kompilieren und Hochladen stehen in headless_upload.py, der Zugriff auf
die Einstellungen in headless_page.py.
"""
from __future__ import annotations

import logging
import os

import userdata                               # Datenordner ausserhalb des Projektordners

import mlpyproggen.Prog_Generator as PG
import proggen.F00_mainbuttons as F00
from arduino_prefs import sanitize_arduino_prefs, ensure_arduino_prefs      # noqa: F401  (siehe arduino_prefs.py)  # v1.12
from headless.headless_page import GeneratorPageBase  # v1.12
from headless.headless_upload import UploadMethods  # v1.12

logger = logging.getLogger(__name__)


class HeadlessStatusForm:
    """Ersatz fuer proggen.StatusMsg_Userform.StatusMsg_UserForm (Tk-Toplevel mit Statusanzeige).

    ShowDialog(...) und set-/update-artige Aufrufe leiten Texte an controller.set_statusmessage.
    Alle anderen Aufrufe werden nur protokolliert (INFO), damit sichtbar wird, welche Methoden
    der Originaldialog hat und benutzt wird."""

    def __init__(self, controller):
        self._c = controller
        self._main = ""                 # Haupttext ("Programmiere PICO ...")

    def ShowDialog(self, *args, **kwargs):
        text = " ".join(a for a in args if isinstance(a, str) and a)
        logger.info("StatusMsg.ShowDialog%r", args)
        if text:
            self._main = " ".join(text.split())
            self._c.set_statusmessage(self._main)

    def Set_ActSheet_Label(self, text="", *args, **kwargs):
        """Die Laufzeit-Anzeige ersetzt den Haupttext nicht mehr, sondern wird angehaengt."""
        main = self._main
        self._c.set_statusmessage(f"{main}  [{text}]" if main else str(text))

    def destroy(self, *args, **kwargs):
        self._main = ""

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)

        def _call(*args, **kwargs):
            logger.info("StatusMsg.%s%r", name, args)
            texts = [a for a in args if isinstance(a, str) and a]
            if texts and name.lower().startswith(("set", "update", "show", "text")):
                self._c.set_statusmessage(" ".join(texts))
            return None
        return _call


class HeadlessProgGeneratorPage(UploadMethods, GeneratorPageBase):  # v1.12
    def __init__(self, controller):
        self.controller = controller
        self.Application = controller.ExcelApplication
        PG.set_global_controller(controller)
        PG.dialog_parent = None                       # Tk-Elternfenster fuer Dialoge gibt es nicht
        self.tabClassName = "ProgGeneratorPage"
        controller.set_statusmessage("Erstelle ProgramGenerator Seite ...", fg="green")

        self.default_font = controller.defaultfontnormal
        self.default_boldfont = (self.default_font[0], self.default_font[1], "bold")
        self.default_smallfont = controller.defaultfontsmall

        macrodata = controller.MacroDef.data.get(self.tabClassName, {})
        self.tabname = PG._T(macrodata.get("MTabName", self.tabClassName))
        self.title = PG._T(macrodata.get("Title", self.tabClassName))
        self.Start_Compile_Time = 0
        self.RowFormat_data = {}

        # Ordner wie im Original: filedir = mlpyproggen, filedir2 = Projektordner
        filedir = os.path.dirname(os.path.realpath(PG.__file__))
        filedir2 = os.path.dirname(filedir)
        filedir3 = os.path.dirname(filedir2)
        filedir4 = os.path.dirname(filedir3)
        self.filedir5 = os.path.dirname(filedir4)

        self.workbookname = "ProgGenerator"
        self.tempworkbookFilname = controller.tempworkbookFilname
        # Die Sicherung der Tabellen liegt flach im Datenordner (nicht im Projektordner filedir2), damit sie ein Update ueberlebt. Der Name
        # aus DefaultConstants enthaelt "../". Einmalig wird eine Datei der Versionen 1.17 bis 1.22 uebernommen, die irrtuemlich ausserhalb
        # des Datenordners lag (Datenordner plus "../"). Dateien der Tk-Version werden nicht uebernommen.
        rel_name = self.tempworkbookFilname + "_" + self.workbookname + ".json"
        temp_workbook_filename = os.path.join(controller.data_dir, userdata.flat(rel_name))
        userdata.copy_if_missing(os.path.normpath(os.path.join(controller.data_dir, rel_name)), temp_workbook_filename)

        workbook_dict = PG.build_workbook_dict(self.default_font, self.default_smallfont, self.default_boldfont)
        PG.IPUploadTimeout = controller.IPUploadTimeout

        # Die Tk-Formulare werden von F00.workbook_init -> init_UserForms() angelegt. Nach dem
        # Anlegen ersetzen wir die Dialoge, die im Headless-Betrieb nicht als Tk-Fenster
        # erscheinen duerfen (derzeit: Statusdialog).
        _orig_init_userforms = F00.init_UserForms

        def _init_userforms_headless():
            _orig_init_userforms()
            F00.StatusMsg_UserForm = HeadlessStatusForm(controller)
            try:
                from _web import web_dialogs
                web_dialogs.install_forms(F00)     # Web-Versionen der Formulare des gefuehrten Dialogs
                from _web import web_form_exchange  # v1.08  # v1.08
                web_form_exchange.install_forms(F00, controller)  # v1.08  Zeilenauswahl fuer Export/Import des Patterngenerators  # v1.08
            except Exception:                       # noqa: BLE001
                logger.exception("Web-Formulare konnten nicht installiert werden")
        F00.init_UserForms = _init_userforms_headless

        new_install = not os.path.exists(temp_workbook_filename)  # v1.09: noch keine gespeicherte Tabelle: erster Start einer Neuinstallation
        import ExcelAPI.XLA_Application as _X02_first  # v1.11
        _X02_first.first_start_hook = (lambda: new_install_defaults(controller)) if new_install else None  # v1.11: Workbook_Open (DieseArbeitsmappe) ruft ihn vor der Pruefung der ARDUINO IDE auf
        self.workbook = self.Application.Workbooks.Open(
            ParentFrame=None,                          # kein Tk-Frame: Headless-Betrieb
            FileName=temp_workbook_filename,
            path=filedir2,
            pyProgPath=filedir2,
            workbookName=self.workbookname,
            macro_caller=self,
            InitWorkBookFunction=F00.workbook_init,
            workbookdict=workbook_dict,
            start_sheet=PG.start_sheet,
            controller=controller)

        for sheet in self.workbook.sheets:
            sheet.SetChangedCallback(PG.wschangedcallback)
            sheet.SetSelectedCallback(PG.wsselectedcallback)
            sheet.SetCalculationCallback(PG.wscalculationcallback)
            sheet.SetInitDataFunction(F00.worksheet_init)

        self.workbook.SetInitWorkbookFunction(F00.workbook_init)
        PG.ThisWorkbook = self.workbook
        # if new_install:  # v1.09 (entfallen)
        #     # new_install_defaults()  # v1.09 (entfallen)
        #     new_install_defaults(controller)  # v1.10 (entfallen: schon in Workbook_Open, siehe first_start_hook)
        hook = getattr(_X02_first, "first_start_hook", None)  # v1.11: Workbook_Open hat ihn nicht aufgerufen (zum Beispiel weil der Ereignisaufruf ausblieb): jetzt nachholen
        if new_install and hook:  # v1.11
            _X02_first.first_start_hook = None  # v1.11
            hook()  # v1.11
        PG.dialog_parent = self                          # M08/M06 rufen die Methoden der Seite ueber dialog_parent auf
        self.workbook.activate_sheet(PG.start_sheet)

    # Workbooks.Open setzt macro_caller.ThisWorkbook; wie im Original auf das Modul-Global abbilden
    def get_ThisWorkbook(self):
        return PG.ThisWorkbook

    def set_ThisWorkbook(self, value):
        PG.ThisWorkbook = value

    ThisWorkbook = property(fget=get_ThisWorkbook, fset=set_ThisWorkbook)

    def execute_shell_cmd(self, cmd_str, message1, empty_text=True):  # v1.12: vorher von aussen um die Methode der Tk-Seite gelegt
        installing = "--install-" in str(cmd_str)                       # Bibliotheken und Boards installieren
        weblog = getattr(self.controller, "weblog", None)
        if weblog is not None:
            from _web import web_log
            weblog.set_title(web_log.INSTALL_TITLE if installing else web_log.DEFAULT_TITLE)
        if installing:
            sanitize_arduino_prefs()                                    # Einstellungen der ARDUINO IDE 1.8 pruefen
        return super().execute_shell_cmd(cmd_str, message1, empty_text)


def new_install_defaults(controller=None):  # v1.09 / v1.10: controller fuer den Anfaenger Modus
    """Erster Start einer Neuinstallation: PlatformIO ist die Entwicklungsumgebung, wenn es gefunden wird (die Installationsskripte installieren es mit).
    Bestehende Installationen (gespeicherte Tabelle vorhanden) behalten ihre Einstellung; ohne PlatformIO bleibt die ARDUINO IDE die Entwicklungsumgebung."""  # v1.09
    try:  # v1.09
        import proggen.M08_ARDUINO as M08  # v1.09
        import proggen.M28_Diverse as M28  # v1.09
        if M08.Find_PIO():  # v1.09
            M28.Set_String_Config_Var("Use_PlatformIO", "1")  # v1.09
            logger.info("Neuinstallation: PlatformIO ist die Entwicklungsumgebung")  # v1.09
    except Exception:  # noqa: BLE001  # v1.09
        logger.debug("Standard der Entwicklungsumgebung nicht gesetzt", exc_info=True)  # v1.09
    if controller is not None:  # v1.10: eine Neuinstallation startet im Anfaenger Modus (Programm Einstellungen, Haken Anfaenger Modus; bestehende Installationen bleiben im Experten Modus)
        try:  # v1.10
            controller.setConfigData("BeginnerMode", "1")  # v1.10
            controller.SaveConfigData()  # v1.10
            logger.info("Neuinstallation: Anfaenger Modus ist eingeschaltet")  # v1.10
        except Exception:  # noqa: BLE001  # v1.10
            logger.debug("Anfaenger Modus nicht gesetzt", exc_info=True)  # v1.10
