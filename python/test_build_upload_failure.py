# Datei-Version: 1.12 (2026-12-30) - test_build_upload_failure.py
# ----------------------------------------------------------------------------------------------
# Name:           test_build_upload_failure.py
# Path:           test_build_upload_failure.py
# Version:        1.12
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.12  2026-12-30  Der Fehlerzweig steht in _Finish_Failed_Upload (M08_ARDUINO 1.94, Compile_and_Upload_Prog_to_Arduino aufgeteilt). Zeilen mit '# v1.12'
#   1.11  2026-12-30  Version 7.25 (Issue 498): Show_Download_Failed gehört zu den geprüften Funktionen. Zeilen mit '# v1.11'
#   1.10  2026-12-28  Issue 290: CH340, CH341 und FTDI als möglicher ESP32; Nano-Bootloader vor der ESP32-Prüfung, modales Wartefenster (Zusammenführung mit main)
#   1.09  2026-12-28  Pull Request 407: auf Rechnern mit com0com-Fakes kamen deren Anschlüsse zur ersetzten Liste dazu; ersetzt wird jetzt serial_transport.list_com_ports. Zeilen mit '# v1.09'
#   1.08  2026-12-28  Der Fehlerzweig steht in Report_Failure (Issue 65, Schritt 4)
#   1.07  2026-12-28  execute_shell_cmd benutzt headless_process (Issue 65, Schritt 1)
#   1.06  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.06'
#   1.05  2026-12-26  Issue 328 (M08_ARDUINO 1.65): Other_ESP32_Ports liest die Anschlüsse über headless_ports, ersetzt wird serial.tools.list_ports.comports. Zeilen mit '# v1.05'
#   1.04  2026-12-24  execute_shell_cmd steht jetzt in headless/headless_upload.py (Issue 241, Schritt B)
#   1.03  2026-12-22  Hinweise, wenn kein ESP32 antwortet (M08_ARDUINO 1.60): weitere ESP32-Anschluesse und Taste BOOT, Uebersetzungen. Zeilen mit '# v1.03'
#   1.02  2026-12-18  Show_Build_Failed braucht Broken_ESP32_Framework, Broken_ESP32_Framework_Dir und Broken_ESP32_Framework_Hint (M08_ARDUINO 1.54): in NEW_NAMES, Hinweistext in der Uebersetzungspruefung. Zeilen mit '# v1.02'
#   1.01  2026-12-14  Zeilenenden: M08_ARDUINO.py wird auf CRLF vereinheitlicht, Web_Languages.csv darf LF oder CRLF haben (nicht gemischt); unter Linux und im Cloud-Klon
#                     scheiterten drei Tests (Issue 168). Zeilen mit '# v1.01'
#   1.00  2026-12-14  Neu: Fehler beim Kompilieren und beim Hochladen werden unterschieden (M08_ARDUINO 1.49, Prog_Generator 1.14): Erkennung der Stufe, Fehlerzeilen des Compilers,
#                     Meldungen mit Anzahl der Fehler und Fehlerliste, Ausgabe des Befehls in last_output, Übersetzungen in csv/Web_Languages.csv
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_build_upload_failure.py

Holt die echten Funktionen aus proggen/M08_ARDUINO.py und mlpyproggen/Prog_Generator.py (mit ast) und führt sie mit Ersatzobjekten für die Dialoge aus.
Die Beispielausgaben haben die Form der Ausgabe von PlatformIO (pio run -t upload) unter Windows.
Die Übersetzungen werden mit dem echten Übersetzer (web_i18n) in allen Sprachen geprüft.
Nicht geprüft: die Dialoge im Browser, ein echter Lauf von PlatformIO oder avrdude, Hardware."""
import ast
import builtins
import csv
import io
import logging
import os
import re
import sys
import textwrap
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from headless import headless_process  # noqa: E402

M08_PATH = os.path.join(ROOT, "proggen", "M08_ARDUINO.py")
PG_PATH = os.path.join(ROOT, "headless", "headless_upload.py")  # v1.04
NEW_NAMES = ("Output_Lines", "_As_Lines", "Failure_Stage", "Short_Error_Line", "Build_Error_Lines", "Upload_Error_Line", "Error_List_Text",
             "_Clear_Last_Output", "_Last_Output", "Show_Download_Failed", "Show_Build_Failed", "Show_Upload_Failed", "Show_Failed_Generic",  # v1.11
             # "Upload_Failed_Only_in_Verify", "Upload_Failed_Not_In_Sync")  # v1.02 (entfallen)
             "Upload_Failed_Only_in_Verify", "Upload_Failed_Not_In_Sync",  # v1.02
             # "Broken_ESP32_Framework", "Broken_ESP32_Framework_Dir", "Broken_ESP32_Framework_Hint")  # v1.03 (entfallen)
             "Broken_ESP32_Framework", "Broken_ESP32_Framework_Dir", "Broken_ESP32_Framework_Hint",  # v1.03
             "ESP32_Connect_Failed", "Upload_Port_From_Output", "Other_ESP32_Ports", "ESP32_Connect_Hints", "Possible_ESP32_Ports")  # v1.03  # v1.06
NEW_CONSTANTS = ("UPLOAD_NOSYNC_MARKERS", "UPLOAD_READ_MARKERS", "UPLOAD_EARLY_MARKERS", "_ANSI_RE", "BUILD_DONE_RE", "UPLOAD_STAGE_RE", "BUILD_ERROR_RE", "UPLOAD_ERROR_RE",
                 # "_ERROR_PATH_RE", "ERROR_LIST_MAX", "ERROR_LINE_MAX")  # v1.03 (entfallen)
                 "_ERROR_PATH_RE", "ERROR_LIST_MAX", "ERROR_LINE_MAX", "ESP32_NO_CONNECT_RE", "UPLOAD_PORT_RE")  # v1.03

COMPILE_ERROR = (
    "Processing nano_new (platform: atmelavr; board: nanoatmega328; framework: arduino)\r\n"
    "--------------------------------------------------------------------------------\r\n"
    "Compiling .pio\\build\\nano_new\\src\\main.cpp.o\r\n"
    "src\\main.cpp: In function 'void setup()':\r\n"
    "src\\main.cpp:21:5: error: 'Foo' was not declared in this scope\r\n"
    "     Foo();\r\n"
    "     ^~~\r\n"
    "C:\\Users\\Jürgen\\Documents\\Arduino\\libraries\\MobaLedLib\\src\\Bar.h:12:10: fatal error: Baz.h: No such file or directory\r\n"
    "compilation terminated.\r\n"
    "src\\main.cpp:30:3: warning: unused variable 'x' [-Wunused-variable]\r\n"
    "*** [.pio\\build\\nano_new\\src\\main.cpp.o] Error 1\r\n"
    "========================= [FAILED] Took 4.21 seconds =========================\r\n")

LINK_ERROR = (
    "Compiling .pio\\build\\nano_new\\src\\main.cpp.o\r\n"
    "Linking .pio\\build\\nano_new\\firmware.elf\r\n"
    ".../ld.exe: .pio\\build\\nano_new\\src\\main.cpp.o: in function `setup':\r\n"
    "main.cpp:(.text.setup+0x4): undefined reference to `bar()'\r\n"
    "main.cpp:(.text.setup+0x8): undefined reference to `bar()'\r\n"
    "collect2.exe: error: ld returned 1 exit status\r\n"
    "*** [.pio\\build\\nano_new\\firmware.elf] Error 1\r\n")

TOO_BIG = (
    "Linking .pio\\build\\nano_new\\firmware.elf\r\n"
    "c:/users/x/.platformio/packages/toolchain-atmelavr/bin/../lib/ld.exe: .pio\\build\\nano_new\\firmware.elf section `.text' will not fit in region `text'\r\n"
    "c:/users/x/.platformio/packages/toolchain-atmelavr/bin/../lib/ld.exe: region `text' overflowed by 1234 bytes\r\n"
    "collect2.exe: error: ld returned 1 exit status\r\n")

UPLOAD_BASE = (
    "Processing nano_new (platform: atmelavr; board: nanoatmega328; framework: arduino)\r\n"
    "Compiling .pio\\build\\nano_new\\src\\main.cpp.o\r\n"
    "Linking .pio\\build\\nano_new\\firmware.elf\r\n"
    "Checking size .pio\\build\\nano_new\\firmware.elf\r\n"
    "Advanced Memory Usage is available via \"PlatformIO Home > Project Inspect\"\r\n"
    "RAM:   [===       ]  30.5% (used 625 bytes from 2048 bytes)\r\n"
    "Flash: [====      ]  40.3% (used 12380 bytes from 30720 bytes)\r\n"
    "Building .pio\\build\\nano_new\\firmware.hex\r\n"
    "Configuring upload protocol...\r\n"
    "AVAILABLE: arduino\r\n"
    "CURRENT: upload_protocol = arduino\r\n"
    "Looking for upload port...\r\n"
    "Using manually specified: COM7\r\n"
    "Uploading .pio\\build\\nano_new\\firmware.hex\r\n")

UPLOAD_ERROR = UPLOAD_BASE + (
    "avrdude: ser_open(): can't open device \"\\\\.\\COM7\": Das System kann die angegebene Datei nicht finden.\r\n"
    "*** [upload] Error 1\r\n"
    "========================= [FAILED] Took 2.10 seconds =========================\r\n")

ESP32_ERROR = (
    "Checking size .pio\\build\\esp32\\firmware.elf\r\n"
    "Building .pio\\build\\esp32\\firmware.bin\r\n"
    "esptool.py v4.5.1\r\n"
    "Creating esp32 image...\r\n"
    "Looking for upload port...\r\n"
    "Uploading .pio\\build\\esp32\\firmware.bin\r\n"
    "esptool.py v4.5.1\r\n"
    "Serial port COM5\r\n"
    "Connecting......_____.....\r\n"
    "A fatal error occurred: Failed to connect to ESP32: No serial data received.\r\n"
    "*** [upload] Error 2\r\n")

PICO_BOOT_ERROR = (
    "Checking size .pio/build/pico/firmware.elf\r\n"
    "Building .pio/build/pico/firmware.uf2\r\n"
    "RAM:   [==        ]  20.0% (used 52 KB from 256 KB)\r\n"
    "Pico konnte nicht in den Bootmodus versetzt werden: Zeitüberschreitung\r\n")

HEX_ONLY_ERROR = (
    "Processing nano_new (platform: atmelavr; board: nanoatmega328; framework: arduino)\r\n"
    "Error: Could not find the firmware file 03.DCC_Interface.hex\r\n")


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:                  # Zeilenenden unverändert (M08_ARDUINO.py hat CRLF)
        return fh.read()


# M08_SOURCE = read(M08_PATH)  # v1.01 (entfallen)
M08_SOURCE = read(M08_PATH).replace("\r\n", "\n").replace("\n", "\r\n")  # v1.01: Zeilenenden wie unter Windows, unabhaengig vom Auschecken (Git speichert LF; Linux, Cloud)


def m08_namespace(**extra):
    """Namensraum mit den neuen Funktionen und Konstanten aus M08_ARDUINO.py und Ersatzobjekten"""
    tree = ast.parse(M08_SOURCE)
    ns = {"re": re, "vbCr": "\r", "vbOKCancel": 1, "vbCritical": 16, "vbInformation": 64, "vbOK": 1, "vbCancel": 2,
          "Replace": lambda s, a, b: s.replace(a, b), "upload_logger": logging.getLogger("test_build_upload_failure"),
          "M09": mock.MagicMock(), "P01": mock.MagicMock(), "PG": mock.MagicMock()}
    ns["M09"].Get_Language_Str = lambda text: text
    ns.update(extra)
    wanted = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in NEW_NAMES:
            wanted.append(node)
        elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in NEW_CONSTANTS:
            wanted.append(node)
    for node in sorted(wanted, key=lambda n: n.lineno):
        exec(compile(ast.Module([node], []), "M08_ARDUINO.py", "exec"), ns)
    return ns


class Dialogs:
    """Ersatz für P01.MsgBox und P01.MsgBoxLabelled: merkt sich die Aufrufe, antwortet wie vorgegeben"""

    def __init__(self, answer=1, labelled=True, scroll=True):
        self.calls = []
        self.answer = answer
        self.P01 = mock.MagicMock()
        self.P01.MsgBox = lambda text, kind=0, title="": self.calls.append(("box", text, kind, title)) or 1
        if scroll:
            self.P01.MsgBoxScroll = lambda text, kind=0, title="": self.calls.append(("scroll", text, kind, title)) or 1
        else:
            del self.P01.MsgBoxScroll
        if labelled:
            self.P01.MsgBoxLabelled = lambda text, kind, title, labels=None, extra=None: self.calls.append(("labelled", text, kind, title, labels)) or self.answer
        else:
            self.P01 = mock.MagicMock(spec=["MsgBox"])
            self.P01.MsgBox = lambda text, kind=0, title="": self.calls.append(("box", text, kind, title)) or 1


class StageTests(unittest.TestCase):
    def setUp(self):
        self.ns = m08_namespace()

    def test_compile_error_is_build(self):
        self.assertEqual(self.ns["Failure_Stage"](COMPILE_ERROR), "build")

    def test_link_error_is_build(self):
        self.assertEqual(self.ns["Failure_Stage"](LINK_ERROR), "build")
        self.assertEqual(self.ns["Failure_Stage"](TOO_BIG), "build")

    def test_failed_upload_is_upload(self):
        for output in (UPLOAD_ERROR, ESP32_ERROR, PICO_BOOT_ERROR):
            self.assertEqual(self.ns["Failure_Stage"](output), "upload", output[:40])

    def test_upload_started_without_the_build_lines(self):
        self.assertEqual(self.ns["Failure_Stage"]("Looking for upload port...\r\nError: nichts gefunden\r\n"), "upload")
        self.assertEqual(self.ns["Failure_Stage"]("avrdude: stk500_getsync(): not in sync: resp=0x00\r\n"), "upload")

    def test_hex_upload_never_compiles(self):
        self.assertEqual(self.ns["Failure_Stage"](HEX_ONLY_ERROR, True), "upload")
        self.assertEqual(self.ns["Failure_Stage"]("", True), "upload")

    def test_no_output_is_unknown(self):
        for empty in ("", None, "\r\n\r\n", [], ["", "  "]):
            self.assertEqual(self.ns["Failure_Stage"](empty), "", repr(empty))

    def test_package_error_before_compiling_is_build(self):
        self.assertEqual(self.ns["Failure_Stage"]("Processing nano_new\r\nError: Please install Git\r\n"), "build")

    def test_old_line_pairs_are_accepted(self):
        self.assertEqual(self.ns["Failure_Stage"]([("Uploading .pio\\x.hex", "")]), "upload")

    def test_ansi_and_progress_do_not_hide_the_stage(self):
        colored = "\x1b[32mChecking size\x1b[0m .pio\\build\\x\\firmware.elf\r\n\x1b[1;31mavrdude: x\x1b[0m\r\n"
        self.assertEqual(self.ns["Failure_Stage"](colored), "upload")


class OutputLinesTests(unittest.TestCase):
    def test_ansi_removed_and_cr_progress_replaced(self):
        lines = m08_namespace()["Output_Lines"]("\x1b[31mrot\x1b[0m\r\nLade 10%\rLade 55%\rLade 100%\r\nEnde\x1b[K\r\n")
        self.assertEqual(lines[:3], ["rot", "Lade 100%", "Ende"])

    def test_none_and_empty(self):
        out = m08_namespace()["Output_Lines"]
        self.assertEqual(out(None), [""])
        self.assertEqual(out(""), [""])


class ErrorLineTests(unittest.TestCase):
    def setUp(self):
        self.ns = m08_namespace()

    def test_compiler_errors_without_warnings_and_summary(self):
        errors = self.ns["Build_Error_Lines"](COMPILE_ERROR)
        self.assertEqual(errors, ["main.cpp:21:5: error: 'Foo' was not declared in this scope", "Bar.h:12:10: fatal error: Baz.h: No such file or directory"])

    def test_path_is_shortened_but_message_kept(self):
        short = self.ns["Short_Error_Line"]
        self.assertEqual(short("C:\\Users\\Jürgen\\x y\\src\\a.cpp:3:7: error: foo"), "a.cpp:3:7: error: foo")
        self.assertEqual(short("/home/pi/p/src/a.cpp:3:7: error: foo"), "a.cpp:3:7: error: foo")
        self.assertEqual(short("a.cpp:3:7: error: foo"), "a.cpp:3:7: error: foo")
        self.assertEqual(short("main.cpp:(.text+0x4): undefined reference to `bar()'"), "main.cpp:(.text+0x4): undefined reference to `bar()'")

    def test_long_lines_are_cut(self):
        out = self.ns["Short_Error_Line"]("x" * 500)
        self.assertEqual(len(out), self.ns["ERROR_LINE_MAX"])
        self.assertTrue(out.endswith("..."))

    def test_linker_errors(self):
        errors = self.ns["Build_Error_Lines"](LINK_ERROR)
        self.assertEqual(len(errors), 2)
        self.assertTrue(all("undefined reference to `bar()'" in e for e in errors))

    def test_memory_too_small(self):
        errors = self.ns["Build_Error_Lines"](TOO_BIG)
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("overflowed by 1234 bytes" in e for e in errors))
        self.assertTrue(any("will not fit in region" in e for e in errors))

    def test_same_error_is_counted_once(self):
        output = "a.cpp:1:1: error: x\r\na.cpp:1:1: error: x\r\n"
        self.assertEqual(self.ns["Build_Error_Lines"](output), ["a.cpp:1:1: error: x"])

    def test_platformio_error_line(self):
        self.assertEqual(self.ns["Build_Error_Lines"]("Processing x\r\nError: Please install Git\r\n"), ["Error: Please install Git"])

    def test_no_error_line(self):
        self.assertEqual(self.ns["Build_Error_Lines"]("Compiling a.o\r\nCompiling b.o\r\n"), [])
        self.assertEqual(self.ns["Build_Error_Lines"](""), [])

    def test_file_names_with_error_in_them_are_no_errors(self):
        self.assertEqual(self.ns["Build_Error_Lines"]("Compiling .pio\\build\\x\\src\\error_handler.cpp.o\r\nCompiling error: none\r\n"), [])

    def test_upload_error_line(self):
        up = self.ns["Upload_Error_Line"]
        self.assertIn("can't open device", up(UPLOAD_ERROR))
        self.assertTrue(up(ESP32_ERROR).startswith("A fatal error occurred"))
        self.assertIn("Zeitüberschreitung", PICO_BOOT_ERROR)
        self.assertEqual(up(PICO_BOOT_ERROR), "")                         # kein Fehlerwort in der Meldung: keine Zeile erfunden
        self.assertEqual(up(HEX_ONLY_ERROR, True), "Error: Could not find the firmware file 03.DCC_Interface.hex")

    def test_upload_error_line_ignores_errors_before_the_upload(self):
        output = "src/a.cpp:1:1: warning: error handling\r\n" + UPLOAD_BASE + "avrdude: stk500_recv(): programmer is not responding\r\n"
        self.assertEqual(self.ns["Upload_Error_Line"](output), "avrdude: stk500_recv(): programmer is not responding")

    def test_the_old_checks_work_with_the_new_lines(self):
        """_lines war bisher immer leer (WebLog hat keine Zeilenliste mehr): mit Output_Lines erkennen die alten Prüfungen die Fälle wieder"""
        ns = self.ns
        nosync = ns["Output_Lines"](UPLOAD_BASE + "avrdude: stk500_getsync() attempt 10 of 10: not in sync: resp=0x00\r\n")
        self.assertTrue(ns["Upload_Failed_Not_In_Sync"](nosync))
        verify = ns["Output_Lines"](UPLOAD_BASE + "avrdude: stk500_paged_load(): (a) protocol error\r\navrdude: failed to read all of flash memory\r\n")
        self.assertTrue(ns["Upload_Failed_Only_in_Verify"](verify))
        self.assertFalse(ns["Upload_Failed_Only_in_Verify"](ns["Output_Lines"](UPLOAD_ERROR)))


class DialogTests(unittest.TestCase):
    def run_build(self, output, answer=1, labelled=True, scroll=True):
        dialogs = Dialogs(answer, labelled, scroll)
        ns = m08_namespace(P01=dialogs.P01)
        ns["Show_Build_Failed"](output)
        return dialogs.calls

    def test_two_errors_ask_for_the_list(self):
        calls = self.run_build(COMPILE_ERROR, answer=2)
        self.assertEqual(len(calls), 1)
        kind, text, flags, title, labels = calls[0]
        self.assertEqual(kind, "labelled")
        self.assertEqual(title, "Kompilieren fehlgeschlagen")
        self.assertIn("Beim Kompilieren wurden 2 Fehler gefunden.", text)
        self.assertIn("main.cpp:21:5: error: 'Foo' was not declared in this scope", text)
        self.assertNotIn("Bar.h", text)                                   # die Liste kommt erst auf Wunsch
        self.assertIn("nichts hochgeladen", text)
        self.assertEqual(flags, 1 + 16)
        self.assertEqual(labels, {1: "Fehlerliste anzeigen", 2: "Schließen"})

    def test_list_is_shown_on_request(self):
        calls = self.run_build(COMPILE_ERROR, answer=1)
        self.assertEqual([c[0] for c in calls], ["labelled", "scroll"])
        self.assertEqual(calls[1][3], "Fehlerliste")
        self.assertEqual(calls[1][1].split("\r"), ["src\\main.cpp:21:5: error: 'Foo' was not declared in this scope",
                                                    "C:\\Users\\Jürgen\\Documents\\Arduino\\libraries\\MobaLedLib\\src\\Bar.h:12:10: fatal error: Baz.h: No such file or directory"])  # volle Pfade in der Liste

    def test_close_shows_no_list(self):
        self.assertEqual(len(self.run_build(COMPILE_ERROR, answer=2)), 1)

    def test_one_error_needs_no_list(self):
        calls = self.run_build("a.cpp:1:1: error: kaputt\r\n")
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], "box")
        self.assertIn("Beim Kompilieren wurde 1 Fehler gefunden.", calls[0][1])
        self.assertIn("a.cpp:1:1: error: kaputt", calls[0][1])

    def test_long_list_is_complete_in_the_scrolling_dialog(self):
        output = "".join("a%d.cpp:1:1: error: fehler %d\r\n" % (i, i) for i in range(40))
        calls = self.run_build(output)
        self.assertIn("Beim Kompilieren wurden 40 Fehler gefunden.", calls[0][1])
        self.assertEqual(calls[1][0], "scroll")
        self.assertEqual(calls[1][1].count("error: fehler"), 40)
        self.assertNotIn("weitere", calls[1][1])

    def test_long_list_is_cut_and_counted_without_scrolling(self):
        output = "".join("a%d.cpp:1:1: error: fehler %d\r\n" % (i, i) for i in range(15))
        calls = self.run_build(output, scroll=False)
        self.assertEqual(calls[1][0], "box")
        shown = calls[1][1]
        self.assertEqual(shown.count("error: fehler"), 12)
        self.assertIn("... und 3 weitere.", shown)

    def test_without_labelled_dialog_the_list_is_in_the_text(self):
        calls = self.run_build(COMPILE_ERROR, labelled=False)
        self.assertEqual(len(calls), 1)
        self.assertIn("Bar.h:12:10: fatal error", calls[0][1])

    def test_no_error_line_says_so(self):
        calls = self.run_build("Compiling a.o\r\nCompiling b.o\r\n")
        self.assertEqual(len(calls), 1)
        self.assertIn("Das Kompilieren ist fehlgeschlagen.", calls[0][1])
        self.assertIn("keine einzelne Fehlerzeile", calls[0][1])
        self.assertNotIn("Fehler gefunden", calls[0][1])

    def run_upload(self, output, hex_only=False, right=False):
        dialogs = Dialogs()
        ns = m08_namespace(P01=dialogs.P01)
        ns["Show_Upload_Failed"](output, hex_only, right)
        self.assertEqual(len(dialogs.calls), 1)
        return dialogs.calls[0]

    def test_upload_message_says_the_program_was_built(self):
        kind, text, flags, title = self.run_upload(UPLOAD_ERROR)
        self.assertEqual(title, "Hochladen fehlgeschlagen")
        self.assertIn("erfolgreich kompiliert, konnte aber nicht hochgeladen werden", text)
        self.assertIn("can't open device", text)
        self.assertIn("Ist die LichtMaschine angeschlossen", text)
        self.assertNotIn("rechte", text.lower())
        self.assertNotIn("Fehler gefunden", text)

    def run_esp32(self, output, devices, possible=()):  # v1.03: devices = {Anschluss: Typ}  # v1.06: possible = Anschlüsse, an denen nach dem USB-Chip ein ESP32 hängen kann
        dialogs = Dialogs()  # v1.03
        m07 = mock.MagicMock()  # v1.03
        m07.Port_Could_Be = lambda cp, typ: typ == "ESP32" and cp.device in possible  # v1.06
        if isinstance(devices, Exception):  # v1.03
            comports = mock.Mock(side_effect=devices)  # v1.05
        else:  # v1.03
            comports = mock.Mock(return_value=[mock.MagicMock(device=d) for d in devices])  # v1.05
        # with mock.patch("serial.tools.list_ports.comports", comports):  # v1.05  # v1.09 (entfallen)
        proggen = mock.MagicMock(M07_COM_Port=m07)  # v1.06
        with mock.patch("serial_transport.list_com_ports", comports), mock.patch.dict(sys.modules, {"proggen": proggen, "proggen.M07_COM_Port": m07}):  # v1.06  # v1.09
            ns = m08_namespace(P01=dialogs.P01, Device_Type_Of_Port=lambda d: devices[d])  # v1.03
            ns["Show_Upload_Failed"](output)  # v1.03
        self.assertEqual(len(dialogs.calls), 1)  # v1.03
        return dialogs.calls[0][1]  # v1.03

    def test_esp32_without_answer_names_the_other_ports(self):  # v1.03
        text = self.run_esp32(ESP32_ERROR, {"COM5": "ESP32", "COM4": "ESP32", "COM6": "Nano", "COM9": "ESP32"})  # v1.03
        self.assertIn("Am Anschluss COM5 hat kein ESP32 geantwortet. Weiterer ESP32 gefunden an: COM4, COM9.", text)  # v1.03
        self.assertIn("Taste BOOT", text)  # v1.03
        self.assertNotIn("COM6", text)  # v1.03
        self.assertNotIn("#", text)  # v1.03

    def test_possible_esp32_is_named_as_not_confirmed(self):  # v1.06
        text = self.run_esp32(ESP32_ERROR, {"COM5": "ESP32", "COM4": "ESP32", "COM6": "Nano", "COM7": "Nano"}, possible=("COM4", "COM5", "COM6"))
        self.assertIn("Weiterer ESP32 gefunden an: COM4.", text)
        self.assertIn("Auch möglich ist ein ESP32 an: COM6 (", text)
        self.assertNotIn("COM7", text)

    def test_upload_hint_names_the_setting_only_when_it_is_off(self):  # v1.07
        from headless import headless_usb_detect as UD  # v1.07
        for on in (True, False):  # v1.07
            with mock.patch.object(UD, "BRIDGE_PROVIDER", lambda: on):  # v1.07
                text = self.run_esp32(ESP32_ERROR, {"COM5": "ESP32"})  # v1.07
            self.assertEqual("ESP32 mit CH340 oder FTDI bei der Suche erkennen" in text, not on)  # v1.07

    def test_esp32_without_other_ports_names_only_the_button(self):  # v1.03
        for devices in ({"COM5": "ESP32", "COM6": "Nano"}, {}, OSError("Anschluesse nicht lesbar")):  # v1.03
            text = self.run_esp32(ESP32_ERROR, devices)  # v1.03
            self.assertNotIn("Weiterer ESP32", text)  # v1.03
            self.assertIn("Taste BOOT", text)  # v1.03

    def test_other_upload_errors_have_no_esp32_hints(self):  # v1.03
        busy = ESP32_ERROR.replace("Failed to connect to ESP32: No serial data received.", "Could not open COM5, the port is busy or doesn't exist.")  # v1.03
        for output in (UPLOAD_ERROR, PICO_BOOT_ERROR, busy):  # v1.03
            text = self.run_esp32(output, {"COM4": "ESP32"})  # v1.03
            self.assertNotIn("BOOT ", text)  # v1.03
            self.assertNotIn("Weiterer ESP32", text)  # v1.03

    def test_port_of_the_upload(self):  # v1.03
        f = m08_namespace()["Upload_Port_From_Output"]  # v1.03
        self.assertEqual(f("esptool.py v4.5.1\r\nSerial port COM7\r\nConnecting....\r\n"), "COM7")  # v1.03
        self.assertEqual(f("Serial port /dev/ttyUSB0:\n"), "/dev/ttyUSB0")  # v1.03
        self.assertEqual(f("Connecting....\n"), "")  # v1.03

    def test_upload_of_the_dcc_arduino(self):
        text = self.run_upload(UPLOAD_ERROR, right=True)[1]
        self.assertIn("Arduino für DCC, Selectrix oder LNet", text)
        self.assertNotIn("Ist die LichtMaschine angeschlossen", text)

    def test_hex_upload_does_not_claim_a_compilation(self):
        text = self.run_upload(HEX_ONLY_ERROR, hex_only=True)[1]
        self.assertIn("Das Programm konnte nicht hochgeladen werden.", text)
        self.assertNotIn("kompiliert", text)
        self.assertIn("Could not find the firmware file", text)

    def test_upload_without_a_recognised_line(self):
        text = self.run_upload(PICO_BOOT_ERROR)[1]
        self.assertNotIn("Meldung des Hochladens", text)

    def test_generic_message_has_no_old_hints(self):
        dialogs = Dialogs()
        m08_namespace(P01=dialogs.P01)["Show_Failed_Generic"]()
        text = dialogs.calls[0][1]
        for old in ("rechten Arduino", "Selextrix", "ser_open", "COMCOM"):
            self.assertNotIn(old, text)
        self.assertIn("https://forum.mobaledlib.de", text)


class WiringTests(unittest.TestCase):
    """Der Fehlerzweig von Compile_and_Upload_Prog_to_Arduino benutzt die neuen Funktionen (der Aufbau des ganzen Laufs braucht die Excel-Schicht und Hardware)"""

    def failed_branch(self):
        start = M08_SOURCE.index("def _Finish_Failed_Upload(")  # v1.12
        return M08_SOURCE[start:M08_SOURCE.index("    M30.EndProg()\r\n    return False", start)]  # v1.12

    def test_lines_come_from_the_output_of_the_command(self):
        code = [l for l in self.failed_branch().splitlines() if not l.lstrip().startswith("#")]
        joined = "\n".join(code)
        self.assertIn("_lines = Output_Lines(_Last_Output())", joined)
        self.assertNotIn("'lines'", joined)

    def test_order_of_the_messages(self):
        self.assertIn("Report_Failure(_lines, HexFile != '', Mode == 'Right')", self.failed_branch())
        start = M08_SOURCE.index("def Report_Failure(")
        body = M08_SOURCE[start:M08_SOURCE.index("\r\ndef ", start)]
        order = [body.index(x) for x in ("Upload_Failed_Only_in_Verify(_lines):", "Upload_Failed_Not_In_Sync(_lines):", "Failure_Stage(_lines, HexOnly)",
                                         "Show_Build_Failed(_lines, Device)", "Show_Upload_Failed(_lines, HexOnly, Right, Device)", "Show_Failed_Generic()")]
        self.assertEqual(order, sorted(order))

    def test_old_message_is_gone_from_the_code(self):
        for line in M08_SOURCE.splitlines():
            if "Kommunikationsprobleme" in line:
                self.assertTrue(line.lstrip().startswith("#"), "die alte Meldung ist nur noch als Kommentar vorhanden")

    def test_output_is_cleared_before_the_run(self):
        self.assertEqual(len([l for l in M08_SOURCE.splitlines() if l.strip().startswith("_Clear_Last_Output()")]), 1)
        self.assertLess(re.search(r"_Clear_Last_Output\(\)  # v1\.\d+", M08_SOURCE).start(), M08_SOURCE.index("DynDone = _Upload_Config_Only("))  # v1.12

    def test_the_new_functions_exist_once(self):
        tree = ast.parse(M08_SOURCE)
        for name in NEW_NAMES:
            self.assertEqual(len([n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]), 1, name)


class ExecuteShellTests(unittest.TestCase):
    """execute_shell_cmd merkt die Ausgabe in last_output (echter Prozess: echo)"""

    def run_cmd(self, cmd):
        source = read(PG_PATH)
        node = [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == "execute_shell_cmd"][0]
        ns = {}
        for sub in ast.walk(node):
            if isinstance(sub, ast.Name) and not hasattr(builtins, sub.id):
                ns.setdefault(sub.id, mock.MagicMock())
        ns.update(HPR=headless_process, logging=mock.MagicMock())
        exec(compile(textwrap.dedent(ast.get_source_segment(source, node)), "execute_shell_cmd", "exec"), ns)
        self_ = mock.MagicMock()
        self_.last_output = "ALT"
        self_.userbreak = False
        result = ns["execute_shell_cmd"](self_, cmd, "Test", empty_text=False)
        return self_, result, ns

    def test_output_is_kept(self):
        self_, result, ns = self.run_cmd("echo build-ok")
        self.assertIn("build-ok", self_.last_output)
        self.assertNotEqual(self_.last_output, "ALT")
        self.assertEqual(result, ns["M40"].Success)

    def test_failed_command_keeps_its_output(self):
        self_, result, ns = self.run_cmd("echo fehler-zeile && exit 3")
        self.assertIn("fehler-zeile", self_.last_output)
        self.assertEqual(result, ns["M40"].Failure)

    def test_source_marks(self):
        source = read(PG_PATH)
        self.assertEqual(source.count('self.last_output = ""  # v1.14'), 1)
        self.assertEqual(source.count('self.last_output = "".join(collected)  # v1.14'), 1)


class TranslationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from _web import web_i18n
        cls.web_i18n = web_i18n
        web_i18n.load_catalog(force=True)
        tree = ast.parse(M08_SOURCE)
        cls.keys = set()
        for fn in tree.body:
            # if isinstance(fn, ast.FunctionDef) and fn.name in ("Error_List_Text", "Show_Build_Failed", "Show_Upload_Failed", "Show_Failed_Generic"):  # v1.02 (entfallen)
            # if isinstance(fn, ast.FunctionDef) and fn.name in ("Error_List_Text", "Show_Build_Failed", "Show_Upload_Failed", "Show_Failed_Generic", "Broken_ESP32_Framework_Hint"):  # v1.03 (entfallen)
            if isinstance(fn, ast.FunctionDef) and fn.name in ("Error_List_Text", "Show_Download_Failed", "Show_Build_Failed", "Show_Upload_Failed", "Show_Failed_Generic", "Broken_ESP32_Framework_Hint", "ESP32_Connect_Hints"):  # v1.03  # v1.11
                for node in ast.walk(fn):
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "Get_Language_Str":
                        for sub in ast.walk(node.args[0]):
                            if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                                cls.keys.add(sub.value)

    def test_there_are_keys(self):
        self.assertGreaterEqual(len(self.keys), 20)

    def test_every_text_is_translated_in_all_languages(self):
        for key in sorted(self.keys):
            seen = set()
            for language in range(0, 7):
                with self.web_i18n.use_language(language):
                    out = self.web_i18n.tr(key)
                if language == 0:
                    self.assertEqual(out, key)
                else:
                    self.assertNotEqual(out, key, "Sprache %d: %s" % (language, key[:60]))
                    self.assertEqual(out.count("#1#"), key.count("#1#"), "Platzhalter %d: %s" % (language, key[:60]))
                seen.add(out)
            self.assertGreaterEqual(len(seen), 6, key[:60])

    def test_csv_file_format(self):
        # path = os.path.join(ROOT, "csv", "Web_Languages.csv")  # v1.06 (entfallen)
        path = os.path.join(ROOT, "csv", "Languages.csv")  # v1.06
        with open(path, "rb") as fh:
            raw = fh.read()
        self.assertEqual(raw[:3], b"\xef\xbb\xbf")
        # self.assertTrue(raw.endswith(b"\r\n"))  # v1.01 (entfallen)
        # self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"), "gemischte Zeilenenden")  # v1.01 (entfallen)
        self.assertTrue(raw.endswith(b"\n"))  # v1.01: Windows-Auschecken CRLF, Linux LF (Git speichert LF)
        self.assertIn(raw.count(b"\r\n"), (0, raw.count(b"\n")), "gemischte Zeilenenden")  # v1.01
        # rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";"))  # v1.06 (entfallen)
        rows = self.web_i18n.catalog_rows(path)  # v1.06
        keys = [r[0].replace("\r\n", "\n") for r in rows if r]
        for key in self.keys:
            self.assertEqual(keys.count(key) <= 1, True, "doppelter Schlüssel: " + key[:60])
        # for row in rows[1:]:  # v1.06 (entfallen)
        for row in rows:  # v1.06
            if row and row[0] in self.keys:
                self.assertEqual(len(row), 7, row[0][:60])

    def test_no_translation_uses_the_old_wording(self):
        for key in self.keys:
            for language in range(0, 7):
                with self.web_i18n.use_language(language):
                    out = self.web_i18n.tr(key)
                self.assertNotIn("rechten Arduino", out)
                self.assertNotIn("Lichtmaschine", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
