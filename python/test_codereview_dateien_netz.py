# Datei-Version: 1.00 (2026-12-28) - test_codereview_dateien_netz.py
# ----------------------------------------------------------------------------------------------
# Name:           test_codereview_dateien_netz.py
# Path:           test_codereview_dateien_netz.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu (Version 7.06): Issues 421, 431, 432, 434, 435, 447
# ----------------------------------------------------------------------------------------------
"""Dateien, Netz und Einstellungen aus dem Code-Review: Host und Origin, Sperre des Datenordners, Übernahme von Einstellungen, Uploads, Downloads."""
import asyncio
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_dateien_netz_")
os.environ.pop("MLL_ALLOWED_HOSTS", None)
sys.path.insert(0, HERE)

from _web import web_body, web_file_problems, web_hosts, web_instance, web_network
from _web import web_settings_transfer as WST
from headless import headless_safe_file as SF
from headless import headless_tempdir


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(value if isinstance(value, str) else json.dumps(value))


def tree(folder):
    """Inhalt eines Ordners ohne die Übernahme und ihre Sicherungen"""
    result = {}
    for dp, _dn, fn in os.walk(folder):
        for name in fn:
            rel = os.path.relpath(os.path.join(dp, name), folder).replace("\\", "/")
            if not rel.startswith(("settings_import_pending/", "settings_backup_")):
                with open(os.path.join(dp, name), encoding="utf-8") as fh:
                    result[rel] = fh.read()
    return result


class Hosts(unittest.TestCase):
    """Issue 421"""
    def setUp(self):
        web_network.set_allowed_names("")

    def check(self, host, origin=None, kind="http", method="GET"):
        headers = [(b"host", host.encode())] + ([(b"origin", origin.encode())] if origin else [])
        return web_hosts.check({"type": kind, "method": method, "headers": headers})

    def test_names_of_this_computer(self):
        for host in ("localhost:8080", "127.0.0.1:8080", "[::1]:8080", "192.168.1.20:8080", "[fe80::1]:8080", "mobaledlib", "mobaledlib.local:8080", "pc.fritz.box", "MOBALEDLIB.LOCAL."):
            self.assertEqual(self.check(host), "", host)
        for host in ("boese.example:8080", "127.0.0.1.boese.example", "local", "", "[kaputt"):
            self.assertEqual(self.check(host), "" if host == "local" else "host", host)
        self.assertEqual(web_hosts.check({"type": "http", "method": "GET", "headers": []}), "")

    def test_origin_of_websocket_and_post(self):
        for kind, method in (("websocket", None), ("http", "POST")):
            self.assertEqual(self.check("127.0.0.1:8080", "http://127.0.0.1:8080", kind, method), "")
            self.assertEqual(self.check("127.0.0.1:8080", None, kind, method), "")
            for origin in ("https://boese.example", "null", "http://192.168.1.20"):
                self.assertEqual(self.check("127.0.0.1:8080", origin, kind, method), "origin", origin)
        self.assertEqual(self.check("127.0.0.1:8080", "https://boese.example"), "")

    def test_names_from_the_settings(self):
        web_network.set_lan_access(True)
        self.assertEqual(web_network.set_allowed_names("https://Anlage.example.org/, zweite.example.org:443"), ["anlage.example.org", "zweite.example.org"])
        self.assertTrue(web_network.lan_access())
        self.assertEqual(self.check("anlage.example.org"), "")
        self.assertEqual(self.check("127.0.0.1:8080", "https://anlage.example.org", "websocket"), "")
        web_network.set_lan_access(False)
        self.assertEqual(web_network.allowed_names(), ["anlage.example.org", "zweite.example.org"])
        with mock.patch.dict(os.environ, MLL_ALLOWED_HOSTS="dritte.example.org"):
            self.assertEqual(self.check("dritte.example.org"), "")

    def test_middleware_answers(self):
        sent = []

        async def send(message):
            sent.append(message)

        async def inner(scope, receive, send):
            sent.append("durch")
        ware = web_hosts.HostMiddleware(inner)
        for kind, host in (("http", b"boese.example"), ("websocket", b"boese.example"), ("http", b"localhost"), ("lifespan", b"x.example")):
            asyncio.run(ware({"type": kind, "method": "GET", "headers": [(b"host", host)]}, None, send))
        self.assertEqual(sent[0]["status"], 403)
        self.assertIn(b"boese.example", sent[1]["body"])
        self.assertEqual(sent[2:], [{"type": "websocket.close", "code": 1008}, "durch", "durch"])


class DataDirLock(unittest.TestCase):
    """Issue 431"""
    def second(self, folder):
        code = "from _web import web_instance as w; print(w.acquire(8081) is not None, w.acquire_data_dir() is not None)"
        return subprocess.run([sys.executable, "-c", code], cwd=HERE, env=dict(os.environ, MLL_DATA_DIR=folder), capture_output=True, text=True, timeout=60).stdout.split()

    def test_second_program_needs_its_own_folder(self):
        lock = web_instance.acquire_data_dir()
        self.addCleanup(lock.close)
        self.assertEqual(self.second(os.environ["MLL_DATA_DIR"]), ["True", "False"])
        self.assertEqual(self.second(tempfile.mkdtemp()), ["True", "True"])


class Transfer(unittest.TestCase):
    def setUp(self):
        SF.PROBLEMS.clear()
        self.data = tempfile.mkdtemp(prefix="mll_transfer_")
        self.addCleanup(shutil.rmtree, self.data, True)
        self.pending = os.path.join(self.data, WST.PENDING_DIR)
        for name, value in (("MobaLedTest_param.json", "alt"), ("extensions/A/a.txt", "alt"), ("extensions/B/b.txt", "alt"), ("esp32-ota.json", {"passwords": {"alt": "geheim-alt", "beide": "x"}})):
            write(os.path.join(self.data, name), value)
        self.before = tree(self.data)

    def stage(self):
        for name, value in (("MobaLedTest_param.json", "neu"), ("extensions.json", "neu"), ("extensions/A/a.txt", "neu"), ("extensions/A/zwei.txt", "neu")):
            write(os.path.join(self.pending, name), value)

    def failing_copy(self, fail_at):
        real, count = shutil.copy2, [0]

        def copy2(src, dst, **kw):
            if str(src).startswith(self.pending):
                count[0] += 1
                if count[0] == fail_at:
                    raise PermissionError("gesperrt")
            return real(src, dst, **kw)
        return mock.patch.object(WST.shutil, "copy2", copy2)

    def test_failure_restores_everything_and_tries_again(self):
        """Issue 432"""
        self.stage()
        for fail_at in (2, 4):
            with self.failing_copy(fail_at), self.assertLogs(WST.logger, "ERROR"):
                self.assertFalse(WST.apply_pending(self.data))
            self.assertEqual(tree(self.data), self.before)
        texts = web_file_problems.take_texts()
        self.assertEqual(len(texts), 2)
        self.assertIn("gesperrt", texts[0])
        self.assertTrue(WST.apply_pending(self.data))
        after = tree(self.data)
        self.assertEqual({k: v for k, v in after.items() if k != "esp32-ota.json"},
                         {"MobaLedTest_param.json": "neu", "extensions.json": "neu", "extensions/A/a.txt": "neu", "extensions/A/zwei.txt": "neu"})
        self.assertFalse(os.path.exists(self.pending))

    def test_gives_up_after_three_tries(self):
        self.stage()
        for _ in range(WST.MAX_TRIES):
            with self.failing_copy(1), self.assertLogs(WST.logger, "ERROR"):
                WST.apply_pending(self.data)
        self.assertFalse(os.path.exists(self.pending))
        self.assertEqual([p["kind"] for p in SF.take_problems()], ["transfer", "transfer", "transfer_end"])

    def test_passwords_only_on_request(self):
        """Issue 435"""
        write(os.path.join(self.data, "esp32-ota.json"), {"hostname": "alt", "password": "geheim-1", "passwords": {"alt": "geheim-2"}, "mehr": 1})
        for wanted in (False, True):
            data, files = WST.export_zip(self.data, "7.06", with_passwords=wanted)
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                store = json.loads(z.read("esp32-ota.json"))
                content = b"".join(z.read(n) for n in z.namelist())
            self.assertEqual((b"geheim" in content, store["mehr"], "esp32-ota.json" in files), (wanted, 1, True))

    def test_import_keeps_existing_passwords(self):
        write(os.path.join(self.pending, "esp32-ota.json"), {"passwords": {"beide": "neu", "neu": "geheim-neu"}})
        self.assertTrue(WST.apply_pending(self.data))
        self.assertEqual(json.loads(tree(self.data)["esp32-ota.json"])["passwords"], {"alt": "geheim-alt", "beide": "neu", "neu": "geheim-neu"})


class Uploads(unittest.TestCase):
    """Issue 434"""
    def read(self, chunks, length=None):
        taken = []

        class Request:
            headers = {} if length is None else {"content-length": length}

            async def stream(self):
                for chunk in chunks:
                    taken.append(chunk)
                    yield chunk
        return asyncio.run(web_body.read_limited(Request(), 10)), len(taken)

    def test_limit(self):
        self.assertEqual(self.read([b"12345", b"67890"], "10"), (b"1234567890", 2))
        self.assertEqual(self.read([b"x"] * 3, "11"), (None, 0))
        self.assertEqual(self.read([b"x" * 6] * 50), (None, 2))
        self.assertEqual(self.read([b"x"], "abc"), (None, 0))

    def test_dropped_file_expires(self):
        from _web.main import saving
        path = os.path.join(headless_tempdir.new_folder("mll_drop_"), "a.MLL_pgf")
        write(path, "x")
        saving._DROPPED["t"] = path
        saving.discard_dropped("t")
        saving.discard_dropped("t")
        self.assertEqual((os.path.exists(os.path.dirname(path)), saving._DROPPED), (False, {}))


class Downloads(unittest.TestCase):
    """Issue 447"""
    def test_only_own_temporary_folders_are_removed(self):
        path = os.path.join(headless_tempdir.new_folder("mll_log_"), "a.zip")
        write(path, "x")
        other = os.path.join(tempfile.mkdtemp(), "protokoll.log")
        write(other, "x")
        inside = os.path.join(headless_tempdir.run_dir(), "direkt.txt")
        write(inside, "x")
        for name in (path, other, inside):
            headless_tempdir.remove_file_folder(name)
        self.assertEqual([os.path.exists(p) for p in (os.path.dirname(path), other, inside)], [False, True, True])

    def test_address_ends_after_the_dialog(self):
        from nicegui import app
        from _web.main import main_page
        page = main_page.MainPage(mock.Mock(), mock.Mock(), {"busy": False}, "0", HERE, {})
        path = os.path.join(headless_tempdir.new_folder("mll_log_"), "a.zip")
        write(path, "x")

        def routes():
            return sum(1 for r in app.routes if "/_nicegui/auto/static/" in getattr(r, "path", ""))

        async def scenario():
            page.offer_download(path, "a.zip")
            closed = ui.dialog.return_value.props.return_value.__enter__.return_value.on_value_change.call_args.args[0]
            counts = [routes()]
            closed(mock.Mock(value=False))
            await asyncio.sleep(0.05)
            return counts + [routes()]
        before = routes()
        with mock.patch.object(main_page, "ui", mock.MagicMock()) as ui, mock.patch.object(main_page, "KEEP_DOWNLOAD", 0.01):
            self.assertEqual(asyncio.run(scenario()), [before + 1, before])
        self.assertFalse(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
