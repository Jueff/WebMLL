# -*- coding: utf-8 -*-
# Name: test_web_log_reload.py | Version: 1.00 | Author: Jürgen Winkler
# History: 1.00 2026-12-22 Log-Fenster wird nach einem Neuladen der Seite neu angelegt.
import asyncio
import unittest
from unittest.mock import MagicMock, patch

from _web import web_dialogs as wd
from _web import web_log


class ReloadTests(unittest.TestCase):
    def show(self, log, client, ui):
        with patch('nicegui.ui', ui), patch.dict(wd._bridge, {'client': client}):
            asyncio.run(log._show_async())

    def test_window_is_rebuilt_for_a_new_page(self):
        log = web_log.WebLog(MagicMock())
        ui = MagicMock()
        first, second = MagicMock(_deleted=False), MagicMock(_deleted=False)
        self.show(log, first, ui)
        self.show(log, first, ui)
        self.assertEqual(ui.dialog.call_count, 1)          # dieselbe Seite: dasselbe Fenster
        first._deleted = True
        self.show(log, second, ui)
        self.assertEqual(ui.dialog.call_count, 2)          # neue Seite: neues Fenster
        self.assertIs(log._client, second)

    def test_no_update_of_a_deleted_page(self):
        log = web_log.WebLog(MagicMock())
        element = MagicMock()
        log._log, log._elems, log._view = MagicMock(), [element], ['alt']
        log._client = MagicMock(_deleted=True)
        log._sync_view()
        element.delete.assert_not_called()
        self.assertIsNone(log._log)


if __name__ == '__main__':
    unittest.main()
