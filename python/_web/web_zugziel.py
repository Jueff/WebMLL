# Datei-Version: 1.03 (2026-12-30) - web_zugziel.py
# Name: web_zugziel.py
# Path: _web/web_zugziel.py
# Version: 1.03
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.03  2026-12-30  Issue 521: Beim Einspielen eines Bahnhofs bleiben WLAN-Zugang und Verbindungsdaten dieses Rechners erhalten. Zeilen mit '# v1.03'
#   1.02 2026-12-26 moosbewohner: Im Studio zusätzliche Kartenpolsterung entfernen; Symbolleiste wie im Programm Generator oben und links ausrichten. Eigenständiger Dialog behält seinen Rand.
#   1.02 2026-12-26 moosbewohner: Gemeinsame Ladeanzeige beim Bahnhofswechsel, Laden, Speichern und Exportieren.
#   1.00 2026-12-17 Benannte Bahnhofsreiter mit eigener JSON, getrennten Verbindungen, sicherem Wechsel und Löschmenü.
#   2026-12-20 Spaltenbreiten je Bahnhof und Tabelle speichern, Eingabefelder begrenzen und DCC-Adressübersicht benennen.
#   Bahnhof-Export ohne WLAN-/OTA-Daten; DCC-Adressübersicht in der Bereichsleiste.
#   Mehrfachauswahl mit Mausrahmen; Kopien auf freie DCC-Plätze einfügen, vorhandene Zuordnungen erhalten.
#   Grafische Kanalwahl 0–31 anhand der Steuerung mit gesperrten Fremdbelegungen.
#   Halbtransparente Eingabehinweise ohne gespeicherte Beispieldaten.
#   Neuberechnung bei Gleisänderungen mit bestätigter Adressverschiebung und vollständigem Abbruch.
#   Kompakte Bereichs- und Bahnhofsleiste, JSON-Export und Studio-Speichern; separate Vorschau und Export-/Build-Knöpfe entfallen.
# History: 1.01 2026-12-22 Gemeinsame Werkzeugleistenknöpfe wie TLE/ProgGen; Überschrift und Info-Abzeichen entfernt; Suche neben Bahnhofsreitern, gerundete Spaltenbreiten; beide Studio-Dunkelmodi für Tabellen.
from __future__ import annotations  # v1.00

import copy  # v1.00
import asyncio  # v1.00
from contextlib import nullcontext  # v1.00
from functools import partial  # v1.00
from pathlib import Path  # v1.00
import queue  # v1.00
import re  # v1.00

from nicegui import run, ui  # v1.00
from _web.web_i18n import tr  # v1.00
from _web.web_busy import busy  # v1.02
from _web import web_toolbar  # v1.01
from _web.web_zugziel_messages import error_text  # v1.00
from headless import headless_zugziel as data  # v1.00
from headless.headless_zugziel_stations import Stations  # v1.00
import userdata  # v1.00
from _web.web_zugziel_tools import DeviceTools  # v1.00

# COLUMN_WIDTH_EVENT = "e=>{if(e.finished && ['uiColumnResized','autosizeColumns'].includes(e.source))e.api.dispatchEvent({type:'zzaColumnWidths',data:{widths:Object.fromEntries(e.api.getColumnState().map(c=>[c.colId,c.width]))}});}"  # v1.00  # v1.01 (entfallen)
COLUMN_WIDTH_EVENT = "e=>{if(e.finished && ['uiColumnResized','autosizeColumns'].includes(e.source))e.api.dispatchEvent({type:'zzaColumnWidths',data:{widths:Object.fromEntries(e.api.getColumnState().map(c=>[c.colId,Math.round(c.width)]))}});}"  # v1.01

EDITOR_THEME_CSS = """
.zza-editor{--zza-grid-bg:#ffffff;--zza-grid-odd:#edf1f5;--zza-grid-fg:#181d1f;--zza-grid-header:#f3f4f6;--zza-grid-border:#c9cdd2;--zza-grid-hover:#e3effb;--zza-grid-selected:#c7e0fa}
html.mll-grid-dark body.body--dark .zza-editor{--zza-grid-bg:#29313d;--zza-grid-odd:#323d4b;--zza-grid-fg:#edf1f5;--zza-grid-header:#354252;--zza-grid-border:#657382;--zza-grid-hover:#3b4e63;--zza-grid-selected:#365d82}
.zza-editor .ag-root-wrapper{--ag-background-color:var(--zza-grid-bg);--ag-odd-row-background-color:var(--zza-grid-odd);--ag-foreground-color:var(--zza-grid-fg);--ag-text-color:var(--zza-grid-fg);--ag-cell-text-color:var(--zza-grid-fg);--ag-header-text-color:var(--zza-grid-fg);--ag-input-text-color:var(--zza-grid-fg);--ag-input-focus-text-color:var(--zza-grid-fg);--ag-header-background-color:var(--zza-grid-header);--ag-header-foreground-color:var(--zza-grid-fg);--ag-border-color:var(--zza-grid-border);--ag-row-hover-color:var(--zza-grid-hover);--ag-selected-row-background-color:var(--zza-grid-selected)}
body.body--dark .zza-editor{--zza-action-fg:#edf1f5}
body.body--dark .zza-editor .text-grey-7{color:#c4cdd8!important}
body.body--dark .zza-editor .zza-station-tabs .q-tab{color:#b4d7ff}
body.body--dark .zza-editor .zza-station-tabs .q-tab.q-tab--active{color:#b8e4bc}
html.mll-grid-dark body.body--dark .zza-editor .ag-header-cell img{filter:drop-shadow(0 0 1px #ffffff)}
"""  # v1.01: Gleiche Hell-Dunkel-Trennung wie im Programm Generator.


LABELS = ('DCC-Adresse', 'Schalter', 'Bezeichnung', 'Uhrzeit', 'Zugnummer', 'Ziel',  # v1.00
          'Zuglauf 1', 'Zuglauf 2', 'Wagenstand', 'Lauftext')  # v1.00


EMPTY_HINT_RENDERER = """p => {
    const node = document.createElement('span');
    const value = String(p.value ?? '');
    if (!value && p.data?._row === 0) {
        node.textContent = p.hint ?? '';
        node.style.cssText = 'opacity:0.4;font-style:italic;pointer-events:none';
        node.setAttribute('aria-hidden', 'true');
        node.className = 'zza-input-hint';
    } else {
        node.textContent = value;
    }
    return node;
}"""  # v1.00: Reiner Anzeigehinweis; keine Änderungen an den Zellwerten.


SIDE_RENDERER = """p => {
    const box=document.createElement('div');
    box.style.cssText='display:flex;gap:4px;align-items:center;height:100%';
    for (const side of ['L','R']) {
        const button=document.createElement('button');
        const selected=p.value===side;
        button.textContent=side;
        button.type='button';
        button.setAttribute('aria-pressed',String(selected));
        button.style.cssText='width:36px;height:24px;line-height:20px;border:1px solid '+
            (selected?'#1565c0':'#aab4bf')+';border-radius:4px;cursor:pointer;background:'+
            (selected?'#1976d2':'#fff')+';color:'+(selected?'#fff':'#243447');
        button.addEventListener('click',event=>{
            event.stopPropagation();
            p.node.setDataValue('seite',side);
            p.api.refreshCells({rowNodes:[p.node],columns:['seite'],force:true});
        });
        box.appendChild(button);
    }
    return box;
}"""  # v1.00


SWITCH_HEADER = """class {
    init(params) {
        this.element = document.createElement('img');
        this.element.src = '/mll_images_btn/zza_switch.svg';
        this.element.alt = params.displayName;
        this.element.title = params.column.getColDef().headerTooltip || params.displayName;
        this.element.style.cssText = 'width:22px;height:22px;display:block;margin:auto;';
    }
    getGui() { return this.element; }
    refresh() { return false; }
}"""  # v1.00: Eigenes Vektorsymbol statt Text im Schalter-Spaltenkopf.


ROW_DRAG_SELECTION = """e => {
    const root = (document.getElementById('ng-' + e.context.zzaElementId) || document.getElementById('c' + e.context.zzaElementId));
    if (!root || root.dataset.zzaDrag) return;
    root.dataset.zzaDrag = '1';
    let drag = null;
    const rowAt = target => {
        const row = target.closest?.('.ag-row[row-index]');
        return row ? Number(row.getAttribute('row-index')) : null;
    };
    root.addEventListener('pointerdown', event => {
        const index = rowAt(event.target);
        if(event.button !== 0 || index === null || event.target.closest('input,textarea,button,.ag-cell-inline-editing')) return;
        drag = {index, x:event.clientX, y:event.clientY, active:false};
        document.addEventListener('pointerup', () => {
            drag?.box?.remove();
            setTimeout(() => {drag=null;},0);
        }, {once:true});
    });
    root.addEventListener('pointermove', event => {
        if(!drag || !(event.buttons & 1)) return;
        if(Math.hypot(event.clientX-drag.x,event.clientY-drag.y)<6 && !drag.active)return;
        const index = rowAt(event.target);
        if(index === null)return;
        drag.active = true;
        if(!drag.box){drag.box=document.createElement('div');drag.box.style.cssText='position:fixed;pointer-events:none;border:1px solid #1976d2;background:rgba(25,118,210,.08);z-index:10000';document.body.appendChild(drag.box);}
        Object.assign(drag.box.style,{left:Math.min(drag.x,event.clientX)+'px',top:Math.min(drag.y,event.clientY)+'px',width:Math.abs(event.clientX-drag.x)+'px',height:Math.abs(event.clientY-drag.y)+'px'});
        window.getSelection()?.removeAllRanges();
        e.api.forEachNodeAfterFilterAndSort(node => node.setSelected(node.rowIndex >= Math.min(drag.index,index) && node.rowIndex <= Math.max(drag.index,index)));
    });
    root.addEventListener('click', event => {
        if(drag?.active){event.stopPropagation();event.preventDefault();}
        drag = null;
    },true);
}"""  # v1.00: Auswahl über sichtbare Zeilen, ohne AG-Grid-Enterprise.


class AddressChangeCancelled(ValueError):  # v1.00
    """Die Adressänderung wurde vor dem Übernehmen abgebrochen."""  # v1.00


class Editor(DeviceTools):  # v1.00
    def __init__(self, *, embedded=False, pio_provider=None, job_runner=None, on_back=None, controller=None):  # v1.00
        self.embedded = embedded  # v1.00
        self.pio_provider = pio_provider  # v1.00
        self.job_runner = job_runner  # v1.00
        self.on_back = on_back  # v1.00
        self.controller = controller  # v1.00
        self.folder = Path(userdata.data_dir()) / 'Zugzielanzeiger'  # v1.00
        self.stations = Stations(self.folder)  # v1.00
        self.station_id = self.stations.active  # v1.00
        self.station_lock = asyncio.Lock()  # v1.00
        self.station_name = self.stations.entry(self.station_id)['name'] if self.station_id else ''  # v1.00
        self.path = self.stations.path(self.station_id) if self.station_id else self.folder/'Zugzielanzeiger.json'  # v1.00
        self.project = self.stations.load(self.station_id) if self.station_id else data.new_project()  # v1.00
        self._address_basis = copy.deepcopy(self.project)  # v1.00
        self.messages = queue.Queue()  # v1.00
        self.building = False  # v1.00
        self.dialog = None if embedded else ui.dialog().props('maximized persistent')  # v1.00
#         with (self.dialog if self.dialog else nullcontext()), ui.card().classes('w-full h-full no-wrap zza-editor').style('padding:16px;min-height:0;flex:1 1 0;overflow:hidden;') as self.root:  # v1.00  # v1.02 (entfallen)
        with (self.dialog if self.dialog else nullcontext()), ui.card().classes('w-full h-full no-wrap zza-editor').style(f'padding:{0 if embedded else 16}px;min-height:0;flex:1 1 0;overflow:hidden;') as self.root:  # v1.02
            # with ui.row().classes('w-full items-center justify-between'):  # v1.00  # v1.01 (entfallen)
            # with ui.row().classes('items-center gap-3'):  # v1.00  # v1.01 (entfallen)
            # ui.icon('departure_board', size='32px').classes('text-primary')  # v1.00  # v1.01 (entfallen)
            # ui.label(tr('Zugzielanzeiger')).classes('text-h5 font-bold')  # v1.00  # v1.01 (entfallen)
            # self.station_title = ui.badge(self.station_name).props('outline')  # v1.00  # v1.01 (entfallen)
            # self.station_title.set_visibility(bool(self.station_id))  # v1.00  # v1.01 (entfallen)
            # ui.badge('ESP32 · PlatformIO').props('outline')  # v1.00  # v1.01 (entfallen)
            # ui.button(icon='close', on_click=self.close).props('flat round').tooltip(tr('Schließen'))  # v1.00  # v1.01 (entfallen)
            # with ui.row().classes('w-full items-center gap-2') as actions:  # v1.00  # v1.01 (entfallen)
            # def action(label, image, callback):  # v1.00  # v1.01 (entfallen)
            # with ui.button(on_click=callback).props('outline no-caps').classes('column gap-1') as button:  # v1.00  # v1.01 (entfallen)
            # ui.image('/mll_images_btn/'+image).classes('w-12 h-12').props('fit=contain')  # v1.00  # v1.01 (entfallen)
            # ui.label(tr(label))  # v1.00  # v1.01 (entfallen)
            # return button  # v1.00  # v1.01 (entfallen)
            # self.upload_button = action('Übertragen', 'station_upload.png', self.upload_dialog)  # v1.00  # v1.01 (entfallen)
            # action('Bahnhof laden', 'station_import.png', self.load_dialog)  # v1.00  # v1.01 (entfallen)
            # action('Bahnhof exportieren', 'station_export.png', self.export_json)  # v1.00  # v1.01 (entfallen)
            # self.search = ui.input(tr('Suchen'), on_change=lambda e: self.grid.run_grid_method('setGridOption', 'quickFilterText', e.value or '') if getattr(self, 'grid', None) else None).props('dense outlined clearable').classes('ml-auto w-56')  # v1.00  # v1.01 (entfallen)
            # self.station_controls = list(actions.default_slot.children)  # v1.00  # v1.01 (entfallen)
            ui.add_css(EDITOR_THEME_CSS)  # v1.01
            self.build_toolbar()  # v1.01
            for control in self.station_controls:control.set_enabled(bool(self.station_id))  # v1.00
            self.status = ui.label(tr('Bereit')).classes('text-sm text-grey-7')  # v1.00
            with ui.dialog().props('persistent') as self.transfer_dialog, ui.card().classes('w-full max-w-5xl'):  # v1.00
                ui.label(tr('Übertragen')).classes('text-h6')  # v1.00
                self.transfer_title = ui.label('').classes('text-sm')  # v1.00
                self.progress = ui.linear_progress(value=0, size='22px', show_value=False).classes('w-full zza-upload-progress')  # v1.00
                ui.add_css('''
                    .zza-upload-progress .q-linear-progress__model--determinate {
                        transition: none !important;
                        animation: none !important;
                    }
                ''')  # v1.00: Beim ersten echten Wert nicht vom animierten Füllstand rückwärts gleiten.
                with self.progress:  # v1.00
                    ui.label().classes('absolute-center text-black font-bold').bind_text_from(self.progress, 'value', backward=lambda value: f'{value*100:.0f} %')  # v1.00
                self.progress.set_visibility(False)  # v1.00
                self.progress_label = ui.label('').classes('text-sm')  # v1.00
                self.output = ui.log(max_lines=800).classes('w-full').style('height:50vh;min-height:240px;')  # v1.00
                with ui.row().classes('w-full justify-end'):  # v1.00
                    self.transfer_close = ui.button(tr('Schließen'), on_click=self.transfer_dialog.close).props('flat no-caps')  # v1.00
            self._last_progress = -1  # v1.00
            self.content()  # v1.00
            self.add_hints()  # v1.00
        self.timer = ui.timer(0.15, self.drain)  # v1.00
        if self.dialog:  # v1.00
            self.dialog.on('hide', self.cleanup)  # v1.00
        if not self.station_id:ui.timer(0.2, lambda: self.station_dialog(first=True), once=True)  # v1.00

    def build_toolbar(self):  # v1.01
        """Die drei Bahnhofsbefehle nutzen dieselben Knöpfe wie TLE und Programm Generator."""  # v1.01
        self.toolbar_icons = []  # v1.01
        self.toolbar_labels = []  # v1.01
        directory = Path(__file__).resolve().parents[1]  # v1.01
        buttons = []  # v1.01
        with ui.row().classes('w-full items-start gap-1 mll-toolbar zza-toolbar'):  # v1.01
            for label, image, callback in (  # v1.01
                ('Übertragen', 'station_upload.png', self.upload_dialog),  # v1.01
                ('Bahnhof laden', 'station_import.png', self.load_dialog),  # v1.01
                ('Bahnhof exportieren', 'station_export.png', self.export_json),  # v1.01
            ):  # v1.01
                caption = tr(label).replace(' ', '\n', 1)  # v1.01
                button = web_toolbar.build_tool_button(ui, image, caption, tr(label), callback, str(directory/'images_btn'), str(directory/'images'), self.toolbar_icons, self.toolbar_labels)  # v1.01
                button.props(f'aria-label="{tr(label)}"')  # v1.01
                buttons.append(button)  # v1.01
            self.upload_button, self.load_button, self.export_button = buttons  # v1.01
            # self.search = ui.input(tr('Suchen'), on_change=lambda e: self.grid.run_grid_method('setGridOption', 'quickFilterText', e.value or '') if getattr(self, 'grid', None) else None).props('dense outlined clearable').classes('ml-auto w-56')  # v1.01  # v1.01 (entfallen)
            self.search = None  # v1.01
            self.close_button = ui.button(icon='close', on_click=self.close).props('flat round').classes('ml-auto').tooltip(tr('Schließen'))  # v1.01
        self.station_controls = buttons  # v1.01
        self.apply_toolbar_size()  # v1.01

    def apply_toolbar_size(self):  # v1.01
        """Symbol- und Schriftgröße folgen PGIconSize wie im Timeline Editor."""  # v1.01
        try:  # v1.01
            percent = float(self.controller.getConfigData('PGIconSize')) if self.controller is not None else 100  # v1.01
        except (TypeError, ValueError):  # v1.01
            percent = 100  # v1.01
        size = 80 * min(300, percent if percent >= 10 else 100) / 100  # v1.01
        for icon in self.toolbar_icons:  # v1.01
            icon.style(f'width:{size}px')  # v1.01
        for label in self.toolbar_labels:  # v1.01
            label.style(f'font-size:{web_toolbar.label_px(size)}px')  # v1.01

    def open(self):  # v1.00
        self.dialog.open()  # v1.00
        return self  # v1.00

    def cleanup(self):  # v1.00
        self.timer.deactivate()  # v1.00
        self.transfer_dialog.delete()  # v1.00
        if self.dialog:  # v1.00
            self.dialog.delete()  # v1.00

    def station_bar(self):  # v1.00
        ui.add_css("""
            .zza-station-tabs .q-tab {
                background:rgba(66,133,210,.16);color:#24588c;
                border:1px solid rgba(66,133,210,.30);border-radius:5px 5px 0 0;
                margin-right:4px;opacity:1;min-height:34px;
            }
            .zza-station-tabs .q-tab.q-tab--active {
                background:rgba(67,160,71,.20);color:#256a32;
                border-color:rgba(67,160,71,.42);
            }
            .zza-station-tabs .q-tab__indicator {background:#43a047!important;}
        """)  # v1.00
        with ui.row().classes('items-center gap-1').style('max-width:60vw;min-width:120px;'):  # v1.00
            with ui.tabs(value=self.station_id).props('dense no-caps').classes('shrink zza-station-tabs').style('max-width:50vw;') as station_tabs:  # v1.00
                for entry in self.stations.entries:  # v1.00
                    with ui.tab(entry['id'], label=entry['name']).props('no-caps'):  # v1.00
                        with ui.context_menu().props('auto-close'):  # v1.00
                            ui.menu_item(tr('Bahnhof / Steuerung löschen'), on_click=lambda sid=entry['id']: self.delete_station_dialog(sid))  # v1.00
            self.station_tabs = station_tabs  # v1.00
            station_tabs.on_value_change(self.station_changed)  # v1.00
            ui.button(icon='add', on_click=self.station_dialog).props('flat round dense').tooltip(tr('Bahnhof / Steuerung hinzufügen'))  # v1.00

    def activate_station(self, station_id, project):  # v1.00
        self.station_id = station_id  # v1.00
        self.project = project  # v1.00
        self._address_basis = copy.deepcopy(project)  # v1.00
        self.station_name = self.stations.entry(station_id)['name'] if station_id else ''  # v1.00
        self.path = self.stations.path(station_id) if station_id else self.folder/'Zugzielanzeiger.json'  # v1.00
        # if hasattr(self, 'station_title'):  # v1.00  # v1.01 (entfallen)
        # self.station_title.set_text(self.station_name)  # v1.00  # v1.01 (entfallen)
        # self.station_title.set_visibility(bool(station_id))  # v1.00  # v1.01 (entfallen)
        self._last_progress = -1  # v1.00
        self.messages = queue.Queue()  # v1.00
        for control in self.station_controls:control.set_enabled(bool(station_id))  # v1.00
        self.content.refresh()  # v1.00
        self.progress.set_value(0)  # v1.00
        self.progress.set_visibility(False)  # v1.00
        self.progress_label.set_text('')  # v1.00
        self.status.set_text(tr('Aktive Steuerung: {name}', name=self.station_name) if station_id else tr('Bitte zuerst einen Bahnhof oder eine Steuerung anlegen.'))  # v1.00

    async def station_changed(self, event):  # v1.00
        target = event.value  # v1.00
        if target == self.station_id:return  # v1.00
        if self.building:  # v1.00
            self.station_tabs.set_value(self.station_id)  # v1.00
            ui.notify(tr('Es läuft noch ein Vorgang. Bitte warten.'), type='warning')  # v1.00
            return  # v1.00
        async with self.station_lock:  # v1.00
            if self.building:  # v1.00
                self.station_tabs.set_value(self.station_id)  # v1.00
                return  # v1.00
            try:  # v1.00
                if not await self.save_station():  # v1.00
                    self.station_tabs.set_value(self.station_id)  # v1.00
                    return  # v1.00
                async with busy(self):  # v1.02
                    project = self.stations.select(target)  # v1.00
                    self.activate_station(target, project)  # v1.00
            except (ValueError, OSError) as error:  # v1.00
                self.station_tabs.set_value(self.station_id)  # v1.00
                ui.notify(error_text(error), type='negative')  # v1.00

    def station_dialog(self, *, first=False):  # v1.00
        if self.building:  # v1.00
            ui.notify(tr('Es läuft noch ein Vorgang. Bitte warten.'), type='warning')  # v1.00
            return  # v1.00
        with ui.dialog().props('persistent') as dialog, ui.card().classes('w-96 max-w-full'):  # v1.00
            ui.label(tr('Ersten Bahnhof / erste Steuerung anlegen') if first else tr('Bahnhof / Steuerung hinzufügen')).classes('text-h6')  # v1.00
            ui.label(tr('Jeder Reiter hat eigene Zugziele, Gleiszuordnungen sowie USB- und WLAN-Einstellungen.')).classes('text-sm')  # v1.00
            if first and not self.stations.state.get('legacy_migrated') and (self.folder/'Zugzielanzeiger.json').is_file():  # v1.00
                ui.label(tr('Die vorhandene JSON wird für den ersten Reiter übernommen.')).classes('text-sm')  # v1.00
            name = ui.input(tr('Name des Bahnhofs / der Steuerung')).props('outlined autofocus').classes('w-full')  # v1.00
            error_label = ui.label('').classes('text-negative')  # v1.00
            async def create():  # v1.00
                if self.building:return  # v1.00
                async with self.station_lock:  # v1.00
                    if self.building:return  # v1.00
                    try:  # v1.00
                        if not await self.save_station():return  # v1.00
                        station_id, project = self.stations.add(name.value or '')  # v1.00
                        self.activate_station(station_id, project)  # v1.00
                        dialog.close()  # v1.00
                    except (ValueError, OSError) as error:error_label.set_text(error_text(error))  # v1.00
            name.on('keydown.enter', create)  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
                ui.button(tr('Anlegen'), on_click=create).props('no-caps')  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    def delete_station_dialog(self, station_id):  # v1.00
        if self.building:  # v1.00
            ui.notify(tr('Es läuft noch ein Vorgang. Bitte warten.'), type='warning')  # v1.00
            return  # v1.00
        name = self.stations.entry(station_id)['name']  # v1.00
        with ui.dialog() as dialog, ui.card().classes('w-96 max-w-full'):  # v1.00
            ui.label(tr('Bahnhof / Steuerung „{name}“ löschen?', name=name)).classes('text-h6')  # v1.00
            ui.label(tr('Die JSON bleibt als Sicherung erhalten. Andere Steuerungen werden nicht verändert.')).classes('text-sm')  # v1.00
            async def remove():  # v1.00
                if self.building:return  # v1.00
                async with self.station_lock:  # v1.00
                    if self.building:return  # v1.00
                    try:  # v1.00
                        if not await self.save_station():return  # v1.00
                        self.stations.remove(station_id)  # v1.00
                        current = self.stations.active  # v1.00
                        self.activate_station(current, self.stations.load(current) if current else data.new_project())  # v1.00
                        dialog.close()  # v1.00
                    except (ValueError, OSError) as error:ui.notify(error_text(error), type='negative')  # v1.00
            with ui.row().classes('justify-end w-full'):  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
                ui.button(tr('Löschen'), color='negative', on_click=remove).props('no-caps')  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    async def import_station_project(self, candidate):  # v1.00
        if self.building:return False  # v1.00
        # candidate = data.load_project(candidate)  # v1.00  # v1.03 (entfallen)
        candidate = data.import_project(candidate, self.project)  # v1.00  # v1.03
        data.validate_text_rows(candidate['table'])  # v1.00
        async with self.station_lock:  # v1.00
            if self.building:return False  # v1.00
            if not await self.save_station():return False  # v1.00
            async with busy(self):  # v1.02
                self.stations.save(self.station_id, candidate)  # v1.00
                self.project = self.stations.load(self.station_id)  # v1.00
                self._address_basis = copy.deepcopy(self.project)  # v1.00
                self.content.refresh()  # v1.00
            return True  # v1.00

    def text_columns(self):  # v1.00
        widths = data.column_widths(self.project, 'texts')  # v1.00
        return [{'headerName': tr(label), 'headerTooltip': tr('{field}: höchstens {count} Zeichen', field=tr(label), count=data.LIMITS[i-3]) if i >= 3 else tr(label), 'field': f'c{i}', 'editable': i >= 2,  # v1.00
                    'tooltipField': f'c{i}',  # v1.00
                    'width': widths.get(f'c{i}', 100 if i < 5 else 160 if i < 9 else 300),  # v1.00
                    'pinned': 'left' if i < 3 else None,  # v1.00
                    **({'cellEditor': 'agTextCellEditor', 'cellEditorParams': {'maxLength': data.LIMITS[i-3]}} if i >= 3 else {}),  # v1.00
                    **({':cellRenderer': EMPTY_HINT_RENDERER, 'cellRendererParams': {'hint': {3:'12:00', 4:'ICE 123', 5:'Berlin Hbf'}.get(i, tr(label))}} if i >= 2 else {}),  # v1.00
                    **({':valueParser': "p=>{const s=String(p.newValue??'').trim();return /^[0-9]{4}$/.test(s)&&Number(s.slice(0,2))<24&&Number(s.slice(2))<60?s.slice(0,2)+':'+s.slice(2):s;}"} if i == 3 else {}),  # v1.00
                    **({':headerComponent': SWITCH_HEADER, ':cellStyle': '(p)=>({color:p.data._row%2?"#008500":"#c40000",fontWeight:"bold"})'} if i == 1 else {})}  # v1.00
                   for i, label in enumerate(LABELS)]  # v1.00

    def rail_columns(self):  # v1.00
        columns = [  # v1.00
            {'field': 'gleis', 'headerName': tr('Gleis'), 'editable': True, ':cellRenderer': EMPTY_HINT_RENDERER, 'cellRendererParams': {'hint':'1'}},  # v1.00
            {'field': 'seite', 'headerName': tr('Seite (L/R)'), 'editable': False, 'width': 130, ':cellRenderer': SIDE_RENDERER},  # v1.00
            {'field': 'pins', 'headerName': tr('Kanäle auswählen') if self.project['config'].get('use_i2c', True) else tr('Kanäle / GPIO, mit Komma getrennt'), 'editable': not bool(self.project['config'].get('use_i2c', True)), 'flex': 1, ':cellRenderer': EMPTY_HINT_RENDERER, 'cellRendererParams': {'hint':'0'}}]  # v1.00
        widths = data.column_widths(self.project, 'rails')  # v1.00
        for column in columns:  # v1.00
            if column['field'] in widths:  # v1.00
                column.pop('flex', None)  # v1.00
                column['width'] = widths[column['field']]  # v1.00
        return columns  # v1.00

    async def column_widths_changed(self, event, station_id, table):  # v1.00
        async with self.station_lock:  # v1.00
            if station_id != self.station_id:return  # v1.00
            widths = (event.args or {}).get('data', {}).get('widths', {})  # v1.00
            valid = data.column_widths({'view': {'column_widths': {table: widths}}}, table)  # v1.00
            if not valid or valid == data.column_widths(self.project, table):return  # v1.00
            data.remember_column_widths(self.project, table, valid)  # v1.00
            try:  # v1.00
                saved = self.stations.load(station_id)  # v1.00
                data.remember_column_widths(saved, table, valid)  # v1.00
                self.stations.save(station_id, saved)  # v1.00: Nur Layout speichern, keine noch unbestätigten Einstellungen übernehmen.
            except (ValueError, OSError) as error:ui.notify(error_text(error), type='negative')  # v1.00

    @ui.refreshable  # v1.00
    def content(self):  # v1.00
        if not self.station_id:  # v1.00
            ui.label(tr('Bitte zuerst einen Bahnhof oder eine Steuerung anlegen.'))  # v1.00
            ui.button(tr('Bahnhof / Steuerung anlegen'), icon='add', on_click=self.station_dialog).props('no-caps')  # v1.00
            return  # v1.00
        with ui.row().classes('w-full items-center gap-6'):  # v1.00
            with ui.tabs().props('dense inline-label no-caps align=left').classes('shrink-0') as tabs:  # v1.00
                texts = ui.tab(tr('Zugziele'), icon='list_alt')  # v1.00
                # ui.button(tr('Einstellungen'), icon='settings', color=None, on_click=lambda: self.settings_dialog.open()).props('flat no-caps').classes('shrink-0 rounded-none').style('min-height:48px;padding:0 16px;font-size:14px;font-weight:500;color:#000000 !important;background:transparent !important;box-shadow:none !important;').classes('[&_.q-icon]:text-[18px]')  # v1.00  # v1.01 (entfallen)
                ui.button(tr('Einstellungen'), icon='settings', color=None, on_click=lambda: self.settings_dialog.open()).props('flat no-caps').classes('shrink-0 rounded-none').style('min-height:48px;padding:0 16px;font-size:14px;font-weight:500;color:var(--zza-action-fg,#000000) !important;background:transparent !important;box-shadow:none !important;').classes('[&_.q-icon]:text-[18px]')  # v1.00  # v1.01
                rails = ui.tab(tr('Gleiszuordnung'), icon='view_module').tooltip(tr('Gleiszuordnung'))  # v1.00
                # with ui.button(tr('Steuerung'), icon='settings_remote', color=None).props('flat no-caps').classes('shrink-0 rounded-none').style('min-height:48px;padding:0 16px;font-size:14px;font-weight:500;color:#000000 !important;background:transparent !important;box-shadow:none !important;').classes('[&_.q-icon]:text-[18px]'):  # v1.00  # v1.01 (entfallen)
                with ui.button(tr('Steuerung'), icon='settings_remote', color=None).props('flat no-caps').classes('shrink-0 rounded-none').style('min-height:48px;padding:0 16px;font-size:14px;font-weight:500;color:var(--zza-action-fg,#000000) !important;background:transparent !important;box-shadow:none !important;').classes('[&_.q-icon]:text-[18px]'):  # v1.00  # v1.01
                    with ui.menu():  # v1.00
                        ui.menu_item(tr('DCC-Adressübersicht'), on_click=self.address_dialog)  # v1.00
                        ui.separator()  # v1.00
                        for label, operation in [('Gerätestand und Hardwarediagnose','diagnose'),('Anzeige identifizieren','identify'),('Konfiguration vom Gerät abrufen','read')]:  # v1.00
                            ui.menu_item(tr(label), on_click=lambda op=operation:self.device_dialog(op))  # v1.00
            self.station_bar()  # v1.00
            search_value = self.search.value if self.search is not None else ''  # v1.01
            self.search = ui.input(tr('Suchen'), value=search_value, on_change=lambda e: self.grid.run_grid_method('setGridOption', 'quickFilterText', e.value or '') if getattr(self, 'grid', None) else None).props('dense outlined clearable').classes('ml-auto w-56')  # v1.01
        self.tabs, self.texts_tab, self.rails_tab = tabs, texts, rails  # v1.00
        tabs.on_value_change(self.section_changed)  # v1.00
        self.ensure_spare_rows()  # v1.00
        self.rail_rows = [{'gleis': r.get('gleis', ''), 'seite': r.get('seite', ''), 'pins': ', '.join(map(str, r.get('pins', []))), '_row': i} for i, r in enumerate(self.project['rails'])]  # v1.00
        self.build_settings_dialog()  # v1.00
        with ui.tab_panels(tabs, value=texts).props('keep-alive').classes('w-full grow').style('min-height:0;flex:1 1 0;overflow:hidden;'):  # v1.00
            with ui.tab_panel(texts).classes('p-1 flex flex-col no-wrap').style('height:100%;min-height:0;overflow:hidden;'):  # v1.00
                columns = self.text_columns()  # v1.00
                self.grid = ui.aggrid({'columnDefs': columns, 'rowData': self.rows(),  # v1.00
                                      'defaultColDef': {'resizable': True, 'minWidth': 40, 'maxWidth': 4000, 'sortable': False, 'filter': False, 'suppressMovable': True, 'lockPosition': True, 'suppressHeaderMenuButton': True},  # v1.00
                                      'suppressMovableColumns': True, 'enableBrowserTooltips': True, ':onColumnResized': COLUMN_WIDTH_EVENT,  # v1.00
                                      'quickFilterText': self.search.value or '',  # v1.00
                                      'rowSelection': 'multiple', 'rowMultiSelectWithClick': False, 'stopEditingWhenCellsLoseFocus': True,  # v1.00
                                      ':onGridReady': ROW_DRAG_SELECTION,  # v1.00
                                      ':onCellKeyDown': "e=>{if(e.api.getEditingCells().length)return;if((e.event.ctrlKey||e.event.metaKey)&&['c','v'].includes(e.event.key.toLowerCase())){e.event.preventDefault();e.api.dispatchEvent({type:e.event.key.toLowerCase()==='c'?'copyRows':'pasteRows'});}}",  # v1.00
                                      ':onCellContextMenu': 'e => {if(!e.node.isSelected()){e.api.deselectAll();e.node.setSelected(true);}}',  # v1.00
                    ':onCellFocused': 'e => {if(e.rowIndex!==null)e.api.dispatchEvent({type:"spareRowFocused",data:e.api.getDisplayedRowAtIndex(e.rowIndex)?.data});}',  # v1.00
                                      ':getRowId': '(p)=>String(p.data._row)', 'rowHeight': 30},  # v1.00
                                     # auto_size_columns=False).classes('w-full').style('height:0;min-height:0;flex:1 1 0;--ag-odd-row-background-color:#edf1f5;--ag-background-color:#ffffff;')  # v1.00  # v1.01 (entfallen)
                                     auto_size_columns=False).classes('w-full').style('height:0;min-height:0;flex:1 1 0;--ag-odd-row-background-color:var(--zza-grid-odd);--ag-background-color:var(--zza-grid-bg);')  # v1.00  # v1.01
                self.grid.options['context'] = {'zzaElementId': self.grid.id}  # v1.00
                station_id = self.station_id  # v1.00
                with ui.context_menu().props('auto-close'):  # v1.00
                    ui.menu_item(tr('Zugziel-Vorschau'), on_click=lambda sid=station_id: self.preview_context_row(sid))  # v1.00
                    ui.menu_item(tr('Ausgewählte Zeilen kopieren'), on_click=lambda sid=station_id: self.copy_context_row(sid))  # v1.00
                    self.paste_row_item = ui.menu_item(tr('Kopierte Zeilen einfügen'), on_click=lambda sid=station_id: self.paste_context_row(sid))  # v1.00
                    self.paste_row_item.set_enabled(getattr(self, '_row_clipboard', None) is not None)  # v1.00
                    ui.menu_item(tr('Ausgewählte Zeilen löschen'), on_click=lambda sid=station_id: self.delete_context_row(sid))  # v1.00
                self.grid.on('copyRows', lambda e, sid=station_id: self.copy_context_row(sid))  # v1.00
                self.grid.on('pasteRows', lambda e, sid=station_id: self.paste_context_row(sid))  # v1.00
                self.grid.on('spareRowFocused', lambda e, sid=station_id: self.extend_rows(e, sid))  # v1.00
                self.grid.on('zzaColumnWidths', lambda e, sid=station_id: self.column_widths_changed(e, sid, 'texts'))  # v1.00
                self.grid.on('cellValueChanged', lambda e, sid=station_id: self.changed(e, sid))  # v1.00
            with ui.tab_panel(rails).classes('flex flex-col no-wrap').style('height:100%;min-height:0;overflow:hidden;'):  # v1.00
                ui.label(tr('I²C-Multiplexer: Kanal 0–31. Direkte SDA-Umschaltung: ESP32-GPIO.')).classes('text-sm mb-3')  # v1.00
                self.rail_grid = ui.aggrid({'columnDefs': self.rail_columns(),  # v1.00
                    'rowData': self.rail_rows, 'rowSelection': 'single',  # v1.00
                    ':onCellKeyDown': 'e => {if(e.column.getColId()==="pins" && ["Enter"," "].includes(e.event.key)){e.event.preventDefault();e.api.dispatchEvent({type:"channelPick",data:e.data,colId:"pins",column:e.column});}}',  # v1.00
                    ':getRowId': '(p)=>String(p.data._row)',  # v1.00
                    ':onCellContextMenu': 'e => {if(!e.node.isSelected()){e.api.deselectAll();e.node.setSelected(true);}}',  # v1.00
                    ':onCellFocused': 'e => {if(e.rowIndex!==null)e.api.dispatchEvent({type:"spareRowFocused",data:e.api.getDisplayedRowAtIndex(e.rowIndex)?.data});}',  # v1.00
                    'suppressMovableColumns': True, 'enableBrowserTooltips': True, ':onColumnResized': COLUMN_WIDTH_EVENT,  # v1.00
                    # 'stopEditingWhenCellsLoseFocus': True, 'defaultColDef': {'resizable': True, 'minWidth': 40, 'maxWidth': 4000, 'sortable': False, 'filter': False, 'suppressMovable': True, 'lockPosition': True, 'suppressHeaderMenuButton': True}}, auto_size_columns=False).classes('w-full').style('height:0;min-height:0;flex:1 1 0;--ag-odd-row-background-color:#edf1f5;--ag-background-color:#ffffff;')  # v1.00  # v1.01 (entfallen)
                    'stopEditingWhenCellsLoseFocus': True, 'defaultColDef': {'resizable': True, 'minWidth': 40, 'maxWidth': 4000, 'sortable': False, 'filter': False, 'suppressMovable': True, 'lockPosition': True, 'suppressHeaderMenuButton': True}}, auto_size_columns=False).classes('w-full').style('height:0;min-height:0;flex:1 1 0;--ag-odd-row-background-color:var(--zza-grid-odd);--ag-background-color:var(--zza-grid-bg);')  # v1.00  # v1.01
                with ui.context_menu().props('auto-close'):  # v1.00
                    ui.menu_item(tr('Zeile löschen'), on_click=lambda sid=station_id: self.delete_context_row(sid, rails=True))  # v1.00
                self.rail_grid.on('spareRowFocused', lambda e, sid=station_id: self.extend_rows(e, sid, rails=True))  # v1.00
                self.rail_grid.on('cellClicked', lambda e, sid=station_id: self.channel_dialog(e, sid))  # v1.00
                self.rail_grid.on('channelPick', lambda e, sid=station_id: self.channel_dialog(e, sid))  # v1.00
                self.rail_grid.on('zzaColumnWidths', lambda e, sid=station_id: self.column_widths_changed(e, sid, 'rails'))  # v1.00
                self.rail_grid.on('cellValueChanged', lambda e, sid=station_id: self.changed_rail(e, sid))  # v1.00
                ui.label(tr('Auf das Kanalfeld klicken, um Kanäle auszuwählen oder zu entfernen.') if self.project['config'].get('use_i2c', True) else tr('Zum Entfernen einer Zuordnung das Kanalfeld leeren.')).classes('text-sm text-grey-7')  # v1.00

        self.add_hints()  # v1.00

    def build_settings_dialog(self):  # v1.00
        with ui.dialog().props('persistent') as self.settings_dialog, ui.card().classes('w-full').style('max-width:900px;max-height:90vh;overflow:auto;'):  # v1.00
            ui.label(tr('Einstellungen')).classes('text-h6')  # v1.00
            with ui.row().classes('w-full items-start gap-6'):  # v1.00
                with ui.column().classes('grow gap-3'):  # v1.00
                    for label, key in [('WLAN-Name', 'ssid'), ('Hostname', 'hostname')]:  # v1.00
                        ui.input(tr(label)).bind_value(self.project['config'], key).props('outlined dense').classes('w-full')  # v1.00
                    ui.input(tr('WLAN-Passwort'), password=True, password_toggle_button=True).bind_value(self.project['config'], 'password').props('outlined dense').classes('w-full')  # v1.00
                    ui.input(tr('OTA-Passwort (neue Firmware)'), password=True,  # v1.00
                             password_toggle_button=True).bind_value(self.project['config'], 'ota_password').props('outlined dense').classes('w-full')  # v1.00
                    ui.label(tr('Wird mit der nächsten Firmware gesetzt. Beim WLAN-Upload das bisherige OTA-Passwort verwenden.')).classes('text-sm text-grey-7')  # v1.00
                    ui.select(['SSD1306', 'SSD1312', 'SSD1316'], label=tr('Displaytyp')).bind_value(self.project['config'], 'display_type').props('outlined dense').classes('w-full')  # v1.00
                with ui.column().classes('grow gap-3'):  # v1.00
                    ui.number(tr('Erste DCC-Adresse'), min=1, max=2048, precision=0).bind_value(self.project['config'], 'first_dcc_addr').props('outlined dense').on('blur', self.refresh_addresses)  # v1.00
                    for label, key in [('DCC verwenden', 'use_dcc'), ('Gleise gruppieren', 'use_grp'), ('Display um 180° drehen', 'set_rotation'), ('I²C-Multiplexer verwenden', 'use_i2c'), ('Zufälliger Wechsel', 'random')]:  # v1.00
                        checkbox = ui.checkbox(tr(label)).bind_value(self.project['config'], key)  # v1.00
                        if key in ('use_grp', 'use_i2c'):checkbox.on('update:model-value', self.refresh_addresses)  # v1.00
                    with ui.row():  # v1.00
                        for label, key in [('Minimale Zeit (s)', 'min_time'), ('Maximale Zeit (s)', 'max_time')]:  # v1.00
                            ui.number(tr(label), min=1, max=86400, precision=0).bind_value(self.project['config'], key).props('outlined dense').classes('w-40')  # v1.00
            ui.label(tr('Die GPIO-Belegung entspricht der ursprünglichen ESP32-Steuerungsplatine.')).classes('text-sm text-grey-7 mt-4')  # v1.00
            async def close_settings():  # v1.00
                if await self.save():self.settings_dialog.close()  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Schließen'), on_click=close_settings).props('flat no-caps')  # v1.00

    def ensure_spare_rows(self):  # v1.00
        for key, limit, blank in [('table', 2000, ['']*10), ('rails', 64, {'gleis': '', 'seite': 'L', 'pins': []})]:  # v1.00
            rows = self.project[key]  # v1.00
            empty = (lambda r: not any(str(v).strip() for v in r[2:])) if key == 'table' else (lambda r: not r.get('gleis') and not r.get('pins'))  # v1.00
            trailing = 0  # v1.00
            for row in reversed(rows):  # v1.00
                if not empty(row):break  # v1.00
                trailing += 1  # v1.00
            rows.extend(copy.deepcopy(blank) for _ in range(min(max(0, 5-trailing), limit-len(rows))))  # v1.00

    def extend_rows(self, event, station_id=None, rails=False):  # v1.00
        if station_id is not None and station_id != self.station_id:return  # v1.00
        row = event.args.get('data') or {}  # v1.00
        rows = self.rail_rows if rails else self.project['table']  # v1.00
        if row.get('_row') != len(rows)-1:return  # v1.00
        count = min(5, (64 if rails else 2000)-len(rows))  # v1.00
        added = []  # v1.00
        for _ in range(count):  # v1.00
            index = len(rows)  # v1.00
            rows.append({'gleis': '', 'seite': 'L', 'pins': '', '_row': index} if rails else ['']*10)  # v1.00
            added.append(rows[-1] if rails else self.rows()[-1])  # v1.00
        if added:  # v1.00
            grid = self.rail_grid if rails else self.grid  # v1.00
            grid.run_grid_method('applyTransaction', {'add': added})  # v1.00

    def upload_dialog(self):  # v1.00
        with ui.dialog() as dialog, ui.card():  # v1.00
            ui.label(tr('Übertragen')).classes('text-h6')  # v1.00
            async def configuration():  # v1.00
                dialog.close()  # v1.00
                await self.device_dialog('upload')  # v1.00
            ui.button(tr('Nur Konfiguration übertragen'), icon='sync', on_click=configuration)  # v1.00
            ui.label(tr('Firmware übertragen')).classes('font-bold')  # v1.00
            with ui.row():  # v1.00
                async def usb():  # v1.00
                    dialog.close()  # v1.00
                    await self.usb_dialog()  # v1.00
                ui.button(tr('Über USB übertragen'), icon='usb', on_click=usb)  # v1.00
                ui.button(tr('Über WLAN übertragen'), icon='wifi', on_click=lambda: (dialog.close(), self.wlan_dialog()))  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat')  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    def rows(self):  # v1.00
        try:  # v1.00
            first = data.message_start(self.project)  # v1.00
        except (ValueError, KeyError, UnicodeError):  # v1.00
            first = None  # v1.00: Ohne gültige Gleiszuordnung keine scheinbar aktive Adresse anzeigen.
        return [{**{f'c{i}': value for i, value in enumerate(row)}, 'c0': str(first+n//2) if first is not None and any(str(v).strip() for v in row[2:]) else '', 'c1': '■' if first is not None and any(str(v).strip() for v in row[2:]) else '', '_row': n}  # v1.00
                for n, row in enumerate(self.project['table'])]  # v1.00

    def parsed_rails(self):  # v1.00
        return [{'gleis': str(r.get('gleis') or '').strip(), 'seite': str(r.get('seite') or '').upper(),  # v1.00
                 'pins': [int(p.strip()) for p in str(r.get('pins') or '').replace(';', ',').split(',') if p.strip()]} for r in self.rail_rows]  # v1.00

    async def section_changed(self, event):  # v1.00
        value = event.value.props['name'] if hasattr(event.value, 'props') else event.value  # v1.00
        if value == self.texts_tab.props['name']:await self.refresh_addresses()  # v1.00

    async def refresh_addresses(self):  # v1.00
        async with self.station_lock:  # v1.00
            await self._refresh_addresses()  # v1.00

    async def _refresh_addresses(self):  # v1.00
        try:  # v1.00
            candidate = {**self.project, 'rails': self.parsed_rails()}  # v1.00
            data.message_start(candidate)  # v1.00: Unvollständige Eingaben erst nach Ergänzung übernehmen.
        except (ValueError, KeyError, UnicodeError):  # v1.00
            return  # v1.00
        if not await self.approve_addresses(candidate):return  # v1.00
        self.project['rails'] = candidate['rails']  # v1.00
        self.grid.run_grid_method('applyTransaction', {'update': self.rows()})  # v1.00

    async def confirm_address_shift(self, old, new):  # v1.00
        with ui.dialog().props('persistent') as dialog, ui.card().classes('w-full').style('max-width:560px'):  # v1.00
            ui.label(tr('DCC-Adressen verschieben')).classes('text-h6')  # v1.00
            ui.label(tr('Alle bereits belegten Zugziel-Adressen dieses Bahnhofs verschieben sich nach hinten: Die erste Adresse ändert sich von {old} auf {new} (+{shift}).', old=old, new=new, shift=new-old))  # v1.00
            ui.label(tr('Bitte sichern Sie den Bahnhof vorher mit „Bahnhof exportieren“. Bereits verwendete DCC-Zuordnungen müssen anschließend angepasst werden.'))  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Trotzdem weiter'), on_click=lambda: dialog.submit(True))  # v1.00
                ui.button(tr('Abbrechen'), on_click=lambda: dialog.submit(False)).props('flat')  # v1.00
        return bool(await dialog)  # v1.00

    async def approve_addresses(self, candidate):  # v1.00
        basis = getattr(self, '_address_basis', self.project)  # v1.00
        try:  # v1.00
            new = data.message_start(candidate)  # v1.00
        except (ValueError, KeyError, UnicodeError):  # v1.00
            return True  # v1.00: Entwürfe weiterhin speicherbar, Firmware validiert vollständig.
        try:  # v1.00
            old = data.message_start(basis)  # v1.00
        except (ValueError, KeyError, UnicodeError):  # v1.00
            self._address_basis = copy.deepcopy(candidate)  # v1.00
            return True  # v1.00
        occupied = any(any(str(v).strip() for v in row[2:]) for row in candidate['table'])  # v1.00
        if new > old and occupied and not await self.confirm_address_shift(old, new):  # v1.00
            self.project['rails'] = copy.deepcopy(basis['rails'])  # v1.00
            for key in ('first_dcc_addr', 'use_grp', 'use_i2c'):  # v1.00
                self.project['config'][key] = basis['config'][key]  # v1.00
            count = len(self.rail_rows)  # v1.00
            self.rail_rows = [{'gleis': r.get('gleis', ''), 'seite': r.get('seite', 'L'), 'pins': ', '.join(map(str, r.get('pins', []))), '_row': i} for i, r in enumerate(basis['rails'])]  # v1.00
            for i in range(len(self.rail_rows), count):  # v1.00
                self.rail_rows.append({'gleis': '', 'seite': 'L', 'pins': '', '_row': i})  # v1.00
            self.rail_grid.run_grid_method('setGridOption', 'rowData', self.rail_rows)  # v1.00
            self.grid.run_grid_method('applyTransaction', {'update': self.rows()})  # v1.00
            return False  # v1.00
        self._address_basis = copy.deepcopy(candidate)  # v1.00
        return True  # v1.00

    def changed(self, event, station_id=None):  # v1.00
        if station_id is not None and station_id != self.station_id:return  # v1.00
        row = event.args['data']  # v1.00
        row['c3'] = data.normalize_time(row.get('c3', '') or '')  # v1.00
        index = int(row['_row'])  # v1.00
        values = [str(row.get(f'c{i}', '') or '') for i in range(10)]  # v1.00
        try:data.validate_text_rows([values], start_row=index+1)  # v1.00
        except ValueError as error:ui.notify(error_text(error), type='negative')  # v1.00
        else:self.project['table'][index] = values  # v1.00
        self.grid.run_grid_method('applyTransaction', {'update': [self.rows()[int(row['_row'])]]})  # v1.00: Raster und Scrollposition erhalten.

    async def channel_dialog(self, event, station_id):  # v1.00
        if getattr(self, '_channel_picker_busy', False):return  # v1.00
        self._channel_picker_busy = True  # v1.00
        try:  # v1.00
            result = await self._channel_dialog(event, station_id)  # v1.00
        finally:  # v1.00
            self._channel_picker_busy = False  # v1.00
        if isinstance(result,tuple) and result[0]=='identify':await self.device_dialog('identify',channel=result[1])  # v1.00

    async def _channel_dialog(self, event, station_id):  # v1.00
        if event.args.get('colId') != 'pins' or station_id != self.station_id:return  # v1.00
        if not self.project['config'].get('use_i2c', True) or self.building:return  # v1.00
        await self.rail_grid.run_grid_method('stopEditing', timeout=5)  # v1.00: Offene Zelländerungen vor dem Sperren verarbeiten.
        async with self.station_lock:  # v1.00
            if station_id != self.station_id:return  # v1.00
            rows = await self.rail_grid.get_client_data(timeout=5)  # v1.00
            rows.sort(key=lambda r: int(r['_row']))  # v1.00
            index = int(event.args['data']['_row'])  # v1.00
            try:  # v1.00
                owners = data.channel_owners(rows, index)  # v1.00
                selected = set(data.channel_values(rows[index].get('pins', '')))  # v1.00
            except (ValueError, KeyError, IndexError) as error:  # v1.00
                ui.notify(error_text(error), type='negative')  # v1.00
                return  # v1.00
            with ui.dialog().props('persistent') as dialog, ui.card().classes('w-full').style('max-width:980px;'):  # v1.00
                ui.label(tr('Kanäle für Gleis {track} – {side}', track=rows[index].get('gleis') or '–', side=rows[index].get('seite') or '–')).classes('text-h6')  # v1.00
                ui.label(tr('Kanäle anklicken. Bereits anderweitig belegte Kanäle sind gesperrt.')).classes('text-sm text-grey-7')  # v1.00
                self.channel_board(selected, owners=owners)  # v1.00
                with ui.row().classes('items-center gap-4 text-sm'):  # v1.00
                    ui.button(tr('Anzeige identifizieren'),icon='visibility',on_click=lambda:dialog.submit(('identify',min(selected) if selected else 0)))  # v1.00
                    ui.label(tr('Weiß: frei · Blau: ausgewählt · Grau: belegt'))  # v1.00
                with ui.row().classes('w-full justify-end'):  # v1.00
                    ui.button(tr('Übernehmen'), on_click=lambda: dialog.submit(sorted(selected)))  # v1.00
                    ui.button(tr('Abbrechen'), on_click=lambda: dialog.submit(None)).props('flat')  # v1.00
            result = await dialog  # v1.00
            if result is None:return  # v1.00
            if isinstance(result,tuple):return result  # v1.00
            try:  # v1.00
                data.assign_channels(rows, index, result)  # v1.00: Dieselbe Sperre auch beim Übernehmen prüfen.
            except ValueError as error:  # v1.00
                ui.notify(error_text(error), type='negative')  # v1.00
                return  # v1.00
            self.rail_rows = rows  # v1.00
            self.rail_rows[index]['pins'] = ', '.join(map(str, result))  # v1.00
            await self._refresh_addresses()  # v1.00: Bestehende DCC-Rückfrage beibehalten.
            self.rail_grid.run_grid_method('applyTransaction', {'update': [self.rail_rows[index]]})  # v1.00

    async def changed_rail(self, event, station_id=None):  # v1.00
        async with self.station_lock:  # v1.00
            if station_id is not None and station_id != self.station_id:return  # v1.00
            row = event.args['data']  # v1.00
            self.rail_rows[int(row['_row'])] = dict(row)  # v1.00
            await self._refresh_addresses()  # v1.00: Sofort neu berechnen, nicht erst beim Reiterwechsel.

    async def collect(self):  # v1.00
        candidate = copy.deepcopy(self.project)  # v1.00
        active = self.tabs.value  # v1.00
        active = active.props['name'] if hasattr(active, 'props') else active  # v1.00
        if active == self.texts_tab.props['name']:  # v1.00
            await self.grid.run_grid_method('stopEditing', timeout=5)  # v1.00
            rows = await self.grid.get_client_data(timeout=5)  # v1.00
            rows.sort(key=lambda r: int(r['_row']))  # v1.00
            candidate['table'] = [[str(r.get(f'c{i}', '') or '') for i in range(10)] for r in rows]  # v1.00
        if active == self.rails_tab.props['name']:  # v1.00
            await self.rail_grid.run_grid_method('stopEditing', timeout=5)  # v1.00
            self.rail_rows = await self.rail_grid.get_client_data(timeout=5)  # v1.00
            self.rail_rows.sort(key=lambda r: int(r['_row']))  # v1.00
        candidate['rails'] = []  # v1.00
        for r in self.rail_rows:  # v1.00
            values = str(r.get('pins') or '').replace(';', ',').split(',')  # v1.00
            pins = [int(p.strip()) for p in values if p.strip()]  # v1.00
            candidate['rails'].append({'gleis': str(r.get('gleis') or '').strip(), 'seite': str(r.get('seite') or '').upper(), 'pins': pins})  # v1.00
        normalized = data.load_project(candidate)  # v1.00
        data.validate_text_rows(normalized['table'])  # v1.00
        if not await self.approve_addresses(normalized):raise AddressChangeCancelled()  # v1.00
        config = self.project['config']  # v1.00
        config.update(normalized['config'])  # v1.00
        normalized['config'] = config  # v1.00
        self.project.update(normalized)  # v1.00
        return self.project  # v1.00

    async def save(self):  # v1.00
        async with self.station_lock:  # v1.00
            return await self.save_station()  # v1.00

    async def save_station(self):  # v1.00
        if self.station_id is None:return True  # v1.00
        try:  # v1.00
            project=await self.collect()  # v1.02: Eine nötige Rückfrage nicht mit der Ladeanzeige überdecken.
            async with busy(self):self.stations.save(self.station_id,project)  # v1.02
            self.status.set_text(tr('Gespeichert'))  # v1.00
            return True  # v1.00
        except AddressChangeCancelled:  # v1.00
            return False  # v1.00
        except (ValueError, OSError) as error:  # v1.00
            ui.notify(error_text(error), type='negative')  # v1.00
            return False  # v1.00

    async def close(self):  # v1.00
        if self.building:  # v1.00
            ui.notify(tr('Kompilierung läuft. Bitte warten.'), type='warning')  # v1.00
        elif await self.save():  # v1.00
            if self.dialog:  # v1.00
                self.dialog.close()  # v1.00
            elif self.on_back:  # v1.00
                self.on_back()  # v1.00

    async def add_row(self):  # v1.00
        if await self.save():  # v1.00
            self.project['table'].append(['']*10)  # v1.00
            self.grid.options['rowData'] = self.rows()  # v1.00
            self.grid.update()  # v1.00

    async def copy_context_row(self, station_id):  # v1.00
        if station_id != self.station_id or self.building:return  # v1.00
        selected = await self.grid.get_selected_rows()  # v1.00
        if not selected:return  # v1.00
        async with self.station_lock:  # v1.00
            if station_id != self.station_id or not await self.save_station():return  # v1.00
            indices = sorted({int(row['_row']) for row in selected})  # v1.00
            if any(not 0 <= i < len(self.project['table']) for i in indices):return  # v1.00
            self._row_clipboard = [list(self.project['table'][i][2:]) for i in indices]  # v1.00: Adressen und Schalter niemals kopieren.
            self.paste_row_item.enable()  # v1.00

    async def paste_context_row(self, station_id):  # v1.00
        if station_id != self.station_id or self.building:return  # v1.00
        contents = getattr(self, '_row_clipboard', None)  # v1.00
        if not contents:return  # v1.00
        selected = await self.grid.get_selected_rows()  # v1.00
        if not selected:return  # v1.00
        async with self.station_lock:  # v1.00
            if station_id != self.station_id or not await self.save_station():return  # v1.00
            index = min(int(row['_row']) for row in selected)  # v1.00
            original = copy.deepcopy(self.project['table'])  # v1.00
            try:  # v1.00
                indices = data.paste_rows(self.project, index, contents)  # v1.00
                self.ensure_spare_rows()  # v1.00
                self.stations.save(station_id, self.project)  # v1.00
            except (ValueError, OSError) as error:  # v1.00
                self.project['table'] = original  # v1.00
                ui.notify(error_text(error), type='negative')  # v1.00
                return  # v1.00
            rows = self.rows()  # v1.00
            self.grid.options['rowData'] = rows  # v1.00
            await self.grid.run_grid_method('setGridOption', 'rowData', rows)  # v1.00
            await self.grid.run_grid_method('ensureIndexVisible', indices[0], 'middle')  # v1.00

    async def delete_context_row(self, station_id, rails=False):  # v1.00
        if station_id != self.station_id or self.building:return  # v1.00
        grid = self.rail_grid if rails else self.grid  # v1.00
        selected = await grid.get_selected_rows()  # v1.00
        if not selected or station_id != self.station_id:return  # v1.00
        indices = sorted({int(row['_row']) for row in selected})  # v1.00
        index = indices[0]  # v1.00
        async with self.station_lock:  # v1.00
            if station_id != self.station_id or not await self.save_station():return  # v1.00
            if rails:  # v1.00
                self.rail_rows[index] = {'gleis': '', 'seite': 'L', 'pins': '', '_row': index}  # v1.00
                self.project['rails'][index] = {'gleis': '', 'seite': 'L', 'pins': []}  # v1.00
                updated = [self.rail_rows[index]]  # v1.00
                await self._refresh_addresses()  # v1.00
            else:  # v1.00
                original = copy.deepcopy(self.project['table'])  # v1.00
                data.clear_rows(self.project, indices)  # v1.00: DCC-Plätze nicht verschieben.
                rows = self.rows()  # v1.00
                updated = [rows[i] for i in indices]  # v1.00
            try:self.stations.save(station_id, self.project)  # v1.00
            except (ValueError, OSError) as error:  # v1.00
                if not rails:self.project['table'] = original  # v1.00
                ui.notify(error_text(error), type='negative')  # v1.00
                return  # v1.00
            grid.run_grid_method('applyTransaction', {'update': updated})  # v1.00

    async def delete_rows(self):  # v1.00
        selected = await self.grid.get_selected_rows()  # v1.00
        if selected and await self.save():  # v1.00
            indices = {int(r['_row']) for r in selected}  # v1.00
            data.clear_rows(self.project, indices)  # v1.00: DCC-Plätze erhalten
            self.stations.save(self.station_id, self.project)  # v1.00
            self.grid.options['rowData'] = self.rows()  # v1.00
            self.grid.update()  # v1.00

    async def add_rail(self):  # v1.00
        if await self.save():  # v1.00
            self.project['rails'].append({'gleis': '', 'seite': 'L', 'pins': []})  # v1.00
            i = len(self.project['rails']) - 1  # v1.00
            self.rail_rows.append({'gleis': '', 'seite': 'L', 'pins': '', '_row': i})  # v1.00
            self.rail_grid.options['rowData'] = self.rail_rows  # v1.00
            self.rail_grid.update()  # v1.00: Reiter bleibt aktiv, keine vollständige Neuerstellung

    def load_dialog(self):  # v1.00
        with ui.dialog() as dialog, ui.card().classes('w-96'):  # v1.00
            ui.label(tr('Zugzielanzeiger-Datei laden')).classes('text-h6')  # v1.00
            async def uploaded(event):  # v1.00
                try:  # v1.00
                    async with busy(self):  # v1.02
                        candidate = await asyncio.to_thread(data.load_project,await event.file.read())  # v1.02
                    if not await self.import_station_project(candidate):return  # v1.00
                    self.status.set_text(event.file.name)  # v1.00
                    dialog.close()  # v1.00
                except (ValueError, OSError, UnicodeError) as error:  # v1.00
                    ui.notify(error_text(error), type='negative')  # v1.00
            ui.upload(on_upload=uploaded, auto_upload=True, label=tr('Datei auswählen')).props('accept=".json" max-file-size=5000000')  # v1.00
            ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    async def export_json(self):  # v1.00
        if await self.save():  # v1.00
            async with busy(self):  # v1.02
                ui.download(data.export_project(self.stations.load(self.station_id)), self.stations.export_name(self.station_id))  # v1.00

    async def usb_dialog(self):  # v1.00
        if self.building:  # v1.00
            return  # v1.00
        async with busy(self):ports = await run.io_bound(data.usb_ports)  # v1.02
        defaults = data.connection_defaults(self.project, ports)  # v1.00
        station_id = self.station_id  # v1.00
        with ui.dialog() as dialog, ui.card().classes('w-full max-w-lg'):  # v1.00
            ui.label(tr('Über USB übertragen')).classes('text-h6')  # v1.00
            ui.label(tr('ESP32 per USB anschließen und den passenden Anschluss auswählen.')).classes('text-sm')  # v1.00
            selected = defaults['port']  # v1.00
            port = ui.select(ports, value=selected, label=tr('USB-Anschluss')).props('outlined dense').classes('w-full')  # v1.00
            hint = ui.label(tr('Keine USB-Anschlüsse gefunden.') if not ports else '').classes('text-sm')  # v1.00
            async def refresh():  # v1.00
                available = await run.io_bound(data.usb_ports)  # v1.00
                current = port.value if port.value in available else next(iter(available)) if len(available) == 1 else None  # v1.00
                port.set_options(available, value=current)  # v1.00
                hint.set_text(tr('Keine USB-Anschlüsse gefunden.') if not available else '')  # v1.00
            ui.button(tr('Anschlüsse aktualisieren'), icon='refresh', on_click=refresh).props('flat no-caps')  # v1.00
            ui.label(tr('Die Firmware auf dem ausgewählten ESP32 wird ersetzt.')).classes('text-sm')  # v1.00
            async def send():  # v1.00
                if not port.value:  # v1.00
                    ui.notify(tr('Bitte einen USB-Anschluss auswählen.'), type='warning')  # v1.00
                    return  # v1.00
                target = str(port.value)  # v1.00
                if station_id != self.station_id:return  # v1.00
                data.remember_connection(self.project, 'usb', target)  # v1.00
                dialog.close()  # v1.00
                await self.transfer_usb(target)  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
                ui.button(tr('Übertragen'), icon='usb', on_click=send).props('no-caps')  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    async def transfer_usb(self, port):  # v1.00
        if self.controller is not None and self.controller.is_connection_open():  # v1.00
            current = str(getattr(self.controller, 'ARDUINO_current_portname', '') or '')  # v1.00
            if current.lstrip('*').casefold() == str(port).lstrip('*').casefold():  # v1.00
                ui.notify(tr('Dieser Anschluss ist mit der LichtMaschine verbunden. Bitte den Zugzielanzeiger-Anschluss wählen.'), type='warning')  # v1.00
                return  # v1.00
        await self.transfer('usb', port)  # v1.00

    def wlan_dialog(self):  # v1.00
        if self.building:  # v1.00
            return  # v1.00
        defaults = data.connection_defaults(self.project)  # v1.00
        station_id = self.station_id  # v1.00
        with ui.dialog() as dialog, ui.card().classes('w-full max-w-lg'):  # v1.00
            ui.label(tr('Über WLAN übertragen')).classes('text-h6')  # v1.00
            ui.label(tr('Der ESP32 muss bereits mit einer OTA-fähigen Firmware im WLAN erreichbar sein.')).classes('text-sm')  # v1.00
            host = ui.input(tr('IP-Adresse oder Hostname'),  # v1.00
                            value=defaults['host']).props('outlined dense').classes('w-full')  # v1.00
            password = ui.input(tr('Aktuelles OTA-Passwort (falls gesetzt)'), password=True,  # v1.00
                                password_toggle_button=True, value=defaults['password']).props('outlined dense').classes('w-full')  # v1.00
            ui.label(tr('Beim ersten Mal Firmware und WLAN-Zugangsdaten per USB übertragen.')).classes('text-sm')  # v1.00
            ui.label(tr('Bei Verbindungsproblemen: ESP32 und PC im selben Netz; Firewall für den Rückkanal TCP 32323 prüfen.')).classes('text-sm')  # v1.00
            async def send():  # v1.00
                target, secret = str(host.value or '').strip(), str(password.value or '')  # v1.00
                if station_id != self.station_id:return  # v1.00
                if not target:  # v1.00
                    ui.notify(tr('Bitte ein Zielgerät auswählen.'), type='warning')  # v1.00
                    return  # v1.00
                data.remember_connection(self.project, 'wlan', target, secret)  # v1.00
                dialog.close()  # v1.00
                await self.transfer_wlan(target, secret)  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat no-caps')  # v1.00
                ui.button(tr('Übertragen'), icon='wifi', on_click=send).props('no-caps')  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    async def transfer_wlan(self, host, password):  # v1.00
        if self.controller is not None and self.controller.is_connection_open():  # v1.00
            current = str(getattr(self.controller, 'ARDUINO_current_portname', '') or '')  # v1.00
            if current and await run.io_bound(data.same_wlan_target, current, host):  # v1.00
                ui.notify(tr('Dieses Gerät ist mit der LichtMaschine verbunden. Bitte den Zugzielanzeiger wählen.'), type='warning')  # v1.00
                return  # v1.00
        await self.transfer('wlan', host, password)  # v1.00

    async def execute_job(self, function, *args):  # v1.00
        if self.controller is not None:  # v1.00
            # Find_PIO und der Studio-Worker steuern Installation und laufende Vorgänge.
            if self.pio_provider:  # v1.00
                pio = self.pio_provider()  # v1.00
            else:  # v1.00
                from proggen import M08_ARDUINO  # v1.00
                pio = M08_ARDUINO.Find_PIO()  # v1.00
            if not pio:  # v1.00
                raise ValueError('PlatformIO wurde nicht gefunden.')  # v1.00
            function = partial(function, pio=pio)  # v1.00
        work = partial(function, *args)  # v1.00
        if self.job_runner:  # v1.00
            return await self.job_runner(work)  # v1.00
        return await run.io_bound(work)  # v1.00

    def start_transfer_output(self, mode):  # v1.00
        while not self.messages.empty():self.messages.get_nowait()  # v1.00
        self.output.clear()  # v1.00
        self._usb_progress = data.UsbFlashProgress() if mode == 'usb' else None  # v1.00
        self._last_progress = -1  # v1.00
        self.progress.set_value(0)  # v1.00
        self.progress.set_visibility(True)  # v1.00
        self.progress.set_text_color('primary')  # v1.00
        self.progress.props('track-color=grey-3')  # v1.00
        self.progress.props('indeterminate rounded', remove='stripe reverse query')  # v1.00: Vor dem Upload animieren, bei echten Prozentwerten auf Fortschritt umschalten.
        self.progress_label.set_text('')  # v1.00
        title = tr('Nur Konfiguration übertragen') if mode == 'configuration' else ('USB' if mode == 'usb' else 'WLAN')  # v1.00
        self.transfer_title.set_text(self.station_name+' · '+title)  # v1.00
        self.transfer_close.disable()  # v1.00
        self.transfer_dialog.open()  # v1.00

    async def transfer(self, mode, target, password=''):  # v1.00
        if self.building or not await self.save():  # v1.00
            return  # v1.00
        self.building = True  # v1.00
        self.upload_button.disable()  # v1.00
        self.start_transfer_output(mode)  # v1.00: Eigenes Fenster, aktuelle Tabelle bleibt erhalten.
        self.status.set_text(tr('USB-Übertragung läuft. Bitte warten.') if mode == 'usb' else tr('WLAN-Übertragung läuft. Bitte warten.'))  # v1.00
        success = tr('USB-Übertragung erfolgreich.') if mode == 'usb' else tr('WLAN-Übertragung erfolgreich.')  # v1.00
        failure = tr('USB-Übertragung fehlgeschlagen.') if mode == 'usb' else tr('WLAN-Übertragung fehlgeschlagen.')  # v1.00
        try:  # v1.00
            args = (copy.deepcopy(self.project), self.path.parent/'PlatformIO', target)  # v1.00
            if mode == 'usb':  # v1.00
                result = await self.execute_job(data.upload_usb, *args, self.messages.put)  # v1.00
            else:  # v1.00
                result = await self.execute_job(data.upload_wlan, *args, password, self.messages.put)  # v1.00
            self.drain()  # v1.00: Fortschritt vor der endgültigen Meldung verarbeiten.
            outcome = success if result == 0 else failure  # v1.00
            if result == 0:  # v1.00
                self.project['config']['current_ota_password'] = str(self.project['config'].get('ota_password') or '')  # v1.00
                if getattr(self, 'stations', None) is not None:  # v1.00
                    try:self.stations.save(self.station_id, self.project)  # v1.00
                    except (ValueError, OSError) as error:ui.notify(error_text(error), type='warning')  # v1.00: Erfolgreichen Upload nicht als fehlgeschlagen melden.
            self.status.set_text(outcome)  # v1.00
            self.progress_label.set_text(outcome)  # v1.00
            self.messages.put('=== '+outcome+' ===')  # v1.00: Ergebnis auch im Protokoll.
        except AddressChangeCancelled:  # v1.00
            return False  # v1.00
        except (ValueError, OSError) as error:  # v1.00
            message = error_text(error, context='device', wlan=mode == 'wlan')  # v1.00
            ui.notify(message, type='negative')  # v1.00
            self.status.set_text(failure)  # v1.00
            self.progress_label.set_text(failure)  # v1.00
            self.messages.put(message)  # v1.00
            self.messages.put('=== '+failure+' ===')  # v1.00
        finally:  # v1.00
            self.building = False  # v1.00
            self.upload_button.enable()  # v1.00
            self.transfer_close.enable()  # v1.00
            self.drain()  # v1.00
            self.progress.props(remove='indeterminate')  # v1.00
            successful = 'result' in locals() and result == 0  # v1.00
            self.progress.set_text_color('positive' if successful else 'negative')  # v1.00
            self.progress.props('track-color=green-2' if successful else 'track-color=red-2')  # v1.00
            if successful:self.progress.set_value(1)  # v1.00

    def drain(self):  # v1.00
        while not self.messages.empty():  # v1.00
            # espota verwendet CR statt LF; Prozentmeldungen pro Wert nur einmal zeigen.
            for line in str(self.messages.get_nowait()).splitlines():  # v1.00
                line = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', line)  # v1.00
                percentages = re.findall(r'(\d+(?:[.,]\d+)?)\s*%', line)  # v1.00
                upload_line = re.fullmatch(r'\s*\d+(?:[.,]\d+)?\s*%\s*', line) or re.search(r'(?i)(Uploading|Writing\s+at|Write\s+at|Konfiguration:|Upload-Fortschritt:)', line)  # v1.00
                match = percentages[-1] if percentages and upload_line and not re.search(r'(?i)\b(?:RAM|Flash|Memory|Unpacking)\b', line) else None  # v1.00: Nur echte Upload-Meldungen berücksichtigen.
                usb_progress = getattr(self, '_usb_progress', None)  # v1.00
                if usb_progress is not None:  # v1.00
                    overall = usb_progress.feed(line)  # v1.00
                    match = str(overall) if overall is not None else None  # v1.00
                if match is not None:  # v1.00
                    percent = min(100, max(0, int(float(match.replace(',', '.')))))  # v1.00
                    if percent <= self._last_progress:  # v1.00: Verspätete Werte und neue Teilblöcke dürfen den Balken nicht zurücksetzen.
                        continue  # v1.00
                    self._last_progress = percent  # v1.00
                    self.progress.props(remove='indeterminate')  # v1.00
                    self.progress.set_value(percent/100)  # v1.00
                    line = tr('Upload-Fortschritt: {percent} %', percent=percent)  # v1.00
                    self.progress_label.set_text(line)  # v1.00
                if line.startswith('==='):  # v1.00
                    self.progress_label.set_text(line.strip('= '))  # v1.00
                if line.strip():  # v1.00
                    self.output.push(line)  # v1.00



def open_dialog():  # v1.00
    try:  # v1.00
        return Editor().open()  # v1.00
    except (ValueError, OSError, UnicodeError) as error:  # v1.00
        ui.notify(error_text(error), type='negative')  # v1.00



def build(controller, *, job_runner=None, on_back=None):  # v1.00
    """Eingebetteter Studio-Reiter; Benutzerordner, Übersetzung und PlatformIO gemeinsam nutzen."""  # v1.00
    return Editor(embedded=True, controller=controller, job_runner=job_runner, on_back=on_back)  # v1.00
