# Datei-Version: 1.01 (2026-12-28) - test_wlan_verlust.py
# ----------------------------------------------------------------------------------------------
# Name:           test_wlan_verlust.py
# Path:           test_wlan_verlust.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  espota läuft über run_streaming (Issue 65, Schritt 1)
#   1.00  2026-12-23  Neu: Verbindungsverlust im WLAN (Issue 245) und Wiederholung abgebrochener OTA-Uebertragungen
# ----------------------------------------------------------------------------------------------
import socket
import sys
import threading
import unittest
from unittest.mock import MagicMock, patch

from _web import web_serial
from headless import headless_esp32_ota as ota

IMAGE = b"\xe9" + b"\0" * 63


class SocketWatchTests(unittest.TestCase):
    def test_keepalive_is_active_on_tcp_port(self):
        with socket.create_server(("127.0.0.1", 0)) as server:
            port = web_serial.TcpPort("127.0.0.1", server.getsockname()[1])
            try:
                self.assertTrue(port.sock.getsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE))
                if sys.platform.startswith("linux"):
                    self.assertEqual(port.sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE), 5)
                    self.assertEqual(port.sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_USER_TIMEOUT), web_serial.TCP_DEAD_AFTER * 1000)
            finally:
                port.close()

    def test_unknown_option_does_not_break_connection(self):
        sock = MagicMock()
        sock.setsockopt.side_effect = OSError("nicht unterstuetzt")
        web_serial.watch_socket(sock)

    def _telnet_loop(self, stopped):
        page = MagicMock()
        port = MagicMock(is_open=True)
        port.read_until.side_effect = OSError("timed out")
        page.arduino = port
        stop = threading.Event()
        if stopped:
            port.read_until.side_effect = lambda *a, **k: (stop.set(), (_ for _ in ()).throw(OSError()))[0]
        web_serial.SerialMixin._reader_loop_lines(page, port, stop)
        return page

    def test_telnet_reader_reports_loss(self):
        self._telnet_loop(False)._connection_lost.assert_called_once()

    def test_telnet_reader_is_silent_after_disconnect(self):
        self._telnet_loop(True)._connection_lost.assert_not_called()


class OtaRetryTests(unittest.TestCase):
    def _upload(self, *results):
        answers = iter(results)

        def espota(command, report, timeout, secrets=()):  # v1.01: espota laeuft ueber run_streaming
            code, text = next(answers)
            report(text.replace(secrets[0], "********"))
            return code
        with patch.object(ota, "find_uploader", return_value=["espota"]), patch("headless.headless_firmware_identity.ensure_target"), \
                patch.object(ota, "run_streaming", side_effect=espota) as run, patch.object(ota.headless_process.Job, "wait") as wait:
            code, output = ota.upload("127.0.0.1", "geheim", "firmware.bin", IMAGE)
        return code, output, run.call_count, wait.call_count

    def test_aborted_transfer_is_repeated(self):
        code, output, runs, waits = self._upload((1, "Uploading 40%\n[ERROR]: Error Uploading geheim"), (0, "Success"))
        self.assertEqual((code, runs, waits), (0, 2, 1))
        self.assertIn("Error Uploading", output)
        self.assertIn("(2", output)
        self.assertNotIn("geheim", output)

    def test_gives_up_after_three_attempts(self):
        self.assertEqual(self._upload(*[(1, "Error Uploading")] * 3)[0::2], (1, 3))

    def test_other_errors_are_not_repeated(self):
        for text in ("Authentication Failed", ota.NO_RESPONSE, "No response from the ESP"):
            with self.subTest(text=text):
                self.assertEqual(self._upload((1, text))[2], 1)

    def test_back_port_skips_busy_port(self):
        self.assertIn(ota.back_port(), range(ota.HOST_PORT, ota.HOST_PORT + ota.OTA_ATTEMPTS))
        with socket.socket() as busy:
            busy.bind(("0.0.0.0", 0))
            busy.listen(1)
            with patch.object(ota, "HOST_PORT", busy.getsockname()[1]):
                self.assertNotEqual(ota.back_port(), busy.getsockname()[1])


if __name__ == "__main__":
    unittest.main()
