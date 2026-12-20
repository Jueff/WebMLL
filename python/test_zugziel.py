# Datei-Version: 1.01 (2026-12-20)
# Name: test_zugziel.py | Version: 1.01 | Author: moosbewohner, Jürgen Winkler
# Path: test_zugziel.py | Last Update: 2026-12-20
# Licence: LGPL V2.1
# History: 1.00 2026-12-16 JSON, C++-Export, Zuordnung und PlatformIO-Projekt prüfen.
#   1.01 2026-12-20 Bestehende LichtMaschine-Verbindung wird vor dem USB-Upload des Zugzielanzeigers getrennt (statt abgelehnt). Zeilen mit '# v1.01'
import copy  # v1.00
import io  # v1.00
import json  # v1.00
from pathlib import Path  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from unittest.mock import AsyncMock, Mock, patch  # v1.00
import zipfile  # v1.00

from headless import headless_zugziel as data  # v1.00


def sample_project():  # v1.00: Fachtests verwenden ausdrücklich eingetragene Beispieldaten.
    project = data.new_project()  # v1.00
    project['table'] = [['301','■','','12:00','ICE 123','Berlin Hbf','','','','']]  # v1.00
    project['rails'] = [{'gleis':'1','seite':'L','pins':[0]}]  # v1.00
    return project  # v1.00


class ProjectTests(unittest.TestCase):  # v1.00
    def setUp(self):  # v1.00
        self.project = sample_project()  # v1.00
        guard = patch.object(data, 'ensure_target', return_value='ZUGZIELANZEIGER')  # v1.00
        self.guard = guard.start()  # v1.00
        self.addCleanup(guard.stop)  # v1.00

    def test_usb_identity_mismatch_prevents_upload(self):  # v1.00
        self.guard.side_effect = ValueError('Gerätetyp passt nicht')  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            with patch.object(data, 'usb_ports', return_value={'COM7':'ESP32'}), patch.object(data, 'prepare_project', return_value=Path(folder)), patch.object(data, 'pio_command', return_value=['pio']), patch('headless.headless_esp32_ota.run_streaming', return_value=0) as stream:  # v1.00
                with self.assertRaises(ValueError):data.upload_usb(self.project, folder, 'COM7', Mock())  # v1.00
                self.assertEqual(stream.call_count, 1)  # v1.00: Nur Build, kein Upload.
                self.guard.assert_called_once()  # v1.00
        self.assertFalse(data.BUILD_LOCK.locked())  # v1.00

    def test_original_json_shape_roundtrip(self):  # v1.00
        self.project['config']['ssid'] = 'Modellbahn'  # v1.00
        self.project['config']['password'] = 'kein echtes Passwort'  # v1.00
        self.project['table'][0][5] = 'Würzburg Hbf'  # v1.00
        self.project['custom'] = {'original': True}  # v1.00
        loaded = data.load_project(data.dump_project(self.project))  # v1.00
        self.assertEqual(loaded, self.project)  # v1.00

    def test_bom_json_and_empty_rail_rows(self):  # v1.00
        payload = b'\xef\xbb\xbf'+data.dump_project(self.project)  # v1.00
        loaded = data.load_project(payload)  # v1.00
        loaded['rails'].append({'gleis': '', 'seite': '', 'pins': []})  # v1.00
        self.assertEqual(data.rail_entries(loaded), [(0, '1', 'L')])  # v1.00

    def test_compact_times_and_special_commands(self):  # v1.00
        for original, expected in [('1200','12:00'),('0000','00:00'),('2359','23:59'),  # v1.00
                                   (' 0934 ','09:34'),('2460','2460'),('G934','G934'),  # v1.00
                                   ('G999','G999'),('12:00','12:00'),('','')]:  # v1.00
            with self.subTest(original=original):  # v1.00
                self.assertEqual(data.normalize_time(original), expected)  # v1.00
        self.project['table'][0][3] = '1200'  # v1.00
        loaded = data.load_project(data.dump_project(self.project))  # v1.00
        self.assertEqual(loaded['table'][0][3], '12:00')  # v1.00

    def test_destination_storage_does_not_touch_studio_data(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            base = Path(folder)  # v1.00
            studio = base/'MobaLedLib_ProgGen_Data.json'  # v1.00
            settings = base/'MobaLedTest_config.json'  # v1.00
            studio.write_text('studio-table-sentinel', encoding='utf-8')  # v1.00
            settings.write_text('studio-settings-sentinel', encoding='utf-8')  # v1.00
            own = base/'Zugzielanzeiger'  # v1.00
            data.save_project(own/'Zugzielanzeiger.json', self.project)  # v1.00
            data.prepare_project(self.project, own/'PlatformIO')  # v1.00
            self.project['table'][0][5] = 'Bonn'  # v1.00
            data.save_project(own/'Zugzielanzeiger.json', self.project)  # v1.00
            self.assertEqual(studio.read_text(encoding='utf-8'), 'studio-table-sentinel')  # v1.00
            self.assertEqual(settings.read_text(encoding='utf-8'), 'studio-settings-sentinel')  # v1.00
            self.assertTrue((own/'Zugzielanzeiger.json.bak').is_file())  # v1.00

    def test_same_wlan_device_by_hostname_and_ip(self):  # v1.00
        with patch.object(data, 'ota_target', return_value='192.0.2.1'):  # v1.00
            self.assertTrue(data.same_wlan_target('lichtmaschine.local','192.0.2.1'))  # v1.00
        with patch.object(data, 'ota_target', side_effect=['192.0.2.1','192.0.2.2']):  # v1.00
            self.assertFalse(data.same_wlan_target('lichtmaschine.local','zugziel.local'))  # v1.00

    def test_bad_json_is_rejected(self):  # v1.00
        for value in (b'{', b'[]', b'{"table":[[]]}', b'{"table":[],"config":[]}'):  # v1.00
            with self.subTest(value=value), self.assertRaises((ValueError, TypeError)):  # v1.00
                data.load_project(value)  # v1.00

    def test_json_is_backed_up_before_replace(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            path = Path(folder)/'working.json'  # v1.00
            data.save_project(path, self.project)  # v1.00
            before = path.read_bytes()  # v1.00
            self.project['table'][0][5] = 'Mainz Hbf'  # v1.00
            data.save_project(path, self.project)  # v1.00
            self.assertEqual(path.with_suffix('.json.bak').read_bytes(), before)  # v1.00
            self.assertEqual(data.load_project(path.read_bytes())['table'][0][5], 'Mainz Hbf')  # v1.00

    def test_octal_escape_and_cpp_quotes(self):  # v1.00
        self.assertEqual(data.c_string('ü7"\\'), r'\3747\042\134')  # v1.00
        for value in ('\x00', '\n', '🚂'):  # v1.00
            with self.assertRaises((ValueError, UnicodeError)):  # v1.00
                data.c_string(value)  # v1.00

    def test_header_preserves_original_seven_fields(self):  # v1.00
        row = self.project['table'][0]  # v1.00
        row[3:] = ['12:34', 'RE 42', 'Würzburg Hbf', 'Mainz', 'Frankfurt', 'ABCD', 'Verspätung 10 Min']  # v1.00
        header = data.header(self.project)  # v1.00
        self.assertIn(r'SL "12:34" NE "RE 42" NE "W\374rzburg Hbf"', header)  # v1.00
        self.assertIn(r'NE "ABCD" NE "Versp\344tung 10 Min"', header)  # v1.00
        self.assertNotIn('NE "301"', header)  # v1.00: Prüfsummen dürfen zufällig die Ziffernfolge enthalten.

    def test_new_ota_password_is_escaped_utf8_and_exported_separately(self):  # v1.00
        self.project['config']['ota_password'] = 'Sicherü7"'  # v1.00
        loaded = data.load_project(data.dump_project(self.project))  # v1.00
        self.assertEqual(loaded['config']['ota_password'], 'Sicherü7"')  # v1.00
        self.assertIn(r'#define ZZA_OTA_PASSWORD "Sicher\303\2747\042"', data.header(loaded))  # v1.00
        self.project['config']['ota_password'] = ''  # v1.00
        self.assertIn('#define ZZA_OTA_PASSWORD ""', data.header(self.project))  # v1.00

    def test_special_time_macros_remain_unquoted(self):  # v1.00
        self.project['table'][0][3] = 'G934'  # v1.00
        self.assertIn('SL G934 NE ', data.header(self.project))  # v1.00

    def test_trailing_blank_rows_are_only_input_reserve(self):  # v1.00
        self.project['table'].append(['']*10)  # v1.00
        self.assertEqual(data.header(self.project).count('/* 1 */'), 1)  # v1.00
        self.assertNotIn('/* 2 */', data.header(self.project))  # v1.00

    def test_clearing_rows_keeps_slots_and_export_after_reload(self):  # v1.00
        for name in ('Zwei', 'Drei', 'Vier', 'Fünf'):  # v1.00
            row = [''] * 10  # v1.00
            row[5] = name  # v1.00
            self.project['table'].append(row)  # v1.00
        before = copy.deepcopy(self.project['table'])  # v1.00
        data.clear_rows(self.project, [0, 2])  # v1.00
        self.assertEqual(len(self.project['table']), 5)  # v1.00
        self.assertEqual(self.project['table'][1], before[1])  # v1.00
        self.assertEqual(self.project['table'][3:], before[3:])  # v1.00
        self.assertFalse(any(self.project['table'][0][2:]))  # v1.00
        reloaded = data.load_project(data.dump_project(self.project))  # v1.00
        header = data.header(reloaded)  # v1.00
        for slot, name in ((2, 'Zwei'), (4, 'Vier')):  # v1.00
            self.assertIn(f'/* {slot} */ SL "" NE "" NE "{name}"', header)  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = reloaded  # v1.00
        rows = editor.rows()  # v1.00
        self.assertEqual([r['c0'] for r in rows], ['','304','','305','306'])  # v1.00
        self.assertEqual([r['_row'] for r in rows], list(range(5)))  # v1.00

    def test_clearing_last_row_then_append_does_not_reuse_address(self):  # v1.00
        data.clear_rows(self.project, [0])  # v1.00
        self.project['table'].append(['','','','10:00','RE 1','Bonn','','','',''])  # v1.00
        self.assertIn('/* 2 */ SL "10:00"', data.header(self.project))  # v1.00
        self.assertEqual(self.project['table'][0][3:], ['']*7)  # v1.00

    def test_invalid_clear_is_atomic(self):  # v1.00
        before = copy.deepcopy(self.project)  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            data.clear_rows(self.project, [0, 12])  # v1.00
        self.assertEqual(self.project, before)  # v1.00

    def test_ticker_cannot_overflow_firmware_buffer(self):  # v1.00
        self.project['table'][0][9] = 'X'*121  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            data.header(self.project)  # v1.00

    def test_rails_sorted_grouped_and_left_before_right(self):  # v1.00
        self.project['rails'] = [{'gleis': '2', 'seite': 'R', 'pins': [3]}, {'gleis': '1', 'seite': 'R', 'pins': [2]}, {'gleis': '1', 'seite': 'L', 'pins': [0, 4]}]  # v1.00
        self.assertEqual(data.rail_entries(self.project), [(0, '1', 'L'), (4, '1', 'L'), (2, '1', 'R'), (3, '2', 'R')])  # v1.00

    def test_channel_range_duplicates_and_track_buffer(self):  # v1.00
        for rail in ({'gleis': '1', 'seite': 'L', 'pins': [32]}, {'gleis': '1234', 'seite': 'L', 'pins': [1]}, {'gleis': '1', 'seite': 'X', 'pins': [1]}, {'gleis': '1', 'seite': 'L', 'pins': [0, 0]}):  # v1.00
            self.project['rails'] = [rail]  # v1.00
            with self.subTest(rail=rail), self.assertRaises(ValueError):  # v1.00
                data.header(self.project)  # v1.00

    def test_direct_mode_rejects_reserved_esp32_pins(self):  # v1.00
        self.project['config']['use_i2c'] = False  # v1.00
        for pin in (2, 6, 12, 21, 22, 39):  # v1.00
            self.project['rails'][0]['pins'] = [pin]  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                data.header(self.project)  # v1.00
        self.project['rails'][0]['pins'] = [16]  # v1.00
        self.assertIn('#define USE_I2C_MUX 0', data.header(self.project))  # v1.00

    def test_all_display_variants_and_number_widget_float_values(self):  # v1.00
        self.project['config']['first_dcc_addr'] = 300.0  # v1.00
        for display in ('SSD1306', 'SSD1312', 'SSD1316'):  # v1.00
            self.project['config']['display_type'] = display  # v1.00
            self.assertIn('#define SSD_DISPLAY '+display, data.header(self.project))  # v1.00

    def test_invalid_times_and_last_dcc_address(self):  # v1.00
        self.project['config']['min_time'] = '99'  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            data.header(self.project)  # v1.00
        self.project['config']['min_time'] = '20'  # v1.00
        self.project['config']['first_dcc_addr'] = '2048'  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            data.header(self.project)  # v1.00

    def test_actual_sketch_address_formula(self):  # v1.00
        self.assertEqual(data.message_start(self.project), 304)  # v1.00
        self.project['rails'] = [{'gleis': str(i), 'seite': 'L', 'pins': [i]} for i in range(4)]  # v1.00
        self.assertEqual(data.message_start(self.project), 306)  # v1.00
        self.project['rails'][0]['pins'].append(4)  # v1.00
        self.project['config']['use_grp'] = False  # v1.00
        self.assertEqual(data.message_start(self.project), 308)  # v1.00

    def test_project_zip_contains_pinned_esp32_build_and_generated_header(self):  # v1.00
        self.project['table'][0][5] = 'Bonn Hbf'  # v1.00
        with zipfile.ZipFile(io.BytesIO(data.project_zip(self.project))) as archive:  # v1.00
            names = archive.namelist()  # v1.00
            self.assertIn('Zugzielanzeiger/src/Zugzielanzeiger.ino', names)  # v1.00
            self.assertIn('Zugzielanzeiger/src/Configuration.h', names)  # v1.00
            self.assertIn('Zugzielanzeiger/src/Push_Button.h', names)  # v1.00
            ini = archive.read('Zugzielanzeiger/platformio.ini').decode()  # v1.00
            self.assertIn('[env:esp32]', ini)  # v1.00
            self.assertNotIn('[env:nano]', ini)  # v1.00
            self.assertIn('Bonn Hbf', archive.read('Zugzielanzeiger/src/Text_Messages.h').decode())  # v1.00
            self.assertFalse(any('.pio' in n or n.endswith('.exe') for n in names))  # v1.00

    def test_usb_selection_is_required_before_any_build(self):  # v1.00
        with patch.object(data, 'usb_ports', return_value={'COM7':'ESP32'}), \
             patch.object(data, 'prepare_project') as prepare:  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                data.upload_usb(self.project, 'unused', 'COM8', Mock())  # v1.00
            prepare.assert_not_called()  # v1.00

    def test_usb_build_failure_never_starts_upload(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            with patch.object(data, 'usb_ports', return_value={'COM7':'ESP32'}), \
                 patch.object(data, 'prepare_project', return_value=Path(folder)), \
                 patch.object(data, 'pio_command', return_value=['python','-m','platformio']), \
                 patch('headless.headless_esp32_ota.run_streaming', return_value=1) as stream:  # v1.00
                self.assertEqual(data.upload_usb(self.project, folder, 'COM7', Mock()), 1)  # v1.00
                self.assertEqual(stream.call_count, 1)  # v1.00
        self.assertFalse(data.BUILD_LOCK.locked())  # v1.00

    def test_usb_never_falls_back_to_another_board(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            with patch.object(data, 'usb_ports', side_effect=[{'COM7':'ESP32'}, {'COM8':'Other'}]), \
                 patch.object(data, 'prepare_project', return_value=Path(folder)), \
                 patch.object(data, 'pio_command', return_value=['python','-m','platformio']), \
                 patch('headless.headless_esp32_ota.run_streaming', return_value=0) as stream:  # v1.00
                with self.assertRaises(ValueError):  # v1.00
                    data.upload_usb(self.project, folder, 'COM7', Mock())  # v1.00
                self.assertEqual(stream.call_count, 1)  # v1.00
        self.assertFalse(data.BUILD_LOCK.locked())  # v1.00

    def test_usb_upload_passes_selected_port_on_windows_and_linux(self):  # v1.00
        for port in ('COM7','/dev/ttyUSB0'):  # v1.00
            with self.subTest(port=port), tempfile.TemporaryDirectory() as folder:  # v1.00
                with patch.object(data, 'usb_ports', return_value={port:'ESP32'}), \
                     patch.object(data, 'prepare_project', return_value=Path(folder)), \
                     patch.object(data, 'pio_command', return_value=['python','-m','platformio']), \
                     patch('headless.headless_esp32_ota.run_streaming', side_effect=[0,0]) as stream:  # v1.00
                    self.assertEqual(data.upload_usb(self.project, folder, port, Mock()), 0)  # v1.00
                    self.assertEqual(stream.call_args.args[0][-4:], ['-t','upload','--upload-port',port])  # v1.00

    def test_studio_pio_selection_has_priority_over_standalone(self):  # v1.00
        with patch.dict('os.environ', {'MLL_ZUGZIEL_PIO_PYTHON':'unused'}):  # v1.00
            self.assertEqual(data.pio_command('/usr/bin/pio'), [str(Path('/usr/bin/pio'))])  # v1.00
            self.assertEqual(data.pio_command(['python','-m','platformio']), ['python','-m','platformio'])  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                data.pio_command('')  # v1.00

    def test_optional_studio_tab_is_off_until_enabled(self):  # v1.00
        from _web import web_tabs  # v1.00
        values = {'BeginnerMode':'0'}  # v1.00
        ctrl = Mock(getConfigData=lambda key: values.get(key))  # v1.00
        self.assertFalse(web_tabs.tab_enabled('zugziel',ctrl))  # v1.00
        values['ShowZugzielanzeiger'] = '1'  # v1.00
        self.assertTrue(web_tabs.tab_enabled('zugziel',ctrl))  # v1.00
        values['BeginnerMode'] = '1'  # v1.00
        self.assertTrue(web_tabs.tab_enabled('zugziel',ctrl))  # v1.00
        values['ShowZugzielanzeiger'] = '0'  # v1.00
        self.assertFalse(web_tabs.tab_enabled('zugziel',ctrl))  # v1.00
        self.assertEqual(web_tabs.TAB_URLS['Zugzielanzeiger'],'zugziel')  # v1.00
        self.assertEqual(web_tabs.PARAM_ADDITIONS['ShowZugzielanzeiger'][0]['Default'],'')  # v1.00

    def test_ota_target_rejects_urls_and_preserves_no_shell_arguments(self):  # v1.00
        for host in ('', 'http://esp32', 'host:3232', 'bad host', 'host/path'):  # v1.00
            with self.subTest(host=host), self.assertRaises(ValueError):  # v1.00
                data.ota_target(host)  # v1.00
        with patch('socket.gethostbyname', return_value='192.0.2.1'):  # v1.00
            self.assertEqual(data.ota_target('zugziel.local'), '192.0.2.1')  # v1.00

    def test_wlan_build_failure_never_uploads_stale_binary(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            with patch.object(data, 'ota_target', return_value='192.0.2.1'), \
                 patch.object(data, 'prepare_project', return_value=Path(folder)), \
                 patch.object(data, 'pio_command', return_value=['python','-m','platformio']), \
                 patch.object(data, 'ota_tools') as tools, \
                 patch('headless.headless_esp32_ota.run_streaming', return_value=1) as stream:  # v1.00
                self.assertEqual(data.upload_wlan(self.project, folder, 'zugziel.local', '', Mock()), 1)  # v1.00
                self.assertEqual(stream.call_count, 1)  # v1.00
                tools.assert_not_called()  # v1.00
        self.assertFalse(data.BUILD_LOCK.locked())  # v1.00

    def test_wlan_upload_uses_built_application_and_fixed_return_port(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            firmware = Path(folder)/'.pio/build/esp32/firmware.bin'  # v1.00
            firmware.parent.mkdir(parents=True)  # v1.00
            firmware.write_bytes(bytes([0xe9])+b'firmware')  # v1.00
            with patch.object(data, 'ota_target', return_value='192.0.2.1'), \
                 patch.object(data, 'prepare_project', return_value=Path(folder)), \
                 patch.object(data, 'pio_command', return_value=['python','-m','platformio']), \
                 patch.object(data, 'ota_tools', return_value=['python','espota.py']), \
                 patch('headless.headless_esp32_ota.run_streaming', side_effect=[0,0]) as stream:  # v1.00
                self.assertEqual(data.upload_wlan(self.project, folder, 'zugziel.local', 'secret', Mock()), 0)  # v1.00
                command = stream.call_args.args[0]  # v1.00
                self.assertEqual(command[command.index('-P')+1], '32323')  # v1.00
                self.assertEqual(command[command.index('-i')+1], '192.0.2.1')  # v1.00
                self.assertEqual(command[-1], str(firmware))  # v1.00
                self.assertIn('secret', stream.call_args.args[3])  # v1.00
                self.assertIn('--progress', command)  # v1.00
        self.assertFalse(data.BUILD_LOCK.locked())  # v1.00

    def test_invalid_header_does_not_modify_existing_build(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            path = Path(folder)/'src'  # v1.00
            path.mkdir()  # v1.00
            header = path/'Text_Messages.h'  # v1.00
            header.write_text('vorher')  # v1.00
            self.project['config']['display_type'] = 'unbekannt'  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                data.prepare_project(self.project, folder)  # v1.00
            self.assertEqual(header.read_text(), 'vorher')  # v1.00


class EditorTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_usb_transfer_works_without_separate_compile_button(self):  # v1.00
        import queue  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.building = False  # v1.00
        editor.save = AsyncMock(return_value=True)  # v1.00
        editor.project = sample_project()  # v1.00
        editor.path = Path('stations')/'active'/'Zugzielanzeiger.json'  # v1.00
        editor.upload_button = Mock()  # v1.00
        editor.output, editor.progress, editor.progress_label, editor.status = Mock(), Mock(), Mock(), Mock()  # v1.00
        editor.tabs = Mock()  # v1.00
        editor.transfer_dialog, editor.transfer_title, editor.transfer_close = Mock(), Mock(), Mock()  # v1.00
        editor.station_name = 'Testbahnhof'  # v1.00
        editor.messages = queue.Queue()  # v1.00
        editor.execute_job = AsyncMock(return_value=0)  # v1.00
        await editor.transfer('usb', 'COM7')  # v1.00
        self.assertFalse(editor.building)  # v1.00
        self.assertEqual(editor.execute_job.call_args.args[2], editor.path.parent/'PlatformIO')  # v1.00
        editor.upload_button.enable.assert_called_once()  # v1.00
        editor.status.set_text.assert_called_with('USB-Übertragung erfolgreich.')  # v1.00
        editor.transfer_dialog.open.assert_called_once()  # v1.00
        editor.transfer_close.enable.assert_called_once()  # v1.00
        editor.progress.set_text_color.assert_called_with('positive')  # v1.00
        editor.tabs.set_value.assert_not_called()  # v1.00

    async def test_failed_transfer_colors_bar_red_and_releases_controls(self):  # v1.00
        import queue  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        for result in (1, OSError('Testfehler')):  # v1.00
            editor=object.__new__(Editor)  # v1.00
            editor.building=False  # v1.00
            editor.save=AsyncMock(return_value=True)  # v1.00
            editor.project=sample_project()  # v1.00
            editor.path=Path('stations/active/Zugzielanzeiger.json')  # v1.00
            editor.station_name='Test'  # v1.00
            editor.messages=queue.Queue()  # v1.00
            for name in ('upload_button','output','progress','progress_label','status','transfer_dialog','transfer_title','transfer_close'):  # v1.00
                setattr(editor,name,Mock())  # v1.00
            editor.execute_job=AsyncMock(side_effect=result) if isinstance(result,Exception) else AsyncMock(return_value=result)  # v1.00
            with patch('_web.web_zugziel.ui.notify'):  # v1.00
                await editor.transfer('wlan','192.0.2.1')  # v1.00
            editor.progress.set_text_color.assert_called_with('negative')  # v1.00
            editor.transfer_close.enable.assert_called_once()  # v1.00
            self.assertFalse(editor.building)  # v1.00

    async def test_connected_lightmachine_usb_port_is_disconnected_before_the_upload(self):  # v1.00  # v1.01
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.controller = Mock(ARDUINO_current_portname='COM3', is_connection_open=Mock(return_value=True))  # v1.00
        editor.transfer = AsyncMock()  # v1.00
        await editor.transfer_usb('COM7')  # v1.01: anderer Anschluss: die Verbindung bleibt
        editor.controller.disconnect.assert_not_called()  # v1.01
        editor.transfer.assert_awaited_once_with('usb','COM7')  # v1.00
        editor.transfer.reset_mock()  # v1.01
        async def direct(function, *args):  # v1.01: ohne Arbeits-Thread (test_log_finished ersetzt nicegui.run durch eine Attrappe)
            return function(*args)
        with patch('_web.web_zugziel.ui.notify') as notify, patch('_web.web_zugziel.run.io_bound', direct):  # v1.01
            await editor.transfer_usb('*com3')  # v1.01: derselbe Anschluss, auch mit '*' und anderer Schreibweise
        editor.controller.disconnect.assert_called_once()  # v1.01: die Verbindung zur LichtMaschine wird vor dem Upload getrennt
        editor.transfer.assert_awaited_once_with('usb','*com3')  # v1.01
        self.assertEqual([c.kwargs.get('type') for c in notify.call_args_list], ['info'])  # v1.01: nur ein Hinweis, keine Ablehnung

    async def test_without_connection_nothing_is_disconnected(self):  # v1.01
        from _web.web_zugziel import Editor  # v1.01
        editor = object.__new__(Editor)  # v1.01
        editor.controller = Mock(ARDUINO_current_portname='COM3', is_connection_open=Mock(return_value=False))  # v1.01
        editor.transfer = AsyncMock()  # v1.01
        await editor.transfer_usb('COM3')  # v1.01
        editor.controller.disconnect.assert_not_called()  # v1.01
        editor.transfer.assert_awaited_once_with('usb','COM3')  # v1.01
        editor.controller = None  # v1.01: eingebettet ohne Steuerung
        editor.transfer.reset_mock()  # v1.01
        await editor.transfer_usb('COM3')  # v1.01
        editor.transfer.assert_awaited_once_with('usb','COM3')  # v1.01

    async def test_connected_lightmachine_wlan_target_needs_confirmation_then_is_disconnected(self):  # v1.00  # v1.01
        from _web.web_zugziel import Editor  # v1.00
        for answer in (False, True):  # v1.01
            editor = object.__new__(Editor)  # v1.00
            editor.controller = Mock(ARDUINO_current_portname='192.0.2.1', is_connection_open=Mock(return_value=True))  # v1.00
            editor.transfer = AsyncMock()  # v1.00
            confirm = AsyncMock(return_value=answer)  # v1.01: die Sicherheitsabfrage 'Anderes MobaLedLib Gerät verwenden?'
            io = AsyncMock(side_effect=lambda function, *args: function(*args) if callable(function) else function)  # v1.01
            with patch('_web.web_zugziel.run.io_bound', new=io), patch('_web.web_zugziel.ui.notify'), patch('_web.web_zugziel.ui.context'), \
                    patch.object(data, 'same_wlan_target', return_value=True), patch.object(data, 'ota_target', return_value='192.0.2.1'), \
                    patch('_web.web_zugziel.confirm_other_device', confirm):  # v1.01
                await editor.transfer_wlan('lichtmaschine.local', 'geheim')  # v1.01
            self.assertEqual(confirm.await_args.args[1:3], ('192.0.2.1', 'LICHTMASCHINE'))  # v1.01: Prüfschlüssel ist die aufgelöste Adresse
            if answer:  # v1.01
                editor.controller.disconnect.assert_called_once()  # v1.01: wie ProgGen vor dem Upload
                editor.transfer.assert_awaited_once_with('wlan', 'lichtmaschine.local', 'geheim')  # v1.01
            else:  # v1.01: Nein: nichts wird getrennt oder übertragen
                editor.controller.disconnect.assert_not_called()  # v1.01
                editor.transfer.assert_not_awaited()  # v1.01

    async def test_wlan_without_connection_to_that_device_is_not_asked(self):  # v1.01
        from _web.web_zugziel import Editor  # v1.01
        editor = object.__new__(Editor)  # v1.01
        editor.controller = Mock(ARDUINO_current_portname='COM3', is_connection_open=Mock(return_value=True))  # v1.01
        editor.transfer = AsyncMock()  # v1.01
        confirm = AsyncMock(return_value=True)  # v1.01
        io = AsyncMock(side_effect=lambda function, *args: function(*args))  # v1.01
        with patch('_web.web_zugziel.run.io_bound', new=io), patch.object(data, 'same_wlan_target', return_value=False), patch('_web.web_zugziel.confirm_other_device', confirm):  # v1.01
            await editor.transfer_wlan('zza.local', '')  # v1.01
        confirm.assert_not_awaited()  # v1.01
        editor.controller.disconnect.assert_not_called()  # v1.01
        editor.transfer.assert_awaited_once_with('wlan', 'zza.local', '')  # v1.01

    async def test_ota_progress_with_carriage_returns_and_result_in_log(self):  # v1.00
        import queue  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.messages = queue.Queue()  # v1.00
        editor.output, editor.progress, editor.progress_label = Mock(), Mock(), Mock()  # v1.00
        editor._last_progress = -1  # v1.00
        editor.messages.put('Uploading: [====] 10%\rUploading: [====] 10%\rUploading: [========] 50%\r')  # v1.00
        editor.messages.put('Uploading: [========] 100%\r')  # v1.00
        editor.messages.put('=== WLAN-Übertragung erfolgreich. ===')  # v1.00
        editor.drain()  # v1.00
        self.assertEqual(editor.progress.set_value.call_args_list, [((0.1,),),((0.5,),),((1.0,),)])  # v1.00
        self.assertEqual(editor.output.push.call_count,4)  # v1.00
        self.assertEqual(editor.output.push.call_args.args[0],'=== WLAN-Übertragung erfolgreich. ===')  # v1.00

    async def test_upload_bar_ignores_memory_usage_and_reads_spaced_percentages(self):  # v1.00
        import queue  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor=object.__new__(Editor)  # v1.00
        editor.messages=queue.Queue()  # v1.00
        editor.output,editor.progress,editor.progress_label=Mock(),Mock(),Mock()  # v1.00
        editor._last_progress=-1  # v1.00
        for line in ['RAM: [= ] 5.0%', 'Flash: [====== ] 63.8%', 'Writing at 0x10000... ( 25 %)', 'Uploading: [====] 50.5 %', 'Konfiguration: 75 % übertragen (2784 von 3695 Bytes)', '100 %']:  # v1.00
            editor.messages.put(line)  # v1.00
        editor.drain()  # v1.00
        self.assertEqual(editor.progress.set_value.call_args_list,[((.25,),),((.50,),),((.75,),),((1.0,),)])  # v1.00

    async def test_upload_progress_never_decreases_and_ignores_preparation_percentages(self):  # v1.00
        import queue  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor=object.__new__(Editor)  # v1.00
        editor.messages=queue.Queue()  # v1.00
        editor.output,editor.progress,editor.progress_label=Mock(),Mock(),Mock()  # v1.00
        editor._last_progress=-1  # v1.00
        for line in ['Preparing: 90%', 'Checking size: 89%', 'Installing package: 79%', 'Uploading: [=] 10%', 'Uploading: [==] 30%', 'Uploading: [=] 20%', 'Uploading: [==] 30%', 'Uploading: [===] 60%', 'Uploading: [====] 100%']:  # v1.00
            editor.messages.put(line)  # v1.00
            editor.drain()  # v1.00
        self.assertEqual(editor.progress.set_value.call_args_list,[((.1,),),((.3,),),((.6,),),((1.0,),)])  # v1.00

    async def test_usb_four_regions_report_overall_progress(self):  # v1.00
        import queue  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor=object.__new__(Editor)  # v1.00
        editor.messages=queue.Queue()  # v1.00
        editor.output,editor.progress,editor.progress_label=Mock(),Mock(),Mock()  # v1.00
        editor._last_progress=-1  # v1.00
        editor._usb_progress=data.UsbFlashProgress()  # v1.00
        for start,end in [('0x1000','0x5fff'),('0x8000','0x8fff'),('0xe000','0xffff'),('0x10000','0xf3fff')]:  # v1.00
            editor.messages.put(f'Flash will be erased from {start} to {end}...')  # v1.00
        for start in ['0x1000','0x8000','0xe000','0x10000']:  # v1.00
            editor.messages.put('Compressed 17536 bytes to 12202...')  # v1.00
            for percent in [10,50,100]:editor.messages.put(f'Writing at {start}... ({percent} %)')  # v1.00
        editor.drain()  # v1.00
        values=[call.args[0] for call in editor.progress.set_value.call_args_list]  # v1.00
        self.assertLess(values[0],.05)  # v1.00
        self.assertTrue(any(.4 < value < .6 for value in values))  # v1.00
        self.assertEqual(values[-1],.99)  # v1.00
        self.assertEqual(values,sorted(values))  # v1.00
        self.assertGreater(len(values),3)  # v1.00

    async def test_combined_diagnosis_reads_configuration_and_probes_all_channels(self):  # v1.00
        from unittest.mock import MagicMock  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor=object.__new__(Editor)  # v1.00
        editor.building=False  # v1.00
        editor.save=AsyncMock(return_value=True)  # v1.00
        editor.controller=None  # v1.00
        editor.project=sample_project()  # v1.00
        for name in ('upload_button','status','progress','transfer_close','drain'):  # v1.00
            setattr(editor,name,Mock())  # v1.00
        async def runner(function):return function()  # v1.00
        editor.job_runner=runner  # v1.00
        board=MagicMock()  # v1.00
        board.info.return_value={'type':'ZUGZIELANZEIGER','proto':'1','ver':'1.02','cfg':'same','wifi':'1'}  # v1.00
        board.request.return_value='mux=1 display=1'  # v1.00
        board.readback.return_value={'station_name':'Gerätebahnhof'}  # v1.00
        connection=MagicMock();connection.__enter__.return_value=board  # v1.00
        with patch('_web.web_zugziel_tools.device.connect',return_value=connection), patch('_web.web_zugziel_tools.device.configuration_id',return_value='same'), patch('_web.web_zugziel_tools.ui',MagicMock()) as screen:  # v1.00
            await editor.device_operation('diagnose','COM_TEST',False,'',0)  # v1.00
        self.assertEqual(board.request.call_count,32)  # v1.00
        board.readback.assert_called_once()  # v1.00
        labels=[call.args[0] for call in screen.label.call_args_list]  # v1.00
        self.assertIn('Gerätestand und Hardwarediagnose',labels)  # v1.00
        self.assertIn('Konfiguration stimmt überein.',labels)  # v1.00
        self.assertTrue(any('Gerätebahnhof' in label for label in labels))  # v1.00
        self.assertEqual(len(screen.table.call_args.kwargs['rows']),32)  # v1.00
        self.assertFalse(editor.building)  # v1.00

    async def test_embedded_job_uses_studio_worker_and_selected_pio(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.controller = object()  # v1.00
        editor.pio_provider = Mock(return_value='studio-pio')  # v1.00
        received = {}  # v1.00
        def operation(value, *, pio=None):  # v1.00
            received.update(value=value,pio=pio)  # v1.00
            return 7  # v1.00
        async def runner(work):  # v1.00
            return work()  # v1.00
        editor.job_runner = AsyncMock(side_effect=runner)  # v1.00
        self.assertEqual(await editor.execute_job(operation,'test'),7)  # v1.00
        self.assertEqual(received, {'value':'test','pio':'studio-pio'})  # v1.00
        editor.job_runner.assert_awaited_once()  # v1.00

    async def test_collect_keeps_config_binding_and_does_not_query_hidden_grids(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = sample_project()  # v1.00
        config = editor.project['config']  # v1.00
        editor.tabs = Mock(value='settings')  # v1.00
        editor.texts_tab, editor.rails_tab = Mock(), Mock()  # v1.00
        editor.texts_tab.props, editor.rails_tab.props = {'name': 'texts'}, {'name': 'rails'}  # v1.00
        editor.grid, editor.rail_grid = Mock(), Mock()  # v1.00
        editor.rail_rows = [{'gleis': '1', 'seite': 'L', 'pins': '0'}]  # v1.00
        await editor.collect()  # v1.00
        self.assertIs(editor.project['config'], config)  # v1.00
        config['hostname'] = 'Nach dem ersten Speichern'  # v1.00
        self.assertEqual((await editor.collect())['config']['hostname'], 'Nach dem ersten Speichern')  # v1.00
        editor.grid.run_grid_method.assert_not_called()  # v1.00
        editor.rail_grid.run_grid_method.assert_not_called()  # v1.00

    async def test_add_rail_preserves_active_tab_and_existing_rows(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = sample_project()  # v1.00
        editor.save = AsyncMock(return_value=True)  # v1.00
        editor.tabs = Mock(value='rails')  # v1.00
        editor.rail_grid = Mock(options={})  # v1.00
        editor.rail_rows = [{'gleis':'1','seite':'R','pins':'0','_row':0}]  # v1.00
        await editor.add_rail()  # v1.00
        self.assertEqual(editor.tabs.value, 'rails')  # v1.00
        self.assertEqual(editor.rail_rows[0]['seite'], 'R')  # v1.00
        self.assertEqual(editor.rail_rows[1], {'gleis':'','seite':'L','pins':'','_row':1})  # v1.00
        editor.rail_grid.update.assert_called_once()  # v1.00

    async def test_pending_cell_edits_are_read_in_source_order(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = sample_project()  # v1.00
        editor.tabs = Mock(value='texts')  # v1.00
        editor.texts_tab, editor.rails_tab = Mock(), Mock()  # v1.00
        editor.texts_tab.props, editor.rails_tab.props = {'name': 'texts'}, {'name': 'rails'}  # v1.00
        editor.grid = Mock(run_grid_method=AsyncMock(), get_client_data=AsyncMock(return_value=[{'_row': 0, 'c3': '10:00', 'c5': 'Neu'}]))  # v1.00
        editor.rail_grid = Mock()  # v1.00
        editor.rail_rows = [{'gleis': '1', 'seite': 'L', 'pins': '0, 4'}]  # v1.00
        result = await editor.collect()  # v1.00
        self.assertEqual(result['table'][0][5], 'Neu')  # v1.00
        self.assertEqual(result['rails'][0]['pins'], [0, 4])  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00


class GrowingTableTests(unittest.TestCase):  # v1.00
    def test_empty_slots_hide_addresses_without_renumbering(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = sample_project()  # v1.00
        editor.project['table'] = [['']*10, ['','','','12:00','RE','','','','','']]  # v1.00
        self.assertEqual([(r['c0'], r['c1']) for r in editor.rows()], [('', ''), ('304', '■')])  # v1.00

    def test_last_row_extends_both_tables_once(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        from types import SimpleNamespace  # v1.00
        from unittest.mock import Mock  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.station_id = 'test'  # v1.00
        editor.project = sample_project()  # v1.00
        editor.ensure_spare_rows()  # v1.00
        self.assertEqual(len(editor.project['table']), 6)  # v1.00
        editor.rail_rows = [{'gleis':'1','seite':'L','pins':'0','_row':0}]  # v1.00
        editor.grid = Mock(options={})  # v1.00
        editor.rail_grid = Mock(options={})  # v1.00
        event = SimpleNamespace(args={'data':{'_row':5}})  # v1.00
        editor.extend_rows(event, 'test')  # v1.00
        editor.extend_rows(event, 'test')  # v1.00
        self.assertEqual(len(editor.project['table']), 11)  # v1.00
        editor.grid.run_grid_method.assert_called_once()  # v1.00
        editor.extend_rows(SimpleNamespace(args={'data':{'_row':0}}), 'test', rails=True)  # v1.00
        self.assertEqual(len(editor.rail_rows), 6)  # v1.00
        editor.extend_rows(SimpleNamespace(args={'data':{'_row':5}}), 'old', rails=True)  # v1.00
        self.assertEqual(len(editor.rail_rows), 6)  # v1.00


class SpareRowExportTests(unittest.TestCase):  # v1.00
    def test_trailing_reserve_is_not_transferred(self):  # v1.00
        project = sample_project()  # v1.00
        original = data.header(project)  # v1.00
        project['table'].extend([['']*10 for _ in range(5)])  # v1.00
        self.assertEqual(data.header(project), original)  # v1.00
        self.assertEqual(len(project['table']), 6)  # v1.00


class RowUpdateTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def test_edit_updates_only_one_row(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        from types import SimpleNamespace  # v1.00
        from unittest.mock import Mock  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.station_id = 'station'  # v1.00
        editor.project = sample_project()  # v1.00
        editor.grid = Mock(options={})  # v1.00
        row = editor.rows()[0]  # v1.00
        row['c3'] = '1234'  # v1.00
        editor.changed(SimpleNamespace(args={'data': row}), 'station')  # v1.00
        editor.grid.update.assert_not_called()  # v1.00
        editor.grid.run_grid_method.assert_called_once()  # v1.00
        self.assertEqual(editor.grid.run_grid_method.call_args.args[0], 'applyTransaction')  # v1.00
        self.assertEqual(editor.project['table'][0][3], '12:34')  # v1.00

    async def test_context_delete_keeps_later_dcc_slots(self):  # v1.00
        import asyncio  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        from unittest.mock import Mock, AsyncMock  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.station_id = 'station'  # v1.00
        editor.building = False  # v1.00
        editor.station_lock = asyncio.Lock()  # v1.00
        editor.project = sample_project()  # v1.00
        editor.project['table'].append(['','','','13:00','RE','','','','',''])  # v1.00
        later = list(editor.project['table'][1])  # v1.00
        editor.grid = Mock(options={})  # v1.00
        editor.grid.get_selected_rows = AsyncMock(return_value=[{'_row':0}])  # v1.00
        editor.save_station = AsyncMock(return_value=True)  # v1.00
        editor.stations = Mock()  # v1.00
        await editor.delete_context_row('station')  # v1.00
        self.assertFalse(any(editor.project['table'][0][2:]))  # v1.00
        self.assertEqual(editor.project['table'][1], later)  # v1.00
        editor.grid.update.assert_not_called()  # v1.00
        editor.stations.save.assert_called_once()  # v1.00


class DccTrackAddressTests(unittest.TestCase):  # v1.00
    def test_requested_track_pairs_and_generated_firmware_address(self):  # v1.00
        for count, extra in [(1,4),(2,4),(3,6),(4,6),(5,8),(6,8),(7,10),(8,10)]:  # v1.00
            with self.subTest(count=count):  # v1.00
                project = sample_project()  # v1.00
                project['config']['first_dcc_addr'] = 100  # v1.00
                project['rails'] = [{'gleis':str(i+1),'seite':'L','pins':[i]} for i in range(count)]  # v1.00
                self.assertEqual(data.message_start(project), 100+extra)  # v1.00
                self.assertIn(f'#define ZZA_FIRST_TEXT_DCC_ADDR {100+extra}', data.header(project))  # v1.00


class AddressShiftTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def editor(self, occupied=True):  # v1.00
        import asyncio  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.station_id = 'station'  # v1.00
        editor.station_lock = asyncio.Lock()  # v1.00
        editor.project = sample_project()  # v1.00
        editor.project['rails'] = [{'gleis':str(i+1),'seite':'L','pins':[i]} for i in range(2)]  # v1.00
        if not occupied:editor.project['table'] = [['']*10]  # v1.00
        editor._address_basis = copy.deepcopy(editor.project)  # v1.00
        editor.rail_rows = [{'gleis':str(i+1),'seite':'L','pins':str(i),'_row':i} for i in range(2)]  # v1.00
        editor.rail_rows.append({'gleis':'3','seite':'L','pins':'','_row':2})  # v1.00
        editor.grid = Mock()  # v1.00
        editor.rail_grid = Mock()  # v1.00
        editor.confirm_address_shift = AsyncMock(return_value=True)  # v1.00
        return editor  # v1.00

    async def add_third_track(self, editor, station='station'):  # v1.00
        from types import SimpleNamespace  # v1.00
        event = SimpleNamespace(args={'data':{'gleis':'3','seite':'L','pins':'2','_row':2}})  # v1.00
        await editor.changed_rail(event, station)  # v1.00

    async def test_track_edit_recalculates_immediately_after_confirmation(self):  # v1.00
        editor = self.editor()  # v1.00
        await self.add_third_track(editor)  # v1.00
        editor.confirm_address_shift.assert_awaited_once_with(304,306)  # v1.00
        self.assertEqual(editor.rows()[0]['c0'], '306')  # v1.00
        editor.grid.update.assert_not_called()  # v1.00
        await editor.refresh_addresses()  # v1.00
        self.assertEqual(editor.confirm_address_shift.await_count, 1)  # v1.00

    async def test_cancel_restores_tracks_and_addresses_without_saving(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.stations = Mock()  # v1.00
        editor.confirm_address_shift.return_value = False  # v1.00
        before = copy.deepcopy(editor.project)  # v1.00
        await self.add_third_track(editor)  # v1.00
        self.assertEqual(editor.project, before)  # v1.00
        self.assertEqual(editor.rail_rows[2]['pins'], '')  # v1.00
        self.assertEqual(editor.rows()[0]['c0'], '304')  # v1.00
        editor.stations.save.assert_not_called()  # v1.00

    async def test_empty_station_needs_no_shift_warning(self):  # v1.00
        editor = self.editor(occupied=False)  # v1.00
        await self.add_third_track(editor)  # v1.00
        editor.confirm_address_shift.assert_not_awaited()  # v1.00
        self.assertEqual(data.message_start(editor.project),306)  # v1.00

    async def test_same_address_pair_needs_no_warning(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.project['rails'] = editor.project['rails'][:1]  # v1.00
        editor._address_basis = copy.deepcopy(editor.project)  # v1.00
        editor.rail_rows = editor.rail_rows[:2]  # v1.00
        await editor.refresh_addresses()  # v1.00
        editor.confirm_address_shift.assert_not_awaited()  # v1.00
        self.assertEqual(data.message_start(editor.project),304)  # v1.00

    async def test_stale_station_event_does_not_change_addresses(self):  # v1.00
        editor = self.editor()  # v1.00
        before = copy.deepcopy(editor.project)  # v1.00
        await self.add_third_track(editor, 'other')  # v1.00
        self.assertEqual(editor.project, before)  # v1.00
        editor.confirm_address_shift.assert_not_awaited()  # v1.00

    async def test_collect_cannot_bypass_cancelled_shift(self):  # v1.00
        from _web.web_zugziel import AddressChangeCancelled  # v1.00
        editor = self.editor()  # v1.00
        editor.rail_rows[2]['pins'] = '2'  # v1.00
        editor.tabs, editor.texts_tab, editor.rails_tab = Mock(), Mock(), Mock()  # v1.00
        editor.tabs.value = 'settings'  # v1.00
        editor.texts_tab.props, editor.rails_tab.props = {'name':'texts'}, {'name':'rails'}  # v1.00
        editor.confirm_address_shift.return_value = False  # v1.00
        with self.assertRaises(AddressChangeCancelled):await editor.collect()  # v1.00
        self.assertEqual(data.message_start(editor.project),304)  # v1.00

    async def test_start_address_change_is_restored_on_cancel(self):  # v1.00
        editor = self.editor()  # v1.00
        editor.project['config']['first_dcc_addr'] = 400  # v1.00
        editor.confirm_address_shift.return_value = False  # v1.00
        await editor.refresh_addresses()  # v1.00
        editor.confirm_address_shift.assert_awaited_once_with(304,404)  # v1.00
        self.assertEqual(data.message_start(editor.project),304)  # v1.00


class NoDccReserveTests(unittest.TestCase):  # v1.00
    def test_old_files_and_test_reserve_files_have_same_addresses(self):  # v1.00
        for count, first in [(1,304),(2,304),(3,306),(4,306),(5,308),(6,308),(7,310),(8,310)]:  # v1.00
            with self.subTest(count=count):  # v1.00
                project = sample_project()  # v1.00
                project['rails'] = [{'gleis':str(i+1),'seite':'L','pins':[i]} for i in range(count)]  # v1.00
                original_header = data.header(project)  # v1.00
                project['config']['dcc_text_offset'] = 99  # v1.00
                self.assertEqual(data.message_start(project), first)  # v1.00
                self.assertEqual(data.header(project), original_header)  # v1.00
                loaded = data.load_project(data.dump_project(project))  # v1.00
                self.assertNotIn('dcc_text_offset', loaded['config'])  # v1.00
                self.assertEqual(data.message_start(loaded), first)  # v1.00

    def test_unused_reserve_value_does_not_prevent_import(self):  # v1.00
        project = sample_project()  # v1.00
        project['config']['dcc_text_offset'] = 'obsolete'  # v1.00
        self.assertEqual(data.message_start(data.load_project(data.dump_project(project))),304)  # v1.00


class EmptyStationTests(unittest.TestCase):  # v1.00
    def test_new_project_has_only_empty_input_slots(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        project = data.new_project()  # v1.00
        self.assertEqual(len(project['table']),5)  # v1.00
        self.assertTrue(all(not any(row) for row in project['table']))  # v1.00
        self.assertTrue(all(not r['gleis'] and not r['pins'] for r in project['rails']))  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = project  # v1.00
        self.assertTrue(all(not r['c0'] and not r['c1'] for r in editor.rows()))  # v1.00
        project['table'][0][5] = 'Eigenes Ziel'  # v1.00
        self.assertEqual(editor.rows()[0]['c0'],'')  # v1.00
        project['rails'][0] = {'gleis':'1','seite':'L','pins':[0]}  # v1.00
        self.assertEqual(editor.rows()[0]['c0'],'304')  # v1.00

    def test_new_projects_do_not_share_mutable_rows(self):  # v1.00
        first, second = data.new_project(), data.new_project()  # v1.00
        first['table'][0][5] = 'Eigenes Ziel'  # v1.00
        first['rails'][0]['pins'].append(1)  # v1.00
        self.assertEqual(first['table'][1][5],'')  # v1.00
        self.assertFalse(first['rails'][1]['pins'])  # v1.00
        self.assertEqual(second['table'][0][5],'')  # v1.00
        self.assertFalse(second['rails'][0]['pins'])  # v1.00


class ChannelSelectionTests(unittest.TestCase):  # v1.00
    def setUp(self):  # v1.00
        self.rows = [{'gleis':'5','seite':'L','pins':'0, 4'}, {'gleis':'2','seite':'R','pins':'1, 5, 16, 17'}]  # v1.00

    def test_own_channels_stay_available_and_other_channels_are_blocked(self):  # v1.00
        owners = data.channel_owners(self.rows,0)  # v1.00
        self.assertEqual(set(owners),{1,5,16,17})  # v1.00
        self.assertEqual(owners[16],[{'gleis':'2','seite':'R'}])  # v1.00
        chosen = data.assign_channels(self.rows,0,[0,4,8,31])  # v1.00
        self.assertEqual(chosen[0]['pins'],[0,4,8,31])  # v1.00
        self.assertEqual(self.rows[0]['pins'],'0, 4')  # v1.00

    def test_duplicate_and_out_of_range_channels_are_rejected(self):  # v1.00
        for pins in ([1],[5,8],[-1],[32],['abc']):  # v1.00
            with self.subTest(pins=pins), self.assertRaises(ValueError):  # v1.00
                data.assign_channels(self.rows,0,pins)  # v1.00
        self.assertEqual(self.rows[0]['pins'],'0, 4')  # v1.00

    def test_selection_can_be_cleared_and_only_this_row_changes(self):  # v1.00
        chosen = data.assign_channels(self.rows,0,[])  # v1.00
        self.assertEqual(chosen[0]['pins'],[])  # v1.00
        self.assertEqual(chosen[1],self.rows[1])  # v1.00

    def test_same_channel_can_be_used_by_another_station(self):  # v1.00
        other_station = [{'gleis':'1','seite':'L','pins':[]}]  # v1.00
        self.assertEqual(data.assign_channels(other_station,0,[1,31])[0]['pins'],[1,31])  # v1.00


class RowClipboardTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def editor(self):  # v1.00
        import asyncio  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.station_id='station'  # v1.00
        editor.building=False  # v1.00
        editor.station_lock=asyncio.Lock()  # v1.00
        editor.project=sample_project()  # v1.00
        editor.project['table'].extend([['old-address','old-color']+['']*8 for _ in range(3)])  # v1.00
        editor.grid=Mock()  # v1.00
        editor.grid.options={}  # v1.00
        editor.grid.run_grid_method=AsyncMock()  # v1.00
        editor.grid.get_selected_rows=AsyncMock(return_value=[{'_row':0}])  # v1.00
        editor.paste_row_item=Mock()  # v1.00
        editor.save_station=AsyncMock(return_value=True)  # v1.00
        editor.stations=Mock()  # v1.00
        return editor  # v1.00

    async def test_copy_and_paste_keep_target_dcc_slot_and_other_rows(self):  # v1.00
        editor=self.editor()  # v1.00
        before=copy.deepcopy(editor.project['table'])  # v1.00
        await editor.copy_context_row('station')  # v1.00
        editor.project['table'][0][5]='Changed after copy'  # v1.00
        editor.grid.get_selected_rows.return_value=[{'_row':2}]  # v1.00
        await editor.paste_context_row('station')  # v1.00
        self.assertEqual(editor.project['table'][2][:2],['305','Rot'])  # v1.00
        self.assertEqual(editor.project['table'][2][2:],before[0][2:])  # v1.00
        self.assertEqual(editor.project['table'][1],before[1])  # v1.00
        self.assertEqual(editor.project['table'][3],before[3])  # v1.00
        self.assertEqual(editor.rows()[2]['c0'],'305')  # v1.00
        editor.grid.update.assert_not_called()  # v1.00

    async def test_empty_clipboard_and_stale_station_do_nothing(self):  # v1.00
        editor=self.editor()  # v1.00
        before=copy.deepcopy(editor.project)  # v1.00
        await editor.paste_context_row('station')  # v1.00
        await editor.copy_context_row('old-station')  # v1.00
        self.assertEqual(editor.project,before)  # v1.00
        editor.stations.save.assert_not_called()  # v1.00

    def test_invalid_paste_is_atomic(self):  # v1.00
        project=sample_project()  # v1.00
        before=copy.deepcopy(project)  # v1.00
        for index, values in [(-1,['']*8),(0,['']*7),(0,[1]*8)]:  # v1.00
            with self.assertRaises(ValueError):data.paste_row(project,index,values)  # v1.00
            self.assertEqual(project,before)  # v1.00


class ScopedEditorShortcutTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_proggen_macro_event_does_not_run_on_zza_tab(self):  # v1.00
        import ast  # v1.00
        from types import SimpleNamespace  # v1.00
        source=Path(__file__).with_name('webmobaledlib.py').read_text(encoding='utf-8')  # v1.00
        tree=ast.parse(source)  # v1.00
        handler=next(n for n in ast.walk(tree) if isinstance(n,ast.AsyncFunctionDef) and n.name=='on_dblmacro')  # v1.00
        env={'tabs':SimpleNamespace(value='zugziel')}  # v1.00
        exec(compile(ast.Module(body=[handler],type_ignores=[]),'<dblmacro>', 'exec'),env)  # v1.00
        await env['on_dblmacro'](SimpleNamespace(args={'r':3,'col':'c4'}))  # v1.00

    def test_only_dcc_and_switch_columns_are_read_only(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.project = data.new_project()  # v1.00
        self.assertEqual([col['editable'] for col in editor.text_columns()], [False,False]+[True]*8)  # v1.00
