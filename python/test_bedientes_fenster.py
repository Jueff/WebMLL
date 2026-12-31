# Datei-Version: 1.00 (2026-12-28) - test_bedientes_fenster.py
# ----------------------------------------------------------------------------------------------
# Name:           test_bedientes_fenster.py
# Path:           test_bedientes_fenster.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu: gemeinsame Rückrufe gehen an das bediente Browserfenster (_web/web_active_window.py)
# ----------------------------------------------------------------------------------------------
"""Zwei nachgebildete Browserfenster mit verschiedenen Blättern, ohne Browser und ohne Hardware."""
import asyncio
import os
import re
import types
import unittest

from _web import web_active_window as AW
from _web.main.connection import Connection

HERE = os.path.dirname(os.path.abspath(__file__))


class Client:
    def __init__(self, name):
        self.id = name
        self.has_socket_connection = False


class Sheet:
    def __init__(self, port):
        self.port = port

    def Cells(self, row, col):
        return self.port


def window(name, port):
    """Fenster mit eigenem Blatt: Rückruf für den Anschluss wie in build_page()"""
    client = Client(name)
    ctrl = types.SimpleNamespace(getConfigData=lambda key: "")
    page = types.SimpleNamespace(ctrl=ctrl, state={"ws": Sheet(port)})
    connection = Connection(page)
    connection._port_hint_flag = lambda: False
    provider = AW.hook(client, "sheet_port", lambda: connection._stored_ports()[0] or None)
    return client, provider


class ActiveWindowTest(unittest.TestCase):
    def setUp(self):
        AW._windows.clear()
        AW._running.clear()

    def two_windows(self):
        a, _ = window("A", "COM16")
        a.has_socket_connection = True
        b, provider = window("B", "COM41")        # zuletzt aufgebaut: sein Rückruf steht an der gemeinsamen Stelle
        b.has_socket_connection = True
        return a, b, provider

    def test_input_decides_not_the_last_built_window(self):
        a, b, provider = self.two_windows()
        AW.touch(a)
        self.assertEqual(provider(), "COM16")
        AW.touch(b)
        self.assertEqual(provider(), "COM41")
        AW.touch(a)
        self.assertEqual(provider(), "COM16")

    def test_without_input_the_last_built_connected_window(self):
        a, b, provider = self.two_windows()
        self.assertEqual(provider(), "COM41")
        b.has_socket_connection = False
        self.assertEqual(provider(), "COM16")

    def test_a_page_still_being_built_does_not_take_over(self):
        a, _ = window("A", "COM16")
        a.has_socket_connection = True
        _b, provider = window("B", "COM41")        # noch nicht verbunden
        self.assertEqual(provider(), "COM16")

    def test_closed_window(self):
        a, b, provider = self.two_windows()
        AW.touch(b)
        AW.forget(b)
        self.assertEqual(provider(), "COM16")
        AW.forget(a)
        self.assertEqual(provider(), "COM41")      # keines mehr: der eingetragene Rückruf selbst

    def test_running_command_wins_over_input_elsewhere(self):
        a, b, provider = self.two_windows()
        with AW.running(a):
            AW.touch(b)
            self.assertEqual(provider(), "COM16")
        self.assertEqual(provider(), "COM41")

    def test_running_is_released_after_an_error(self):
        a, b, provider = self.two_windows()
        with self.assertRaises(RuntimeError):
            with AW.running(a):
                raise RuntimeError
        self.assertEqual(AW._running, [])

    def test_only_one_window_is_current(self):
        a, b, _provider = self.two_windows()
        AW.touch(a)
        self.assertEqual((AW.is_current(a), AW.is_current(b)), (True, False))
        self.assertTrue(AW.is_current(None))       # nicht aufgenommen

    def test_given_window_wins(self):
        """Verbinden nach der Erkennung bekommt das Fenster des Befehls als Argument"""
        a, b = Client("A"), Client("B")

        async def connect_a(client):
            return "A"

        async def connect_b(client):
            return "B"
        AW.hook(a, "auto_connect", connect_a)
        call = AW.hook(b, "auto_connect", connect_b)
        AW.touch(b)
        self.assertEqual(asyncio.run(call(a)), "A")

    def test_broadcast(self):
        seen = []
        AW.broadcast(Client("A"), "done", lambda form: seen.append("A" + form))
        call = AW.broadcast(Client("B"), "done", lambda form: seen.append("B" + form))
        call("x")
        self.assertEqual(seen, ["Ax", "Bx"])


class WiringTest(unittest.TestCase):
    def test_build_page_registers_the_shared_callbacks_per_window(self):
        """Eine direkte Zuweisung ließe wieder das zuletzt aufgebaute Fenster gelten"""
        names = ("wifi_target_provider", 'web_dialogs._bridge["auto_connect"]', "sheet_port_provider", "sheet_provider",
                 "minimal_firmware_handler", "arduino_settings_handler", "ota_upload_handler", "web_show_page", "web_select_row")
        found = set()
        for path in ("webmobaledlib.py", "_web/main/tab_pages.py", "_web/forms/exchange_banner.py"):
            with open(os.path.join(HERE, path), encoding="utf-8") as f:
                for line in f:
                    code = line.strip()
                    for name in names:
                        if not code.startswith("#") and re.search(re.escape(name) + r"\s*=(?!=)", code):
                            found.add(name)
                            self.assertRegex(code, r"=\s*(active_window|web_active_window)\.hook\(", path + ": " + code)
        self.assertEqual(found, set(names))


if __name__ == "__main__":
    unittest.main()
