# Datei-Version: 1.01 (2026-12-28) - test_zugziel_toolbar.py
# Name: test_zugziel_toolbar.py
# Path: test_zugziel_toolbar.py
# Version: 1.01
# Last Update: 2026-12-28
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01 2026-12-26 moosbewohner: Client-Kontext nur beim UI-Aufbau öffnen, nicht über getrennte Test-Tasks halten.
#   1.00 2026-12-22 Gemeinsame Bahnhofsknöpfe, Größen und Rückmeldung ohne Gerät prüfen.
import asyncio  # v1.00
import inspect  # v1.00
from pathlib import Path  # v1.00
from tempfile import TemporaryDirectory  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import Mock, patch  # v1.00

from nicegui import ui, Client  # v1.00
from _web.web_zugziel import Editor  # v1.00
from headless.headless_zugziel_stations import Stations  # v1.00


class ToolbarTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.client = Client(ui.page("/"))  # v1.00
        # self.client.__enter__()  # v1.00  # v1.01 (entfallen): UI-Kontext im jeweiligen Test-Task betreten.

    async def asyncTearDown(self):  # v1.00
        # self.client.__exit__(None, None, None)  # v1.00  # v1.01 (entfallen)
        self.client.delete()  # v1.00

    def build(self, percent=100, upload=None):  # v1.00
        view = Editor.__new__(Editor)  # v1.00
        view.controller = SimpleNamespace(getConfigData=lambda key: percent)  # v1.00
        view.upload_dialog = upload if upload is not None else Mock()  # v1.00
        view.load_dialog, view.export_json, view.close = Mock(), Mock(), Mock()  # v1.00
        with self.client,ui.column() as root:  # v1.01
            view.build_toolbar()  # v1.00
        return view  # v1.00

    @staticmethod  # v1.00
    def click(button):  # v1.00
        handler = next(event.handler for event in button._event_listeners.values() if event.type == 'click')  # v1.00
        return inspect.getclosurevars(handler).nonlocals['callback']()  # v1.00

    async def test_three_shared_buttons_keep_their_commands(self):  # v1.00
        view = self.build()  # v1.00
        for button, callback in [(view.upload_button, view.upload_dialog), (view.load_button, view.load_dialog), (view.export_button, view.export_json)]:  # v1.00
            self.assertIn('mll-tool', button._classes)  # v1.00
            self.assertTrue(button._props['flat'])  # v1.00
            self.assertNotIn('outline', button._props)  # v1.00
            await self.click(button)  # v1.00
            callback.assert_called_once_with()  # v1.00
        self.assertEqual(len(view.toolbar_icons), 3)  # v1.00
        self.assertEqual(len(view.toolbar_labels), 3)  # v1.00
        self.assertEqual(view.toolbar_labels[1].text, 'Bahnhof\nladen')  # v1.00
        self.assertEqual(view.toolbar_labels[2].text, 'Bahnhof\nexportieren')  # v1.00

    async def test_sizes_follow_the_studio_setting_and_fallback(self):  # v1.00
        for percent, expected in [(100, 80), (50, 40), (300, 240), (1000, 240), (1, 80), (None, 80), ('ungültig', 80)]:  # v1.00
            with self.subTest(percent=percent):  # v1.00
                view = self.build(percent)  # v1.00
                for image in view.toolbar_icons:  # v1.00
                    self.assertEqual(float(image._style['width'].removesuffix('px')), expected)  # v1.00
                for label in view.toolbar_labels:  # v1.00
                    self.assertEqual(label._style['font-size'], f'{max(9, round(expected * .14))}px')  # v1.00

    async def test_standalone_toolbar_does_not_need_a_studio_controller(self):  # v1.00
        view = self.build(50)  # v1.00
        view.controller = None  # v1.00
        view.apply_toolbar_size()  # v1.00
        self.assertEqual(float(view.toolbar_icons[0]._style['width'].removesuffix('px')), 80)  # v1.00

    async def test_pressed_state_lasts_until_async_command_finishes(self):  # v1.00
        started, finish = asyncio.Event(), asyncio.Event()  # v1.00
        async def command():  # v1.00
            started.set()  # v1.00
            await finish.wait()  # v1.00
        view = self.build(upload=command)  # v1.00
        task = asyncio.create_task(self.click(view.upload_button))  # v1.00
        try:  # v1.00
            await asyncio.wait_for(started.wait(), 1)  # v1.00
            self.assertIn('mll-pressed', view.upload_button._classes)  # v1.00
        finally:  # v1.00
            finish.set()  # v1.00
            await task  # v1.00
        self.assertNotIn('mll-pressed', view.upload_button._classes)  # v1.00

    async def test_failed_command_releases_the_button(self):  # v1.00
        view = self.build(upload=Mock(side_effect=RuntimeError('Testfehler')))  # v1.00
        with self.assertRaises(RuntimeError):  # v1.00
            await self.click(view.upload_button)  # v1.00
        self.assertNotIn('mll-pressed', view.upload_button._classes)  # v1.00

    async def test_full_editor_has_no_heading_badges_and_close_stays_available(self):  # v1.00
        with TemporaryDirectory() as folder, patch('_web.web_zugziel.userdata.data_dir', return_value=folder):  # v1.00
            Stations(Path(folder)/'Zugzielanzeiger').add('Testbahnhof')  # v1.00
            with self.client,ui.column() as root:  # v1.01
                view = Editor(embedded=True)  # v1.00
            try:  # v1.00
                self.assertFalse(hasattr(view, 'station_title'))  # v1.00
                self.assertTrue(all('text-h5' not in element._classes for element in view.root.descendants()))  # v1.00
                self.assertIs(view.search.parent_slot.parent, view.station_tabs.parent_slot.parent.parent_slot.parent)  # v1.00
                self.assertNotIn(view.close_button, view.station_controls)  # v1.00
                self.assertEqual(len(view.station_controls), 3)  # v1.00
                view.search.set_value('Berlin')  # v1.00
                await view.content.refresh()  # v1.00
                self.assertEqual(view.search.value, 'Berlin')  # v1.00
                self.assertFalse(view.search.is_deleted)  # v1.00
                for control in view.station_controls:  # v1.00
                    control.disable()  # v1.00
                self.assertTrue(view.close_button.enabled)  # v1.00
            finally:  # v1.00
                view.cleanup()  # v1.00
                root.delete()  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
