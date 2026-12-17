# Datei-Version: 1.00 (2026-12-17) - test_multiplexer_registry.py
# Name: test_multiplexer_registry.py
# Path: test_multiplexer_registry.py
# Version: 1.00
# Last Update: 2026-12-17
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
import copy  # v1.00
import os  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from unittest.mock import patch  # v1.00
from multiplexer_core import demo_groups, write_ini  # v1.00
from multiplexer_parallel import Layout, example  # v1.00
from headless import headless_multiplexer as store  # v1.00


class RegistryTests(unittest.TestCase):  # v1.00
    def setUp(self):  # v1.00
        folder = tempfile.TemporaryDirectory()  # v1.00
        self.addCleanup(folder.cleanup)  # v1.00
        self.folder = Path(folder.name)  # v1.00
        data = patch.object(store.userdata, 'data_dir', return_value=folder.name)  # v1.00
        data.start()  # v1.00
        self.addCleanup(data.stop)  # v1.00
        env = patch.dict(os.environ, MLL_DATA_DIR=folder.name)  # v1.00
        env.start()  # v1.00
        self.addCleanup(env.stop)  # v1.00

    def test_invalid_import_is_atomic_and_keeps_saved_entries_and_working_state(self):  # v1.00
        group = demo_groups()[0]  # v1.00
        store.transfer_ini(write_ini([group]))  # v1.00
        store.save_editor_state([group], 0)  # v1.00
        before = store.ini_path().read_bytes()  # v1.00
        name, values = Layout(example(), 'Multiplexer_Defekt').section()  # v1.00
        values['Number_Of_LEDs'] = '999'  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            store.save_editor_state([], 0, entries=[(name, values)])  # v1.00
        self.assertEqual(store.ini_path().read_bytes(), before)  # v1.00

    def test_editor_state_keeps_incomplete_groups_library_and_selection(self):  # v1.00
        from multiplexer_core import Group  # v1.00
        groups = [Group(name=''), Group(name='Multiplexer_Entwurf', repeats=50)]  # v1.00
        groups[1].extra['Editor_TabColor'] = '#ff0000'  # v1.00
        library = [{'name': 'Test', 'code': demo_groups()[0].options[0].code, 'colors': []}]  # v1.00
        self.assertTrue(store.save_editor_state(groups, 1, library))  # v1.00
        restored = store.load_editor_state()  # v1.00
        self.assertEqual(restored['groups'], groups)  # v1.00
        self.assertEqual((restored['index'], restored['library']), (1, library))  # v1.00
        self.assertEqual(store.groups(), [])  # v1.00
        self.assertFalse(store.save_editor_state(groups, 1, library))  # v1.00

    def test_editor_state_preserves_saved_macros_and_combined_groups(self):  # v1.00
        group = demo_groups()[0]  # v1.00
        store.transfer_ini(write_ini([group]))  # v1.00
        name = store.transfer_layout(Layout(example(), 'Multiplexer_Kombiniert'))  # v1.00
        before = store.export_entry(name)  # v1.00
        store.save_editor_state([group], 0)  # v1.00
        self.assertEqual(store.export_entry(name), before)  # v1.00
        store.duplicate_entry(group.name, 'Multiplexer_Kopie')  # v1.00
        self.assertEqual(store.load_editor_state()['groups'], [group])  # v1.00

    def test_first_start_prefers_studio_entries_to_old_working_ini(self):  # v1.00
        group = demo_groups()[0]  # v1.00
        store.transfer_ini(write_ini([group]))  # v1.00
        legacy = store.ini_path().parent / 'old-editor.ini'  # v1.00
        old = copy.deepcopy(group)  # v1.00
        old.name = 'Multiplexer_Veraltet'  # v1.00
        legacy.write_bytes(write_ini([old]))  # v1.00
        restored = store.load_editor_state(legacy)  # v1.00
        self.assertEqual([g.name for g in restored['groups']], [group.name])  # v1.00

    def test_first_start_migrates_old_editor_when_registry_is_empty(self):  # v1.00
        group = demo_groups()[0]  # v1.00
        legacy = store.ini_path().parent / 'old-editor.ini'  # v1.00
        legacy.write_bytes(write_ini([group]))  # v1.00
        restored = store.load_editor_state(legacy)  # v1.00
        self.assertEqual(restored['groups'][0].name, group.name)  # v1.00

    def test_named_combination_roundtrip_keeps_name_and_firmware_commands(self):  # v1.00
        plan = Layout(example(), 'Multiplexer_Mein Riesenrad')  # v1.00
        self.assertEqual(store.transfer_layout(plan), plan.name)  # v1.00
        loaded = store.load_entry(plan.name)  # v1.00
        self.assertEqual(loaded.name, plan.name)  # v1.00
        self.assertEqual(list(loaded.commands(7, 'LOC_INCH0', 'SI_1')), list(plan.commands(7, 'LOC_INCH0', 'SI_1')))  # v1.00
        self.assertEqual(loaded.macro(0), plan.macro(0))  # v1.00

    def test_old_unnamed_combinations_still_load(self):  # v1.00
        plan = Layout(example())  # v1.00
        section = store.transfer_layout(plan)  # v1.00
        loaded = store.load_entry(section)  # v1.00
        self.assertEqual(loaded.section()[0], section)  # v1.00

    def test_registry_lists_all_macro_entries_and_loads_each_type(self):  # v1.00
        group = demo_groups()[0]  # v1.00
        store.transfer_ini(write_ini([group]))  # v1.00
        section = store.transfer_layout(Layout(example(), 'Multiplexer_Kombiniert'))  # v1.00
        self.assertEqual({name: combined for name, combined, _ in store.stored_entries()}, {group.name: False, section: True})  # v1.00
        self.assertEqual(store.load_entry(group.name).options[0].code, group.options[0].code)  # v1.00
        self.assertEqual(len(store.load_entry(section).groups), 3)  # v1.00

    def test_duplicate_preserves_original_and_all_groups(self):  # v1.00
        group = demo_groups()[0]  # v1.00
        store.transfer_ini(write_ini([group]))  # v1.00
        original = store.export_entry(group.name)  # v1.00
        store.duplicate_entry(group.name, 'Multiplexer_Kopie')  # v1.00
        self.assertEqual(store.export_entry(group.name), original)  # v1.00
        self.assertEqual(store.load_entry('Multiplexer_Kopie').options[0].code, group.options[0].code)  # v1.00
        section = store.transfer_layout(Layout(example()))  # v1.00
        store.duplicate_entry(section, 'Multiplexer_Playlists Kopie')  # v1.00
        self.assertEqual(store.load_entry('Multiplexer_Playlists Kopie').name, 'Multiplexer_Playlists Kopie')  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            store.duplicate_entry(section, 'Multiplexer_Kopie')  # v1.00

    def test_named_update_requires_explicit_replace(self):  # v1.00
        plan = Layout(example(), 'Multiplexer_Mein Ablauf')  # v1.00
        store.transfer_layout(plan)  # v1.00
        before = store.ini_path().read_bytes()  # v1.00
        plan.groups[0].brightness = 17  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            store.transfer_layout(plan)  # v1.00
        self.assertEqual(store.ini_path().read_bytes(), before)  # v1.00
        store.transfer_layout(plan, replace=True)  # v1.00
        self.assertEqual(store.load_entry(plan.name).groups[0].brightness, 17)  # v1.00
        self.assertEqual(len(store.groups()), 1)  # v1.00

    def test_single_group_cannot_silently_replace_a_combination(self):  # v1.00
        name = 'Multiplexer_Mein Ablauf'  # v1.00
        store.transfer_layout(Layout(example(), name))  # v1.00
        before = store.ini_path().read_bytes()  # v1.00
        group = demo_groups()[0]  # v1.00
        group.name = name  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            store.transfer_ini(write_ini([group]))  # v1.00
        self.assertEqual(store.ini_path().read_bytes(), before)  # v1.00

    def test_delete_keeps_other_entries_and_a_recoverable_backup(self):  # v1.00
        group = demo_groups()[0]  # v1.00
        store.transfer_ini(write_ini([group]))  # v1.00
        section = store.transfer_layout(Layout(example(), 'Multiplexer_Kombiniert'))  # v1.00
        before = store.ini_path().read_bytes()  # v1.00
        store.delete_entry(group.name)  # v1.00
        self.assertEqual(store.groups(), [section])  # v1.00
        self.assertEqual(store.ini_path().with_suffix('.ini.bak').read_bytes(), before)  # v1.00
        self.assertEqual(store.read_ini().getint('Multiplexer_Macro', 'Number_Of_Multiplexers'), 1)  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
