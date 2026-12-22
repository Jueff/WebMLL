# Datei-Version: 1.01 (2026-12-21)
# Name: test_zugziel_platform.py | Version: 1.01 | Author: moosbewohner, Jürgen Winkler
# Path: test_zugziel_platform.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.01 2026-12-21 Die Regeln detectionRules stehen bei den Plattformen, Uno ist eine eigene Plattform (Lichtmaschinen_prop.json 1.18). Zeilen mit '# v1.01'
# History: 1.00 2026-12-20 ZZA-Katalog, Gerätekennung und gemeinsame Bildquelle prüfen.
import json  # v1.00
from pathlib import Path  # v1.00
import re  # v1.00
import unittest  # v1.00
from unittest.mock import MagicMock, patch  # v1.00
from _web import web_startpage as platforms  # v1.00
from _web.web_zugziel_tools import DeviceTools  # v1.00
from proggen.M07_COM_Port_New import _Kv  # v1.00

ROOT = Path(__file__).parent  # v1.00


class PlatformTests(unittest.TestCase):  # v1.00
    def test_device_reply_matches_registered_platform_and_valid_image(self):  # v1.00
        source = (ROOT / 'zugzielanzeiger/firmware/src/ZZA_Identity.h').read_text(encoding='utf-8')  # v1.00
        payload = re.search(r'port.println\("( type=[^"]+)"\)', source).group(1)  # v1.00
        info = _Kv('~MLLINFO'+payload, '~MLLINFO ')  # v1.00
        self.assertEqual(info['type'], 'ZUGZIELANZEIGER')  # v1.00
        self.assertEqual(info['platform'], 'ZZA')  # v1.00
        self.assertEqual(platforms.platform_name(info['platform'], str(ROOT)), 'Zugzielanzeiger')  # v1.00
        self.assertEqual(platforms.platform_image(info['platform'], str(ROOT)), 'ZZA_image.png')  # v1.00
        entry = platforms.platform_entry(info['platform'], str(ROOT))  # v1.00
        self.assertEqual(entry['defaultDevice'], '')  # v1.00
        self.assertTrue((ROOT / 'images' / entry['image']).read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))  # v1.00
        machines = platforms.load_machines(str(ROOT))  # v1.00
        self.assertNotIn('ZZA', {machine['platform'] for machine in machines})  # v1.00

    def test_existing_lightmachine_and_detection_entries_are_unchanged(self):  # v1.00
        catalog = json.loads((ROOT / 'csv/Lichtmaschinen_prop.json').read_text(encoding='utf-8'))  # v1.00
        # self.assertEqual({entry['platform'] for entry in catalog['devices']}, {'AM328', 'ESP32', 'PICO'})  # v1.00 (entfallen)
        self.assertEqual({entry['platform'] for entry in catalog['devices']}, {'AM328', 'Uno', 'ESP32', 'PICO'})  # v1.00  # v1.01: Uno hat eigene Regeln
        # self.assertNotIn('ZZA', catalog['detectionRules'])  # v1.00 (entfallen)
        self.assertNotIn('ZZA', {entry['platform'] for entry in catalog['platforms']})  # v1.00  # v1.01: ZZA steht in devices und hat keine Erkennungsregeln
        self.assertEqual(platforms.platform_name('ESP32', str(ROOT)), 'ESP32')  # v1.00

    def test_channel_board_uses_catalog_image_and_tolerates_missing_image(self):  # v1.00
        for image, expected in [('ZZA_image.png', '/mll_images/ZZA_image.png'), (None, '')]:  # v1.00
            with self.subTest(image=image), patch('_web.web_zugziel_tools.ui', MagicMock()) as screen, patch('_web.web_zugziel_tools.platform_image', return_value=image) as lookup:  # v1.00
                buttons = DeviceTools().channel_board({7}, single=True)  # v1.00
                lookup.assert_called_once_with('ZZA')  # v1.00
                screen.image.assert_called_once_with(expected)  # v1.00
                self.assertEqual(set(buttons), set(range(32)))  # v1.00


if __name__ == '__main__':unittest.main()  # v1.00
