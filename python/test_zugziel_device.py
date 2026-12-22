# Datei-Version: 1.00 (2026-12-20)
# Name: test_zugziel_device.py | Version: 1.00 | Author: moosbewohner
# Path: test_zugziel_device.py | Last Update: 2026-12-20
# Licence: LGPL V2.1
# History: 1.00 2026-12-18 Binärformat, DCC-Stabilität und Fehler im Geräteprotokoll.
import copy  # v1.00
import hashlib  # v1.00
import tempfile  # v1.00
import re  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import patch  # v1.00
from headless import headless_zugziel as data  # v1.00
from headless import headless_zugziel_device as device  # v1.00


def project():  # v1.00
    result = data.new_project()  # v1.00
    result['rails'] = [{'gleis': '1', 'seite': 'L', 'pins': [0, 3]}]  # v1.00
    result['table'][0][2:] = ['ICE', '12:00', 'ICE123', 'Berlin', '', '', 'AB', 'Hallo']  # v1.00
    result['station_name'] = 'Testbahnhof'  # v1.00
    return result  # v1.00


class BoardSerial:  # v1.00
    """Fault-injectable protocol peer; does not emulate ESP32 execution."""  # v1.00
    def __init__(self, value):  # v1.00
        self.value = value  # v1.00
        self.pending = b''  # v1.00
        self.saved = device.build_package(value)  # v1.00
        self.uploaded = bytearray()  # v1.00
        self.fail_offset = None  # v1.00
        self.fail_commit = False  # v1.00
        self.aborted = False  # v1.00
        self.fragment = 9  # v1.00
        self.signature = data.firmware_signature(value)  # v1.00
        self.kind = 'ZUGZIELANZEIGER'  # v1.00

    def write(self, raw):  # v1.00
        words = raw.decode().strip().split()  # v1.00
        cmd = words[0]  # v1.00
        if cmd == '~ZZASTATUS':  # v1.00
            reply = f'type={self.kind} proto=1 sig={self.signature} cfg={hashlib.sha256(self.saved).hexdigest()}'  # v1.00
        elif cmd == '~ZZABEGIN':  # v1.00
            self.uploaded.clear()  # v1.00
            self.digest = words[2]  # v1.00
            reply = 'READY'  # v1.00
        elif cmd == '~ZZADATA':  # v1.00
            if self.fail_offset is not None and len(self.uploaded) >= self.fail_offset:  # v1.00
                self.pending += b'~ZZAERR STORAGE\n'  # v1.00
                return  # v1.00
            self.uploaded.extend(bytes.fromhex(words[2]))  # v1.00
            reply = f'ACK {len(self.uploaded)}'  # v1.00
        elif cmd == '~ZZACOMMIT':  # v1.00
            if self.fail_commit:  # v1.00
                self.pending += b'~ZZAERR VALIDATION\n'  # v1.00
                return  # v1.00
            self.saved = bytes(self.uploaded)  # v1.00
            reply = 'SAVED '+self.digest  # v1.00
        elif cmd == '~ZZAABORT':  # v1.00
            self.aborted = True  # v1.00
            reply = 'ABORTED'  # v1.00
        elif cmd == '~ZZAREAD':  # v1.00
            offset = int(words[1])  # v1.00
            reply = f'DATA {len(self.saved)} {offset} '+self.saved[offset:offset+96].hex()  # v1.00
        else:  # v1.00
            reply = 'UNKNOWN'  # v1.00
        self.pending += b'Boot log ignored\n~ZZA '+reply.encode()+b'\n'  # v1.00

    def read(self, n):  # v1.00
        value, self.pending = self.pending[:min(n, self.fragment)], self.pending[min(n, self.fragment):]  # v1.00
        return value  # v1.00


class PackageTests(unittest.TestCase):  # v1.00
    def test_full_firmware_contains_readable_configuration_package(self):  # v1.00
        src = project()  # v1.00
        header = data.header(src)  # v1.00
        match = re.search(r'ZZA_CompiledPackage\[\] PROGMEM = \{\n([0-9,]+)\n\};', header)  # v1.00
        self.assertIsNotNone(match)  # v1.00
        packed = bytes(int(v) for v in match.group(1).split(','))  # v1.00
        self.assertEqual(packed, device.build_package(src))  # v1.00
        self.assertEqual(device.unpack_package(packed)['table'][0][5], 'Berlin')  # v1.00

    def test_roundtrip(self):  # v1.00
        src = project()  # v1.00
        packed = device.build_package(src)  # v1.00
        result = device.unpack_package(packed)  # v1.00
        self.assertEqual(result['table'][0][2:], src['table'][0][2:])  # v1.00
        self.assertEqual(device.build_package(result), packed)  # v1.00
        self.assertEqual(src['table'][-1], ['']*10)  # v1.00

    def test_reserved_characters_and_lengths(self):  # v1.00
        for field in range(3, 10):  # v1.00
            for value in ['A|B', 'A#B', 'A§B', 'A\nB']:  # v1.00
                with self.subTest(field=field, value=value):  # v1.00
                    src = project()  # v1.00
                    src['table'][0][field] = value  # v1.00
                    with self.assertRaises(ValueError):  # v1.00
                        device.build_package(src)  # v1.00
        src = project()  # v1.00
        src['table'][0][9] = 'x'*100  # v1.00
        self.assertTrue(device.build_package(src))  # v1.00
        src['table'][0][9] += 'x'  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            device.build_package(src)  # v1.00

    def test_damage_and_truncation(self):  # v1.00
        packed = device.build_package(project())  # v1.00
        for offset in [0, 5, device.HEADER.size, len(packed)//2, len(packed)-1]:  # v1.00
            with self.subTest(offset=offset):  # v1.00
                damaged = bytearray(packed)  # v1.00
                damaged[offset] ^= 1  # v1.00
                with self.assertRaises(ValueError):  # v1.00
                    device.unpack_package(bytes(damaged))  # v1.00
        for length in [0, 51, 84, len(packed)-1]:  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                device.unpack_package(packed[:length])  # v1.00

    def test_semantically_invalid_checksum_valid_data(self):  # v1.00
        packed = bytearray(device.build_package(project()))  # v1.00
        packed[6:8] = b'\x21\x00'  # v1.00
        packed[-32:] = hashlib.sha256(packed[:-32]).digest()  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            device.unpack_package(bytes(packed))  # v1.00

    def test_address_overview_uses_display_labels_without_changing_slots(self):  # v1.00
        src=project()  # v1.00
        src['config']['first_dcc_addr']='300'  # v1.00
        src['rails']=[{'gleis':str(i+1),'seite':'L','pins':[i]} for i in range(4)]  # v1.00
        digest=device.configuration_id(src)  # v1.00
        plan=device.address_overview(src)  # v1.00
        actions={row['address']:(row['red'],row['green']) for row in plan}  # v1.00
        self.assertEqual(actions[300],('Vorheriger Text auf aktuellem Display','Nächster Text auf aktuellem Display'))  # v1.00
        self.assertEqual(actions[301],('Vorheriges Display','Nächstes Display'))  # v1.00
        self.assertEqual(actions[302],('Nächster Text: Display 1','Nächster Text: Display 2'))  # v1.00
        self.assertEqual(actions[303],('Nächster Text: Display 3','Nächster Text: Display 4'))  # v1.00
        self.assertEqual(actions[304],('Display 1','Display 2'))  # v1.00
        self.assertEqual(actions[305],('Display 3','Display 4'))  # v1.00
        self.assertEqual(device.configuration_id(src),digest)  # v1.00

    def test_holes_are_kept(self):  # v1.00
        src = project()  # v1.00
        src['table'][3][2:] = ['B', '', '', 'Bonn', '', '', '', '']  # v1.00
        result = device.unpack_package(device.build_package(src))  # v1.00
        self.assertEqual(len(result['table']), 4)  # v1.00
        self.assertFalse(any(result['table'][2]))  # v1.00
        plan = device.address_overview(src)  # v1.00
        start = data.message_start(src)  # v1.00
        self.assertEqual(next(r for r in plan if r['address'] == start+1)['green'], 'B')  # v1.00

    def test_cosmetic_padding_ports_and_derived_addresses_do_not_change_id(self):  # v1.00
        src = project()  # v1.00
        changed = copy.deepcopy(src)  # v1.00
        changed['table'] += [['']*10 for _ in range(5)]  # v1.00
        changed['table'][0][:2] = ['304', 'Rot']  # v1.00
        changed['config'].update(usb_port='COM99', ota_host='test.local')  # v1.00
        changed['rails'].append({'gleis': '', 'seite': 'L', 'pins': []})  # v1.00
        self.assertEqual(device.configuration_id(src), device.configuration_id(changed))  # v1.00

    def test_all_32_channels_and_leading_zero_track(self):  # v1.00
        src = project()  # v1.00
        src['rails'] = [{'gleis': f'{i//2:02}', 'seite': 'LR'[i % 2], 'pins': [i]} for i in range(32)]  # v1.00
        self.assertEqual(len(data.rail_entries(device.unpack_package(device.build_package(src)))), 32)  # v1.00
        src['rails'] = [{'gleis': '1', 'seite': 'L', 'pins': [0]}, {'gleis': '01', 'seite': 'L', 'pins': [1]},  # v1.00
                        {'gleis': '1', 'seite': 'R', 'pins': [2]}, {'gleis': '01', 'seite': 'R', 'pins': [3]}]  # v1.00
        self.assertEqual([r[1] for r in data.rail_entries(src)], ['01', '01', '1', '1'])  # v1.00

    def test_signature_binds_firmware_settings_but_not_rails_or_messages(self):  # v1.00
        src = project()  # v1.00
        changed = copy.deepcopy(src)  # v1.00
        changed['rails'][0]['pins'] = [31]  # v1.00
        changed['table'][0][5] = 'Bonn'  # v1.00
        changed['config']['first_dcc_addr'] = '100'  # v1.00
        self.assertEqual(data.firmware_signature(src), data.firmware_signature(changed))  # v1.00
        for key in ('ssid', 'password', 'ota_password', 'display_type', 'use_grp', 'use_i2c', 'use_dcc'):  # v1.00
            changed = copy.deepcopy(src)  # v1.00
            changed['config'][key] = not src['config'][key] if isinstance(src['config'][key], bool) else 'changed'  # v1.00
            self.assertNotEqual(data.firmware_signature(src), data.firmware_signature(changed))  # v1.00

    def test_gpio_selection_rejects_nonexistent_outputs(self):  # v1.00
        for pin in [24, 28, 29, 30, 31]:  # v1.00
            src = project()  # v1.00
            src['config']['use_i2c'] = False  # v1.00
            src['rails'][0]['pins'] = [pin]  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                data.rail_entries(src)  # v1.00

    def test_preview_escapes_markup(self):  # v1.00
        src = project()  # v1.00
        src['table'][0][5] = '<script>alert(1)</script>'  # v1.00
        svg = device.preview_svg(src['table'][0], '<b>1</b>')  # v1.00
        self.assertNotIn('<script>', svg)  # v1.00
        self.assertIn('&lt;script&gt;', svg)  # v1.00

    def test_address_formula_for_each_track_count(self):  # v1.00
        for count in range(1, 33):  # v1.00
            src = project()  # v1.00
            src['rails'] = [{'gleis': str(i+1), 'seite': 'L', 'pins': [i]} for i in range(count)]  # v1.00
            plan = device.address_overview(src)  # v1.00
            first = 300+2+2*((count+1)//2)  # v1.00
            self.assertEqual(next(r['address'] for r in plan if r['red'] == 'ICE'), first)  # v1.00
            self.assertEqual(len({r['address'] for r in plan}), len(plan))  # v1.00


class ProtocolTests(unittest.TestCase):  # v1.00
    def test_auth_failure_is_reported_as_user_error(self):  # v1.00
        from headless.headless_dyn_config import DynConfigError  # v1.00
        with patch('headless.headless_dyn_config.TcpLink', side_effect=DynConfigError('auth')):  # v1.00
            with self.assertRaisesRegex(ValueError, 'WLAN-Anmeldung'):  # v1.00
                with device.connect('test.local', wlan=True, password='wrong'):  # v1.00
                    self.fail('Connection must not be used')  # v1.00

    def test_readback_station_is_created_without_changing_existing_station(self):  # v1.00
        from headless.headless_zugziel_stations import Stations  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            stations = Stations(folder)  # v1.00
            first, original = stations.add('Original')  # v1.00
            sid, restored = stations.add('Gerät', project=project())  # v1.00
            self.assertEqual(stations.load(first), original)  # v1.00
            self.assertEqual(stations.load(sid)['table'][0][5], 'Berlin')  # v1.00
            self.assertEqual(stations.active, sid)  # v1.00

    def test_fragmented_upload_readback_progress(self):  # v1.00
        src = project()  # v1.00
        peer = BoardSerial(src)  # v1.00
        board = device.Device(SimpleNamespace(ser=peer))  # v1.00
        updates = []  # v1.00
        digest = board.upload(src, updates.append)  # v1.00
        self.assertEqual(digest, hashlib.sha256(peer.saved).hexdigest())  # v1.00
        self.assertEqual(updates[-1], '100%')  # v1.00
        self.assertEqual(device.build_package(board.readback()), peer.saved)  # v1.00

    def test_interruption_does_not_replace_saved_data(self):  # v1.00
        for failure in ['chunk', 'commit']:  # v1.00
            src = project()  # v1.00
            peer = BoardSerial(src)  # v1.00
            previous = peer.saved  # v1.00
            peer.fail_offset = 100 if failure == 'chunk' else None  # v1.00
            peer.fail_commit = failure == 'commit'  # v1.00
            src['table'][0][5] = 'Bonn'  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                device.Device(SimpleNamespace(ser=peer)).upload(src)  # v1.00
            self.assertEqual(peer.saved, previous)  # v1.00
            self.assertTrue(peer.aborted)  # v1.00

    def test_foreign_hardware_and_settings_mismatch_never_begin(self):  # v1.00
        for case in ['kind', 'signature']:  # v1.00
            src = project()  # v1.00
            peer = BoardSerial(src)  # v1.00
            if case == 'kind':  # v1.00
                peer.kind = 'LICHTMASCHINE'  # v1.00
            else:  # v1.00
                peer.signature = 'bad'  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                device.Device(SimpleNamespace(ser=peer)).upload(src)  # v1.00
            self.assertFalse(peer.uploaded)  # v1.00

    def test_timeout(self):  # v1.00
        peer = SimpleNamespace(write=lambda raw: None, read=lambda n: b'')  # v1.00
        with patch.object(device.time, 'monotonic', side_effect=[0, 0, 10]):  # v1.00
            with self.assertRaisesRegex(ValueError, 'Keine Antwort'):  # v1.00
                device.Device(SimpleNamespace(ser=peer)).request('ZZASTATUS')  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
