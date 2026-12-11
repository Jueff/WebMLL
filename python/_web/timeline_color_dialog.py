# Datei-Version: 1.00 (2026-12-10) - timeline_color_dialog.py
# Name: timeline_color_dialog.py
# Path: _web/timeline_color_dialog.py
# Version: 1.00
# Last Update: 2026-12-10
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-10 moosbewohner: Gemeinsames HEX/RGB-Format für Titel, Farbeingabe und Farbwähler.
import re  # v1.00
from dataclasses import dataclass  # v1.00
from nicegui import ui  # v1.00
from _web.web_i18n import tr  # v1.00
from _web.web_dialogs import safe_delete  # v1.00

COLOR_ERROR = 'Bitte eine HEX-Farbe (#RRGGBB) oder RGB-Werte (0 bis 255) im gewählten Format eingeben.'  # v1.00

@dataclass  # v1.00
class ColorValue:  # v1.00
    hex: str  # v1.00
    mode: str = 'RGB'  # v1.00

    def __post_init__(self):  # v1.00
        self.hex = self.parse(self.hex, 'HEX')  # v1.00
        if self.mode not in ('HEX', 'RGB'):raise ValueError(COLOR_ERROR)  # v1.00

    @staticmethod  # v1.00
    def parse(text, mode):  # v1.00
        text = str(text or '').strip()  # v1.00
        if mode == 'HEX':  # v1.00
            if re.fullmatch(r'#[0-9a-fA-F]{3}', text):text = '#' + ''.join(c*2 for c in text[1:])  # v1.00
            if re.fullmatch(r'#[0-9a-fA-F]{6}', text):return text.upper()  # v1.00
        elif mode == 'RGB':  # v1.00
            match = re.fullmatch(r'(?:rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)|(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3}))', text, re.I)  # v1.00
            if match:  # v1.00
                values = tuple(int(c) for c in match.groups() if c is not None)  # v1.00
                if all(0 <= c <= 255 for c in values):return '#%02X%02X%02X' % values  # v1.00
        raise ValueError(COLOR_ERROR)  # v1.00

    @property  # v1.00
    def rgb(self):  # v1.00
        return tuple(int(self.hex[i:i+2],16) for i in (1,3,5))  # v1.00

    @property  # v1.00
    def text(self):  # v1.00
        return self.hex if self.mode == 'HEX' else 'rgb(%d,%d,%d)' % self.rgb  # v1.00

    def update(self, text):  # v1.00
        self.hex = self.parse(text, self.mode)  # v1.00

    def switch(self, mode, text):  # v1.00
        if mode not in ('HEX','RGB'):raise ValueError(COLOR_ERROR)  # v1.00
        self.update(text)  # v1.00
        self.mode = mode  # v1.00

async def show_color_dialog(initial, step, mode='RGB', designation=False):  # v1.00
    model = ColorValue(initial, mode)  # v1.00
    syncing = False  # v1.00

    def title_text():  # v1.00
        if designation:return tr('Farbe setzen')+' · '+model.mode  # v1.00
        return tr('HEX-Farbe für Schritt {step}' if model.mode == 'HEX' else 'RGB-Farbe für Schritt {step}', step=step+1)  # v1.00

    def validate():  # v1.00
        try:model.update(field.value)  # v1.00
        except ValueError:  # v1.00
            error.set_text(tr(COLOR_ERROR));error.set_visibility(True);apply.disable()  # v1.00
            return False  # v1.00
        error.set_visibility(False);apply.enable()  # v1.00
        red,green,blue=model.rgb  # v1.00
        foreground='#000000' if (299*red+587*green+114*blue)>=128000 else '#FFFFFF'  # v1.00
        field.props(f'input-style="background-color:{model.hex};color:{foreground};padding-left:6px"')  # v1.00
        field.picker.set_color(model.text)  # v1.00
        return True  # v1.00

    def changed(_=None):  # v1.00
        if not syncing:validate()  # v1.00

    def switch_format(event):  # v1.00
        nonlocal syncing  # v1.00
        if syncing:return  # v1.00
        if not validate():  # v1.00
            syncing=True  # v1.00
            try:selector.set_value(model.mode)  # v1.00
            finally:syncing=False  # v1.00
            return  # v1.00
        syncing=True  # v1.00
        try:  # v1.00
            model.switch(event.value,field.value)  # v1.00
            title.set_text(title_text());field.set_label(tr('HEX-Farbe' if model.mode=='HEX' else 'RGB-Farbe'))  # v1.00
            field.picker.q_color.props(f'format-model={model.mode.lower()} no-header-tabs')  # v1.00
            field.set_value(model.text);field.picker.set_color(model.text)  # v1.00
        finally:syncing=False  # v1.00

    def submit():  # v1.00
        if validate():dialog.submit(model.hex)  # v1.00

    with ui.dialog().props('persistent') as dialog, ui.card().classes('w-[460px] max-w-full'):  # v1.00
        title=ui.label(title_text()).classes('text-h6')  # v1.00
        with ui.row().classes('items-center gap-3'):  # v1.00
            ui.label(tr('Farbformat'))  # v1.00
            selector=ui.toggle(['HEX','RGB'],value=model.mode,on_change=switch_format).props('no-caps')  # v1.00
        field=ui.color_input(label=tr('HEX-Farbe' if model.mode=='HEX' else 'RGB-Farbe'),value=model.text,on_change=changed).classes('w-full')  # v1.00
        field.picker.props('anchor="top right" self="top left"')  # v1.00
        field.picker.q_color.props(f'format-model={model.mode.lower()} no-header-tabs')  # v1.00
        error=ui.label('').classes('text-negative text-sm');error.set_visibility(False)  # v1.00
        with ui.row().classes('justify-end w-full'):  # v1.00
            ui.button(tr('Abbrechen'),on_click=lambda:dialog.submit(None)).props('flat').classes('mll-cancel')  # v1.00
            apply=ui.button(tr('Übernehmen'),on_click=submit).props('color=primary')  # v1.00
        validate()  # v1.00
    chosen=await dialog  # v1.00
    safe_delete(dialog)  # v1.00
    return chosen,model.mode  # v1.00
