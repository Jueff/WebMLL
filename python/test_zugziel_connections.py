# Datei-Version: 1.00 (2026-12-19)
# Name: test_zugziel_connections.py | Version: 1.00 | Author: moosbewohner
# Path: test_zugziel_connections.py | Last Update: 2026-12-19
# Licence: LGPL V2.1
# History: 1.00 2026-12-19 Gemeinsame Bahnhof-Verbindungsangaben ohne Export von Zugangsdaten prüfen.
import copy  # v1.00
import json  # v1.00
import unittest  # v1.00
from headless import headless_zugziel as data  # v1.00
from headless import headless_zugziel_device as device  # v1.00

class ConnectionDefaultsTests(unittest.TestCase):  # v1.00
    def test_hostname_fallback_does_not_duplicate_local_or_modify_ip(self):  # v1.00
        for host,expected in [('Test','Test.local'),('Test.local','Test.local'),('192.0.2.1','192.0.2.1'),('test.example','test.example')]:  # v1.00
            project=data.new_project();project['config']['hostname']=host  # v1.00
            before=copy.deepcopy(project)  # v1.00
            self.assertEqual(data.connection_defaults(project)['host'],expected)  # v1.00
            self.assertEqual(project,before)  # v1.00

    def test_remembered_values_are_reused_after_reload_only_for_that_station(self):  # v1.00
        project=data.new_project();other=data.new_project();before=copy.deepcopy(other)  # v1.00
        data.remember_connection(project,'usb','COM7')  # v1.00
        self.assertEqual(data.connection_defaults(project,{'COM7':'USB'})['port'],'COM7')  # v1.00
        data.remember_connection(project,'wlan','192.0.2.8','current-test-key')  # v1.00
        loaded=data.load_project(data.dump_project(project))  # v1.00
        defaults=data.connection_defaults(loaded,{'COM7':'USB','COM8':'USB'})  # v1.00
        self.assertEqual(defaults,{'port':'COM7','host':'192.0.2.8','mode':'wlan','password':'current-test-key'})  # v1.00
        self.assertEqual(other,before)  # v1.00

    def test_current_password_is_separate_from_next_firmware_password(self):  # v1.00
        project=data.new_project();project['config']['ota_password']='next-test-key'  # v1.00
        self.assertEqual(data.connection_defaults(project)['password'],'next-test-key')  # v1.00
        data.remember_connection(project,'wlan','station.local','current-test-key')  # v1.00
        self.assertEqual(data.connection_defaults(project)['password'],'current-test-key')  # v1.00
        self.assertEqual(project['config']['ota_password'],'next-test-key')  # v1.00
        data.remember_connection(project,'wlan','station.local','')  # v1.00
        self.assertEqual(data.connection_defaults(project)['password'],'')  # v1.00

    def test_connection_preferences_do_not_change_board_configuration_and_are_not_exported(self):  # v1.00
        project=data.new_project();project['rails']=[{'gleis':'1','seite':'L','pins':[0]}]  # v1.00
        before=device.configuration_id(project)  # v1.00
        data.remember_connection(project,'wlan','192.0.2.8','current-test-key')  # v1.00
        self.assertEqual(device.configuration_id(project),before)  # v1.00
        exported=data.export_project(project)  # v1.00
        for key in ('ota_host','current_ota_password','last_transport'):  # v1.00
            self.assertNotIn(key,json.loads(exported)['config'])  # v1.00
        self.assertNotIn(b'current-test-key',exported)  # v1.00

    def test_empty_target_does_not_modify_preferences(self):  # v1.00
        project=data.new_project();before=copy.deepcopy(project)  # v1.00
        with self.assertRaises(ValueError):data.remember_connection(project,'wlan','  ','test')  # v1.00
        self.assertEqual(project,before)  # v1.00
        self.assertIsNone(data.connection_defaults(project,{'COM7':'A','COM8':'B'})['port'])  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
