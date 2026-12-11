# Datei-Version: 1.00 (2026-12-10) - timeline_modules.py
# Name: timeline_modules.py
# Path: _web/timeline_modules.py
# Version: 1.00
# Last Update: 2026-12-10
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-10 moosbewohner: Blatteinstellungen für Spezialmodule und originale Goto-Dialoge.
from nicegui import ui  # v1.00
from _web.web_i18n import tr  # v1.00

FIELDS = ((15, 'Special_Mode'), (16, 'RGB_Modul_Nr'), (17, 'CPX_LED_Assignement'), (18, 'Analog_Inputs'))  # v1.00


def number_list(value, maximum, count=None):  # v1.00
    """Nur ganze, nicht negative Protokollwerte; keine still abgeschnittenen Listen."""  # v1.00
    text = str(value).strip()  # v1.00
    if not text:  # v1.00
        return ''  # v1.00
    parts = [part.strip() for part in text.split(',')]  # v1.00
    if any(not part.isascii() or not part.isdigit() or int(part) > maximum for part in parts):  # v1.00
        raise ValueError(tr('Nur ganze Zahlen von 0 bis {maximum}, durch Kommas getrennt.', maximum=maximum))  # v1.00
    if count is not None and len(parts) != count:  # v1.00
        raise ValueError(tr('Die LED-Zuordnung benötigt genau 12 Werte von 0 bis 11.'))  # v1.00
    if count is None and len(parts) > 10:  # v1.00
        raise ValueError(tr('Höchstens 10 analoge Schwellen sind möglich.'))  # v1.00
    return ', '.join(str(int(part)) for part in parts)  # v1.00


def module_values(mode, address, assignment, analog_mode, thresholds):  # v1.00
    """Vor dem ersten Schreibzugriff alle Eingaben prüfen."""  # v1.00
    text = str(address).strip()  # v1.00
    if text:  # v1.00
        if not text.isascii() or not text.isdigit() or int(text) > 255:  # v1.00
            raise ValueError(tr('Die Moduladresse muss zwischen 0 und 255 liegen.'))  # v1.00
        text = str(int(text))  # v1.00
    assignment = number_list(assignment, 11, 12)  # v1.00
    analog = '' if analog_mode == 'Aus' else '1'  # v1.00
    if analog_mode == 'Schwellen':  # v1.00
        analog = number_list(thresholds, 65535)  # v1.00
        if len(analog.split(',')) < 2:  # v1.00
            raise ValueError(tr('Mindestens zwei analoge Schwellen angeben; für einen Analogeingang Ein wählen.'))  # v1.00
    return (str(mode).strip(), text, assignment, analog)  # v1.00


def write_modules(page, ws, values):  # v1.00
    from ExcelAPI import XLA_Application as X02  # v1.00
    with page.activated():  # v1.00
        page.use(ws)  # v1.00
        events = X02.Application.EnableEvents  # v1.00
        X02.Application.EnableEvents = False  # v1.00
        try:  # v1.00
            for (row, name), value in zip(FIELDS, values):  # v1.00
                ws.Cells(row, 5).Value = value  # v1.00
        finally:  # v1.00
            X02.Application.EnableEvents = events  # v1.00
        ws.EventWSchanged(X02.CRange(15, 5, ws=ws))  # v1.00


class TimelineModulesMixin:  # v1.00
    async def timeline_original_dialog(self, row):  # v1.00
        if self.busy:  # v1.00
            return  # v1.00
        if self.editor is not None:  # v1.00
            self.editor.commit()  # v1.00
        await self.action(lambda ws: self.page.run_cell_dialog(ws, row, 5))  # v1.00

    async def timeline_modules(self):  # v1.00
        if self.busy:  # v1.00
            return  # v1.00
        if self.editor is not None:  # v1.00
            self.editor.commit()  # v1.00
        target = self.ws  # v1.00
        values = [str(target.Cells(row, 5).Value) if target.Cells(row, 5).Value is not None else '' for row, name in FIELDS]  # v1.00
        sheet = self.page.sheet('Special_Mode_Dlg')  # v1.00
        modes = {'': tr('Aus')}  # v1.00
        presets = {'': tr('Eigene Zuordnung')}  # v1.00
        for row in range(int(sheet.Range('Special_Mode_Head').Row) + 1, sheet.get_LastUsedRow() + 1):  # v1.00
            name = str(sheet.Cells(row, 4).Value or '').strip()  # v1.00
            if not name:  # v1.00
                break  # v1.00
            modes[name] = name + ' · ' + str(sheet.Cells(row, 5).Value or '')  # v1.00
        for row in range(int(sheet.Range('LED_Assignm_Head').Row) + 1, sheet.get_LastUsedRow() + 1):  # v1.00
            name = str(sheet.Cells(row, 4).Value or '').strip()  # v1.00
            if not name:  # v1.00
                break  # v1.00
            mapping = str(sheet.Cells(row, 3).Value or '').strip()  # v1.00
            if mapping:  # v1.00
                presets[mapping] = name  # v1.00
        if values[0] not in modes:  # v1.00
            modes[values[0]] = values[0]  # v1.00
        with ui.dialog() as dialog, ui.card().classes('w-full').style('max-width:680px'):  # v1.00
            ui.label(tr('Spezialmodule')).classes('text-h6')  # v1.00
            mode = ui.select(modes, value=values[0], label=tr('Charlieplexing / Spezialmodus')).props('outlined dense').classes('w-full')  # v1.00
            address = ui.input(tr('Moduladresse (0–255)'), value=values[1]).props('outlined dense').classes('w-full')  # v1.00
            ui.label(tr('0 bezeichnet die erste RGB-LED am Modul. Keine USB-Verbindung zum Einstellen erforderlich.')).classes('text-caption')  # v1.00
            selected = next((key for key in presets if key and key.replace(' ', '') == values[2].replace(' ', '')), '')  # v1.00
            preset = ui.select(presets, value=selected, label=tr('LED-Zuordnung')).props('outlined dense').classes('w-full')  # v1.00
            assignment = ui.input(tr('Eigene Zuordnung (12 Werte, 0–11)'), value=values[2]).props('outlined dense').classes('w-full')  # v1.00
            preset.on_value_change(lambda event: assignment.set_value(event.value) if event.value else None)  # v1.00
            analog = ui.select({key: tr(key) for key in ('Aus', 'Ein', 'Schwellen')}, value='Schwellen' if ',' in values[3] else ('Ein' if values[3] not in ('', '0') else 'Aus'), label=tr('Analoge Eingänge')).props('outlined dense').classes('w-full')  # v1.00
            thresholds = ui.input(tr('Analoge Schwellen (2–10 Werte, 0–65535)'), value=values[3] if ',' in values[3] else '').props('outlined dense').classes('w-full')  # v1.00
            thresholds.bind_visibility_from(analog, 'value', lambda value: value == 'Schwellen')  # v1.00
            ui.label(tr('Diese Einstellungen werden mit der Timeline gespeichert. Eine direkte Übertragung an Spezialmodule wird hier nicht gestartet.')).classes('text-caption')  # v1.00
            async def apply():  # v1.00
                if self.ws is not target or self.busy:  # v1.00
                    dialog.close()  # v1.00
                    return  # v1.00
                try:  # v1.00
                    updated = module_values(mode.value, address.value, assignment.value, analog.value, thresholds.value)  # v1.00
                except ValueError as ex:  # v1.00
                    ui.notify(str(ex), type='warning')  # v1.00
                    return  # v1.00
                dialog.close()  # v1.00
                await self.action(lambda ws: write_modules(self.page, ws, updated))  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button(tr('Abbrechen'), on_click=dialog.close).props('flat')  # v1.00
                ui.button(tr('Übernehmen'), on_click=apply)  # v1.00
        dialog.open()  # v1.00
