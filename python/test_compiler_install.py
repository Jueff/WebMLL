# Datei-Version: 1.00 (2026-12-13) - test_compiler_install.py
# Tests fuer simulator_linux/compiler_install.py: Suche, Download mit Pruefsumme (lokaler Server, kein Internet), sicheres Entpacken.
import hashlib
import http.server
import os
import sys
import tempfile
import threading
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import simulator_linux.compiler_install as CI


def _make_zip(path, members):
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class TestFindInFolder(unittest.TestCase):
    def test_finds_gxx_in_bin(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "mingw64", "bin"))
            open(os.path.join(tmp, "mingw64", "bin", CI._gxx_name()), "w").close()
            found = CI.find_in_folder(tmp)
            self.assertTrue(found.endswith(os.path.join("bin", CI._gxx_name())))

    def test_missing_returns_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(CI.find_in_folder(tmp))
            self.assertIsNone(CI.find_in_folder(os.path.join(tmp, "gibt-es-nicht")))


class TestDownload(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.payload = b"x" * 5000
        with open(os.path.join(self.dir, "pkg.zip"), "wb") as fh:
            fh.write(self.payload)
        self.sha = hashlib.sha256(self.payload).hexdigest()
        handler = lambda *a, **k: _Quiet(*a, directory=self.dir, **k)  # noqa: E731
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d/pkg.zip" % self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def test_ok_with_matching_checksum(self):
        dest = os.path.join(self.dir, "out.zip")
        CI.download(self.url, dest, len(self.payload), self.sha)
        self.assertTrue(os.path.isfile(dest))
        self.assertFalse(os.path.exists(dest + ".part"))

    def test_wrong_checksum_is_rejected_and_nothing_kept(self):
        dest = os.path.join(self.dir, "out.zip")
        with self.assertRaises(CI.InstallError):
            CI.download(self.url, dest, len(self.payload), "0" * 64)
        self.assertFalse(os.path.exists(dest))
        self.assertFalse(os.path.exists(dest + ".part"))

    def test_wrong_size_is_rejected(self):
        dest = os.path.join(self.dir, "out.zip")
        with self.assertRaises(CI.InstallError):
            CI.download(self.url, dest, len(self.payload) + 1, self.sha)
        self.assertFalse(os.path.exists(dest))


class TestExtract(unittest.TestCase):
    def test_normal_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            z = os.path.join(tmp, "a.zip")
            _make_zip(z, {"mingw64/bin/g++": "x", "mingw64/lib/a.a": "y"})
            CI.extract_zip(z, os.path.join(tmp, "out"))
            self.assertTrue(os.path.isfile(os.path.join(tmp, "out", "mingw64", "bin", "g++")))

    def test_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            z = os.path.join(tmp, "evil.zip")
            _make_zip(z, {"../evil.txt": "x"})
            with self.assertRaises(CI.InstallError):
                CI.extract_zip(z, os.path.join(tmp, "out"))
            self.assertFalse(os.path.exists(os.path.join(tmp, "evil.txt")))

    def test_absolute_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            z = os.path.join(tmp, "abs.zip")
            _make_zip(z, {"/etc/x": "x"})
            with self.assertRaises(CI.InstallError):
                CI.extract_zip(z, os.path.join(tmp, "out"))


class TestInstall(unittest.TestCase):
    def test_install_downloads_checks_and_extracts(self):
        with tempfile.TemporaryDirectory() as srv, tempfile.TemporaryDirectory() as programdata:
            zip_path = os.path.join(srv, "pkg.zip")
            _make_zip(zip_path, {"mingw64/bin/" + CI._gxx_name(): "x"})
            size = os.path.getsize(zip_path)
            with open(zip_path, "rb") as fh:
                sha = hashlib.sha256(fh.read()).hexdigest()
            handler = lambda *a, **k: _Quiet(*a, directory=srv, **k)  # noqa: E731
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            url = "http://127.0.0.1:%d/pkg.zip" % server.server_address[1]
            fake = {"win64": {"file": "pkg.zip", "size": size, "sha256": sha, "dir": "winlibs-x64"}}
            try:
                with mock.patch.dict(CI.DOWNLOADS, fake, clear=False), \
                     mock.patch.dict(os.environ, {"PROGRAMDATA": programdata}):
                    gxx = CI.install("win64", url=url, verify=lambda p: True)
            finally:
                server.shutdown()
                server.server_close()
            self.assertTrue(gxx.endswith(os.path.join("bin", CI._gxx_name())))
            self.assertTrue(os.path.isfile(gxx))
            self.assertFalse(os.path.exists(os.path.join(programdata, "MobaLedLibStudio", "compiler", "pkg.zip")))

    def test_install_without_download_for_linux(self):
        with self.assertRaises(CI.InstallError):
            CI.install("other")


class TestFindCompilerBeforeDownload(unittest.TestCase):
    def test_path_compiler_is_used_first(self):
        with mock.patch.object(CI.shutil, "which", return_value="/usr/bin/g++"), \
             mock.patch.object(CI, "check_compiler", return_value=True), \
             mock.patch.object(CI, "known_folders", return_value=["X"]):
            self.assertEqual(CI.find_compiler("win64"), "/usr/bin/g++")

    def test_known_folder_used_when_not_in_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, CI._gxx_name()), "w").close()
            with mock.patch.object(CI.shutil, "which", return_value=None), \
                 mock.patch.object(CI, "known_folders", return_value=[tmp]), \
                 mock.patch.object(CI, "installed_path", return_value=None), \
                 mock.patch.object(CI, "remembered_path", return_value=None), \
                 mock.patch.object(CI, "check_compiler", return_value=True):
                self.assertEqual(CI.find_compiler("win64"), os.path.join(tmp, CI._gxx_name()))

    def test_broken_compiler_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, CI._gxx_name()), "w").close()
            with mock.patch.object(CI.shutil, "which", return_value="/broken/g++"), \
                 mock.patch.object(CI, "known_folders", return_value=[tmp]), \
                 mock.patch.object(CI, "installed_path", return_value=None), \
                 mock.patch.object(CI, "remembered_path", return_value=None), \
                 mock.patch.object(CI, "check_compiler", side_effect=lambda p: p != "/broken/g++"):
                self.assertEqual(CI.find_compiler("win64"), os.path.join(tmp, CI._gxx_name()))

    def test_nothing_found_returns_none(self):
        with mock.patch.object(CI.shutil, "which", return_value=None), \
             mock.patch.object(CI, "known_folders", return_value=[]), \
             mock.patch.object(CI, "installed_path", return_value=None):
            self.assertIsNone(CI.find_compiler("win64"))

    def test_python_is_not_a_compiler(self):
        self.assertFalse(CI.check_compiler(sys.executable))


class TestRememberedPath(unittest.TestCase):
    def test_roundtrip_and_find(self):
        with tempfile.TemporaryDirectory() as pd:
            with mock.patch.dict(os.environ, {"PROGRAMDATA": pd}):
                self.assertIsNone(CI.remembered_path())
                CI.remember_path("C:/tools/g++.exe")
                self.assertEqual(CI.remembered_path(), "C:/tools/g++.exe")
                with mock.patch.object(CI.shutil, "which", return_value=None), \
                     mock.patch.object(CI, "known_folders", return_value=[]), \
                     mock.patch.object(CI, "installed_path", return_value=None), \
                     mock.patch.object(CI, "check_compiler", side_effect=lambda p: p == "C:/tools/g++.exe"):
                    self.assertEqual(CI.find_compiler("win64"), "C:/tools/g++.exe")

    def test_non_ascii_path_is_refused(self):
        with tempfile.TemporaryDirectory() as pd, mock.patch.dict(os.environ, {"PROGRAMDATA": pd}):
            with self.assertRaises(CI.InstallError):
                CI.remember_path("C:/Users/Jürgen/g++.exe")


class TestRootAndHint(unittest.TestCase):
    def test_umlaut_path_is_refused(self):
        with mock.patch.dict(os.environ, {"PROGRAMDATA": "C:\\Users\\Jürgen\\data"}):
            with self.assertRaises(CI.InstallError):
                CI.compiler_root()

    def test_hint_is_text(self):
        self.assertTrue(CI.install_hint())


class TestPickDialogEncoding(unittest.TestCase):  # v1.00: Umlaut im gewaehlten Pfad
    def test_dialog_output_is_read_as_utf8(self):
        done = mock.Mock(stdout="C:/Users/Jürgen/tools/g++.exe\n")
        with mock.patch.object(CI.subprocess, "run", return_value=done) as run:
            self.assertEqual(CI.pick_path_dialog(), "C:/Users/Jürgen/tools/g++.exe")
        self.assertEqual(run.call_args.kwargs.get("encoding"), "utf-8")
        self.assertNotIn("text", run.call_args.kwargs)


class TestUnblock(unittest.TestCase):  # v1.00: Internetmarkierung entfernen
    def test_missing_mark_is_no_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "archiv.zip")
            open(p, "w").close()
            CI.unblock(p)  # ohne Zone.Identifier darf nichts passieren
            self.assertTrue(os.path.isfile(p))

    def test_missing_file_is_no_error(self):
        CI.unblock(os.path.join(tempfile.gettempdir(), "gibt_es_nicht_webmll.zip"))


if __name__ == "__main__":
    unittest.main()
