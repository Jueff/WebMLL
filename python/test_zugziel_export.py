# Datei-Version: 1.00 (2026-12-19)
# Name: test_zugziel_export.py | Version: 1.00 | Author: moosbewohner
# Path: test_zugziel_export.py | Last Update: 2026-12-19
# Licence: LGPL V2.1
# History: 1.00 2026-12-19 Bahnhof-Export ohne WLAN und OTA, lokale Daten unverändert.
import copy  # v1.00
import json  # v1.00
import unittest  # v1.00
from unittest.mock import AsyncMock, Mock, patch  # v1.00
from headless import headless_zugziel as data  # v1.00

class ExportTests(unittest.TestCase):  # v1.00
    def test_export_omits_network_fields_but_keeps_station_and_usb(self):  # v1.00
        project=data.new_project()  # v1.00
        keys=('ssid','password','hostname','ota_host','ota_password')  # v1.00
        for key in keys:project['config'][key]='private-'+key  # v1.00
        project['config']['usb_port']='COM9'  # v1.00
        project['station_name']='Testbahnhof'  # v1.00
        project['table'][0][5]='Berlin'  # v1.00
        before=copy.deepcopy(project)  # v1.00
        content=data.export_project(project)  # v1.00
        exported=json.loads(content)  # v1.00
        self.assertTrue(all(key not in exported['config'] for key in keys))  # v1.00
        self.assertFalse(any(('private-'+key).encode() in content for key in keys))  # v1.00
        self.assertEqual(exported['table'],project['table'])  # v1.00
        self.assertEqual(exported['rails'],project['rails'])  # v1.00
        self.assertEqual(exported['config']['usb_port'],'COM9')  # v1.00
        self.assertEqual(project,before)  # v1.00
        loaded=data.load_project(content)  # v1.00
        self.assertEqual(loaded['config']['ssid'],'')  # v1.00
        self.assertEqual(loaded['config']['password'],'')  # v1.00
        self.assertEqual(loaded['config']['ota_password'],'')  # v1.00
        self.assertNotIn('ota_host',loaded['config'])  # v1.00
        self.assertEqual(json.loads(data.dump_project(project))['config']['password'],'private-password')  # v1.00

class ExportEditorTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_download_uses_sanitized_export(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor=object.__new__(Editor)  # v1.00
        editor.station_id='station'  # v1.00
        editor.save=AsyncMock(return_value=True)  # v1.00
        editor.stations=Mock()  # v1.00
        project=data.new_project();project['config']['password']='local-secret'  # v1.00
        editor.stations.load.return_value=project  # v1.00
        editor.stations.export_name.return_value='Test.json'  # v1.00
        with patch('_web.web_zugziel.ui.download') as download:  # v1.00
            await editor.export_json()  # v1.00
        content,name=download.call_args.args  # v1.00
        self.assertEqual(name,'Test.json')  # v1.00
        self.assertNotIn('password',json.loads(content)['config'])  # v1.00
        self.assertEqual(project['config']['password'],'local-secret')  # v1.00

    async def test_failed_save_does_not_download(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        editor=object.__new__(Editor);editor.save=AsyncMock(return_value=False)  # v1.00
        with patch('_web.web_zugziel.ui.download') as download:  # v1.00
            await editor.export_json()  # v1.00
        download.assert_not_called()  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
