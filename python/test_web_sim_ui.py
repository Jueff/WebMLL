# Datei-Version: 1.00 (2026-12-13) - test_web_sim_ui.py
# Prueft die Simulator-Teile der Oberflaeche (_web/web_sim_ui.py) mit den echten Funktionen.
import asyncio
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _web.web_sim_ui as UI
import proggen.M39_Simulator as M39


class FakeButton:
    def __init__(self):
        self.visible = None

    def set_visibility(self, value):
        self.visible = value


class TestSimUi(unittest.TestCase):
    def setUp(self):
        UI._sim_button["b"] = None

    def test_visibility_follows_sim_select(self):
        btn = FakeButton()
        UI.register_button(btn)
        with mock.patch.object(M39, "Sim_Select_Enabled", return_value=True):
            UI.apply_visibility()
        self.assertTrue(btn.visible)
        with mock.patch.object(M39, "Sim_Select_Enabled", return_value=False):
            UI.apply_visibility()
        self.assertFalse(btn.visible)

    def test_visibility_without_button_does_nothing(self):
        with mock.patch.object(M39, "Sim_Select_Enabled", return_value=True):
            UI.apply_visibility()  # darf nicht abstuerzen

    def test_simulate_setup_sets_override_and_resets(self):
        seen = []
        calls = []

        async def upload():
            seen.append(M39.Set_Sim_Override.call_args)
            calls.append("upload")

        with mock.patch.object(M39, "Set_Sim_Override") as ov:
            asyncio.run(UI.simulate_setup(upload))
        self.assertEqual(calls, ["upload"])
        self.assertEqual([c.args for c in ov.call_args_list], [(3,), (None,)])

    def test_simulate_setup_resets_override_on_error(self):
        async def upload():
            raise RuntimeError("Fehler beim Uebertragen")

        with mock.patch.object(M39, "Set_Sim_Override") as ov:
            with self.assertRaises(RuntimeError):
                asyncio.run(UI.simulate_setup(upload))
        self.assertEqual(ov.call_args_list[-1].args, (None,))


if __name__ == "__main__":
    unittest.main()
