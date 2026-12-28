# Datei-Version: 1.08 (2026-12-28) - test_sheet_connection.py
# ----------------------------------------------------------------------------------------------
# Name:           test_sheet_connection.py
# Path:           test_sheet_connection.py
# Version:        1.08
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.08  2026-12-28  Verbinden nach dem Hochladen per USB (Pull Request 462): kurze Wartezeit, weitere Versuche, solange der Anschluss fehlt. Zeilen mit '# v1.08'
#   1.07  2026-12-28  USB oder WLAN je Blatt (7.01, Issue 65, Schritt 6)
#   1.06  2026-12-25  Doppelter Aufruf von Setup übertragen und Verbinden bei laufendem Vorgang (upload.py 1.02, connection.py 1.02). Zeilen mit '# v1.06'
#   1.05  2026-12-25  Version 6.74 (Issue 234): _start_sheet_conn kommt aus _web/main/table.py. Zeilen mit '# v1.05'
#   1.04  2026-12-25  Version 6.70 (Issue 234): laedt die Klasse Connection aus _web/main/ statt den Quelltext von webmobaledlib.py; dazu Kopfzeile, Hochladen und Start. Zeilen mit '# v1.04'
#   1.03  2026-12-21  Verbinden nach dem Hochladen (connect_after_upload, webmobaledlib 6.53): wechselt das Blatt, bevor die Verbindung steht, gehoert sie zum neuen Blatt. Zeilen mit '# v1.03'. Die Anpassung nach dem Blattwechsel laeuft im Kontext des Clients (_start_sheet_conn), ui.notify scheiterte in der blossen Aufgabe.
#   1.02  2026-12-15  _startmessage_type mit auslesen: _connected_type_ok nutzt sie seit webmobaledlib 6.32 (Pull Request 182). Zeilen mit '# v1.02'
#   1.01  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.00  2026-11-27  Neu: Blattwechsel baut die Verbindung des Blatts auf (webmobaledlib 5.70, sync_connection_to_sheet): anderer Anschluss, gleicher Anschluss, Anschluss fehlt,
#                     Blatt ohne eigene Verbindung und anderer Typ, Hinweis-Anschluss (negative Zahl), Warnung bei anderem Typ, beschaeftigt, WLAN
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_sheet_connection.py

Laedt die Klasse Connection aus _web/main/connection.py (sync_connection_to_sheet, _stored_ports, _connected_type ...) und fuehrt sie mit einer nachgebildeten Hauptseite aus
(_start_sheet_conn steht in _web/main/table.py):
ein Ersatz-Controller (offen/zu, Geraete mit Startmeldung je Anschluss oder WLAN-Adresse, connect_silent wie in _web/web_serial.py mit verify), ein Ersatz-Blatt (Zellen),
eine Ersatz-Oberflaeche (Meldungen). Die Texte der Meldungen werden mit dem echten Uebersetzer in allen Sprachen geprueft.
Nicht geprueft: echte Hardware, Browser, der Ablauf in NiceGUI (activate -> Hook), die Anschlussliste des Rechners (_port_present wird ersetzt)."""
import asyncio
import os
import sys
import threading
import types
import unittest
from unittest import mock  # v1.04

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from _web.main import connection as CON  # noqa: E402  # v1.04
from _web.main import table  # noqa: E402  # v1.05
from _web.main import upload as UP  # noqa: E402  # v1.04
import proggen.M07_COM_Port as M07  # noqa: E402  # v1.04

T_OTHER_TYPE = "Die Verbindung wurde getrennt, weil das Blatt für eine andere LichtMaschine ({want}) gilt als die verbundene ({have})."  # v5.74
T_UNREACHABLE = "Die Verbindung zum Gerät des Blatts ({port}) ist nicht möglich. Die bisherige Verbindung wurde getrennt. Bitte „Mit LichtMaschine verbinden“ drücken."  # v5.74
T_WARN_TYPE = "Achtung: Am Anschluss {port} meldet sich eine andere LichtMaschine ({have}) als im Blatt eingestellt ({want})."  # v5.74

MSG = {"ESP32": "LEDs_AutoProg Ver 3: ESP32 3.6.0 27.11.26 18:34", "Pico": "LEDs_AutoProg Ver 3: PICO 3.6.0 27.11.26 18:13", "Nano": "LEDs_AutoProg Ver 3: NANO 3.6.0 27.11.26 18:13"}


class Cell(str):
    @property
    def Value(self):
        return str(self)


class Sheet:
    """Blatt mit den Zellen der Variablenzeile: Anschluss der LichtMaschine, Build Optionen (Typ), Anschluss LNet/DCC"""  # v5.74
    ROW, COL_PORT, COL_PORTR, COL_OPTS = 3, 2, 4, 8

    def __init__(self, name, port="", opts=""):
        self.Name = name
        self.CellDict = {(self.ROW, self.COL_PORT): port, (self.ROW, self.COL_OPTS): opts, (self.ROW, self.COL_PORTR): ""}

    def Cells(self, row, col):
        return Cell(self.CellDict.get((row, col), ""))


class FakeCtrl:
    """Ersatz-Controller: Geraete = {Anschluss oder ('IP', Adresse): Startmeldung}; connect_silent wie web_serial.SerialMixin.connect_silent"""

    def __init__(self, devices):
        self.devices = devices
        self._conn_lock = threading.RLock()
        self.open, self.ARDUINO_current_portname, self.ARDUINO_IP, self.ARDUINO_startmessage = False, "", False, ""
        self.cfg, self.log = {}, []

    def is_connection_open(self):
        return self.open

    def attach(self, key, ip=False):
        self.open, self.ARDUINO_current_portname, self.ARDUINO_IP = True, key if not ip else key, ip
        self.ARDUINO_startmessage = self.devices.get(("IP", key) if ip else key.upper(), "")

    def disconnect(self):
        self.log.append("disconnect")
        self.open, self.ARDUINO_current_portname, self.ARDUINO_IP, self.ARDUINO_startmessage = False, "", False, ""

    def connect_silent(self, port=None, wlan=None, dtr=None, esp32=None, verify=None):
        with self._conn_lock:
            if self.open:
                return True
            key = ("IP", esp32[0]) if esp32 else str(port).upper()
            self.log.append("connect %s" % (esp32[0] if esp32 else port))
            if key not in self.devices:
                return False
            self.open, self.ARDUINO_IP = True, bool(esp32)
            self.ARDUINO_current_portname = esp32[0] if esp32 else str(port)
            self.ARDUINO_startmessage = self.devices[key]
            if verify is not None and not verify():
                self.disconnect()
                return False
            return True

    def getConfigData(self, name):
        return self.cfg.get(name, "")

    def setConfigData(self, name, value):
        self.cfg[name] = value


class Ui:
    def __init__(self):
        self.messages = []

    def notify(self, text, type="info"):
        self.messages.append((type, text))


class Run:
    async def io_bound(self, fn, *args):
        return fn(*args)


class NoWait:
    """Ersatz fuer asyncio: schlaeft nicht (der Test 'beschaeftigt' soll keine 5 Sekunden dauern)"""
    @staticmethod
    async def sleep(_seconds):
        return None


class SheetConnectionTests(unittest.TestCase):
    def build(self, ws, devices, present=(), wifi=None, busy=False):  # v1.04
        """(Controller, Oberflaeche, Aufrufe von after_connect, Connection) mit einer nachgebildeten Hauptseite"""
        ctrl = FakeCtrl(devices)
        ui = Ui()
        calls = []
        modules = {"M02_Public": types.SimpleNamespace(SH_VARS_ROW=Sheet.ROW), "M07_COM_Port": M07,
                   "M25_Columns": types.SimpleNamespace(BUILDOP_COL=Sheet.COL_OPTS, COMPort_COL=Sheet.COL_PORT, COMPrtR_COL=Sheet.COL_PORTR),
                   "M08_ARDUINO": types.SimpleNamespace(Last_Upload={"ok": True, "host": "mobaledlib.local"})}
        package = types.ModuleType("proggen")
        vars(package).update(modules)
        self.patch(mock.patch.dict(sys.modules, {"proggen": package, **{"proggen." + name: module for name, module in modules.items()}}))
        self.patch(mock.patch.multiple(CON, asyncio=NoWait, ui=ui, run=Run(), tr=lambda text, **values: text.format(**values)))
        con = CON.Connection(types.SimpleNamespace(ctrl=ctrl, state={"ws": ws, "busy": busy}))
        upper = {str(p).upper() for p in present}
        con._port_present = lambda port: str(port).upper() in upper
        con.wifi_target = lambda: wifi
        con.after_connect = lambda: calls.append("after_connect")
        return ctrl, ui, calls, con

    def patch(self, patcher):  # v1.04
        patcher.start()
        self.addCleanup(patcher.stop)

    def sync(self, con, ws, **kw):
        asyncio.run(con.sync_connection_to_sheet(ws, **kw))

    # ------------------------------------------------------------------ Anschluss
    def test_other_port_is_connected(self):
        ws = Sheet("ESP", port="COM7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"], "COM7": MSG["ESP32"]}, present=["COM5", "COM7"])
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertTrue(ctrl.open)
        self.assertEqual(ctrl.ARDUINO_current_portname, "COM7")
        self.assertEqual(ctrl.log, ["disconnect", "connect COM7"])
        self.assertIn(("positive", "Mit der LichtMaschine verbunden (COM7)."), ui.messages)  # v5.74
        self.assertEqual(calls, ["after_connect"])
        self.assertEqual(len(ui.messages), 1, ui.messages)

    def test_same_port_stays(self):
        ws = Sheet("ESP", port="COM7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM7": MSG["ESP32"]}, present=["COM7"])
        ctrl.attach("COM7")
        self.sync(con, ws)
        self.assertEqual(ctrl.log, [])
        self.assertEqual(ui.messages, [])

    def test_port_missing_leaves_no_old_connection(self):
        ws = Sheet("ESP", port="COM9", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"]}, present=["COM5"])
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertFalse(ctrl.open, "die Verbindung zum Pico darf nicht stehen bleiben")
        self.assertEqual(ui.messages, [("warning", T_UNREACHABLE.format(port="COM9"))])
        self.assertEqual(calls, [])

    def test_other_type_at_explicit_port_warns(self):
        ws = Sheet("ESP", port="COM7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM7": MSG["Pico"]}, present=["COM7"])
        self.sync(con, ws)  # ohne offene Verbindung geschieht nichts
        self.assertEqual((ctrl.log, ui.messages), ([], []))
        ctrl.attach("COM5")
        ctrl.devices["COM5"] = MSG["ESP32"]
        ctrl.ARDUINO_startmessage = MSG["ESP32"]
        self.sync(con, ws)
        self.assertTrue(ctrl.open)
        self.assertEqual(ctrl.ARDUINO_current_portname, "COM7")
        self.assertIn(("warning", T_WARN_TYPE.format(port="COM7", have="Pico", want="ESP32")), ui.messages)

    # ------------------------------------------------------------------ Blatt ohne eigene Verbindung
    def test_sheet_without_connection_other_type_is_disconnected(self):
        ws = Sheet("ESP", port="COM?", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"]}, present=["COM5"])
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertFalse(ctrl.open)
        self.assertEqual(ui.messages, [("warning", T_OTHER_TYPE.format(want="ESP32", have="Pico"))])

    def test_sheet_without_connection_same_type_stays(self):
        ws = Sheet("Pico", port="", opts="rp2040")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"]}, present=["COM5"])
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertTrue(ctrl.open)
        self.assertEqual((ctrl.log, ui.messages), ([], []))

    def test_unknown_type_is_never_disconnected(self):
        ws = Sheet("ESP", port="", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": ""}, present=["COM5"])
        ctrl.attach("COM5")                                    # keine Startmeldung: Typ unbekannt
        self.sync(con, ws)
        self.assertTrue(ctrl.open)
        self.assertEqual(ui.messages, [])

    def test_sheet_without_connection_and_type_stays(self):
        ws = Sheet("Neu", port="", opts="")                    # Typ nicht eingetragen
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"]}, present=["COM5"])
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertTrue(ctrl.open)

    # ------------------------------------------------------------------ Hinweis-Anschluss (negative Zahl)
    @unittest.skipUnless(os.name == "nt", "Hinweis COM<n> gilt nur unter Windows")
    def test_hint_with_other_device_is_disconnected_and_not_stored(self):
        ws = Sheet("ESP", port="-7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"], "COM7": MSG["Pico"]}, present=["COM5", "COM7"])
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertFalse(ctrl.open, "am Hinweis-Anschluss meldet sich ein Pico: nicht verbunden lassen")
        self.assertEqual(ws.Cells(Sheet.ROW, Sheet.COL_PORT), "-7", "der Anschluss darf nicht ins Blatt eingetragen werden")
        self.assertEqual(ui.messages, [("warning", T_UNREACHABLE.format(port="COM7"))])

    @unittest.skipUnless(os.name == "nt", "Hinweis COM<n> gilt nur unter Windows")
    def test_hint_with_matching_device_is_stored(self):
        ws = Sheet("ESP", port="-7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"], "COM7": MSG["ESP32"]}, present=["COM5", "COM7"])
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertTrue(ctrl.open)
        self.assertEqual(ctrl.ARDUINO_current_portname, "COM7")
        self.assertEqual(ws.Cells(Sheet.ROW, Sheet.COL_PORT), "COM7")

    def test_wifi_target_follows_the_choice(self):  # v1.07
        _, _, _, con = self.build(Sheet("ESP", port="COM3", opts="--board esp32:esp32:esp32"), {})
        settings = {"wifi": True, "ota": True, "hostname": "anlage", "address": "", "password": "pw"}
        for transport, expected in (("", ("anlage.local", "pw")), ("wlan", ("anlage.local", "pw")), ("usb", None)):
            with self.subTest(transport=transport), mock.patch.object(CON.headless_esp32_ota, "load_settings", return_value=dict(settings, transport=transport)):
                self.assertEqual(CON.Connection.wifi_target(con), expected)

    # ------------------------------------------------------------------ Verbinden nach dem Hochladen (v1.03)
    def after_upload(self, switch_at, wifi_for_old=("mobaledlib.local", "pw")):  # v1.03
        """Ablauf: Hochladen vom WLAN-Blatt 'ESP' (WLAN-Ziel), danach Verbinden; switch_at: 'sleep' = der Anwender wechselt waehrend des Wartens zum Blatt 'Pico' (USB COM7), 'connect' = waehrend des Verbindens, None = nie"""
        old = Sheet("ESP", port="COM3", opts="esp32")
        new = Sheet("Pico", port="COM7", opts="rp2040")
        ctrl, ui, calls, con = self.build(old, {("IP", "mobaledlib.local"): MSG["ESP32"], "COM7": MSG["Pico"]}, present=["COM7"])
        state = con.page.state
        con.wifi_target = lambda: wifi_for_old if state["ws"] is old else None
        self.patch(mock.patch.multiple(CON, _web_tabs=types.SimpleNamespace(is_auto_connect=lambda c: True), headless_esp32_ota=types.SimpleNamespace(load_settings=lambda: {"password": "pw"})))

        class Sleeper:
            @staticmethod
            async def sleep(_seconds):
                if switch_at == "sleep":
                    state["ws"] = new
        self.patch(mock.patch.object(CON, "asyncio", Sleeper))
        real = ctrl.connect_silent

        def connect_silent(*a, **k):
            result = real(*a, **k)
            if switch_at == "connect" and state["ws"] is old:
                state["ws"] = new                              # der Anwender wechselt, waehrend die Verbindung entsteht
            return result
        ctrl.connect_silent = connect_silent
        asyncio.run(con.connect_after_upload())
        return ctrl, ui, calls

    def test_after_upload_without_sheet_change_connects_to_the_uploaded_device(self):  # v1.03
        ctrl, ui, calls = self.after_upload(None)
        self.assertEqual(ctrl.log, ["connect mobaledlib.local"])
        self.assertEqual(ui.messages, [("positive", "Mit der LichtMaschine verbunden (mobaledlib.local).")])
        self.assertEqual(calls, ["after_connect"])

    def test_sheet_change_while_connecting_switches_to_the_device_of_the_new_sheet(self):  # v1.03: der Fall aus dem Protokoll (Blattwechsel waehrend des Wiederverbindens)
        ctrl, ui, calls = self.after_upload("connect")
        self.assertEqual(ctrl.log, ["connect mobaledlib.local", "disconnect", "connect COM7"])
        self.assertEqual(ctrl.ARDUINO_current_portname, "COM7")
        self.assertEqual(ui.messages, [("positive", "Mit der LichtMaschine verbunden (COM7).")])  # keine Warnung 'Verbunden ist ein ESP32, das Blatt ist aber fuer Pico eingestellt'
        self.assertEqual(calls, ["after_connect"])

    def test_sheet_change_while_waiting_does_not_connect_to_the_old_device(self):  # v1.03
        ctrl, ui, calls = self.after_upload("sleep")
        self.assertEqual(ctrl.log, ["connect COM7"])
        self.assertEqual(ui.messages, [("positive", "Mit der LichtMaschine verbunden (COM7).")])
        self.assertEqual(calls, ["after_connect"])

    # ------------------------------------------------------------------ Aufgabe im Kontext der Seite (v1.03)
    def test_sheet_change_task_runs_inside_the_client(self):  # v1.03: ui.notify braucht den Client ('The current slot cannot be determined' in einer blossen Aufgabe)
        events = []

        class Client:
            def __enter__(self):
                events.append("enter")
                return self

            def __exit__(self, *exc):
                events.append("exit")
                return False

        async def hook(ws):
            events.append("hook %s" % ws)
            await asyncio.sleep(0)
            events.append("notify")

        area = table.Table(None)  # v1.05
        area.sheet_conn_hook["fn"] = hook  # v1.05
        patcher = mock.patch.object(table, "ui", types.SimpleNamespace(context=types.SimpleNamespace(client=Client())))  # v1.05
        patcher.start()  # v1.05
        self.addCleanup(patcher.stop)  # v1.05

        async def main():
            area._start_sheet_conn("DCC")  # v1.05
            await asyncio.sleep(0.05)
        asyncio.run(main())
        self.assertEqual(events, ["enter", "hook DCC", "notify", "exit"])                 # die ganze Anpassung laeuft im Kontext des Clients

    def test_sheet_change_task_without_a_page_runs_without_client(self):  # v1.03
        events = []

        async def hook(ws):
            events.append(ws)

        class Context:
            @property
            def client(self):
                raise RuntimeError("kein Client")
        area = table.Table(None)  # v1.05
        area.sheet_conn_hook["fn"] = hook  # v1.05
        patcher = mock.patch.object(table, "ui", types.SimpleNamespace(context=Context()))  # v1.05
        patcher.start()  # v1.05
        self.addCleanup(patcher.stop)  # v1.05

        async def main():
            area._start_sheet_conn("DCC")  # v1.05
            await asyncio.sleep(0.05)
        asyncio.run(main())
        self.assertEqual(events, ["DCC"])

    # ------------------------------------------------------------------ beschaeftigt, WLAN
    def test_busy_keeps_connection_without_messages(self):
        ws = Sheet("ESP", port="COM7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"], "COM7": MSG["ESP32"]}, present=["COM5", "COM7"], busy=True)
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertTrue(ctrl.open)
        self.assertEqual(ctrl.ARDUINO_current_portname, "COM5")
        self.assertEqual((ctrl.log, ui.messages), ([], []))

    def test_wlan_target_is_preferred(self):
        ws = Sheet("ESP", port="COM7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"], ("IP", "10.0.0.5"): MSG["ESP32"]}, present=["COM5"], wifi=("10.0.0.5", "pw"))
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertTrue(ctrl.open and ctrl.ARDUINO_IP)
        self.assertEqual(ctrl.ARDUINO_current_portname, "10.0.0.5")
        self.assertEqual(ctrl.log, ["disconnect", "connect 10.0.0.5"])

    def test_wlan_unreachable_falls_back_to_usb(self):
        ws = Sheet("ESP", port="COM7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"], "COM7": MSG["ESP32"]}, present=["COM5", "COM7"], wifi=("10.0.0.5", "pw"))
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertEqual(ctrl.ARDUINO_current_portname, "COM7")
        self.assertFalse(ctrl.ARDUINO_IP)

    def test_wlan_and_usb_unreachable_leave_no_connection(self):
        ws = Sheet("ESP", port="COM7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {"COM5": MSG["Pico"]}, present=["COM5"], wifi=("10.0.0.5", "pw"))
        ctrl.attach("COM5")
        self.sync(con, ws)
        self.assertFalse(ctrl.open)
        self.assertEqual(ui.messages, [("warning", T_UNREACHABLE.format(port="10.0.0.5"))])

    def test_wlan_connection_stays_for_the_same_target(self):
        ws = Sheet("ESP", port="COM7", opts="esp32")
        ctrl, ui, calls, con = self.build(ws, {("IP", "10.0.0.5"): MSG["ESP32"]}, present=[], wifi=("10.0.0.5", "pw"))
        ctrl.attach("10.0.0.5", ip=True)
        self.sync(con, ws)
        self.assertEqual((ctrl.log, ui.messages), ([], []))


class HeaderAndUploadTests(unittest.TestCase):  # v1.04
    """Knopf in der Kopfzeile, Verbinden, Setup uebertragen"""

    def setUp(self):
        self.page = mock.MagicMock()
        self.page.state = {"ws": Sheet("ESP", port="COM7", opts="esp32"), "busy": False}
        self.page.ctrl.connecting = False
        self.page.ctrl.statusmessage_time = 0.0
        self.page.upload = UP.Upload(self.page)
        self.con = self.page.connection = CON.Connection(self.page)
        self.con._stored_ports = lambda: ("COM7", "")

    def test_button_follows_the_connection(self):
        with mock.patch.object(CON, "ui"), mock.patch.object(CON, "connect_device_label", return_value=""), mock.patch.object(CON, "translate_connect_status", return_value=""):
            for connected, text in ((False, "Mit LichtMaschine verbinden"), (True, "Trennen")):
                self.page.ctrl.is_connection_open.return_value = connected
                self.con.refresh_status()
                self.page.connect_btn.set_text.assert_called_with(CON.tr(text))
            self.page.ctrl.connecting = True
            self.con.refresh_status()
            self.page.connect_btn.disable.assert_called_once()

    def test_log_window_knows_the_minimal_firmware(self):
        log = self.page.ctrl.weblog
        with mock.patch.object(CON, "ui"), mock.patch.object(CON, "connect_device_label", return_value=""), mock.patch.object(CON, "translate_connect_status", return_value=""):
            self.con.refresh_status()
            log.set_running.assert_called_with(False)
            self.page.upload.minimal_state["running"] = True
            self.con.refresh_status()
            log.set_running.assert_called_with(True)
            self.page.upload.minimal_state["done_id"] = log.run_id
            self.con.refresh_status()
            log.set_running.assert_called_with(False)

    def test_connect_commands(self):
        started = []

        def run_command(func, label):
            async def handler():
                started.append(label)
                func()
            return handler
        self.page.commands.run_command = run_command  # v1.05
        asyncio.run(self.con._connect_command())
        self.page.ctrl.connect.assert_called_with()
        asyncio.run(self.con._connect_usb_command())
        self.page.ctrl.connect.assert_called_with(wlan=False)
        self.assertEqual(started, ["Verbinden", "Verbinden"])

    def test_second_transfer_is_rejected_completely(self):  # v1.06
        import proggen.M08_ARDUINO as M08
        con = self.page.connection = mock.Mock(connect_after_upload=mock.AsyncMock(), restore_connection=mock.AsyncMock())  # v1.06
        con._open_connection.return_value = {"target": "COM7"}  # v1.06
        calls = []  # v1.06
        last = {"ok": True}  # v1.06

        async def transfer():  # v1.06
            calls.append(1)  # v1.06
            await asyncio.sleep(0.05)  # v1.06
            last["ok"] = True  # v1.06
        self.page.upload._transfer_setup = transfer  # v1.06

        async def double_click():  # v1.06
            await asyncio.gather(self.page.upload.transfer_setup(), self.page.upload.transfer_setup())  # v1.06
        with mock.patch.object(M08, "Last_Upload", last), mock.patch.object(UP, "ui") as ui:  # v1.06
            asyncio.run(double_click())  # v1.06
            self.assertEqual(len(calls), 1)  # v1.06
            con.restore_connection.assert_not_awaited()  # v1.06
            con.connect_after_upload.assert_awaited_once()  # v1.06
            self.page.state["busy"] = True  # v1.06: ein anderer Befehl läuft
            asyncio.run(self.page.upload.transfer_setup())  # v1.06
            self.assertEqual(len(calls), 1)  # v1.06
            self.assertEqual(ui.notify.call_count, 2)  # v1.06
        self.assertFalse(self.page.upload.transferring)  # v1.06

    def test_no_connect_while_a_command_is_still_running(self):  # v1.06
        import proggen.M08_ARDUINO as M08
        self.page.state["busy"] = True  # v1.06
        self.con._silent_connect = mock.Mock()  # v1.06
        with mock.patch.object(CON.asyncio, "sleep", mock.AsyncMock()), mock.patch.object(M08, "Last_Upload", {"ok": True, "host": ""}), \
                mock.patch.object(CON._web_tabs, "is_auto_connect", return_value=True):  # v1.06
            asyncio.run(self.con.restore_connection({"target": "COM7"}))  # v1.06
            asyncio.run(self.con.connect_after_upload())  # v1.06
        self.con._silent_connect.assert_not_called()  # v1.06

    def usb_after_upload(self, attempt_seconds, connects_after):  # v1.08
        """Nach dem Hochladen per USB verbinden, mit gestellter Uhr. attempt_seconds: Dauer eines Versuchs, connects_after: ab dieser Zeit antwortet das Gerät. Rückgabe: (Versuche, Zeit)"""  # v1.08
        import proggen.M08_ARDUINO as M08
        clock, tries = [0.0], []  # v1.08

        async def sleep(seconds):  # v1.08
            clock[0] += seconds  # v1.08

        def connect(*_args):  # v1.08
            tries.append(clock[0])  # v1.08
            clock[0] += attempt_seconds  # v1.08
            return clock[0] >= connects_after  # v1.08
        self.con._silent_connect, self.con.after_connect, self.con._open_portname = connect, mock.Mock(), mock.Mock(return_value="COM7")  # v1.08
        with mock.patch.object(CON.asyncio, "sleep", sleep), mock.patch.object(CON, "time", mock.Mock(monotonic=lambda: clock[0])), mock.patch.object(CON, "ui"), \
                mock.patch.object(M08, "Last_Upload", {"ok": True, "host": ""}), mock.patch.object(CON._web_tabs, "is_auto_connect", return_value=True):  # v1.08
            asyncio.run(self.con.connect_after_upload())  # v1.08
        return len(tries), clock[0], self.con.after_connect.called  # v1.08

    def test_usb_connects_soon_after_the_upload(self):  # v1.08
        tries, seconds, connected = self.usb_after_upload(0.2, 0)  # v1.08
        self.assertTrue(connected)  # v1.08
        self.assertEqual(tries, 1)  # v1.08
        self.assertLess(seconds, 1)  # v1.08

    def test_usb_port_missing_during_the_restart(self):  # v1.08: Pico: der Anschluss ist erst nach 3 s wieder da, jeder Versuch schlägt sofort fehl
        self.assertTrue(self.usb_after_upload(0, 3)[2])  # v1.08

    def test_usb_device_without_answer_gets_three_attempts(self):  # v1.08
        tries, _seconds, connected = self.usb_after_upload(2, 1000)  # v1.08
        self.assertFalse(connected)  # v1.08
        self.assertEqual(tries, 3)  # v1.08

    def test_failed_transfer_restores_the_connection(self):
        import proggen.M08_ARDUINO as M08
        for ok, opened, wanted in ((False, {"target": "COM7"}, True), (True, {"target": "COM7"}, False), (False, None, False)):
            con = self.page.connection = mock.Mock(connect_after_upload=mock.AsyncMock(), restore_connection=mock.AsyncMock())
            con._open_connection.return_value = opened
            last = {}

            async def transfer(value=ok):
                last["ok"] = value
            self.page.upload._transfer_setup = transfer
            with mock.patch.object(M08, "Last_Upload", last):
                asyncio.run(self.page.upload.transfer_setup())
            con.connect_after_upload.assert_awaited_once()
            self.assertEqual(con.restore_connection.await_count, int(wanted), (ok, opened))


class CatalogTests(unittest.TestCase):
    """Die neuen Meldungen stehen im Quelltext und sind in allen Sprachen uebersetzt (echter Uebersetzer, keine Platzhalter uebrig)"""

    def test_texts_in_source_and_all_languages(self):
        from _web import web_i18n
        web_i18n.load_catalog(force=True)
        with open(CON.__file__, encoding="utf-8") as fh:  # v1.04
            source = fh.read()
        values = {"want": "ESP32", "have": "Pico", "port": "COM7"}
        for text in (T_OTHER_TYPE, T_UNREACHABLE, T_WARN_TYPE):
            self.assertIn(text, source, "Text fehlt in connection.py: %s" % text[:40])
            german = text.format(**{k: v for k, v in values.items() if "{" + k + "}" in text})
            seen = set()
            for language in range(0, 7):
                with web_i18n.use_language(language):
                    out = web_i18n.tr(text, **values)
                self.assertNotRegex(out, r"\{\w+\}", "Platzhalter nicht ersetzt (Sprache %d)" % language)
                for key, value in values.items():
                    if "{" + key + "}" in text:
                        self.assertIn(value, out, "Wert %s fehlt (Sprache %d)" % (key, language))
                if language == 0:
                    self.assertEqual(out, german)
                else:
                    self.assertNotEqual(out, german, "Sprache %d nicht uebersetzt: %s" % (language, text[:40]))
                seen.add(out)
            self.assertEqual(len(seen), 7, "zwei Sprachen haben denselben Text")


if __name__ == "__main__":
    unittest.main(verbosity=2)
