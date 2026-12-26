# Datei-Version: 1.00 (2026-12-25) - test_farbrad.py
# ----------------------------------------------------------------------------------------------
# Name:           test_farbrad.py
# Path:           test_farbrad.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu: Farbrad des Farb Tests ueber eine eigene Adresse, Mausbewegungen gedrosselt (web_colorcheck 1.17)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_farbrad.py   (keine Hardware nötig)

Das Farbrad darf nicht mit jeder Mausbewegung mitgeschickt werden (früher rund 60 kB je Bewegung, auf langsamen Rechnern staute sich der Farb Test)."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _web import web_colorcheck as W  # noqa: E402


class WheelTests(unittest.TestCase):
    def test_url_is_short_and_served(self):
        from fastapi.testclient import TestClient
        from nicegui import app
        url = W.wheel_url(W.ColorCheckModel.WHEEL, 255, 200, 100)
        self.assertLess(len(url), 60)
        client = TestClient(app)
        answer = client.get(url)
        self.assertEqual(answer.status_code, 200)
        self.assertEqual(answer.headers["content-type"], "image/png")
        self.assertEqual(answer.content, W.wheel_png(W.ColorCheckModel.WHEEL, 255, 200, 100))
        self.assertTrue(answer.content.startswith(b"\x89PNG"))
        self.assertEqual(client.get(W.WHEEL_ROUTE + "/400_0_200_100.png").status_code, 404)
        self.assertEqual(client.get(W.WHEEL_ROUTE + "/9000_255_200_100.png").status_code, 404)

    def test_mouse_is_throttled(self):
        ui, picked = mock.Mock(), []
        model = mock.Mock(WHEEL=400, cor_red=255, cor_green=255, cor_blue=255)
        image = W.wheel_image(ui, model, lambda x, y: picked.append((x, y)))
        self.assertFalse(ui.interactive_image.call_args.args[0].startswith("data:"))
        (name, handler), options = image.on.call_args
        self.assertEqual(name, "mouse")
        self.assertGreater(options["throttle"], 0)
        self.assertIn("mousedown", options["js_handler"])
        handler(mock.Mock(args={"x": 12, "y": 30.5}))
        self.assertEqual(picked, [(12.0, 30.5)])


if __name__ == "__main__":
    unittest.main()
