# Datei-Version: 1.00 (2026-12-30) - test_upload_ergebnis.py
# ----------------------------------------------------------------------------------------------
# Name:           test_upload_ergebnis.py
# Path:           test_upload_ergebnis.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu: Create_HeaderFile gibt das Ergebnis des Hochladens zurück
# ----------------------------------------------------------------------------------------------
"""Aufruf: python -m pytest test_upload_ergebnis.py

Aufbau wie test_header_abbruch.py (dort übernommen): echter Generator, ersetzt sind Meldungsfenster, Hochladen und Testtasten,
hier zusätzlich die Prüfung des Geräts am Anschluss. Nicht geprüft: Oberfläche, Build, Hardware."""
import unittest
from unittest.mock import patch

import test_header_abbruch as base

_Aufbau = base.HeaderAbbruchTests.__dict__  # nicht erben, sonst liefen dessen Tests hier noch einmal


class UploadErgebnisTests(unittest.TestCase):
    setUpClass = _Aufbau["setUpClass"]
    tearDownClass = _Aufbau["tearDownClass"]

    def setUp(self):
        _Aufbau["setUp"](self)
        p = patch.object(self.M08, "Check_Device_Type_For_Sheet", return_value=True)  # ohne Blick auf die Anschlüsse
        p.start()
        self.addCleanup(p.stop)

    def test_hochladen_gelungen(self):
        self.upload.return_value = True
        self.assertIs(self.M06.Create_HeaderFile(), True)
        self.upload.assert_called_once()

    def test_hochladen_gescheitert_oder_abgebrochen(self):
        self.upload.return_value = False
        self.assertIs(self.M06.Create_HeaderFile(), False)
        self.upload.assert_called_once()
        self.reset.assert_called_once()  # die Testtasten werden wie bisher auch nach einem Fehler zurückgesetzt

    def test_neustart_mit_neuem_board_gescheitert(self):
        self.upload.return_value = False
        self.assertIs(self.M08.Restart_With_New_Board(self.M02.BOARD_NANO_NEW), False)

    def test_nur_dateien_erzeugen(self):
        # Simulator und M30.CreateHeaderFile werten den Rückgabewert aus: die Kopfdatei ist geschrieben, auch wenn z. B. kein Build-Befehl entsteht
        self.upload.return_value = False
        self.assertIs(self.M06.Create_HeaderFile(True), True)

    def test_nur_kopfdatei(self):
        for dynamic in (False, True):
            with self.subTest(DynamicConfig=dynamic):
                self.assertIs(self.M06.Create_HeaderFile(HeaderOnly=True, DynamicConfig=dynamic), True)
        self.upload.assert_not_called()


if __name__ == "__main__":
    unittest.main()
