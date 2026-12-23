# Datei-Version: 1.00 (2026-12-22)
# Name: test_timeline_delete_main.py
# Path: test_timeline_delete_main.py
# Version: 1.00
# Last Update: 2026-12-22
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-22: Auswahl von Main aus und fortbestehenden Löschschutz prüfen.
import ast  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import AsyncMock, Mock  # v1.00

source = Path(__file__).parent / '_web' / 'web_timeline.py'  # v1.00
tree = ast.parse(source.read_text(encoding='utf-8-sig'))  # v1.00
view = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'TimelineView')  # v1.00
methods = [node for node in view.body if isinstance(node, ast.AsyncFunctionDef) and node.name in {'on_delete_timeline', 'delete_timeline_selection'}]  # v1.00
namespace = dict(tr=lambda text, **values: text.format(**values))  # v1.00
exec(compile(ast.Module(body=methods, type_ignores=[]), str(source), 'exec'), namespace)  # v1.00


class MainDeleteTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_main_opens_selection_without_single_delete(self):  # v1.00
        main = SimpleNamespace(Name='Main')  # v1.00
        target = SimpleNamespace(busy=False, ws=main, page=SimpleNamespace(is_data_sheet=lambda sheet: False), choose_delete_timelines=Mock(), confirm_timeline_delete=AsyncMock(), action=AsyncMock())  # v1.00
        await namespace['on_delete_timeline'](target)  # v1.00
        target.choose_delete_timelines.assert_called_once()  # v1.00
        target.confirm_timeline_delete.assert_not_called()  # v1.00
        target.action.assert_not_called()  # v1.00

    async def test_busy_does_not_open_another_dialog(self):  # v1.00
        target = SimpleNamespace(busy=True, choose_delete_timelines=Mock())  # v1.00
        await namespace['on_delete_timeline'](target)  # v1.00
        target.choose_delete_timelines.assert_not_called()  # v1.00

    async def test_main_is_filtered_even_if_passed_to_multiple_delete(self):  # v1.00
        main = SimpleNamespace(Name='Main', Visible=True)  # v1.00
        other = SimpleNamespace(Name='Eigene Timeline', Visible=True)  # v1.00
        sheets = [main, other]  # v1.00
        page = SimpleNamespace(workbook=SimpleNamespace(sheets=sheets), is_data_sheet=lambda sheet: sheet is other, first_sheet=lambda: main)  # v1.00
        page.delete_sheet = Mock(side_effect=lambda sheet: sheets.remove(sheet) is None)  # v1.00
        target = SimpleNamespace(busy=False, ws=main, page=page, confirm=AsyncMock(return_value=True), goto_sheet=AsyncMock())  # v1.00
        async def action(fn, refresh):  # v1.00
            fn(main)  # v1.00
            return True  # v1.00
        target.action = action  # v1.00
        await namespace['delete_timeline_selection'](target, [main, other, main], Mock())  # v1.00
        page.delete_sheet.assert_called_once_with(other)  # v1.00
        self.assertEqual(sheets, [main])  # v1.00
        target.goto_sheet.assert_awaited_once_with(main)  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
