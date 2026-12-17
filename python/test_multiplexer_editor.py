# Datei-Version: 1.00 (2026-12-17) - test_multiplexer_editor.py
# Name: test_multiplexer_editor.py
# Path: test_multiplexer_editor.py
# Version: 1.00
# Last Update: 2026-12-17
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
import copy  # v1.00
import re  # v1.00
import unittest  # v1.00
import xml.etree.ElementTree as ET  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import Mock, patch  # v1.00
from multiplexer_core import Group, ValidationError, demo_groups, read_ini, write_ini  # v1.00
from _web.multiplexer_app import Editor  # v1.00


class EditorTests(unittest.TestCase):  # v1.00
    def setUp(self):  # v1.00
        import tempfile  # v1.00
        from headless import headless_multiplexer as store  # v1.00
        self.folder = tempfile.TemporaryDirectory()  # v1.00
        self.addCleanup(self.folder.cleanup)  # v1.00
        data = patch.object(store.userdata, 'data_dir', return_value=self.folder.name)  # v1.00
        data.start()  # v1.00
        self.addCleanup(data.stop)  # v1.00
        import os  # v1.00
        env = patch.dict(os.environ, MLL_DATA_DIR=self.folder.name)  # v1.00
        env.start()  # v1.00
        self.addCleanup(env.stop)  # v1.00

    def test_timeline_upload_rejects_other_formats_and_zip_ignores_them(self):  # v1.00
        import io, zipfile  # v1.00
        editor = self.editor()  # v1.00
        for name in ('test.ini', 'test.txt', 'test.exe'):  # v1.00
            with self.subTest(name=name), self.assertRaises(ValidationError):  # v1.00
                editor.read_upload(name, b'anything')  # v1.00
        stream = io.BytesIO()  # v1.00
        with zipfile.ZipFile(stream, 'w') as archive:  # v1.00
            archive.writestr('test.ini', write_ini([demo_groups()[0]]))  # v1.00
            archive.writestr('test.txt', demo_groups()[0].options[0].code)  # v1.00
        self.assertEqual(editor.read_upload('test.zip', stream.getvalue()), ([], []))  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            editor.read_upload('test.MLL_pcf', b'', multiplexer_only=True)  # v1.00

    def test_sheet_selection_compiles_current_settings_instead_of_stale_goto_code(self):  # v1.00
        from contextlib import nullcontext  # v1.00
        from _web.web_timeline import TimelineView  # v1.00
        from _web.timeline_editor import Pattern, Step, GotoActivation  # v1.00
        from multiplexer_core import parse_pattern  # v1.00
        model = Pattern(channels=3, bits=4, steps=[Step(duration='500', goto='E', values=['x','0','0']), Step(goto='S', values=['0','x','0']), Step(goto='E', values=['0','0','0'])])  # v1.00
        sheet = SimpleNamespace(Name='Main')  # v1.00
        view = SimpleNamespace(editor=None, ws=sheet, timeline_names=lambda:['Main'], visible_names=lambda:['Main'], page=SimpleNamespace(activated=nullcontext,find_sheet=lambda name:sheet,use=Mock()))  # v1.00
        with patch('_web.web_timeline.read_pattern', return_value=model):  # v1.00
            code = list(TimelineView.mux_sheets(view))[0][2]  # v1.00
            view.page.use.assert_called_with(sheet)  # v1.00
            self.assertNotIn('SI_LocalVar', code)  # v1.00
            self.assertEqual(parse_pattern(code).channels, 3)  # v1.00
            self.assertEqual(len(parse_pattern(code).values), 2)  # v1.00
            model.steps[0].goto, model.steps[1].goto = 'E', 'S'  # v1.00
            model.goto_mode = GotoActivation.BUTTONS  # v1.00
            with self.assertRaises(ValidationError):  # v1.00
                parse_pattern(list(TimelineView.mux_sheets(view))[0][2])  # v1.00

    def test_changed_group_is_restored_without_pressing_save(self):  # v1.00
        from headless import headless_multiplexer as store  # v1.00
        editor = self.editor()  # v1.00
        editor.stop, editor.result = Mock(), Mock()  # v1.00
        editor.changed('description', 'Nach Neustart vorhanden')  # v1.00
        self.assertEqual(store.load_editor_state()['groups'][0].description, 'Nach Neustart vorhanden')  # v1.00

    def test_disconnect_saves_incomplete_draft_before_stopping(self):  # v1.00
        from headless import headless_multiplexer as store  # v1.00
        editor = self.editor()  # v1.00
        editor.group.name = ''  # v1.00
        editor.stop = Mock()  # v1.00
        editor.disconnect()  # v1.00
        self.assertEqual(store.load_editor_state()['groups'][0].name, '')  # v1.00
        editor.stop.assert_called_once()  # v1.00

    def test_editor_construction_loads_saved_entries_and_saves_working_state(self):  # v1.00
        from headless import headless_multiplexer as store  # v1.00
        store.transfer_ini(write_ini([demo_groups()[0]]))  # v1.00
        editor = Editor(lambda: None)  # v1.00
        self.assertEqual(editor.groups[0].name, demo_groups()[0].name)  # v1.00
        self.assertTrue(store.read_ini().has_section('Editor'))  # v1.00
        editor.timer.deactivate()  # v1.00
        editor.autosave_timer.deactivate()  # v1.00
        editor.view.delete()  # v1.00

    def test_failed_load_blocks_automatic_overwrite(self):  # v1.00
        from headless import headless_multiplexer as store  # v1.00
        editor = self.editor()  # v1.00
        editor.persistence_blocked = True  # v1.00
        with patch.object(store, 'save_editor_state') as save:  # v1.00
            self.assertFalse(editor.persist_working_state())  # v1.00
        save.assert_not_called()  # v1.00

    def test_idle_editor_does_not_overwrite_newer_state_from_other_window(self):  # v1.00
        from headless import headless_multiplexer as store  # v1.00
        editor = self.editor()  # v1.00
        editor.persist_working_state()  # v1.00
        newer = copy.deepcopy(editor.groups)  # v1.00
        newer[0].description = 'Aus anderem Fenster'  # v1.00
        store.save_editor_state(newer, 0)  # v1.00
        editor.persist_working_state()  # v1.00
        self.assertEqual(store.load_editor_state()['groups'][0].description, 'Aus anderem Fenster')  # v1.00

    def test_ini_import_keeps_groups_and_combined_layouts(self):  # v1.00
        from headless import headless_multiplexer as store  # v1.00
        from multiplexer_parallel import Layout, example  # v1.00
        editor = self.editor()  # v1.00
        editor.library = []  # v1.00
        group = demo_groups()[0]  # v1.00
        store.transfer_ini(write_ini([group]))  # v1.00
        name = store.transfer_layout(Layout(example(), 'Multiplexer_Zusammen'))  # v1.00
        source = store.ini_path().read_bytes()  # v1.00
        items, errors = editor.read_upload('Multiplexer.ini', source, multiplexer_only=True)  # v1.00
        self.assertEqual(errors, [])  # v1.00
        self.assertEqual([kind for kind, _ in items], ['group', 'layout'])  # v1.00
        count = editor.apply_import(items)  # v1.00
        self.assertEqual(count, 2)  # v1.00
        self.assertNotEqual(editor.groups[-1].name, group.name)  # v1.00
        self.assertEqual(store.load_entry(name).name, name)  # v1.00
        self.assertEqual(store.load_entry(name+'_2').count, Layout(example()).count)  # v1.00
        restored = store.load_editor_state()  # v1.00
        self.assertEqual(restored['groups'][-1].name, editor.groups[-1].name)  # v1.00
        exported, problems = editor.read_upload('Multiplexer.ini', editor.export_data(), multiplexer_only=True)  # v1.00
        self.assertEqual(problems, [])  # v1.00
        self.assertEqual(sum(kind=='layout' for kind, _ in exported), 2)  # v1.00

    def test_ini_import_selection_and_duplicate_names_do_not_replace_existing_groups(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.library = []  # v1.00
        original = copy.deepcopy(editor.groups[0])  # v1.00
        items, errors = editor.read_upload('test.ini', write_ini([original]), multiplexer_only=True)  # v1.00
        self.assertFalse(errors)  # v1.00
        editor.apply_import(items+items)  # v1.00
        self.assertEqual(editor.groups[0], original)  # v1.00
        self.assertEqual(len({g.name.casefold() for g in editor.groups}), len(editor.groups))  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            editor.apply_import([])  # v1.00

    def test_ini_import_reports_bad_entries_beside_valid_groups(self):  # v1.00
        editor = self.editor()  # v1.00
        data = write_ini([demo_groups()[0]]) + b'\n[Multiplexer_Defekt]\nNumber_Of_LEDs=kaputt\n'  # v1.00
        items, errors = editor.read_upload('test.ini', data, multiplexer_only=True)  # v1.00
        self.assertEqual(len(items), 1)  # v1.00
        self.assertEqual(len(errors), 1)  # v1.00
        self.assertIn('Multiplexer_Defekt', errors[0])  # v1.00

    def test_toolbar_keeps_save_and_combines_import_export(self):  # v1.00
        from nicegui import ui  # v1.00
        editor = self.editor()  # v1.00
        editor.library, editor.sheets = [], lambda: []  # v1.00
        editor.view = ui.column()  # v1.00
        editor.running, editor.single, editor.dirty = False, None, False  # v1.00
        editor.decoded, editor.play_buttons = {}, {}  # v1.00
        calls = []  # v1.00
        with patch.object(editor, 'tool', side_effect=lambda label, image, callback: calls.append((label, image))), patch.object(editor, 'preview'), patch.object(editor, 'result'):  # v1.00
            editor.render()  # v1.00
        labels = [label for label, _ in calls]  # v1.00
        self.assertIn('Timeline laden', labels)  # v1.00
        self.assertIn('Speichern', labels)  # v1.00
        self.assertIn(('Import / Export', 'Mux_import_export.svg'), calls)  # v1.00
        self.assertNotIn('Multiplexer exportieren', labels)  # v1.00
        editor.view.delete()  # v1.00

    def editor(self):  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.groups, editor.index = demo_groups(), 0  # v1.00
        editor.time_errors = {}  # v1.00
        editor.status = Mock()  # v1.00
        editor.registry_edit = set()  # v1.00
        return editor  # v1.00

    def test_fixed_prefix_is_not_part_of_the_editable_name(self):  # v1.00
        from _web.multiplexer_app import multiplexer_name  # v1.00
        editor = self.editor()  # v1.00
        field = editor.name_input('Multiplexer_Test2')  # v1.00
        self.assertEqual(field.value, 'Test2')  # v1.00
        self.assertEqual(field._props['prefix'], 'Multiplexer_')  # v1.00
        self.assertEqual(multiplexer_name('Test2'), 'Multiplexer_Test2')  # v1.00
        self.assertEqual(multiplexer_name('Multiplexer_Test2'), 'Multiplexer_Test2')  # v1.00
        field.delete()  # v1.00

    def tab_editor(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.groups = [Group(name='Multiplexer_A'), Group(name='Multiplexer_B'), Group(name='Multiplexer_C')]  # v1.00
        editor.render, editor.stop = Mock(), Mock()  # v1.00
        return editor  # v1.00

    def test_tab_move_keeps_active_group_and_saved_order(self):  # v1.00
        editor = self.tab_editor()  # v1.00
        active = editor.group  # v1.00
        editor.step_group(editor.groups[2], -1)  # v1.00
        self.assertEqual([g.name for g in editor.groups], ['Multiplexer_A', 'Multiplexer_C', 'Multiplexer_B'])  # v1.00
        self.assertIs(editor.group, active)  # v1.00
        self.assertEqual([g.name for g in read_ini(write_ini(editor.groups))], [g.name for g in editor.groups])  # v1.00

    def test_hiding_active_group_switches_selection_and_keeps_last_visible(self):  # v1.00
        editor = self.tab_editor()  # v1.00
        first = editor.group  # v1.00
        editor.hide_group(first)  # v1.00
        self.assertIsNot(editor.group, first)  # v1.00
        self.assertEqual(editor.visible_group_indices(), [1, 2])  # v1.00
        editor.hide_group(editor.groups[1])  # v1.00
        editor.hide_group(editor.groups[2])  # v1.00
        self.assertEqual(editor.visible_group_indices(), [2])  # v1.00
        editor.show_groups([first.name])  # v1.00
        self.assertEqual(editor.visible_group_indices(), [0, 2])  # v1.00

    def test_color_and_visibility_survive_ini_roundtrip(self):  # v1.00
        editor = self.tab_editor()  # v1.00
        editor.group_color(editor.groups[1], '#F00')  # v1.00
        editor.hide_group(editor.groups[1])  # v1.00
        loaded = read_ini(write_ini(editor.groups))  # v1.00
        self.assertEqual(loaded[1].extra['Editor_TabColor'], '#ff0000')  # v1.00
        self.assertEqual(loaded[1].extra['Editor_Hidden'], '1')  # v1.00
        editor.group_color(editor.groups[1], '')  # v1.00
        self.assertEqual(editor.groups[1].extra['Editor_TabColor'], '')  # v1.00

    def test_duplicate_group_is_an_independent_copy_next_to_original(self):  # v1.00
        editor = self.tab_editor()  # v1.00
        source = editor.groups[1]  # v1.00
        source.extra['Editor_TabColor'] = '#ff0000'  # v1.00
        editor.apply_group_name(source, 'Multiplexer_Kopie', duplicate=True)  # v1.00
        self.assertIs(editor.group, editor.groups[2])  # v1.00
        self.assertEqual(editor.group.name, 'Multiplexer_Kopie')  # v1.00
        editor.group.extra['Editor_TabColor'] = '#000000'  # v1.00
        self.assertEqual(source.extra['Editor_TabColor'], '#ff0000')  # v1.00

    def test_rename_rejects_duplicate_name_without_changing_group(self):  # v1.00
        editor = self.tab_editor()  # v1.00
        target = editor.groups[1]  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            editor.apply_group_name(target, editor.groups[0].name)  # v1.00
        self.assertEqual(target.name, 'Multiplexer_B')  # v1.00
        editor.apply_group_name(target, 'Multiplexer_Bahnhof West')  # v1.00
        self.assertEqual(target.name, 'Multiplexer_Bahnhof West')  # v1.00

    def test_play_stop_switches_at_the_same_pattern_and_stops_before_new_start(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.preview, editor.set_slot = Mock(), Mock()  # v1.00
        editor.play_buttons = {i: (Mock(), Mock()) for i in range(3)}  # v1.00
        editor.running, editor.single = False, None  # v1.00
        editor.toggle(0)  # v1.00
        self.assertTrue(editor.running)  # v1.00
        self.assertEqual(editor.single, 0)  # v1.00
        editor.play_buttons[0][1].set_source.assert_called_with('/mux-icons/Mux_stop.svg')  # v1.00
        editor.toggle(1)  # v1.00
        self.assertTrue(editor.running)  # v1.00
        self.assertEqual(editor.single, 1)  # v1.00
        editor.play_buttons[0][1].set_source.assert_called_with('/mux-icons/Mux_play.svg')  # v1.00
        editor.play_buttons[1][1].set_source.assert_called_with('/mux-icons/Mux_stop.svg')  # v1.00
        editor.toggle(1)  # v1.00
        self.assertFalse(editor.running)  # v1.00
        editor.play_buttons[1][1].set_source.assert_called_with('/mux-icons/Mux_play.svg')  # v1.00

    def test_group_simulation_can_be_stopped_at_its_play_button(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.running, editor.single = False, None  # v1.00
        editor.preview, editor.set_slot = Mock(), Mock()  # v1.00
        editor.play_control = Mock(), Mock(), Mock()  # v1.00
        editor.toggle()  # v1.00
        self.assertTrue(editor.running)  # v1.00
        editor.play_control[1].set_source.assert_called_with('/mux-icons/Mux_stop.svg')  # v1.00
        editor.toggle()  # v1.00
        self.assertFalse(editor.running)  # v1.00
        editor.play_control[1].set_source.assert_called_with('/mux-icons/Timeline_simulate.png')  # v1.00

    def test_original_group_names_with_spaces_can_be_combined(self):  # v1.00
        from multiplexer_parallel import Layout  # v1.00
        groups = [copy.deepcopy(demo_groups()[0]) for _ in range(2)]  # v1.00
        names = ['Multiplexer_RGB_Ferris wheel', 'Multiplexer_RGB_Ferris wheel_2']  # v1.00
        for group, name in zip(groups, names):  # v1.00
            group.name = name  # v1.00
        restored = read_ini(write_ini(groups))  # v1.00
        self.assertEqual([g.name for g in restored], names)  # v1.00
        self.assertEqual(len(Layout(restored).rows), 2)  # v1.00

    def test_reserved_name_cannot_disappear_on_ini_roundtrip(self):  # v1.00
        for name in ('Multiplexer_Macro', 'Multiplexer_macro', 'multiplexer_macro'):  # v1.00
            with self.subTest(name=name), self.assertRaises(ValidationError):  # v1.00
                write_ini([Group(name=name)])  # v1.00
        group = Group(name='Multiplexer_Macro_2')  # v1.00
        self.assertEqual(read_ini(write_ini([group]))[0].name, group.name)  # v1.00

    def test_invalid_time_blocks_use_of_previous_saved_value(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.changed = Mock()  # v1.00
        field = Mock(value='keine Zeit')  # v1.00
        Editor.edit_time(editor, 'min_ms', SimpleNamespace(sender=field))  # v1.00
        editor.changed.assert_not_called()  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            editor.require_valid_fields()  # v1.00
        field.value = '2,5 Sek'  # v1.00
        Editor.edit_time(editor, 'min_ms', SimpleNamespace(sender=field))  # v1.00
        editor.changed.assert_called_once_with('min_ms', 2500)  # v1.00
        editor.require_valid_fields()  # v1.00

    def test_group_rename_updates_its_tab_without_rebuilding_inputs(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.result, editor.preview, editor.stop = Mock(), Mock(), Mock()  # v1.00
        editor.group_tabs = [Mock()]  # v1.00
        editor.changed('name', 'Multiplexer_Bahnhof')  # v1.00
        editor.group_tabs[0].set_text.assert_called_once_with('Bahnhof')  # v1.00
        self.assertEqual(editor.group.name, 'Multiplexer_Bahnhof')  # v1.00

    def test_random_simulation_starts_with_random_active_option(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.group.mode = 'zufällig'  # v1.00
        editor.group.options[1].selected = False  # v1.00
        editor.preview, editor.set_slot = Mock(), Mock()  # v1.00
        with patch('_web.multiplexer_app.random.choice', return_value=2) as choose:  # v1.00
            editor.start()  # v1.00
        choose.assert_called_once_with([0, 2])  # v1.00
        editor.set_slot.assert_called_once_with(2)  # v1.00

    def test_single_option_test_does_not_randomize(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.group.mode = 'zufällig'  # v1.00
        editor.preview, editor.set_slot = Mock(), Mock()  # v1.00
        with patch('_web.multiplexer_app.random.choice') as choose:  # v1.00
            editor.start(1)  # v1.00
        choose.assert_not_called()  # v1.00
        editor.set_slot.assert_called_once_with(1)  # v1.00

    def test_invalid_time_prevents_export_and_transfer(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.time_errors['max_ms'] = 'Ungültige Zeit'  # v1.00
        editor.to_generator = Mock()  # v1.00
        with patch('_web.multiplexer_app.ui.download') as download, patch('_web.multiplexer_app.ui.notify'), patch('_web.multiplexer_app.STUDIO.transfer_ini') as transfer:  # v1.00
            editor.export()  # v1.00
            editor.send_studio()  # v1.00
        download.assert_not_called()  # v1.00
        transfer.assert_not_called()  # v1.00

    def test_sending_current_group_returns_success_only_after_transfer(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.groups.append(Group(name='Multiplexer_Andere leere Gruppe'))  # v1.00
        editor.to_generator = Mock()  # v1.00
        with patch('_web.multiplexer_app.ui.notify'), patch('_web.multiplexer_app.STUDIO.transfer_ini') as transfer:  # v1.00
            self.assertTrue(editor.send_studio())  # v1.00
        sent = read_ini(transfer.call_args.args[0])  # v1.00
        self.assertEqual([g.name for g in sent], [editor.group.name])  # v1.00
        editor.to_generator.assert_called_once()  # v1.00

    def test_all_toolbar_images_exist_and_custom_symbols_are_valid_svg(self):  # v1.00
        root = Path(__file__).parent  # v1.00
        source = (root / '_web/multiplexer_app.py').read_text(encoding='utf-8')  # v1.00
        names = re.findall(r"'(Mux_[^']+\.svg|Timeline_[^']+\.png)'", source)  # v1.00
        self.assertGreaterEqual(len(set(names)), 11)  # v1.00
        for name in set(names):  # v1.00
            with self.subTest(name=name):  # v1.00
                image = root / '_web/mux_icons' / name  # v1.00
                self.assertTrue(image.is_file())  # v1.00
                if image.suffix == '.svg':  # v1.00
                    self.assertTrue(ET.parse(image).getroot().tag.endswith('svg'))  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
