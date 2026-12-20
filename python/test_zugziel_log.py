# Datei-Version: 1.00 (2026-12-21)
# Name: test_zugziel_log.py | Version: 1.00 | Author: Jürgen Winkler
# Path: test_zugziel_log.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.00 2026-12-20 Neu: Übertragung des Zugzielanzeigers im Fenster Kompilieren und Hochladen (web_zugziel 1.02).
"""Prüft transfer_in_log: Ausgabe geht an das Log-Fenster, Ende und Fehler werden dort gemeldet.

Aufruf: python -m unittest test_zugziel_log
"""
import queue  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from unittest.mock import AsyncMock, Mock, patch  # v1.00

from headless import headless_zugziel as data  # v1.00
from test_zugziel import sample_project  # v1.00


def make_editor():  # v1.00: Editor ohne Oberfläche, wie in test_zugziel
    from _web.web_zugziel import Editor  # v1.00
    editor = object.__new__(Editor)  # v1.00
    editor.building = False  # v1.00
    editor.save = AsyncMock(return_value=True)  # v1.00
    editor.project = sample_project()  # v1.00
    editor.path = Path('stations')/'active'/'Zugzielanzeiger.json'  # v1.00
    editor.upload_button = Mock()  # v1.00
    editor.status = Mock()  # v1.00
    editor.station_name = 'Testbahnhof'  # v1.00
    editor.messages = queue.Queue()  # v1.00
    editor.stations = None  # v1.00
    editor.output, editor.progress, editor.progress_label = Mock(), Mock(), Mock()  # v1.00
    editor.execute_job = AsyncMock(side_effect=lambda function, *args: function(*args))  # v1.00: läuft direkt, ohne Worker
    return editor  # v1.00


class TransferInLogTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_success_writes_compiler_lines_and_closes_ok(self):  # v1.00
        editor = make_editor()  # v1.00
        log = Mock()  # v1.00
        def fake_upload(project, folder, port, report, *, pio=None):  # v1.00
            report('Compiling .pio/build/esp32\r')  # v1.00: Fortschritt ohne Zeilenende
            report('Upload fertig\n')  # v1.00
            return 0  # v1.00
        with patch.object(data, 'upload_usb', side_effect=fake_upload):  # v1.00
            result = await editor.transfer_in_log(log, 'usb', 'COM7')  # v1.00
        self.assertIsNone(result)  # v1.00
        log.set_title.assert_called_once()  # v1.00
        log.delete_text_from_textwindow.assert_called_once()  # v1.00
        log.show.assert_called_once()  # v1.00
        log.add_text_to_textwindow.assert_any_call('Compiling .pio/build/esp32\r')  # v1.00: Zeile bleibt Fortschritt
        log.add_text_to_textwindow.assert_any_call('Upload fertig\n')  # v1.00
        log.add_text_to_textwindow.assert_any_call('=== USB-Übertragung erfolgreich. ===\n', highlight='OK')  # v1.00
        log.close_later_if_ok.assert_called_once_with(on_error=False)  # v1.00
        editor.upload_button.enable.assert_called_once()  # v1.00
        self.assertFalse(editor.building)  # v1.00
        editor.progress.set_value.assert_called_with(1)  # v1.00: Fortschrittsleiste unter den Knöpfen
        editor.output.push.assert_any_call('Upload fertig')  # v1.00: Seite erhält die Zeilen über drain()
        editor.progress.set_text_color.assert_called_with('positive')  # v1.00
        log.set_progress.assert_any_call(0, '', indeterminate=True)  # v1.00: Fortschrittsleiste im Fenster startet animiert

    async def test_failure_is_reported_in_log_and_closes_on_error(self):  # v1.00
        editor = make_editor()  # v1.00
        log = Mock()  # v1.00
        with patch.object(data, 'upload_usb', side_effect=ValueError('Kein Gerät')):  # v1.00
            await editor.transfer_in_log(log, 'usb', 'COM7')  # v1.00
        log.add_text_to_textwindow.assert_any_call('=== USB-Übertragung fehlgeschlagen. ===\n', highlight='Error')  # v1.00
        log.close_later_if_ok.assert_called_once_with(on_error=True)  # v1.00
        editor.upload_button.enable.assert_called_once()  # v1.00
        self.assertFalse(editor.building)  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
