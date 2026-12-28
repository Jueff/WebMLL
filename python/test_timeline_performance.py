# Datei-Version: 1.00 (2026-12-25) - test_timeline_performance.py
# Name: test_timeline_performance.py
# Path: test_timeline_performance.py
# Version: 1.00
# Last Update: 2026-12-25
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-25 Einmalige Originalberechnung, Farben, Goto, verzögertes Grafikzeichnen und echte Zellmenüs prüfen.
import os  # v1.00
os.environ['MLL_HEADLESS']='1'  # v1.00
import asyncio  # v1.00
import inspect  # v1.00
from copy import deepcopy  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import Mock, patch  # v1.00
import test_timeline_v37 as fixtures  # v1.00
from _web.timeline_bridge import read_pattern, write_pattern  # v1.00
from _web.timeline_editor import Pattern, Step, Channel, TimelineEditor, GotoActivation, PlaybackMode  # v1.00
from headless.headless_pattgen import HeadlessPatternGeneratorPage  # v1.00


class WorkbookPerformanceTests(unittest.TestCase):  # v1.00
    @classmethod  # v1.00
    def setUpClass(cls):  # v1.00
        fixtures.WorkbookTests.setUpClass()  # v1.00

    @classmethod  # v1.00
    def tearDownClass(cls):  # v1.00
        fixtures.WorkbookTests.tearDownClass()  # v1.00

    def setUp(self):  # v1.00
        fixture=fixtures.WorkbookTests()  # v1.00
        fixture.setUp()  # v1.00
        self.page,self.ws=fixture.page,fixture.ws  # v1.00
        self.previous=read_pattern(self.page,self.ws)  # v1.00
        self.pattern=deepcopy(self.previous)  # v1.00
        self.pattern.channels,self.pattern.bits=6,3  # v1.00
        self.pattern.channel_defs=[Channel(name='Kanal '+str(i+1),background='#000000',foreground='#FFFFFF') for i in range(6)]  # v1.00
        self.pattern.steps=[Step(duration='500 ms' if i==0 else '',values=[str((i+r)%8) for r in range(6)]) for i in range(6)]  # v1.00

    def test_one_calculation_and_no_legacy_graphics(self):  # v1.00
        import ExcelAPI.P01_Worksheetcalc as calc  # v1.00
        import pattgen.M02_Main as main  # v1.00
        with patch.object(calc,'Calc_Worksheet',wraps=calc.Calc_Worksheet) as calculate, patch.object(main,'Update_Grafik_from_Str') as graphics, patch.object(self.ws,'EventWSchanged') as event:  # v1.00
            write_pattern(self.page,self.ws,self.pattern,self.previous)  # v1.00
        calculate.assert_called_once()  # v1.00
        graphics.assert_not_called()  # v1.00
        event.assert_not_called()  # v1.00
        self.assertTrue(self.ws._timeline_graphics_dirty)  # v1.00

    def test_same_code_as_full_original_event_for_flags_and_goto(self):  # v1.00
        import ExcelAPI.XLA_Application as app  # v1.00
        from ExcelAPI.P01_Worksheetcalc import Calc_Worksheet  # v1.00
        p=self.pattern  # v1.00
        for fade,current,hsv,mode,goto in [(False,False,False,PlaybackMode.NORMAL,GotoActivation.NONE),(True,False,False,PlaybackMode.NORMAL,GotoActivation.NONE),(True,True,False,PlaybackMode.PINGPONG,GotoActivation.NONE),(True,True,True,PlaybackMode.NORMAL,GotoActivation.BUTTONS),(True,True,False,PlaybackMode.NORMAL,GotoActivation.COUNTER)]:  # v1.00
            with self.subTest(fade=fade,current=current,hsv=hsv,mode=mode,goto=goto):  # v1.00
                p.fade,p.from_current,p.hsv,p.mode,p.goto_mode=fade,current,hsv,mode,goto  # v1.00
                p.steps[0].goto='SP' if goto!=GotoActivation.NONE else ''  # v1.00
                p.steps[-1].goto='G1' if goto!=GotoActivation.NONE else ''  # v1.00
                write_pattern(self.page,self.ws,p,self.previous)  # v1.00
                fast=[str(self.ws.Cells(row,5).Value) for row in (20,23,25,32,38,41)]  # v1.00
                with self.page.activated():  # v1.00
                    self.page.use(self.ws)  # v1.00
                    self.ws.EventWSchanged(app.CRange(5,5,ws=self.ws))  # v1.00
                    enabled=app.Application.EnableEvents  # v1.00
                    app.Application.EnableEvents=False  # v1.00
                    try:Calc_Worksheet(self.ws)  # v1.00
                    finally:app.Application.EnableEvents=enabled  # v1.00
                self.assertEqual(fast,[str(self.ws.Cells(row,5).Value) for row in (20,23,25,32,38,41)])  # v1.00
                self.previous=deepcopy(p)  # v1.00

    def test_channels_colours_values_and_start_roundtrip(self):  # v1.00
        for count in (6,9,4):  # v1.00
            self.pattern.channels=count  # v1.00
            self.pattern.channel_defs=[Channel(name='Kanal '+str(i+1),background='#000000',foreground='#FFFFFF') for i in range(count)]  # v1.00
            for step in self.pattern.steps:step.values=(step.values+['2']*count)[:count]  # v1.00
            write_pattern(self.page,self.ws,self.pattern,self.previous)  # v1.00
            actual=read_pattern(self.page,self.ws)  # v1.00
            self.assertEqual(actual.channels,count)  # v1.00
            self.assertEqual([s.values for s in actual.steps[:6]],[s.values for s in self.pattern.steps])  # v1.00
            self.assertTrue(all(c.background=='#000000' and c.foreground=='#FFFFFF' for c in actual.channel_defs))  # v1.00
            self.previous=deepcopy(self.pattern)  # v1.00

    def test_disabled_calculation_still_updates_and_restores_flags(self):  # v1.00
        import ExcelAPI.XLA_Application as app  # v1.00
        with patch.object(app.Application,'EnableEvents',False), patch.object(app.Application,'EnableCalculation',False), patch.object(self.ws,'EnableCalculation',False):  # v1.00
            write_pattern(self.page,self.ws,self.pattern,self.previous)  # v1.00
            self.assertFalse(app.Application.EnableEvents)  # v1.00
            self.assertFalse(app.Application.EnableCalculation)  # v1.00
            self.assertFalse(self.ws.EnableCalculation)  # v1.00
            self.assertIn('PatternT',str(self.ws.Cells(20,5).Value))  # v1.00

    def test_calculation_error_restores_event_flag(self):  # v1.00
        import ExcelAPI.XLA_Application as app  # v1.00
        import ExcelAPI.P01_Worksheetcalc as calc  # v1.00
        old=app.Application.EnableEvents  # v1.00
        with patch.object(calc,'Calc_Worksheet',side_effect=RuntimeError('Testfehler')):  # v1.00
            with self.assertRaises(RuntimeError):write_pattern(self.page,self.ws,self.pattern,self.previous)  # v1.00
        self.assertEqual(app.Application.EnableEvents,old)  # v1.00


class DeferredGraphicsTests(unittest.TestCase):  # v1.00
    def test_dirty_existing_graphics_redrawn_once(self):  # v1.00
        page=SimpleNamespace(update_grafik=Mock())  # v1.00
        ws=SimpleNamespace(_timeline_graphics_dirty=True,shapelist=[SimpleNamespace(Name='Analog_Trend1')])  # v1.00
        HeadlessPatternGeneratorPage.ensure_grafik(page,ws)  # v1.00
        HeadlessPatternGeneratorPage.ensure_grafik(page,ws)  # v1.00
        page.update_grafik.assert_called_once_with(ws)  # v1.00
        self.assertFalse(ws._timeline_graphics_dirty)  # v1.00

    def test_failed_redraw_remains_dirty(self):  # v1.00
        page=SimpleNamespace(update_grafik=Mock(side_effect=RuntimeError('Testfehler')))  # v1.00
        ws=SimpleNamespace(_timeline_graphics_dirty=True)  # v1.00
        with self.assertRaises(RuntimeError):HeadlessPatternGeneratorPage.ensure_grafik(page,ws)  # v1.00
        self.assertTrue(ws._timeline_graphics_dirty)  # v1.00


class EditorPerformanceTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        from nicegui import Client,ui  # v1.00
        self.client=Client(ui.page('/timeline-performance-test'))  # v1.00
        self.provider=Mock(return_value='PatternT1(0,0,SI_1,3,0,255,0,PM_NORMAL,500 ms,1)')  # v1.00
        with self.client:  # v1.00
            self.editor=TimelineEditor(Pattern(channels=3,channel_defs=[Channel() for _ in range(3)],steps=[Step(duration='500 ms',values=['1','2','3'])]),on_change=Mock(),result_provider=self.provider)  # v1.00
        await self.drain()  # v1.00

    async def asyncTearDown(self):  # v1.00
        await self.drain()  # v1.00
        self.client.delete()  # v1.00

    async def drain(self):  # v1.00
        from nicegui import background_tasks  # v1.00
        for _ in range(10):  # v1.00
            tasks=[t for t in background_tasks.running_tasks if not t.done() and t.get_name().startswith('refresh ')]  # v1.00
            if not tasks:return  # v1.00
            await asyncio.gather(*tasks)  # v1.00
        self.fail('Aktualisierungen wurden nicht abgeschlossen')  # v1.00

    async def test_channel_change_renders_result_only_once(self):  # v1.00
        self.provider.reset_mock()  # v1.00
        self.editor.changed(lambda e:self.editor.set_channels(e.value))(SimpleNamespace(value=4))  # v1.00
        await self.drain()  # v1.00
        self.provider.assert_called_once()  # v1.00
        self.assertEqual(self.editor.pattern.channels,4)  # v1.00
        self.assertEqual(self.editor.pattern.steps[0].values,['1','2','3',''])  # v1.00

    async def test_failed_callback_does_not_suppress_next_refresh(self):  # v1.00
        def fail(e):raise ValueError('Testfehler')  # v1.00
        with self.assertRaises(ValueError):self.editor.changed(fail)(None)  # v1.00
        self.assertFalse(self.editor._change_callback_active)  # v1.00
        self.provider.reset_mock()  # v1.00
        await self.editor.refresh_result()  # v1.00
        self.provider.assert_called_once()  # v1.00

    async def test_cell_menu_is_lazy_and_keeps_target(self):  # v1.00
        from nicegui import ui  # v1.00
        from _web import timeline_cells  # v1.00
        with self.client,ui.element('div'):  # v1.00
            field=ui.input(value='2')  # v1.00
            menu=self.editor.cell_context_menu(0,1,field)  # v1.00
        self.assertEqual(list(menu.default_slot.children),[])  # v1.00
        handler=next(e.handler for e in menu._event_listeners.values() if e.type=='beforeShow')  # v1.00
        handler()  # v1.00
        items=list(menu.default_slot.children)  # v1.00
        self.assertEqual(len(items),7)  # v1.00
        handler()  # v1.00
        self.assertEqual(list(menu.default_slot.children),items)  # v1.00
        copy=next(e.handler for e in items[1]._event_listeners.values() if e.type=='click')  # v1.00
        with patch.object(timeline_cells.ui.clipboard,'write') as clipboard:  # v1.00
            await inspect.getclosurevars(copy).nonlocals['callback']()  # v1.00
            clipboard.assert_called_once_with('2')  # v1.00

    async def test_partial_rgb_menu_disables_colour(self):  # v1.00
        from nicegui import ui  # v1.00
        self.editor.pattern.hsv=True  # v1.00
        with self.client,ui.element('div'):  # v1.00
            menu=self.editor.cell_context_menu(0,1,ui.input())  # v1.00
        self.editor.populate_cell_context_menu(menu,0,1,None)  # v1.00
        item=[item for item in menu.default_slot.children if hasattr(item,'enabled')][-1]  # v1.00
        self.assertFalse(item.enabled)  # v1.00


if __name__=='__main__':  # v1.00
    unittest.main()  # v1.00
