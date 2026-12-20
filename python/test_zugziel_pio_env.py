# Datei-Version: 1.00 (2026-12-21)
# Name: test_zugziel_pio_env.py | Version: 1.00 | Author: Jürgen Winkler
# Path: test_zugziel_pio_env.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.00 2026-12-20 Neu: Der Zugzielanzeiger baut in einem eigenen PlatformIO-Arbeitsbereich im Projekt, auch wenn PLATFORMIO_WORKSPACE_DIR gesetzt ist (headless_zugziel 1.01, headless_esp32_ota 1.23).
"""Aufruf: python -m unittest test_zugziel_pio_env

Mit PLATFORMIO_WORKSPACE_DIR=C:\\Users\\NAME~1 (ein Ordner für alle Projekte) teilten sich LichtMaschine und Zugzielanzeiger libdeps/esp32;
PlatformIO löschte die Bibliotheken des jeweils anderen Projekts und der Build brach ab."""
import os  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from unittest.mock import patch  # v1.00

from headless import headless_zugziel as data  # v1.00
from test_zugziel import sample_project  # v1.00


class PioEnvTests(unittest.TestCase):  # v1.00
    def test_workspace_is_inside_the_project_even_if_the_user_sets_a_shared_one(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            shared = {'PLATFORMIO_WORKSPACE_DIR': 'C:\\Users\\JRGEN~1', 'PLATFORMIO_BUILD_DIR': 'X:\\b', 'PLATFORMIO_LIBDEPS_DIR': 'X:\\l', 'PATH': os.environ.get('PATH', '')}  # v1.00
            with patch.dict(os.environ, shared, clear=True):  # v1.00
                env = data.pio_env(folder)  # v1.00
            self.assertEqual(Path(env['PLATFORMIO_WORKSPACE_DIR']).name, '.pio')  # v1.00
            self.assertTrue(os.path.samefile(Path(env['PLATFORMIO_WORKSPACE_DIR']).parent, folder))  # v1.00
            self.assertNotIn('PLATFORMIO_BUILD_DIR', env)  # v1.00
            self.assertNotIn('PLATFORMIO_LIBDEPS_DIR', env)  # v1.00
            self.assertEqual(env['PATH'], shared['PATH'])  # v1.00: sonst bleibt die Umgebung unverändert

    def test_build_and_upload_pass_the_project_environment(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(data, 'usb_ports', return_value={'COM7': 'ESP32'}), \
                patch.object(data, 'prepare_project', return_value=Path(folder)), \
                patch.object(data, 'pio_command', return_value=['pio']), \
                patch.object(data, 'ensure_target', return_value='ZUGZIELANZEIGER'), \
                patch('headless.headless_esp32_ota.run_streaming', return_value=0) as stream:  # v1.00
            self.assertEqual(data.upload_usb(sample_project(), folder, 'COM7', lambda text: None), 0)  # v1.00
            self.assert_project_workspaces(stream, folder, 2)  # v1.00: Build und Upload
            stream.reset_mock()  # v1.00
            self.assertEqual(data.build(sample_project(), folder, lambda text: None), 0)  # v1.00
            self.assert_project_workspaces(stream, folder, 1)  # v1.00

    def assert_project_workspaces(self, stream, folder, count):  # v1.00: Windows liefert den Kurznamen, deshalb samefile
        self.assertEqual(len(stream.call_args_list), count)  # v1.00
        for call in stream.call_args_list:  # v1.00
            workspace = Path(call.kwargs['env']['PLATFORMIO_WORKSPACE_DIR'])  # v1.00
            self.assertEqual(workspace.name, '.pio')  # v1.00
            self.assertTrue(os.path.samefile(workspace.parent, folder))  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
