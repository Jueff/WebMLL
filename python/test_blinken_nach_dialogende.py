# Datei-Version: 1.00 (2026-12-25) - test_blinken_nach_dialogende.py
# ----------------------------------------------------------------------------------------------
# Name:           test_blinken_nach_dialogende.py
# Path:           test_blinken_nach_dialogende.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu: schließt die Geräteauswahl während eines Blink-Takts, wird kein Anschluss geöffnet und der Zeitgeber endet.
# ----------------------------------------------------------------------------------------------
"""M07_COM_Port_New.__Blink_Arduino_LED mit ersetztem Dialog und Zeitgeber. Nicht geprüft: echte Hardware, Browser."""
import unittest
from unittest import mock

import proggen.M07_COM_Port as M07
import proggen.M07_COM_Port_New as M07New


class BlinkAfterDialogEndTests(unittest.TestCase):
    def tick(self, port_after_update):
        """Ein Takt ohne gewählten Anschluss ('999'); Update_SpinButton setzt CheckCOMPort auf port_after_update."""
        dialog = mock.Mock()
        dialog.Update_SpinButton.side_effect = lambda default: setattr(M07, "CheckCOMPort", port_after_update)
        with mock.patch.object(M07, "CheckCOMPort", "999"), mock.patch.object(M07New.F00, "Select_COM_Port_UserForm", dialog, create=True), \
                mock.patch.object(M07New, "Blink_Port_No_Reset", return_value=-1) as blink, mock.patch.object(M07, "DetectArduino") as detect, \
                mock.patch.object(M07New, "Ident_Send_Keepalive"), mock.patch.object(M07New, "Ident_Board_For", return_value=None), \
                mock.patch.object(M07New, "_Probe_Port_by_Opening", return_value=True), mock.patch.object(M07New, "Test_IsPicoInBootMode"), mock.patch.object(M07New.M09, "Get_Language_Str", return_value=""), \
                mock.patch.object(M07New.P01, "DoEvents"), mock.patch.object(M07New.P01, "Application") as app:
            getattr(M07New, "__Blink_Arduino_LED")()
        return dialog, blink, detect, app.OnTime

    def test_closed_dialog_ends_the_timer_without_opening_a_port(self):
        dialog, blink, detect, timer = self.tick(" ")
        blink.assert_not_called()
        detect.assert_not_called()
        dialog.Show_Status.assert_not_called()
        timer.assert_not_called()

    def test_open_dialog_keeps_the_timer_running(self):
        dialog, blink, _detect, timer = self.tick("999")
        blink.assert_not_called()
        dialog.Show_Status.assert_called_once()
        timer.assert_called_once()


if __name__ == "__main__":
    unittest.main()
