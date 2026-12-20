# Datei-Version: 1.00 (2026-12-19)
# Name: headless_zugziel_device.py | Version: 1.00 | Author: moosbewohner
# Path: headless/headless_zugziel_device.py | Last Update: 2026-12-19
# Licence: LGPL V2.1
# History: 1.00 2026-12-18 ZZA-Konfiguration, Diagnose und Rücklesen im isolierten Versuch.
"""ZZA-only protocol; uses Studio Link/TcpLink including serial opening rules."""  # v1.00
from __future__ import annotations  # v1.00

import contextlib  # v1.00
import hashlib  # v1.00
import html  # v1.00
import json  # v1.00
import struct  # v1.00
import time  # v1.00
from headless import headless_zugziel as data  # v1.00

HEADER = struct.Struct('<4sHHHHII32s')  # v1.00
MAX_PACKAGE = 192 * 1024  # v1.00
MAX_TEXT = 96 * 1024  # v1.00


class PackageTooLarge(ValueError):  # v1.00
    pass  # v1.00


def build_package(project, *, validate=True):  # v1.00
    project = data.load_project(project)  # v1.00
    if validate:  # v1.00
        data.header(project)  # Same validation as firmware upload, including reserved characters.  # v1.00
    rails = data.rail_entries(project)  # v1.00
    rows = list(project['table'])  # v1.00
    while len(rows) > 1 and not any(v.strip() for v in rows[-1][2:]):  # v1.00
        rows.pop()  # v1.00
    project = data.device_project(project)  # v1.00
    messages = []  # v1.00
    for row in rows:  # v1.00
        fields = [v.strip() for v in row[3:]]  # v1.00
        fields[0] = {'G934': '#G9 ¾|11:00', 'G999': '#G999|00:00'}.get(fields[0], fields[0])  # v1.00
        messages.append('§' + '|'.join(fields))  # v1.00
    text = ''.join(messages).encode('latin-1') + b'\0'  # v1.00
    if len(text) > MAX_TEXT:  # v1.00
        raise PackageTooLarge('Konfiguration zu groß für den Gerätespeicher.')  # v1.00
    raw = json.dumps(project, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')  # v1.00
    packed = HEADER.pack(b'ZZC1', 1, len(rails), int(project['config']['first_dcc_addr']),  # v1.00
                         data.message_start(project), len(raw), len(text),  # v1.00
                         bytes.fromhex(data.firmware_signature(project)))  # v1.00
    packed += b''.join(struct.pack('<B4sc', pin, track.encode('latin-1').ljust(4, b'\0'), side.encode())  # v1.00
                       for pin, track, side in rails)  # v1.00
    packed += raw + text  # v1.00
    packed += hashlib.sha256(packed).digest()  # v1.00
    if len(packed) > MAX_PACKAGE:  # v1.00
        raise PackageTooLarge('Konfiguration zu groß für den Gerätespeicher.')  # v1.00
    return packed  # v1.00


def unpack_package(packed):  # v1.00
    if not HEADER.size + 32 <= len(packed) <= MAX_PACKAGE or hashlib.sha256(packed[:-32]).digest() != packed[-32:]:  # v1.00
        raise ValueError('Prüfsumme der Konfiguration stimmt nicht.')  # v1.00
    magic, version, count, first, text_first, njson, ntext, signature = HEADER.unpack_from(packed)  # v1.00
    start = HEADER.size + count * 6  # v1.00
    if magic != b'ZZC1' or version != 1 or not 1 <= count <= 32 or start+njson+ntext+32 != len(packed):  # v1.00
        raise ValueError('Ungültige ZZA-Konfiguration.')  # v1.00
    project = data.load_project(packed[start:start+njson])  # v1.00
    if build_package(project) != packed:  # v1.00
        raise ValueError('Ungültige ZZA-Konfiguration.')  # v1.00
    return project  # v1.00


def configuration_id(project):  # v1.00
    return hashlib.sha256(build_package(project)).hexdigest()  # v1.00


def address_overview(project):  # v1.00
    entries = data.rail_entries(project)  # v1.00
    groups = list(dict.fromkeys(e[1] for e in entries)) if project['config']['use_grp'] else [str(e[0]) for e in entries]  # v1.00
    count = len(groups)  # v1.00
    first = int(project['config']['first_dcc_addr'])  # v1.00
    change = first + int(count > 1)  # v1.00
    next_first = change + 1  # v1.00
    select_first = next_first + ((count+1)//2 if count > 1 else 0)  # v1.00
    out = [{'address': first, 'red': 'Vorheriger Text auf aktuellem Display', 'green': 'Nächster Text auf aktuellem Display'}]  # v1.00
    if count > 1:  # v1.00
        out.append({'address': change, 'red': 'Vorheriges Display', 'green': 'Nächstes Display'})  # v1.00
        for offset in range(0, count, 2):  # v1.00
            pair = groups[offset:offset+2]  # v1.00
            for base, action in [(next_first, 'Nächster Text: Display'), (select_first, 'Display')]:  # v1.00
                out.append({'address': base+offset//2, 'red': action+' '+pair[0],  # v1.00
                            'green': action+' '+pair[1] if len(pair) > 1 else ''})  # v1.00
    start = data.message_start(project)  # v1.00
    for i, row in enumerate(project['table']):  # v1.00
        if not any(row[2:]):  # v1.00
            continue  # v1.00
        address = start+i//2  # v1.00
        entry = next((r for r in out if r['address'] == address), None)  # v1.00
        if entry is None:  # v1.00
            entry = {'address': address, 'red': '', 'green': ''}  # v1.00
            out.append(entry)  # v1.00
        entry['green' if i % 2 else 'red'] = row[2] or ' · '.join(v for v in row[3:6] if v)  # v1.00
    return sorted(out, key=lambda row: row['address'])  # v1.00


def preview_svg(row, track='', side='L'):  # v1.00
    """Approximate layout only, no browser HTML from user values."""  # v1.00
    esc = lambda s: html.escape(str(s), quote=True)  # v1.00
    time_, train, dest, via1, via2, coaches, ticker = row[3:]  # v1.00
    xtrack = 492 if side == 'R' else 8  # v1.00
    xbody = 8 if side == 'R' else 75  # v1.00
    ticker_width = 420  # v1.00
    scroll = (f'<animateTransform attributeName="transform" type="translate" from="{ticker_width} 0" '  # v1.00
              f'to="-{max(ticker_width, len(ticker)*9)} 0" dur="{max(12, len(ticker)//3)}s" repeatCount="indefinite"/>'  # v1.00
              if len(ticker) > 40 else '')  # v1.00
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 128" role="img">'  # v1.00
            '<rect width="512" height="128" fill="#071018"/>'  # v1.00
            f'<defs><clipPath id="ticker"><rect x="{xbody}" y="0" width="{ticker_width}" height="23"/></clipPath></defs>'  # v1.00
            '<g fill="#d5f8ff" font-family="monospace">'  # v1.00
            f'<text x="{xtrack}" y="54" font-size="36" text-anchor="{"end" if side == "R" else "start"}">{esc(track)}</text>'  # v1.00
            f'<g clip-path="url(#ticker)"><text x="{xbody}" y="19" font-size="15">{esc(ticker)}{scroll}</text></g>'  # v1.00
            f'<text x="{xbody}" y="44" font-size="20">{esc(train)}  {esc(time_)}</text>'  # v1.00
            f'<text x="{xbody}" y="76" font-size="28">{esc(dest)}</text>'  # v1.00
            f'<text x="{xbody}" y="97" font-size="16">{esc(via1)}</text>'  # v1.00
            f'<text x="{xbody}" y="117" font-size="16">{esc(via2)}  {esc(coaches)}</text></g></svg>')  # v1.00


class Device:  # v1.00
    def __init__(self, link):  # v1.00
        self.link = link  # v1.00
        self.buffer = b''  # v1.00

    def request(self, command, timeout=5):  # v1.00
        self.link.ser.write(('~'+command+'\n').encode('ascii'))  # v1.00
        deadline = time.monotonic()+timeout  # v1.00
        while time.monotonic() < deadline:  # v1.00
            while b'\n' in self.buffer:  # v1.00
                line, self.buffer = self.buffer.split(b'\n', 1)  # v1.00
                line = line.decode('ascii', errors='replace').strip()  # v1.00
                if line.startswith('~ZZAERR '):  # v1.00
                    code = line[8:]  # v1.00
                    errors = {  # v1.00
                        'STORAGE': 'Konfiguration wurde nicht gespeichert.',  # v1.00
                        'VALIDATION': 'Prüfsumme der Konfiguration stimmt nicht.',  # v1.00
                        'ORDER': 'Übertragungsreihenfolge stimmt nicht.',  # v1.00
                        'INCOMPLETE': 'Konfiguration wurde nicht gespeichert.',  # v1.00
                        'NO_CONFIG': 'Noch keine Konfiguration auf dem Gerät gespeichert.',  # v1.00
                        'DISPLAY': 'Die Anzeige antwortet nicht.',  # v1.00
                        'BUSY': 'Es läuft noch ein Vorgang. Bitte warten.',  # v1.00
                    }  # v1.00
                    raise ValueError(errors.get(code, 'Ungültige ZZA-Konfiguration.'))  # v1.00
                if line.startswith('~ZZA '):  # v1.00
                    return line[5:]  # v1.00
            chunk = self.link.ser.read(512)  # v1.00
            self.buffer += chunk  # v1.00
            if len(self.buffer) > 8192:  # v1.00
                raise ValueError('Ungültige Antwort vom Zugzielanzeiger.')  # v1.00
        raise ValueError('Keine Antwort vom Zugzielanzeiger. Test-Firmware erforderlich.')  # v1.00

    def info(self):  # v1.00
        return dict(part.split('=', 1) for part in self.request('ZZASTATUS').split() if '=' in part)  # v1.00

    def upload(self, project, report=lambda text: None):  # v1.00
        packed = build_package(project)  # v1.00
        info = self.info()  # v1.00
        if info.get('type') != 'ZUGZIELANZEIGER' or info.get('proto') != '1':  # v1.00
            raise ValueError('Das Zielgerät ist kein kompatibler Zugzielanzeiger.')  # v1.00
        if info.get('sig') != data.firmware_signature(project):  # v1.00
            raise ValueError('Geräteeinstellungen geändert. Bitte zuerst die Firmware übertragen.')  # v1.00
        digest = hashlib.sha256(packed).hexdigest()  # v1.00
        if self.request(f'ZZABEGIN {len(packed)} {digest}') != 'READY':  # v1.00
            raise ValueError('Konfiguration wurde nicht angenommen.')  # v1.00
        try:  # v1.00
            last = -1  # v1.00
            for offset in range(0, len(packed), 96):  # v1.00
                block = packed[offset:offset+96]  # v1.00
                if self.request(f'ZZADATA {offset} {block.hex()}') != f'ACK {offset+len(block)}':  # v1.00
                    raise ValueError('Übertragungsreihenfolge stimmt nicht.')  # v1.00
                percent = (offset+len(block))*100//len(packed)  # v1.00
                if percent != last:  # v1.00
                    report(f'{percent}%')  # v1.00
                    last = percent  # v1.00
            if self.request('ZZACOMMIT', timeout=15) != 'SAVED '+digest:  # v1.00
                raise ValueError('Konfiguration wurde nicht gespeichert.')  # v1.00
        except BaseException:  # v1.00
            try:  # v1.00
                self.request('ZZAABORT', timeout=1)  # v1.00
            except (OSError, ValueError):  # v1.00
                pass  # v1.00
            raise  # v1.00
        return digest  # v1.00

    def readback(self):  # v1.00
        reply = self.request('ZZAREAD 0').split()  # v1.00
        if len(reply) != 4 or reply[0] != 'DATA':  # v1.00
            raise ValueError('Noch keine Konfiguration auf dem Gerät gespeichert.')  # v1.00
        size = int(reply[1])  # v1.00
        if not HEADER.size+32 <= size <= MAX_PACKAGE:  # v1.00
            raise ValueError('Ungültige ZZA-Konfiguration.')  # v1.00
        packed = bytearray()  # v1.00
        while len(packed) < size:  # v1.00
            parts = reply if not packed else self.request(f'ZZAREAD {len(packed)}').split()  # v1.00
            if len(parts) != 4 or parts[:3] != ['DATA', str(size), str(len(packed))]:  # v1.00
                raise ValueError('Übertragungsreihenfolge stimmt nicht.')  # v1.00
            block = bytes.fromhex(parts[3])  # v1.00
            if not 1 <= len(block) <= min(96, size-len(packed)):  # v1.00
                raise ValueError('Ungültige ZZA-Konfiguration.')  # v1.00
            packed.extend(block)  # v1.00
        return unpack_package(bytes(packed))  # v1.00


@contextlib.contextmanager  # v1.00
def connect(target, *, wlan=False, password=''):  # v1.00
    from headless.headless_dyn_config import Link, TcpLink, DynConfigError  # v1.00
    try:  # v1.00
        link = TcpLink(target, password) if wlan else Link(target, dtr=False)  # v1.00
    except DynConfigError as error:  # v1.00
        raise ValueError('WLAN-Anmeldung fehlgeschlagen. Bitte Passwort und Zielgerät prüfen.') from error  # v1.00
    try:  # v1.00
        yield Device(link)  # v1.00
    finally:  # v1.00
        link.close()  # v1.00
