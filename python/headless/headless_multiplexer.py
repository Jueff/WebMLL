# Datei-Version: 1.01 (2026-12-30) - headless_multiplexer.py
# Name: headless_multiplexer.py
# Path: headless/headless_multiplexer.py
# Version: 1.01
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: GPL V3
# History of Change:
#   1.01  2026-12-30  Issue 532: transfer_ini prüft mit write=False nur, ohne zu speichern. Zeilen mit '# v1.01'
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
"""Daten des originalen Multiplexers; keine eigene Pattern-Berechnung."""  # v1.00
from __future__ import annotations  # v1.00
import configparser  # v1.00
import io  # v1.00
import os  # v1.00
from pathlib import Path  # v1.00
import re  # v1.00
import threading  # v1.00
import userdata  # v1.00

_lock = threading.RLock()  # v1.00


def ini_path():  # v1.00
    target = Path(userdata.data_dir()) / 'Multiplexer.ini'  # v1.00
    legacy = Path(os.path.expanduser('~')) / 'Documents' / 'MyPattern_Config_Examples' / 'Multiplexer.ini'  # v1.00
    return target if target.exists() or os.environ.get('MLL_DATA_DIR') or not legacy.exists() else legacy  # v1.00


def read_ini(data=None):  # v1.00
    if data is None:  # v1.00
        path = ini_path()  # v1.00
        if not path.exists():  # v1.00
            data = b''  # v1.00
        else:  # v1.00
            data = path.read_bytes()  # v1.00
    if isinstance(data, bytes):  # v1.00
        try:  # v1.00
            data = data.decode('utf-8-sig')  # v1.00
        except UnicodeDecodeError:  # v1.00
            data = data.decode('cp1252')  # v1.00
    parser = configparser.ConfigParser(interpolation=None, allow_no_value=True, strict=False, comment_prefixes=(';', '#', '*'))  # v1.00
    parser.read_string(data)  # v1.00
    for section in groups(parser):  # v1.00
        if (parser.get(section, 'LED_Type', fallback='') or '').strip():  # v1.00
            continue  # v1.00
        count = as_int(parser.get(section, 'Number_Of_LEDs', fallback='0'))  # v1.00
        kinds = set()  # v1.00
        for i in range(1, 9):  # v1.00
            try:  # v1.00
                _, parts = pattern_args(parser.get(section, f'Option {i} Pattern', fallback='') or '')  # v1.00
            except ValueError:  # v1.00
                continue  # v1.00
            channels = int(parts[3])  # v1.00
            if channels in (count, count * 3):  # v1.00
                kinds.add('Single LEDs' if channels == count else 'RGB LEDs')  # v1.00
        if len(kinds) == 1:  # v1.00
            parser.set(section, 'LED_Type', kinds.pop())  # v1.00
    return parser  # v1.00


def groups(parser=None):  # v1.00
    parser = read_ini() if parser is None else parser  # v1.00
    return [s for s in parser.sections() if s.startswith('Multiplexer_') and s != 'Multiplexer_Macro']  # v1.00


def read_value(section, key):  # v1.00
    with _lock:  # v1.00
        return read_ini().get(section, key, fallback='') or ''  # v1.00


def write_value(section, key, value):  # v1.00
    with _lock:  # v1.00
        parser = read_ini()  # v1.00
        if not parser.has_section(section):  # v1.00
            parser.add_section(section)  # v1.00
        parser.set(section, key, str(value))  # v1.00
        save_ini(parser)  # v1.00
    return str(value)  # v1.00


def save_ini(parser):  # v1.00
    import shutil  # v1.00
    with _lock:  # v1.00
        path = Path(userdata.data_dir()) / 'Multiplexer.ini'  # v1.00
        stream = io.StringIO()  # v1.00
        parser.write(stream)  # v1.00
        data = stream.getvalue().encode('utf-8-sig')  # v1.00
        temp = path.with_suffix('.tmp')  # v1.00
        path.parent.mkdir(parents=True, exist_ok=True)  # v1.00
        temp.write_bytes(data)  # v1.00
        if path.exists():  # v1.00
            shutil.copyfile(path, path.with_suffix('.ini.bak'))  # v1.00
        temp.replace(path)  # v1.00


def split_call(text):  # v1.00
    match = re.search(r'\b(Multiplexer[^\s(]*)\s*\(([^()]*)\)', str(text))  # v1.00
    if not match:  # v1.00
        raise ValueError('Multiplexer')  # v1.00
    args = [v.strip() for v in match[2].split(',')]  # v1.00
    if len(args) != 11:  # v1.00
        raise ValueError('Multiplexer: 11')  # v1.00
    return match[1], args  # v1.00


def as_int(value, default=0):  # v1.00
    try:  # v1.00
        return int(str(value).strip())  # v1.00
    except (TypeError, ValueError):  # v1.00
        return default  # v1.00


def pattern_args(text):  # v1.00
    match = re.fullmatch(r'\s*([AX]?PatternT\d+)\s*\(([^()]*)\)\s*(?://[^\n]*)?', text)  # v1.00
    if not match:  # v1.00
        raise ValueError('Pattern')  # v1.00
    parts = [s.strip() for s in match[2].split(',')]  # v1.00
    times = int(match[1].split('PatternT')[1])  # v1.00
    if times < 1 or len(parts) <= 8 + times or not 1 <= int(parts[3]) <= 255 or 'localvar' in parts[2].lower():  # v1.00
        raise ValueError('Pattern')  # v1.00
    return match[1], parts  # v1.00


def validate_selection(parser, section, mask):  # v1.00
    if section not in groups(parser) or not 1 <= mask <= 255:  # v1.00
        raise ValueError('Multiplexer')  # v1.00
    count = parser.getint(section, 'Number_Of_LEDs')  # v1.00
    kind = parser.get(section, 'LED_Type')  # v1.00
    if count < 1 or kind not in ('Single LEDs', 'RGB LEDs'):  # v1.00
        raise ValueError('Multiplexer')  # v1.00
    for i in range(1, 9):  # v1.00
        if mask & (1 << (i-1)):  # v1.00
            _, parts = pattern_args(parser.get(section, f'Option {i} Pattern', fallback=''))  # v1.00
            if int(parts[3]) != count * (3 if kind == 'RGB LEDs' else 1):  # v1.00
                raise ValueError('Pattern')  # v1.00
    return count, kind  # v1.00


def result(parser, section, mask, brightness, repeats, minimum, maximum, random_mode, channel):  # v1.00
    count, _ = validate_selection(parser, section, mask)  # v1.00
    if not 0 <= brightness <= 255 or not 1 <= repeats <= 255 or not 0 <= minimum <= maximum <= 1048560 or not 0 <= channel <= 255:  # v1.00
        raise ValueError('Multiplexer')  # v1.00
    control = parser.get(section, 'ControlNr', fallback='0')  # v1.00
    mode = 'CF_RANDOM|CF_SKIP0' if random_mode else 'CF_ROTATE|CF_SKIP0'  # v1.00
    args = ['#LED', '#InCh', '#LocInCh', str(brightness), str(repeats), str(mask), f'{minimum} ms', f'{maximum} ms', mode, control, str(count)]  # v1.00
    return 'Multiplexer(' + ', '.join(args) + ')$' + str(channel)  # v1.00


def transfer_layout(plan, replace=False):  # v1.00
    name,entry = plan.section()  # v1.00
    with _lock:  # v1.00
        parser = read_ini()  # v1.00
        existing = next((s for s in groups(parser) if s.casefold() == name.casefold()), None)  # v1.00
        if existing and (not is_layout(parser, existing) or (not replace and parser.get(existing, 'Playlists', fallback='') != entry['Playlists'])):  # v1.00
            raise ValueError('Ein Multiplexer mit diesem Namen ist bereits gespeichert.')  # v1.00
        if existing and existing != name:  # v1.00
            parser.remove_section(existing)  # v1.00
        if parser.has_section(name):  # v1.00
            parser.remove_section(name)  # v1.00
        parser[name] = entry  # v1.00
        if not parser.has_section('Multiplexer_Macro'):  # v1.00
            parser['Multiplexer_Macro'] = {'Version':'v1.00'}  # v1.00
        parser.set('Multiplexer_Macro','Number_Of_Multiplexers',str(len(groups(parser))))  # v1.00
        save_ini(parser)  # v1.00
    return name  # v1.00


def stored_entries():  # v1.00
    """Dieselbe INI und dieselben Einträge wie in der Makroauswahl anzeigen."""  # v1.00
    with _lock:  # v1.00
        parser = read_ini()  # v1.00
        return [(s, is_layout(parser, s), parser.get(s, 'Description', fallback='')) for s in groups(parser)]  # v1.00


def export_entry(section):  # v1.00
    with _lock:  # v1.00
        parser = read_ini()  # v1.00
        if section not in groups(parser):  # v1.00
            raise ValueError('Der gespeicherte Multiplexer wurde nicht gefunden.')  # v1.00
        result = read_ini(b'')  # v1.00
        result['Multiplexer_Macro'] = {'Version': 'v1.00', 'Number_Of_Multiplexers': '1'}  # v1.00
        result[section] = dict(parser[section])  # v1.00
        stream = io.StringIO()  # v1.00
        result.write(stream)  # v1.00
        return stream.getvalue().encode('utf-8-sig')  # v1.00


def load_entry(section):  # v1.00
    from multiplexer_core import read_ini as editor_ini  # v1.00
    from multiplexer_parallel import Layout  # v1.00
    data = export_entry(section)  # v1.00
    parser = read_ini(data)  # v1.00
    return Layout.load(parser, section) if is_layout(parser, section) else editor_ini(data)[0]  # v1.00


def duplicate_entry(section, name):  # v1.00
    from multiplexer_core import Group, write_ini  # v1.00
    from multiplexer_parallel import Layout  # v1.00
    Group(name=name).validate()  # v1.00
    with _lock:  # v1.00
        if any(s.casefold() == name.casefold() for s in groups()):  # v1.00
            raise ValueError('Ein Multiplexer mit diesem Namen ist bereits gespeichert.')  # v1.00
        entry = load_entry(section)  # v1.00
        if isinstance(entry, Layout):  # v1.00
            entry.name = name  # v1.00
            return transfer_layout(entry)  # v1.00
        entry.name = name  # v1.00
        transfer_ini(write_ini([entry]))  # v1.00
        return name  # v1.00


def delete_entry(section):  # v1.00
    """Atomar mit der vorhandenen INI-Sicherung löschen; andere Einträge erhalten."""  # v1.00
    with _lock:  # v1.00
        parser = read_ini()  # v1.00
        if section not in groups(parser):  # v1.00
            raise ValueError('Der gespeicherte Multiplexer wurde nicht gefunden.')  # v1.00
        parser.remove_section(section)  # v1.00
        if not parser.has_section('Multiplexer_Macro'):  # v1.00
            parser['Multiplexer_Macro'] = {'Version': 'v1.00'}  # v1.00
        parser.set('Multiplexer_Macro', 'Number_Of_Multiplexers', str(len(groups(parser))))  # v1.00
        save_ini(parser)  # v1.00


def is_layout(parser,section):  # v1.00
    return bool(section and parser.has_option(section,'Playlists'))  # v1.00


def local_count(text):  # v1.00
    from multiplexer_parallel import MODE  # v1.00
    _,args = split_call(text)  # v1.00
    num = int(args[5])  # v1.00
    if args[8] == MODE:  # v1.00
        if not 4 <= num <= 255:  # v1.00
            raise ValueError('LocInCh')  # v1.00
        return num  # v1.00
    return (num & 255).bit_count()+1  # v1.00


# def transfer_ini(data):  # v1.00  # v1.01 (entfallen)
def transfer_ini(data, write=True):  # v1.01
    """Editor-Gruppen prüfen und übernehmen; andere Gruppen unverändert lassen."""  # v1.00
    incoming = read_ini(data)  # v1.00
    names = groups(incoming)  # v1.00
    if not names or len({name.casefold() for name in names}) != len(names):  # v1.00
        raise ValueError('Multiplexer')  # v1.00
    for section in names:  # v1.00
        if is_layout(incoming,section):  # v1.00
            from multiplexer_parallel import Layout  # v1.00
            Layout.load(incoming,section)  # v1.00
            continue  # v1.00
        mask = sum(1 << (i-1) for i in range(1, 9) if (incoming.get(section, f'Option {i} Pattern', fallback='') or '').strip() not in ('', 'To be filled!'))  # v1.00
        validate_selection(incoming, section, mask)  # v1.00
    with _lock:  # v1.00
        destination = read_ini()  # v1.00
        for section in names:  # v1.00
            existing = next((name for name in groups(destination) if name.casefold() == section.casefold()), None)  # v1.00
            if existing is not None and is_layout(destination, existing) != is_layout(incoming, section):  # v1.00
                raise ValueError('Ein Multiplexer mit diesem Namen ist bereits gespeichert.')  # v1.00
            if existing is not None:  # v1.00
                destination.remove_section(existing)  # v1.00
            destination[section] = dict(incoming[section])  # v1.00
        if not destination.has_section('Multiplexer_Macro'):  # v1.00
            destination['Multiplexer_Macro'] = dict(incoming['Multiplexer_Macro']) if incoming.has_section('Multiplexer_Macro') else {'Version': 'v1.00'}  # v1.00
        destination.set('Multiplexer_Macro', 'Number_Of_Multiplexers', str(len(groups(destination))))  # v1.00
        # save_ini(destination)  # v1.00  # v1.01 (entfallen)
    # return names  # v1.00  # v1.01 (entfallen)
        if write:  # v1.01
            save_ini(destination)  # v1.01
    return names  # v1.00  # v1.01


def editor_defaults(parser, section):  # v1.00
    """Zusätzliche Editor-Vorgaben; bestehende Excel-Dateien brauchen sie nicht."""  # v1.00
    def number(key, default):  # v1.00
        return as_int(parser.get(section, key, fallback=str(default)), default) if parser.has_section(section) else default  # v1.00
    return {  # v1.00
        'mask': number('Preview_Selected', 255),  # v1.00
        'brightness': number('Preview_Brightness', 128),  # v1.00
        'repeats': number('Preview_Repeats', 1),  # v1.00
        'minimum': str(number('Preview_MinTime', 3000)) + ' ms',  # v1.00
        'maximum': str(number('Preview_MaxTime', 30000)) + ' ms',  # v1.00
        'random': parser.has_section(section) and parser.get(section, 'Preview_Mode', fallback='sequenziell') == 'zufällig',  # v1.00
    }  # v1.00


def save_editor_state(groups_to_save, index=0, library=None, *, entries=()):  # v1.00
    """Auch unvollständige Entwürfe atomar sichern, ohne gespeicherte Makros zu ersetzen."""  # v1.00
    import json  # v1.00
    from dataclasses import asdict  # v1.00
    state = {'version': 1, 'groups': [asdict(g) for g in groups_to_save], 'index': int(index), 'library': list(library or [])}  # v1.00
    payload = json.dumps(state, ensure_ascii=False, separators=(',', ':'))  # v1.00
    with _lock:  # v1.00
        parser = read_ini()  # v1.00
        if parser.get('Editor', 'State', fallback=None) == payload and not entries:  # v1.00
            return False  # v1.00
        for name, values in entries:  # v1.00
            if any(s.casefold() == name.casefold() for s in groups(parser)):  # v1.00
                raise ValueError('Ein Multiplexer mit diesem Namen ist bereits gespeichert.')  # v1.00
            parser[name] = dict(values)  # v1.00
            from multiplexer_parallel import Layout  # v1.00
            Layout.load(parser, name)  # v1.00
        if entries:  # v1.00
            if not parser.has_section('Multiplexer_Macro'):  # v1.00
                parser['Multiplexer_Macro'] = {'Version': 'v1.00'}  # v1.00
            parser.set('Multiplexer_Macro', 'Number_Of_Multiplexers', str(len(groups(parser))))  # v1.00
        if not parser.has_section('Editor'):  # v1.00
            parser.add_section('Editor')  # v1.00
        parser.set('Editor', 'State', payload)  # v1.00
        save_ini(parser)  # v1.00
    return True  # v1.00


def load_editor_state(legacy=None):  # v1.00
    """Arbeitsstand bevorzugen, sonst gespeicherte Einzelgruppen; alte Arbeitskopie nur als Rückfall."""  # v1.00
    import json  # v1.00
    from multiplexer_core import Group, Option, read_ini as editor_ini  # v1.00
    with _lock:  # v1.00
        parser = read_ini()  # v1.00
        payload = parser.get('Editor', 'State', fallback=None)  # v1.00
        if payload is not None:  # v1.00
            state = json.loads(payload)  # v1.00
            if state.get('version') != 1 or not isinstance(state.get('groups'), list):  # v1.00
                raise ValueError('Multiplexer: Editor State')  # v1.00
            restored = []  # v1.00
            for row in state['groups']:  # v1.00
                values = dict(row)  # v1.00
                values['options'] = [Option(**o) for o in values.get('options', [])]  # v1.00
                if len(values['options']) != 8:  # v1.00
                    raise ValueError('Multiplexer: Editor Options')  # v1.00
                restored.append(Group(**values))  # v1.00
            state['groups'] = restored or [Group()]  # v1.00
            state['index'] = max(0, min(int(state.get('index', 0)), len(state['groups'])-1))  # v1.00
            return state  # v1.00
        restored = [load_entry(name) for name in groups(parser) if not is_layout(parser, name)]  # v1.00
        if not restored and legacy is not None and Path(legacy).is_file():  # v1.00
            restored = editor_ini(Path(legacy).read_bytes())  # v1.00
        return {'groups': restored or [Group()], 'index': 0, 'library': None}  # v1.00
