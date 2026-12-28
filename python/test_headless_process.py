# Datei-Version: 1.00 (2026-12-28) - test_headless_process.py
# ----------------------------------------------------------------------------------------------
# Name:           test_headless_process.py
# Path:           test_headless_process.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu: eine Ausführung für alle Befehle zum Kompilieren und Hochladen (Issue 65, Schritt 1)
# ----------------------------------------------------------------------------------------------
import ast
import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from headless import headless_esp32_ota as OTA
from headless import headless_process as HP
from headless import headless_upload as UP

ROOT = Path(__file__).parent
IMAGE = b"\xe9" + b"\0" * 63


def python(code):
    return [sys.executable, "-c", code]


def cancel_when(condition, cancel=HP.cancel_running):
    """Bricht ab, sobald condition() gilt (höchstens 10 s)"""
    def watch():
        end = time.monotonic() + 10
        while time.monotonic() < end:
            if condition():
                cancel()
                return
            time.sleep(0.02)
    threading.Thread(target=watch, daemon=True).start()


class RunTests(unittest.TestCase):
    def tearDown(self):
        self.assertFalse(HP.busy())

    def test_output_and_return_code(self):
        out = []
        self.assertEqual(HP.run(python("import sys; print('C:/Users/J\\u00fcrgen'); print('Fehler', file=sys.stderr); sys.exit(3)"), out.append), 3)
        self.assertIn("C:/Users/Jürgen", "".join(out))
        self.assertIn("Fehler", "".join(out))

    def test_progress_arrives_before_the_end(self):
        times = []
        HP.run(python("import sys,time\nfor n in (10, 60):\n sys.stderr.write('\\rUploading: %d%%' % n); sys.stderr.flush(); time.sleep(0.6)"),
               lambda text: times.append((time.monotonic(), text)))
        self.assertGreater(time.monotonic() - times[0][0], 0.9)

    def test_secret_split_over_two_writes_is_masked(self):
        out = []
        HP.run(python("import sys,time\nfor t in ('auth=geh', 'eim-lang ok\\n', 'geheim'):\n sys.stdout.write(t); sys.stdout.flush(); time.sleep(0.2)"),
               out.append, secrets=("geheim", "geheim-lang", ""))
        self.assertEqual("".join(out).replace("\r", ""), "auth=******** ok\n********")

    def test_ansi_only_when_wanted(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("PLATFORMIO_FORCE_ANSI", None)
            self.assertEqual(HP.tool_env()["PLATFORMIO_FORCE_ANSI"], "true")
            self.assertNotIn("PLATFORMIO_FORCE_ANSI", HP.tool_env(ansi=False))
            os.environ["PLATFORMIO_FORCE_ANSI"] = "false"
            self.assertEqual(HP.tool_env()["PLATFORMIO_FORCE_ANSI"], "false")

    def test_timeout(self):
        start = time.monotonic()
        with self.assertRaisesRegex(ValueError, "zu lange"):
            HP.run(python("import time; time.sleep(30)"), lambda text: None, timeout=0.5)
        self.assertLess(time.monotonic() - start, 10)

    def test_error_in_report_stops_the_process(self):
        with tempfile.TemporaryDirectory() as folder:
            mark = os.path.join(folder, "fertig")
            with self.assertRaises(RuntimeError):
                HP.run(python("import time; print('x', flush=True); time.sleep(2); open(%r, 'w')" % mark), mock.Mock(side_effect=RuntimeError))
            time.sleep(2.5)
            self.assertFalse(os.path.exists(mark))


class CancelTests(unittest.TestCase):
    def test_nothing_to_cancel(self):
        self.assertFalse(HP.cancel_running())

    def test_child_processes_end_too(self):
        with tempfile.TemporaryDirectory() as folder:
            mark = os.path.join(folder, "kind")
            child = "import time; time.sleep(3); open(%r, 'w')" % mark
            parent = "import subprocess,sys; p = subprocess.Popen([sys.executable, '-c', %r]); print('laeuft', flush=True); p.wait()" % child
            out = []
            cancel_when(lambda: out)
            with self.assertRaisesRegex(ValueError, "abgebrochen"):
                HP.run(python(parent), out.append)
            time.sleep(3.5)
            self.assertFalse(os.path.exists(mark), "der Kindprozess lief weiter")

    def test_no_further_command_after_cancel(self):
        with self.assertRaisesRegex(ValueError, "abgebrochen"), mock.patch.object(HP.subprocess, "Popen") as popen:
            with HP.operation():
                self.assertTrue(HP.cancel_running())                        # zwischen zwei Befehlen
                HP.run(python("pass"), lambda text: None)
        popen.assert_not_called()
        self.assertEqual(HP.run(python("pass"), lambda text: None), 0)      # der nächste Vorgang läuft wieder

    def test_pause_ends_at_once(self):
        start = time.monotonic()
        with self.assertRaisesRegex(ValueError, "abgebrochen"), HP.operation() as job:
            threading.Timer(0.2, HP.cancel_running).start()
            job.wait(20)
        self.assertLess(time.monotonic() - start, 5)

    def test_two_operations_do_not_disturb_each_other(self):
        first, ready, done = [], threading.Event(), threading.Event()

        def other():
            with HP.operation():
                ready.set()
                done.wait(10)
                first.append(HP.run(python("pass"), lambda text: None))
        thread = threading.Thread(target=other)
        thread.start()
        ready.wait(10)
        with self.assertRaises(ValueError), HP.operation() as job:
            HP.cancel_running()                                             # trifft nur den neuesten Vorgang
            job.wait(0)
        done.set()
        thread.join(20)
        self.assertEqual(first, [0])


class UploadTests(unittest.TestCase):
    """headless_esp32_ota.upload mit einem Ersatz für espota"""

    def upload(self, script, report):
        with tempfile.TemporaryDirectory() as folder:
            uploader = Path(folder) / "espota.py"
            uploader.write_text(script, encoding="utf-8")
            with mock.patch.object(OTA, "find_uploader", return_value=[sys.executable, str(uploader)]), \
                    mock.patch("headless.headless_firmware_identity.ensure_target"):
                return OTA.upload("127.0.0.1", "geheim", "firmware.bin", IMAGE, report=report)

    def test_progress_live_and_final_text_short(self):
        out = []
        code, text = self.upload("import sys\nprint(sys.argv)\nfor n in range(0, 101, 10):\n sys.stderr.write('\\rUploading: %d%% ' % n)\nsys.stderr.write('Done...\\r\\n')\n"
                                 "print('Success')", out.append)
        self.assertEqual(code, 0)
        self.assertIn("50%", "".join(out))
        self.assertIn("100% Done...", text)
        self.assertNotIn("50%", text)
        self.assertIn("--progress", text)
        self.assertNotIn("geheim", text + "".join(out))

    def test_cancel_in_the_pause_before_the_next_attempt(self):
        out = []
        cancel_when(lambda: any("(2" in text for text in out))
        start = time.monotonic()
        with mock.patch.object(OTA, "OTA_RETRY_WAIT", 20), self.assertRaisesRegex(ValueError, "abgebrochen"):
            self.upload("print('Error Uploading')\nraise SystemExit(1)", out.append)
        self.assertLess(time.monotonic() - start, 10)


class ShellCommandTests(unittest.TestCase):
    """headless_upload.execute_shell_cmd und terminate_process mit echten Prozessen"""

    def page(self):
        page = UP.UploadMethods()
        self.text = []
        frame = SimpleNamespace(add_text_to_textwindow=lambda text, *a, **k: self.text.append(text), update=lambda: None, delete_text_from_textwindow=lambda: None)
        page.controller = SimpleNamespace(getFramebyName=lambda name: frame, bind=lambda *a: None, showFramebyName=lambda name: None)
        return page

    def test_success_and_failure(self):
        page = self.page()
        self.assertEqual(page.execute_shell_cmd("echo eins&& echo zwei", "Test"), UP.M40.Success)
        self.assertIn("zwei", page.last_output)
        self.assertEqual(page.execute_shell_cmd("exit 3", "Test"), UP.M40.Failure)

    def test_terminate(self):
        page = self.page()
        command = '"%s" -c "import time; print(\'start\', flush=True); time.sleep(30)"' % sys.executable
        cancel_when(lambda: any("start" in text for text in self.text), page.terminate_process)
        start = time.monotonic()
        self.assertEqual(page.execute_shell_cmd(command, "Test"), UP.M40.Failure)
        self.assertLess(time.monotonic() - start, 15)
        self.assertIn("start", page.last_output)
        self.assertNotIn("Exception", "".join(self.text))

    def test_terminate_before_the_second_attempt(self):
        page = self.page()
        with mock.patch.object(UP.HPR, "run", side_effect=lambda command, report, **k: (report("UnknownPackageError"), 1)[1]) as run, \
                mock.patch.object(UP.M09, "Get_Language_Str", side_effect=lambda text: text):
            cancel_when(lambda: any("Zweiter Versuch" in text for text in self.text), page.terminate_process)
            self.assertEqual(page.execute_shell_cmd("pio run", "Test"), UP.M40.Failure)
        self.assertEqual(run.call_count, 1)


class SourceTests(unittest.TestCase):
    def test_only_one_place_reads_a_running_process(self):
        """Neue Upload-Wege benutzen headless_process.run, kein eigenes Popen mit Leseschleife"""
        for name in ("headless/headless_upload.py", "headless/headless_esp32_ota.py", "headless/headless_zugziel.py", "proggen/M08_ARDUINO.py"):
            tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
            self.assertEqual([n.lineno for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "Popen"], [], name)

    def test_messages_are_translated(self):
        from _web import web_i18n
        web_i18n.load_catalog(force=True)
        for text in (HP.CANCELLED, HP.TIMED_OUT):
            for language in range(1, 7):
                with web_i18n.use_language(language):
                    self.assertNotEqual(web_i18n.tr(text), text)


if __name__ == "__main__":
    unittest.main()
