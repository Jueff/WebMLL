# Datei-Version: 1.00 (2026-12-28) - test_codereview_ablaeufe.py
# ----------------------------------------------------------------------------------------------
# Name:           test_codereview_ablaeufe.py
# Path:           test_codereview_ablaeufe.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu (Version 7.05): Issues 423, 426 bis 430, 433, 444 bis 446
# ----------------------------------------------------------------------------------------------
"""Abläufe aus dem Code-Review: Vorgänge in geschlossenen Fenstern, Dialoge je Vorgang, Senden, Verbinden, Beenden, Tabellenabgleich."""
import asyncio
import json
import os
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_ablaeufe_")
sys.path.insert(0, HERE)

from _web import web_dialogs, web_serial, web_table_sync
from _web.main import main_page, quit as quit_module
from _web.web_shared_jobs import SHARED_JOBS
from headless import headless_safe_file as SF
from headless import headless_table_sync as TS


class Jobs(unittest.TestCase):
    """Issues 426 und 428: run_in_worker mit echten Threads"""
    def setUp(self):
        self.page = main_page.MainPage(mock.Mock(), mock.Mock(), {"busy": False}, "0", HERE, {})
        self.context = types.SimpleNamespace(client="Fenster")

        async def io_bound(fn):
            return await asyncio.get_running_loop().run_in_executor(None, fn)
        for name, value in (("run", types.SimpleNamespace(io_bound=io_bound)), ("context", self.context), ("HP", mock.Mock()), ("ui", mock.Mock())):
            patcher = mock.patch.object(main_page, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_closed_window_keeps_the_lock_until_the_thread_ends(self):
        go = threading.Event()

        async def scenario():
            job = asyncio.ensure_future(self.page.run_in_worker(go.wait))
            await asyncio.sleep(0.05)
            job.cancel()                                   # NiceGUI bricht die Zeitgeber eines geschlossenen Fensters ab
            with self.assertRaises(asyncio.CancelledError):
                await job
            running = SHARED_JOBS["n"], len(web_dialogs._bridges)
            go.set()
            await asyncio.sleep(0.1)
            return running, (SHARED_JOBS["n"], len(web_dialogs._bridges))
        self.assertEqual(asyncio.run(scenario()), ((1, 1), (0, 0)))
        self.assertFalse(self.page.state["busy"])

    def test_dialogs_stay_in_the_window_of_their_job(self):
        first_done, second_started = threading.Event(), threading.Event()

        def first():
            second_started.wait(5)
            return web_dialogs._bridge["client"]

        def second():
            second_started.set()
            first_done.wait(5)                             # der erste Vorgang endet und gibt seinen Bezug frei
            return web_dialogs._bridge["client"]

        async def scenario():
            self.context.client = "A"
            a = asyncio.ensure_future(self.page.run_in_worker(first))
            await asyncio.sleep(0.02)
            self.context.client = "B"
            b = asyncio.ensure_future(self.page.run_in_worker(second))
            seen = await a
            first_done.set()
            return seen, await b, web_dialogs._bridge["client"]
        self.assertEqual(asyncio.run(scenario()), ("A", "B", None))


class Serial(unittest.TestCase):
    def controller(self):
        ctl = web_serial.SerialMixin.__new__(web_serial.SerialMixin)
        ctl._serial_init()
        return ctl

    def test_message_taken_from_the_queue_is_still_pending(self):
        """Issue 429: zwischen Entnehmen und Schreiben ist die Nachricht nicht gesendet"""
        ctl = self.controller()
        ctl._tx_queue.put("x")
        item = ctl._take_tx_item()
        self.assertEqual((item, ctl._tx_queue.empty(), ctl._tx_pending()), ("x", True, True))
        ctl._tx_writing = False
        self.assertFalse(ctl._tx_pending())

    def test_dialog_does_not_hold_the_connection_lock(self):
        """Issue 430"""
        ctl = self.controller()
        ctl.wifi_target_provider = ctl.sheet_port_provider = None
        ctl.getConfigData = lambda key: ""
        ctl.set_connectstatusmessage = lambda *a, **k: None
        free = []

        def try_lock():
            got = ctl._conn_lock.acquire(timeout=0.5)
            free.append(got)
            if got:
                ctl._conn_lock.release()

        def message(text, title, kind=16):
            other = threading.Thread(target=try_lock)
            other.start()
            other.join()
        ctl._msg = message
        self.assertFalse(ctl.connect())
        self.assertEqual(free, [True])


class Leaving(unittest.TestCase):
    """Issues 423 und 445"""
    def test_slow_disconnect_does_not_block_the_loop(self):
        page = mock.MagicMock()
        page.ctrl.shutdown_program = lambda save: time.sleep(0.3)
        ticks = []

        async def io_bound(fn, *a):
            return await asyncio.get_running_loop().run_in_executor(None, fn, *a)

        async def scenario():
            job = asyncio.ensure_future(quit_module.Quit(page).close_session(False))
            while not job.done():
                ticks.append(SHARED_JOBS["n"])
                await asyncio.sleep(0.02)
            return job.result()
        with mock.patch.object(quit_module, "ui"), mock.patch.object(quit_module, "run", types.SimpleNamespace(io_bound=io_bound)):
            self.assertTrue(asyncio.run(scenario()))
        self.assertGreater(ticks.count(1), 5)
        self.assertEqual(SHARED_JOBS["n"], 0)

    def test_flash_in_another_window_is_noticed(self):
        page = types.SimpleNamespace(state={"busy": False})

        class Dialog(mock.MagicMock):
            def __await__(self):
                yield from ()
                return False
        with mock.patch.object(quit_module, "ui") as ui, mock.patch.object(quit_module.web_dialogs, "safe_delete"):
            ui.dialog.return_value.__enter__.return_value = Dialog()
            self.assertTrue(asyncio.run(quit_module.Quit(page).may_interrupt()))
            with mock.patch.dict(SHARED_JOBS, transfer=1):
                self.assertFalse(asyncio.run(quit_module.Quit(page).may_interrupt()))


class TableSync(unittest.TestCase):
    def setUp(self):
        self.version = 1
        sheet = types.SimpleNamespace(Name="DCC", shapelist=[], tksheet=types.SimpleNamespace(version=1))
        self.sheet = sheet
        self.wb = types.SimpleNamespace(sheets=[sheet], saved_text=mock.Mock(return_value="{}"))
        self.share = types.SimpleNamespace(lock=threading.Lock(), package=None)
        self.state = {"share": self.share, "busy": False, "shared": None}

        async def io_bound(fn):
            return fn()
        for target, name, value in ((web_table_sync, "run", types.SimpleNamespace(io_bound=io_bound)), (TS, "make_package", mock.Mock(side_effect=lambda *a, **k: object()))):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def refresh(self):
        asyncio.run(web_table_sync.refresh_share(self.state, {"selected": ["DCC"], "name": "PC"}, lambda: self.wb, lambda: []))
        return self.wb.saved_text.call_count

    def test_share_is_only_rebuilt_after_a_change(self):
        """Issue 444"""
        self.assertEqual([self.refresh(), self.refresh()], [1, 1])
        self.sheet.tksheet.version = 2
        self.assertEqual(self.refresh(), 2)

    def test_share_waits_for_a_running_job(self):
        """Issue 427"""
        for key in ("n", "transfer"):
            with mock.patch.dict(SHARED_JOBS, {key: 1}):
                self.assertEqual(self.refresh(), 0)

    def test_failed_import_leaves_the_main_file(self):
        """Issue 433"""
        folder = Path(tempfile.mkdtemp())
        target = folder / "haupt.json"
        target.write_text("gespeicherter Stand", encoding="utf-8")
        with self.assertRaises(Exception):
            web_table_sync.import_checked(folder, target, b'{"Workbookdata": {}}', {"kaputt": 1})
        self.assertEqual(target.read_text(encoding="utf-8"), "gespeicherter Stand")
        self.assertEqual([p.name for p in folder.iterdir()], ["haupt.json"])

    def test_successful_import_replaces_the_main_file(self):
        folder = Path(tempfile.mkdtemp())
        target = folder / "haupt.json"
        target.write_text("alt", encoding="utf-8")
        with mock.patch.object(TS, "import_tables", side_effect=lambda f, path, raw, local_columns: path.write_bytes(b"neu")):
            web_table_sync.import_checked(folder, target, b"jetzt", {})
        self.assertEqual(target.read_bytes(), b"neu")


class Saving(unittest.TestCase):
    def test_compact_file_has_the_same_content(self):
        """Issue 446"""
        folder = tempfile.mkdtemp()
        data = {"a": [1, {"b": "ü"}]}
        texts = []
        for compact in (False, True):
            path = os.path.join(folder, "x.json")
            SF.write_json(path, data, compact=compact)
            texts.append(Path(path).read_text(encoding="utf-8"))
        self.assertEqual([json.loads(t) for t in texts], [data, data])
        self.assertEqual([t.count("\n") > 0 for t in texts], [True, False])


if __name__ == "__main__":
    unittest.main()
