# Datei-Version: 1.01 (2026-12-30)
# Name: headless_zugziel_stations.py
# Path: headless/headless_zugziel_stations.py
# Version: 1.01
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01  2026-12-30  Issue 534: Sicherung der Bahnhofsliste, beschädigte Datei finden und durch die Sicherung ersetzen. Zeilen mit '# v1.01'
#   1.00 2026-12-17 Benannte Steuerungen mit getrennten JSON- und Build-Ordnern verwalten.
"""Anzeigenamen bleiben unabhängig von sicheren, unveränderlichen Ordnerkennungen."""  # v1.00
import copy  # v1.00
import json  # v1.00
from pathlib import Path  # v1.00
import re  # v1.00
import shutil  # v1.01
import tempfile  # v1.00
import threading  # v1.00
import time  # v1.01
import unicodedata  # v1.00
import uuid  # v1.00
from headless import headless_zugziel as data  # v1.00

_LOCK = threading.RLock()  # v1.00


def find_damaged(folder):  # v1.01
    """(Datei, Sicherung oder None) der Datei, wegen der sich der Zugzielanzeiger nicht öffnen lässt. None, wenn alles lesbar ist."""  # v1.01
    folder = Path(folder)  # v1.01
    index = folder / 'Stations.json'  # v1.01
    try:  # v1.01
        stations = Stations(folder)  # v1.01
    except (OSError, ValueError):  # v1.01
        return index, _usable(index, Stations.parse)  # v1.01
    if stations.active is None:  # v1.01
        return None  # v1.01
    path = stations.path(stations.active)  # v1.01
    try:  # v1.01
        data.load_project(path.read_bytes())  # v1.01
    except (OSError, ValueError, TypeError):  # v1.01
        return path, _usable(path, data.load_project)  # v1.01
    return None  # v1.01


def _usable(path, read):  # v1.01
    """Sicherung zu path, wenn es eine lesbare gibt"""  # v1.01
    backup = path.with_suffix('.json.bak')  # v1.01
    try:  # v1.01
        read(backup.read_bytes())  # v1.01
    except (OSError, ValueError, TypeError, KeyError):  # v1.01
        return None  # v1.01
    return backup  # v1.01


def use_backup(path, backup):  # v1.01
    """Sicherung einsetzen. Die beschädigte Datei bleibt als <Name>.defekt_<Zeit> erhalten. Rückgabe: ihr neuer Name ('' wenn es sie nicht gab)"""  # v1.01
    kept = ''  # v1.01
    if path.exists():  # v1.01
        kept = path.with_name(path.name + time.strftime('.defekt_%Y%m%d_%H%M%S'))  # v1.01
        path.replace(kept)  # v1.01
    shutil.copyfile(backup, path)  # v1.01
    return str(kept)  # v1.01


class Stations:  # v1.00
    def __init__(self, folder):  # v1.00
        self.folder = Path(folder)  # v1.00
        self.index = self.folder / 'Stations.json'  # v1.00
        self.state = self._read()  # v1.00

    def _read(self):  # v1.00
        if not self.index.exists():  # v1.00
            return {'version': 1, 'active': None, 'stations': [], 'legacy_migrated': False}  # v1.00
        try:  # v1.00
            # state = json.loads(self.index.read_text(encoding='utf-8-sig'))  # v1.00  # v1.01 (entfallen)
            return self.parse(self.index.read_bytes())  # v1.01
        except (ValueError, KeyError, TypeError) as error:  # v1.01
            raise ValueError('Die Bahnhofsliste ist beschädigt. Vorhandene Dateien bleiben erhalten.') from error  # v1.01

    @staticmethod  # v1.01
    def parse(content):  # v1.01
        """Inhalt von Stations.json prüfen. ValueError, KeyError oder TypeError, wenn etwas nicht stimmt"""  # v1.01
        state = json.loads(content.decode('utf-8-sig'))  # v1.01
        if not (isinstance(state, dict) and state.get('version') == 1):raise ValueError('Stations.json')  # v1.01
        if not (isinstance(state['stations'], list)):raise ValueError('Stations.json')  # v1.01
        ids, names = set(), set()  # v1.01
        for entry in state['stations']:  # v1.01
            if not (isinstance(entry, dict) and re.fullmatch('[a-f0-9]{32}', entry['id'])):raise ValueError('Stations.json')  # v1.01
            if not (isinstance(entry['name'], str)):raise ValueError('Stations.json')  # v1.01
            name = Stations.valid_name(entry['name'])  # v1.01
            if not (entry['id'] not in ids and name.casefold() not in names):raise ValueError('Stations.json')  # v1.01
            ids.add(entry['id']); names.add(name.casefold())  # v1.01
        if not (state['active'] in ids if ids else state['active'] is None):raise ValueError('Stations.json')  # v1.01
        return state  # v1.01

    @staticmethod  # v1.00
    def valid_name(name):  # v1.00
        name = str(name).strip()  # v1.00
        if not name or len(name) > 80 or any(ord(c) < 32 for c in name):  # v1.00
            raise ValueError('Bitte einen Namen mit 1 bis 80 Zeichen eingeben.')  # v1.00
        return name  # v1.00

    def _write(self, state):  # v1.00
        self.folder.mkdir(parents=True, exist_ok=True)  # v1.00
        content = json.dumps(state, ensure_ascii=False, indent=2).encode('utf-8')  # v1.00
        with tempfile.NamedTemporaryFile(dir=self.folder, delete=False) as stream:  # v1.00
            temporary = Path(stream.name)  # v1.00
            stream.write(content)  # v1.00
        try:  # v1.00
            if self.index.exists():  # v1.01
                shutil.copyfile(self.index, self.index.with_suffix('.json.bak'))  # v1.01
            temporary.replace(self.index)  # v1.00
        finally:  # v1.00
            temporary.unlink(missing_ok=True)  # v1.00
        self.state = state  # v1.00

    @property  # v1.00
    def active(self):  # v1.00
        return self.state['active']  # v1.00

    @property  # v1.00
    def entries(self):  # v1.00
        return copy.deepcopy(self.state['stations'])  # v1.00

    def entry(self, station_id):  # v1.00
        for entry in self.state['stations']:  # v1.00
            if entry['id'] == station_id:  # v1.00
                return dict(entry)  # v1.00
        raise ValueError('Die ausgewählte Steuerung ist nicht vorhanden.')  # v1.00

    def path(self, station_id):  # v1.00
        self.entry(station_id)  # v1.00
        return self.folder / 'Stations' / station_id / 'Zugzielanzeiger.json'  # v1.00

    def load(self, station_id):  # v1.00
        # Eine fehlende/beschädigte JSON nie still durch ein leeres Projekt ersetzen.
        return data.load_project(self.path(station_id).read_bytes())  # v1.00

    def add(self, name, project=None):  # v1.00
        name = self.valid_name(name)  # v1.00
        incoming = data.load_project(project) if project is not None else None  # v1.00
        with _LOCK:  # v1.00
            self.state = self._read()  # v1.00
            if any(e['name'].casefold() == name.casefold() for e in self.entries):  # v1.00
                raise ValueError('Eine Steuerung mit diesem Namen ist bereits vorhanden.')  # v1.00
            station_id = uuid.uuid4().hex  # v1.00
            state = copy.deepcopy(self.state)  # v1.00
            state['stations'].append({'id': station_id, 'name': name})  # v1.00
            state['active'] = station_id  # v1.00
            legacy = self.folder / 'Zugzielanzeiger.json'  # v1.00
            if incoming is not None:  # v1.00: Rücklesen veröffentlicht erst die vollständige Konfiguration.
                project = incoming  # v1.00
            elif not self.entries and not state.get('legacy_migrated') and legacy.is_file():  # v1.00
                project = data.load_project(legacy.read_bytes())  # v1.00
            else:  # v1.00
                project = data.new_project()  # v1.00
                slug = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower()  # v1.00
                slug = re.sub('[^a-z0-9]+', '-', slug).strip('-')[:24] or station_id[:8]  # v1.00
                project['config']['hostname'] = 'zza-' + slug  # v1.00
            project['station_name'] = name  # v1.00
            state['legacy_migrated'] = True  # v1.00
            # Erst die Projektdatei, dann ihren Eintrag veröffentlichen; Altdatei bleibt unverändert.
            path = self.folder / 'Stations' / station_id / 'Zugzielanzeiger.json'  # v1.00
            data.save_project(path, project)  # v1.00
            self._write(state)  # v1.00
            return station_id, project  # v1.00

    def select(self, station_id):  # v1.00
        with _LOCK:  # v1.00
            self.state = self._read()  # v1.00
            project = self.load(station_id)  # v1.00
            state = copy.deepcopy(self.state)  # v1.00
            state['active'] = station_id  # v1.00
            self._write(state)  # v1.00
            return project  # v1.00

    def save(self, station_id, project):  # v1.00
        candidate = data.load_project(project)  # v1.00
        candidate['station_name'] = self.entry(station_id)['name']  # v1.00
        data.save_project(self.path(station_id), candidate)  # v1.00

    def remove(self, station_id):  # v1.00
        with _LOCK:  # v1.00
            self.state = self._read()  # v1.00
            entry = self.entry(station_id)  # v1.00
            # Sicherung abschließen, bevor der Reiter aus der Liste entfernt wird.
            backup = self.folder / 'Deleted' / station_id / self.export_name(station_id)  # v1.00
            data.save_project(backup, self.load(station_id))  # v1.00
            state = copy.deepcopy(self.state)  # v1.00
            position = next(i for i, e in enumerate(state['stations']) if e['id'] == station_id)  # v1.00
            state['stations'].pop(position)  # v1.00
            state.setdefault('deleted', []).append(entry)  # v1.00
            if state['active'] == station_id:  # v1.00
                state['active'] = state['stations'][min(position, len(state['stations'])-1)]['id'] if state['stations'] else None  # v1.00
            self._write(state)  # v1.00
            return backup  # v1.00

    def export_name(self, station_id):  # v1.00
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', self.entry(station_id)['name']).rstrip('. ')  # v1.00
        return 'Zugzielanzeiger_' + name + '.json'  # v1.00
