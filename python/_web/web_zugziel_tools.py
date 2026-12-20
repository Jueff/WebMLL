# Datei-Version: 1.01 (2026-12-21)
# Name: web_zugziel_tools.py | Version: 1.01 | Author: moosbewohner, Jürgen Winkler
# Path: _web/web_zugziel_tools.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.00 2026-12-18 Kleine Kontextvorschau, Hardwarediagnose und Gerätekonfiguration.
#   2026-12-20 Gemeinsames Plattformbild für Gerätesuche und Kanalauswahl verwenden.
#   1.01 2026-12-21 Gerätestand-Dialog: Anschluss über die gemeinsame Geräteauswahl wählen (nur Zugzielanzeiger, allow_foreign=False: Status, Blinken und Abrufen gibt es nur für ihn). Zeilen mit '# v1.01'
from __future__ import annotations  # v1.00

import base64  # v1.00
import copy  # v1.00
import csv  # v1.00
import io  # v1.00
from functools import partial  # v1.00
from nicegui import ui, run  # v1.00
from _web.web_i18n import tr  # v1.00
from _web.web_zugziel_messages import error_text  # v1.00
from _web.web_startpage import platform_image  # v1.00
from _web.web_zugziel_port import choose_esp32_port  # v1.01
from headless import headless_zugziel as data  # v1.00
from headless import headless_zugziel_device as device  # v1.00


class DeviceTools:  # v1.00
    def add_hints(self, root=None):  # v1.00
        root = root if root is not None else getattr(self, 'root', None)  # v1.00
        if root is None:return  # v1.00
        hints = {  # v1.00
            tr('Übertragen'): tr('Zugziele und Gleiszuordnung per USB oder WLAN übertragen.'),  # v1.00
            tr('Bahnhof laden'): tr('Eine Bahnhof-Datei importieren.'),  # v1.00
            tr('Bahnhof exportieren'): tr('Den Bahnhof ohne WLAN- und OTA-Daten exportieren.'),  # v1.00
            tr('Suchen'): tr('Zugziele durchsuchen. Die DCC-Reihenfolge bleibt erhalten.'),  # v1.00
            tr('Einstellungen'): tr('Einstellungen des aktiven Bahnhofs öffnen.'),  # v1.00
            tr('Steuerung'): tr('DCC-Adressen, Gerätestand und Hardware des aktiven Bahnhofs prüfen.'),  # v1.00
            tr('Ausgewählte Zeilen kopieren'): tr('Alle markierten Zeilen ohne ihre DCC-Adressen kopieren.'),  # v1.00
            tr('Kopierte Zeilen einfügen'): tr('Kopien in freie Plätze einfügen. Vorhandene DCC-Adressen bleiben erhalten.'),  # v1.00
            tr('Ausgewählte Zeilen löschen'): tr('Inhalte aller markierten Zeilen leeren. DCC-Plätze bleiben erhalten.'),  # v1.00
            tr('Erste DCC-Adresse'): tr('Startadresse für die Berechnung der DCC-Adressen dieses Bahnhofs.'),  # v1.00
            tr('Zugziele'): tr('Zugziele bearbeiten. Mehrfachauswahl mit Strg, Umschalt oder Mausrahmen.'),  # v1.00
        }  # v1.00
        for element in list(root.descendants(include_self=True)):  # v1.00
            if element.tag == 'q-tooltip':continue  # v1.00
            label = str(element._props.get('label') or element._props.get('title') or getattr(element, 'text', '') or '')  # v1.00
            if not label and element.tag in ('q-btn', 'q-tab', 'q-item'):  # v1.00
                label = next((str(getattr(child, 'text', '')) for child in element.descendants() if getattr(child, 'text', '')), '')  # v1.00
            if not label:continue  # v1.00
            element._props['title'] = hints.get(label, tr('Kanal {pin}', pin=label) if label.isdecimal() and element.tag == 'q-btn' else label)  # v1.00

    def channel_board(self, selected, *, owners=None, single=False, on_change=None):  # v1.00
        owners = owners or {}  # v1.00
        image_name = platform_image('ZZA')  # v1.00
        buttons = {}  # v1.00
        def paint():  # v1.00
            for pin, button in buttons.items():  # v1.00
                blocked = pin in owners and pin not in selected  # v1.00
                button.set_enabled(not blocked)  # v1.00
                color = '#1976d2' if pin in selected else '#d8dde3' if blocked else '#ffffff'  # v1.00
                text = '#ffffff' if pin in selected else '#5b6570' if blocked else '#17446b'  # v1.00
                button.style(f'background:{color}!important;color:{text}!important;border:1px solid #9daab7;')  # v1.00
                button.props('aria-pressed='+('true' if pin in selected else 'false'))  # v1.00
        def toggle(pin):  # v1.00
            if single:  # v1.00
                selected.clear()  # v1.00
                selected.add(pin)  # v1.00
            elif pin in selected:selected.remove(pin)  # v1.00
            elif pin not in owners:selected.add(pin)  # v1.00
            paint()  # v1.00
            if on_change:on_change(pin)  # v1.00
        def group(start, left):  # v1.00
            with ui.row().classes('items-center no-wrap gap-0 w-full'):  # v1.00
                if not left:ui.element('div').classes('grow').style('border-top:2px solid #91a1b1;margin-left:-32px;z-index:1;')  # v1.00
                with ui.row().classes('no-wrap gap-1 shrink-0'):  # v1.00
                    for pin in range(start, start+4):  # v1.00
                        button = ui.button(str(pin), on_click=lambda pin=pin: toggle(pin)).props('unelevated no-caps dense').style('width:38px;height:38px;min-width:38px;')  # v1.00
                        if pin not in owners:button.tooltip(tr('Kanal {pin}', pin=pin))  # v1.00
                        if pin in owners:  # v1.00
                            button.tooltip(tr('Belegt: {assignments}', assignments=', '.join(tr('Gleis {track} – {side}', track=o['gleis'], side=o['seite']) for o in owners[pin])))  # v1.00
                        buttons[pin] = button  # v1.00
                if left:ui.element('div').classes('grow').style('border-top:2px solid #91a1b1;margin-right:-32px;z-index:1;')  # v1.00
        with ui.element('div').classes('w-full').style('overflow-x:auto;'):  # v1.00
            with ui.element('div').style('display:grid;grid-template-columns:minmax(190px,1fr) 300px minmax(190px,1fr);gap:8px;min-width:760px;--zza-board-height:clamp(260px,calc(100dvh - 340px),450px);'):  # v1.00
                with ui.column().classes('w-full justify-between no-wrap').style('height:var(--zza-board-height);padding-top:calc(var(--zza-board-height)*0.196);padding-bottom:calc(var(--zza-board-height)*0.178);'):  # v1.00
                    for start in (16,20,24,28):group(start, True)  # v1.00
                ui.image('/mll_images/'+image_name if image_name else '').props('fit=contain').style('width:300px;height:var(--zza-board-height);')  # v1.00
                with ui.column().classes('w-full justify-between no-wrap').style('height:var(--zza-board-height);padding-top:calc(var(--zza-board-height)*0.196);padding-bottom:calc(var(--zza-board-height)*0.178);'):  # v1.00
                    for start in (12,8,4,0):group(start, False)  # v1.00
        paint()  # v1.00
        return buttons  # v1.00

    async def preview_context_row(self, station_id):  # v1.00
        if station_id != self.station_id or self.building:  # v1.00
            return  # v1.00
        await self.grid.run_grid_method('stopEditing', timeout=5)  # v1.00
        selected = await self.grid.get_selected_rows()  # v1.00
        if not selected:  # v1.00
            return  # v1.00
        rows = await self.grid.get_client_data(timeout=5)  # v1.00
        row = next(r for r in rows if r['_row'] == selected[0]['_row'])  # v1.00
        values = [str(row.get('c'+str(i), '')) for i in range(10)]  # v1.00
        tracks = list(dict.fromkeys(str(r.get('gleis', '')) for r in self.project['rails'] if r.get('gleis')))  # v1.00
        with ui.dialog() as dialog, ui.card().style('width:540px;max-width:95vw;padding:16px;'):  # v1.00
            ui.label(tr('Zugziel-Vorschau')).classes('text-h6')  # v1.00
            with ui.row().classes('items-center gap-3'):  # v1.00
                track = ui.select(tracks, value=tracks[0] if tracks else None, label=tr('Gleis')).props('dense outlined').style('width:150px;')  # v1.00
                side = ui.toggle({'L': 'L', 'R': 'R'}, value='L')  # v1.00
            image = ui.image().props('fit=contain').classes('w-full')  # v1.00
            def paint():  # v1.00
                svg = device.preview_svg(values, track.value or '', side.value)  # v1.00
                image.set_source('data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode())  # v1.00
            track.on_value_change(paint)  # v1.00
            side.on_value_change(paint)  # v1.00
            paint()  # v1.00
            ui.label(tr('Schematische Vorschau; Schrift und Lauftext können auf dem OLED abweichen.')).classes('text-xs text-grey-7')  # v1.00
            for label, value, limit in zip(('Uhrzeit', 'Zugnummer', 'Ziel', 'Zuglauf 1', 'Zuglauf 2', 'Wagenstand', 'Lauftext'), values[3:], data.LIMITS):  # v1.00
                if len(value) > limit:  # v1.00
                    ui.label(tr('Zu lang: {field} ({length}/{limit})', field=tr(label), length=len(value), limit=limit)).classes('text-negative')  # v1.00
            ui.button(tr('Schließen'), on_click=dialog.close).props('flat').classes('self-end')  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    async def address_dialog(self):  # v1.00
        if self.building or not await self.save():  # v1.00
            return  # v1.00
        try:  # v1.00
            rows = device.address_overview(copy.deepcopy(self.project))  # v1.00
        except ValueError as error:  # v1.00
            ui.notify(error_text(error), type='negative')  # v1.00
            return  # v1.00
        with ui.dialog() as dialog, ui.card().classes('w-full max-w-3xl'):  # v1.00
            ui.label(tr('DCC-Adressübersicht')).classes('text-h6')  # v1.00
            if not self.project['config']['use_dcc']:  # v1.00
                ui.label(tr('DCC ist deaktiviert. Diese Adressen sind derzeit nicht aktiv.')).classes('text-warning')  # v1.00
            ui.label(self.station_name)  # v1.00
            columns = [{'name': k, 'label': tr(v), 'field': k, 'align': 'left'} for k, v in [('address', 'DCC-Adresse'), ('red', 'Rot'), ('green', 'Grün')]]  # v1.00
            def translate_action(value):  # v1.00
                for prefix in ('Nächster Text: Display','Display'):  # v1.00
                    if value.startswith(prefix+' '):return tr(prefix)+value[len(prefix):]  # v1.00
                return tr(value)  # v1.00
            translated = [{k: translate_action(v) if k != 'address' else v for k, v in row.items()} for row in rows]  # v1.00
            ui.table(columns=columns, rows=translated, row_key='address', pagination=12).classes('w-full')  # v1.00
            def export():  # v1.00
                stream = io.StringIO(newline='')  # v1.00
                writer = csv.writer(stream, delimiter=';', lineterminator='\r\n')  # v1.00
                writer.writerow([tr('DCC-Adresse'), tr('Rot'), tr('Grün')])  # v1.00
                writer.writerows((r['address'], r['red'], r['green']) for r in translated)  # v1.00
                ui.download(b'\xef\xbb\xbf'+stream.getvalue().encode(), 'ZZA_DCC.csv')  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Adressplan exportieren'), icon='download', on_click=export)  # v1.00
                ui.button(tr('Schließen'), on_click=dialog.close).props('flat')  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    async def device_dialog(self, operation='status', channel=None):  # v1.00
        if self.building or not self.station_id:  # v1.00
            return  # v1.00
        ports = await run.io_bound(data.usb_ports)  # v1.00
        cfg = self.project['config']  # v1.00
        defaults = data.connection_defaults(self.project, ports)  # v1.00
        station_id = self.station_id  # v1.00
        with ui.dialog().props('persistent') as dialog, ui.card().classes('w-full').style('max-width:980px;' if operation == 'identify' else 'max-width:512px;'):  # v1.00
            titles = {'status': 'Gerätestand und Hardwarediagnose', 'diagnose': 'Gerätestand und Hardwarediagnose', 'identify': 'Anzeige identifizieren',  # v1.00
                      'upload': 'Nur Konfiguration übertragen', 'read': 'Konfiguration vom Gerät abrufen'}  # v1.00
            ui.label(tr(titles[operation])).classes('text-h6')  # v1.00
            ui.label(tr('Diese Funktionen benötigen die ZZA-Test-Firmware 1.02 oder neuer.')).classes('text-sm')  # v1.00
            mode = ui.toggle({'usb': 'USB', 'wlan': 'WLAN'}, value=defaults['mode'])  # v1.00
            # port = ui.select(ports, value=defaults['port'], label=tr('USB-Anschluss')).props('outlined dense').classes('w-full')  # v1.00  # v1.01 (entfallen)
            port_state = {'value': defaults['port'] if defaults['port'] in ports else None}  # v1.01: gewählter Anschluss (Geräteauswahl-Dialog)
            async def pick_port():  # v1.01: derselbe Dialog wie beim Übertragen, nur ESP32
                chosen = await choose_esp32_port(ui.context.client, await run.io_bound(data.usb_port_list), preselect=port_state['value'], allow_foreign=False)  # v1.01  # v1.01: nur Zugzielanzeiger, kein anderes Gerät
                if chosen:  # v1.01
                    port_state['value'] = chosen  # v1.01
                    port_text.set_text(chosen)  # v1.01
            port_row = ui.row().classes('w-full items-center no-wrap')  # v1.01
            with port_row:  # v1.01
                port_text = ui.label(port_state['value'] or tr('Kein ESP32 gewählt')).classes('grow')  # v1.01
                ui.button(tr('Gerät wählen'), on_click=pick_port).props('outline dense')  # v1.01
            host = ui.input(tr('IP-Adresse oder Hostname'), value=defaults['host']).props('outlined dense').classes('w-full')  # v1.00
            secret = ui.input(tr('Aktuelles OTA-Passwort (falls gesetzt)'), password=True, password_toggle_button=True,  # v1.00
                              value=defaults['password']).props('outlined dense').classes('w-full')  # v1.00
            port_row.bind_visibility_from(mode, 'value', lambda value: value == 'usb')  # v1.01
            host.bind_visibility_from(mode, 'value', lambda value: value == 'wlan')  # v1.00
            secret.bind_visibility_from(mode, 'value', lambda value: value == 'wlan')  # v1.00
            selected_channel = {int(channel)} if channel is not None and 0 <= int(channel) <= 31 else {0}  # v1.00
            if operation == 'identify':  # v1.00
                ui.add_css('@keyframes zza-ident-channel-0 {0%,100% {opacity:1} 50% {opacity:0.25}} @keyframes zza-ident-channel-1 {0%,100% {opacity:1} 50% {opacity:0.25}}')  # v1.00
                chosen = ui.label(tr('Kanal {pin}', pin=min(selected_channel))).classes('text-sm font-bold')  # v1.00
                channel_buttons = self.channel_board(selected_channel, single=True, on_change=lambda pin: chosen.set_text(tr('Kanal {pin}', pin=pin)))  # v1.00
            identify_run = 0  # v1.00
            async def perform():  # v1.00
                nonlocal identify_run  # v1.00
                if self.building:return  # v1.00
                if station_id != self.station_id:return  # v1.00
                target = str(host.value or '').strip() if mode.value == 'wlan' else str(port_state['value'] or '')  # v1.00  # v1.01: Anschluss aus dem Geräteauswahl-Dialog
                if not target:  # v1.00
                    ui.notify(tr('Bitte ein Zielgerät auswählen.'), type='warning')  # v1.00
                    return  # v1.00
                data.remember_connection(self.project, mode.value, target, str(secret.value or ''))  # v1.00
                if operation != 'identify':dialog.close()  # v1.00
                action_button.disable()  # v1.00
                close_button.disable()  # v1.00
                try:  # v1.00
                    pin = min(selected_channel)  # v1.00
                    seconds = await self.device_operation(operation, target, mode.value == 'wlan', str(secret.value or ''), pin)  # v1.00
                    if operation == 'identify' and seconds:  # v1.00
                        for button in channel_buttons.values():button.style('animation:none;')  # v1.00
                        button = channel_buttons[pin]  # v1.00
                        identify_run += 1  # v1.00
                        button.style(f'animation:zza-ident-channel-{identify_run % 2} 0.8s steps(2,end) {seconds / 0.8:g};')  # v1.00
                finally:  # v1.00
                    action_button.enable()  # v1.00
                    close_button.enable()  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                close_button = ui.button(tr('Schließen') if operation == 'identify' else tr('Abbrechen'), on_click=dialog.close).props('flat')  # v1.00
                action_button = ui.button(tr('Anzeige blinken lassen') if operation == 'identify' else tr('Weiter'), on_click=perform)  # v1.00
        self.add_hints(dialog)  # v1.00
        dialog.open()  # v1.00

    async def device_operation(self, operation, target, wlan, password, channel):  # v1.00
        if self.building or not await self.save():  # v1.00
            return  # v1.00
        if self.controller is not None and self.controller.is_connection_open():  # v1.00
            current = str(getattr(self.controller, 'ARDUINO_current_portname', '') or '')  # v1.00
            occupied = await run.io_bound(data.same_wlan_target, current, target) if wlan else current.lstrip('*').casefold() == target.lstrip('*').casefold()  # v1.00
            if occupied:  # v1.00
                ui.notify(tr('Dieses Gerät ist mit der LichtMaschine verbunden. Bitte den Zugzielanzeiger wählen.'), type='warning')  # v1.00
                return  # v1.00
        self.building = True  # v1.00
        self.upload_button.disable()  # v1.00
        project = copy.deepcopy(self.project)  # v1.00
        self.status.set_text(tr('Geräteabfrage läuft.'))  # v1.00
        self.progress.set_visibility(operation == 'upload')  # v1.00
        self.progress.set_value(0)  # v1.00
        remote = None  # v1.00
        async def work(function):  # v1.00
            return await self.job_runner(function) if self.job_runner else await run.io_bound(function)  # v1.00
        def preflight():  # v1.00
            with device.connect(target, wlan=wlan, password=password) as board:  # v1.00
                info = board.info()  # v1.00
                if info.get('type') != 'ZUGZIELANZEIGER' or info.get('proto') != '1':  # v1.00
                    raise ValueError('Das Zielgerät ist kein kompatibler Zugzielanzeiger.')  # v1.00
                if operation == 'read':  # v1.00
                    return info, board.readback()  # v1.00
                if operation in ('status', 'diagnose'):  # v1.00
                    channels = range(32) if project['config']['use_i2c'] else [r[0] for r in data.rail_entries(project)]  # v1.00
                    probes = []  # v1.00
                    for pin in channels:  # v1.00
                        probe = dict(p.split('=', 1) for p in board.request(f'ZZAPROBE {pin}').split() if '=' in p)  # v1.00
                        probes.append({'channel': pin, 'mux': probe.get('mux') == '1', 'display': probe.get('display') == '1'})  # v1.00
                    remote_project = board.readback() if info.get('cfg') != 'compiled' else None  # v1.00
                    return info, {'probes': probes, 'project': remote_project}  # v1.00
                if operation == 'identify':  # v1.00
                    return info, board.request(f'ZZAIDENT {channel}')  # v1.00
                return info, board.readback() if info.get('cfg') != 'compiled' else None  # v1.00
        try:  # v1.00
            info, result = await work(preflight)  # v1.00
            if operation == 'upload':  # v1.00
                if info.get('sig') != data.firmware_signature(project):  # v1.00
                    raise ValueError('Geräteeinstellungen geändert. Bitte zuerst die Firmware übertragen.')  # v1.00
                remote = info.get('cfg', 'compiled')  # v1.00
                with ui.dialog().props('persistent') as confirm, ui.card().classes('w-full max-w-lg'):  # v1.00
                    ui.label(tr('Konfiguration auf dem Gerät ersetzen?')).classes('text-h6')  # v1.00
                    ui.label(tr('Der lokale Bahnhof wird übertragen. Die bisherige Gerätekonfiguration bleibt bis zur vollständigen Prüfung aktiv.'))  # v1.00
                    ui.label(tr('Geräteversion: {version}', version=info.get('ver', '?')))  # v1.00
                    if result is not None:  # v1.00
                        ui.label(tr('Bahnhof auf dem Gerät: {name}',name=result.get('station_name','?')))  # v1.00
                        changed_rows=sum(a!=b for a,b in __import__('itertools').zip_longest(data.device_project(project)['table'],data.device_project(result)['table']))  # v1.00
                        ui.label(tr('Abweichende Zugzielplätze: {count}',count=changed_rows))  # v1.00
                        ui.label(tr('Gleiszuordnung geändert.') if data.rail_entries(project)!=data.rail_entries(result) else tr('Gleiszuordnung stimmt überein.'))  # v1.00
                    ui.label(tr('Prüfsumme Gerät: {checksum}', checksum=remote)).classes('break-all text-xs')  # v1.00
                    ui.label(tr('Prüfsumme lokal: {checksum}', checksum=device.configuration_id(project))).classes('break-all text-xs')  # v1.00
                    with ui.row().classes('w-full justify-end'):  # v1.00
                        ui.button(tr('Abbrechen'), on_click=lambda: confirm.submit(False)).props('flat')  # v1.00
                        ui.button(tr('Übertragen'), on_click=lambda: confirm.submit(True))  # v1.00
                if not await confirm:  # v1.00
                    self.status.set_text(tr('Abgebrochen'))  # v1.00
                    return  # v1.00
                self.start_transfer_output('configuration')  # v1.00
                def upload():  # v1.00
                    with device.connect(target, wlan=wlan, password=password) as board:  # v1.00
                        if board.info().get('cfg', 'compiled') != remote:  # v1.00
                            raise ValueError('Der Gerätestand wurde inzwischen geändert. Bitte erneut prüfen.')  # v1.00
                        return board.upload(project, self.messages.put)  # v1.00
                digest = await work(upload)  # v1.00
                ui.notify(tr('Konfiguration gespeichert. Der ESP32 startet neu.'), type='positive')  # v1.00
                self.status.set_text(tr('Prüfsumme Gerät: {checksum}', checksum=digest))  # v1.00
                self.messages.put('=== '+tr('Konfiguration gespeichert. Der ESP32 startet neu.')+' ===')  # v1.00
            elif operation == 'read':  # v1.00
                remote = result  # v1.00
                with ui.dialog() as confirm, ui.card().classes('w-full max-w-lg'):  # v1.00
                    ui.label(tr('Gerätekonfiguration als neuen Bahnhof öffnen?')).classes('text-h6')  # v1.00
                    ui.label(tr('Vorhandene Bahnhöfe bleiben erhalten.'))  # v1.00
                    with ui.row().classes('w-full justify-end'):  # v1.00
                        ui.button(tr('Abbrechen'), on_click=lambda: confirm.submit(False)).props('flat')  # v1.00
                        ui.button(tr('Übernehmen'), on_click=lambda: confirm.submit(True))  # v1.00
                if await confirm:  # v1.00
                    name = str(remote.get('station_name') or self.station_name)[:60]+' '+tr('(Gerät)')  # v1.00
                    existing = {r['name'].casefold() for r in self.stations.entries}  # v1.00
                    base = name  # v1.00
                    number = 2  # v1.00
                    while name.casefold() in existing:  # v1.00
                        name = f'{base} {number}'  # v1.00
                        number += 1  # v1.00
                    sid, _ = self.stations.add(name, project=remote)  # v1.00
                    self.activate_station(sid, self.stations.load(sid))  # v1.00
            elif operation in ('status', 'diagnose'):  # v1.00
                with ui.dialog() as dialog, ui.card().classes('w-full max-w-2xl'):  # v1.00
                    ui.label(tr('Gerätestand und Hardwarediagnose')).classes('text-h6')  # v1.00
                    ui.label(tr('Geräteversion: {version}', version=info.get('ver', '?')))  # v1.00
                    remote_project = result['project']  # v1.00
                    if remote_project is not None:ui.label(tr('Bahnhof auf dem Gerät: {name}', name=remote_project.get('station_name', '?')))  # v1.00
                    ui.label(tr('Konfigurationsformat: 1'))  # v1.00
                    try:same = info.get('cfg') == device.configuration_id(project)  # v1.00
                    except ValueError:same = False  # v1.00
                    ui.label(tr('Konfiguration stimmt überein.') if same else tr('Konfigurationen unterscheiden sich.'))  # v1.00
                    ui.label(tr('Prüfsumme Gerät: {checksum}', checksum=info.get('cfg', '?'))).classes('break-all text-xs')  # v1.00
                    ui.label(tr('WLAN verbunden') if info.get('wifi') == '1' else tr('WLAN getrennt'))  # v1.00
                    columns = [{'name': k, 'label': tr(v), 'field': k} for k, v in [('channel', 'Kanal'), ('mux', 'Multiplexer'), ('display', 'Display')]]  # v1.00
                    rows = [{**r, 'mux': tr('Erkannt') if r['mux'] else tr('Nicht erreichbar'),  # v1.00
                             'display': tr('Erkannt') if r['display'] else tr('Nicht erreichbar')} for r in result['probes']]  # v1.00
                    ui.table(columns=columns, rows=rows, row_key='channel', pagination=8).classes('w-full')  # v1.00
                    ui.button(tr('Schließen'), on_click=dialog.close).props('flat')  # v1.00
                self.add_hints(dialog)  # v1.00
                dialog.open()  # v1.00
            elif operation == 'identify':  # v1.00
                try:version = tuple(int(value) for value in info.get('ver', '1.02').split('.')[:2])  # v1.00
                except ValueError:version = (1, 2)  # v1.00
                seconds = 8 if version >= (1, 3) else 4  # v1.00
                ui.notify(tr('Die Anzeige zeigt den Kanal {seconds} Sekunden lang.', seconds=seconds), type='positive')  # v1.00
                self.status.set_text(tr('Vorgang abgeschlossen.'))  # v1.00
                return seconds  # v1.00
            self.status.set_text(tr('Vorgang abgeschlossen.'))  # v1.00
        except (ValueError, OSError, RuntimeError) as error:  # v1.00
            message = error_text(error, context='device', wlan=wlan)  # v1.00
            ui.notify(message, type='negative')  # v1.00
            self.status.set_text(tr('Geräteabfrage fehlgeschlagen.'))  # v1.00
            if operation == 'upload':self.messages.put('=== '+message+' ===')  # v1.00
        finally:  # v1.00
            self.building = False  # v1.00
            self.upload_button.enable()  # v1.00
            self.transfer_close.enable()  # v1.00
            self.drain()  # v1.00
            if operation == 'upload':  # v1.00
                self.progress.props(remove='indeterminate')  # v1.00
                successful = 'digest' in locals()  # v1.00
                self.progress.set_text_color('positive' if successful else 'negative')  # v1.00
                self.progress.props('track-color=green-2' if successful else 'track-color=red-2')  # v1.00
                if successful:self.progress.set_value(1)  # v1.00
