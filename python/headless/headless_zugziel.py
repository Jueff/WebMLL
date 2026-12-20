# Datei-Version: 1.01 (2026-12-20)
# Name: headless_zugziel.py | Version: 1.01 | Author: moosbewohner, Jürgen Winkler
# Path: headless/headless_zugziel.py | Last Update: 2026-12-20
# Licence: LGPL V2.1
# History: 1.00 2026-12-16 JSON-kompatibler Zugzielanzeiger und ESP32-PlatformIO-Projekt.
#   2026-12-20 Lauftext auf 100 Zeichen begrenzen, Layout lokal halten und Eingaben vor Übernahme prüfen.
#   2026-12-18 Neue Bahnhöfe starten mit leeren Zugzielen und Gleiszuordnungen statt Beispieldaten.
#   1.01 2026-12-20 USB-Anschlussliste (Upload und Gerätestand) zeigt nur ESP32 an, erkannt wie bei der LichtMaschine; ESP32-S3 und andere Geräte fallen weg. Zeilen mit '# v1.01'
#   Geräteauswahl wie bei der LichtMaschine (1.01): usb_port_rows liefert auch ESP32-S3 (nicht wählbar), unbekannte Anschlüsse und identifizierte Geräte anderer Hardware (Nano, Pico; gesperrt, Gruppe 'MobaLedLib Geräte mit anderer Plattform').
#   PlatformIO-Aufrufe (1.01) mit eigenem Arbeitsbereich im Projekt (pio_env): die Umgebungsvariable PLATFORMIO_WORKSPACE_DIR des Anwenders (zum Beispiel C:\Users\NAME~1) ließ libdeps und build mit der LichtMaschine zusammenfallen (Bibliotheken wurden gegenseitig gelöscht, die Firmware lag nicht in .pio/build). Zeilen mit '# v1.01'
"""Datenadapter zum TextMessages Tool v4 von raily74; kein Tk und kein Display nötig.

Original: github.com/raily74/MobaLedLib/OLED/Zugzielanzeiger/Sketch.
Die sieben Nachrichtenfelder und die Rail_Cfg-Reihenfolge entsprechen dem Sketch.
"""
from __future__ import annotations  # v1.00

import re  # v1.00
import copy  # v1.00
import hashlib  # v1.00
import io  # v1.00
import json  # v1.00
import os  # v1.00
from pathlib import Path  # v1.00
import shutil  # v1.00
import subprocess  # v1.00
import tempfile  # v1.00
import threading  # v1.00
import zipfile  # v1.00
from headless.headless_firmware_identity import ensure_target  # v1.00

TEMPLATE = Path(__file__).resolve().parents[1] / 'zugzielanzeiger' / 'firmware'  # v1.00
FIELDS = ('time', 'train', 'destination', 'via1', 'via2', 'coaches', 'ticker')  # v1.00
LIMITS = (5, 7, 16, 20, 20, 7, 100)  # v1.00
FIELD_LABELS = ('Uhrzeit', 'Zugnummer', 'Ziel', 'Zuglauf 1', 'Zuglauf 2', 'Wagenstand', 'Lauftext')  # v1.00
COLUMN_IDS = {'texts': tuple(f'c{i}' for i in range(10)), 'rails': ('gleis', 'seite', 'pins')}  # v1.00
DEFAULT_CONFIG = dict(ssid='', password='', hostname='Zugzielanzeiger', first_dcc_addr='300',  # v1.00
                      use_grp=True, set_rotation=True, random=False, min_time='20',  # v1.00
                      max_time='60', display_type='SSD1316', use_i2c=True, use_dcc=True, ota_password='')  # v1.00
BUILD_LOCK = threading.Lock()  # v1.00


class TextLengthError(ValueError):  # v1.00
    def __init__(self, row, field, maximum):  # v1.00
        self.row, self.field, self.maximum = row, field, maximum  # v1.00
        super().__init__('Text: maximale Zeichenanzahl überschritten')  # v1.00


def validate_text_rows(rows, *, start_row=1):  # v1.00
    for index, row in enumerate(rows, start_row):  # v1.00
        for column, (field, maximum) in enumerate(zip(FIELD_LABELS, LIMITS), 3):  # v1.00
            if len(str(row[column]).strip()) > maximum:raise TextLengthError(index, field, maximum)  # v1.00


def column_widths(project, table):  # v1.00
    view = project.get('view', {})  # v1.00
    state = view.get('column_widths', {}) if isinstance(view, dict) else {}  # v1.00
    widths = state.get(table, {}) if isinstance(state, dict) else {}  # v1.00
    if not isinstance(widths, dict):return {}  # v1.00
    return {field: width for field, width in widths.items() if field in COLUMN_IDS.get(table, ()) and type(width) is int and 40 <= width <= 4000}  # v1.00


def remember_column_widths(project, table, widths):  # v1.00
    valid = column_widths({'view': {'column_widths': {table: widths}}}, table)  # v1.00
    if not valid:return  # v1.00
    saved = {name: column_widths(project, name) for name in COLUMN_IDS}  # v1.00
    saved[table].update(valid)  # v1.00
    project['view'] = {'column_widths': saved}  # v1.00


def new_project():  # v1.00
    return {'table': [['']*10 for _ in range(5)],  # v1.00: Leere Eingabeplätze ohne aktive DCC-Zuordnung.
            'config': dict(DEFAULT_CONFIG),  # v1.00
            'rails': [{'gleis': '', 'seite': 'L', 'pins': []} for _ in range(5)]}  # v1.00


def number(value, lower, upper, label):  # v1.00
    try:  # v1.00
        if isinstance(value, float) and value.is_integer():  # v1.00
            value = int(value)  # v1.00
        value = int(str(value).strip())  # v1.00
    except (TypeError, ValueError):  # v1.00
        raise ValueError(f'{label}: {lower}–{upper}') from None  # v1.00
    if not lower <= value <= upper:  # v1.00
        raise ValueError(f'{label}: {lower}–{upper}')  # v1.00
    return value  # v1.00


def normalize_time(value):  # v1.00
    """Vierstellige Uhrzeiten formatieren, Sonderbefehle und andere Texte erhalten."""  # v1.00
    value = str(value).strip()  # v1.00
    if len(value) == 4 and value.isascii() and value.isdigit():  # v1.00
        if int(value[:2]) < 24 and int(value[2:]) < 60:  # v1.00
            return value[:2] + ':' + value[2:]  # v1.00
    return value  # v1.00


def load_project(data):  # v1.00
    if isinstance(data, bytes):  # v1.00
        if len(data) > 5_000_000:  # v1.00
            raise ValueError('JSON: 5 MB')  # v1.00
        data = data.decode('utf-8-sig')  # v1.00
    result = json.loads(data) if isinstance(data, str) else copy.deepcopy(data)  # v1.00
    if not isinstance(result, dict) or not isinstance(result.get('table'), list):  # v1.00
        raise ValueError('JSON: table')  # v1.00
    if not isinstance(result.get('config', {}), dict) or not isinstance(result.get('rails', []), list):  # v1.00
        raise ValueError('JSON: config / rails')  # v1.00
    if len(result['table']) > 2000 or len(result.get('rails', [])) > 64:  # v1.00
        raise ValueError('JSON: table / rails')  # v1.00
    for row in result['table']:  # v1.00
        if not isinstance(row, list) or len(row) != 10 or any(not isinstance(v, (str, int, float)) for v in row):  # v1.00
            raise ValueError('JSON: table (10)')  # v1.00
    result['table'] = [[str(v) for v in row] for row in result['table']]  # v1.00
    for row in result['table']:  # v1.00
        row[3] = normalize_time(row[3])  # v1.00
    result['config'] = {**DEFAULT_CONFIG, **result.get('config', {})}  # v1.00
    result['config'].pop('dcc_text_offset', None)  # v1.00: Überholte Reserve aus Testdateien ignorieren und beim Speichern entfernen.
    result.setdefault('rails', [])  # v1.00
    for rail in result['rails']:  # v1.00
        if not isinstance(rail, dict) or not isinstance(rail.get('pins', []), list):  # v1.00
            raise ValueError('JSON: rails')  # v1.00
    return result  # v1.00


def dump_project(project):  # v1.00
    return json.dumps(load_project(project), ensure_ascii=False, indent=2).encode('utf-8')  # v1.00


def connection_defaults(project, ports=None):  # v1.00
    """Gemeinsame lokale Verbindungsangaben eines Bahnhofs für alle Dialoge."""  # v1.00
    cfg = project['config']  # v1.00
    host = str(cfg.get('ota_host') or cfg.get('hostname') or 'Zugzielanzeiger').strip()  # v1.00
    if '.' not in host and ':' not in host:host += '.local'  # v1.00: Weder IP-Adressen noch bestehende .local-Namen verändern.
    available = ports or {}  # v1.00
    port = cfg.get('usb_port')  # v1.00
    port = port if port in available else next(iter(available)) if len(available)==1 else None  # v1.00
    mode = cfg.get('last_transport')  # v1.00
    if mode not in ('usb','wlan'):mode = 'wlan' if cfg.get('ota_host') else 'usb'  # v1.00
    return {'host':host, 'port':port, 'mode':mode,  # v1.00
            'password':str(cfg.get('current_ota_password',cfg.get('ota_password','')) or '')}  # v1.00


def remember_connection(project, mode, target, password=''):  # v1.00
    """Dialogangaben lokal merken, ohne das neue Firmware-Passwort zu überschreiben."""  # v1.00
    if mode not in ('usb','wlan'):raise ValueError('USB/WLAN')  # v1.00
    target = str(target or '').strip()  # v1.00
    if not target:raise ValueError('Bitte ein Zielgerät auswählen.')  # v1.00
    cfg = project['config']  # v1.00
    cfg['last_transport'] = mode  # v1.00
    if mode == 'usb':cfg['usb_port'] = target  # v1.00
    else:  # v1.00
        cfg['ota_host'] = target  # v1.00
        cfg['current_ota_password'] = str(password or '')  # v1.00


def export_project(project):  # v1.00
    """Bahnhof weitergeben, ohne WLAN-Zugang oder OTA-Verbindungsdaten."""  # v1.00
    exported = load_project(project)  # v1.00: Eigene Kopie, lokale Einstellungen unverändert.
    for key in ('ssid', 'password', 'hostname', 'ota_host', 'ota_password', 'current_ota_password', 'last_transport'):  # v1.00
        exported['config'].pop(key, None)  # v1.00
    return json.dumps(exported, ensure_ascii=False, indent=2).encode('utf-8')  # v1.00


def save_project(path, project):  # v1.00
    data = dump_project(project)  # v1.00
    path = Path(path)  # v1.00
    path.parent.mkdir(parents=True, exist_ok=True)  # v1.00
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:  # v1.00
        temporary = Path(stream.name)  # v1.00
        stream.write(data)  # v1.00
    try:  # v1.00
        if path.exists():  # v1.00
            shutil.copyfile(path, path.with_suffix('.json.bak'))  # v1.00
        temporary.replace(path)  # v1.00
    finally:  # v1.00
        temporary.unlink(missing_ok=True)  # v1.00


class UsbFlashProgress:  # v1.00
    """Fortschritt aller angekündigten esptool-Flash-Bereiche zusammenfassen."""  # v1.00
    def __init__(self):  # v1.00
        self.regions = []  # v1.00
        self.block = -1  # v1.00

    def feed(self, line):  # v1.00
        region = re.search(r'Flash will be erased from (0x[0-9a-f]+) to (0x[0-9a-f]+)', line, re.I)  # v1.00
        if region:  # v1.00
            start,end = (int(value,16) for value in region.groups())  # v1.00
            if end >= start:self.regions.append((start,end+1))  # v1.00
            return None  # v1.00
        if re.search(r'^Compressed \d+ bytes to \d+',line):  # v1.00
            self.block += 1  # v1.00
            return None  # v1.00
        writing = re.search(r'Writing at (0x[0-9a-f]+).*?\(\s*(\d+(?:\.\d+)?)\s*%\s*\)',line,re.I)  # v1.00
        if not writing or not self.regions:return None  # v1.00
        index = self.block  # v1.00
        if not 0 <= index < len(self.regions):  # v1.00
            address = int(writing[1],16)  # v1.00
            index = next((i for i,(start,end) in enumerate(self.regions) if start <= address < end),-1)  # v1.00
        if index < 0:return None  # v1.00
        sizes = [end-start for start,end in self.regions]  # v1.00
        completed = sum(sizes[:index]) + sizes[index]*min(100,float(writing[2]))/100  # v1.00
        return min(99,int(completed*100/sum(sizes)))  # v1.00: 100 % erst nach Prüfung des gesamten Uploads.


def paste_row(project, index, values):  # v1.00
    """Inhalte ersetzen, DCC-Platz und alle übrigen Zeilen beibehalten."""  # v1.00
    if type(index) is not int or not 0 <= index < len(project['table']):raise ValueError('JSON: table')  # v1.00
    if not isinstance(values, (list, tuple)) or len(values) != 8 or any(not isinstance(v,str) for v in values):raise ValueError('JSON: table (10)')  # v1.00
    contents = list(values)  # v1.00
    contents[1] = normalize_time(contents[1])  # v1.00
    validate_text_rows([['', '']+contents], start_row=index+1)  # v1.00
    project['table'][index][2:] = contents  # v1.00


def paste_rows(project, index, rows):  # v1.00
    """In freie Plätze kopieren, belegte Nachrichten und deren Adressen erhalten."""  # v1.00
    if type(index) is not int or not 0 <= index < len(project['table']):raise ValueError('JSON: table')  # v1.00
    if not isinstance(rows, (list, tuple)) or not rows:raise ValueError('JSON: table')  # v1.00
    candidate = copy.deepcopy(project)  # v1.00
    table = candidate['table']  # v1.00
    # Bei belegtem Ziel hinter allen vorhandenen Nachrichten beginnen; nichts verschieben.  # v1.00
    if any(any(str(v).strip() for v in row[2:]) for row in table[index:index+len(rows)]):  # v1.00
        index = max((i+1 for i,row in enumerate(table) if any(str(v).strip() for v in row[2:])), default=0)  # v1.00
        index += index % 2  # v1.00: Neue Kopien beginnen mit Rot an einer neuen DCC-Adresse.
    end = index+len(rows)  # v1.00
    if end > 2000:raise ValueError('JSON: table / rails')  # v1.00
    table.extend([['']*10 for _ in range(max(0,end-len(table)))])  # v1.00
    for offset,values in enumerate(rows):paste_row(candidate,index+offset,values)  # v1.00
    try:first = message_start(candidate)  # v1.00
    except ValueError:first = None  # v1.00: Unvollständige Gleiszuordnung bleibt bearbeitbar.
    if first is not None and first+(end-1)//2 > 2048:raise ValueError('DCC')  # v1.00
    for offset in range(index,end):  # v1.00
        table[offset][0] = str(first+offset//2) if first is not None else ''  # v1.00
        table[offset][1] = 'Rot' if offset%2 == 0 else 'Grün'  # v1.00
    project['table'] = table  # v1.00: Erst nach vollständiger Prüfung übernehmen.
    return list(range(index,end))  # v1.00


def clear_rows(project, indices):  # v1.00
    """Nachrichtenplätze bleiben erhalten: DCC-Adresse und Rot/Grün sind positionsgebunden."""  # v1.00
    indices = sorted(set(indices))  # v1.00
    if any(type(i) is not int or not 0 <= i < len(project['table']) for i in indices):  # v1.00
        raise ValueError('Zeile: ungültige Auswahl')  # v1.00
    for i in indices:  # v1.00
        project['table'][i][2:] = [''] * 8  # v1.00
    return project  # v1.00


def c_string(value, encoding="latin-1"):  # v1.00
    """Dreistellige Oktalwerte schützen Umlaute, Anführungszeichen und Folgeziffern."""  # v1.00
    value = str(value)  # v1.00
    if any(ord(c) < 32 for c in value):  # v1.00
        raise ValueError('Text: Steuerzeichen')  # v1.00
    try:  # v1.00
        data = value.encode(encoding)  # v1.00
    except UnicodeEncodeError:  # v1.00
        raise ValueError('Text: ISO-8859-1') from None  # v1.00
    return ''.join(chr(c) if 32 <= c < 127 and c not in (34, 92) else f'\\{c:03o}' for c in data)  # v1.00


def channel_values(value):  # v1.00
    """Kanalnummern der Multiplexer-Steuerung, unabhängig von der Darstellung."""  # v1.00
    values = value.replace(';', ',').split(',') if isinstance(value, str) else value  # v1.00
    return sorted({number(pin, 0, 31, 'Kanal') for pin in values if str(pin).strip()})  # v1.00


def channel_owners(rails, row_index):  # v1.00
    if not 0 <= row_index < len(rails):raise ValueError('JSON: rails')  # v1.00
    owners = {}  # v1.00
    for index, row in enumerate(rails):  # v1.00
        if index == row_index:continue  # v1.00
        for pin in channel_values(row.get('pins', [])):  # v1.00
            owners.setdefault(pin, []).append({'gleis': str(row.get('gleis') or ''), 'seite': str(row.get('seite') or '')})  # v1.00
    return owners  # v1.00


def assign_channels(rails, row_index, pins):  # v1.00
    selected = channel_values(pins)  # v1.00
    owners = channel_owners(rails, row_index)  # v1.00
    if any(pin in owners for pin in selected):raise ValueError('Kanal / GPIO: doppelt')  # v1.00
    result = copy.deepcopy(rails)  # v1.00
    result[row_index]['pins'] = selected  # v1.00
    return result  # v1.00


def rail_entries(project):  # v1.00
    entries, used = [], set()  # v1.00
    mux = bool(project['config'].get('use_i2c', True))  # v1.00
    for rail in project['rails']:  # v1.00
        if not rail.get('pins'):  # v1.00
            continue  # v1.00
        track, side = str(rail.get('gleis', '')).strip(), str(rail.get('seite', '')).upper()  # v1.00
        if not 1 <= len(track.encode('latin-1')) <= 3 or side not in ('L', 'R'):  # v1.00
            raise ValueError('Gleis / L / R')  # v1.00
        for value in rail['pins']:  # v1.00
            pin = number(value, 0, 31 if mux else 39, 'Kanal' if mux else 'GPIO')  # v1.00
            if not mux and pin not in (4, 5, 13, 15, 16, 17, 18, 19, 23):  # v1.00: Tatsächlich vorhandene freie ESP32-Ausgänge.
                raise ValueError(f'GPIO {pin}: belegt oder kein geeigneter SDA-Ausgang')  # v1.00
            if pin in used:  # v1.00
                raise ValueError(f'Kanal / GPIO {pin}: doppelt')  # v1.00
            used.add(pin)  # v1.00
            entries.append((pin, track, side))  # v1.00
    if not entries or len(entries) > 32:  # v1.00
        raise ValueError('OLED: 1–32')  # v1.00
    def key(entry):  # v1.00
        track = entry[1]  # v1.00
        return (0, int(track), track, entry[2]) if track.isdigit() else (1, track, track, entry[2])  # v1.00
    return sorted(entries, key=key)  # v1.00


def message_start(project):  # v1.00
    entries = rail_entries(project)  # v1.00
    count = len({r[1] for r in entries}) if project['config'].get('use_grp') else len(entries)  # v1.00
    return number(project['config']['first_dcc_addr'], 1, 2048, 'DCC') + 2 + 2*((count+1)//2)  # v1.00: Startadresse +2 +2 je angefangene zwei Gleise, ohne Reserve.


def header(project):  # v1.00
    project = load_project(project)  # v1.00
    validate_text_rows(project['table'])  # v1.00
    cfg = project['config']  # v1.00
    first = number(cfg['first_dcc_addr'], 1, 2048, 'DCC')  # v1.00
    low = number(cfg['min_time'], 1, 86400, 'Min')  # v1.00
    high = number(cfg['max_time'], low, 86400, 'Max')  # v1.00
    display = cfg['display_type']  # v1.00
    if display not in ('SSD1306', 'SSD1312', 'SSD1316'):  # v1.00
        raise ValueError('SSD1306 / SSD1312 / SSD1316')  # v1.00
    entries = rail_entries(project)  # v1.00
    mux = bool(cfg.get('use_i2c', True))  # v1.00
    lines = ['// Zugzielanzeiger: erzeugt von MobaLedLib Studio, Dateiversion 1.00',  # v1.00
             '#pragma once', f'const char* ssid = "{c_string(cfg["ssid"])}";',  # v1.00
             f'const char* password = "{c_string(cfg["password"])}";',  # v1.00
             f'const char* hostname = "{c_string(cfg["hostname"])}";',  # v1.00
             f'#define ZZA_OTA_PASSWORD "{c_string(cfg["ota_password"], encoding="utf-8")}"',  # v1.00
             f'#define ZZA_COMPILED_ID "{compiled_id(project)}"',  # v1.00
             f'#define ZZA_RUNTIME_SIGNATURE "{firmware_signature(project)}"',  # v1.00
             f'#define USE_DCC {int(bool(cfg.get("use_dcc", True)))}', f'#define FIRST_DCC_ADDR {first}',  # v1.00
             f'#define ZZA_FIRST_TEXT_DCC_ADDR {message_start(project)}',  # v1.00: Gleiche Adresse wie in der Tabelle.
             f'#define DISPLAY_ROT {"U8G2_R2" if cfg["set_rotation"] else "U8G2_R0"}',  # v1.00
             f'#define SSD_DISPLAY {display}', f'#define RAIL_NR_GROUPS {int(bool(cfg["use_grp"]))}',  # v1.00
             f'#define USE_I2C_MUX {int(mux)}',  # v1.00
             f'#define I2C_MUX_CHIPS {1 + max(e[0] for e in entries)//8 if mux else 1}']  # v1.00
    if cfg['random']:  # v1.00
        lines += [f'#define RAND_CHANGE_MINTIME {low}', f'#define RAND_CHANGE_MAXTIME {high}']  # v1.00
    lines += ['const PROGMEM Rail_Cfg_T Rail_Cfg[] = {']  # v1.00
    lines += [f'  {{ {pin}, "{c_string(track)}", \'{side}\' }},' for pin, track, side in entries]  # v1.00
    lines += ['};', '#define START_LINE_CHAR \'\\247\'', '#define NEXT_ENTRY_CHAR \'|\'',  # v1.00
              '#define SL "\\247"', '#define NE "|"', '#define G934 "#G9 \\276|11:00"',  # v1.00
              '#define G999 "#G999|00:00"', 'const PROGMEM char Text_Messages[] =']  # v1.00
    count = 0  # v1.00
    rows = list(project['table'])  # v1.00: Leere Eingabereserve nicht als Zugziele übertragen.
    while len(rows) > 1 and not any(value.strip() for value in rows[-1][2:]):  # v1.00
        rows.pop()  # v1.00: Nur das Ende kürzen, innere DCC-Plätze bleiben erhalten.
    for row in rows:  # v1.00
        fields = [s.strip() for s in row[3:]]  # v1.00
        # v1.00: Auch leere Plätze exportieren; Verdichten verschiebt DCC und Rot/Grün.
        for value, maximum in zip(fields, LIMITS):  # v1.00
            if any(c in value for c in '|#§'):  # v1.00
                raise ValueError('Text: reservierte Zeichen | # §')  # v1.00
            if len(value.encode('latin-1')) > maximum:  # v1.00
                raise ValueError(f'Text: maximal {maximum} Zeichen ({value[:20]})')  # v1.00
        first_value = fields[0] if fields[0] in ('G934', 'G999') else '"'+c_string(fields[0])+'"'  # v1.00
        count += 1  # v1.00
        lines.append(f'/* {count} */ SL {first_value}' + ''.join(' NE "'+c_string(s)+'"' for s in fields[1:]))  # v1.00
    if not count:  # v1.00
        raise ValueError('Zugziele: keine Einträge')  # v1.00
    if message_start(project) + (count-1)//2 > 2048:  # v1.00
        raise ValueError('DCC: letzte Adresse größer als 2048')  # v1.00
    from headless.headless_zugziel_device import build_package, PackageTooLarge  # v1.00
    try:  # v1.00: Auch direkt nach einem vollständigen Firmware-Upload zurücklesbar.
        compiled_package = build_package(project, validate=False)  # v1.00
    except PackageTooLarge:  # v1.00
        compiled_package = b'\0'  # v1.00
    lines += [';', 'const uint8_t ZZA_CompiledPackage[] PROGMEM = {',  # v1.00
              ','.join(str(v) for v in compiled_package), '};']  # v1.00
    return '\n'.join(lines + [''])  # v1.00


def prepare_project(project, folder):  # v1.00
    generated = header(project)  # erst prüfen, bevor vorhandene Dateien verändert werden  # v1.00
    folder = Path(folder)  # v1.00
    shutil.copytree(TEMPLATE, folder, dirs_exist_ok=True)  # v1.00
    (folder/'src'/'Text_Messages.h').write_text(generated, encoding='utf-8', newline='\n')  # v1.00
    return folder  # v1.00


def project_zip(project):  # v1.00
    generated = header(project).encode('utf-8')  # v1.00
    stream = io.BytesIO()  # v1.00
    with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:  # v1.00
        for path in sorted(TEMPLATE.rglob('*')):  # v1.00
            if not path.is_file() or '.pio' in path.parts:  # v1.00
                continue  # v1.00
            rel = path.relative_to(TEMPLATE).as_posix()  # v1.00
            archive.writestr('Zugzielanzeiger/'+rel, generated if rel == 'src/Text_Messages.h' else path.read_bytes())  # v1.00
        archive.writestr('Zugzielanzeiger/Zugzielanzeiger.json', dump_project(project))  # v1.00
    return stream.getvalue()  # v1.00


def pio_env(folder):  # v1.01
    """Umgebung für PlatformIO-Aufrufe im Projektordner: libdeps und build liegen im Projekt (folder/.pio), nie in einem gemeinsamen Ordner.
    Ist PLATFORMIO_WORKSPACE_DIR gesetzt (zum Beispiel auf den Benutzerordner, dann gilt es für jedes Projekt), teilte sich der Zugzielanzeiger
    libdeps/esp32 mit der LichtMaschine: PlatformIO entfernt dort die Bibliotheken des anderen Projekts, und der Build brach ab."""  # v1.01
    env = dict(os.environ)  # v1.01
    from headless.headless_dyn_config import short_path  # v1.01: Windows: 8.3-Name wie bei der LichtMaschine, Umlaute im Benutzerordner machen PlatformIO Probleme
    env['PLATFORMIO_WORKSPACE_DIR'] = str(Path(short_path(str(folder)))/'.pio')  # v1.01
    for key in ('PLATFORMIO_BUILD_DIR', 'PLATFORMIO_LIBDEPS_DIR'):  # v1.01: würden den Arbeitsbereich wieder umleiten
        env.pop(key, None)  # v1.01
    return env  # v1.01


def pio_command(pio=None):  # v1.00
    # Studio gibt seine bereits gefundene Installation vor; keine zweite Installation anlegen.
    if pio is not None:  # v1.00
        if isinstance(pio, (list, tuple)) and pio:  # v1.00
            return list(map(str, pio))  # v1.00
        if not pio:  # v1.00
            raise ValueError('PlatformIO wurde nicht gefunden.')  # v1.00
        path = Path(pio)  # v1.00
        if path.suffix.lower() == '.cmd':  # v1.00
            python = path.parent.parent/'Scripts'/'python.exe'  # v1.00
            if python.is_file():  # v1.00
                return [str(python), '-m', 'platformio']  # v1.00
        return [str(path)]  # v1.00
    import importlib.util  # v1.00
    import sys  # v1.00
    configured = os.environ.get('MLL_ZUGZIEL_PIO_PYTHON', '')  # v1.00
    if configured and Path(configured).is_file():  # v1.00
        return [configured, '-m', 'platformio']  # v1.00
    if importlib.util.find_spec('platformio') is not None:  # v1.00
        return [sys.executable, '-m', 'platformio']  # v1.00
    candidates = [Path.home()/'.platformio'/'penv', Path('C:/.platformio/penv')]  # v1.00
    for folder in candidates:  # v1.00
        for rel in ('Scripts/python.exe', 'bin/python'):  # v1.00
            if (folder/rel).is_file():  # v1.00
                return [str(folder/rel), '-m', 'platformio']  # v1.00
    command = shutil.which('pio') or shutil.which('platformio')  # v1.00
    if command:  # v1.00
        return [command]  # v1.00
    raise ValueError('PlatformIO wurde nicht gefunden.')  # v1.00


def build(project, folder, report, *, pio=None):  # v1.00
    if not BUILD_LOCK.acquire(blocking=False):  # v1.00
        raise ValueError('PlatformIO ist bereits beschäftigt.')  # v1.00
    try:  # v1.00
        folder = prepare_project(project, folder)  # v1.00
        # Derselbe bewährte Prozessleser wie beim Studio-Upload, auch für CR-Fortschritt.
        from headless.headless_esp32_ota import run_streaming  # v1.00
        code = run_streaming([*pio_command(pio), 'run', '--project-dir', str(folder), '-e', 'esp32'], report, 900,  # v1.00
                             tuple(str(project['config'].get(k, '')) for k in ('ssid', 'password', 'ota_password') if project['config'].get(k)),  # v1.00
                             env=pio_env(folder))  # v1.01
        return code  # v1.00
    finally:  # v1.00
        BUILD_LOCK.release()  # v1.00


def ota_target(host):  # v1.00
    import socket  # v1.00
    host = str(host).strip()  # v1.00
    if not host or any(c in host for c in '/\\:@ \t\n\r') or len(host) > 253:  # v1.00
        raise ValueError('IP-Adresse oder Hostname des ESP32 ist ungültig oder nicht erreichbar.')  # v1.00
    try:  # v1.00
        return socket.gethostbyname(host)  # v1.00
    except (OSError, UnicodeError):  # v1.00
        raise ValueError('IP-Adresse oder Hostname des ESP32 ist ungültig oder nicht erreichbar.') from None  # v1.00


def ota_tools(pio=None):  # v1.00
    """ESP32-Werkzeuge aus genau der verwendeten PlatformIO-Installation bestimmen."""  # v1.00
    try:  # v1.00
        result = subprocess.run([*pio_command(pio), 'system', 'info', '--json-output'],  # v1.00
                                capture_output=True, text=True, encoding='utf-8', timeout=30)  # v1.00
        if result.returncode:  # v1.00
            raise ValueError('PlatformIO: Werkzeuge nicht gefunden.')  # v1.00
        info = json.loads(result.stdout)  # v1.00
        packages = Path(os.environ.get('PLATFORMIO_PACKAGES_DIR') or (Path(info['core_dir']['value'])/'packages'))  # v1.00
        script = packages/'framework-arduinoespressif32/tools/espota.py'  # v1.00
        python = Path(info['python_exe']['value'])  # v1.00
        if not script.is_file() or not python.is_file():  # v1.00
            raise ValueError('PlatformIO: Werkzeuge nicht gefunden.')  # v1.00
        return [str(python), str(script)]  # v1.00
    except (KeyError, json.JSONDecodeError, subprocess.SubprocessError) as error:  # v1.00
        raise ValueError('PlatformIO: Werkzeuge nicht gefunden.') from error  # v1.00


def upload_wlan(project, folder, host, ota_password, report, *, pio=None):  # v1.00
    """Aktuellen Stand bauen und ausschließlich die ESP32-Anwendung per OTA senden."""  # v1.00
    address = ota_target(host)  # v1.00
    if not BUILD_LOCK.acquire(blocking=False):  # v1.00
        raise ValueError('PlatformIO ist bereits beschäftigt.')  # v1.00
    try:  # v1.00
        from headless.headless_esp32_ota import run_streaming  # v1.00
        folder = prepare_project(project, folder)  # v1.00
        secrets = tuple(str(v) for v in (project['config'].get('ssid'),  # v1.00
                        project['config'].get('password'), project['config'].get('ota_password'), ota_password) if v)  # v1.00
        code = run_streaming([*pio_command(pio), 'run', '--project-dir', str(folder), '-e', 'esp32'],  # v1.00
                             report, 900, secrets, env=pio_env(folder))  # v1.00  # v1.01
        if code:  # v1.00
            return code  # Bei fehlgeschlagenem Build niemals eine alte Binärdatei senden.  # v1.00
        firmware = folder/'.pio/build/esp32/firmware.bin'  # v1.00
        if not firmware.is_file() or firmware.read_bytes()[:1] != b'\xe9':  # v1.00
            raise ValueError('Bitte die kompilierte ESP32-Anwendungsdatei (.bin) auswählen.')  # v1.00
        ensure_target(address, 'ZUGZIELANZEIGER', wlan=True, password=ota_password, report=report)  # v1.00
        return run_streaming([*ota_tools(pio), '-i', address, '-p', '3232', '-P', '32323', '--progress',  # v1.00
                              '--auth='+str(ota_password), '-f', str(firmware)], report, 180, secrets)  # v1.00
    finally:  # v1.00
        BUILD_LOCK.release()  # v1.00


def esp32_port(port):  # v1.01
    """Nur klassische ESP32 zulassen, erkannt wie bei der LichtMaschine (headless_usb_detect): USB-Kennung und Chip. ESP32-S3 und unbekannte Anschlüsse nicht."""  # v1.01
    from headless import headless_usb_detect as UD  # v1.01
    return UD.platform_for_port(port) == 'ESP32' and UD.chip_for_port(port) not in ('ESP32S3', 'ESP32S3_USB')  # v1.01


def usb_port_list():  # v1.01
    """ESP32-Anschlüsse als Liste (Anschluss, Beschreibung), nur auflisten, niemals öffnen oder dabei ein Board zurücksetzen."""  # v1.01
    from serial.tools import list_ports  # v1.01
    return [(p.device, p.description or 'USB') for p in sorted((p for p in list_ports.comports() if esp32_port(p)), key=lambda p: p.device)]  # v1.01


def port_kind(port):  # v1.01
    """'ESP32' (klassisch, wählbar), 'ESP32S3' (gleiche Hardware, aber die Firmware ist nur für den klassischen ESP32), 'unknown' (keine Plattform erkannt)
    oder 'Nano' beziehungsweise 'Pico' (identifiziertes Gerät anderer Hardware: der CPU Typ passt nicht, in der Auswahl gesperrt).
    Erkennung wie bei der LichtMaschine, inklusive der schwachen Regeln."""  # v1.01
    from headless import headless_usb_detect as UD  # v1.01
    if esp32_port(port):  # v1.01
        return 'ESP32'  # v1.01
    platform = UD.legacy_type(UD.platform_for_port(port, weak=True))  # v1.01
    if platform == 'ESP32':  # v1.01
        return 'ESP32S3'  # v1.01
    return platform or 'unknown'  # v1.01: Nano, Pico oder unknown


def usb_port_rows():  # v1.01
    """Alle Anschlüsse, die die Geräteauswahl zeigen darf: [(Anschluss, Beschreibung, Art)], Art siehe port_kind. Nur auflisten, nie öffnen."""  # v1.01
    from serial.tools import list_ports  # v1.01
    rows = []  # v1.01
    for p in sorted(list_ports.comports(), key=lambda p: p.device):  # v1.01
        rows.append((p.device, p.description or 'USB', port_kind(p)))  # v1.01
    return rows  # v1.01


def usb_ports(selectable=False):  # v1.00
    """Anschlüsse nur auflisten, niemals öffnen oder dabei ein Board zurücksetzen. Angeboten werden nur ESP32 (v1.01).
    selectable=True: auch unbekannte Anschlüsse, die der Anwender in der Geräteauswahl wählen darf (Prüfung vor dem Hochladen)."""  # v1.00  # v1.01
    if selectable:  # v1.01
        return {device: f'{device} · {description}' for device, description, kind in usb_port_rows() if kind in ('ESP32', 'unknown')}  # v1.01
    return {device: f'{device} · {description}' for device, description in usb_port_list()}  # v1.01


def upload_usb(project, folder, port, report, *, pio=None):  # v1.00
    port = str(port).strip()  # v1.00
    if not port or port not in usb_ports(selectable=True):  # v1.00  # v1.01: auch ein unbekannter Anschluss, den der Anwender gewählt hat
        raise ValueError('Der ausgewählte USB-Anschluss ist nicht mehr verfügbar.')  # v1.00
    if not BUILD_LOCK.acquire(blocking=False):  # v1.00
        raise ValueError('PlatformIO ist bereits beschäftigt.')  # v1.00
    try:  # v1.00
        from headless.headless_esp32_ota import run_streaming  # v1.00
        folder = prepare_project(project, folder)  # v1.00
        command = [*pio_command(pio), 'run', '--project-dir', str(folder), '-e', 'esp32']  # v1.00
        secrets = tuple(str(project['config'].get(k, '')) for k in ('ssid','password','ota_password')  # v1.00
                        if project['config'].get(k))  # v1.00
        code = run_streaming(command, report, 900, secrets, env=pio_env(folder))  # v1.00  # v1.01
        if code:  # v1.00
            return code  # v1.00
        # v1.00: Kein automatisches Ausweichen auf einen anderen angeschlossenen ESP32.
        if port not in usb_ports(selectable=True):  # v1.00  # v1.01
            raise ValueError('Der ausgewählte USB-Anschluss ist nicht mehr verfügbar.')  # v1.00
        ensure_target(port, 'ZUGZIELANZEIGER', report=report)  # v1.00
        return run_streaming([*command, '-t', 'upload', '--upload-port', port], report, 180, secrets, env=pio_env(folder))  # v1.00  # v1.01
    finally:  # v1.00
        BUILD_LOCK.release()  # v1.00


def same_wlan_target(first, second):  # v1.00
    """Hostnamen und IP-Adressen desselben ESP32 als identisches Ziel behandeln."""  # v1.00
    if str(first).strip().casefold() == str(second).strip().casefold():  # v1.00
        return True  # v1.00
    try:  # v1.00
        return ota_target(first) == ota_target(second)  # v1.00
    except ValueError:  # v1.00
        return False  # v1.00


def firmware_signature(project):  # v1.00
    """Nur Compile-/Netzeinstellungen binden, Texte, Kanäle und DCC-Start bleiben dynamisch."""  # v1.00
    keys = ('ssid', 'password', 'hostname', 'ota_password', 'display_type', 'use_i2c',  # v1.00
            'use_dcc', 'use_grp', 'set_rotation', 'random', 'min_time', 'max_time')  # v1.00
    cfg = load_project(project)['config']  # v1.00
    return hashlib.sha256(json.dumps({k: cfg[k] for k in keys}, sort_keys=True,  # v1.00
                         ensure_ascii=True, separators=(',', ':')).encode()).hexdigest()  # v1.00


def device_project(project):  # v1.00
    project = load_project(project)  # v1.00
    project.pop('view', None)  # v1.00: Spaltenbreiten gehören nur zum lokalen Bahnhof, nicht zur Firmware.
    while len(project['table']) > 1 and not any(v.strip() for v in project['table'][-1][2:]):  # v1.00
        project['table'].pop()  # v1.00
    project['table'] = [['','']+list(row[2:]) for row in project['table']]  # v1.00
    project['rails'] = [r for r in project['rails'] if r.get('pins')]  # v1.00
    project['config'] = {key: project['config'][key] for key in DEFAULT_CONFIG}  # v1.00
    return project  # v1.00


def compiled_id(project):  # v1.00
    raw = json.dumps(device_project(project), ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()  # v1.00
    return hashlib.sha256(raw).hexdigest()  # v1.00
