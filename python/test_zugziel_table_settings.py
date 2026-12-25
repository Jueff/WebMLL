# Datei-Version: 1.01 (2026-12-22)
# Name: test_zugziel_table_settings.py | Version: 1.01 | Author: moosbewohner
# Path: test_zugziel_table_settings.py | Last Update: 2026-12-22
# Licence: LGPL V2.1
# History: 1.01 2026-12-22 Nachkommastellen, unzulässige Zahlen und Speicherung nach erneutem Laden prüfen.
# History: 1.00 2026-12-20 Zeichengrenzen und getrennt gespeicherte Spaltenbreiten prüfen.
import asyncio  # v1.00
import copy  # v1.00
import tempfile  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import AsyncMock, Mock, patch  # v1.00
from headless import headless_zugziel as data  # v1.00
from headless import headless_zugziel_device as device  # v1.00
from headless.headless_zugziel_stations import Stations  # v1.00
from _web.web_zugziel import Editor  # v1.00
from _web.web_zugziel_messages import error_text  # v1.00
from _web.web_i18n import use_language  # v1.00


def project():  # v1.00
    result = data.new_project()  # v1.00
    result['rails'] = [{'gleis': '1', 'seite': 'L', 'pins': [0]}]  # v1.00
    result['table'][0][5] = 'Berlin'  # v1.00
    return result  # v1.00


class TextLimitTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def test_exact_limits_and_overlong_values_for_each_display_field(self):  # v1.00
        for column, maximum in {3:5, 4:7, 5:16, 6:20, 7:20, 8:7, 9:100}.items():  # v1.00
            with self.subTest(column=column):  # v1.00
                value = project()  # v1.00
                value['table'][0][column] = 'x'*maximum  # v1.00
                data.validate_text_rows(value['table'])  # v1.00
                self.assertTrue(device.build_package(value))  # v1.00
                value['table'][0][column] += 'x'  # v1.00
                with self.assertRaises(data.TextLengthError) as caught:device.build_package(value)  # v1.00
                self.assertEqual(caught.exception.maximum, maximum)  # v1.00
                self.assertEqual(caught.exception.row, 1)  # v1.00

    def test_text_editors_enforce_limits_and_show_them_in_header_tooltips(self):  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = project()  # v1.00
        with use_language(0):columns = {column['field']:column for column in editor.text_columns()}  # v1.00
        for field, maximum in {'c3':5, 'c4':7, 'c5':16, 'c6':20, 'c7':20, 'c8':7, 'c9':100}.items():  # v1.00
            self.assertEqual(columns[field]['cellEditorParams']['maxLength'], maximum)  # v1.00
            self.assertIn(str(maximum), columns[field]['headerTooltip'])  # v1.00
        self.assertNotIn('cellEditorParams', columns['c2'])  # v1.00

    def test_legacy_long_text_can_be_loaded_for_correction_without_truncation(self):  # v1.00
        value = project()  # v1.00
        value['table'][0][9] = 'x'*120  # v1.00
        loaded = data.load_project(data.dump_project(value))  # v1.00
        self.assertEqual(loaded['table'][0][9], 'x'*120)  # v1.00
        with self.assertRaises(data.TextLengthError):data.validate_text_rows(loaded['table'])  # v1.00

    def test_invalid_multiline_paste_is_atomic(self):  # v1.00
        value = project()  # v1.00
        before = copy.deepcopy(value)  # v1.00
        with self.assertRaises(data.TextLengthError):data.paste_rows(value, 1, [['', '', '', 'Valid', '', '', '', ''], ['', '', '', 'x'*17, '', '', '', '']])  # v1.00
        self.assertEqual(value, before)  # v1.00

    async def test_invalid_import_never_replaces_existing_station(self):  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.building = False  # v1.00
        editor.project = project()  # v1.00
        editor.stations = Mock()  # v1.00
        editor.save_station = AsyncMock(return_value=True)  # v1.00
        incoming = project()  # v1.00
        incoming['table'][0][9] = 'x'*101  # v1.00
        with self.assertRaises(data.TextLengthError):await editor.import_station_project(incoming)  # v1.00
        editor.save_station.assert_not_awaited()  # v1.00
        editor.stations.save.assert_not_called()  # v1.00
        self.assertEqual(editor.project, project())  # v1.00

    def test_invalid_cell_edit_restores_old_value_and_explains_field(self):  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.station_id = 'station'  # v1.00
        editor.project = project()  # v1.00
        editor.grid = Mock()  # v1.00
        row = editor.rows()[0]  # v1.00
        row['c5'] = 'x'*17  # v1.00
        with use_language(1), patch('_web.web_zugziel.ui.notify') as notify:editor.changed(SimpleNamespace(args={'data': row}), 'station')  # v1.00
        self.assertEqual(editor.project['table'][0][5], 'Berlin')  # v1.00
        self.assertEqual(editor.grid.run_grid_method.call_args.args[1]['update'][0]['c5'], 'Berlin')  # v1.00
        message = notify.call_args.args[0]  # v1.00
        self.assertIn('16', message)  # v1.00
        self.assertIn('Destination', message)  # v1.00

    def test_length_error_is_translated_with_row_field_and_limit(self):  # v1.00
        with use_language(0):german = error_text(data.TextLengthError(4, 'Lauftext', 100))  # v1.00
        with use_language(1):english = error_text(data.TextLengthError(4, 'Lauftext', 100))  # v1.00
        self.assertNotEqual(german, english)  # v1.00
        for message in (german, english):  # v1.00
            self.assertIn('100', message)  # v1.00
            self.assertIn('4', message)  # v1.00


class ColumnWidthTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def test_saved_widths_restore_both_tables_after_reload(self):  # v1.00
        value = project()  # v1.00
        data.remember_column_widths(value, 'texts', {'c5':321, 'c9':520})  # v1.00
        data.remember_column_widths(value, 'rails', {'gleis':180, 'seite':140, 'pins':600})  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = data.load_project(data.dump_project(value))  # v1.00
        text = {column['field']: column for column in editor.text_columns()}  # v1.00
        rails = {column['field']: column for column in editor.rail_columns()}  # v1.00
        self.assertEqual(text['c5']['width'], 321)  # v1.00
        self.assertEqual(text['c9']['width'], 520)  # v1.00
        self.assertEqual([rails[field]['width'] for field in ('gleis', 'seite', 'pins')], [180,140,600])  # v1.00
        self.assertNotIn('flex', rails['pins'])  # v1.00

    def test_local_widths_never_change_firmware_or_configuration_payload(self):  # v1.00
        value = project()  # v1.00
        before = device.build_package(value), data.compiled_id(value), data.firmware_signature(value)  # v1.00
        data.remember_column_widths(value, 'texts', {'c5':500})  # v1.00
        self.assertEqual((device.build_package(value), data.compiled_id(value), data.firmware_signature(value)), before)  # v1.00
        self.assertNotIn('view', data.device_project(value))  # v1.00
        self.assertEqual(data.column_widths(data.load_project(data.export_project(value)), 'texts'), {'c5':500})  # v1.00

    def test_invalid_widths_and_unknown_columns_are_ignored(self):  # v1.00
        value = project()  # v1.00
        for view in (None, [], {'column_widths': None}, {'column_widths': {'texts': []}}):  # v1.00
            value['view'] = view  # v1.00
            self.assertEqual(data.column_widths(value, 'texts'), {})  # v1.00
        data.remember_column_widths(value, 'texts', {'c0':39, 'c1':True, 'c2':4001, 'c3':'100', 'c5':250, 'unknown':150})  # v1.00
        self.assertEqual(data.column_widths(value, 'texts'), {'c5':250})  # v1.00
        self.assertEqual(data.column_widths(value, 'rails'), {})  # v1.00

    def test_fractional_widths_are_rounded_and_invalid_numbers_rejected(self):  # v1.01
        value = project()  # v1.01
        data.remember_column_widths(value, 'texts', {'c2': 100.25, 'c5': 333.5, 'c9': 519.75, 'c0': float('nan'), 'c1': float('inf'), 'c3': True})  # v1.01
        self.assertEqual(data.column_widths(value, 'texts'), {'c2': 100, 'c5': 334, 'c9': 520})  # v1.01
        restored = data.load_project(data.export_project(value))  # v1.01
        self.assertEqual(data.column_widths(restored, 'texts'), {'c2': 100, 'c5': 334, 'c9': 520})  # v1.01

    async def test_resize_persists_only_layout_of_correct_station(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            stations = Stations(folder)  # v1.00
            first, value = stations.add('First', project())  # v1.00
            second, _ = stations.add('Second', project())  # v1.00
            editor = object.__new__(Editor)  # v1.00
            editor.station_id, editor.project, editor.stations = first, value, stations  # v1.00
            editor.station_lock = asyncio.Lock()  # v1.00
            before = copy.deepcopy(stations.load(first))  # v1.00
            editor.project['config']['first_dcc_addr'] = '999'  # v1.00
            editor.project['table'][0][5] = 'Unsaved'  # v1.00
            # event = SimpleNamespace(args={'data': {'widths': {'c5':333}}})  # v1.00  # v1.01 (entfallen)
            event = SimpleNamespace(args={'data': {'widths': {'c5':333.5}}})  # v1.00  # v1.01
            await editor.column_widths_changed(event, first, 'texts')  # v1.00
            saved = Stations(folder).load(first)  # v1.00
            self.assertEqual(saved['config'], before['config'])  # v1.00
            self.assertEqual(saved['table'], before['table'])  # v1.00
            # self.assertEqual(data.column_widths(saved, 'texts'), {'c5':333})  # v1.00  # v1.01 (entfallen)
            self.assertEqual(data.column_widths(saved, 'texts'), {'c5':334})  # v1.00  # v1.01
            self.assertEqual(data.column_widths(stations.load(second), 'texts'), {})  # v1.00
            await editor.column_widths_changed(SimpleNamespace(args={'data': {'widths': {'c5':444}}}), second, 'texts')  # v1.00
            # self.assertEqual(data.column_widths(stations.load(first), 'texts'), {'c5':333})  # v1.00  # v1.01 (entfallen)
            self.assertEqual(data.column_widths(stations.load(first), 'texts'), {'c5':334})  # v1.00  # v1.01


if __name__ == '__main__':unittest.main()  # v1.00
