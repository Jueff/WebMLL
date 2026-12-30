# Datei-Version: 1.01 (2026-12-30) - web_multiplexer.py
# Name: web_multiplexer.py
# Path: _web/web_multiplexer.py
# Version: 1.01
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: GPL V3
# History of Change:
#   1.01  2026-12-30  Issue 532: Eine geladene Multiplexer.ini wird erst mit „Übernehmen“ gespeichert. Zeilen mit '# v1.01'
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
from __future__ import annotations  # v1.00
import configparser  # v1.00
from nicegui import ui  # v1.00
from _web import web_dialogs as wd  # v1.00
from _web.web_i18n import tr  # v1.00
from headless import headless_multiplexer as mux  # v1.00


def show_parameters(old_macro, old_name, old_address, channel):  # v1.00
    """Aufruf im bestehenden Makro-Worker; Abbruch verändert keine Tabellenzelle."""  # v1.00
    if not wd.bridge_usable():  # v1.00
        return '', old_address  # v1.00
    choice = wd.call_in_loop(parameters, old_macro, old_name, old_address, channel, default=None)  # v1.00
    if choice is None:  # v1.00
        return '', old_address  # v1.00
    import ExcelAPI.XLA_Application as P01  # v1.00
    import proggen.M25_Columns as M25  # v1.00
    P01.CellDict[P01.ActiveCell().Row, M25.Descrip_Col].Value = choice['section'][len('Multiplexer_'):]  # v1.00
    return choice['macro'], choice['address']  # v1.00


async def parameters(old_macro, old_name, old_address, channel):  # v1.00
    try:  # v1.00
        parser = mux.read_ini()  # v1.00
    except (OSError, configparser.Error, UnicodeError):  # v1.00
        parser = mux.read_ini(b'')  # v1.00
    try:  # v1.00
        _, old = mux.split_call(old_macro)  # v1.00
    except ValueError:  # v1.00
        old = []  # v1.00
    initial = 'Multiplexer_' + old_name.removeprefix('Multiplexer_').strip()  # v1.00
    if not old and not old_name:  # v1.00
        initial = next((s for s in reversed(mux.groups(parser)) if mux.is_layout(parser,s)),initial)  # v1.00
    defaults = mux.editor_defaults(parser, initial if initial in mux.groups(parser) else next(iter(mux.groups(parser)), ''))  # v1.00
    with wd._bridge['client']:  # v1.00
        with ui.dialog().props('persistent') as dialog, ui.card().style('width:720px;max-width:96vw;max-height:94vh;overflow:auto;'):  # v1.00
            ui.label(tr('Multiplexer')).classes('text-h6')  # v1.00
            ui.label(tr('Fertige Muster einer Multiplexer-Gruppe verwenden.')).classes('text-sm')  # v1.00
            group_names = mux.groups(parser)  # v1.00
            from multiplexer_parallel import Layout  # v1.00
            def choices(names):  # v1.00
                return {s: (parser.get(s,'Description',fallback='') + ' · ' + s if mux.is_layout(parser,s) else s) for s in names}  # v1.00
            selected = ui.select(choices(group_names), value=initial if initial in group_names else (group_names[0] if group_names else None), label=tr('Multiplexer-Gruppe')).props('outlined dense').classes('w-full')  # v1.00
            description = ui.label('').classes('text-sm')  # v1.00
            checks = []  # v1.00
            with ui.grid(columns=2).classes('w-full gap-2'):  # v1.00
                for i in range(8):  # v1.00
                    checks.append(ui.checkbox(str(i+1), value=False))  # v1.00
            with ui.row().classes('w-full no-wrap'):  # v1.00
                brightness = ui.number(tr('Maximale Helligkeit'), value=mux.as_int(old[3], 128) if old else defaults['brightness'], min=0, max=255).props('outlined dense').classes('w-1/2')  # v1.00
                repeats = ui.number(tr('Anzahl der Multiplexer Gruppen'), value=mux.as_int(old[4], 1) if old else defaults['repeats'], min=1, max=255).props('outlined dense').classes('w-1/2')  # v1.00
            with ui.row().classes('w-full no-wrap'):  # v1.00
                minimum = ui.input(tr('Minimale Umschaltzeit'), value=old[6] if old else defaults['minimum']).props('outlined dense').classes('w-1/2')  # v1.00
                maximum = ui.input(tr('Maximale Umschaltzeit'), value=old[7] if old else defaults['maximum']).props('outlined dense').classes('w-1/2')  # v1.00
            random_mode = ui.checkbox(tr('Muster zufällig wechseln'), value=('CF_RANDOM' in old[8]) if old else defaults['random'])  # v1.00
            enabled = ui.checkbox(tr('Über DCC oder Schalter freigeben'), value=old_address.strip() not in ('', '[Multiplexer]'))  # v1.00
            address = ui.input(tr('Adresse oder Name'), value='' if old_address.strip() == '[Multiplexer]' else old_address).props('outlined dense').classes('w-full')  # v1.00
            output = ui.number(tr('LED-Ausgangskanal'), value=mux.as_int(channel), min=0, max=255).props('outlined dense').classes('w-full')  # v1.00
            error = ui.label('').classes('text-negative text-sm')  # v1.00

            def update_group(first=False):  # v1.00
                section = selected.value  # v1.00
                valid = section in mux.groups(parser)  # v1.00
                parallel = mux.is_layout(parser,section)  # v1.00
                for widget in [*checks,brightness,repeats,minimum,maximum,random_mode]:  # v1.00
                    widget.set_visibility(not parallel)  # v1.00
                settings = mux.editor_defaults(parser, section)  # v1.00
                description.set_text(parser.get(section, 'Description', fallback='') if valid else tr('Bitte eine Multiplexer.ini laden.'))  # v1.00
                for i, check in enumerate(checks, 1):  # v1.00
                    code = (parser.get(section, f'Option {i} Pattern', fallback='') or '') if valid else ''  # v1.00
                    name = parser.get(section, f'Option {i} Name', fallback='') if valid else ''  # v1.00
                    available = bool(code.strip() and code.strip() != 'To be filled!')  # v1.00
                    check.set_text(f'{i}: {name}' if available else str(i))  # v1.00
                    check.set_enabled(available)  # v1.00
                    check.set_value(available and (bool(mux.as_int(old[5]) & (1 << (i-1))) if first and old else bool(settings['mask'] & (1 << (i-1)))))  # v1.00
                if not first:  # v1.00
                    brightness.set_value(settings['brightness'])  # v1.00
                    repeats.set_value(settings['repeats'])  # v1.00
                    minimum.set_value(settings['minimum'])  # v1.00
                    maximum.set_value(settings['maximum'])  # v1.00
                    random_mode.set_value(settings['random'])  # v1.00
                enabled.set_enabled(valid and parser.get(section, 'Enable_DCC_Button', fallback='0') == '1')  # v1.00
                if not enabled.enabled:  # v1.00
                    enabled.set_value(False)  # v1.00
                address.set_enabled(enabled.value)  # v1.00

            # async def imported(e):  # v1.00  # v1.01 (entfallen)
            pending = []                             # geladene Datei, noch nicht gespeichert  # v1.01

            async def imported(e):  # v1.01
                nonlocal parser  # v1.00
                try:  # v1.00
                    data = await e.file.read()  # v1.00
                    if len(data) > 10_000_000:  # v1.00
                        raise ValueError()  # v1.00
                    loaded = mux.read_ini(data)  # v1.00
                    names = mux.groups(loaded)  # v1.00
                    if not names:  # v1.00
                        raise ValueError()  # v1.00
                    # mux.transfer_ini(data)  # v1.00  # v1.01 (entfallen)
                    mux.transfer_ini(data, write=False)      # nur prüfen  # v1.01
                    pending[:] = [data]  # v1.01
                    parser = loaded  # v1.00
                    selected.set_options(choices(names), value=names[0])  # v1.00
                    update_group()  # v1.00
                    error.set_text('')  # v1.00
                except (ValueError, OSError, UnicodeError, configparser.Error):  # v1.00
                    error.set_text(tr('Die Multiplexer-Datei konnte nicht geladen werden.'))  # v1.00

            def store() -> bool:                     # die geladene Datei gilt erst jetzt  # v1.01
                try:  # v1.01
                    if pending:  # v1.01
                        mux.transfer_ini(pending[0])  # v1.01
                        pending.clear()  # v1.01
                    return True  # v1.01
                except (ValueError, OSError):  # v1.01
                    error.set_text(tr('Die Multiplexer-Datei konnte nicht gespeichert werden.'))  # v1.01
                    return False  # v1.01

            def accept():  # v1.00
                try:  # v1.00
                    import pattgen.M30_Tools as M30  # v1.00
                    if mux.is_layout(parser,selected.value):  # v1.00
                        if enabled.value and not address.value.strip():  # v1.00
                            raise ValueError()  # v1.00
                        plan = Layout.load(parser,selected.value)  # v1.00
                        if not store():  # v1.01
                            return  # v1.01
                        dialog.submit({'section':selected.value,'macro':plan.macro(int(output.value)),'address':address.value.strip() if enabled.value else '[Multiplexer]'})  # v1.00
                        return  # v1.00
                    mask = sum(1 << i for i, check in enumerate(checks) if check.value)  # v1.00
                    macro = mux.result(parser, selected.value, mask, int(brightness.value), int(repeats.value), int(M30.Convert_TimeStr_to_ms(minimum.value)), int(M30.Convert_TimeStr_to_ms(maximum.value)), random_mode.value, int(output.value))  # v1.00
                    if enabled.value and not address.value.strip():  # v1.00
                        raise ValueError()  # v1.00
                    if not store():  # v1.01
                        return  # v1.01
                    dialog.submit({'section': selected.value, 'macro': macro, 'address': address.value.strip() if enabled.value else '[Multiplexer]'})  # v1.00
                except (ValueError, TypeError, KeyError, configparser.Error):  # v1.00
                    error.set_text(tr('Bitte Gruppe, Muster, Zeiten und Adresse prüfen.'))  # v1.00

            selected.on_value_change(lambda _: update_group())  # v1.00
            enabled.on_value_change(lambda e: address.set_enabled(e.value))  # v1.00
            update_group(first=True)  # v1.00
            ui.upload(label=tr('Multiplexer-Datei laden'), auto_upload=True, on_upload=imported).props('accept=.ini').classes('w-full')  # v1.00
            with ui.row().classes('justify-end w-full'):  # v1.00
                ui.button(tr('Übernehmen'), on_click=accept).props('no-caps')  # v1.00
                ui.button(tr('Abbrechen'), on_click=lambda: dialog.submit(None)).props('flat no-caps')  # v1.00
        result = await dialog  # v1.00
        wd.safe_delete(dialog)  # v1.00
        return result  # v1.00
