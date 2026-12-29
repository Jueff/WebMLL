# Datei-Version: 1.04 (2026-12-29) - test_esp32_ota_ablauf.py
# ----------------------------------------------------------------------------------------------
# Name:           test_esp32_ota_ablauf.py
# Path:           test_esp32_ota_ablauf.py
# Version:        1.04
# Last Update:    2026-12-29
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-29  Issue 490: Der Build liefert auch den Bootloader.
#   1.03  2026-12-28  USB oder WLAN je Blatt (7.01, Issue 65, Schritt 6)
#   1.02  2026-12-28  Mehrere LichtMaschinen im WLAN (7.00, Issue 288)
#   1.01  2026-12-28  Meldungen und gemeinsame Funktionen (6.99, Issue 65, Schritt 4)
#   1.00  2026-12-28  Neu (6.98, Issue 65, Schritt 3)
# ----------------------------------------------------------------------------------------------
"""Ablauf von proggen/M43_ESP32_OTA.py: Zielprüfung vor dem Kompilieren, Wechsel auf den ESP32-S3, minimale Firmware. Ohne Gerät und ohne Build."""
import asyncio
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

import proggen.M43_ESP32_OTA as M43

ESP32, S3, PICO = "ESP32", "ESP32S3", "PICO"


class Ablauf(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.board = ESP32                                 # Stand des Blatts
        self.device_type = "ESP32"
        self.target_error = None
        self.connected = True
        self.header_changes_to = None
        self.cells = {}
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.header = os.path.join(self.folder.name, "LEDs_AutoProg.h")
        with open(self.header, "w", encoding="utf-8") as handle:
            handle.write("eigene Konfiguration")
        self.last = {"ok": None, "host": None}
        self.log = mock.MagicMock()
        self.ctrl = SimpleNamespace(weblog=self.log, execute_upload=True, is_connection_open=lambda: self.connected, disconnect=self.disconnect)
        self.m07 = mock.MagicMock()
        self.m07.Check_USB_Port_with_Dialog.return_value = True
        self.m07.Ensure_Existing_USB_Port.return_value = "COM7"
        self.m42 = mock.MagicMock()
        self.m42.Active.return_value = False
        m08 = mock.MagicMock(Last_Upload=self.last)
        m08.GetWorkbookPath.return_value = self.folder.name
        m08.Build_Watch.side_effect = lambda report: SimpleNamespace(broken=False, lines=lambda: self.lines)
        m08.Run_Fast_Update.return_value = "build"
        m08.Send_Config_After_Flash.return_value = True
        self.boxes = []
        self.lines = ["Zeile"]
        m08.Device_Type_Of_Port.side_effect = lambda port: self.device_type
        m08.Check_Device_Type_For_Sheet.side_effect = lambda: self.device_type == "ESP32"
        m08.Restart_With_New_Board.side_effect = lambda before: self.events.append("restart")
        self.m08 = m08
        m02 = SimpleNamespace(HT_ESP32=ESP32, SH_VARS_ROW=1, Ino_Dir_LED="", Is_ESP32S3=lambda option: option == S3)
        p01 = SimpleNamespace(Cells=lambda *a: SimpleNamespace(Value=self.board), CellDict=self.cells, Time=lambda: 0, MsgBox=lambda text, *a: self.boxes.append(text) or self.answer)
        ota = M43.headless_esp32_ota
        self.chip = "ESP32"
        self.wlan = "ok"
        self.device, self.answer = "", None
        self.sheet = SimpleNamespace(esp32_wlan={"hostname": "mobaledlib", "address": "", "device": "AAAAAAAAAAAA"})
        for patcher in (
                mock.patch.multiple(M43, M02=m02, M02a=SimpleNamespace(Get_BoardTyp=lambda: PICO if self.board == PICO else ESP32), M06=SimpleNamespace(Create_HeaderFile=self.create_header),
                                    M07=self.m07, M08=m08, M28=mock.MagicMock(), M42=self.m42, P01=p01, ensure_target=self.check_target, wlan_state=lambda host, password: self.wlan, device_id_wlan=lambda *a: self.device, _tr=lambda text, **v: text.format(**v) if v else text,
                                    headless_usb_detect=SimpleNamespace(chip_for_device=lambda port: self.chip)),
                mock.patch.object(ota, "build_platformio_project", self.build), mock.patch.object(ota, "sheet_provider", lambda: self.sheet), mock.patch.object(ota, "_read_store", lambda: {}), mock.patch.object(ota, "resolve_host", lambda host: "192.0.2.9"),
                mock.patch.object(ota, "flash_usb", lambda port, *a, **k: self.events.append("flash " + port)),
                mock.patch.object(ota, "upload", lambda *a, **k: self.events.append("ota") or (0, ""))):
            patcher.start()
            self.addCleanup(patcher.stop)

    def disconnect(self):
        self.connected = False
        self.events.append("disconnect")

    def create_header(self, **kwargs):
        if self.header_changes_to:
            self.board = self.header_changes_to
        self.events.append("header")
        return True

    def check_target(self, target, expected, **kwargs):
        self.assertFalse(self.connected, "der Anschluss muss für die Prüfung frei sein")
        self.events.append("check " + target)
        if self.target_error:
            raise ValueError(self.target_error)

    def build(self, sketch, *args, **kwargs):
        with open(self.header, encoding="utf-8") as handle:
            self.built_with = handle.read()
        self.events.append("build")
        return b"image", b"partitions", b"bootloader"

    def setup_upload(self, host=""):
        M43.Compile_and_Upload_ESP32_Setup(self.ctrl, "esp32:esp32:esp32", "COM7", host=host, upload_password="alt", password="neu", hostname="mobaledlib", ota=True, firewall_hint="")

    def minimal(self):
        settings = {"password": "geheim", "hostname": "mobaledlib"}
        return M43.Upload_Minimal_Firmware(self.ctrl, "esp32:esp32:esp32", "COM7", settings, "6.98")

    def errors(self):
        return [call.args[0] for call in self.log.add_text_to_textwindow.call_args_list if call.kwargs.get("highlight") == "Error"]


class SetupTests(Ablauf):
    def test_usb(self):
        self.setup_upload()
        self.assertEqual(self.events, ["header", "disconnect", "check COM7", "build", "flash COM7"])
        self.assertEqual(self.last, {"ok": True, "host": ""})

    def test_wlan(self):
        self.setup_upload(host="mobaledlib.local")
        self.assertEqual(self.events, ["disconnect", "header", "check 192.0.2.9", "build", "ota"])
        self.assertEqual(self.last, {"ok": True, "host": "mobaledlib.local"})
        self.m07.Check_USB_Port_with_Dialog.assert_not_called()

    def test_wrong_target_is_reported_before_the_build(self):
        self.target_error = "falsches Gerät"
        for host in ("", "mobaledlib.local"):
            with self.subTest(host=host):
                self.setup_upload(host)
                self.assertNotIn("build", self.events)
                self.assertIn("falsches Gerät", self.errors())
                self.assertEqual(self.boxes.pop(), "falsches Gerät")
                self.assertFalse(self.last["ok"])

    def test_wrong_device_type_stops_at_once(self):
        self.device_type = "Pico"
        self.setup_upload()
        self.assertEqual(self.events, [])
        self.assertFalse(self.last["ok"])

    def test_unknown_adapter_does_not_ask(self):
        self.device_type = ""
        self.setup_upload()
        self.m08.Check_Device_Type_For_Sheet.assert_not_called()
        self.assertIn("flash COM7", self.events)

    def test_s3_found_while_writing_the_header(self):
        self.header_changes_to = S3
        self.setup_upload()
        self.assertEqual(self.events, ["header", "restart"])

    def test_other_board_chosen_in_the_dialog(self):
        for board in (S3, PICO):
            with self.subTest(board=board):
                self.events.clear()
                self.board = ESP32
                self.m07.Check_USB_Port_with_Dialog.side_effect = lambda column, b=board: setattr(self, "board", b) or True
                self.setup_upload()
                self.assertEqual(self.events, ["restart"])

    def test_s3_at_the_usb_port_stops_wlan(self):
        self.header_changes_to = S3
        self.setup_upload(host="mobaledlib.local")
        self.assertEqual(self.events, ["disconnect", "header"])
        self.assertEqual(list(self.cells.values()), [ESP32], "das Blatt bleibt beim ESP32")
        self.assertIn("ESP32-S3", self.errors()[0])


class ReachableTests(Ablauf):
    """Test von Harold mit 6.99: ausgeschalteter ESP32, trotzdem wurde kompiliert"""

    def test_nothing_is_built_without_an_answer_or_with_a_wrong_password(self):
        self.m42.Active.return_value = True
        for state in ("unreachable", "password"):
            with self.subTest(state=state):
                self.wlan = state
                self.setup_upload(host="192.0.2.9")
                self.assertEqual(self.events, ["disconnect"])
                self.m08.Run_Fast_Update.assert_not_called()
                self.assertEqual(len(self.boxes), 1)
                self.boxes.clear()
                self.assertFalse(self.last["ok"])

    def test_switched_off_during_the_build(self):
        self.m42.Active.return_value = False
        states = iter(("ok", "unreachable"))
        with mock.patch.object(M43, "wlan_state", lambda host, password: next(states)):
            self.setup_upload(host="192.0.2.9")
        self.assertIn("build", self.events)
        self.assertNotIn("ota", self.events)
        self.assertEqual(len(self.boxes), 1)
        self.assertFalse(self.last["ok"])


class DeviceTests(Ablauf):
    """Mehrere LichtMaschinen im WLAN (7.00, Issue 288)"""

    def test_same_or_unknown_device_does_not_ask(self):
        for device, stored in (("AAAAAAAAAAAA", "AAAAAAAAAAAA"), ("", "AAAAAAAAAAAA")):
            with self.subTest(device=device):
                self.device = device
                self.setup_upload(host="mobaledlib.local")
                self.assertEqual(self.boxes, [])
                self.assertTrue(self.last["ok"])
                self.assertEqual(self.sheet.esp32_wlan["device"], stored)

    def test_other_device_no(self):
        self.device = "BBBBBBBBBBBB"
        self.m42.Active.return_value = True
        self.setup_upload(host="mobaledlib.local")
        self.assertEqual(len(self.boxes), 1)
        self.m08.Run_Fast_Update.assert_not_called()
        self.assertNotIn("build", self.events)
        self.assertEqual(self.sheet.esp32_wlan["device"], "AAAAAAAAAAAA")
        self.assertFalse(self.last["ok"])

    def test_other_device_yes(self):
        self.device, self.answer = "BBBBBBBBBBBB", M43.vbYes
        self.setup_upload(host="mobaledlib.local")
        self.assertIn("ota", self.events)
        self.assertEqual(self.sheet.esp32_wlan["device"], "BBBBBBBBBBBB")

    def test_usb_remembers_without_asking(self):
        self.lines = ["MAC: bb:bb:bb:bb:bb:bb"]
        self.setup_upload()
        self.assertEqual(self.boxes, [])
        self.assertEqual(self.sheet.esp32_wlan["device"], "BBBBBBBBBBBB")


class MessageTests(Ablauf):
    """Meldungen wie beim normalen Weg (6.99, Issue 65, Schritt 4)"""

    def failing(self, name, error):
        with mock.patch.object(M43.headless_esp32_ota, name, side_effect=error):
            self.setup_upload()

    def test_build_and_flash_errors(self):
        ota = M43.headless_esp32_ota
        self.failing("build_platformio_project", ota.BuildFailed("Kompilierung"))
        self.m08.Show_Build_Failed.assert_called_once_with(["Zeile"])
        self.m08.Show_Upload_Failed.assert_not_called()
        self.failing("flash_usb", ota.FlashFailed("Upload"))
        self.m08.Show_Upload_Failed.assert_called_once_with(["Zeile"])
        self.assertEqual(self.boxes, [])
        self.assertFalse(self.last["ok"])

    def test_cancel_shows_no_message(self):
        self.failing("build_platformio_project", M43.headless_process.Cancelled(M43.headless_process.CANCELLED))
        self.assertEqual(self.boxes, [])
        self.m08.Show_Build_Failed.assert_not_called()
        self.assertEqual(self.errors(), [M43.headless_process.CANCELLED])

    def test_time_limit_shows_a_message(self):
        self.failing("build_platformio_project", ValueError(M43.headless_process.TIMED_OUT))
        self.assertEqual(self.boxes, [M43.headless_process.TIMED_OUT])

    def test_wlan_error(self):
        with mock.patch.object(M43.headless_esp32_ota, "upload", lambda *a, **k: (1, "No response from device")):
            self.setup_upload(host="mobaledlib.local")
        self.assertTrue(self.m08.Show_Upload_Failed.call_args.kwargs["Wlan"])
        self.m08.Send_Config_After_Flash.assert_not_called()
        self.assertFalse(self.last["ok"])

    def test_fast_update(self):
        self.m42.Active.return_value = True
        for result, ok in (("done", True), ("failed", False)):
            with self.subTest(result=result):
                self.m08.Run_Fast_Update.return_value = result
                self.setup_upload(host="mobaledlib.local")
                self.assertNotIn("build", self.events)
                self.assertEqual(self.last["ok"], ok)

    def test_config_after_flash_fails(self):
        self.m42.Active.return_value = True
        self.m08.Send_Config_After_Flash.return_value = False
        self.setup_upload()
        self.assertIn("flash COM7", self.events)
        self.assertFalse(self.last["ok"])
        self.m08.Show_Upload_Done.assert_not_called()


class SharedTests(unittest.TestCase):
    """Report_Failure und Show_Upload_Failed in M08 für alle Wege"""

    def setUp(self):
        self.M08 = M43.M08
        self.boxes = []
        self.pg = SimpleNamespace(dialog_parent=SimpleNamespace(userbreak=False, last_output=""))
        p01 = SimpleNamespace(MsgBox=lambda text, *a: self.boxes.append(text))
        for patcher in (mock.patch.multiple(self.M08, PG=self.pg, P01=p01, M09=SimpleNamespace(Get_Language_Str=lambda text: text)), mock.patch("_web.web_i18n.tr", lambda text, **v: text)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_no_message_after_cancel(self):
        self.pg.dialog_parent.userbreak = True
        self.M08.Report_Failure(["main.cpp:3:1: error: kaputt"])
        self.assertEqual(self.boxes, [])
        self.M08._Clear_Last_Output()
        self.M08.Report_Failure(["main.cpp:3:1: error: kaputt"])
        self.assertEqual(len(self.boxes), 1)

    def test_wlan_hints_instead_of_usb(self):
        lines = ["Flash: [====      ]  60%", "16:04:07 [ERROR]: Error Uploading"]
        self.M08.Show_Upload_Failed(lines, Wlan=True, Hint="Firewall")
        self.assertIn("Error Uploading", self.boxes[0])
        self.assertIn("OTA-Passwort", self.boxes[0])
        self.assertIn("- Firewall", self.boxes[0])
        self.assertNotIn("USB-Kabel", self.boxes[0])

    def test_watch_keeps_the_lines(self):
        watch = self.M08.Build_Watch(lambda text, *a, **k: None)
        for part in ("a.cpp:1:1: error: x\n", "ohne Zeilenende", "10 %\r", "20 %\r\n"):
            watch(part)
        self.assertEqual(watch.lines()[:3], ["a.cpp:1:1: error: x", "ohne Zeilenende", "20 %"])


class MinimalTests(Ablauf):
    def test_builds_with_the_minimal_header_and_restores_the_own_one(self):
        self.assertTrue(self.minimal())
        self.assertEqual(self.events, ["disconnect", "check COM7", "build", "flash COM7"])
        self.assertIn("ESP32 minimal", self.built_with)
        with open(self.header, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "eigene Konfiguration")

    def test_header_is_restored_after_a_failed_build(self):
        with mock.patch.object(M43.headless_esp32_ota, "build_platformio_project", side_effect=ValueError("kaputt")):
            self.assertFalse(self.minimal())
        self.assertIn("kaputt", self.errors())
        with open(self.header, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "eigene Konfiguration")

    def test_new_header_is_removed_again(self):
        os.remove(self.header)
        self.assertTrue(self.minimal())
        self.assertFalse(os.path.exists(self.header))

    def test_wrong_target_and_s3_stop_before_the_build(self):
        self.target_error = "falsches Gerät"
        self.assertFalse(self.minimal())
        self.chip = "ESP32S3"
        self.assertFalse(self.minimal())
        self.assertNotIn("build", self.events)
        self.assertIn("ESP32-S3", self.errors()[-1])


class MainPageTests(unittest.TestCase):
    """Die Hauptseite ruft den Ablauf mit den Einstellungen des Blatts auf"""

    def setUp(self):
        from _web.main import upload
        self.upload = upload
        self.page = mock.MagicMock()
        self.page.version = "6.98 (2026-12-28)"
        self.page.connection.esp32_board.return_value = self.page.connection.wlan_board.return_value = "esp32:esp32:esp32"
        self.page.state = {"ws": mock.MagicMock(), "busy": False}

        def run_command(func, label):
            async def handler():
                func()
            return handler
        self.page.commands.run_command = run_command
        self.settings = {"wifi": True, "ota": False, "password": "", "hostname": "anlage"}
        for patcher in (mock.patch.object(upload.headless_esp32_ota, "load_settings", return_value=self.settings), mock.patch.object(upload, "HP"),
                        mock.patch.object(upload, "web_logging"), mock.patch("proggen.M28_Diverse.Is_PlatformIO", return_value=True)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_setup(self):
        with mock.patch.object(M43, "Compile_and_Upload_ESP32_Setup") as setup:
            asyncio.run(self.upload.Upload(self.page)._transfer_setup())
        self.assertEqual((setup.call_args.kwargs["host"], setup.call_args.kwargs["hostname"]), ("", "anlage"))

    def transfer(self, *, transport, state="ok", asked=None):
        """Setup übertragen mit WLAN und OTA. Rückgabe: Aufruf von M43 (None: nicht übertragen)"""
        self.settings.update(ota=True, password="neu", address="192.0.2.9", transport=transport, ip_mode="dhcp")
        async def io_bound(func, *args):
            return func(*args)
        async def answer():
            return asked
        states = [state] if isinstance(state, str) else list(state)
        W = self.upload.web_esp32_ota
        self.saved = []
        self.notes = mock.MagicMock()
        with mock.patch.object(M43, "Compile_and_Upload_ESP32_Setup") as setup, mock.patch.object(W.run, "io_bound", io_bound), mock.patch.object(self.upload.run, "io_bound", io_bound), \
                mock.patch.object(W, "ask_transport", mock.MagicMock(side_effect=answer)) as self.ask, mock.patch.object(W, "ask_device_password", mock.MagicMock(side_effect=answer)), \
                mock.patch.object(W.headless_esp32_ota, "save_settings", self.saved.append), mock.patch.object(W, "ui", self.notes), \
                mock.patch("headless.headless_firmware_identity.wlan_state", side_effect=states) as self.state:
            asyncio.run(self.upload.Upload(self.page)._transfer_setup())
        return setup.call_args

    def test_usb_and_wlan_from_the_sheet(self):
        call = self.transfer(transport="usb")
        self.assertEqual(call.kwargs["host"], "")
        self.state.assert_not_called()
        call = self.transfer(transport="wlan")
        self.assertEqual((call.kwargs["host"], call.kwargs["upload_password"]), ("192.0.2.9", "neu"))
        self.ask.assert_not_called()

    def test_existing_sheet_is_asked_once(self):
        call = self.transfer(transport="", asked="wlan")
        self.assertEqual(call.kwargs["host"], "192.0.2.9")
        self.assertEqual([s["transport"] for s in self.saved], ["wlan"])
        self.assertIsNone(self.transfer(transport="", asked=None))
        self.assertEqual(self.saved, [])

    def test_unreachable_device_is_reported_without_usb(self):
        self.assertIsNone(self.transfer(transport="wlan", state="unreachable"))
        self.notes.notify.assert_called_once()

    def test_other_password_in_the_device(self):
        call = self.transfer(transport="wlan", state=("password", "ok"), asked="alt")
        self.assertEqual((call.kwargs["upload_password"], call.kwargs["password"]), ("alt", "neu"))
        self.assertIsNone(self.transfer(transport="wlan", state="password", asked=None))

    def test_minimal_firmware(self):
        async def io_bound(func):
            return func()
        with mock.patch.object(M43, "Upload_Minimal_Firmware") as minimal, mock.patch.object(self.upload.run, "io_bound", io_bound):
            asyncio.run(self.upload.Upload(self.page).minimal_firmware())
        self.assertEqual(minimal.call_args.args[3:], (self.settings, "6.98"))


if __name__ == "__main__":
    unittest.main()
