# -*- coding: utf-8 -*-
#
#         webMobaLedLib: Test
#
# Datei-Version: 1.00 (2026-12-27) - test_start_wiederherstellen.py
# ----------------------------------------------------------------------------------------------
# Name:           test_start_wiederherstellen.py
# Path:           test_start_wiederherstellen.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu: die Abläufe vom Start warten, bis der Anwender über den gesicherten Stand entschieden hat
# ----------------------------------------------------------------------------------------------
"""Start der Hauptseite (_web/main/startup.py): solange die Frage "Wiederherstellen" offen ist, wird nicht verbunden."""
import asyncio
import types
import unittest
from unittest import mock

from _web.main import startup


class Recovery(unittest.TestCase):
    def setUp(self):
        for state in (startup._RECOVERY, startup._STARTPAGE, startup._AUTOCONNECT):
            old = dict(state)
            self.addCleanup(state.update, old)
        self.calls, self.deleted = [], []
        self.client = self.window()
        test = self

        class Context:                              # ui.context.client: das Fenster, das gerade aufgebaut wird
            client = property(lambda _: test.client)
        context = Context()
        p = mock.patch.object(startup, "ui", types.SimpleNamespace(context=context, timer=self.timer))
        p.start()
        self.addCleanup(p.stop)
        self.timers = {}

    def window(self):
        return types.SimpleNamespace(_deleted=False, on_delete=self.deleted.append, has_socket_connection=True)

    def timer(self, _delay, func, once=False):
        self.timers[getattr(func, "__name__", "")] = func

    async def tick(self):
        self.calls.append("sichern")

    def build(self, choice, reset=True):
        async def offer_recovery():
            await choice.wait()
            self.calls.append("gewählt")

        async def startup_autoconnect():
            self.calls.append("verbinden")
        page = types.SimpleNamespace(saving=types.SimpleNamespace(autosave_tick=self.tick, offer_recovery=offer_recovery),
                                     connection=types.SimpleNamespace(startup_autoconnect=startup_autoconnect))
        if reset:
            startup._RECOVERY.update(checked=False, open=False, owner=None)
            startup._AUTOCONNECT["done"] = startup._STARTPAGE["done"] = False
        startup.Startup(page).build()

    def test_connects_only_after_the_choice(self):
        async def run():
            choice = asyncio.Event()
            self.build(choice)
            tasks = [asyncio.ensure_future(self.timers[n]()) for n in ("startup_autoconnect", "offer_recovery")]
            await self.timers["autosave_tick"]()
            await asyncio.sleep(0.5)
            self.assertEqual(self.calls, [])          # weder verbunden noch die Sicherung überschrieben
            choice.set()
            await asyncio.wait_for(asyncio.gather(*tasks), 2)
        asyncio.run(run())
        self.assertEqual(self.calls, ["gewählt", "verbinden"])
        self.assertFalse(startup._RECOVERY["open"])

    def test_window_closed_without_choice_asks_again(self):
        async def run():
            self.build(asyncio.Event())
            offer = asyncio.ensure_future(self.timers["offer_recovery"]())
            connect = asyncio.ensure_future(self.timers["startup_autoconnect"]())
            await asyncio.sleep(0.3)
            for handler in self.deleted:          # NiceGUI: erst die Handler, dann ist der Client gelöscht
                handler()
            self.client._deleted = True
            await asyncio.wait_for(connect, 2)
            offer.cancel()
        asyncio.run(run())
        self.assertEqual(self.calls, [])
        self.assertEqual((startup._RECOVERY["checked"], startup._RECOVERY["open"], startup._AUTOCONNECT["done"]), (False, False, False))

    def test_reloaded_window_asks_again(self):
        async def run():
            old, choice = self.client, asyncio.Event()
            self.build(asyncio.Event())
            first = self.timers.pop("startup_autoconnect")
            first = asyncio.ensure_future(first())
            self.client = self.window()                 # neu geladen: die neue Seite baut sich auf, die alte ist noch verbunden
            self.timers.clear()
            self.build(choice, reset=False)
            self.assertNotIn("offer_recovery", self.timers)
            takeover = asyncio.ensure_future(self.timers["take_over_recovery"]())
            await asyncio.sleep(0.1)
            old.has_socket_connection = False           # jetzt ist die alte getrennt
            await asyncio.sleep(0.8)
            connect = asyncio.ensure_future(self.timers["startup_autoconnect"]())
            await asyncio.sleep(0.3)
            self.assertEqual(self.calls, [])
            choice.set()
            await asyncio.wait_for(asyncio.gather(first, takeover, connect), 2)
        asyncio.run(run())
        self.assertEqual(self.calls, ["gewählt", "verbinden"])   # nur das neue Fenster verbindet


if __name__ == "__main__":
    unittest.main()
