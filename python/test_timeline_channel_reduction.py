# Datei-Version: 1.00 (2026-12-26) - test_timeline_channel_reduction.py
# Name: test_timeline_channel_reduction.py
# Path: test_timeline_channel_reduction.py
# Version: 1.00
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-26 Zustimmung vor Verlust belegter Kanalzeilen, Abbruch, Dialog und parallele Ereignisse prüfen.
import asyncio  # v1.00
import unittest  # v1.00
from copy import deepcopy  # v1.00
from unittest.mock import AsyncMock,Mock,patch  # v1.00
from nicegui import ui,Client  # v1.00
from _web.timeline_editor import TimelineEditor,Pattern,Step,Channel  # v1.00
from _web.web_i18n import use_language  # v1.00
from test_editor_waiting import drain  # v1.00
import test_timeline_v37 as workbook_base  # v1.00
from _web.web_timeline import TimelineView  # v1.00
from types import SimpleNamespace  # v1.00

class ChannelReductionTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.client=Client(ui.page('/channel-reduction-test'))  # v1.00
        with use_language(0),self.client:self.editor=TimelineEditor(Pattern(channels=3,channel_defs=[Channel(),Channel(name='Signal'),Channel(background='#FF0000')],steps=[Step(duration='100 ms',values=['x','0','.'])]),on_change=Mock())  # v1.00
        await drain()  # v1.00
        self.editor.on_change.reset_mock()  # v1.00

    async def asyncTearDown(self):  # v1.00
        self.editor.cancel_channel_timer()  # v1.00
        await drain()  # v1.00
        self.client.delete()  # v1.00

    async def apply(self,value):  # v1.00
        with use_language(0),self.client:  # v1.00
            self.editor.channel_input.set_value(value)  # v1.00
            await self.editor.apply_channel_number()  # v1.00
        await drain()  # v1.00

    async def test_cancel_preserves_all_data_and_restores_input(self):  # v1.00
        before=deepcopy(self.editor.pattern)  # v1.00
        self.editor.confirm_channel_reduction=AsyncMock(return_value=False)  # v1.00
        await self.apply(1)  # v1.00
        self.assertEqual(self.editor.pattern,before)  # v1.00
        self.assertEqual(self.editor.channel_input.value,3)  # v1.00
        self.editor.on_change.assert_not_called()  # v1.00
        self.editor.confirm_channel_reduction.assert_awaited_once_with(1,[2,3])  # v1.00

    async def test_confirm_removes_only_trailing_rows(self):  # v1.00
        self.editor.confirm_channel_reduction=AsyncMock(return_value=True)  # v1.00
        await self.apply(1)  # v1.00
        self.assertEqual(self.editor.pattern.channels,1)  # v1.00
        self.assertEqual(self.editor.pattern.steps[0].values,['x'])  # v1.00
        self.assertEqual(len(self.editor.pattern.channel_defs),1)  # v1.00
        self.editor.on_change.assert_called()  # v1.00

    async def test_empty_trailing_rows_need_no_confirmation(self):  # v1.00
        self.editor.pattern.channel_defs=[Channel() for _ in range(3)]  # v1.00
        self.editor.pattern.steps[0].values=['x','','']  # v1.00
        self.editor.confirm_channel_reduction=AsyncMock()  # v1.00
        await self.apply(1)  # v1.00
        self.editor.confirm_channel_reduction.assert_not_awaited()  # v1.00
        self.assertEqual(self.editor.pattern.channels,1)  # v1.00

    async def test_zero_dot_names_and_colors_are_not_empty(self):  # v1.00
        self.editor.pattern.channel_defs=[Channel() for _ in range(3)]  # v1.00
        self.assertEqual(self.editor.populated_removed_channels(1),[2,3])  # v1.00
        self.editor.pattern.steps[0].values=['x','','']  # v1.00
        self.editor.pattern.channel_defs[1].name='Signal'  # v1.00
        self.editor.pattern.channel_defs[2].background='#FF0000'  # v1.00
        self.assertEqual(self.editor.populated_removed_channels(1),[2,3])  # v1.00
        self.assertEqual(self.editor.populated_removed_channels(4),[])  # v1.00

    async def test_duplicate_events_do_not_open_two_dialogs(self):  # v1.00
        decision=asyncio.get_running_loop().create_future()  # v1.00
        async def confirm(*args):return await decision  # v1.00
        self.editor.confirm_channel_reduction=AsyncMock(side_effect=confirm)  # v1.00
        with self.client:  # v1.00
            self.editor.channel_input.set_value(1)  # v1.00
            first=asyncio.create_task(self.editor.apply_channel_number())  # v1.00
            await asyncio.sleep(0)  # v1.00
            await self.editor.apply_channel_number()  # v1.00
            self.editor.confirm_channel_reduction.assert_awaited_once()  # v1.00
            decision.set_result(False);await first  # v1.00
        self.assertEqual(self.editor.pattern.channels,3)  # v1.00

    async def test_real_dialog_waits_for_explicit_approval(self):  # v1.00
        with use_language(0),self.client:  # v1.00
            pending=asyncio.create_task(self.editor.confirm_channel_reduction(1,[2,3]))  # v1.00
            await asyncio.sleep(0)  # v1.00
            dialog=next(e for e in self.client.elements.values() if isinstance(e,ui.dialog))  # v1.00
            self.assertFalse(pending.done())  # v1.00
            labels=[getattr(e,'text','') for e in self.client.elements.values()]  # v1.00
            self.assertIn('Kanalanzahl reduzieren?',labels)  # v1.00
            self.assertTrue(any('Zeilen 2 bis 3' in t for t in labels))  # v1.00
            dialog.submit(False)  # v1.00
            self.assertFalse(await pending)  # v1.00
            self.assertTrue(dialog.is_deleted)  # v1.00

    async def test_duplicate_succeeds_before_reduction(self):  # v1.00
        self.editor.confirm_channel_reduction=AsyncMock(return_value='duplicate')  # v1.00
        async def backup():  # v1.00
            self.assertEqual(self.editor.pattern.channels,3)  # v1.00
            self.assertEqual(self.editor.pattern.steps[0].values,['x','0','.'])  # v1.00
            return True  # v1.00
        self.editor.duplicate_callback=AsyncMock(side_effect=backup)  # v1.00
        await self.apply(1)  # v1.00
        self.editor.duplicate_callback.assert_awaited_once()  # v1.00
        self.assertEqual(self.editor.pattern.channels,1)  # v1.00

    async def test_cancelled_backup_does_not_reduce(self):  # v1.00
        before=deepcopy(self.editor.pattern)  # v1.00
        self.editor.confirm_channel_reduction=AsyncMock(return_value='duplicate')  # v1.00
        self.editor.duplicate_callback=AsyncMock(return_value=False)  # v1.00
        await self.apply(1)  # v1.00
        self.assertEqual(self.editor.pattern,before)  # v1.00
        self.assertEqual(self.editor.channel_input.value,3)  # v1.00

    async def test_dialog_offers_three_explicit_choices(self):  # v1.00
        self.editor.duplicate_callback=AsyncMock()  # v1.00
        with use_language(0),self.client:  # v1.00
            pending=asyncio.create_task(self.editor.confirm_channel_reduction(1,[2,3]))  # v1.00
            await asyncio.sleep(0)  # v1.00
            labels=[getattr(e,'text','') for e in self.client.elements.values()]  # v1.00
            for text in ['Duplizieren und reduzieren','Trotzdem reduzieren','Abbrechen']:self.assertIn(text,labels)  # v1.00
            dialog=next(e for e in self.client.elements.values() if isinstance(e,ui.dialog))  # v1.00
            dialog.submit('duplicate')  # v1.00
            self.assertEqual(await pending,'duplicate')  # v1.00

class ChannelBackupWorkbookTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    setUpClass=classmethod(workbook_base.WorkbookTests.setUpClass.__func__)  # v1.00
    tearDownClass=classmethod(workbook_base.WorkbookTests.tearDownClass.__func__)  # v1.00

    def setUp(self):  # v1.00
        workbook_base.WorkbookTests.setUp(self)  # v1.00
        self.ws=self.page.first_sheet()  # v1.00

    async def run_backup(self,name):  # v1.00
        view=TimelineView.__new__(TimelineView)  # v1.00
        view.page=self.page;view.ws=self.ws;view.busy=False;view.rebuild_tabs=Mock()  # v1.00
        async def action(callback,**kwargs):  # v1.00
            with self.page.activated():callback(view.ws)  # v1.00
            return True  # v1.00
        view.action=action  # v1.00
        client=Client(ui.page('/channel-backup-workbook-test'))  # v1.00
        with client:view.editor=SimpleNamespace(root=ui.column())  # v1.00
        try:  # v1.00
            with patch('_web.web_sheet_tabs.ask_name',new=AsyncMock(return_value=name)):  # v1.00
                result=await view.backup_before_channel_reduction()  # v1.00
            self.assertIs(view.ws,self.ws)  # v1.00
            return result,view  # v1.00
        finally:client.delete()  # v1.00

    async def test_real_backup_retains_complete_source_and_stays_on_original(self):  # v1.00
        with self.page.activated():  # v1.00
            self.page.use(self.ws)  # v1.00
            self.ws.Cells(50,6).Value=77  # v1.00
            self.ws.Cells(51,6).Value=88  # v1.00
        name='Kanal_Sicherung'  # v1.00
        result,view=await self.run_backup(name)  # v1.00
        self.assertTrue(result)  # v1.00
        copy=self.page.find_sheet(name)  # v1.00
        self.assertIsNot(copy,self.ws)  # v1.00
        self.assertEqual(copy.Cells(50,6).Value,77)  # v1.00
        self.assertEqual(copy.Cells(51,6).Value,88)  # v1.00
        view.rebuild_tabs.assert_called_once()  # v1.00
        with self.page.activated():  # v1.00
            self.page.use(self.ws);self.ws.Cells(51,6).Value=''  # v1.00
        self.assertEqual(copy.Cells(51,6).Value,88)  # v1.00

    async def test_name_dialog_cancel_adds_no_sheet(self):  # v1.00
        before=list(self.page.workbook.sheets)  # v1.00
        result,view=await self.run_backup(None)  # v1.00
        self.assertFalse(result)  # v1.00
        self.assertEqual(self.page.workbook.sheets,before)  # v1.00
        view.rebuild_tabs.assert_not_called()  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
