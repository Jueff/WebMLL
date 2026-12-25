# Datei-Version: 1.00 (2026-12-21) - test_log_progress.py
# Name:           test_log_progress.py
# Path:           test_log_progress.py
# Version:        1.00
# Last Update:    2026-12-21
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-21  Neu: Fortschrittsanzeige des Fensters Kompilieren und Hochladen (web_log 1.22) aus der Ausgabe von esptool, avrdude und espota: Werte nie rückwärts, Bereiche von esptool, 100 % bei 'Hard resetting via', grüne oder rote Leiste am Ende des Vorgangs. Zeilen mit '# v1.00'
"""Aufruf: python -m unittest test_log_progress

Prüft ohne Browser, ob das Log-Fenster aus der Ausgabe eines Uploads den Fortschritt liest.
"""
import unittest  # v1.00

from _web import web_log  # v1.00


class LogProgressTests(unittest.TestCase):  # v1.00
    def make_log(self):  # v1.00: Fenster ohne Oberfläche; set_progress wird aufgezeichnet
        log = web_log.WebLog(None)  # v1.00
        shown = []  # v1.00
        log.set_progress = lambda value=None, text="": shown.append((value, text))  # v1.00
        return log, shown  # v1.00

    def test_avrdude_percent_line_is_read_and_never_goes_back(self):  # v1.00
        log, shown = self.make_log()  # v1.00
        log.add_text_to_textwindow("avrdude: Writing | ##########  | 45%\n")  # v1.00
        log.add_text_to_textwindow("avrdude: Writing | ###########  | 30%\n")  # v1.00: rückwärts, wird nicht angezeigt
        log.add_text_to_textwindow("avrdude: Writing | ############ | 80%\n")  # v1.00
        self.assertEqual([round(v, 2) for v, _ in shown], [0.45, 0.80])  # v1.00

    def test_esptool_regions_are_added_up(self):  # v1.00
        log, shown = self.make_log()  # v1.00
        log.add_text_to_textwindow("Flash will be erased from 0x00010000 to 0x0001ffff\n")  # v1.00
        log.add_text_to_textwindow("Flash will be erased from 0x00100000 to 0x0010ffff\n")  # v1.00
        log.add_text_to_textwindow("Compressed 100 bytes to 50\n")  # v1.00
        log.add_text_to_textwindow("\rWriting at 0x00010000... (100 %)\r")  # v1.00: erster Bereich fertig
        self.assertTrue(shown)  # v1.00
        self.assertLess(shown[-1][0], 1)  # v1.00: erst nach beiden Bereichen 100 %, nie 100 % bei nur einem

    def test_partial_line_is_completed_by_the_next_block(self):  # v1.00
        log, shown = self.make_log()  # v1.00
        log.add_text_to_textwindow("Uploading ... 4")  # v1.00
        log.add_text_to_textwindow("5%\n")  # v1.00
        self.assertEqual([round(v, 2) for v, _ in shown], [0.45])  # v1.00

    def test_esptool_finished_sets_100_percent(self):  # v1.00
        log, shown = self.make_log()  # v1.00
        for text in ("Flash will be erased from 0x00010000 to 0x0001ffff\n", "Compressed 100 bytes to 50\n",
                     "\rWriting at 0x00010000... (100 %)\r", "Hash of data verified.\n", "Leaving...\n", "Hard resetting via RTS pin...\n"):  # v1.00
            log.add_text_to_textwindow(text)  # v1.00
        self.assertEqual(round(shown[-2][0], 2), 0.99)  # v1.00: UsbFlashProgress meldet höchstens 99 %
        self.assertEqual(shown[-1][0], 1.0)  # v1.00: erst 'Hard resetting via' beendet esptool: 100 %
        log.add_text_to_textwindow("Hard resetting via RTS pin...\n")  # v1.00: nicht noch einmal
        self.assertEqual(shown[-1][0], 1.0)  # v1.00

    def test_no_bar_value_without_an_upload_before_hard_reset(self):  # v1.00
        log, shown = self.make_log()  # v1.00
        log.add_text_to_textwindow("Hard resetting via RTS pin...\n")  # v1.00: kein Fortschritt vorher: keine Leiste
        self.assertEqual(shown, [])  # v1.00

    def test_other_output_does_not_show_a_bar(self):  # v1.00
        log, shown = self.make_log()  # v1.00
        log.add_text_to_textwindow("Bibliothek installiert, 45 % der Liste\n")  # v1.00
        log.add_text_to_textwindow("Compiling .pio/build/esp32\r")  # v1.00
        self.assertEqual(shown, [])  # v1.00


class ProgressBarStateTests(unittest.TestCase):  # v1.00: die Elemente sind Attrappen, der Zustand der Leiste wird geprueft
    def make_log(self):  # v1.00
        from unittest.mock import Mock
        log = web_log.WebLog(None)  # v1.00
        log._prog_box, log._prog_bar, log._prog_label = Mock(visible=False), Mock(), Mock()  # v1.00
        return log  # v1.00

    def test_starts_animated_then_shows_real_values(self):  # v1.00
        log = self.make_log()  # v1.00
        log._apply_progress(0, "", True)  # v1.00
        log._prog_box.set_visibility.assert_called_with(True)  # v1.00
        log._prog_bar.props.assert_called_with("indeterminate rounded", remove="stripe reverse query")  # v1.00
        log._apply_progress(0.4, "Upload-Fortschritt: 40 %")  # v1.00
        log._prog_bar.props.assert_called_with(remove="indeterminate")  # v1.00: erster echter Wert beendet die Animation
        log._prog_bar.set_value.assert_called_with(0.4)  # v1.00
        log._prog_label.set_text.assert_called_with("Upload-Fortschritt: 40 %")  # v1.00

    def test_result_colors_green_or_red_only_when_the_bar_is_shown(self):  # v1.00
        log = self.make_log()  # v1.00
        log._apply_progress_result(True)  # v1.00: nicht sichtbar (kein Upload): nichts
        log._prog_bar.set_text_color.assert_not_called()  # v1.00
        log._prog_box.visible = True  # v1.00
        log._apply_progress_result(True)  # v1.00
        log._prog_bar.set_text_color.assert_called_with("positive")  # v1.00
        log._prog_bar.props.assert_called_with("track-color=green-2")  # v1.00
        log._prog_bar.set_value.assert_called_with(1)  # v1.00
        log._prog_bar.set_value.reset_mock()  # v1.00
        log._apply_progress_result(False)  # v1.00
        log._prog_bar.set_text_color.assert_called_with("negative")  # v1.00
        log._prog_bar.props.assert_called_with("track-color=red-2")  # v1.00
        log._prog_bar.set_value.assert_not_called()  # v1.00: bei Fehler bleibt der Wert stehen

    def test_hiding_resets_the_colors_for_the_next_run(self):  # v1.00
        log = self.make_log()  # v1.00
        log._apply_progress(None, "")  # v1.00
        log._prog_box.set_visibility.assert_called_with(False)  # v1.00
        log._prog_bar.set_text_color.assert_called_with("primary")  # v1.00

    def test_end_of_the_run_finishes_the_bar_by_the_last_result(self):  # v1.00: Abläufe ohne close_later_if_ok (minimale ESP32-Firmware)
        for result, expected in (("OK", [True]), ("Error", [False]), (None, [])):  # v1.00
            log = self.make_log()  # v1.00
            calls = []  # v1.00
            log.finish_progress = calls.append  # v1.00
            log._running = True  # v1.00
            log._last_activity = 0.0  # v1.00: lange keine Ausgabe
            log._idle_polls = 3  # v1.00
            log.last_result = result  # v1.00
            log.set_running(False)  # v1.00
            self.assertEqual(calls, expected, result)  # v1.00
            log.set_running(False)  # v1.00: schon beendet: nicht noch einmal
            self.assertEqual(calls, expected, result)  # v1.00

    def test_close_later_if_ok_finishes_the_bar_by_the_last_result(self):  # v1.00
        log = self.make_log()  # v1.00
        calls = []  # v1.00
        log.finish_progress = calls.append  # v1.00
        log.close_later = lambda *a, **k: None  # v1.00
        for result, expected in (("OK", [True]), ("Error", [False]), (None, [])):  # v1.00
            calls.clear()  # v1.00
            log.last_result = result  # v1.00
            log.close_later_if_ok(on_error=False)  # v1.00
            self.assertEqual(calls, expected, result)  # v1.00


if __name__ == "__main__":  # v1.00
    unittest.main()  # v1.00
