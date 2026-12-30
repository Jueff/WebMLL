# Datei-Version: 1.00 (2026-12-30) - test_update_sicherheit.py
# ----------------------------------------------------------------------------------------------
# Name:           test_update_sicherheit.py
# Path:           test_update_sicherheit.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu (Version 7.26, Issue 527)
# ----------------------------------------------------------------------------------------------
"""Update mit einem vollständigen Release: Abbruch mitten im Schreiben, gesperrte Dateien, beschädigte ZIPs, repair.py und release_tools.verify_zip.
Alles läuft in einem kleinen Projekt in einem eigenen Ordner, nie in der Installation."""
import contextlib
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

import recover
import release_tools
import repair
import userdata
from _web import web_update as wu

HERE = os.path.dirname(os.path.abspath(__file__))
OLD, NEW = "7.25 (2026-12-30)", "7.26 (2026-12-30)"
MANIFEST = release_tools.MANIFEST_NAME


def main_file(version, required):
    return '# Datei-Version: %s - webmobaledlib.py\nREQUIRED_FILES = %r\nVERSION = "%s"\n' % (version[:4], required, version)


def module(version, text="x = 1\n"):
    return "# Datei-Version: %s (2026-12-30) - Test\n%s" % (version, text)


COMMON = {"release_tools.py": module("1.00"), "repair.py": module("1.00"), "b.py": module("1.00")}
OLD_FILES = {**COMMON, "webmobaledlib.py": main_file(OLD, {"_web/a.py": "1.00"}), "recover.py": module("1.00"), "_web/a.py": module("1.00"), "alt.py": module("1.00")}
NEW_FILES = {**COMMON, "webmobaledlib.py": main_file(NEW, {"_web/a.py": "1.01"}), "recover.py": module("1.01"), "_web/a.py": module("1.01"), "neu/c.py": module("1.00")}

# Läuft in einem eigenen Prozess, der beim n-ten Schritt ohne Aufräumen endet (Strom weg, Prozess beendet)
KILLED = """
import os, sys
sys.path.insert(0, sys.argv[1])
from _web import web_update as wu
release, plan = wu.prepare(sys.argv[2], sys.argv[3], sys.argv[4])
def progress(done, todo, _rel):
    if done == int(sys.argv[5]) or (int(sys.argv[5]) < 0 and done == todo):
        os._exit(7)
wu.apply(sys.argv[3], release, plan, progress)
"""


def write_tree(root, files):
    for rel, text in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.project = os.path.join(self.tmp, "installiert", "python")
        self.data = os.path.join(self.tmp, "daten")
        os.makedirs(self.data)
        for patcher in (mock.patch.object(userdata, "path", lambda *parts: os.path.join(self.data, *parts)), mock.patch.dict(os.environ, {"MLL_DATA_DIR": self.data}),
                        mock.patch.object(repair, "MIN_FILES", 3), mock.patch.object(release_tools, "MIN_FILES", 3)):
            patcher.start()
            self.addCleanup(patcher.stop)
        write_tree(self.project, OLD_FILES)
        release_tools.write_manifest(self.project)
        write_tree(self.project, {"eigene.txt": "vom Anwender"})
        self.before = self.state()

    def state(self):
        """Inhalt aller Dateien im Projekt außer Journal und Hinweis"""
        result = {}
        for folder, _dirs, names in os.walk(self.project):
            for name in names:
                if name not in (recover.JOURNAL_NAME, recover.NOTICE_NAME):
                    path = os.path.join(folder, name)
                    with open(path, "rb") as fh:
                        result[os.path.relpath(path, self.project).replace(os.sep, "/")] = fh.read()
        return result

    def make_zip(self, files=None, change=None, drop=()):
        """Vollständiges Release; change und drop verändern das ZIP nach dem Erzeugen der Prüfliste"""
        folder = tempfile.mkdtemp(dir=self.tmp)
        source = os.path.join(folder, "python")
        write_tree(source, files or NEW_FILES)
        release_tools.write_manifest(source)
        for rel in drop:
            os.remove(os.path.join(source, *rel.split("/")))
        write_tree(source, change or {})
        path = os.path.join(folder, "webmobaledlib.zip")
        with contextlib.redirect_stdout(io.StringIO()):
            release_tools.build_zip(source, path)
        return path

    def prepare(self, path=None, version=OLD):
        return wu.prepare(path or self.make_zip(), self.project, version)

    def journal_open(self):
        return os.path.exists(recover.journal_path(self.project))

    def check_new(self):
        self.assertEqual(self.state()["webmobaledlib.py"].decode(), NEW_FILES["webmobaledlib.py"])
        self.assertEqual(release_tools.check_installation(self.project, hashes=True), [])
        self.assertEqual(self.state()["eigene.txt"], b"vom Anwender")
        self.assertFalse(self.journal_open())


class Apply(Base):
    def failed(self, text, **patches):
        release, plan = self.prepare()
        with contextlib.ExitStack() as stack:
            for name, value in patches.items():
                stack.enter_context(mock.patch.object(wu.os, name, value))
            with self.assertRaises(wu.UpdateError) as caught:
                wu.apply(self.project, release, plan)
        self.assertIn(text, str(caught.exception))
        self.assertEqual(self.state(), self.before)
        self.assertFalse(self.journal_open())

    def test_success(self):
        release, plan = self.prepare()
        self.assertEqual((plan.new, plan.delete), (["neu/c.py"], ["alt.py"]))
        result = wu.apply(self.project, release, plan)
        self.check_new()
        self.assertNotIn("alt.py", self.state())
        self.assertEqual(result.written[-3:], [r for r in recover.LAST_FILES])                    # das Programm selbst kommt zuletzt

    def test_locked_file(self):
        """Windows: eine Datei ist gesperrt, das Ersetzen scheitert. Geprüft für eine Datei am Anfang und für webmobaledlib.py am Schluss"""
        real = os.replace
        for locked in ("a.py", "webmobaledlib.py"):
            calls = []

            def replace(source, target, locked=locked, calls=calls):
                if os.path.basename(target) == locked and not calls:                             # nur das Schreiben, nicht das Zurücksetzen
                    calls.append(target)
                    raise PermissionError(13, "Zugriff verweigert")
                return real(source, target)
            with self.subTest(locked):
                self.failed("wiederhergestellt", replace=replace)
                self.assertTrue(calls)

    def test_locked_delete(self):
        real = os.remove

        def remove(path, *args, **kwargs):
            if os.path.basename(path) == "alt.py":
                raise PermissionError(13, "Zugriff verweigert")
            return real(path, *args, **kwargs)
        self.failed("alt.py", remove=remove)

    def test_content_changes_while_writing(self):
        release, plan = self.prepare()
        release.hashes["_web/a.py"] = "0" * 64
        with self.assertRaises(wu.UpdateError) as caught:
            wu.apply(self.project, release, plan)
        self.assertIn("Prüfsumme", str(caught.exception))
        self.assertEqual(self.state(), self.before)

    def test_syntax_error_in_release(self):
        release, plan = self.prepare(self.make_zip({**NEW_FILES, "_web/a.py": "def kaputt(:\n"}))
        with self.assertRaises(wu.UpdateError) as caught:
            wu.apply(self.project, release, plan)
        self.assertIn("_web/a.py", str(caught.exception))
        self.assertEqual(self.state(), self.before)
        self.assertFalse(self.journal_open())

    def test_confirmations(self):
        """Ältere Version und viele Löschungen nur mit ausdrücklicher Bestätigung"""
        release, plan = self.prepare(version="7.30 (2027-01-05)")
        self.assertTrue(plan.downgrade)
        with self.assertRaises(wu.UpdateError):
            wu.apply(self.project, release, plan)
        self.assertEqual(self.state(), self.before)
        release, plan = self.prepare()
        with mock.patch.object(wu, "MAX_DELETE", 0):
            with self.assertRaises(wu.UpdateError):
                wu.apply(self.project, release, plan)
            self.assertEqual(self.state(), self.before)
            wu.apply(self.project, release, plan, allow_many_delete=True)
        self.check_new()

    def test_damaged_zip_is_refused(self):
        for title, path in (("Inhalt", self.make_zip(change={"b.py": "# anders\n"})), ("fehlt", self.make_zip(drop=["b.py"])), ("zusätzlich", self.make_zip(change={"mehr.py": "x = 1\n"}))):
            with self.subTest(title), self.assertRaises(wu.UpdateError):
                self.prepare(path)
        self.assertEqual(self.state(), self.before)


class Interrupted(Base):
    """Der Prozess endet mitten im Update, beim nächsten Start räumt recover.py auf"""

    def kill_at(self, step):
        env = {**os.environ, "MLL_DATA_DIR": self.data}
        done = subprocess.run([sys.executable, "-c", KILLED, HERE, self.make_zip(), self.project, OLD, str(step)], env=env, cwd=HERE, capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 7, done.stderr)
        self.assertTrue(self.journal_open())
        self.assertNotEqual(self.state(), self.before)

    def test_killed_then_recovered(self):
        for step in (1, 3, -1):                                                                  # nach der ersten Datei, nach dem Löschen, nach der letzten Datei
            with self.subTest(step):
                self.kill_at(step)
                self.assertTrue(recover.recover_if_needed(self.project))
                self.assertEqual(self.state(), self.before)
                self.assertFalse(self.journal_open())
                notice = recover.read_notice(self.project)
                self.assertEqual((notice["kind"], notice["version_old"], notice["version_new"]), ("rolled_back", OLD, NEW))
                self.assertFalse(recover.recover_if_needed(self.project))                        # beim zweiten Start ist nichts mehr zu tun

    def test_backup_missing(self):
        self.kill_at(-1)
        shutil.rmtree(os.path.join(self.data, "update_backup"))
        recover.recover_if_needed(self.project)
        self.assertEqual(recover.read_notice(self.project)["kind"], "failed")
        self.assertEqual(recover.read_journal(self.project)["state"], "failed")
        self.assertFalse(recover.recover_if_needed(self.project))                                # kein Neustart in einer Schleife
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(recover.main(["recover.py", self.project]), 1)
        self.assertIn("repair.py", out.getvalue())

    def test_recover_by_hand(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(recover.main(["recover.py", self.project]), 0)
            self.kill_at(1)
            self.assertEqual(recover.main(["recover.py", self.project]), 0)
        self.assertEqual(self.state(), self.before)

    def test_repair_after_failed_rollback(self):
        self.kill_at(3)
        shutil.rmtree(os.path.join(self.data, "update_backup"))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = repair.main(["--project", self.project, "--zip", self.make_zip(), "--offline", "--yes"])
        self.assertEqual(code, 0, out.getvalue())
        self.check_new()


class Repair(Base):
    def repair(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = repair.main(["--project", self.project, "--offline", "--yes", *args])
        return code, out.getvalue()

    def damage(self):
        os.remove(os.path.join(self.project, "b.py"))
        write_tree(self.project, {"_web/a.py": "# halb geschrieben"})

    def test_nothing_to_do(self):
        self.assertEqual(self.repair()[0], 0)
        self.assertEqual(self.state(), self.before)

    def test_check_only(self):
        self.damage()
        damaged = self.state()
        code, out = self.repair("--check-only", "--zip", self.make_zip(OLD_FILES))
        self.assertEqual(code, 1)
        self.assertIn("fehlt: b.py", out)
        self.assertIn("weicht ab: _web/a.py", out)
        self.assertEqual(self.state(), damaged)

    def test_same_version(self):
        self.damage()
        code, out = self.repair("--zip", self.make_zip(OLD_FILES))
        self.assertEqual(code, 0, out)
        now = self.state()
        self.assertEqual({k: v for k, v in now.items() if k != MANIFEST}, {k: v for k, v in self.before.items() if k != MANIFEST})
        self.assertEqual(recover.read_notice(self.project)["kind"], "repaired")

    def test_release_cache(self):
        """Ohne Internet nimmt repair.py das zuletzt eingespielte Release aus dem Zwischenspeicher"""
        release, plan = self.prepare()
        wu.apply(self.project, release, plan)
        self.damage()
        code, out = self.repair()
        self.assertEqual(code, 0, out)
        self.check_new()

    def test_bad_or_older_zip(self):
        self.damage()
        damaged = self.state()
        older = self.make_zip({**OLD_FILES, "webmobaledlib.py": main_file("7.10 (2026-12-29)", {})})
        for path in (self.make_zip(OLD_FILES, change={"b.py": "# anders\n"}), self.make_zip(OLD_FILES, drop=["b.py"]), older, os.path.join(self.tmp, "fehlt.zip")):
            with self.subTest(path):
                self.assertEqual(self.repair("--zip", path)[0], 1)
                self.assertEqual(self.state(), damaged)


class VerifyZip(Base):
    def errors(self, path):
        return " ".join(release_tools.verify_zip(path).errors)

    def test_good(self):
        self.assertEqual(self.errors(self.make_zip()), "")

    def test_problems(self):
        for text, path in (("Inhalt weicht", self.make_zip(change={"b.py": "# anders\n"})), ("Fehlt im ZIP", self.make_zip(drop=["b.py"])),
                           ("Nicht in der Pruefliste", self.make_zip(change={"mehr.py": "x = 1\n"})), ("Zu alte Datei", self.make_zip({**NEW_FILES, "_web/a.py": module("1.00")})),
                           ("Syntaxfehler", self.make_zip({**NEW_FILES, "_web/a.py": module("1.01", "def x(:\n")})), ("repair.py fehlt", self.make_zip({k: v for k, v in NEW_FILES.items() if k != "repair.py"})),
                           ("gibt es nicht", os.path.join(self.tmp, "fehlt.zip"))):
            with self.subTest(text):
                self.assertIn(text, self.errors(path))

    def test_damaged_and_outside(self):
        path = self.make_zip()
        with open(path, "rb") as fh:
            data = fh.read()
        with zipfile.ZipFile(path) as zf:
            info = zf.getinfo("python/b.py")
            start = info.header_offset + 30 + len(info.filename) + 2
        broken = path + ".kaputt.zip"
        with open(broken, "wb") as fh:
            fh.write(data[:start] + bytes([data[start] ^ 0xFF]) + data[start + 1:])
        self.assertIn("Beschaedigte Datei", self.errors(broken))
        with zipfile.ZipFile(path, "a") as zf:
            zf.writestr("python/../../aussen.py", "x")
        self.assertIn("Unzulaessiger Pfad", self.errors(path))


if __name__ == "__main__":
    unittest.main()
