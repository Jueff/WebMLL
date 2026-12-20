# Datei-Version: 1.00 (2026-12-19)
# Name: test_zugziel_messages.py | Version: 1.00 | Author: moosbewohner
# Path: test_zugziel_messages.py | Last Update: 2026-12-19
# Licence: LGPL V2.1
# History: 1.00 2026-12-19 Übersetzte Verbindungs-, Datei- und Gerätefehler prüfen.
import ast  # v1.00
import json  # v1.00
from pathlib import Path  # v1.00
import socket  # v1.00
import unittest  # v1.00
from _web.web_i18n import load_catalog, use_language  # v1.00
from _web.web_zugziel_messages import error_text  # v1.00


class MessageTests(unittest.TestCase):  # v1.00
    def test_all_new_messages_have_seven_translations_and_matching_placeholders(self):  # v1.00
        import string  # v1.00
        source = Path(__file__).parent / '_web' / 'web_zugziel_messages.py'  # v1.00
        tree = ast.parse(source.read_text(encoding='utf-8'))  # v1.00
        catalog = load_catalog()  # v1.00
        for node in ast.walk(tree):  # v1.00
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id != 'tr' or not node.args or not isinstance(node.args[0], ast.Constant):continue  # v1.00
            key = node.args[0].value  # v1.00
            with self.subTest(key=key):  # v1.00
                row = catalog[key]  # v1.00
                self.assertEqual(len(row), 7)  # v1.00
                self.assertTrue(all(row))  # v1.00
                fields = lambda value: {field for _, field, _, _ in string.Formatter().parse(value) if field}  # v1.00
                self.assertTrue(all(fields(value) == fields(key) for value in row))  # v1.00

    def test_hostname_error_is_not_misreported_as_missing_display(self):  # v1.00
        catalog = load_catalog()  # v1.00
        with use_language(0):german = error_text(socket.gaierror(11001, 'getaddrinfo failed'), context='device', wlan=True)  # v1.00
        for language in range(7):  # v1.00
            with use_language(language):  # v1.00
                message = error_text(socket.gaierror(11001, 'getaddrinfo failed'), context='device', wlan=True)  # v1.00
                self.assertEqual(message, catalog[german][language])  # v1.00
                self.assertNotIn('getaddrinfo', message)  # v1.00
                self.assertNotIn('11001', message)  # v1.00

    def test_common_errors_explain_distinct_causes_in_english(self):  # v1.00
        with use_language(1):  # v1.00
            self.assertIn('refused', error_text(ConnectionRefusedError()))  # v1.00
            self.assertIn('in time', error_text(TimeoutError()))  # v1.00
            self.assertIn('interrupted', error_text(ConnectionResetError()))  # v1.00
            self.assertIn('denied', error_text(PermissionError()))  # v1.00
            self.assertIn('not found', error_text(FileNotFoundError()))  # v1.00
            self.assertIn('Wi-Fi', error_text(OSError('raw English'), context='device', wlan=True))  # v1.00
            self.assertIn('USB', error_text(OSError('raw English'), context='device'))  # v1.00
            self.assertIn('read or saved', error_text(OSError('raw English')))  # v1.00
            self.assertIn('JSON', error_text(json.JSONDecodeError('raw English', '', 0)))  # v1.00
            self.assertIn('No display responds', error_text(ValueError('Die Anzeige antwortet nicht.')))  # v1.00
            self.assertIn('checksum', error_text(ValueError('Prüfsumme der Konfiguration stimmt nicht.')).lower())  # v1.00
            self.assertIn('GPIO 17', error_text(ValueError('GPIO 17: belegt oder kein geeigneter SDA-Ausgang')))  # v1.00
            self.assertIn('120', error_text(ValueError('Text: maximal 120 Zeichen (test)')))  # v1.00
            self.assertNotIn('raw English', error_text(RuntimeError('raw English')))  # v1.00


if __name__ == '__main__':unittest.main()  # v1.00
