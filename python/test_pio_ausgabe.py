# Datei-Version: 1.00 (2026-12-27) - test_pio_ausgabe.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pio_ausgabe.py
# Path:           test_pio_ausgabe.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu: die Ausgabe der Python-Programme beim Kompilieren (PlatformIO) kommt in UTF-8 an
# ----------------------------------------------------------------------------------------------
import os
import subprocess
import sys
import unittest
from unittest import mock

from headless.headless_upload import _pio_env


class PioOutputTests(unittest.TestCase):

    def test_umlauts_arrive_as_utf8(self):
        with mock.patch.dict(os.environ, {"PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}):  # wie die Vorgabe unter Windows
            env = _pio_env()
        out = subprocess.run([sys.executable, "-c", "print('C:/Users/J\\u00fcrgen')"], capture_output=True, env=env, check=True).stdout
        self.assertEqual(out.decode("utf-8").strip(), "C:/Users/Jürgen")


if __name__ == "__main__":
    unittest.main(verbosity=2)
