# Datei-Version: 1.00 (2026-12-30) - test_compile_upload_ablauf.py
# ----------------------------------------------------------------------------------------------
# Name:           test_compile_upload_ablauf.py
# Path:           test_compile_upload_ablauf.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu: Ablauf von Compile_and_Upload_Prog_to_Arduino (Reihenfolge der Aufrufe und Rückgabewerte je Zweig), Charakterisierung vor dem Aufteilen der Funktion
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_compile_upload_ablauf.py

Ruft die echte Funktion M08_ARDUINO.Compile_and_Upload_Prog_to_Arduino auf. Ersetzt sind Blatt, Dialoge, Oberfläche, Anschlüsse, Simulator, schnelles Update und das Bauen und Hochladen;
jeder Aufruf wird in der Reihenfolge festgehalten. Nicht geprüft: echter Build, echte Geräte, Oberfläche."""
import os
import sys
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
sys.path.insert(0, ROOT)
import proggen.M08_ARDUINO as M08  # noqa: E402
import proggen.M07_COM_Port_New as M07New  # noqa: E402
import headless.headless_firmware_identity as identity  # noqa: E402
import _web.web_i18n as web_i18n  # noqa: E402

M02 = M08.M02
LEFT, RIGHT = 10, 20                                            # Spalten des linken und rechten Anschlusses
NANO, ESP32, PICO = "Nano", M02.HT_ESP32, M02.HT_PICO
SUCCESS, TIMEOUT, BREAK, ERROR = M08.M40.Success, M08.M40.Timeout, M08.M40.UserBreak, 99
YES, NO, CANCEL = M08.vbYes, M08.vbNo, M08.vbCancel


class Run:
    """Ein Aufruf mit ersetzter Umgebung. Die Optionen stellen den Zweig ein, trace enthält danach die Aufrufe."""

    def __init__(self, **options):
        self.board, self.page, self.column = NANO, "DCC", LEFT
        self.ino, self.srcdir, self.create_only, self.hexfile, self.title = "a.ino", "/src/", False, "", ""
        self.port, self.ip = "3", ""
        self.check_ok, self.board_after, self.signature_text = True, None, "CPU"
        self.comport_ok, self.identity_error = True, ""
        self.arduino_test, self.answers, self.ide_flag, self.winbat = False, [], False, False
        self.system, self.win = "Windows-11", "win32"
        self.pio, self.command, self.results = True, "cmd", [SUCCESS]
        self.ino_exists, self.resfile_exists, self.excel_console, self.resfile_locked = True, False, False, False
        self.possible, self.fast, self.fake_pico, self.sim_ok, self.pico_completed, self.pico_no_connect = False, "build", False, True, False, False
        self.__dict__.update(options)
        self.trace = []

    def log(self, _name, *args, **kwargs):
        self.trace.append((_name,) + args + ((kwargs,) if kwargs else ()))

    def fn(self, _name, result=None):
        def call(*args, **kwargs):
            self.log(_name, *args, **kwargs)
            return result(*args, **kwargs) if callable(result) else result
        return call

    def names(self):
        return [entry[0] for entry in self.trace]

    def of(self, name):
        return [entry[1:] for entry in self.trace if entry[0] == name]

    def call(self):
        ns = types.SimpleNamespace
        state = ns(board=self.board)
        results, answers = list(self.results), list(self.answers)
        page = ns(add_text_to_textwindow=self.fn("monitor"))
        ctrl = ns(ARDUINOTest=self.arduino_test, execute_upload=None, useARDUINO_IDE=self.ide_flag, useESP32WinBat=self.winbat,
                  showFramebyName=self.fn("show_frame"), disconnect=self.fn("disconnect"), getFramebyName=self.fn("get_frame", page))
        parent = ns(start_ARDUINO_program_cmd=self.fn("start_cmd", lambda *_a, **_k: results.pop(0)))

        def cells(_row, col):
            return self.ip if col == self.column + 1 else self.port

        def check(column, _build_column, _options, _signature, **kwargs):
            self.log("check_board", column, **kwargs)
            state.board = self.board_after or state.board
            return self.check_ok, "--board x", 1234

        def message(*args, **_k):
            self.log("msgbox", args[0])
            return answers.pop(0) if "ARDUINOTest" in args else 1

        def ensure(port, kind, report=None):
            self.log("ensure_target", port, kind)
            if self.identity_error:
                raise ValueError(self.identity_error)

        def remove(path):
            self.log("remove", path)
            if self.resfile_locked:
                raise OSError()

        p01 = ns(MsgBox=message, Cells=cells, Unload=self.fn("unload"), Time=self.fn("time", 100), Format=lambda *_a: "00:00:00")
        f00 = ns(StatusMsg_UserForm=ns(ShowDialog=self.fn("status")), port_check_format=lambda value: value, notimplemented=self.fn("notimplemented"))
        m42 = ns(Upload_Possible=self.fn("upload_possible", self.possible), Reuse_Connection=self.fn("reuse", False), Fallback_Text=self.fn("fallback_text", ""),
                 Clear_Found_Port=self.fn("clear_found_port"))
        replace = {
            "PG": ns(global_controller=ctrl, dialog_parent=parent, get_global_controller=lambda: ctrl), "P01": p01, "F00": f00, "M42": m42,
            "DC": ns(list_port_names=self.fn("list_ports", [("3", 1, 2, "SER", "LOC")])),
            "M28": ns(Get_Bool_Config_Var=lambda _name: self.pio),
            "M39": ns(UpdateSimulatorIfNeeded=self.fn("simulator", self.sim_ok), Get_Sim_Mode=lambda: 2),
            "M25": ns(COMPort_COL=LEFT, COMPrtR_COL=RIGHT, BUILDOP_COL=30, BUILDOpRCOL=40, Page_ID=self.page),
            "M02a": ns(Get_BoardTyp=lambda: state.board),
            "M09": ns(Get_Language_Str=lambda text: text),
            "M30": ns(FileNameExt=lambda name: name, EndProg=self.fn("end_prog")),
            "ST": ns(ist_testfake=lambda _port: self.fake_pico),
            "platform": ns(platform=lambda: self.system),
            "sys": ns(platform=self.win),
            "os": ns(remove=remove),
            "Check_Required_Libs_and_Install_missing": self.fn("check_libs"),
            "SetArduName": self.fn("set_name"), "GetArduName": lambda: "NAME",
            "Begin_Upload_Log": self.fn("begin_log"), "_Check_Step": self.fn("step"),
            "Check_If_Arduino_could_be_programmed_and_set_Board_type": check,
            "Restart_With_New_Board": self.fn("restart", True),
            "Stop_Compile_Time_Display": self.fn("stop_time"), "Update_Compile_Time": self.fn("start_time"),
            "GetCPUTypeFromSignature": lambda _signature, default="ATMega328P": self.signature_text or default,
            "Check_ComPort": self.fn("check_comport", self.comport_ok),
            "Create_Cmd_file": self.fn("create_bat", self.command), "Create_ARDUINO_IDE_Cmd": self.fn("create_ide", self.command),
            "Create_PIO_Build_cmd": self.fn("create_pio", self.command), "Create_PIO_Hex_cmd": self.fn("create_hex", self.command),
            "_Clear_Last_Output": self.fn("clear_output"), "_Last_Output": lambda: "output",
            "Dir": lambda path: path if (self.resfile_exists if path == "Start_Arduino_Result.txt" else self.ino_exists) else "",
            "Run_Fast_Update": self.fn("fast_update", self.fast),
            "SafeChDriveAndDir": self.fn("chdir"),
            "Use_Excel_Console": lambda: self.excel_console,
            "Pico_Upload_Completed": self.fn("pico_completed", self.pico_completed),
            "Pico_Failed_Unable_To_Connect": self.fn("pico_no_connect", self.pico_no_connect),
            "Report_Failure": self.fn("report_failure"),
            "Show_Upload_Done": self.fn("done"),
            "__Erase_ESP32_Filesystem": self.fn("erase_fs"), "__Write_Back_New_ComPort": self.fn("write_back"),
            "Send_Config_After_Flash": self.fn("send_config", True),
        }
        with mock.patch.multiple(M08, **replace), mock.patch.object(identity, "ensure_target", ensure), \
                mock.patch.object(M07New, "Foreign_Upload_Done", self.fn("foreign_done")), mock.patch.object(web_i18n, "tr", lambda text, **_k: text), \
                mock.patch.dict(M08._PICO_DRIVER, {"force_mbed": False}), mock.patch.dict(M08.Last_Upload, {"ok": None, "host": "x"}):
            try:
                self.result = M08.Compile_and_Upload_Prog_to_Arduino(self.ino, self.column, 30, self.srcdir, CreateFilesOnly=self.create_only,
                                                                     HexFile=self.hexfile, StepTitle=self.title)
            except Exception as error:                          # noqa: BLE001
                self.result = type(error).__name__
            self.last_upload = dict(M08.Last_Upload)
            self.force_mbed = M08._PICO_DRIVER["force_mbed"]
        self.execute_upload = ctrl.execute_upload
        return self


def run(**options):
    return Run(**options).call()


class SuccessTests(unittest.TestCase):
    def test_nano_left(self):
        r = run()
        self.assertIs(r.result, True)
        self.assertEqual(r.names(), [
            "check_libs", "set_name", "status", "begin_log", "check_board", "status", "start_time", "check_comport", "step", "set_name", "create_pio",
            "time", "clear_output", "upload_possible", "simulator", "chdir", "remove", "disconnect", "fallback_text", "start_cmd", "stop_time", "time",
            "foreign_done", "clear_found_port", "upload_possible", "write_back", "done", "show_frame"])
        self.assertEqual(r.of("check_board"), [(LEFT, {"CreateFilesOnly": False, "AskForeign": True})])
        self.assertEqual(r.of("set_name"), [("LED",), ("LED",)])
        self.assertEqual(r.of("create_pio"), [("Start_Arduino_Result.txt", "3", "--board x", "a.ino", "Left", "/src/", "CPU")])
        self.assertEqual(r.of("start_cmd"), [("cmd", {"arduino_type": "Left", "empty_text": False})])
        self.assertEqual(r.of("write_back"), [(LEFT, "3")])
        self.assertEqual(r.of("done"), [(100,)])
        self.assertEqual(r.last_upload, {"ok": True, "host": ""})
        self.assertIs(r.execute_upload, True)

    def test_right_arduino_and_can(self):
        r = run(column=RIGHT)
        self.assertEqual(r.of("set_name"), [("DCC",), ("DCC",)])
        self.assertEqual(r.of("start_cmd")[0][1]["arduino_type"], "Right")
        self.assertEqual(run(page="CAN").of("start_cmd")[0][1]["arduino_type"], "CAN")

    def test_esp32_takes_ip_and_asks_the_device(self):
        r = run(board=ESP32, ip="IP:1")
        self.assertEqual(r.of("check_comport"), [("IP:1",)])
        self.assertEqual(r.of("ensure_target"), [("IP:1", "LICHTMASCHINE")])
        self.assertEqual(r.names().count("step"), 2)
        self.assertEqual(r.of("create_pio")[0][4], ESP32)

    def test_pico_reads_serial_before_the_upload(self):
        r = run(board=PICO, possible=True)
        self.assertLess(r.names().index("list_ports"), r.names().index("disconnect"))
        self.assertEqual(r.of("send_config"), [("3", {"expected_serial": "SER", "expected_location": "LOC"})])
        self.assertLess(r.names().index("send_config"), r.names().index("write_back"))
        self.assertEqual(r.of("erase_fs"), [])

    def test_esp32_erases_file_system_and_sends_config(self):
        r = run(board=ESP32, possible=True)
        self.assertEqual(r.of("erase_fs"), [("3",)])
        self.assertEqual(r.of("send_config"), [("3", {"expected_serial": None, "expected_location": None})])

    def test_fast_update_done(self):
        r = run(board=ESP32, possible=True, fast="done")
        self.assertIs(r.result, True)
        self.assertEqual(r.of("fast_update"), [("3", {"Shared": False})])
        self.assertEqual(r.of("done"), [(100, {"ConfigOnly": True})])
        for name in ("chdir", "start_cmd", "erase_fs", "write_back", "foreign_done", "send_config"):
            self.assertEqual(r.of(name), [], name)
        self.assertEqual(r.last_upload, {"ok": True, "host": ""})

    def test_hex_file_and_step_title(self):
        r = run(hexfile="x.hex", ino_exists=False)
        self.assertEqual(r.of("create_hex"), [("Start_Arduino_Result.txt", "3", "--board x", "x.hex")])
        self.assertIn("fertig übersetzte Datei", r.of("start_cmd")[0][1]["title"])
        self.assertEqual(r.of("upload_possible"), [])
        self.assertEqual(run(title="T", hexfile="x.hex").of("start_cmd")[0][1]["title"], "T")

    def test_command_list_stops_at_the_first_error(self):
        r = run(command=["a", "b", "c"], results=[SUCCESS, ERROR])
        self.assertIs(r.result, False)
        self.assertEqual([(c[0], c[1]["show_intro"]) for c in r.of("start_cmd")], [("a", True), ("b", False)])

    def test_timeout_and_user_break_count_as_success(self):
        for code in (TIMEOUT, BREAK):
            self.assertIs(run(results=[code]).result, True)

    def test_create_files_only(self):
        r = run(create_only=True, comport_ok=False, board=ESP32)
        self.assertIs(r.result, True)
        self.assertEqual(r.names()[-1], "stop_time")
        for name in ("begin_log", "check_comport", "ensure_target", "step", "time", "start_cmd"):
            self.assertEqual(r.of(name), [], name)
        self.assertEqual(r.last_upload, {"ok": None, "host": "x"})


class CommandTests(unittest.TestCase):
    def test_which_builder(self):
        self.assertEqual(run(pio=False).names().count("create_bat"), 1)
        for options in ({"system": "Linux-6"}, {"board": PICO}, {"board": ESP32}, {"ide_flag": True}):
            self.assertEqual(run(pio=False, **options).names().count("create_ide"), 1, options)
        self.assertEqual(run(pio=False, board=ESP32, winbat=True).names().count("create_bat"), 1)

    def test_empty_command(self):
        for command in ("", '""'):
            r = run(command=command)
            self.assertIs(r.result, False)
            self.assertEqual(r.names()[-2:], ["unload", "end_prog"])

    def test_arduino_test_dialogs(self):
        r = run(arduino_test=True, answers=[CANCEL])
        self.assertIs(r.result, False)
        self.assertEqual(r.names(), ["msgbox"])
        r = run(arduino_test=True, answers=[YES, CANCEL])
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-1], "msgbox")
        r = run(arduino_test=True, answers=[NO, YES], pio=False)
        self.assertIs(r.execute_upload, False)
        self.assertEqual(r.names().count("create_ide"), 1)
        r = run(arduino_test=True, answers=[YES, NO], pio=False)
        self.assertEqual(r.names().count("create_bat"), 1)


class AbortTests(unittest.TestCase):
    def test_board_check_failed(self):
        r = run(check_ok=False)
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-2:], ["check_board", "stop_time"])

    def test_board_changed(self):
        r = run(board_after=ESP32)
        self.assertIs(r.result, True)
        self.assertEqual(r.names()[-3:], ["check_board", "stop_time", "restart"])
        self.assertEqual(r.of("restart"), [(NANO,)])

    def test_invalid_port(self):
        r = run(comport_ok=False)
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-2:], ["check_comport", "stop_time"])

    def test_wrong_device(self):
        r = run(board=ESP32, identity_error="falsch")
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-3:], ["ensure_target", "msgbox", "stop_time"])

    def test_right_arduino_with_esp32_or_pico(self):
        for board in (ESP32, PICO):
            r = run(board=board, column=RIGHT)
            self.assertIs(r.result, False)
            self.assertEqual(r.names()[-1], "msgbox")

    def test_pico_selectrix(self):
        r = run(board=PICO, page="Selectrix")
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-1], "msgbox")

    def test_ino_missing(self):
        r = run(ino_exists=False)
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-3:], ["unload", "msgbox", "end_prog"])
        self.assertEqual(r.last_upload, {"ok": False, "host": ""})

    def test_fast_update_failed(self):
        r = run(board=ESP32, possible=True, fast="failed")
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-2:], ["fast_update", "show_frame"])

    def test_fake_pico_never_builds(self):
        r = run(board=PICO, possible=True, fake_pico=True)
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-2:], ["fast_update", "stop_time"])


class FailureTests(unittest.TestCase):
    def check_failed(self, r, hex_only=False, right=False):
        self.assertIs(r.result, False)
        self.assertEqual(r.names()[-2:], ["report_failure", "end_prog"])
        self.assertEqual(r.of("report_failure"), [(["output"], hex_only, right)])
        self.assertEqual(r.last_upload, {"ok": False, "host": ""})
        self.assertEqual(r.of("done"), [])

    def test_upload_error(self):
        self.check_failed(run(results=[ERROR]))
        self.check_failed(run(results=[ERROR], column=RIGHT), right=True)
        self.check_failed(run(results=[ERROR], hexfile="x.hex"), hex_only=True)

    def test_simulator_failed(self):
        r = run(sim_ok=False)
        self.check_failed(r)
        self.assertEqual(r.of("start_cmd"), [])

    def test_result_file(self):
        r = run(resfile_exists=True)
        self.check_failed(r)
        self.assertEqual(len(r.of("monitor")), 1)

    def test_old_result_file_cannot_be_removed(self):
        self.assertIs(run(resfile_locked=True).result, True)

    def test_pico_completed_after_reset(self):
        self.assertIs(run(board=PICO, results=[ERROR], pico_completed=True).result, True)

    def test_pico_without_driver(self):
        r = run(board=PICO, results=[ERROR], pico_no_connect=True)
        self.check_failed(r)
        self.assertTrue(r.force_mbed)
        self.assertFalse(run(board=PICO, results=[ERROR], pico_no_connect=True, win="linux").force_mbed)

    def test_excel_console_is_not_implemented(self):
        r = run(excel_console=True)                             # vorhandener Fehler: es gibt kein Ergebnis des Befehls
        self.assertEqual(r.result, "UnboundLocalError")
        self.assertEqual(r.names()[-2:], ["stop_time", "notimplemented"])


if __name__ == "__main__":
    unittest.main()
