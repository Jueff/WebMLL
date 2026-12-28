# Datei-Version: 1.00 (2026-12-26) - test_editor_waiting.py
# Name: test_editor_waiting.py
# Path: test_editor_waiting.py
# Version: 1.00
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-26 Gemeinsame Ladeanzeige und verzögerte Kanalzahl an echten NiceGUI-Elementen prüfen.
import os  # v1.00
os.environ['MLL_HEADLESS']='1'  # v1.00
import asyncio  # v1.00
import inspect  # v1.00
from contextlib import suppress  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import Mock,AsyncMock,patch  # v1.00
from nicegui import ui,Client,background_tasks  # v1.00
from _web import web_busy  # v1.00
from _web.timeline_editor import TimelineEditor,Pattern,Step,Channel  # v1.00

async def drain():  # v1.00
    for _ in range(10):  # v1.00
        tasks=[t for t in background_tasks.running_tasks if not t.done() and t.get_name().startswith('refresh ')]  # v1.00
        if not tasks:return  # v1.00
        await asyncio.gather(*tasks)  # v1.00
    raise AssertionError('Aktualisierungen nicht abgeschlossen')  # v1.00

class WaitingTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.client=Client(ui.page('/waiting-test'))  # v1.00
        self.owner=SimpleNamespace(client=self.client)  # v1.00
        self.notice=Mock()  # v1.00
        self.patch=patch.object(web_busy.ui,'notification',return_value=self.notice)  # v1.00
        self.notify=self.patch.start()  # v1.00

    async def asyncTearDown(self):  # v1.00
        self.patch.stop()  # v1.00
        self.client.delete()  # v1.00

    async def test_nested_views_share_one_indicator(self):  # v1.00
        async with web_busy.busy(self.owner):  # v1.00
            async with web_busy.busy(SimpleNamespace(client=self.client)):  # v1.00
                self.notify.assert_called_once()  # v1.00
                self.notice.dismiss.assert_not_called()  # v1.00
            self.notice.dismiss.assert_not_called()  # v1.00
        self.notice.dismiss.assert_called_once()  # v1.00
        self.assertEqual(self.client._mll_busy_state.depth,0)  # v1.00

    async def test_error_removes_indicator(self):  # v1.00
        async def fail():raise ValueError('Testfehler')  # v1.00
        with self.assertRaises(ValueError):await web_busy.busy_action(self.owner,fail)()  # v1.00
        self.notice.dismiss.assert_called_once()  # v1.00
        self.assertIsNone(self.client._mll_busy_state.notice)  # v1.00

    async def test_cancel_removes_indicator(self):  # v1.00
        entered=asyncio.Event()  # v1.00
        async def work():  # v1.00
            async with web_busy.busy(self.owner):  # v1.00
                entered.set()  # v1.00
                await asyncio.Event().wait()  # v1.00
        task=asyncio.create_task(work())  # v1.00
        await entered.wait()  # v1.00
        task.cancel()  # v1.00
        with suppress(asyncio.CancelledError):await task  # v1.00
        self.notice.dismiss.assert_called_once()  # v1.00
        self.assertEqual(self.client._mll_busy_state.depth,0)  # v1.00

    async def test_indicator_steps_aside_for_question(self):  # v1.00
        with patch.object(web_busy.web_dialogs,'dialogs_waiting',return_value=0) as waiting:  # v1.00
            async with web_busy.busy(self.owner):  # v1.00
                waiting.return_value=1  # v1.00
                await asyncio.sleep(0.08)  # v1.00
                self.assertIsNone(self.client._mll_busy_state.notice)  # v1.00
                waiting.return_value=0  # v1.00
                await asyncio.sleep(0.08)  # v1.00
                self.assertIsNotNone(self.client._mll_busy_state.notice)  # v1.00
        self.assertEqual(self.notify.call_count,2)  # v1.00

    async def test_timeline_loading_uses_shared_indicator(self):  # v1.00
        from _web.web_timeline import TimelineView  # v1.00
        view=TimelineView.__new__(TimelineView)  # v1.00
        view.client=self.client  # v1.00
        async with view.loading():self.notify.assert_called_once()  # v1.00
        self.notice.dismiss.assert_called_once()  # v1.00

    async def test_multiplexer_tool_runs_with_indicator(self):  # v1.00
        from _web.multiplexer_app import Editor  # v1.00
        editor=Editor.__new__(Editor)  # v1.00
        editor.client=self.client  # v1.00
        action=Mock()  # v1.00
        with self.client:button,_,_=editor.tool('Test','Mux_play.svg',action)  # v1.00
        listener=next(x.handler for x in button._event_listeners.values() if x.type=='click')  # v1.00
        await inspect.getclosurevars(listener).nonlocals['callback']()  # v1.00
        action.assert_called_once()  # v1.00
        self.notify.assert_called_once()  # v1.00
        self.notice.dismiss.assert_called_once()  # v1.00

    async def test_zza_export_runs_with_indicator(self):  # v1.00
        from _web.web_zugziel import Editor  # v1.00
        from headless.headless_zugziel import new_project  # v1.00
        editor=Editor.__new__(Editor)  # v1.00
        editor.client=self.client  # v1.00
        editor.save=AsyncMock(return_value=True)  # v1.00
        editor.station_id='Test'  # v1.00
        editor.stations=Mock()  # v1.00
        editor.stations.load.return_value=new_project()  # v1.00
        editor.stations.export_name.return_value='Test.json'  # v1.00
        with patch('_web.web_zugziel.ui.download') as download:  # v1.00
            await editor.export_json()  # v1.00
        download.assert_called_once()  # v1.00
        self.notify.assert_called_once()  # v1.00
        self.notice.dismiss.assert_called_once()  # v1.00

class ChannelInputTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.client=Client(ui.page('/channel-input-test'))  # v1.00
        with self.client:  # v1.00
            self.editor=TimelineEditor(Pattern(channels=3,channel_defs=[Channel() for _ in range(3)],steps=[Step(duration='500',values=['1','2','3'])]),on_change=Mock())  # v1.00
        await drain()  # v1.00

    async def asyncTearDown(self):  # v1.00
        self.editor.cancel_channel_timer()  # v1.00
        await drain()  # v1.00
        self.client.delete()  # v1.00

    async def test_keyboard_changes_only_on_enter(self):  # v1.00
        self.editor.channel_input.set_value(1)  # v1.00
        self.editor.channel_input.set_value(18)  # v1.00
        self.assertEqual(self.editor.pattern.channels,3)  # v1.00
        self.assertEqual(self.editor.pattern.steps[0].values,['1','2','3'])  # v1.00
        await self.editor.channel_number_key(SimpleNamespace(args={'key':'Enter'}))  # v1.00
        await drain()  # v1.00
        self.assertEqual(self.editor.pattern.channels,18)  # v1.00
        self.assertEqual(self.editor.pattern.steps[0].values[:3],['1','2','3'])  # v1.00

    async def test_keyboard_blur_commits(self):  # v1.00
        self.editor.channel_input.set_value(6)  # v1.00
        await self.editor.channel_number_blur()  # v1.00
        await drain()  # v1.00
        self.assertEqual(self.editor.pattern.channels,6)  # v1.00

    async def test_mouse_timer_restarts_after_latest_click(self):  # v1.00
        self.editor.channel_number_pointer()  # v1.00
        self.editor.channel_input.set_value(4)  # v1.00
        await asyncio.sleep(1.05)  # v1.00
        self.assertEqual(self.editor.pattern.channels,3)  # v1.00
        self.editor.channel_input.set_value(5)  # v1.00
        await asyncio.sleep(1.05)  # v1.00
        self.assertEqual(self.editor.pattern.channels,3)  # v1.00
        await self.editor._channel_task  # v1.00
        await drain()  # v1.00
        self.assertEqual(self.editor.pattern.channels,5)  # v1.00

    async def test_enter_finishes_pending_mouse_change(self):  # v1.00
        self.editor.channel_number_pointer()  # v1.00
        self.editor.channel_input.set_value(4)  # v1.00
        await self.editor.channel_number_key(SimpleNamespace(args={'key':'Enter'}))  # v1.00
        await drain()  # v1.00
        self.assertEqual(self.editor.pattern.channels,4)  # v1.00
        self.assertIsNone(self.editor._channel_task)  # v1.00

    async def test_deleted_timeline_does_not_apply_pending_count(self):  # v1.00
        self.editor.channel_input.set_value(8)  # v1.00
        self.editor.root.delete()  # v1.00
        await self.editor.apply_channel_number()  # v1.00
        self.assertEqual(self.editor.pattern.channels,3)  # v1.00

    async def test_empty_field_restores_previous_count(self):  # v1.00
        self.editor.channel_input.set_value(None)  # v1.00
        await self.editor.channel_number_blur()  # v1.00
        self.assertEqual(self.editor.pattern.channels,3)  # v1.00
        self.assertEqual(self.editor.channel_input.value,3)  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
