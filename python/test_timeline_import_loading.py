# Datei-Version: 1.00 (2026-12-22)
# Name: test_timeline_import_loading.py
# Path: test_timeline_import_loading.py
# Version: 1.00
# Last Update: 2026-12-22
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-22: Ladeanzeige bei Import, Fehler, Dateiabbruch und ZIP-Auswahl prüfen.
import asyncio  # v1.00
import ast  # v1.00
from contextlib import nullcontext, asynccontextmanager  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import AsyncMock, Mock, patch  # v1.00

# Originalmethode ohne Start der globalen Excel-/Tk-Laufzeit testen.  # v1.00
source = Path(__file__).parent / '_web' / 'web_pattgen.py'  # v1.00
tree = ast.parse(source.read_text(encoding='utf-8-sig'))  # v1.00
view_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'PatternView')  # v1.00
methods = [node for node in view_class.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in {'loading', 'action', 'load_own_file', '_load_own_file', 'load_selected', '_load_selected', 'goto_sheet', '_goto_sheet'}]  # v1.00
ui = SimpleNamespace(notification=Mock(), notify=Mock())  # v1.00
dialogs = SimpleNamespace(web_askopenfilename=Mock(), call_in_loop=Mock())  # v1.00
namespace = dict(asyncio=asyncio, asynccontextmanager=asynccontextmanager, ui=ui, web_dialogs=dialogs, tr=lambda text: text)  # v1.00
small_class = ast.ClassDef(name='PatternView', bases=[], keywords=[], body=methods, decorator_list=[])  # v1.00
exec(compile(ast.fix_missing_locations(ast.Module(body=[small_class], type_ignores=[])), str(source), 'exec'), namespace)  # v1.00
PatternView = namespace['PatternView']  # v1.00


class ImportLoadingTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def perform_import(self, *, path='timeline.MLL_pcf', failure=False, cancel_selection=False, redraw_failure=False):  # v1.00
        loop = asyncio.get_running_loop()  # v1.00
        view = object.__new__(PatternView)  # v1.00
        view.client = nullcontext()  # v1.00
        view.select_upload_timelines = AsyncMock(return_value=None)  # v1.00
        notice = Mock()  # v1.00
        notify = Mock(return_value=notice)  # v1.00
        order = []  # v1.00

        def load_upload(filename, select_timelines):  # v1.00
            notify.assert_called_once()  # v1.00
            notice.dismiss.assert_not_called()  # v1.00
            order.append('load')  # v1.00
            if cancel_selection:  # v1.00
                self.assertIsNone(select_timelines(['A', 'B']))  # v1.00
                return [], []  # v1.00
            if failure:  # v1.00
                raise ValueError('Ungültige Testdatei')  # v1.00
            return ['Timeline'], []  # v1.00

        view.page = SimpleNamespace(load_upload=Mock(side_effect=load_upload))  # v1.00

        async def action(fn, refresh):  # v1.00
            self.assertEqual(refresh, 'never')  # v1.00
            try:  # v1.00
                await asyncio.to_thread(fn, None)  # v1.00: echte Worker-/Eventloop-Grenze
                return True  # v1.00
            except ValueError:  # v1.00
                return False  # v1.00

        async def after_load(ok, result):  # v1.00
            if path:  # v1.00
                notice.dismiss.assert_not_called()  # v1.00
            order.append('redraw')  # v1.00
            if redraw_failure:  # v1.00
                raise RuntimeError('Testfehler beim Anzeigen')  # v1.00

        view.action = action  # v1.00
        view.after_load = AsyncMock(side_effect=after_load)  # v1.00

        def bridge(coro, *args, default=None):  # v1.00
            return asyncio.run_coroutine_threadsafe(coro(*args), loop).result(timeout=3)  # v1.00

        with patch.object(dialogs, 'web_askopenfilename', return_value=path), patch.object(dialogs, 'call_in_loop', side_effect=bridge), patch.object(ui, 'notification', notify):  # v1.00
            if redraw_failure:  # v1.00
                with self.assertRaises(RuntimeError):  # v1.00
                    await view.load_own_file(Mock())  # v1.00
            else:  # v1.00
                await view.load_own_file(Mock())  # v1.00
        self.assertTrue(notify.call_args.kwargs['spinner'])  # v1.00
        self.assertIsNone(notify.call_args.kwargs['timeout'])  # v1.00
        notice.dismiss.assert_called_once()  # v1.00
        if not path:  # v1.00
            view.page.load_upload.assert_not_called()  # v1.00
        if cancel_selection:  # v1.00
            view.after_load.assert_not_called()  # v1.00
        elif path:  # v1.00
            self.assertEqual(order, ['load', 'redraw'])  # v1.00

    async def test_success_keeps_spinner_until_timeline_is_shown(self):  # v1.00
        await self.perform_import()  # v1.00

    async def test_file_picker_cancel_removes_spinner(self):  # v1.00
        await self.perform_import(path=None)  # v1.00

    async def test_import_error_removes_spinner(self):  # v1.00
        await self.perform_import(failure=True)  # v1.00

    async def test_zip_selection_cancel_removes_spinner(self):  # v1.00
        await self.perform_import(cancel_selection=True)  # v1.00

    async def test_redraw_error_removes_spinner(self):  # v1.00
        await self.perform_import(redraw_failure=True)  # v1.00

    async def test_examples_keep_one_indicator_through_action_and_redraw(self):  # v1.00
        view = object.__new__(PatternView)  # v1.00
        view.client, view.busy = nullcontext(), False  # v1.00
        notice = Mock()  # v1.00
        notify = Mock(return_value=notice)  # v1.00
        view.page = SimpleNamespace(load_examples=Mock(return_value=(['Beispiel'], [])))  # v1.00

        async def worker(fn, refresh):  # v1.00
            notify.assert_called_once()  # v1.00
            notice.dismiss.assert_not_called()  # v1.00
            await asyncio.to_thread(fn, None)  # v1.00
            return True  # v1.00

        async def after_load(ok, result):  # v1.00
            self.assertTrue(ok)  # v1.00
            self.assertEqual(result['r'], (['Beispiel'], []))  # v1.00
            notice.dismiss.assert_not_called()  # v1.00
            async with view.loading():  # v1.00: verschachtelter Blattaufbau
                notify.assert_called_once()  # v1.00
            notice.dismiss.assert_not_called()  # v1.00

        view._action = worker  # v1.00
        view.after_load = after_load  # v1.00
        with patch.object(ui, 'notification', notify):  # v1.00
            await view.load_selected(['Signale'], Mock())  # v1.00
        view.page.load_examples.assert_called_once_with(['Signale'])  # v1.00
        notify.assert_called_once()  # v1.00
        notice.dismiss.assert_called_once()  # v1.00
        self.assertEqual(view._loading_depth, 0)  # v1.00

    async def test_other_action_error_also_clears_indicator(self):  # v1.00
        view = object.__new__(PatternView)  # v1.00
        view.client, view.busy = nullcontext(), False  # v1.00
        view._action = AsyncMock(side_effect=RuntimeError('Testfehler'))  # v1.00
        notice = Mock()  # v1.00
        with patch.object(ui, 'notification', return_value=notice):  # v1.00
            with self.assertRaises(RuntimeError):  # v1.00
                await view.action(Mock())  # v1.00
        notice.dismiss.assert_called_once()  # v1.00
        self.assertEqual(view._loading_depth, 0)  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
