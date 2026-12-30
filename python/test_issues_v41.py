# Datei-Version: 1.03 (2026-12-30) - test_issues_v41.py
# ----------------------------------------------------------------------------------------------
# Name:           test_issues_v41.py
# Path:           test_issues_v41.py
# Version:        1.03
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-30  Version 7.26 (Issue 538): feste Stände und Gruppe der seriellen Anschlüsse. Zeilen mit '# v1.03'
#   1.02  2026-12-30  Version 7.25 (Issues 498, 530, 534, 537): Download-Fehler, Kommazahlen, LM-Ausgang, Kachel Uno, Zugzielanzeiger, Neustart nach dem Update
#   1.01  2026-12-30  Version 7.24 (Issue 531): Abriss beim Senden, Verbinden während des Hochladens, Testseiten nach einem Abriss
#   1.00  2026-12-30  Neu: Punkte aus dem Code-Review vom 29.12. für V4.1.0 (Issues 498, 530, 531, 532, 534, 537, 538)
# ----------------------------------------------------------------------------------------------
"""Korrekturen aus dem Code-Review, die für V4.1.0 ausgewählt sind"""
import asyncio
import copy
import os
import pathlib
import re  # v1.03
import subprocess  # v1.03
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_issues_v41_")

from ExcelAPI.headless_sheet import HeadlessSheet
import proggen.M08_ARDUINO as M08
from _web import web_serial, web_shared_jobs, web_startpage
from _web.forms import macro_params, pattern_params
from _web.main import saving, tab_pages, update
from headless import headless_certs, headless_esp32_ota, headless_process
from headless import headless_pio  # v1.03
from headless import headless_zugziel_stations as zugziel_stations
from mlpyproggen.configfile import ConfigFile


class MoveRows(unittest.TestCase):
    """Issue 532: alles, was zu einer Zeile gehört, wandert beim Verschieben mit"""

    def sheet(self):
        s = HeadlessSheet(data=[["a"], ["b"], ["c"], ["d"]])
        s.set_manual_color(0, 0, "#ff0000")
        s.highlight(0, bg="blue")
        s.row_height(0, 40)
        s.hide_rows(1)
        return s

    def test_down_and_back(self):
        s = self.sheet()
        s.move_rows(3, [0])
        self.assertEqual([r[0] for r in s.data], ["b", "c", "d", "a"])
        self.assertEqual((set(s._cell_hl), set(s._row_hl), s._manual_cells), ({(3, 0)}, {3}, {(3, 0)}))
        self.assertEqual(s.data_row_heights(), {3: 40})
        self.assertEqual(s.displayed_rows, [1, 2, 3])       # "b" bleibt ausgeblendet
        s.move_rows(0, [3])
        self.assertEqual([r[0] for r in s.data], ["a", "b", "c", "d"])
        self.assertEqual((set(s._cell_hl), s.displayed_rows), ({(0, 0)}, [0, 2, 3]))

    def test_colour_follows_its_row(self):
        for target in range(4):
            for rows in ([0], [1], [2], [0, 1], [1, 2], [2, 3]):
                if target in rows:
                    continue
                s = HeadlessSheet(data=[["a"], ["b"], ["c"], ["d"]])
                for r, name in enumerate("abcd"):
                    s.set_manual_color(r, 0, name)
                s.move_rows(target, rows)
                self.assertEqual([s._cell_hl[(r, 0)].bg for r in range(4)], [r[0] for r in s.data], (target, rows))


class Settings(unittest.TestCase):
    """Issue 532 (3.9): Fehler beim Schreiben der Einstellungen"""

    def config(self):
        c = ConfigFile.__new__(ConfigFile)
        c.filepath, c.data = os.path.join(os.environ["MLL_DATA_DIR"], "gibt", "es", "nicht.json"), {"a": 1}
        return c

    def test_strict_raises(self):
        self.config().save()
        with self.assertRaises(OSError):
            self.config().save(strict=True)

    def test_quit_reports_and_still_saves_the_tables(self):
        import ExcelAPI.XLA_Application as P01
        from headless.headless_app_controller import HeadlessAppController as C
        book = mock.Mock(workbookfilename="x.json")
        ctrl = mock.Mock(ConfigData=self.config(), ParamData=mock.Mock(data={"a": 1}))
        ctrl.is_connection_open.return_value = False
        ctrl.SaveConfigData = lambda strict=False: C.SaveConfigData(ctrl, strict)
        ctrl.SaveParamData = lambda strict=False: C.SaveParamData(ctrl, strict)
        with mock.patch.object(P01, "Workbooks", [book]), self.assertRaises(OSError):
            C.shutdown_program(ctrl, save=True)
        book.Save.assert_called_once_with(filename="x.json")
        ctrl.ParamData.save.assert_called_once_with(True)


class RestorePatterns(unittest.TestCase):
    """Issue 532 (3.10): „Wiederherstellen“ darf den gespeicherten Stand der Muster nicht endgültig ersetzen"""

    def setUp(self):
        self.dir = tempfile.mkdtemp(dir=os.environ["MLL_DATA_DIR"])
        ctrl = types.SimpleNamespace(data_dir=self.dir, tempworkbookFilname="T")
        self.area = saving.Saving(types.SimpleNamespace(ctrl=ctrl))
        self.area.other_workbooks = lambda: []
        self.main = self.area.workbook_file("PatternWorkbook")
        self.base = os.path.splitext(self.main)[0]
        self.write(self.main, "gespeichert")
        self.write(self.base + ".autosave.json", "gesichert")
        self.area.restore_others(".autosave.json")

    def write(self, path, text):
        with open(path, "w", encoding="utf8") as fh:
            fh.write(text)

    def read(self, path):
        with open(path, encoding="utf8") as fh:
            return fh.read()

    def test_quit_without_saving_brings_the_saved_state_back(self):
        self.assertEqual(self.read(self.main), "gesichert")
        self.area.back_before_restore()
        self.assertEqual(self.read(self.main), "gespeichert")
        self.assertEqual(self.read(self.base + ".discarded.json"), "gesichert")
        self.assertEqual(len(os.listdir(self.dir)), 2)

    def test_saving_ends_it(self):
        self.area.forget_before_restore()
        self.assertEqual(os.listdir(self.dir), [os.path.basename(self.main)])

    def test_second_restore_keeps_the_saved_state(self):
        self.write(self.base + ".autosave.json", "neuer")
        self.area.restore_others(".autosave.json")
        self.assertEqual(self.read(self.main), "neuer")
        self.area.back_before_restore()
        self.assertEqual(self.read(self.main), "gespeichert")


class UndoKeepsLaterChanges(unittest.TestCase):
    """Issue 532 (3.8): Zeilenbefehl, danach eine Änderung ohne eigenen Schritt (Makro-Dialog), dann Strg+Z"""

    def setUp(self):
        from _web.main import editing
        self.sheet = types.SimpleNamespace(Name="DCC", tksheet=types.SimpleNamespace(data=[["a", "", 1], ["b", "", 2]]))
        self.sheet.getData = lambda: {"TKSHEET_data": self.sheet.tksheet.data}
        self.page = mock.MagicMock()
        self.page.state = {"ws": self.sheet, "busy": False}
        self.page.columns.readonly_columns.return_value = {1, 2}
        self.page.columns.enable_column.return_value = 1

        async def run_in_worker(func):
            return func()
        self.page.run_in_worker = run_in_worker
        self.area = editing.Editing(self.page)
        self.area.first_data_row0 = lambda: 0
        self.area.refresh_icons_after_paste = mock.AsyncMock()
        self.area.sheet_restore = lambda ws, snap: setattr(ws.tksheet, "data", copy.deepcopy(snap["TKSHEET_data"]))
        self.stuck = False

        async def write_cells(items, **_kw):
            for (r, c), v in items:
                if not self.stuck:
                    self.sheet.tksheet.data[r][c] = v
            return True
        self.area.write_cells = write_cells
        patcher = mock.patch.object(editing, "ui")
        self.ui = patcher.start()
        self.addCleanup(patcher.stop)
        before = self.area.sheet_snapshot(self.sheet)
        self.sheet.tksheet.data.insert(1, ["neu", "", 5])
        self.area.sheet_record(self.sheet, before, "Zeile eingefügt")

    def step(self, redo=False):
        asyncio.run(self.area.op_undo_redo(redo))
        return [row[:2] for row in self.sheet.tksheet.data]

    def test_change_is_its_own_step(self):
        self.sheet.tksheet.data[0][0] = "Makro"
        self.sheet.tksheet.data[2][1] = "x"                 # Haken Aktiv
        self.sheet.tksheet.data[2][2] = 99                  # berechnet: zählt nicht
        self.assertEqual(self.step(), [["a", ""], ["neu", ""], ["b", ""]])
        self.assertEqual(self.step(), [["a", ""], ["b", ""]])
        self.assertEqual(self.step(True), [["a", ""], ["neu", ""], ["b", ""]])
        self.assertEqual(self.step(True), [["Makro", ""], ["neu", ""], ["b", "x"]])

    def test_without_later_change(self):
        self.assertEqual(self.step(), [["a", ""], ["b", ""]])

    def test_change_after_undo_ends_redo(self):
        self.step()
        self.sheet.tksheet.data[0][0] = "Makro"
        self.assertEqual(self.step(True), [["Makro", ""], ["b", ""]])
        self.assertEqual(self.area.undo_stack(self.sheet)["redo"], [])

    def test_what_cannot_be_taken_back_does_not_block(self):
        self.sheet.tksheet.data[0][0] = "Makro"
        self.stuck = True
        self.step()
        self.assertEqual(self.step(), [["a", ""], ["b", ""]])


class Hotkeys(unittest.TestCase):
    """Issue 537 (8.3): Strg+Z ändert die Tabelle nur, wenn sie zu sehen ist"""

    def test_undo_only_in_the_program_generator(self):
        page = mock.MagicMock()
        page.editing.op_undo_redo = mock.AsyncMock()
        area = saving.Saving(page)
        for tab, op, calls in (("farb", "undo", 0), ("patt", "redo", 0), ("pg", "undo", 1), ("pg", "redo", 2)):
            page.tabs.value = tab
            asyncio.run(area.on_hotkey(types.SimpleNamespace(args={"op": op})))
            self.assertEqual(page.editing.op_undo_redo.call_count, calls, (tab, op))


class Link(web_serial.SerialMixin):
    """Programmverbindung ohne Hardware"""

    def __init__(self):
        self._serial_init()
        self.watched, self.connects = [], []

    def getConfigData(self, key):
        return ""

    def set_connectstatusmessage(self, text, fg="black"):
        pass

    def _start_reconnect_watch(self, port, monitor):
        self.watched.append(port)

    def connect(self, port=None, wlan=None):
        self.connects.append(port)
        return True


class BrokenPort:
    """USB abgezogen: Schreiben scheitert"""
    portstr, dtr, rts, in_waiting = "COM7", False, False, 0

    def __init__(self):
        self.is_open = True

    def write(self, data):
        raise OSError("Gerät ist weg")

    def flush(self):
        pass

    def close(self):
        self.is_open = False


class LostWhileSending(unittest.TestCase):
    """Issue 531, 2.3"""

    def link(self, connecting=False):
        link = Link()
        link.arduino, link.ARDUINO_current_portname, link.connecting = BrokenPort(), "COM7", connecting
        link.send_to_ARDUINO("#X\r\n", repeat=1)
        end = time.monotonic() + 5
        while link._tx_pending() and time.monotonic() < end:
            time.sleep(0.01)
        self.assertFalse(link._tx_pending())
        self.addCleanup(link._tx_queue.put, None)
        return link

    def test_reported_and_reconnects(self):
        link = self.link()
        self.assertEqual(link.lost_port, "COM7")
        self.assertEqual(link.watched, ["COM7"])
        self.assertIsNone(link.arduino)
        self.assertEqual(link.connect_status[1], "red")

    def test_not_while_connecting(self):
        link = self.link(connecting=True)
        self.assertEqual(link.watched, [])

    def test_reported_once(self):
        link = Link()
        port = link.arduino = BrokenPort()
        link._connection_lost(port)
        link._connection_lost(port)
        self.assertEqual(len(link.watched), 1)


class NoConnectWhileUploading(unittest.TestCase):
    """Issue 531, 2.7"""

    def test_connect_if_not_connected(self):
        link = Link()
        with mock.patch.dict(web_shared_jobs.SHARED_JOBS, {"transfer": 1}):
            self.assertFalse(link.connect_if_not_connected())
        self.assertEqual(link.connects, [])
        with mock.patch.dict(web_shared_jobs.SHARED_JOBS, {"n": 1}):      # der eigene Befehl zählt nicht
            self.assertTrue(link.connect_if_not_connected())

    def test_running_command_counts(self):
        seen = []
        self.assertFalse(web_shared_jobs.upload_running())
        headless_process.run([sys.executable, "-c", "print('x')"], lambda _t: seen.append(web_shared_jobs.upload_running()), job=headless_process.Job())
        self.assertTrue(seen and all(seen))
        self.assertFalse(web_shared_jobs.upload_running())


class TestPagesFollowTheBrowser(unittest.TestCase):
    """Issue 531, 2.8"""

    def setUp(self):
        self.calls, self.closed, self.back = [], [], []
        page = types.SimpleNamespace(page_closed=lambda: self.calls.append("aus"), on_connected=lambda: self.calls.append("an"))
        self.client = types.SimpleNamespace(has_socket_connection=False, on_disconnect=self.closed.append, on_connect=self.back.append)
        self.tabs = types.SimpleNamespace(value="servo1")
        pages = types.SimpleNamespace(page=types.SimpleNamespace(state={"servo1": page}, tabs=self.tabs))
        tab_pages.TabPages._follow_browser(pages, self.client, "servo1")

    def test_goes_on_after_a_short_break(self):
        self.closed[0]()
        self.back[0]()
        self.back[0]()
        self.assertEqual(self.calls, ["aus", "an"])

    def test_other_tab_stays_off(self):
        self.closed[0]()
        self.tabs.value = "pg"
        self.back[0]()
        self.assertEqual(self.calls, ["aus"])

    def test_new_link_before_the_old_one_ends(self):
        self.client.has_socket_connection = True
        self.closed[0]()
        self.assertEqual(self.calls, [])


class DownloadFailed(unittest.TestCase):
    """Issue 498"""
    OUTPUT = "Processing nano\nPlatform Manager: Installing atmelavr\nHTTPClientError:\n"

    def setUp(self):
        patcher = mock.patch.dict(headless_process.EXTRA_ENV, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.env = {k: v for k, v in os.environ.items() if k not in headless_certs.USER_KEYS}

    def test_own_message(self):
        with mock.patch.object(M08.P01, "MsgBox") as box, mock.patch.object(M08.M09, "Get_Language_Str", side_effect=lambda text: text):
            M08.Show_Build_Failed(self.OUTPUT)
            self.assertIn("herunterladen", box.call_args.args[0])
            M08.Show_Build_Failed(self.OUTPUT + "src/x.ino:3:1: error: foo\n")
            self.assertNotIn("herunterladen", box.call_args.args[0])

    def windows(self, env=None):
        certs = [(b"root", "x509_asn", True), (b"mail", "x509_asn", {"1.3.6.1.5.5.7.3.4"}), (b"pkcs", "pkcs_7_asn", True)]
        system = types.SimpleNamespace(name="nt", environ=self.env if env is None else env, path=os.path)
        with mock.patch.object(headless_certs, "os", system), mock.patch.object(headless_certs, "_certifi_file", return_value=None), \
                mock.patch.object(headless_certs.ssl, "enum_certificates", return_value=certs, create=True):
            return headless_certs.use_windows_store(self.OUTPUT)

    def test_windows_certificates_once(self):
        self.assertTrue(self.windows())
        path = headless_process.tool_env(base={})["REQUESTS_CA_BUNDLE"]
        with open(path) as fp:
            self.assertEqual(fp.read().count("BEGIN CERTIFICATE"), 1)
        self.assertEqual(headless_process.tool_env(base={"REQUESTS_CA_BUNDLE": "eigene"})["REQUESTS_CA_BUNDLE"], "eigene")
        self.assertFalse(self.windows())

    def test_setting_of_the_user_and_other_systems(self):
        self.assertFalse(self.windows({"REQUESTS_CA_BUNDLE": "eigene"}))
        with mock.patch.object(headless_certs, "os", types.SimpleNamespace(name="posix", environ={})):
            self.assertFalse(headless_certs.use_windows_store(self.OUTPUT))

    def test_second_attempt(self):
        with tempfile.TemporaryDirectory() as folder:
            flag = os.path.join(folder, "x")
            code = "import os,sys\nif os.path.exists(%r): sys.exit(0)\nopen(%r,'w').close(); print('HTTPClientError:'); sys.exit(1)" % (flag, flag)
            seen = []
            with mock.patch.object(headless_certs, "use_windows_store", side_effect=headless_certs.download_failed):
                self.assertEqual(headless_esp32_ota.run_streaming([sys.executable, "-c", code], seen.append, 30), 0)
        self.assertIn("HTTPClientError", "".join(seen))


class Inputs(unittest.TestCase):
    """Issues 530 und 534"""

    def test_decimal_comma_in_a_time(self):
        form = pattern_params.UserForm_Other()
        form.meta = lambda name: {"name": name, "type": "Time" if "Time" in name else "", "min": 1, "max": 100000, "default": "", "label": name, "hint": ""}
        with mock.patch.object(pattern_params.wd, "call_in_loop", return_value=["1,5 Sek", "3 Sek", "RF_SEQ"]):
            form.Show_UserForm_Other("MinTime, MaxTime, Mode", "RandomTime", "")
        self.assertEqual(form.UserForm_Res, "RandomTime(1.5 Sek, 3 Sek, RF_SEQ)")

    def test_uno(self):
        web_startpage.load_machines(os.path.dirname(os.path.abspath(__file__)))
        self.assertEqual(web_startpage.board_of("Uno"), "Uno")

    def check(self, value):
        form = types.SimpleNamespace(MinA=lambda n: "1", MaxA=lambda n: "20", Controls={"LabelPar1": "x"})
        with mock.patch.object(macro_params.P01, "MsgBox") as box, mock.patch.object(macro_params.M09, "Get_Language_Str", side_effect=lambda text: text):
            return macro_params.UserForm_Other.Check_Limit_to_MinMax(form, 1, value), box

    def test_whole_numbers_only(self):
        self.assertTrue(self.check("7")[0])
        for value in ("1.5", "21", "", "007"):
            ok, box = self.check(value)
            self.assertFalse(ok, value)
            self.assertEqual(box.call_count, 1, value)


class DamagedStations(unittest.TestCase):
    """Issue 534, 5.10"""

    def setUp(self):
        self.folder = pathlib.Path(tempfile.mkdtemp())
        self.stations = zugziel_stations.Stations(self.folder)
        self.stations.add("Bahnhof A")
        self.stations.add("Bahnhof B")

    def test_list(self):
        self.assertIsNone(zugziel_stations.find_damaged(self.folder))
        self.stations.index.write_text("{kaputt")
        path, backup = zugziel_stations.find_damaged(self.folder)
        self.assertEqual(path, self.stations.index)
        kept = zugziel_stations.use_backup(path, backup)
        self.assertEqual(pathlib.Path(kept).read_text(), "{kaputt")
        self.assertIsNone(zugziel_stations.find_damaged(self.folder))
        self.assertIn("Bahnhof A", [e["name"] for e in zugziel_stations.Stations(self.folder).entries])

    def test_without_backup(self):
        path = self.stations.path(self.stations.active)
        for file in path.parent.glob("*.bak"):
            file.unlink()
        path.write_text("[]")
        self.assertEqual(zugziel_stations.find_damaged(self.folder), (path, None))


class RestartAfterUpdate(unittest.TestCase):
    """Issue 537, 8.7"""

    def restart(self, saved, spawned=True):
        async def value(result):
            return result
        page = types.SimpleNamespace(quit=types.SimpleNamespace(may_interrupt=lambda: value(True), close_session=lambda _s: value(saved)))
        with mock.patch.object(update, "ui"), mock.patch.object(update, "spawn_restart", return_value=spawned), mock.patch.dict(os.environ):
            os.environ.pop("INVOCATION_ID", None)
            return asyncio.run(update.Update.restart_program(types.SimpleNamespace(page=page)))

    def test_buttons_come_back(self):
        self.assertIs(self.restart(False), False)
        self.assertIs(self.restart(True, spawned=False), False)


class FixedVersions(unittest.TestCase):  # v1.03
    """Issue 538, 9.2 und 9.3"""  # v1.03

    def text(self, rel):  # v1.03
        return (pathlib.Path(__file__).parent / rel).read_text(encoding="utf-8")  # v1.03

    def test_platforms(self):  # v1.03
        self.assertRegex(headless_pio.PLATFORM_AVR, r"^atmelavr@\d+\.\d+\.\d+$")  # v1.03
        self.assertRegex(headless_pio.PLATFORM_PICO, r"\.git#[0-9a-f]{40}$")  # v1.03
        for rel in ("proggen/M08_ARDUINO.py", "headless/headless_hex_upload.py"):  # v1.03
            lines = [line for line in self.text(rel).splitlines() if re.search(r"platform = ", line, re.I) and not line.lstrip().startswith("#")]  # v1.03
            self.assertTrue(lines, rel)  # v1.03
            for line in lines:  # v1.03
                self.assertNotRegex(line, r"(?i)platform = atmelavr['\"]|platform-raspberrypi\.git['\"]", rel)  # v1.03

    def test_platformio(self):  # v1.03
        """Beide Installationsskripte nennen dieselbe feste Version"""  # v1.03
        found = {re.search(r"PIP_ARGS\S* platformio==(\d+\.\d+\.\d+)", self.text(rel)).group(1) for rel in ("install/install_windows.bat", "install/install_platformio.sh")}  # v1.03
        self.assertEqual(len(found), 1)  # v1.03

    @unittest.skipIf(os.name == "nt", "nur Linux")  # v1.03
    def test_serial_group(self):  # v1.03
        script = pathlib.Path(__file__).parent / "install" / "install_pico_udev.sh"  # v1.03
        for groups, expected in (("dialout uucp", ', GROUP="dialout"'), ("uucp", ', GROUP="uucp"'), ("", "")):  # v1.03
            with self.subTest(groups), tempfile.TemporaryDirectory() as folder:  # v1.03
                getent = pathlib.Path(folder) / "getent"  # v1.03
                getent.write_text('#!/bin/sh\ncase " %s " in *" $2 "*) exit 0;; esac\nexit 2\n' % groups)  # v1.03
                getent.chmod(0o755)  # v1.03
                env = {**os.environ, "MLL_UDEV_DIR": folder, "PATH": folder + os.pathsep + os.environ["PATH"]}  # v1.03
                done = subprocess.run(["bash", str(script)], env=env, capture_output=True, text=True, timeout=30)  # v1.03
                self.assertEqual(done.returncode, 0, done.stderr)  # v1.03
                rule = (pathlib.Path(folder) / "99-mobaledlib-pico.rules").read_text().splitlines()[-1]  # v1.03
                self.assertTrue(rule.endswith('TAG+="uaccess"' + expected), rule)  # v1.03


if __name__ == "__main__":
    unittest.main()
