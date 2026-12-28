# Datei-Version: 1.03 (2026-12-25) - timeline_cells.py
# Name: timeline_cells.py
# Path: _web/timeline_cells.py
# Version: 1.03
# Last Update: 2026-12-25
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.03 2026-12-25 moosbewohner: Zellmenüs erst bei Bedarf aufbauen; die Tabelle enthält vorher nur leere Menüanker.
#   1.02 2026-12-10 moosbewohner: LED-Farbauswahl nutzt angezeigte Dreiergruppe und Startkanal. HEX/RGB-Format des Farbdialogs einheitlich umschalten.
#   1.01 2026-12-06 moosbewohner: Grafik ohne Neuaufbau der Eingaben und Kontextmenüs aktualisieren.
#   1.00 2026-12-06 moosbewohner: Werte-Kontextmenü und RGB-Farbauswahl mit Bitstufen, Undo und Zwischenablage.
import re  # v1.00
from functools import partial  # v1.00
from nicegui import ui  # v1.00
from _web import web_dialogs  # v1.00
from _web.web_i18n import tr  # v1.00
from _web.timeline_color_dialog import show_color_dialog  # v1.02

class TimelineCellMenuMixin:  # v1.00
    def refresh_cell_visuals(self):  # v1.01
        for (channel,step),visual in getattr(self,'cell_visuals',{}).items():  # v1.01
            visual.set_content(self.pattern_visual_html(channel,step) or '')  # v1.01

    def apply_cell_changes(self, changes):  # v1.00
        self.ensure_values()  # v1.00
        changes=[(s,c,str(v).strip()) for s,c,v in changes if 0<=s<len(self.pattern.steps) and 0<=c<self.pattern.channels and self.pattern.steps[s].values[c]!=str(v).strip()]  # v1.00
        if not changes:  # v1.00
            return False  # v1.00
        self.editor_history.checkpoint(self.editor_snapshot())  # v1.00
        for step,channel,value in changes:  # v1.00
            self.pattern.steps[step].values[channel]=value  # v1.00
        self.timeline.refresh()  # v1.00
        self.result.refresh()  # v1.00
        self.history_controls.refresh()  # v1.00
        return True  # v1.00

    def apply_rgb_color(self, step, channel, color):  # v1.00
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',str(color)):  # v1.00
            raise ValueError(tr('Bitte eine gültige RGB-Farbe wählen.'))  # v1.00
#         group=self.rgb_group(channel)  # v1.02 (entfallen)
        group=self.rgb_color_group(channel)  # v1.02
        if self.pattern.hsv or group is None or not 0<=step<len(self.pattern.steps):  # v1.00
            return False  # v1.00
        maximum=(1<<self.pattern.bits)-1  # v1.00
        values=[round(int(color[i:i+2],16)*maximum/255) for i in (1,3,5)]  # v1.00
        return self.apply_cell_changes([(step,c,str(value) if value else '') for c,value in zip(group,values)])  # v1.00

    def paste_cell_text(self, step, channel, text):  # v1.00
        rows=str(text).replace('\r\n','\n').replace('\r','\n').split('\n')  # v1.00
        if len(rows)>1 and rows[-1]=='':rows.pop()  # v1.00
        return self.apply_cell_changes([(step+j,channel+i,value) for i,row in enumerate(rows) for j,value in enumerate(row.split('\t'))])  # v1.00

    async def choose_step_color(self, step, channel):  # v1.00
#         if self.pattern.hsv or self.rgb_group(channel) is None:  # v1.02 (entfallen)
        if self.pattern.hsv or self.rgb_color_group(channel) is None:  # v1.02
            return  # v1.00
        target=self.pattern.steps[step]  # v1.00
#         initial='#%02x%02x%02x'%self.rgb_at(self.rgb_group(channel),step)  # v1.02 (entfallen)
        initial='#%02x%02x%02x'%self.rgb_at(self.rgb_color_group(channel),step)  # v1.02
        with self.root:  # v1.00
#             with ui.dialog().props('persistent') as dialog,ui.card().classes('w-[420px] max-w-full'):  # v1.02  # v1.02 (entfallen)
#                 ui.label(tr('RGB-Farbe für Schritt {step}',step=step+1)).classes('text-h6')  # v1.02  # v1.02 (entfallen)
#                 color=web_dialogs.color_input(ui,label=tr('Farbe'),value=initial).classes('w-full')  # v1.02  # v1.02 (entfallen)
#                 with ui.row().classes('justify-end w-full'):  # v1.02  # v1.02 (entfallen)
#                     ui.button(tr('Abbrechen'),on_click=lambda:dialog.submit(None)).props('flat').classes('mll-cancel')  # v1.02  # v1.02 (entfallen)
#                     ui.button(tr('Übernehmen'),on_click=lambda:dialog.submit(color.value)).props('color=primary')  # v1.02  # v1.02 (entfallen)
#             chosen=await dialog  # v1.02  # v1.02 (entfallen)
#             web_dialogs.safe_delete(dialog)  # v1.02  # v1.02 (entfallen)
            chosen,self._color_format=await show_color_dialog(initial,step,getattr(self,'_color_format','RGB'))  # v1.02
            if chosen and step<len(self.pattern.steps) and self.pattern.steps[step] is target:  # v1.00
                self.apply_rgb_color(step,channel,chosen)  # v1.00

    async def cell_command(self, command, step, channel, field=None):  # v1.00
        with self.root:  # v1.00
            if not (0<=step<len(self.pattern.steps) and 0<=channel<self.pattern.channels):  # v1.00
                return  # v1.00
            if command=='edit':  # v1.00
                field.run_method('focus');field.run_method('select')  # v1.00
            elif command in ('copy','cut'):  # v1.00
                text=str(self.pattern.steps[step].values[channel])  # v1.00
                self._cell_clipboard=text  # v1.00
                ui.clipboard.write(text)  # v1.00
                if command=='cut':self.apply_cell_changes([(step,channel,'')])  # v1.00
            elif command=='paste':  # v1.00
                try:text=await ui.clipboard.read()  # v1.00
                except Exception:text=None  # v1.00
                if text is None:text=getattr(self,'_cell_clipboard',None)  # v1.00
                if text is None:  # v1.00
                    ui.notify(tr('Der Zugriff auf die Zwischenablage wurde vom Browser verweigert.'),type='warning')  # v1.00
                else:self.paste_cell_text(step,channel,text)  # v1.00
            elif command=='delete':  # v1.00
                self.apply_cell_changes([(step,channel,'')])  # v1.00
            elif command=='color':  # v1.00
                await self.choose_step_color(step,channel)  # v1.00

    def cell_context_menu(self, step, channel, field):  # v1.00
        # with ui.context_menu().props('no-focus'):  # v1.00  # v1.03 (entfallen)
        menu=ui.context_menu().props('no-focus')  # v1.03
        menu.on('before-show',lambda:self.populate_cell_context_menu(menu,step,channel,field))  # v1.03
        return menu  # v1.03

    def populate_cell_context_menu(self, menu, step, channel, field):  # v1.03
        if menu.is_deleted or list(menu.default_slot.children):return  # v1.03
        with menu:  # v1.03
            for label,shortcut,command in [('Zelle bearbeiten','F2','edit'),('Kopieren','Strg+C','copy'),('Ausschneiden','Strg+X','cut'),('Einfügen','Strg+V','paste'),('Löschen','Entf','delete')]:  # v1.00
                with ui.menu_item(on_click=partial(self.cell_command,command,step,channel,field)):  # v1.00
                    self.menu_row(tr(label),shortcut)  # v1.00
            ui.separator()  # v1.00
            item=ui.menu_item(tr('LED-Farbe wählen'),on_click=partial(self.cell_command,'color',step,channel))  # v1.00
#             if self.pattern.hsv or self.rgb_group(channel) is None:  # v1.02 (entfallen)
            if self.pattern.hsv or self.rgb_color_group(channel) is None:  # v1.02
                item.disable()  # v1.00
                item.tooltip(tr('Die Farbauswahl benötigt vollständige RGB-Kanäle ohne HSV-Modus.'))  # v1.00
