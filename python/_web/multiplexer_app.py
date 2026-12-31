# Datei-Version: 1.02 (2026-12-28) - multiplexer_app.py
# Name: multiplexer_app.py
# Path: _web/multiplexer_app.py
# Version: 1.02
# Last Update: 2026-12-28
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Issue 450: Meldung zur Bibliothek wird übersetzt. Zeilen mit '# v1.02'
#   1.01 2026-12-26 moosbewohner: Gemeinsame Ladeanzeige für Werkzeuge und Import; Dateiauswertung ohne blockierte Oberfläche.
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
from __future__ import annotations  # v1.00

import argparse  # v1.00
import os  # v1.00
import sys  # v1.00
import asyncio  # v1.00
import copy  # v1.00
import io  # v1.00
import json  # v1.00
import random  # v1.00
import time  # v1.00
import zipfile  # v1.00
from pathlib import Path  # v1.00

from nicegui import app, ui  # v1.00
from multiplexer_core import (Group, Option, ValidationError, decode_text,
                             generate_code, parse_pattern, patterns_from_pcf, read_ini,
                             save_atomic, time_ms, write_ini)  # v1.00

from headless import headless_multiplexer as STUDIO  # v1.00
from _web.web_i18n import tr  # v1.00
from _web.web_busy import busy,busy_action  # v1.01
import userdata  # v1.00
DATA = Path(userdata.data_dir()) / 'Multiplexer-Editor' / 'Multiplexer.ini'  # v1.00
CSS = '''
.mux-editor { padding:14px; background:#f6f7f9; color:#202327; font-family:Arial,sans-serif; }

.mux-editor .workspace { width:100%; max-width:1650px; margin:auto; gap:16px; }
.mux-editor .toolbar { align-items:center; gap:7px; flex-wrap:wrap; }
.mux-editor .tool { background:#eef3f7!important; color:#172d40!important; border:1px solid #cbd5df;
 border-radius:7px; box-shadow:none; width:112px; height:104px; padding:6px; /* v1.00 */ }
.mux-editor .tool .q-btn__content { flex-direction:column; gap:3px; font-size:11px; line-height:13px; }
.mux-editor .tool img { object-fit:contain; }
.mux-editor .settings { display:grid; grid-template-columns: minmax(260px,1.3fr) repeat(3,minmax(210px,1fr)); gap:10px; width:100%; }
.mux-editor .cardx { background:white; border:1px solid #9fa4aa; border-radius:8px; padding:12px;
 box-shadow:0 2px 3px #00000017; gap:9px; }
.mux-editor .heading { font-size:14px; font-weight:700; }
.mux-editor .q-field--dense .q-field__control { min-height:40px; }
.mux-editor .q-field__label { font-size:12px; }
.mux-editor .bluehead { display:grid; grid-template-columns:45px 48px minmax(170px,1fr) 115px 215px;
 width:100%; background:#1976c9; color:white; font-weight:700; font-size:13px; padding:9px 8px; }
.mux-editor .optionrow { display:grid; grid-template-columns:45px 48px minmax(170px,1fr) 115px 215px;
 width:100%; align-items:center; min-height:58px; border-bottom:1px solid #b4bcc4; padding:4px 8px; background:white; }
.mux-editor .optionrow:nth-child(odd) { background:#f8fafc; }
.mux-editor .optionrow.active { background:#e2f0ff; box-shadow:inset 4px 0 #1976c9; }
.mux-editor .optionname { font-weight:600; font-size:13px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.mux-editor .muted { color:#6b7480; font-size:12px; }
.mux-editor .tablebox { width:100%; border:1px solid #aeb8c2; overflow-x:auto; }
.mux-editor .tablebox>div { min-width:720px; }
.mux-editor .preview { background:white; width:100%; border:1px solid #b0b8c2; padding:14px; min-height:175px; }
.mux-editor .led { width:42px; height:42px; border-radius:50%; background:#15191e; border:2px solid #697b8c;
 box-shadow:inset 0 0 6px #0008; }
.mux-editor .led-label { font-size:11px; color:#526575; text-align:center; }
.mux-editor .tabbar { background:#c5d3e2; border-top:2px solid #8198b0; width:100%; padding:0; gap:0; }
.mux-editor .tab { border-right:1px solid #879eb4; border-radius:0; text-transform:none; }
.mux-editor .tab.selected { background:white!important; color:#0064be; border-bottom:3px solid #1976c9; }
.mux-editor .stepbox { min-width:30px; text-align:center; background:#edf2f7; border:1px solid #b3bfca; padding:4px; font-size:11px; }
.mux-editor .stepbox.current { background:#1976c9; color:white; }
@media(max-width:1100px) { .mux-editor .settings { grid-template-columns:repeat(2,minmax(240px,1fr)); } }
@media(max-width:570px) { .mux-editor .settings { grid-template-columns:1fr; } }
'''  # v1.00


def multiplexer_name(value):  # v1.00
    return 'Multiplexer_' + str(value or '').strip().removeprefix('Multiplexer_').strip()  # v1.00


class Editor:  # v1.00
    def __init__(self, to_generator, sheets=None):  # v1.00
        self.sheets = sheets  # v1.00
        self.to_generator = to_generator  # v1.00
        state = {}  # v1.00
        try:  # v1.00
            state = STUDIO.load_editor_state(DATA)  # v1.00
            self.groups = state["groups"]  # v1.00
        except Exception as e:  # v1.00
            self.persistence_blocked = True  # v1.00: Fehlerhafte Datei nicht mit einem leeren Arbeitsstand überschreiben.
            self.groups = [Group()]  # v1.00
            ui.notify(tr('Gespeicherte Datei nicht geladen: {error}', error=tr(str(e))), type='negative')  # v1.00
        self.excel_preview = True  # v1.00
        self.library = []  # v1.00
        library_file = DATA.parent/'Bibliothek.json'  # v1.00
        if state.get("library") is not None:  # v1.00
            self.library = [parse_pattern(p["code"], p["name"], p.get("colors", [])) for p in state["library"]]  # v1.00
        elif library_file.exists():  # v1.00
            try:  # v1.00
                self.library = [parse_pattern(p['code'], p['name'], p.get('colors', []))
                                for p in json.loads(library_file.read_text(encoding='utf-8'))]  # v1.00
            except Exception as e:  # v1.00
                # ui.notify(f'Bibliothek nicht geladen: {e}', type='warning')  # v1.00  # v1.02 (entfallen)
                ui.notify(tr('Bibliothek nicht geladen: {error}', error=tr(str(e))), type='warning')  # v1.00  # v1.02
        self.index, self.dirty = state.get("index", 0), False  # v1.00
        self.running, self.single = False, None  # v1.00
        self.play_buttons = {}  # v1.00
        self.registry_edit = set()  # v1.00
        self.slot, self.started, self.deadline, self.last_step = None, 0.0, 0.0, -1  # v1.00
        self.decoded = {}  # v1.00
        self.dots, self.stepboxes = [], []  # v1.00
        self.client = ui.context.client  # v1.00
        self.view = ui.column().classes('workspace')  # v1.00
        self.render()  # v1.00
        self.timer = ui.timer(0.06, self.tick)  # v1.00
        self.client.on_disconnect(self.disconnect)  # v1.00
        self.autosave_timer = ui.timer(1.0, self.persist_working_state)  # v1.00
        self.persist_working_state()  # v1.00

    def persist_working_state(self):  # v1.00
        if getattr(self, "persistence_blocked", False):  # v1.00
            return False  # v1.00
        try:  # v1.00
            library = [{'name': p.name, 'code': p.code, 'colors': p.colors} for p in getattr(self, 'library', [])]  # v1.00
            from dataclasses import asdict  # v1.00
            signature = json.dumps({'groups': [asdict(g) for g in self.groups], 'index': self.index, 'library': library}, ensure_ascii=False, sort_keys=True)  # v1.00
            if getattr(self, '_last_persisted_state', None) == signature:  # v1.00
                return True  # v1.00: Unveränderte Browser dürfen neuere Änderungen anderer Fenster nicht überschreiben.
            STUDIO.save_editor_state(self.groups, self.index, library)  # v1.00
            self._last_persisted_state = signature  # v1.00
            return True  # v1.00
        except (OSError, ValueError, TypeError) as error:  # v1.00
            import logging  # v1.00
            logging.getLogger(__name__).exception('Multiplexer-Arbeitsstand konnte nicht gespeichert werden')  # v1.00
            self.status.set_text(tr(str(error)))  # v1.00
            return False  # v1.00

    def disconnect(self):  # v1.00
        self.persist_working_state()  # v1.00
        self.stop()  # v1.00

    @property  # v1.00
    def group(self):  # v1.00
        return self.groups[self.index]  # v1.00

    def safe(self, fn):  # v1.00
        try:  # v1.00
            return fn()  # v1.00
        except (ValidationError, OSError, UnicodeError, ValueError) as e:  # v1.00
            ui.notify(tr(str(e)), type='negative', timeout=7000)  # v1.00
            return None  # v1.00

    def changed(self, attr, value):  # v1.00
        self.stop()  # v1.00
        if attr == 'name' and self.group.name in getattr(self, 'registry_edit', set()):  # v1.00
            self.registry_edit.discard(self.group.name)  # v1.00
            self.registry_edit.add(value)  # v1.00
        setattr(self.group, attr, value)  # v1.00
        self.dirty = True  # v1.00
        self.persist_working_state()  # v1.00
        self.status.set_text(tr('Ungespeicherte Änderungen'))  # v1.00
        self.result.refresh()  # v1.00
        if attr == 'name':  # v1.00
            self.group_tabs[self.index].set_text(value.removeprefix('Multiplexer_'))  # v1.00
        if attr in ('led_type', 'leds'):  # v1.00  # v1.00
            self.preview.refresh()  # v1.00

    def number(self, attr, event):  # v1.00
        if event.value is not None:  # v1.00
            self.changed(attr, int(event.value))  # v1.00

    def edit_time(self, attr, event):  # v1.00
        try:  # v1.00
            value = time_ms(event.sender.value)  # v1.00
        except ValidationError as error:  # v1.00
            self.time_errors[attr] = str(error)  # v1.00
            event.sender.props('error').update()  # v1.00
            self.status.set_text(tr(str(error)))  # v1.00
            return  # v1.00
        self.time_errors.pop(attr, None)  # v1.00
        event.sender.props(remove='error').update()  # v1.00
        self.changed(attr, value)  # v1.00

    def require_valid_fields(self):  # v1.00
        if self.time_errors:  # v1.00
            raise ValidationError(next(iter(self.time_errors.values())))  # v1.00

    def name_input(self, value, on_change=None):  # v1.00
        field = ui.input(tr('Multiplexer-Name'), value=value.removeprefix('Multiplexer_')).props('prefix=Multiplexer_ outlined dense').classes('w-full')  # v1.00
        if on_change is not None:  # v1.00
            field.on_value_change(lambda event: on_change(multiplexer_name(event.value)))  # v1.00
        return field  # v1.00

    def tool(self, text, image, callback):  # v1.00
        with ui.button(on_click=busy_action(self,callback), color='white').props(f'no-caps text-color=blue-grey-10 aria-label="{text}"').classes('tool') as button:  # v1.01
            picture = ui.image(f'/mux-icons/{image}').style('width:44px;height:44px;').props('fit=contain')  # v1.00
            label = ui.label(text)  # v1.00
        return button, picture, label  # v1.00

    def option_button(self, image, label, callback, enabled=True):  # v1.00
        with ui.button(on_click=callback).props(f'flat dense round aria-label="{tr(label)}"').tooltip(tr(label)).set_enabled(enabled) as button:  # v1.00
            picture = ui.image(f'/mux-icons/{image}').style('width:22px;height:22px').props('fit=contain')  # v1.00
        return button, picture  # v1.00

    def render(self):  # v1.00
        self.view.clear()  # v1.00
        self.time_errors = {}  # v1.00
        visible = self.visible_group_indices()  # v1.00
        if not visible:  # v1.00
            self.groups[0].extra['Editor_Hidden'] = '0'  # v1.00
            visible = [0]  # v1.00
        if self.index not in visible:  # v1.00
            self.index = visible[0]  # v1.00
        g = self.group  # v1.00
        with self.view:  # v1.00
            with ui.row().classes('w-full items-center justify-between'):  # v1.00
                with ui.row().classes('items-center gap-3'):  # v1.00
                    ui.label(tr('Multiplexer')).classes('text-h5 font-bold')  # v1.00
                self.status = ui.label('Ungespeicherte Änderungen' if self.dirty else 'Bereit').classes('muted')  # v1.00
            with ui.row().classes('toolbar'):  # v1.00
                if self.sheets:  # v1.00
                    self.tool(tr('Timeline-Blätter auswählen'), 'Mux_select.svg', self.pick_sheets)  # v1.00
                self.tool(tr('Timeline laden'), 'Timeline_import.png', self.import_dialog)  # v1.00
                self.tool(tr('Neue Gruppe'), 'Timeline_new.png', self.new_group)  # v1.00
                self.tool(tr('Gruppe löschen'), 'Timeline_delete.png', self.delete_group)  # v1.00
                if STUDIO is not None:  # v1.00
                    self.tool(tr('An Studio senden'), 'Timeline_send.png', self.send_dialog)  # v1.00
                self.play_control = self.tool(tr('Simulieren'), 'Timeline_simulate.png', self.toggle)  # v1.00
                self.tool(tr('Gespeicherte Multiplexer'), 'Mux_manage.svg', self.manage_saved)  # v1.00
                self.tool(tr('Speichern'), 'Mux_save.svg', self.save)  # v1.00
                self.tool(tr('Import / Export'), 'Mux_import_export.svg', self.files_dialog)  # v1.00
            with ui.element('div').classes('settings'):  # v1.00
                with ui.column().classes('cardx'):  # v1.00
                    ui.label(tr('Bezeichnung')).classes('heading')  # v1.00
                    self.name_input(g.name, lambda value: self.changed('name', value))  # v1.00
                    ui.input(tr('Beschreibung'), value=g.description,
                             on_change=lambda e: self.changed('description', e.value or '')).props('outlined dense').classes('w-full')  # v1.00
                with ui.column().classes('cardx'):  # v1.00
                    ui.label(tr('LED-Gruppe')).classes('heading')  # v1.00
                    ui.select({'RGB LEDs': 'RGB-LEDs', 'Single LEDs': 'Einzel-LEDs'}, value=g.led_type, label='LED-Typ',
                              on_change=lambda e: self.changed('led_type', e.value)).props('outlined dense').classes('w-full')  # v1.00
                    with ui.row().classes('w-full no-wrap gap-2'):  # v1.00
                        ui.number(tr('LEDs je Gruppe'), value=g.leds, min=1, max=255, step=1,
                                  on_change=lambda e: self.number('leds', e)).props('outlined dense').classes('w-1/2')  # v1.00
                        ui.number(tr('Synchrone Gruppen'), value=g.repeats, min=1, max=50, step=1,  # v1.00
                                  on_change=lambda e: self.number('repeats', e)).props('outlined dense').classes('w-1/2').tooltip(tr('Wiederholt denselben Ablauf auf weiteren LED-Blöcken.'))  # v1.00
                with ui.column().classes('cardx'):  # v1.00
                    ui.label(tr('Helligkeit und Wechsel')).classes('heading')  # v1.00
                    ui.number(tr('Maximale Helligkeit'), value=g.brightness, min=0, max=255, step=1,
                              on_change=lambda e: self.number('brightness', e)).props('outlined dense').classes('w-full')  # v1.00
                    ui.select(['sequenziell', 'zufällig'], value=g.mode, label='Musterwechsel',
                              on_change=lambda e: self.changed('mode', e.value)).props('outlined dense').classes('w-full')  # v1.00
                with ui.column().classes('cardx'):  # v1.00
                    ui.label(tr('Umschaltzeiten')).classes('heading')  # v1.00
                    for attr, title in [('min_ms', 'Minimale Zeit'), ('max_ms', 'Maximale Zeit')]:  # v1.00
                        field = ui.input(title, value=f'{getattr(g, attr)} ms').props('outlined dense').classes('w-full')  # v1.00
                        field.on_value_change(lambda e, a=attr: self.edit_time(a, e))  # v1.00
                        field.on('keydown.enter', js_handler='event => event.target.blur()')  # v1.00
            with ui.element('div').classes('tablebox'):  # v1.00
                with ui.element('div').classes('bluehead'):  # v1.00
                    for text in ['Nr.', 'Aktiv', 'Timeline / Muster', 'Kanäle', 'Aktionen']:  # v1.00
                        ui.label(text)  # v1.00
                self.rows()  # v1.00
            self.preview()  # v1.00
            self.result()  # v1.00
            with ui.row().classes('tabbar'):  # v1.00
                self.group_tabs = {}  # v1.00
                for position,i in enumerate(visible):  # v1.00
                    group = self.groups[i]  # v1.00
                    tab = ui.button(group.name.removeprefix('Multiplexer_'), on_click=lambda i=i: self.switch(i)).props('flat no-caps').classes('tab selected' if i == self.index else 'tab')  # v1.00
                    self.group_tabs[i] = tab  # v1.00
                    from _web import web_sheet_tabs as WT  # v1.00
                    color = WT.normalize_color(group.extra.get('Editor_TabColor', ''))  # v1.00
                    if color:  # v1.00
                        tab.style(f'background:{color}!important;color:{WT.text_color(color)}!important')  # v1.00
                    with tab:  # v1.00
                        self.group_context_menu(group, position, len(visible))  # v1.00
            ui.label(tr('Die Vorschau zeigt eine Gruppe. Vervielfachte Gruppen laufen synchron. A-/X-Übergänge werden vereinfacht simuliert; keine Verbindung zu einer LichtMaschine.')).classes('muted')  # v1.00

    @ui.refreshable  # v1.00
    def rows(self):  # v1.00
        self.play_buttons = {}  # v1.00
        for i, option in enumerate(self.group.options):  # v1.00
            with ui.element('div').classes('optionrow').props(f'data-slot="{i}"'):  # v1.00
                ui.label(str(i+1)).classes('font-bold')  # v1.00
                ui.checkbox(value=option.selected if option.code else False, on_change=lambda e, i=i: self.select(i, e.value)).set_enabled(bool(option.code))  # v1.00
                with ui.column().classes('gap-0'):  # v1.00
                    ui.label(option.name if option.code else 'Noch kein Muster').classes('optionname')  # v1.00
                    ui.label(self.details(option)).classes('muted')  # v1.00
                try:  # v1.00
                    p = option.pattern() if option.code else None  # v1.00
                    ui.label(f'{p.channels} · {"RGB"[p.start]}' if p else '–').classes('text-xs')  # v1.00
                except ValidationError:  # v1.00
                    ui.label(tr('Ungültig')).classes('text-red-8')  # v1.00
                with ui.row().classes('gap-0 items-center no-wrap'):  # v1.00
                    self.option_button('Mux_edit.svg' if option.code else 'Mux_add.svg', 'Muster bearbeiten / hinzufügen', lambda i=i: self.edit_option(i))  # v1.00
                    self.play_buttons[i] = self.option_button('Mux_play.svg', 'Dieses Muster testen', lambda i=i: self.toggle(i), bool(option.code))  # v1.00
                    self.option_button('Mux_up.svg', 'Nach oben', lambda i=i: self.move(i, -1), i > 0)  # v1.00
                    self.option_button('Mux_down.svg', 'Nach unten', lambda i=i: self.move(i, 1), i < 7)  # v1.00
                    self.option_button('Mux_clear.svg', 'Muster entfernen', lambda i=i: self.clear(i), bool(option.code))  # v1.00

    def details(self, option):  # v1.00
        if not option.code:  # v1.00
            return 'Über + einfügen oder eine Datei importieren'  # v1.00
        try:  # v1.00
            p = option.pattern()  # v1.00
            return tr('{steps} Schritte · {bits} Bit · {transition}', steps=len(p.values), bits=p.bits, transition=tr('weicher Übergang') if p.fades else tr('direkt'))  # v1.00
        except ValidationError as e:  # v1.00
            return str(e)  # v1.00

    @ui.refreshable  # v1.00
    def preview(self):  # v1.00
        self.dots, self.stepboxes = [], []  # v1.00
        with ui.column().classes('preview gap-3'):  # v1.00
            with ui.row().classes('w-full items-center justify-between'):  # v1.00
                ui.label(tr('LED-Vorschau')).classes('heading')  # v1.00
                ui.switch(tr('Dunkle LEDs wie in Excel aufhellen')).bind_value(self, 'excel_preview')  # v1.00
                self.play_label = ui.label(tr('Gestoppt')).classes('text-blue-8 text-sm')  # v1.00
            with ui.row().classes('items-start gap-5'):  # v1.00
                for i in range(min(self.group.leds, 80)):  # v1.00
                    with ui.column().classes('items-center gap-1'):  # v1.00
                        self.dots.append(ui.element('div').classes('led').props(f'data-led="{i}"'))  # v1.00
                        ui.label(str(i+1)).classes('led-label')  # v1.00
            if self.group.leds > 80:  # v1.00
                ui.label(tr('Es werden die ersten 80 LEDs angezeigt.')).classes('muted')  # v1.00
            self.rgb_dots = []  # v1.00
            if self.group.led_type == 'Single LEDs' and self.group.leds % 3 == 0:  # v1.00
                with ui.column().classes('gap-1 w-full') as self.rgb_row:  # v1.00
                    ui.label(tr('RGB-Vorschau · je drei Einzelkanäle als eine Farbe')).classes('heading')  # v1.00
                    with ui.row().classes('items-start gap-5'):  # v1.00
                        for i in range(min(self.group.leds // 3, 80)):  # v1.00
                            with ui.column().classes('items-center gap-1'):  # v1.00
                                self.rgb_dots.append(ui.element('div').classes('led').props(f'data-rgb="{i}"'))  # v1.00
                                ui.label(f'{3*i+1}–{3*i+3}').classes('led-label')  # v1.00
                self.rgb_row.set_visibility(False)  # v1.00
            self.progress = ui.linear_progress(value=0, show_value=False).classes('w-full')  # v1.00
            self.step_label = ui.label(tr('Mit „Simulieren“ läuft die gesamte Gruppe; ▶ testet eine einzelne Option.')).classes('muted')  # v1.00

    @ui.refreshable  # v1.00
    def result(self):  # v1.00
        with ui.expansion(tr('Erzeugter MobaLedLib-Code · Vorschau'), icon='code').classes('w-full bg-white border'):  # v1.00
            try:  # v1.00
                code = generate_code(self.group)  # v1.00
                ui.code(code, language='cpp').classes('w-full').style('max-height:320px;overflow:auto;')  # v1.00
                ui.button(tr('Code als Datei'), icon='download', on_click=lambda: ui.download(code.encode('utf-8'), f'{self.group.name}.txt')).props('flat no-caps')  # v1.00
            except ValidationError as e:  # v1.00
                ui.label(str(e)).classes('text-orange-9 text-sm')  # v1.00

    def select(self, index, enabled):  # v1.00
        self.stop()  # v1.00
        self.group.options[index].selected = enabled  # v1.00
        self.dirty = True  # v1.00
        self.persist_working_state()  # v1.00
        self.status.set_text(tr('Ungespeicherte Änderungen'))  # v1.00
        self.result.refresh()  # v1.00

    def switch(self, index):  # v1.00
        self.stop()  # v1.00
        self.index = index  # v1.00
        self.render()  # v1.00

    def touch(self):  # v1.00
        self.persist_working_state()  # v1.00
        self.dirty = True  # v1.00
        self.stop()  # v1.00
        self.render()  # v1.00

    def visible_group_indices(self):  # v1.00
        return [i for i,g in enumerate(self.groups) if g.extra.get('Editor_Hidden', '0') != '1']  # v1.00

    def apply_group_name(self, group, name, duplicate=False, refresh=True):  # v1.00
        name = name.strip()  # v1.00
        Group(name=name).validate()  # v1.00
        if any(g.name.casefold() == name.casefold() for g in self.groups if duplicate or g is not group):  # v1.00
            raise ValidationError(tr('Bitte eindeutige Gruppennamen verwenden.'))  # v1.00
        index = next((i for i,g in enumerate(self.groups) if g is group), None)  # v1.00
        if index is None:  # v1.00
            return  # v1.00
        if duplicate:  # v1.00
            copied = copy.deepcopy(group)  # v1.00
            copied.name = name  # v1.00
            copied.extra['Editor_Hidden'] = '0'  # v1.00
            self.groups.insert(index+1, copied)  # v1.00
            self.index = index+1  # v1.00
        else:  # v1.00
            if group.name in self.registry_edit:  # v1.00
                self.registry_edit.discard(group.name)  # v1.00
                self.registry_edit.add(name)  # v1.00
            group.name = name  # v1.00
        if refresh:  # v1.00
            self.touch()  # v1.00

    def group_name_dialog(self, group, duplicate=False):  # v1.00
        self.stop()  # v1.00
        with ui.dialog() as dialog, ui.card().style('width:460px;max-width:95vw'):  # v1.00
            ui.label(tr('Gruppe duplizieren') if duplicate else tr('Gruppe umbenennen')).classes('text-h6')  # v1.00
            field = self.name_input(self.unique(group.name) if duplicate else group.name).props('autofocus')  # v1.00
            error = ui.label('').classes('text-negative')  # v1.00
            def accept():  # v1.00
                try:  # v1.00
                    self.apply_group_name(group, multiplexer_name(field.value), duplicate, refresh=False)  # v1.00
                except ValidationError as exc:  # v1.00
                    error.set_text(tr(str(exc)))  # v1.00
                    return  # v1.00
                dialog.close()  # v1.00
                self.touch()  # v1.00
            field.on('keydown.enter', accept)  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('OK'), on_click=accept).props('no-caps')  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
        dialog.open()  # v1.00

    def step_group(self, group, delta):  # v1.00
        from _web import web_sheet_tabs as WT  # v1.00
        active = self.group  # v1.00
        index = next((i for i,g in enumerate(self.groups) if g is group), None)  # v1.00
        order = WT.plan_step([str(i) for i in range(len(self.groups))], [str(i) for i in self.visible_group_indices()], str(index), delta)  # v1.00
        if order:  # v1.00
            old = self.groups  # v1.00
            self.groups = [old[int(i)] for i in order]  # v1.00
            self.index = next(i for i,g in enumerate(self.groups) if g is active)  # v1.00
            self.touch()  # v1.00

    def hide_group(self, group):  # v1.00
        visible = self.visible_group_indices()  # v1.00
        if len(visible) <= 1 or not any(self.groups[i] is group for i in visible):  # v1.00
            return  # v1.00
        group.extra['Editor_Hidden'] = '1'  # v1.00
        if self.group is group:  # v1.00
            self.index = next(i for i in visible if self.groups[i] is not group)  # v1.00
        self.touch()  # v1.00

    def show_groups(self, names):  # v1.00
        for group in self.groups:  # v1.00
            if group.name in names:  # v1.00
                group.extra['Editor_Hidden'] = '0'  # v1.00
        self.touch()  # v1.00

    def show_hidden_groups(self):  # v1.00
        from _web import web_sheet_tabs as WT  # v1.00
        hidden = [g.name for g in self.groups if g.extra.get('Editor_Hidden') == '1']  # v1.00
        WT.show_hidden_dialog(ui, hidden, self.show_groups, labels={'Versteckte Tabellen':'Versteckte Gruppen', 'Angehakte Tabellen werden wieder eingeblendet.':'Angehakte Gruppen werden wieder eingeblendet.'})  # v1.00

    def group_color(self, group, color):  # v1.00
        from _web import web_sheet_tabs as WT  # v1.00
        group.extra['Editor_TabColor'] = WT.normalize_color(color)  # v1.00
        self.touch()  # v1.00

    async def custom_group_color(self, group):  # v1.00
        from _web import web_sheet_tabs as WT  # v1.00
        color = await WT.ask_color(ui, tr('Reiterfarbe'), group.extra.get('Editor_TabColor', ''))  # v1.00
        if color is not None:  # v1.00
            self.group_color(group, color)  # v1.00

    def group_context_menu(self, group, position, count):  # v1.00
        from _web import web_sheet_tabs as WT  # v1.00
        hidden = sum(g.extra.get('Editor_Hidden') == '1' for g in self.groups)  # v1.00
        with ui.context_menu():  # v1.00
            ui.menu_item(tr('Umbenennen …'), on_click=lambda: self.group_name_dialog(group))  # v1.00
            ui.menu_item(tr('Duplizieren …'), on_click=lambda: self.group_name_dialog(group, True))  # v1.00
            ui.separator()  # v1.00
            ui.menu_item(tr('Nach links verschieben'), on_click=lambda: self.step_group(group, -1)).set_enabled(position > 0)  # v1.00
            ui.menu_item(tr('Nach rechts verschieben'), on_click=lambda: self.step_group(group, 1)).set_enabled(position < count-1)  # v1.00
            ui.separator()  # v1.00
            ui.menu_item(tr('Gruppe verstecken'), on_click=lambda: self.hide_group(group)).set_enabled(count > 1)  # v1.00
            ui.menu_item(tr('Versteckte Gruppen …') + (f' ({hidden})' if hidden else ''), on_click=self.show_hidden_groups).set_enabled(bool(hidden))  # v1.00
            ui.separator()  # v1.00
            with ui.menu_item(tr('Reiterfarbe'), auto_close=False):  # v1.00
                with ui.item_section().props('side'):  # v1.00
                    ui.icon('keyboard_arrow_right')  # v1.00
                with ui.menu().props('anchor="top end" self="top start"'):  # v1.00
                    with ui.column().classes('q-pa-sm gap-1'):  # v1.00
                        for palette in (WT.PALETTE, WT.PALETTE2):  # v1.00
                            with ui.row().classes('no-wrap gap-1'):  # v1.00
                                for _,color in palette:  # v1.00
                                    ui.menu_item(on_click=lambda c=color: self.group_color(group,c)).props('dense').style(f'background:{color};min-width:22px;width:22px;min-height:22px;padding:0;border:1px solid #7a7a7a').tooltip(color)  # v1.00
                    ui.menu_item(tr('Keine Farbe'), on_click=lambda: self.group_color(group, ''))  # v1.00
                    ui.menu_item(tr('Weitere Farben …'), on_click=lambda: self.custom_group_color(group))  # v1.00

    def unique(self, name):  # v1.00
        original, n = name, 2  # v1.00
        existing = {g.name.casefold() for g in self.groups}  # v1.00
        while name.casefold() in existing:  # v1.00
            name, n = f'{original}_{n}', n+1  # v1.00
        return name  # v1.00

    def new_group(self):  # v1.00
        with ui.dialog() as dialog, ui.card().style('width:430px;max-width:95vw;'):  # v1.00
            ui.label(tr('Neue Multiplexer-Gruppe')).classes('text-h6 self-center')  # v1.00
            ui.label(tr('Leer beginnen oder die aktuelle Zusammenstellung als Vorlage verwenden.')).classes('text-sm')  # v1.00
            with ui.row().classes('justify-end w-full'):  # v1.00
                ui.button(tr('Leer anlegen'), on_click=lambda: create(False)).props('outline no-caps')  # v1.00
                ui.button(tr('Aktuelle kopieren'), on_click=lambda: create(True)).props('no-caps')  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
        def create(duplicate):  # v1.00
            group = copy.deepcopy(self.group) if duplicate else Group()  # v1.00
            group.name = self.unique(group.name if duplicate else 'Multiplexer_Neu')  # v1.00
            self.groups.append(group)  # v1.00
            self.index = len(self.groups)-1  # v1.00
            dialog.close()  # v1.00
            self.touch()  # v1.00
        dialog.open()  # v1.00

    def delete_group(self):  # v1.00
        with ui.dialog() as dialog, ui.card():  # v1.00
            ui.label(tr('Gruppe „{name}“ mit ihren Musterkopien löschen?', name=self.group.name))  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Löschen'), color='red', on_click=lambda: remove()).props('no-caps')  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
        def remove():  # v1.00
            self.groups.pop(self.index)  # v1.00
            if not self.groups:  # v1.00
                self.groups = [Group()]  # v1.00
            self.index = min(self.index, len(self.groups)-1)  # v1.00
            dialog.close()  # v1.00
            self.touch()  # v1.00
        dialog.open()  # v1.00


    def pick_sheets(self, index=None, choose=None):  # v1.00
        self.stop()  # v1.00
        group = self.group  # v1.00
        free = [i for i,o in enumerate(group.options) if not o.code] if index is None else [index]  # v1.00
        candidate = copy.deepcopy(group)  # v1.00
        if index is not None:  # v1.00
            candidate.options[index] = Option()  # v1.00
        rows = []  # v1.00
        with ui.dialog() as dialog, ui.card().style('width:720px;max-width:95vw;max-height:90vh'):  # v1.00
            ui.label(tr('Timeline-Blätter auswählen')).classes('text-h6')  # v1.00
            ui.label(f'{group.name} · {group.leds} LEDs · {group.led_type}')  # v1.00
            if choose is None:  # v1.00
                ui.label(tr('Freie Plätze') + f' · {len(free)} / 8')  # v1.00
            with ui.column().classes('w-full no-wrap overflow-auto gap-1'):  # v1.00
                sheets = list(self.sheets())  # v1.00
                if not sheets:  # v1.00
                    ui.label(tr('Keine Timeline-Blätter verfügbar.')).classes('text-grey-8')  # v1.00
                for name, current, code in sheets:  # v1.00  # v1.00
                    pattern = None  # v1.00
                    try:  # v1.00
                        parsed = parse_pattern(code, name)  # v1.00
                        detail = f'{parsed.channels} · {"RGB"[parsed.start]}'  # v1.00
                        candidate.check_pattern(parsed)  # v1.00
                        pattern = parsed  # v1.00
                    except ValidationError as exc:  # v1.00
                        detail = tr(str(exc))  # v1.00
                    with ui.row().classes('w-full items-center border-b py-1'):  # v1.00
                        if choose is None:  # v1.00
                            box = ui.checkbox(name)  # v1.00
                            box.set_enabled(bool(free and pattern))  # v1.00
                            rows.append((box, pattern))  # v1.00
                        else:  # v1.00
                            btn = ui.button(name, on_click=lambda p=pattern: (choose(p), dialog.close())).props('flat no-caps')  # v1.00
                            btn.set_enabled(pattern is not None)  # v1.00
                        if current:  # v1.00
                            ui.badge(tr('Aktives Blatt'))  # v1.00
                        ui.label(detail).classes('flex-1 text-sm ' + ('text-grey-8' if pattern else 'text-red-8'))  # v1.00
            error = ui.label('').classes('text-red-8')  # v1.00
            def apply_selection():  # v1.00
                selected = [p for box,p in rows if box.value and p]  # v1.00
                if not selected or len(selected) > len(free):  # v1.00
                    error.set_text(tr('Bitte passende Blätter für die freien Plätze auswählen.'))  # v1.00
                    return  # v1.00
                target = copy.deepcopy(group)  # v1.00
                for slot,p in zip(free,selected):  # v1.00
                    try:  # v1.00
                        target.check_pattern(p)  # v1.00
                    except ValidationError as exc:  # v1.00
                        error.set_text(f'{p.name} · {tr(str(exc))}')  # v1.00
                        return  # v1.00
                    target.options[slot] = Option(p.name,p.code,True,p.colors)  # v1.00
                group.options = target.options  # v1.00
                dialog.close()  # v1.00
                self.touch()  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
                if choose is None:  # v1.00
                    ui.button(tr('Übernehmen'), on_click=apply_selection).props('no-caps').set_enabled(bool(free and any(p is not None for _, p in rows)))  # v1.00
        dialog.on('hide', dialog.delete)  # v1.00
        dialog.open()  # v1.00

    def edit_option(self, index):  # v1.00
        self.stop()  # v1.00
        option = self.group.options[index]  # v1.00
        with ui.dialog() as dialog, ui.card().style('width:780px;max-width:95vw;max-height:94vh;overflow:auto;'):  # v1.00
            ui.label(tr('Muster {number} übernehmen', number=index+1)).classes('text-h6')  # v1.00
            ui.label(tr('Fertige Timeline aus der Bibliothek wählen oder einen Pattern-Aufruf einfügen. Es wird eine Kopie gespeichert.')).classes('text-sm')  # v1.00
            if self.sheets:  # v1.00
                ui.button(tr('Timeline-Blätter auswählen'), icon='table_view', on_click=lambda: self.pick_sheets(index, from_sheet)).props('no-caps')  # v1.00
            selection = ui.select({i: p.name for i, p in enumerate(self.library)}, label='Geladene Timelines / Beispiele', on_change=lambda e: choose(e.value)).props('outlined dense').classes('w-full')  # v1.00
            name = ui.input(tr('Mustername'), value=option.name).props('outlined dense').classes('w-full')  # v1.00
            code = ui.textarea('Pattern-Code', value=option.code).props('outlined autogrow').classes('w-full').style('font-family:monospace;max-height:260px;overflow:auto;')  # v1.00
            error = ui.label('').classes('text-red-8 text-sm')  # v1.00
            colors = copy.deepcopy(option.colors)  # v1.00
            def from_sheet(p):  # v1.00
                nonlocal colors  # v1.00
                selection.set_value(None)  # v1.00
                name.set_value(p.name)  # v1.00
                code.set_value(p.code)  # v1.00
                colors = copy.deepcopy(p.colors)  # v1.00
                error.set_text('')  # v1.00
            def choose(value):  # v1.00
                nonlocal colors  # v1.00
                if value is not None:  # v1.00
                    p = self.library[value]  # v1.00
                    name.set_value(p.name)  # v1.00
                    code.set_value(p.code)  # v1.00
                    colors = copy.deepcopy(p.colors)  # v1.00
            def accept():  # v1.00
                try:  # v1.00
                    p = parse_pattern(code.value or '', name.value or f'Muster {index+1}', colors)  # v1.00
                    # Zum Ersetzen nicht die alte Option als Layout-Vorgabe verwenden.
                    candidate = copy.deepcopy(self.group)  # v1.00
                    candidate.options[index] = Option()  # v1.00
                    candidate.check_pattern(p)  # v1.00
                    self.group.options[index] = Option(p.name, p.code, True, colors)  # v1.00
                    dialog.close()  # v1.00
                    self.touch()  # v1.00
                except ValidationError as e:  # v1.00
                    error.set_text(tr(str(e)))  # v1.00
            with ui.row().classes('justify-end w-full'):  # v1.00
                ui.button(tr('Übernehmen'), on_click=accept).props('no-caps')  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
        dialog.open()  # v1.00

    def move(self, index, delta):  # v1.00
        target = index+delta  # v1.00
        self.group.options[index], self.group.options[target] = self.group.options[target], self.group.options[index]  # v1.00
        self.touch()  # v1.00

    def clear(self, index):  # v1.00
        self.group.options[index] = Option()  # v1.00
        self.touch()  # v1.00

    def save(self):  # v1.00
        def action():  # v1.00
            self.require_valid_fields()  # v1.00
            self.persistence_blocked = False  # v1.00: Speichern ist eine ausdrückliche Entscheidung.
            if not self.persist_working_state():  # v1.00
                return  # v1.00
            for group in self.groups:  # v1.00
                if group.name in self.registry_edit:  # v1.00
                    STUDIO.transfer_ini(write_ini([group]))  # v1.00
            self.dirty = False  # v1.00
            self.status.set_text(tr('Gespeichert'))  # v1.00
            ui.notify(tr('Multiplexer-Gruppen gespeichert.'), type='positive')  # v1.00
        self.safe(action)  # v1.00

    def manage_saved(self):  # v1.00
        self.stop()  # v1.00
        def action():  # v1.00
            entries = STUDIO.stored_entries()  # v1.00
            with ui.dialog() as dialog, ui.card().style('width:850px;max-width:96vw;max-height:92vh;overflow:auto'):  # v1.00
                ui.label(tr('Gespeicherte Multiplexer')).classes('text-h6')  # v1.00
                ui.label(tr('Diese Einträge stehen auch in der Makroauswahl zur Verfügung.')).classes('text-sm')  # v1.00
                if not entries:  # v1.00
                    ui.label(tr('Noch keine Multiplexer gespeichert.'))  # v1.00
                def reopen():  # v1.00
                    dialog.close()  # v1.00
                    with self.view:  # v1.00
                        self.manage_saved()  # v1.00
                def open_entry(section):  # v1.00
                    from multiplexer_parallel import Layout  # v1.00
                    entry = STUDIO.load_entry(section)  # v1.00
                    if isinstance(entry, Layout):  # v1.00
                        dialog.close()  # v1.00
                        with self.view:  # v1.00
                            self.combine(saved=entry)  # v1.00
                        return  # v1.00
                    def load():  # v1.00
                        index = next((i for i,g in enumerate(self.groups) if g.name == section), None)  # v1.00
                        if index is None:  # v1.00
                            self.groups.append(entry)  # v1.00
                            index = len(self.groups)-1  # v1.00
                        else:  # v1.00
                            self.groups[index] = entry  # v1.00
                        self.index = index  # v1.00
                        self.registry_edit.add(section)  # v1.00
                        dialog.close()  # v1.00
                        self.render()  # v1.00
                    if self.dirty:  # v1.00
                        with ui.dialog() as confirm, ui.card():  # v1.00
                            ui.label(tr('Den gespeicherten Stand öffnen? Ungespeicherte Änderungen an derselben Gruppe werden ersetzt.'))  # v1.00
                            with ui.row():  # v1.00
                                ui.button(tr('Öffnen'), on_click=lambda: (confirm.close(), load())).props('no-caps')  # v1.00
                                ui.button(tr('Abbrechen'), on_click=confirm.close).props('flat no-caps')  # v1.00
                        confirm.open()  # v1.00
                    else:  # v1.00
                        load()  # v1.00
                def duplicate(section):  # v1.00
                    with ui.dialog() as prompt, ui.card():  # v1.00
                        ui.label(tr('Multiplexer duplizieren')).classes('text-h6')  # v1.00
                        field = self.name_input(section+'_Kopie')  # v1.00
                        def accept():  # v1.00
                            STUDIO.duplicate_entry(section, multiplexer_name(field.value))  # v1.00
                            prompt.close()  # v1.00
                            reopen()  # v1.00
                        with ui.row():  # v1.00
                            ui.button(tr('Duplizieren'), on_click=lambda: self.safe(accept)).props('no-caps')  # v1.00
                            ui.button(tr('Abbrechen'), on_click=prompt.close).props('flat no-caps')  # v1.00
                    prompt.open()  # v1.00
                def remove(section):  # v1.00
                    with ui.dialog() as confirm, ui.card():  # v1.00
                        ui.label(section).classes('font-bold')  # v1.00
                        ui.label(tr('Gespeicherten Multiplexer löschen? Tabellen, die ihn verwenden, benötigen diesen Eintrag weiterhin. Eine INI-Sicherung wird angelegt.'))  # v1.00
                        def accept():  # v1.00
                            STUDIO.delete_entry(section)  # v1.00
                            self.registry_edit.discard(section)  # v1.00
                            confirm.close()  # v1.00
                            reopen()  # v1.00
                        with ui.row():  # v1.00
                            ui.button(tr('Löschen'), color='red', on_click=lambda: self.safe(accept)).props('no-caps')  # v1.00
                            ui.button(tr('Abbrechen'), on_click=confirm.close).props('flat no-caps')  # v1.00
                    confirm.open()  # v1.00
                for section,combined,description in entries:  # v1.00
                    with ui.column().classes('w-full border-b py-2 gap-1'):  # v1.00
                        ui.label(section).classes('font-bold')  # v1.00
                        ui.label(tr('Kombination') if combined else tr('Einzelgruppe')).classes('text-sm')  # v1.00
                        ui.label(description).classes('text-sm')  # v1.00
                        with ui.row().classes('gap-2'):  # v1.00
                            ui.button(tr('Bearbeiten'), icon='edit', on_click=lambda s=section: self.safe(lambda: open_entry(s))).props('outline no-caps')  # v1.00
                            ui.button(tr('Duplizieren'), icon='content_copy', on_click=lambda s=section: duplicate(s)).props('flat no-caps')  # v1.00
                            ui.button(tr('Exportieren'), icon='download', on_click=lambda s=section: self.safe(lambda: ui.download(STUDIO.export_entry(s), s+'.ini'))).props('flat no-caps')  # v1.00
                            ui.button(tr('Löschen'), icon='delete', color='red', on_click=lambda s=section: remove(s)).props('flat no-caps')  # v1.00
                ui.button(tr('Schließen'), on_click=dialog.close).props('flat no-caps self-end')  # v1.00
            dialog.on('hide', dialog.delete)  # v1.00
            dialog.open()  # v1.00
        self.safe(action)  # v1.00

    def send_dialog(self):  # v1.00
        self.combine(current=True)  # v1.00

    def combine(self, saved=None, current=False):  # v1.00
        from multiplexer_parallel import Layout  # v1.00
        self.stop()  # v1.00
        if self.time_errors:  # v1.00
            self.safe(self.require_valid_fields)  # v1.00
            return  # v1.00
        with ui.dialog() as dialog, ui.card().classes('mux-editor').style('width:920px;max-width:96vw;max-height:93vh;overflow:auto'):  # v1.00
            ui.label(tr('An Studio senden')).classes('text-h6')  # v1.00
            mode = ui.radio({'single':tr('Aktuelle Gruppe senden'), 'combined':tr('Gruppen kombinieren')}, value='single' if current else 'combined').props('inline')  # v1.00
            note = ui.label(tr('Jede Playlist läuft unabhängig. Alle Gruppen teilen sich eine Freigabe.')).classes('text-sm')  # v1.00
            available = saved.groups if saved is not None else self.groups  # v1.00
            stored = {name.casefold() for name,_,_ in STUDIO.stored_entries()}  # v1.00
            initial_name = 'Multiplexer_Kombiniert'  # v1.00
            suffix = 2  # v1.00
            while initial_name.casefold() in stored:  # v1.00
                initial_name = f'Multiplexer_Kombiniert_{suffix}'  # v1.00
                suffix += 1  # v1.00
            initial_name = (saved.section()[0] if saved is not None else initial_name)  # v1.00
            name_field = self.name_input(initial_name)  # v1.00
            selected = []  # v1.00
            def chosen():  # v1.00
                return Layout([g for g,box in selected if box.value], multiplexer_name(name_field.value))  # v1.00
            def update():  # v1.00
                combined = mode.value == 'combined'  # v1.00
                name_field.set_visibility(combined)  # v1.00
                note.set_visibility(combined)  # v1.00
                total = 0  # v1.00
                for g,box in selected:  # v1.00
                    box.set_visibility(combined)  # v1.00
                    size = g.leds*g.repeats  # v1.00
                    span = f'{total+1}–{total+size}' if box.value else '–'  # v1.00
                    box.set_text(f'{g.name}   ·   LED {span}   ·   {g.led_type}   ·   {g.mode}   ·   {g.min_ms}–{g.max_ms} ms   ·   {g.brightness}/255')  # v1.00
                    if box.value:  # v1.00
                        total += size  # v1.00
                try:  # v1.00
                    if not combined:  # v1.00
                        self.group.validate(require_active=True)  # v1.00
                        status.set_text(self.group.name)  # v1.00
                        send.enable()  # v1.00
                        return  # v1.00
                    plan = chosen()  # v1.00
                    if not plan.name:  # v1.00
                        raise ValidationError(tr('Bitte einen Multiplexer-Namen eingeben.'))  # v1.00
                    same = saved is not None and plan.name.casefold() == saved.section()[0].casefold()  # v1.00
                    if plan.name.casefold() in stored and not same:  # v1.00
                        raise ValidationError(tr('Ein Multiplexer mit diesem Namen ist bereits gespeichert.'))  # v1.00
                    status.set_text(f'{len(plan.rows)} × RandMux   ·   {plan.count} LEDs   ·   {plan.inputs} LocInCh')  # v1.00
                    send.enable()  # v1.00
                except ValueError as ex:  # v1.00
                    status.set_text(tr(str(ex)))  # v1.00
                    send.disable()  # v1.00
            def transfer():  # v1.00
                if mode.value == 'single':  # v1.00
                    if self.send_studio():  # v1.00
                        dialog.close()  # v1.00
                    return  # v1.00
                plan = chosen()  # v1.00
                same = saved is not None and plan.name.casefold() == saved.section()[0].casefold()  # v1.00
                name = STUDIO.transfer_layout(plan, replace=same)  # v1.00
                dialog.close()  # v1.00
                self.to_generator()  # v1.00
                ui.notify(tr('Gruppe {name} ist in Studio verfügbar.',name=name),type='positive')  # v1.00
            for g in available:  # v1.00
                box = ui.checkbox(g.name, value=True)  # v1.00
                selected.append((g,box))  # v1.00
                box.on_value_change(lambda _: update())  # v1.00
            status = ui.label().classes('font-bold')  # v1.00
            name_field.on_value_change(lambda _: update())  # v1.00
            mode.on_value_change(lambda _: update())  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Abbrechen'),on_click=dialog.close).props('flat no-caps')  # v1.00
#                 send = ui.button(tr('Senden'),on_click=lambda: self.safe(transfer)).props('no-caps')  # v1.00  # v1.01 (entfallen)
                send = ui.button(tr('Senden'),on_click=busy_action(self,lambda: self.safe(transfer))).props('no-caps')  # v1.01
            update()  # v1.00
            dialog.on('hide', dialog.delete)  # v1.00
        dialog.open()  # v1.00
    def send_studio(self):  # v1.00
        def action():  # v1.00
            self.require_valid_fields()  # v1.00
            self.group.validate(require_active=True)  # v1.00
            STUDIO.transfer_ini(write_ini([self.group]))  # v1.00
            self.persist_working_state()  # v1.00
            self.to_generator()  # v1.00
            self.status.set_text(tr('Gruppe {name} ist in Studio verfügbar.', name=self.group.name))  # v1.00
            ui.notify(tr('Gruppe {name} ist in Studio verfügbar.', name=self.group.name), type='positive')  # v1.00
            return True  # v1.00
        return self.safe(action)  # v1.00

    def files_dialog(self):  # v1.00
        self.stop()  # v1.00
        with ui.dialog() as dialog, ui.card().style('width:440px;max-width:95vw;'):  # v1.00
            ui.label(tr('Multiplexer importieren / exportieren')).classes('text-h6 self-center')  # v1.00
            ui.button(tr('Multiplexer importieren'), icon='file_download', on_click=lambda: (dialog.close(), self.import_dialog(multiplexer_only=True))).props('outline no-caps').classes('w-full')  # v1.00
            ui.button(tr('Multiplexer exportieren'), icon='file_upload', on_click=busy_action(self,self.export)).props('outline no-caps').classes('w-full')  # v1.01
            ui.button(tr('Schließen'), on_click=dialog.close).props('flat no-caps self-end')  # v1.00
        dialog.open()  # v1.00

    def export_data(self):  # v1.00
        parser = STUDIO.read_ini(write_ini(self.groups, excel=True))  # v1.00
        saved = STUDIO.read_ini()  # v1.00
        for name in STUDIO.groups(saved):  # v1.00
            if STUDIO.is_layout(saved, name):  # v1.00
                if parser.has_section(name):  # v1.00
                    raise ValidationError(tr('Ein Multiplexer mit diesem Namen ist bereits gespeichert.'))  # v1.00
                parser[name] = dict(saved[name])  # v1.00
        parser.set('Multiplexer_Macro', 'Number_Of_Multiplexers', str(len(STUDIO.groups(parser))))  # v1.00
        stream = io.StringIO()  # v1.00
        parser.write(stream)  # v1.00
        return stream.getvalue().encode('utf-8-sig')  # v1.00

    def apply_import(self, items):  # v1.00
        if not items:  # v1.00
            raise ValidationError(tr('Bitte mindestens einen Eintrag auswählen.'))  # v1.00
        groups, library, index = copy.deepcopy(self.groups), list(self.library), self.index  # v1.00
        used = {g.name.casefold() for g in groups} | {name.casefold() for name, _, _ in STUDIO.stored_entries()}  # v1.00
        entries = []  # v1.00
        for kind, item in items:  # v1.00
            if kind == 'pattern':  # v1.00
                library.append(item)  # v1.00
                continue  # v1.00
            value = copy.deepcopy(item)  # v1.00
            original = value.name if value.name else value.section()[0]  # v1.00
            name, number = original, 2  # v1.00
            while name.casefold() in used:  # v1.00
                name, number = f'{original}_{number}', number+1  # v1.00
            used.add(name.casefold())  # v1.00
            value.name = name  # v1.00
            if kind == 'layout':  # v1.00
                entries.append(value.section())  # v1.00
            else:  # v1.00
                groups.append(value)  # v1.00
                index = len(groups)-1  # v1.00
        saved_library = [{'name': p.name, 'code': p.code, 'colors': p.colors} for p in library]  # v1.00
        STUDIO.save_editor_state(groups, index, saved_library, entries=entries)  # v1.00
        self.groups, self.library, self.index = groups, library, index  # v1.00
        return len(items)  # v1.00

    def export(self):  # v1.00
        def action():  # v1.00
            self.require_valid_fields()  # v1.00
            ui.download(self.export_data(), 'Multiplexer.ini')  # v1.00
        self.safe(action)  # v1.00

    def import_dialog(self, *, multiplexer_only=False):  # v1.00
        self.stop()  # v1.00
        with ui.dialog() as dialog, ui.card().style('width:640px;max-width:95vw;max-height:94vh;overflow:auto;'):  # v1.00
            ui.label(tr('Multiplexer importieren') if multiplexer_only else tr('Timeline laden')).classes('text-h6')  # v1.00
            ui.label(tr('Multiplexer-INI auswählen. Bestehende Gruppen bleiben erhalten.') if multiplexer_only else tr('MLL_pcf oder ZIP. Bestehende Gruppen bleiben erhalten.')).classes('text-sm')  # v1.00
            report = ui.label('').classes('text-sm whitespace-pre-wrap')  # v1.00
            async def uploaded(e):  # v1.00
                try:  # v1.00
                    async with busy(self):  # v1.01
                        data = await e.file.read()  # v1.00
                        if len(data) > 10_000_000:  # v1.00
                            raise ValidationError('Die Datei darf höchstens 10 MB groß sein.')  # v1.00
                        results, errors = await asyncio.to_thread(self.read_upload,e.file.name,data,multiplexer_only=multiplexer_only)  # v1.01
                    if not results:  # v1.00
                        raise ValidationError('\n'.join(errors) or 'Keine geeigneten Daten gefunden.')  # v1.00
                    dialog.close()  # v1.00
                    self.choose_import(results, errors)  # v1.00
                except Exception as error:  # v1.00
                    report.set_text(tr(str(error)))  # v1.00
            ui.upload(on_upload=uploaded, auto_upload=True, label=tr('Datei auswählen')).props('accept=".ini"' if multiplexer_only else 'accept=".MLL_pcf,.mll_pcf,.zip"').classes('w-full')  # v1.00
            ui.button(tr('Schließen'), on_click=dialog.close).props('flat no-caps self-end')  # v1.00
        dialog.open()  # v1.00

    def read_upload(self, filename, data, *, multiplexer_only=False):  # v1.00
        extension = Path(filename).suffix.lower()  # v1.00
        allowed = ('.ini',) if multiplexer_only else ('.mll_pcf', '.zip')  # v1.00
        if extension not in allowed:  # v1.00
            raise ValidationError(tr('Bitte eine Multiplexer-INI auswählen.') if multiplexer_only else tr('Bitte eine MLL_pcf- oder ZIP-Datei auswählen.'))  # v1.00
        if extension == '.zip':  # v1.00
            results, errors = [], []  # v1.00
            with zipfile.ZipFile(io.BytesIO(data)) as archive:  # v1.00
                items = [i for i in archive.infolist() if not i.is_dir()]  # v1.00
                if len(items) > 100 or sum(i.file_size for i in items) > 20_000_000:  # v1.00
                    raise ValidationError('ZIP ist zu groß (höchstens 100 Dateien / 20 MB entpackt).')  # v1.00
                for item in items:  # v1.00
                    if Path(item.filename).suffix.lower() not in ('.mll_pcf',):  # v1.00
                        continue  # v1.00
                    try:  # v1.00
                        found, messages = self.read_upload(item.filename, archive.read(item))  # v1.00
                        results += found  # v1.00
                        errors += messages  # v1.00
                    except (ValidationError, ValueError) as e:  # v1.00
                        errors.append(f'{item.filename}: {tr(str(e))}')  # v1.00
            return results, errors  # v1.00
        if extension == '.ini':  # v1.00
            from multiplexer_parallel import Layout  # v1.00
            parser = STUDIO.read_ini(data)  # v1.00
            results, errors = [], []  # v1.00
            for name in STUDIO.groups(parser):  # v1.00
                try:  # v1.00
                    if STUDIO.is_layout(parser, name):  # v1.00
                        results.append(('layout', Layout.load(parser, name)))  # v1.00
                    else:  # v1.00
                        one = STUDIO.read_ini(b'')  # v1.00
                        one[name] = dict(parser[name])  # v1.00
                        stream = io.StringIO()  # v1.00
                        one.write(stream)  # v1.00
                        results.append(('group', read_ini(stream.getvalue().encode("utf-8-sig"))[0]))  # v1.00
                except (ValueError, KeyError) as error:  # v1.00
                    errors.append(f'{name}: {tr(str(error))}')  # v1.00
            return results, errors  # v1.00
        if extension == '.mll_pcf':  # v1.00
            patterns, errors = patterns_from_pcf(data)  # v1.00
            return [('pattern', p) for p in patterns], errors  # v1.00
        raise ValidationError(tr('Bitte eine MLL_pcf- oder ZIP-Datei auswählen.'))  # v1.00

    def choose_import(self, items, errors):  # v1.00
        with ui.dialog() as dialog, ui.card().style('width:600px;max-width:95vw;max-height:90vh;overflow:auto;'):  # v1.00
            ui.label(tr('Import auswählen')).classes('text-h6')  # v1.00
            checks = []  # v1.00
            with ui.row().classes('gap-2'):  # v1.00
                ui.button(tr('Alle auswählen'), on_click=lambda: [c.set_value(True) for c in checks]).props('flat no-caps')  # v1.00
                ui.button(tr('Keine'), on_click=lambda: [c.set_value(False) for c in checks]).props('flat no-caps')  # v1.00
            for kind, item in items:  # v1.00
                label = tr('Gruppen kombinieren') if kind == 'layout' else tr('Gruppe') if kind == 'group' else 'Timeline'  # v1.00
                checks.append(ui.checkbox(label + ': ' + (item.name or item.section()[0]), value=True))  # v1.00
            if errors:  # v1.00
                with ui.expansion(tr('{count} nicht übernommene Einträge', count=len(errors))).classes('w-full'):  # v1.00
                    for text in errors:  # v1.00
                        ui.label(text).classes('text-orange-9 text-xs')  # v1.00
            def apply():  # v1.00
                try:  # v1.00
                    count = self.apply_import([item for check, item in zip(checks, items) if check.value])  # v1.00
                except (ValueError, OSError) as error:  # v1.00
                    ui.notify(str(error), type='negative')  # v1.00
                    return  # v1.00
                dialog.close()  # v1.00
                self.touch()  # v1.00
                with self.client:  # v1.00
                    ui.notify(tr('{count} Einträge übernommen. Timelines stehen unter + zur Auswahl.', count=count), type='positive')  # v1.00
            with ui.row().classes('justify-end w-full'):  # v1.00
                ui.button(tr('Importieren'), on_click=busy_action(self,apply)).props('no-caps')  # v1.01
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
        dialog.open()  # v1.00

    def stop(self):  # v1.00
        self.running = False  # v1.00
        self.update_play_controls()  # v1.00
        if hasattr(self, 'play_label'):  # v1.00
            try:  # v1.00
                self.play_label.set_text(tr('Gestoppt'))  # v1.00
            except RuntimeError:  # v1.00
                pass  # v1.00

    def update_play_controls(self):  # v1.00
        for index,(button,picture) in getattr(self, 'play_buttons', {}).items():  # v1.00
            active = self.running and self.single == index  # v1.00
            picture.set_source('/mux-icons/Mux_stop.svg' if active else '/mux-icons/Mux_play.svg')  # v1.00
            label = tr('Stop') if active else tr('Dieses Muster testen')  # v1.00
            button.props(f'aria-label="{label}"')  # v1.00
        control = getattr(self, 'play_control', None)  # v1.00
        if control:  # v1.00
            button,picture,label = control  # v1.00
            active = self.running and self.single is None  # v1.00
            text = tr('Stop') if active else tr('Simulieren')  # v1.00
            picture.set_source('/mux-icons/Mux_stop.svg' if active else '/mux-icons/Timeline_simulate.png')  # v1.00
            label.set_text(text)  # v1.00
            button.props(f'aria-label="{text}"')  # v1.00

    def toggle(self, single=None):  # v1.00
        if self.running and self.single == single:  # v1.00
            self.stop()  # v1.00
        else:  # v1.00
            self.start(single)  # v1.00

    def start(self, single=None):  # v1.00
        self.stop()  # v1.00
        def action():  # v1.00
            self.require_valid_fields()  # v1.00
            self.group.validate_simulation(require_active=single is None)  # v1.00
            self.single = single  # v1.00
            self.decoded = {i: o.pattern() for i, o in enumerate(self.group.options) if o.code}  # v1.00
            if single is not None and single not in self.decoded:  # v1.00
                raise ValidationError('Dieser Musterplatz ist leer.')  # v1.00
            self.preview.refresh()  # v1.00
            self.running = True  # v1.00
            indices = [i for i, _, _ in self.group.active()]  # v1.00
            first = random.choice(indices) if single is None and self.group.mode == 'zufällig' else (single if single is not None else indices[0])  # v1.00
            self.set_slot(first)  # v1.00
            self.update_play_controls()  # v1.00
        self.safe(action)  # v1.00

    def set_slot(self, slot):  # v1.00
        self.slot = slot  # v1.00
        if self.rgb_dots:  # v1.00
            self.rgb_row.set_visibility(bool(self.decoded[slot].rgb_preview_count()))  # v1.00
        self.started = time.monotonic()  # v1.00
        self.deadline = self.started + random.uniform(max(100, self.group.min_ms), max(100, self.group.max_ms))/1000  # v1.00
        self.play_label.set_text(tr('Muster {number}: {name}', number=slot+1, name=self.group.options[slot].name))  # v1.00
        self.last_step = -1  # v1.00

    def tick(self):  # v1.00
        if not self.running or not self.client.has_socket_connection:  # v1.00
            return  # v1.00
        now = time.monotonic()  # v1.00
        if self.single is None and now >= self.deadline:  # v1.00
            indices = [i for i, _, _ in self.group.active()]  # v1.00
            slot = indices[(indices.index(self.slot)+1) % len(indices)] if self.group.mode == 'sequenziell' else random.choice(indices)  # v1.00
            self.set_slot(slot)  # v1.00
            now = self.started  # v1.00
        p = self.decoded[self.slot]  # v1.00
        self.play_label.set_text(tr('Muster {number}: {name}', number=self.slot+1, name=self.group.options[self.slot].name))  # v1.00
        colors, step = p.frame((now-self.started)*1000, self.group.led_type, self.group.brightness, excel=self.excel_preview)  # v1.00
        for dot, color in zip(self.dots, colors):  # v1.00
            dot.style('background:rgb(%d,%d,%d);' % tuple(color))  # v1.00
        if self.rgb_dots and p.rgb_preview_count():  # v1.00
            rgb, _ = p.frame((now-self.started)*1000, 'RGB LEDs', self.group.brightness, excel=self.excel_preview)  # v1.00
            for dot, color in zip(self.rgb_dots, rgb):  # v1.00
                dot.style('background:rgb(%d,%d,%d);' % tuple(color))  # v1.00
        if step != self.last_step:  # v1.00
            self.step_label.set_text(tr('Schritt {step} von {count} · Startkanal {start} · {channels} Ausgabekanäle', step=step+1, count=len(p.values), start="RGB"[p.start], channels=p.channels))  # v1.00
            self.last_step = step  # v1.00
        self.progress.set_value(0 if self.single is not None else max(0, min(1, (now-self.started)/(self.deadline-self.started))))  # v1.00
