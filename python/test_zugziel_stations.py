# Datei-Version: 1.00 (2026-12-18)
# Name: test_zugziel_stations.py
# Path: test_zugziel_stations.py
# Version: 1.00
# Last Update: 2026-12-18
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-17 Getrennte Daten, Migration, Reiterwechsel, Import und gesichertes Löschen prüfen.
import asyncio  # v1.00
import json  # v1.00
from pathlib import Path  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import AsyncMock, Mock, patch  # v1.00
from headless import headless_zugziel as data  # v1.00
from headless.headless_zugziel_stations import Stations  # v1.00


class StationTests(unittest.TestCase):  # v1.00
    def setUp(self):  # v1.00
        self.temp = tempfile.TemporaryDirectory()  # v1.00
        self.addCleanup(self.temp.cleanup)  # v1.00
        self.folder = Path(self.temp.name)  # v1.00
        self.store = Stations(self.folder)  # v1.00

    def test_first_start_requires_named_station_without_creating_sample_file(self):  # v1.00
        self.assertIsNone(self.store.active)  # v1.00
        self.assertEqual(self.store.entries, [])  # v1.00
        self.assertFalse(self.store.index.exists())  # v1.00
        for name in ('', ' ', 'x'*81, 'Bad\nname'):  # v1.00
            with self.assertRaises(ValueError):self.store.add(name)  # v1.00
        self.assertFalse(self.store.index.exists())  # v1.00

    def test_connections_data_build_folders_and_backups_are_independent(self):  # v1.00
        a, project = self.store.add('Hauptbahnhof')  # v1.00
        project['config'].update(usb_port='COM7', ota_host='192.0.2.1', ssid='Netz A', password='A')  # v1.00
        project['table'][0][5] = 'Ziel A'  # v1.00
        self.store.save(a, project)  # v1.00
        b, second = self.store.add('Nebenbahnhof')  # v1.00
        self.assertNotIn('usb_port', second['config'])  # v1.00
        self.assertNotIn('ota_host', second['config'])  # v1.00
        self.assertEqual(second['config']['ssid'], '')  # v1.00
        self.assertNotEqual(second['table'][0][5], 'Ziel A')  # v1.00
        second['config'].update(usb_port='/dev/ttyUSB0', ota_host='192.0.2.2')  # v1.00
        self.store.save(b, second)  # v1.00
        self.assertNotEqual(self.store.path(a).parent, self.store.path(b).parent)  # v1.00
        first = self.store.select(a)  # v1.00
        self.assertEqual(first['config']['usb_port'], 'COM7')  # v1.00
        self.assertEqual(first['config']['ota_host'], '192.0.2.1')  # v1.00
        self.assertEqual(first['table'][0][5], 'Ziel A')  # v1.00
        restored = Stations(self.folder)  # v1.00
        self.assertEqual(restored.active, a)  # v1.00
        self.assertEqual(len(restored.entries), 2)  # v1.00

    def test_legacy_migration_keeps_original_and_its_connection_settings(self):  # v1.00
        original = data.new_project()  # v1.00
        original['config'].update(usb_port='COM8', hostname='alter-host', ota_host='192.0.2.8')  # v1.00
        legacy = self.folder/'Zugzielanzeiger.json'  # v1.00
        data.save_project(legacy, original)  # v1.00
        before = legacy.read_bytes()  # v1.00
        first, copied = self.store.add('Bestand')  # v1.00
        self.assertEqual(copied['config']['usb_port'], 'COM8')  # v1.00
        self.assertEqual(copied['config']['hostname'], 'alter-host')  # v1.00
        self.assertEqual(legacy.read_bytes(), before)  # v1.00
        self.store.remove(first)  # v1.00
        _, fresh = self.store.add('Neu')  # v1.00
        self.assertNotIn('usb_port', fresh['config'])  # v1.00
        self.assertEqual(legacy.read_bytes(), before)  # v1.00

    def test_deletion_archives_only_selected_station_and_survives_restart(self):  # v1.00
        a, project = self.store.add('A')  # v1.00
        project['config']['usb_port'] = 'COM7'  # v1.00
        self.store.save(a, project)  # v1.00
        b, _ = self.store.add('B')  # v1.00
        before = self.store.path(b).read_bytes()  # v1.00
        backup = self.store.remove(a)  # v1.00
        self.assertEqual(data.load_project(backup.read_bytes())['config']['usb_port'], 'COM7')  # v1.00
        self.assertEqual(self.store.active, b)  # v1.00
        self.assertEqual(self.store.path(b).read_bytes(), before)  # v1.00
        self.assertEqual(len(Stations(self.folder).entries), 1)  # v1.00
        self.store.remove(b)  # v1.00
        restored = Stations(self.folder)  # v1.00
        self.assertEqual(restored.entries, [])  # v1.00
        self.assertIsNone(restored.active)  # v1.00

    def test_case_insensitive_duplicate_names_and_safe_folder_names(self):  # v1.00
        station, _ = self.store.add('Bahnhof / West')  # v1.00
        self.assertTrue(self.store.path(station).is_relative_to(self.folder/'Stations'))  # v1.00
        self.assertNotIn('/', self.store.export_name(station))  # v1.00
        with self.assertRaises(ValueError):self.store.add('BAHNHOF / WEST')  # v1.00

    def test_missing_project_or_broken_catalog_does_not_create_empty_replacement(self):  # v1.00
        a, _ = self.store.add('A')  # v1.00
        path = self.store.path(a)  # v1.00
        path.unlink()  # v1.00
        with self.assertRaises(OSError):self.store.select(a)  # v1.00
        self.assertFalse(path.exists())  # v1.00
        state = json.loads(self.store.index.read_text(encoding='utf-8'))  # v1.00
        state['stations'][0]['id'] = '../other'  # v1.00
        self.store.index.write_text(json.dumps(state), encoding='utf-8')  # v1.00
        with self.assertRaises(ValueError):Stations(self.folder)  # v1.00


class StationEditorTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def editor(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        temp = tempfile.TemporaryDirectory()  # v1.00
        self.addCleanup(temp.cleanup)  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.folder = Path(temp.name)  # v1.00
        editor.stations = Stations(editor.folder)  # v1.00
        editor.station_id, editor.project = editor.stations.add('A')  # v1.00
        editor.station_name = 'A'  # v1.00
        editor.path = editor.stations.path(editor.station_id)  # v1.00
        editor.station_lock = asyncio.Lock()  # v1.00
        editor.building = False  # v1.00
        editor.status, editor.progress, editor.progress_label = Mock(), Mock(), Mock()  # v1.00
        editor.content, editor.station_tabs = Mock(), Mock()  # v1.00
        editor.station_controls = [Mock()]  # v1.00
        editor.collect = AsyncMock(side_effect=lambda: editor.project)  # v1.00
        return editor  # v1.00

    async def test_switch_saves_pending_edits_before_loading_other_station(self):  # v1.00
        editor = self.editor()  # v1.00
        old = editor.station_id  # v1.00
        target, _ = editor.stations.add('B')  # v1.00
        editor.project['table'][0][5] = 'Ungespeichert'  # v1.00
        await editor.station_changed(SimpleNamespace(value=target))  # v1.00
        self.assertEqual(editor.stations.load(old)['table'][0][5], 'Ungespeichert')  # v1.00
        self.assertEqual(editor.station_id, target)  # v1.00
        self.assertNotEqual(editor.project['table'][0][5], 'Ungespeichert')  # v1.00
        self.assertEqual(editor.path, editor.stations.path(target))  # v1.00

    async def test_save_failure_keeps_station_and_blocks_switch(self):  # v1.00
        editor = self.editor()  # v1.00
        old = editor.station_id  # v1.00
        target, _ = editor.stations.add('B')  # v1.00
        editor.collect.side_effect = ValueError('invalid data')  # v1.00
        with patch('_web.web_zugziel.ui.notify'):  # v1.00
            await editor.station_changed(SimpleNamespace(value=target))  # v1.00
        self.assertEqual(editor.station_id, old)  # v1.00
        editor.station_tabs.set_value.assert_called_with(old)  # v1.00

    async def test_import_changes_only_active_station(self):  # v1.00
        editor = self.editor()  # v1.00
        old = editor.station_id  # v1.00
        other, _ = editor.stations.add('B')  # v1.00
        before = editor.stations.path(other).read_bytes()  # v1.00
        incoming = data.new_project()  # v1.00
        incoming['config'].update(usb_port='COM9', ota_host='192.0.2.9')  # v1.00
        self.assertTrue(await editor.import_station_project(incoming))  # v1.00
        self.assertEqual(editor.stations.load(old)['config']['usb_port'], 'COM9')  # v1.00
        self.assertEqual(editor.stations.path(other).read_bytes(), before)  # v1.00

    async def test_build_blocks_switch_and_late_cell_events_do_not_change_new_station(self):  # v1.00
        editor = self.editor()  # v1.00
        target, _ = editor.stations.add('B')  # v1.00
        old = editor.station_id  # v1.00
        editor.building = True  # v1.00
        with patch('_web.web_zugziel.ui.notify'):  # v1.00
            await editor.station_changed(SimpleNamespace(value=target))  # v1.00
        self.assertEqual(editor.station_id, old)  # v1.00
        before = data.dump_project(editor.project)  # v1.00
        editor.changed(SimpleNamespace(args={'data': {'_row': 0, 'c5': 'Falsch'}}), target)  # v1.00
        self.assertEqual(data.dump_project(editor.project), before)  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00


class EmptyNewStationTests(unittest.TestCase):  # v1.00
    def test_named_station_is_saved_without_example_data(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            store = Stations(Path(folder))  # v1.00
            station_id, project = store.add('Mein Bahnhof')  # v1.00
            loaded = store.load(station_id)  # v1.00
            self.assertTrue(all(not any(row) for row in loaded['table']))  # v1.00
            self.assertTrue(all(not r.get('gleis') and not r.get('pins') for r in loaded['rails']))  # v1.00
            self.assertEqual(loaded['station_name'],'Mein Bahnhof')  # v1.00
