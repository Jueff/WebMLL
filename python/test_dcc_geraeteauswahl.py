# Datei-Version: 1.02 (2026-12-27) - test_dcc_geraeteauswahl.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dcc_geraeteauswahl.py
# Path:           test_dcc_geraeteauswahl.py
# Version:        1.02
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-27  Alter Dialog entfernt: Frage als Meldung mit drei Knöpfen, Umstecken mit der Geräteauswahl der LichtMaschine; automatischer Ablauf mit den echten Fenstern
#   1.01  2026-12-27  Die Meldung zum Umstecken an den linken Arduino wird mit dem echten Dialog geöffnet
#   1.00  2026-12-26  Neu: Geräteauswahl für den rechten Arduino (DCC, Selectrix, LNet; Issue 282) mit SelectDevice statt des alten COM-Port-Dialogs;
#                     Erkennung des rechten Arduino an seiner Startmeldung (Query_Start_Message); Knopf 'DCC Programm installieren' in den Hardware Optionen
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_dcc_geraeteauswahl.py

Startet die echte Arbeitsmappe ohne Oberfläche und öffnet mit M07_COM_Port_New.USB_Port_Dialog(COMPrtR_COL) den echten Dialog der Geräteauswahl in einem echten nicegui.Client. Die Klicks
kommen über die Ereignisse der Elemente. Ersetzt werden nur die Anschlussliste und alles, was einen Anschluss öffnet (Abfrage, Startmeldung, Blinken, Bootloader); ein echter Anschluss wird nie geöffnet.
Nicht geprüft: Browser, echte Arduinos."""
import asyncio
import os
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
sys.path.insert(0, ROOT)
from headless import headless_tempdir  # noqa: E402
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
os.chdir(ROOT)

NANO, ESP32, PICO = (0x1A86, 0x7523, "USB-SERIAL CH340"), (0x10C4, 0xEA60, "Silicon Labs CP210x USB to UART Bridge"), (0x2E8A, 0x000A, "USB Serial Device")
LED_NANO = ({"ver": "3.5.0", "board": "Nano", "date": "", "text": ""}, None)          # klassische Antwort der LichtMaschine auf '#?'
SILENT = (None, None)                                                                 # der rechte Arduino antwortet nicht


def port(device, kind):
    vid, pid, text = kind
    return SimpleNamespace(device=device, description="%s (%s)" % (text, device), hwid="USB VID:PID=%04X:%04X" % (vid, pid), vid=vid, pid=pid, serial_number="", manufacturer="", product="")


def started(typ, ver):
    """Ergebnis von Query_Start_Message für den rechten Arduino"""
    return None, {"type": typ, "platform": "DCC", "ver": ver, "start": True}
CABLE = "Bitte zuerst das USB-Kabel an den rechten Arduino (%s) anschließen."


class FakeSerial:
    """Nano, der nach dem Reset über DTR chunks sendet (die echte serial_transport.pulse_nano_reset schaltet DTR)"""
    def __init__(self, chunks):
        self.chunks, self.queue, self.written, self.resets, self.closed, self._dtr, self.rts = chunks, [], [], 0, False, False, False

    @property
    def dtr(self):
        return self._dtr

    @dtr.setter
    def dtr(self, value):
        if value and not self._dtr:
            self.resets += 1
            self.queue = list(self.chunks)
        self._dtr = value

    in_waiting = 0

    def reset_input_buffer(self):
        self.queue = []

    def read(self, _size=1):
        return self.queue.pop(0) if self.queue else b""

    def write(self, data):
        self.written.append(data)
        return len(data)

    def flush(self):
        pass

    def close(self):
        self.closed = True


class StartMessageTests(unittest.TestCase):
    def setUp(self):
        import proggen.M07_COM_Port_New as M07New
        self.N = M07New
        self.addCleanup(M07New.OTHER_TYPES.clear)
        self.addCleanup(M07New.M07.SERVO_PORTS.clear)

    def query(self, *chunks, connection=None):
        ser = FakeSerial(chunks)
        with mock.patch.object(self.N, "_Open_Serial", lambda *a, **k: ser), mock.patch.object(self.N, "_Main_Connection", lambda _p: (connection, None)):
            return ser, self.N.Query_Start_Message("COM6", 0.2)

    def test_messages_of_the_delivered_hex_files(self):
        for message, typ, ver in ((b"\nDCC_Rail_Decoder Serial Version 1.61\n", "DCC_INTERFACE", "1.61"), (b" Init Done\n\nLNet_Decoder Serial Version 1.2\n", "LNET_INTERFACE", "1.2"),
                                  (b"\nSelectrix_Interface 1.5\n", "SX_INTERFACE", "1.5"), (b"\nSelectrix_Interface\r\n", "SX_INTERFACE", ""),
                                  (b"\nDCC_Rail_Decoder Serial Version 1.62 AM328(DA:O)\n", "DCC_INTERFACE", "1.62")):
            with self.subTest(message=message):
                ser, (nano, fw) = self.query(message[:9], message[9:])                # in zwei Teilen empfangen
                self.assertIsNone(nano)
                self.assertEqual(fw, {"type": typ, "platform": "DCC", "ver": ver, "start": True})
                self.assertEqual((ser.resets, ser.written, ser.closed, ser.dtr, ser.rts), (1, [], True, False, False))

    def test_hex_files_contain_the_messages(self):
        """Die Namen stehen wirklich in den mitgelieferten hex-Dateien"""
        for name, message in (("DCC", b"DCC_Rail_Decoder"), ("LNet", b"LNet_Decoder"), ("Selectrix", b"Selectrix_Interface")):
            data = bytearray()
            with open(os.path.join(ROOT, "libraries", "MobaLedLib", "firmware", "23_A.%s_Interface.hex" % name), encoding="ascii") as fh:
                for line in fh:
                    rec = bytes.fromhex(line.strip()[1:])
                    if rec[3] == 0:
                        data += rec[4:4 + rec[0]]
            self.assertIn(message, data)

    def test_lichtmaschine_at_start(self):
        _ser, (nano, fw) = self.query(b"\r\nLEDs_AutoProg Ver 3: Nano 3.5.0 01.12.26 10:00\r\n")
        self.assertIsNone(fw)
        self.assertEqual((nano["board"], nano["ver"]), ("Nano", "3.5.0"))

    def test_unknown_or_incomplete_message(self):
        for chunks in ((), (b"Hello World\n",), (b"\xff\xfe\x00\n",), (b"DCC_Rail_Decoder Serial Version 1.",)):
            with self.subTest(chunks=chunks):
                self.assertEqual(self.query(*chunks)[1], (None, None))

    def test_active_connection_is_not_reset(self):
        ser, result = self.query(b"DCC_Rail_Decoder Serial Version 1.61\n", connection=SimpleNamespace(ARDUINO_startmessage="#?LEDs_AutoProg Ver 3: Nano 3.5.0 a b,20"))
        self.assertEqual((ser.resets, result[0]["ver"], result[1]), (0, "3.5.0", None))


class RightArduinoDialogTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.F00_mainbuttons as F00
        import proggen.M02_Public as M02
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        import proggen.M25_Columns as M25
        from _web import web_dialogs as wd
        cls.F00, cls.M02, cls.M07, cls.M07New, cls.M25, cls.wd = F00, M02, M07, M07New, M25, wd

    async def asyncSetUp(self):
        from nicegui import Client, core
        from nicegui.page import page
        self.ws = next(s for s in self.wb.sheets if s.Name == "DCC")
        self.ws.Activate()
        self.M25.Col_from_Sheet = ""
        self.M25.Make_sure_that_Col_Variables_match(self.ws)
        self.right, self.left, self.build = self.M25.COMPrtR_COL, self.M25.COMPort_COL, self.M25.BUILDOP_COL
        self.saved = {col: str(self.cell(col)) for col in (self.right, self.left, self.build)}
        self.answers, self.queried, self.boot, self.starts, self.start_queries = {}, [], [], {}, []
        self.form = self.F00.Select_COM_Port_UserForm

        def query(dev, *_a, **_k):
            self.queried.append(dev)
            return self.answers.get(dev, SILENT)

        def start(dev, *_a, **_k):
            self.start_queries.append(dev)
            return self.starts.get(dev, SILENT)

        N = self.M07New
        for target, name, value in ((N, "Query_Nano_Device", query), (N, "Query_Start_Message", start), (N, "Query_Info", lambda dev, *a, **k: query(dev)), (N, "Query_Nano_Bootloader", lambda dev: self.boot.append(dev)),
                                    (N, "Ident_Send_Keepalive", lambda *a: None), (N, "_Ident_Send_Cmd", lambda *a: None), (N, "_Ident_Post", lambda *a: None),
                                    (N.P01.Application, "OnTime", lambda *a, **k: None), (N.serial, "Serial", mock.Mock(side_effect=AssertionError("echter Anschluss geöffnet"))),
                                    (core, "loop", asyncio.get_running_loop())):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.client = Client(page("/"))
        self.wd.set_bridge(asyncio.get_running_loop(), self.client)
        self.addCleanup(self.wd.clear_bridge)
        self.addCleanup(self.restore)

    def restore(self):
        for col, value in self.saved.items():
            self.ws.CellDict[self.M02.SH_VARS_ROW, col] = value

    def cell(self, col):
        return str(self.ws.Cells(self.M02.SH_VARS_ROW, col)).strip()

    def attach(self, *ports):
        p = mock.patch.object(self.M07.portlist, "comports", lambda include_links=False: list(ports))
        p.start()
        self.addCleanup(p.stop)

    # ---------------------------------------------------------------- Bedienung
    def elements(self, kind):
        return [e for e in self.client.elements.values() if type(e).__name__ == kind and not e.is_deleted]

    def texts(self):
        return [e.text for e in self.elements("Label")]

    async def until(self, condition, what):
        for _ in range(300):
            if condition():
                return
            await asyncio.sleep(0.02)
        self.fail("nicht eingetreten: %s, Texte: %s" % (what, self.texts()))

    async def click(self, text):
        button = [b for b in self.elements("Button") if b.text == text][-1]
        listener = next(x for x in button._event_listeners.values() if x.type == "click")
        button._handle_event({"listener_id": listener.id, "args": {}})
        await asyncio.sleep(0.05)

    async def open(self, value, call=None):
        """Trägt value als rechten Anschluss ein und öffnet den Dialog im Arbeits-Thread wie beim Hochladen. Rückgabe: Aufgabe mit dem Ergebnis"""
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.right] = value
        task = asyncio.create_task(asyncio.to_thread(call or self.M07New.USB_Port_Dialog, self.right))
        self.addAsyncCleanup(self.close, task)
        await self.until(lambda: task.done() or (self.form._ui and self.form._ui.get("render_list")), "Dialog offen")
        if task.done():
            self.fail("Dialog nicht geöffnet: %r" % (task.result(),))
        await self.until(lambda: self.form._info_thread is None, "Abfragen beendet")
        self.form._compute_new()                                                      # wie der Zeitgeber des Dialogs (hier abgeschaltet)
        self.form._ui["render_list"]()
        return task

    async def close(self, task):
        """Nach einem fehlgeschlagenen Test: den Dialog schließen, damit er den nächsten Test nicht stört"""
        for dialog in self.elements("Dialog"):
            dialog.submit(None)
        await asyncio.wait([task], timeout=10)

    async def result(self, task):
        return await asyncio.wait_for(task, 10)

    def rows(self):
        return {r["dev"]: r["typ"] for r in self.form._rows}

    # ---------------------------------------------------------------- Tests
    async def test_only_nanos_with_text_image_and_group(self):
        self.attach(port("COM3", NANO), port("COM5", PICO), port("COM9", ESP32))
        task = await self.open("COM?")
        self.assertEqual(self.rows(), {"COM3": "DCC"})
        texts = self.texts()
        self.assertIn("DCC/Selectrix/LNet Arduino", texts)                            # Überschrift der Gruppe
        self.assertTrue(any("COM Port" in t and "DCC Arduino" in t for t in texts), texts)
        self.assertEqual([str(i.source) for i in self.elements("Image")], ["/mll_images/DCC_Image.png"])
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "images", "DCC_Image.png")))
        await self.click(self.button(2))
        self.assertFalse(await self.result(task))

    def button(self, number):
        """Beschriftung des Knopfs im Dialog (2 = Abbruch, 3 = OK), übersetzt wie im Dialog"""
        from _web.forms import select_com_port as W
        return dict(W.split_buttons(self.M07New.M09.Get_Language_Str(' ; A Abbruch; O Ok')))[number]

    async def test_ok_enters_only_the_right_port(self):
        self.attach(port("COM3", NANO))
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.left] = "COM8"
        before = self.cell(self.build)
        task = await self.open("COM?")
        await self.click(self.button(3))
        self.assertTrue(await self.result(task))
        self.assertEqual((self.cell(self.right), self.cell(self.left), self.cell(self.build)), ("COM3", "COM8", before))
        self.assertEqual(self.start_queries, ["COM3"])                                # auch die Startmeldung
        self.assertEqual(self.boot, ["COM3"])                                         # Bootloader erst bei OK, nur am gewählten Anschluss

    async def test_cancel_keeps_the_sheet(self):
        self.attach(port("COM3", NANO))
        task = await self.open("*COM7")
        await self.click(self.button(2))
        self.assertFalse(await self.result(task))
        self.assertEqual((self.cell(self.right), self.boot, self.start_queries), ("*COM7", [], []))

    async def test_forced_dialog_preselects_the_port_of_the_sheet(self):
        self.attach(port("COM3", NANO), port("COM6", NANO))

        def upload(column):                                                           # wie Compile_and_Upload_Prog_to_Right_Arduino: der Anwender soll wählen
            self.M07.Force_Port_Dialog(column)
            return self.M07.Check_USB_Port_with_Dialog(column)
        task = await self.open("COM6", upload)
        self.assertEqual(self.form._sel_dev, "COM6")
        await self.click(self.button(3))
        self.assertTrue(await self.result(task))
        self.assertEqual(self.cell(self.right), "COM6")

    async def test_lichtmaschine_is_not_preselected_and_needs_confirmation(self):
        self.attach(port("COM3", NANO), port("COM6", NANO))
        self.answers["COM3"] = LED_NANO
        task = await self.open("COM3")                                                # gespeichert ist der Anschluss, an dem jetzt die LichtMaschine steckt
        self.assertEqual(self.rows(), {"COM6": "DCC", "COM3": "Servo"})
        self.form._sel_dev = "COM3"                                                   # Klick auf die LichtMaschine
        await self.click(self.button(3))
        await self.until(lambda: any("DCC/Selectrix/LNet Arduino" in t and "COM3" in t for t in self.texts()), "Sicherheitsabfrage")
        self.assertFalse(task.done())
        no = [b.text for b in self.elements("Button")][-1]
        await self.click(no)                                                          # Nein: der Dialog bleibt offen, nichts wird zurückgesetzt
        self.assertFalse(task.done())
        self.assertEqual(self.boot, [])
        await self.click(self.button(2))
        self.assertFalse(await self.result(task))

    async def test_right_arduinos_are_accepted_without_question(self):
        for typ, name in (("DCC_INTERFACE", "DCC Arduino"), ("SX_INTERFACE", "Selectrix Arduino"), ("LNET_INTERFACE", "LNet Arduino")):
            with self.subTest(typ=typ):
                self.attach(port("COM3", NANO))
                self.starts["COM3"] = started(typ, "1.5")
                task = await self.open("COM?")
                await self.click(self.button(3))
                self.assertTrue(await self.result(task))
                row = self.form._row("COM3")
                self.assertEqual((row["typ"], row["shown"], row["confirm"]), ("DCC", name, False))
                self.assertEqual(self.form._info_version("COM3"), "1.5")
                self.assertIsNone(self.form._ident_board(row))                        # kein ~MLLIDENT, das Gerät versteht keine Befehle
                self.assertNotIn("COM3", self.M07New.OTHER_TYPES)

    async def test_lichtmaschine_found_by_start_message_needs_confirmation(self):
        self.attach(port("COM3", NANO))
        self.starts["COM3"] = LED_NANO
        task = await self.open("COM?")
        await self.click(self.button(3))
        await self.until(lambda: any("DCC/Selectrix/LNet Arduino" in t and "COM3" in t for t in self.texts()), "Sicherheitsabfrage")
        self.assertEqual((task.done(), self.boot), (False, []))

    async def test_dialog_of_the_lichtmaschine_warns_about_the_right_arduino(self):
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.build] = self.M02.BOARD_NANO_NEW
        self.attach(port("COM3", NANO))
        self.starts["COM3"] = started("DCC_INTERFACE", "1.61")
        task = await self.open("COM?", lambda _col: self.M07New.USB_Port_Dialog(self.left))
        self.assertEqual((self.rows(), self.start_queries), ({"COM3": "Classic"}, []))     # beim Suchen kein Reset
        await self.click(self.button(3))
        await self.until(lambda: any("DCC Arduino" in t and "COM3" in t for t in self.texts()), "Sicherheitsabfrage")
        no = [b.text for b in self.elements("Button")][-1]
        await self.click(no)
        self.assertEqual((task.done(), self.boot, self.rows()), (False, [], {"COM3": "Servo"}))
        self.form._info_one("COM3", "nano")                                           # eine noch wartende Abfrage mit '#?' löscht das Ergebnis nicht
        self.assertEqual(self.form._info_version("COM3"), "1.61")
        self.form._sel_dev = "COM3"
        await self.click(self.button(3))                                              # zweites OK: ohne weiteren Reset wieder die Frage
        await self.until(lambda: sum("DCC Arduino" in t and "COM3" in t for t in self.texts()) > 0, "Sicherheitsabfrage")
        self.assertEqual((task.done(), self.start_queries), (False, ["COM3"]))

    async def test_cancel_while_reading_the_start_message(self):
        import threading
        self.attach(port("COM3", NANO))
        go = threading.Event()
        self.addCleanup(go.set)
        with mock.patch.object(self.M07New, "Query_Start_Message", lambda dev: (self.start_queries.append(dev), go.wait(5), SILENT)[2]):
            task = await self.open("COM?")
            await self.click(self.button(3))
            await self.until(lambda: self.start_queries, "Startmeldung wird gelesen")
            await self.click(self.button(3))                                          # zweites OK: keine zweite Abfrage
            await self.click(self.button(2))
            self.assertFalse(await self.result(task))
            go.set()
            await self.until(lambda: not self.form._start_busy, "Abfrage beendet")
            await asyncio.sleep(0.1)
        self.assertEqual((self.start_queries, self.boot, self.cell(self.right)), (["COM3"], [], "COM?"))

    async def test_wrong_device_at_the_stored_port_is_locked(self):
        self.attach(port("COM9", ESP32), port("COM3", NANO))
        self.ws._port_type_checked = set()
        self.M07._PORT_TYPE_CACHE.clear()
        task = await self.open("COM9", self.M07.Check_USB_Port_with_Dialog)           # Check_Port_Type_Once öffnet den Dialog
        self.assertFalse(self.form._is_selectable(self.form._row("COM9")))
        self.assertEqual(self.form._sel_dev, "COM3")
        await self.click(self.button(3))
        self.assertTrue(await self.result(task))
        self.assertEqual(self.cell(self.right), "COM3")

    async def test_ok_without_device_is_cancel(self):
        self.attach()
        task = await self.open("COM?")
        await self.click(self.button(3))
        self.assertFalse(await self.result(task))
        self.assertEqual(self.cell(self.right), "COM?")

    async def test_sheet_with_wlan_lichtmaschine_uses_the_same_dialog(self):
        self.attach(port("COM3", NANO))
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.build] = "WLAN"                   # der WLAN-Fall betrifft nur die Hauptspalte
        task = await self.open("COM?")
        self.assertEqual(self.rows(), {"COM3": "DCC"})
        await self.click(self.button(2))
        await self.result(task)

    async def test_detect_com_port_returns_the_port(self):
        self.attach(port("COM3", NANO))
        task = await self.open("COM?", lambda _col: self.M07New.Detect_Com_Port(True, "DCC"))
        await self.click(self.button(3))
        self.assertEqual(await self.result(task), "COM3")
        self.assertEqual(self.cell(self.right), "COM?")

    # ---------------------------------------------------------------- Meldung zum Umstecken an den linken Arduino (v1.02)
    async def replug(self, stored, call=None):
        """Öffnet die Meldung zum Umstecken; am Rechner hängt der linke Arduino (COM7), im Blatt steht stored"""
        import proggen.M08_ARDUINO as M08
        self.attach(port("COM7", NANO))
        self.answers["COM7"] = LED_NANO
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.build] = self.M02.BOARD_NANO_NEW
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.left] = stored
        task = asyncio.create_task(asyncio.to_thread(call or M08.Display_Connect_to_Left_Arduino))
        self.addAsyncCleanup(self.close, task)
        await self.until(lambda: task.done() or (self.form._ui and self.form._ui.get("render_list")), "Geräteauswahl offen")
        self.assertFalse(task.done(), task.done() and repr(task.exception()))
        await self.until(lambda: self.form._info_thread is None, "Abfragen beendet")
        self.form._compute_new()
        self.form._ui["render_list"]()
        return task

    async def test_replug_message_is_the_device_selection(self):
        task = await self.replug("COM3")
        self.assertIn("Linken (LED) Arduino anstecken", self.texts())
        self.assertTrue(any("an den linken Arduino angeschlossen" in t for t in self.texts()), self.texts())
        self.assertIn("/mll_images/led_usb_image.png", [str(i.source).lower() for i in self.elements("Image")])
        self.assertEqual(self.form._sel_dev, "COM7")
        await self.click(self.button(3))
        self.assertIs(await self.result(task), True)
        self.assertEqual(self.cell(self.left), "COM7")                                # der gewählte Anschluss steht im Blatt
        self.assertTrue(self.M07.Check_USB_Port_with_Dialog(self.left))               # das Hochladen fragt nicht noch einmal
        self.assertEqual(self.elements("Dialog"), [])

    async def test_cancel_in_the_replug_message_keeps_the_port(self):
        task = await self.replug("COM3")
        await self.click(self.button(2))
        self.assertIs(await self.result(task), False)
        self.assertEqual(self.cell(self.left), "COM3")

    # ---------------------------------------------------------------- Frage vor der Installation (v1.02)
    async def question(self, call):
        task = asyncio.create_task(asyncio.to_thread(call))
        self.addAsyncCleanup(self.close, task)
        await self.until(lambda: task.done() or self.elements("Button"), "Frage offen")
        self.assertFalse(task.done(), task.done() and repr(task.exception()))
        return task

    async def answer(self, start):
        """Klickt den Knopf der Frage, dessen Beschriftung mit start beginnt (dahinter steht der Kürzel-Buchstabe)"""
        await self.click(next(b.text for b in self.elements("Button") if b.text.startswith(start)))

    async def test_question_of_the_automatic_flow_names_the_cable(self):
        import proggen.M08_ARDUINO as M08
        for label, expected in (("Ja", False), ("Installieren", True)):
            with self.subTest(label=label):
                task = await self.question(M08.Ask_To_Upload_the_Right_Arduino_Prog)
                self.assertEqual([b.text.split(" (")[0] for b in self.elements("Button")], ["Ja", "Installieren", "Abbrechen"])
                self.assertEqual([b.text.split(" (")[0] for b in self.elements("Button") if "mll-default" in b.classes], ["Ja"])
                self.assertTrue(any(CABLE % "DCC" in t for t in self.texts()), self.texts())
                await self.answer(label)
                self.assertIs(await self.result(task), expected)

    async def test_cancel_in_the_question_ends_the_program(self):
        import proggen.M08_ARDUINO as M08
        with mock.patch.object(M08.M30, "EndProg") as end:
            task = await self.question(M08.Ask_To_Upload_the_Right_Arduino_Prog)
            await self.answer("Abbrechen")
            await self.result(task)
        end.assert_called_once_with()

    # ---------------------------------------------------------------- automatischer Ablauf mit LichtMaschine (v1.02)
    async def automatic(self, uploads):
        """Upload_the_Right_Arduino_Prog_if_needed mit den echten Fenstern; ersetzt wird nur das Übersetzen und Hochladen des rechten Arduino"""
        import proggen.M06_Write_Header as M06
        import proggen.M08_ARDUINO as M08
        for target, name, stub in ((M06, "Ext_AddrTxt_Used", lambda: True), (M08, "Compile_and_Upload_Prog_to_Right_Arduino", lambda: uploads.append("rechts") or True),
                                   (M08.M30, "Get_Current_Platform_Bool", lambda _n: True)):
            p = mock.patch.object(target, name, stub)
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.ws.CellDict.__setitem__, (self.M02.SH_VARS_ROW, self.M25.R_UPLOD_COL), self.cell(self.M25.R_UPLOD_COL))
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.M25.R_UPLOD_COL] = ""
        task = await self.question(M08.Upload_the_Right_Arduino_Prog_if_needed)
        return task

    async def test_automatic_flow_installs_and_asks_for_the_left_arduino_once(self):
        uploads = []
        self.attach(port("COM7", NANO))
        self.answers["COM7"] = LED_NANO
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.build] = self.M02.BOARD_NANO_NEW
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.left] = "COM3"
        task = await self.automatic(uploads)
        await self.answer("Installieren")
        await self.until(lambda: task.done() or (self.form._ui and self.form._ui.get("render_list")), "Geräteauswahl offen")
        await self.until(lambda: self.form._info_thread is None, "Abfragen beendet")
        self.form._compute_new()
        self.form._ui["render_list"]()
        self.assertEqual(uploads, ["rechts"])
        await self.click(self.button(3))
        self.assertIs(await self.result(task), True)                                  # weiter mit der LichtMaschine
        self.assertEqual(self.cell(self.left), "COM7")
        self.assertTrue(self.M07.Check_USB_Port_with_Dialog(self.left))
        self.assertEqual(self.elements("Dialog"), [])

    async def test_automatic_flow_already_installed(self):
        uploads = []
        task = await self.automatic(uploads)
        await self.answer("Ja")
        self.assertIs(await self.result(task), True)
        self.assertEqual((uploads, self.cell(self.M25.R_UPLOD_COL)), ([], "R OK"))

    async def test_type_changed_while_replugging_creates_the_header_again(self):
        """Wird beim Umstecken der Typ der LichtMaschine umgestellt, gehört die schon erzeugte Kopfdatei zum alten Typ"""
        import proggen.M08_ARDUINO as M08
        self.addCleanup(self.ws.CellDict.__setitem__, (self.M02.SH_VARS_ROW, self.build), self.cell(self.build))
        for new_board, restarted in ((self.M02.BOARD_ESP32, 1), (self.M02.BOARD_NANO_NEW, 0)):
            with self.subTest(board=new_board):
                self.ws.CellDict[self.M02.SH_VARS_ROW, self.build] = self.M02.BOARD_NANO_NEW

                def replug(board=new_board):
                    self.ws.CellDict[self.M02.SH_VARS_ROW, self.build] = board
                    return True
                with mock.patch.object(M08, "Upload_the_Right_Arduino_Prog_if_needed", replug), mock.patch.object(M08, "Restart_With_New_Board") as restart, \
                        mock.patch.object(M08, "Compile_and_Upload_Prog_to_Arduino") as upload:
                    M08.Compile_and_Upload_LED_Prog_to_Arduino()
                self.assertEqual((restart.call_count, upload.call_count), (restarted, 1 - restarted))

    # ---------------------------------------------------------------- Knopf 'DCC Programm installieren'
    def set_right_board(self, value):
        self.addCleanup(self.ws.CellDict.__setitem__, (self.M02.SH_VARS_ROW, self.M25.BUILDOpRCOL), str(self.cell(self.M25.BUILDOpRCOL)))
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.M25.BUILDOpRCOL] = value

    async def options_dialog(self):
        """Öffnet das echte Fenster Hardware Optionen mit dem echten Zustand des Blatts. Rückgabe: Aufgabe mit dem Ergebnis (Art, Aktion, Werte)"""
        from _web.forms import options
        opt = self.F00.UserForm_Options
        self.ws.CellDict[self.M02.SH_VARS_ROW, self.build] = self.M02.BOARD_NANO_NEW
        spec = opt._web_spec(False)
        task = asyncio.create_task(options._options_async(spec, opt._web_prepare()))
        self.addAsyncCleanup(self.close, task)
        await self.until(lambda: self.elements("Dialog") or task.done(), "Optionen offen")
        if task.done():
            self.fail("Optionen nicht geöffnet: %r" % (task.exception(),))
        return task

    def panel(self, name):
        """Elemente im Reiter name"""
        panel = next(e for e in self.elements("TabPanel") if e.props["name"] == name)
        return [e for e in panel.descendants() if type(e).__name__ in ("Button", "Radio", "Checkbox", "Label")]

    async def test_options_tab_has_only_the_install_button(self):
        task = await self.options_dialog()
        self.assertEqual([(type(e).__name__, e.text) for e in self.panel("DCC Arduino")], [("Label", CABLE % "DCC"), ("Button", "DCC Programm installieren")])
        self.assertIn("/mll_images/DCC_Image.png", [str(i.source) for i in self.elements("Image")])
        await self.click("DCC Programm installieren")
        self.assertEqual((await self.result(task))[:2], ("action", "__ProInstall_Button_Click"))

    async def test_button_follows_the_protocol(self):
        task = await self.options_dialog()
        protocol = next(e for e in self.elements("Select") + self.elements("Radio") + self.elements("Toggle") if "LNet" in e.options and "DCC" in e.options)
        for name in ("LNet", "Selectrix", "DCC"):
            protocol.set_value(name)
            self.assertEqual([e.text for e in self.panel("DCC Arduino")], [CABLE % name, name + " Programm installieren"])
        await self.close(task)

    async def test_button_tells_to_replug_only_after_success(self):
        import proggen.M08_ARDUINO as M08
        for success in (True, False):
            with mock.patch.object(M08, "Compile_and_Upload_Prog_to_Right_Arduino", lambda ok=success: ok), mock.patch.object(M08, "Display_Connect_to_Left_Arduino") as replug:
                self.F00.UserForm_Options._CUserForm_Options__ProInstall_Button_Click()
            self.assertEqual(replug.call_count, int(success))

    async def install(self, value, uploads):
        """Klick auf den Knopf (Handler der Optionen) mit value als rechtem Anschluss; ersetzt wird nur der Upload nach der Geräteauswahl"""
        import proggen.M08_ARDUINO as M08
        import proggen.M28_Diverse as M28

        def upload(ino, column, _build, _src, HexFile="", **_k):
            if not self.M07.Check_USB_Port_with_Dialog(column):                       # wie Check_If_Arduino_could_be_programmed_and_set_Board_type
                return False
            uploads.append((ino, self.cell(column), os.path.basename(HexFile)))
            return True
        for target, name, stub in ((M08, "Compile_and_Upload_Prog_to_Arduino", upload), (M28, "Is_PlatformIO", lambda: True),
                                   (M08, "Display_Connect_to_Left_Arduino", lambda: True),
                                   (M08, "Ask_To_Upload_the_Right_Arduino_Prog", mock.Mock(side_effect=AssertionError("Frage vor der Geräteauswahl")))):
            p = mock.patch.object(target, name, stub)
            p.start()
            self.addCleanup(p.stop)
        return await self.open(value, lambda _col: self.F00.UserForm_Options._CUserForm_Options__ProInstall_Button_Click())

    async def test_install_opens_the_selection_every_time(self):
        """Auch nach einem Abbruch (das Blatt enthält dann *COM3) folgt beim nächsten Klick wieder die Geräteauswahl, kein stiller Upload"""
        self.attach(port("COM3", NANO), port("COM6", NANO))
        uploads = []
        for value in ("COM3", "*COM3", "COM?", ""):
            with self.subTest(value=value):
                task = await self.install(value, uploads)
                await self.click(self.button(2))
                await self.result(task)
                self.assertEqual((uploads, self.cell(self.right)), ([], "*COM3" if "COM3" in value else value))
        task = await self.install("*COM3", uploads)
        self.assertEqual(self.form._sel_dev, "COM3")                                  # der letzte Anschluss ist vorgewählt
        await self.click(self.button(3))
        await self.result(task)
        self.assertEqual(uploads, [("23_A.DCC_Interface.ino", "COM3", "23_A.DCC_Interface.hex")])

    async def test_board_of_the_selected_nano_is_entered(self):
        M02 = self.M02
        self.set_right_board("")
        for stored, detected, expected in ((M02.BOARD_UNO_NORM, M02.BOARD_NANO_OLD, M02.BOARD_NANO_OLD), (M02.BOARD_NANO_NEW, M02.BOARD_NANO_FULL, M02.BOARD_NANO_FULL),
                                           (M02.BOARD_NANO_OLD, None, M02.BOARD_NANO_OLD), (M02.BOARD_UNO_NORM, None, M02.BOARD_NANO_NEW), ("", None, M02.BOARD_NANO_NEW)):
            with self.subTest(stored=stored, detected=detected), mock.patch.object(self.M07New, "Query_Nano_Bootloader", lambda _dev, board=detected: board):
                self.attach(port("COM3", NANO))
                self.set_right_board(stored)
                left = self.cell(self.build)
                task = await self.open("COM?")
                await self.click(self.button(3))
                self.assertTrue(await self.result(task))
                self.assertEqual((self.cell(self.M25.BUILDOpRCOL), self.cell(self.build)), (expected, left))

    async def test_cancel_keeps_the_board(self):
        self.attach(port("COM3", NANO))
        self.set_right_board(self.M02.BOARD_UNO_NORM)
        task = await self.open("COM?")
        await self.click(self.button(2))
        self.assertFalse(await self.result(task))
        self.assertEqual(self.cell(self.M25.BUILDOpRCOL), self.M02.BOARD_UNO_NORM)


if __name__ == "__main__":
    unittest.main()
