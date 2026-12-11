# Datei-Version: 1.07 (2026-12-10) - web_form_exchange.py
# ----------------------------------------------------------------------------------------------
# Name:           web_form_exchange.py
# Path:           _web/web_form_exchange.py
# Version:        1.07
# Last Update:    2026-12-10
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.07 2026-12-10 moosbewohner: Nach OK oder Abbrechen in die aufrufende Timeline-Ansicht zurückkehren; fehlende Zieladresse vor direktem Upload nur bei eingangsgesteuerten Abläufen mit Steuerungsabfrage und vorhandener Typauswahl ergänzen; automatische Abläufe freigeben.
#   1.06 2026-12-06 moosbewohner: Direktübertragung nach Timeline-Export über die gemeinsame Setup-Funktion mit WLAN/USB-Auswahl.
#   1.05  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.00  2026-10-17  Neu: Zeilenauswahl fuer Export zu ProgGen und Import von ProgGen als Hinweisband im Reiter Programm Generator
#   1.01  2026-10-23  Texte mit eingesetzten Werten (f-Strings) mit tr("... {name}", name=...) umgestellt, damit sie uebersetzt werden
#   1.02  2026-11-15  Reiter und Texte "Patterngenerator" heissen jetzt "Timeline Editor"
#   1.03  2026-11-20  Issue 51: Hinweisbox mit hellem Hintergrund bekommt dunkle Schrift (im Dunklen Modus war weisser Text auf hellem Grund nicht lesbar)
#   1.04  2026-11-25  Haken 'gleich zur Lichtmaschine schicken' (statt Arduino). Zeilen mit '# v1.04'
# ----------------------------------------------------------------------------------------------
"""Web-Ersatz fuer proggen/Select_ProgGen_Dest_Form.py und Select_ProgGen_Src_Form.py.

Der Patterngenerator traegt sein Makro in eine Zeile des Programm Generators ein (Export) oder liest ein Makro aus einer Zeile (Import).
Dazu zeigte die Tk-Version ein Fenster, in dem man die Zeile anklickt und mit OK bestaetigt. Hier erscheint stattdessen ein Hinweisband
ueber der Tabelle des Programm Generators (ExchangeBanner).

WebSelectDestForm und WebSelectSrcForm erben von den Originalklassen: Die Pruefungen und die Rueckrufe (Copy_Pattern_Macro_Callback,
Import_From_Prog_Gen_Callback) bleiben unveraendert, ersetzt werden nur Show und Hide. Die Rueckrufe aktivieren das Arbeitsbuch des
Patterngenerators (PG.ThisWorkbook.Activate()); nach OK und Abbrechen wird deshalb der Programm Generator wieder zum aktiven Arbeitsbuch gemacht.
Die Beschriftungen werden aus dem Quelltext der Originale gelesen.
"""
from __future__ import annotations

import asyncio
import inspect
import json
import logging
import re

from nicegui import ui

import ExcelAPI.XLA_Application as X02
import proggen.Select_ProgGen_Dest_Form as D13
import proggen.Select_ProgGen_Src_Form as D12
try:  # v1.01
    from _web.web_i18n import tr  # v1.01
except ImportError:  # v1.01                                   # aeltere Installation ohne web_i18n.py: Texte bleiben deutsch  # v1.01
    def tr(text, **values):  # v1.01
        return text.format(**values) if values else text  # v1.01

logger = logging.getLogger(__name__)


class _Check:
    """Ersatz fuer ein Haeckchen des Tk-Formulars (die Originale lesen die Eigenschaft Value)"""
    def __init__(self, value=False):
        self.Value = value


class _WebFormMixin:
    kind = ""

    def Show(self):
        """Statt des Tk-Fensters das Hinweisband im Browser zeigen (der Browser wechselt zum Programm Generator)"""
        self.IsActive = True
        hook = getattr(self.controller, "web_select_row", None)
        if hook is None:                                # keine Oberflaeche: wie Abbrechen
            logger.warning("Zeilenauswahl: kein Browser verbunden, abgebrochen")
            self.IsActive = False
            if self.Callback_Proc:
                self.Callback_Proc(*self._abort_args())
            return
        hook(self)

    def Hide(self):
        self.IsActive = False
        hook = getattr(self.controller, "web_select_row_done", None)
        if hook is not None:
            hook(self)


class WebSelectDestForm(_WebFormMixin, D13.CSelect_ProgGen_Dest_Form):
    kind = "dest"

    def __init__(self, controller):
        D13.CSelect_ProgGen_Dest_Form.__init__(self, controller)
        self.SendToArduino_CheckBox = _Check(False)
        self.GoBack_CheckBox = _Check(True)

    def _abort_args(self):
        return (False, False, False)


class WebSelectSrcForm(_WebFormMixin, D12.CSelect_ProgGen_Src_Form):
    kind = "src"

    def _abort_args(self):
        return (False, "", "", 0)


def install_forms(F00, controller):
    """Ersetzt die Tk-Formulare in proggen.F00_mainbuttons (wird nach F00.init_UserForms() aufgerufen)"""
    if not isinstance(getattr(F00, "Select_ProgGen_Dest_Form", None), WebSelectDestForm):
        F00.Select_ProgGen_Dest_Form = WebSelectDestForm(controller)
    if not isinstance(getattr(F00, "Select_ProgGen_Src_Form", None), WebSelectSrcForm):
        F00.Select_ProgGen_Src_Form = WebSelectSrcForm(controller)
    logger.info("Web-Formulare installiert (Select_ProgGen_Dest_Form, Select_ProgGen_Src_Form)")


def _captions(cls) -> dict:
    """Beschriftungen der Komponenten aus dem Quelltext des Originals: Name -> Caption"""
    out = {}
    try:
        src = inspect.getsource(cls)
    except (OSError, TypeError):
        return out
    for name, cap in re.findall(r'"Name":"(\w+)"[^}]*?"Caption":"((?:[^"\\]|\\.)*)"', src):
        try:
            out[name] = json.loads('"' + cap + '"')
        except ValueError:
            out[name] = cap
    return out


def _clean(text: str) -> str:
    """Namen der Web-Oberflaeche einsetzen; der Hinweis auf die Enter-Taste (Tk-Dialog) entfaellt"""
    lines = [l for l in text.split("\n") if "'Enter'" not in l]
    text = "\n".join(lines).strip()
    return text.replace("Prog_Generator", "Programm Generator").replace("Pattern_Configurator", "Timeline Editor")  # v1.02


class ExchangeBanner:
    """Hinweisband ueber der Tabelle des Programm Generators; erscheint, wenn der Patterngenerator eine Zeile braucht"""

#     def __init__(self, ctrl, show_tab, run_in_worker, refresh_pg, get_workbook):  # v1.06 (entfallen)
    def __init__(self, ctrl, show_tab, run_in_worker, refresh_pg, get_workbook, transfer_setup=None):  # v1.06
        self.transfer_setup=transfer_setup  # v1.06
        self.show_tab = show_tab                         # (name) -> Reiter umschalten ("pg" oder "patt")
        self.run_in_worker = run_in_worker               # (fn) -> Coroutine: fn im Worker-Thread, Dialoge im Browser
        self.refresh_pg = refresh_pg                     # () -> Tabelle des Programm Generators neu zeigen
        self.get_workbook = get_workbook                 # () -> Arbeitsbuch des Programm Generators
        self.form = None
        loop = asyncio.get_running_loop()
        with ui.card().classes("w-full").style("background: #fff8e1; color: #212121; border: 2px solid #f9a825; padding: 8px 14px; gap: 6px") as self.card:  # 1.03
            self.title = ui.label("").style("color: #c62828; font-weight: 600")
            self.text = ui.label("").style("white-space: pre-line")
            with ui.row().classes("items-center gap-4"):
                # self.chk_arduino = ui.checkbox("gleich zum Arduino schicken")  # v1.04 (entfallen)
                self.chk_arduino = ui.checkbox(tr("gleich zur LichtMaschine schicken"))  # v1.04: Lichtmaschine statt Arduino, uebersetzt  # v5.74
                self.chk_back = ui.checkbox("Anschließend zurück zum Timeline Editor", value=True)  # v1.02
                ui.button("OK", on_click=self.on_ok).props("dense no-caps color=primary").classes("px-4")
                ui.button("Abbrechen", on_click=self.on_abort).props("dense no-caps outline").classes("px-2")
        self.card.set_visibility(False)
        # Die Formulare werden im Worker-Thread aufgerufen: in den Browser uebertragen
        ctrl.web_select_row = lambda form: loop.call_soon_threadsafe(self.show_form, form)
        ctrl.web_select_row_done = lambda form: loop.call_soon_threadsafe(self.hide_form, form)

    def show_form(self, form):
        dest = form.kind == "dest"
        caps = _captions(D13.CSelect_ProgGen_Dest_Form if dest else D12.CSelect_ProgGen_Src_Form)
        self.title.set_text(_clean(caps.get("Label2" if dest else "Head_Label", "Zeile im Programm Generator auswählen.")))
        self.text.set_text(_clean(caps.get("Label1" if dest else "Text_Label", "Klicken Sie in die Zeile und betätigen dann den 'OK' Knopf.")))
        self.chk_arduino.set_visibility(dest)
        self.chk_back.set_visibility(dest)
        self.chk_arduino.value = False
        self.chk_back.value = True
        self.form = form
        self.card.set_visibility(True)
        self.show_tab("pg")

    def hide_form(self, form):
        if self.form is form:
            self.form = None
            self.card.set_visibility(False)

    def _restore(self, prev_this):
        """Die Rueckrufe aktivieren das Arbeitsbuch des Patterngenerators: der Programm Generator bleibt das aktive"""
        X02.activate_workbook(self.get_workbook().Name)
        if prev_this is not None:
            X02.ThisWorkbook = prev_this

    def selected_export_target(self):  # v1.07
        return X02.ActiveSheet,int(X02.ActiveCell().Row)  # v1.07

    @staticmethod  # v1.07
    def export_input_policy(config):  # v1.07
        """Nur echte Steuereingänge verlangen; automatische Gotos dauerhaft freigeben."""  # v1.07
        code='\n'.join(line.split('//',1)[0] for line in str(config).splitlines())  # v1.07
        if not re.search(r'#InCh\b',code):return 'none'  # v1.07
        match=re.search(r'^\s*// Activation:\s*(\w+)',str(config),re.MULTILINE)  # v1.07
        kind=match.group(1) if match else ''  # v1.07
        if kind in {'RandomTime','RandomCount','RandomPingPong'} and re.search(r'\bRandom\(\s*#LocInCh\s*,\s*#InCh\s*,',code):return 'automatic'  # v1.07
        if not kind and not re.search(r'\b(?:InCh_to_|Bin_InCh_to_|Counter\()',code):return 'automatic'  # v1.07
        return 'required'  # v1.07

    def ensure_export_address(self,ws,row):  # v1.07
        """Nach erfolgreichem Eintragen vor Direktupload die fehlende Eingangsadresse ergänzen."""  # v1.07
        import proggen.M25_Columns as M25  # v1.07
        import pgcommon.G00_common as G00  # v1.07
        ws.Activate()  # v1.07
        M25.Make_sure_that_Col_Variables_match()  # v1.07
#         if not str(ws.Cells(row,M25.Config__Col).Value or '').strip():return False  # v1.07  # v1.07 (entfallen)
        config=str(ws.Cells(row,M25.Config__Col).Value or '').strip()  # v1.07
        if not config:return False  # v1.07
        policy=ExchangeBanner.export_input_policy(config)  # v1.07
        col=M25.Get_Address_Col()  # v1.07
        if not col:return False  # v1.07
        cell=ws.Cells(row,col)  # v1.07
        if cell.Value is not None and str(cell.Value).strip():return True  # v1.07
        if policy=='none':return True  # v1.07
        if policy=='automatic':  # v1.07
#             cell.Value='SI_1'  # v1.07 (entfallen)
            lines=[]  # v1.07
            for line in config.splitlines():  # v1.07
                code,separator,comment=line.partition('//')  # v1.07
                lines.append(re.sub(r'#InCh\b','SI_1',code)+separator+comment)  # v1.07
            ws.Cells(row,M25.Config__Col).Value='\n'.join(lines)  # v1.07
            return True  # v1.07
        try:inputs=float(ws.Cells(row,M25.InCnt___Col).Value or 0)  # v1.07
        except (ValueError,TypeError):inputs=1  # v1.07
        if inputs<=0:return True  # v1.07
#         value=G00.InputBox(tr('Für die direkte Übertragung fehlt in Zeile {row} noch die Adresse oder der Schaltername. Bitte eine Adresse oder einen Schalternamen eingeben (z. B. SwitchB7).',row=row),tr('Adresse oder Schaltername'),Default='')  # v1.07  # v1.07 (entfallen)
        from vb2py.vbconstants import vbQuestion,vbYesNoCancel,vbYes,vbNo  # v1.07
        choice=X02.MsgBox(tr('Soll die Timeline über {system} gesteuert werden?\n\nJa: Adresse eingeben und Schaltertyp auswählen.\nNein: Schalternamen oder eine Variable eingeben (z. B. SwitchB7 oder SI_1 für dauerhaft aktiv).',system=M25.Page_ID),vbQuestion+vbYesNoCancel,tr('Steuerung der Timeline'))  # v1.07
        if choice not in (vbYes,vbNo):return False  # v1.07
        if choice==vbYes:  # v1.07
            message=tr('Bitte die Startadresse für {system} eingeben. Der Adressbereich wird automatisch ergänzt.',system=M25.Page_ID)  # v1.07
        else:  # v1.07
            message=tr('Bitte einen Schalternamen oder eine Variable eingeben (z. B. SwitchB7 oder SI_1 für dauerhaft aktiv).')  # v1.07
        value=G00.InputBox(message,tr('Adresse oder Schaltername'),Default='')  # v1.07
        value=str(value or '').strip()  # v1.07
        if not value:return False  # v1.07
        ws.Activate()  # v1.07
        if cell.Value is None or not str(cell.Value).strip():cell.Value=value  # v1.07
        return cell.Value is not None and bool(str(cell.Value).strip())  # v1.07

    async def on_ok(self):
        form = self.form
        if form is None:
            return
        send_after_export=form.kind == "dest" and bool(self.chk_arduino.value) and self.transfer_setup is not None  # v1.06
        exported=False  # v1.06
        target=None  # v1.07
        if form.kind == "dest":
#             form.SendToArduino_CheckBox.Value = bool(self.chk_arduino.value)  # v1.06 (entfallen)
            form.SendToArduino_CheckBox.Value = bool(self.chk_arduino.value) and not send_after_export  # v1.06
            form.GoBack_CheckBox.Value = bool(self.chk_back.value)
        prev_this = getattr(X02, "ThisWorkbook", None)

        def work():
            nonlocal exported  # v1.07
            callback=form.Callback_Proc  # v1.06
            def capture(*args):  # v1.06
#                 nonlocal exported  # v1.07  # v1.07 (entfallen)
                nonlocal exported,target  # v1.07
                if send_after_export and args and args[0]:target=self.selected_export_target()  # v1.07
                result=callback(*args) if callback else None  # v1.06
                if args and args[0]:exported=True  # v1.06
                return result  # v1.06
            if send_after_export:form.Callback_Proc=capture  # v1.06
            try:
                form.OK_Button_Click()                   # Pruefung der Zeile, Rueckruf des Patterngenerators, Symbol und Name der Zeile
                if send_after_export and exported and not form.IsActive:exported=target is not None and self.ensure_export_address(*target)  # v1.07
            finally:
                if send_after_export:form.Callback_Proc=callback  # v1.06
                self._restore(prev_this)
        try:
            await self.run_in_worker(work)
        except Exception as ex:                          # noqa: BLE001
            logger.exception("Zeilenauswahl: OK fehlgeschlagen")
            # ui.notify(f"Fehler: {ex}", type="negative")  # v1.01 (entfallen)
            ui.notify(tr('Fehler: {ex}', ex=ex), type="negative")  # v1.01
            return  # v1.06
        self.refresh_pg()
        if send_after_export and exported and not form.IsActive:  # v1.06
            await self.transfer_setup()  # v1.06
        if not form.IsActive:                            # fertig (bei einer Fehlermeldung mit Wiederholen bleibt das Band stehen)
            if form.kind == "src" or form.GoBack_CheckBox.Value:
#                 self.show_tab("patt")  # v1.07 (entfallen)
                self.show_tab(getattr(form,"web_return_tab","patt"))  # v1.07

    async def on_abort(self):
        form = self.form
        if form is None:
            return
        prev_this = getattr(X02, "ThisWorkbook", None)

        def work():
            try:
                form.Abort_Button_Click()
            finally:
                self._restore(prev_this)
        try:
            await self.run_in_worker(work)
        except Exception:                                # noqa: BLE001
            logger.exception("Zeilenauswahl: Abbrechen fehlgeschlagen")
        self.hide_form(form)
#         self.show_tab("patt")  # v1.07 (entfallen)
        self.show_tab(getattr(form,"web_return_tab","patt"))  # v1.07


# def build_banner(ctrl, show_tab, run_in_worker, refresh_pg, get_workbook):  # v1.06 (entfallen)
def build_banner(ctrl, show_tab, run_in_worker, refresh_pg, get_workbook, transfer_setup=None):  # v1.06
    """Im Behaelter des Programm Generators aufrufen (legt das Hinweisband an und meldet es am Controller an)"""
#     return ExchangeBanner(ctrl, show_tab, run_in_worker, refresh_pg, get_workbook)  # v1.06 (entfallen)
    return ExchangeBanner(ctrl, show_tab, run_in_worker, refresh_pg, get_workbook, transfer_setup=transfer_setup)  # v1.06
