# Datei-Version: 1.00 (2026-12-19)
# Name: test_zugziel_identification.py | Version: 1.00 | Author: moosbewohner
# Path: test_zugziel_identification.py | Last Update: 2026-12-19
# Licence: LGPL V2.1
# History: 1.00 2026-12-19 Wiederholbare Identifikation und versionsabhängige Blinkdauer prüfen.
import unittest  # v1.00
from unittest.mock import AsyncMock, MagicMock, Mock, patch  # v1.00
from headless import headless_zugziel as data  # v1.00
from _web.web_zugziel import Editor  # v1.00


class IdentificationTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_dialog_stays_open_and_restarts_channel_blink(self):  # v1.00
        editor = object.__new__(Editor)  # v1.00
        editor.building = False  # v1.00
        editor.station_id = 'test'  # v1.00
        editor.project = data.new_project()  # v1.00
        editor.add_hints = Mock()  # v1.00
        editor.device_operation = AsyncMock(side_effect=[8, 8, None])  # v1.00
        channels = {pin: Mock() for pin in range(32)}  # v1.00
        editor.channel_board = Mock(return_value=channels)  # v1.00
        screen = MagicMock()  # v1.00
        buttons = {}  # v1.00
        def button(label, **kwargs):  # v1.00
            result = MagicMock()  # v1.00
            result.props.return_value = result  # v1.00
            buttons[label] = (result, kwargs['on_click'])  # v1.00
            return result  # v1.00
        screen.button.side_effect = button  # v1.00
        screen.toggle.return_value.value = 'usb'  # v1.00
        screen.select.return_value.props.return_value.classes.return_value.value = 'COM_TEST'  # v1.00
        screen.input.return_value.props.return_value.classes.return_value.value = ''  # v1.00
        with patch('_web.web_zugziel_tools.ui', screen), patch('_web.web_zugziel_tools.run.io_bound', AsyncMock(return_value=['COM_TEST'])):  # v1.00
            await editor.device_dialog('identify', channel=7)  # v1.00
            action, perform = buttons['Anzeige blinken lassen']  # v1.00
            close, _ = buttons['Schließen']  # v1.00
            await perform()  # v1.00
            self.assertIn('zza-ident-channel-1', channels[7].style.call_args.args[0])  # v1.00
            self.assertIn(' 10;', channels[7].style.call_args.args[0])  # v1.00
            await perform()  # v1.00
            self.assertIn('zza-ident-channel-0', channels[7].style.call_args.args[0])  # v1.00
            previous = channels[7].style.call_count  # v1.00
            await perform()  # v1.00
            self.assertEqual(channels[7].style.call_count, previous)  # v1.00
        screen.dialog.return_value.close.assert_not_called()  # v1.00
        action.enable.assert_called()  # v1.00
        close.enable.assert_called()  # v1.00
        self.assertEqual(editor.device_operation.await_args.args, ('identify', 'COM_TEST', False, '', 7))  # v1.00

    async def test_device_version_controls_duration_only_after_success(self):  # v1.00
        for version, expected in [('1.02', 4), ('1.03', 8)]:  # v1.00
            with self.subTest(version=version):  # v1.00
                editor = object.__new__(Editor)  # v1.00
                editor.building = False  # v1.00
                editor.save = AsyncMock(return_value=True)  # v1.00
                editor.controller = None  # v1.00
                editor.project = data.new_project()  # v1.00
                for name in ('upload_button', 'status', 'progress', 'transfer_close', 'drain'):  # v1.00
                    setattr(editor, name, Mock())  # v1.00
                async def runner(function):return function()  # v1.00
                editor.job_runner = runner  # v1.00
                connection = MagicMock()  # v1.00
                board = connection.__enter__.return_value  # v1.00
                board.info.return_value = {'type': 'ZUGZIELANZEIGER', 'proto': '1', 'ver': version}  # v1.00
                with patch('_web.web_zugziel_tools.device.connect', return_value=connection), patch('_web.web_zugziel_tools.ui', MagicMock()):  # v1.00
                    self.assertEqual(await editor.device_operation('identify', 'COM_TEST', False, '', 7), expected)  # v1.00
                    board.request.assert_called_once_with('ZZAIDENT 7')  # v1.00
                    board.request.side_effect = OSError('Testfehler')  # v1.00
                    self.assertIsNone(await editor.device_operation('identify', 'COM_TEST', False, '', 7))  # v1.00
                self.assertFalse(editor.building)  # v1.00


if __name__ == '__main__':unittest.main()  # v1.00
