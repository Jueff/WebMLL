# Datei-Version: 1.02 (2026-12-11) - timeline_tabs.py
# Name: timeline_tabs.py
# Path: _web/timeline_tabs.py
# Version: 1.02
# Last Update: 2026-12-11
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.02 2026-12-11 moosbewohner: Leere Timeline ohne gespeicherte Darstellungs-Ausnahmen anlegen.
#   1.01 2026-12-10 moosbewohner: Leere Timeline aus Originalvorlage ohne Dauer-/Goto-Daten erzeugen. Eigene Kopien erben keine Löschkennzeichnung geladener Beispiele.
#   1.00 2026-12-04 moosbewohner: Originale Reitermenüs und Arbeitsmappenfunktionen für Timeline verwenden.
from copy import deepcopy  # v1.00
from nicegui import ui  # v1.00
from _web import web_sheet_tabs as WT  # v1.00
from _web.web_i18n import tr  # v1.00

LABELS={  # v1.00
    'Tabelle verstecken':'Timeline verstecken',  # v1.00
    'Versteckte Tabellen …':'Versteckte Timelines …',  # v1.00
    'Versteckte Tabellen':'Versteckte Timelines',  # v1.00
    'Mindestens eine Tabelle muss sichtbar bleiben.':'Mindestens eine Timeline muss sichtbar bleiben.',  # v1.00
    'Es gibt keine versteckten Tabellen.':'Es gibt keine versteckten Timelines.',  # v1.00
    'Angehakte Tabellen werden wieder eingeblendet.':'Angehakte Timelines werden wieder eingeblendet.',  # v1.00
    'Nur eigene Blätter (Kopien) lassen sich umbenennen.':'Nur eigene Timelines lassen sich umbenennen.',  # v1.00
    'Nur Datenblätter lassen sich duplizieren.':'Nur Timelines lassen sich duplizieren.',  # v1.00
}  # v1.00

def reserved_names():  # v1.00
    from headless.headless_pattgen import NON_DATA_SHEETS  # v1.00
    return NON_DATA_SHEETS  # v1.00

def create_empty_timeline(page,name):  # v1.01
    import pattgen.M08_Load_Sheet_Data as M08  # v1.01
    from _web.timeline_bridge import MAX_STEPS  # v1.01
    names=[sh.Name for sh in page.workbook.sheets]  # v1.01
    clean,error=WT.validate_sheet_name(name,names,reserved=reserved_names())  # v1.01
    if error:raise ValueError(error)  # v1.01
    with page.activated():  # v1.01
        M08.Create_New_Sheet(clean)  # v1.01
        target=page.find_sheet(clean)  # v1.01
        page.use(target)  # v1.01
        from ExcelAPI import XLA_Application as X02  # v1.01
        events=X02.Application.EnableEvents  # v1.01
        X02.Application.EnableEvents=False  # v1.01
        try:  # v1.01
            for column in range(6,6+MAX_STEPS):  # v1.01
                target.Cells(28,column).Value=''  # v1.01
                target.Cells(47,column).Value=''  # v1.01
            target.Cells(13,5).Value=''  # v1.01
            target.Cells(22,5).Value=clean  # v1.01
        finally:X02.Application.EnableEvents=events  # v1.01
        page.attach_controls()  # v1.01
        page.sync_pictures(target)  # v1.01
        target.persistent_controls_dict.pop('timeline_rgb_shared_leds',None)  # v1.02
        target.persistent_controls_dict.pop('timeline_rgb_separate_leds',None)  # v1.02
        target.sheet_was_modified(None)  # v1.01
        return target  # v1.01

def duplicate_timeline(page, source, name):  # v1.00
    names=[s.Name for s in page.workbook.sheets]  # v1.00
    clean,error=WT.validate_sheet_name(name,names,reserved=reserved_names())  # v1.00
    if error:  # v1.00
        raise ValueError(error)  # v1.00
    source.Copy(clean,After=source.Name,copydata=True)  # v1.00
    target=page.find_sheet(clean)  # v1.00
    target.setData(deepcopy(source.getData()),copyshapes=True)  # v1.00
    controls=deepcopy(getattr(target,'persistent_controls_dict',None) or {})  # v1.01
    controls.pop('loaded_example',None)  # v1.01
    target.persistent_controls_dict=target.tksheet.persistent_controls_dict=controls  # v1.01
    target.set_tab_color(getattr(source,'tab_color',''))  # v1.00
    target.user_hidden=False  # v1.00
    target.Visible=True  # v1.00
    page.attach_controls()  # v1.00
    page.sync_pictures(target)  # v1.00
    target.sheet_was_modified(None)  # v1.00
    return target  # v1.00

class TimelineTabsMixin:  # v1.00
    def visible_names(self):  # v1.00
        names=super().visible_names()  # v1.00
        return [n for n in names if not getattr(self.page.find_sheet(n),'user_hidden',False)]  # v1.00

    def hidden_timeline_names(self):  # v1.00
        return [w.Name for w in self.page.workbook.sheets if w.Name in self.timeline_names() and getattr(w,'user_hidden',False)]  # v1.00

    def shown_timeline_names(self):  # v1.00
        return [n for n in self.visible_names() if n in self.timeline_names()]  # v1.00

    def rebuild_tabs(self):  # v1.00
        self._tabs_guard=True  # v1.00
        try:  # v1.00
            shown=self.shown_timeline_names()  # v1.00
            if self.ws.Name not in shown and shown:  # v1.00
                self.ws=self.page.find_sheet(shown[0])  # v1.00
            self.sheet_tabs.clear()  # v1.00
            names=self.visible_names()  # v1.00
            with self.sheet_tabs:  # v1.00
                for i,name in enumerate(names):  # v1.00
                    ws=self.page.find_sheet(name)  # v1.00
                    valid=name in self.timeline_names()  # v1.00
                    callbacks={'rename':self.tab_rename,'duplicate':self.tab_duplicate,'step':self.tab_step,'color':self.tab_color,'color_custom':self.tab_custom_color,'hide':self.tab_hide,'show_hidden':self.tab_show_hidden,'hidden_count':lambda:len(self.hidden_timeline_names()),'can_hide':lambda v=valid:v and len(self.shown_timeline_names())>1,'labels':LABELS}  # v1.00
                    WT.build_tab(ui,name,getattr(ws,'tab_color',''),valid and name not in reserved_names(),valid,valid and i>0,valid and i<len(names)-1,callbacks)  # v1.00
            self.sheet_tabs.set_value(self.ws.Name)  # v1.00
        finally:  # v1.00
            self._tabs_guard=False  # v1.00

    async def tab_rename(self,name):  # v1.00
        if self.busy or name in reserved_names() or name not in self.timeline_names():  # v1.00
            return  # v1.00
        target=self.page.find_sheet(name)  # v1.00
        check=lambda value:WT.validate_sheet_name(value,[s.Name for s in self.page.workbook.sheets],current=name,reserved=reserved_names())  # v1.00
        new=await WT.ask_name(ui,tr('Timeline umbenennen'),tr('Neuer Name der Timeline'),name,check)  # v1.00
        if not new or new==name:  # v1.00
            return  # v1.00
        def apply(ws):  # v1.00
            if target not in self.page.workbook.sheets or target.Name!=name:  # v1.00
                return  # v1.00
            clean,error=check(new)  # v1.00
            if error:  # v1.00
                raise ValueError(error)  # v1.00
            target.rename_sheet(clean)  # v1.00
            target.sheet_was_modified(None)  # v1.00
        await self.action(apply)  # v1.00

    async def tab_duplicate(self,name):  # v1.00
        if self.busy or name not in self.timeline_names():  # v1.00
            return  # v1.00
        source=self.page.find_sheet(name)  # v1.00
        check=lambda value:WT.validate_sheet_name(value,[s.Name for s in self.page.workbook.sheets],reserved=reserved_names())  # v1.00
        new=await WT.ask_name(ui,tr('Timeline duplizieren'),tr('Name der Kopie'),WT.unique_name(name,[s.Name for s in self.page.workbook.sheets]),check)  # v1.00
        if not new:  # v1.00
            return  # v1.00
        result={}  # v1.00
        def apply(ws):  # v1.00
            if source in self.page.workbook.sheets:  # v1.00
                result['sheet']=duplicate_timeline(self.page,source,new)  # v1.00
        if await self.action(apply,refresh='never') and result.get('sheet') is not None:  # v1.00
            await self.goto_sheet(result['sheet'])  # v1.00

    async def tab_step(self,name,step):  # v1.00
        if self.busy or name not in self.timeline_names():  # v1.00
            return  # v1.00
        def apply(ws):  # v1.00
            order=WT.plan_step([s.Name for s in self.page.workbook.sheets],self.visible_names(),name,step)  # v1.00
            if order:  # v1.00
                self.page.workbook.reorder_sheets(order)  # v1.00
                self.page.find_sheet(name).sheet_was_modified(None)  # v1.00
        await self.action(apply)  # v1.00

    async def tab_color(self,name,color):  # v1.00
        if self.busy or name not in self.timeline_names():  # v1.00
            return  # v1.00
        def apply(ws):  # v1.00
            target=self.page.find_sheet(name)  # v1.00
            if target is not None:  # v1.00
                target.set_tab_color(color)  # v1.00
                target.sheet_was_modified(None)  # v1.00
        await self.action(apply)  # v1.00

    async def tab_custom_color(self,name):  # v1.00
        target=self.page.find_sheet(name)  # v1.00
        if self.busy or target is None or name not in self.timeline_names():  # v1.00
            return  # v1.00
        color=await WT.ask_color(ui,tr('Reiterfarbe'),getattr(target,'tab_color',''))  # v1.00
        if color is not None:  # v1.00
            await self.tab_color(name,color)  # v1.00

    async def tab_hide(self,name):  # v1.00
        if self.busy or name not in self.shown_timeline_names() or len(self.shown_timeline_names())<2:  # v1.00
            return  # v1.00
        target=self.page.find_sheet(name)  # v1.00
        remaining=[n for n in self.shown_timeline_names() if n!=name]  # v1.00
        if await self.action(lambda ws:(setattr(target,'user_hidden',True),target.sheet_was_modified(None)),refresh='never'):  # v1.00
            await self.goto_sheet(self.page.find_sheet(remaining[0]) if self.ws is target else self.ws)  # v1.00

    def tab_show_hidden(self):  # v1.00
        def apply(names):  # v1.00
            if self.busy:  # v1.00
                return  # v1.00
            for name in names:  # v1.00
                target=self.page.find_sheet(name)  # v1.00
                if target is not None and name in self.timeline_names():  # v1.00
                    target.user_hidden=False  # v1.00
                    target.sheet_was_modified(None)  # v1.00
            self.rebuild_tabs()  # v1.00
        WT.show_hidden_dialog(ui,self.hidden_timeline_names(),apply,labels=LABELS)  # v1.00
