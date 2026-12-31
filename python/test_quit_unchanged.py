# Datei-Version: 1.07 (2026-12-30) - test_quit_unchanged.py
# ----------------------------------------------------------------------------------------------
# Name:           test_quit_unchanged.py
# Path:           test_quit_unchanged.py
# Version:        1.07
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.07  2026-12-30  Version 7.23 (Issue 532): wiederhergestellte Muster, die noch nicht dauerhaft gespeichert sind. Zeilen mit '# v1.07'
#   1.06  2026-12-30  Version 7.21: Abschlussseite über location.replace. Zeilen mit '# v1.06'
#   1.05  2026-12-28  Version 7.05 (Issues 423 und 445): close_session ist asynchron, Rückfrage bei laufendem Vorgang. Zeilen mit '# v1.05'
#   1.04  2026-12-28  Version 7.03: Saving.mark_unsaved. Zeilen mit '# v1.04'
#   1.03  2026-12-27  Issue 356: Temp-Ordner ueber headless_tempdir.new_folder, er wird beim Beenden geloescht
#   1.02  2026-12-25  Version 6.68 (Issue 234): laedt die Klassen Quit und Saving aus _web/main/ statt den Quelltext von webmobaledlib.py. Zeilen mit '# v1.02'
#   1.01  2026-12-20  finish_quit fragt den Zugzielanzeiger (webmobaledlib 6.47, Pull Request 247): Ersatz zugziel_state im Namensraum. Zeile mit '# v1.01'
#   1.00  2026-12-11  Neu: Beenden ohne Rückfrage, wenn seit dem Laden bzw. dem letzten dauerhaften Speichern nichts geändert wurde (webmobaledlib: nothing_to_save, finish_quit, sig_clean); Raspberry Pi neu starten / herunterfahren: ohne Frage nach dem Speichern
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_quit_unchanged.py

Fuehrt quit_program, finish_quit, power_action (Klasse Quit) sowie nothing_to_save und autosave_tick (Klasse Saving) aus _web/main/ mit Ersatzobjekten aus (Oberflaeche, Signatur der Tabellen, Sitzung).
Geprueft: unveraenderter Stand = Beenden ohne Rueckfrage und mit Speichern; geaenderter Stand, noch nicht festgehaltener Stand, wiederhergestellter Stand, laufender Vorgang,
nicht lesbare Signatur = Rueckfrage wie bisher; eine Zwischensicherung gilt nicht als gespeichert; der Bezugsstand wird einmal beim ersten Durchlauf von autosave_tick festgehalten.
Nicht geprueft: Browser, echtes NiceGUI, Verbinden mit einer LichtMaschine."""
import asyncio
import os
import sys
import types
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)  # v1.02
from headless import headless_tempdir  # noqa: E402
os.environ.setdefault("MLL_DATA_DIR", headless_tempdir.new_folder("mll_quit_"))  # v1.02
from _web.main import quit as quit_module, saving as saving_module  # noqa: E402  # v1.02

with open(saving_module.__file__, encoding="utf-8") as _fh:  # v1.02
    SRC = _fh.read()  # v1.02


class El:
    def classes(self, *a, **k):
        return self

    def props(self, *a, **k):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Dlg(El):
    def __init__(self, choice):
        self.choice = choice

    def __await__(self):
        async def result():
            return self.choice
        return result().__await__()


class FakeUi:
    def __init__(self):
        self.choice = None
        self.dialogs = 0
        self.urls = []
        self.labels, self.buttons, self.notes = [], [], []
        self.navigate = types.SimpleNamespace(to=lambda url: self.urls.append(url))

    def run_javascript(self, code):  # v1.06: die Abschlussseite ersetzt die Oberfläche
        self.urls.append(code.removeprefix("location.replace('").removesuffix("')"))  # v1.06

    def dialog(self):
        self.dialogs += 1
        return Dlg(self.choice)

    def card(self):
        return El()

    def row(self):
        return El()

    def label(self, text="", *a, **k):
        self.labels.append(text)
        return El()

    def button(self, text="", *a, **k):
        self.buttons.append(text)
        return El()

    def notify(self, text, **k):
        self.notes.append(text)


class Env:
    """Ausfuehrungsumgebung der Funktionen mit Ersatzobjekten"""
    def __init__(self):
        self.ui = FakeUi()
        self.closed, self.notified, self.shutdown = [], [], []
        self.sig = ("blatt", 1)
        self.sig_error = False
        self.saved_calls = 0
        self.sudo_ok, self.popen = True, []

        async def sleep(_):
            return None

        async def io_bound(fn, *a):
            return fn(*a)

        def workbook_signature():
            if self.sig_error:
                raise RuntimeError("Blatt wird neu aufgebaut")
            return self.sig

        def save_now():
            self.saved_calls += 1

        self.AUTOSAVE = {"sig_seen": None, "sig_saved": None, "changed_at": 0.0, "saved_at": 0.0, "running": False, "sig_clean": None}
        self.state = {"busy": False}
        self.page = types.SimpleNamespace(state=self.state, zugziel_state={"view": None}, ctrl=object())  # v1.02
        self.page.saving = saving_module.Saving(self.page)  # v1.02
        self.page.quit = quit_module.Quit(self.page)  # v1.02
        self.page.saving.workbook_signature = workbook_signature  # v1.02
        self.page.saving.save_now = save_now  # v1.02
        self.restored = []  # v1.07
        self.page.saving.side_files = lambda suffix: self.restored  # v1.07
        # self.page.quit.close_session = lambda save: self.closed.append(save) or True  # v1.02  # v1.05 (entfallen)
        async def close_session(save):  # v1.05
            self.closed.append(save)  # v1.05
            return True  # v1.05
        self.page.quit.close_session = close_session  # v1.05
        self.page.quit.notify_other_clients = lambda kind, saved, lang: self.notified.append((kind, saved))  # v1.02
        dialogs = types.SimpleNamespace(safe_delete=lambda dlg: None)  # v1.02
        for module in (quit_module, saving_module):  # v1.02
            module.ui, module.web_dialogs = self.ui, dialogs  # v1.02
            module.run = types.SimpleNamespace(io_bound=io_bound)  # v1.02
            module.tr = lambda text, **k: text.format(**k) if k else text  # v1.02
        saving_module._AUTOSAVE = self.AUTOSAVE  # v1.02
        saving_module.AUTOSAVE_IDLE = saving_module.AUTOSAVE_INTERVAL = 0  # v1.02
        quit_module.asyncio = types.SimpleNamespace(sleep=sleep)  # v1.02
        quit_module._current_language_number = lambda: 1  # v1.02
        quit_module.safe_shutdown = lambda ctrl: self.shutdown.append(True)  # v1.02
        quit_module.sudo_allows = lambda action: self.sudo_ok  # v1.02
        quit_module.systemctl_path = lambda: "systemctl"  # v1.02
        quit_module.subprocess = types.SimpleNamespace(Popen=lambda cmd: self.popen.append(cmd))  # v1.02

    def quit(self):
        asyncio.run(self.page.quit.quit_program())  # v1.02

    def power(self, reboot):
        asyncio.run(self.page.quit.power_action(reboot))  # v1.02

    def tick(self):
        asyncio.run(self.page.saving.autosave_tick())  # v1.02

    def clean_at_start(self):
        self.AUTOSAVE["sig_clean"] = self.sig


class QuitUnchangedTests(unittest.TestCase):
    def test_unchanged_quits_without_question_and_saves(self):
        e = Env()
        e.clean_at_start()
        e.quit()
        self.assertEqual(e.ui.dialogs, 0)
        self.assertEqual(e.closed, [True])
        self.assertEqual(e.shutdown, [True])
        self.assertEqual(e.ui.urls, ["/beendet?saved=1&lang=1"])
        self.assertEqual(e.notified, [("quit", True)])

    def test_changed_asks(self):
        for choice, expected in (("save", [True]), ("nosave", [False]), (None, [])):
            e = Env()
            e.clean_at_start()
            e.sig = ("blatt", 2)                                       # eine Zelle wurde geaendert
            e.ui.choice = choice
            e.quit()
            self.assertEqual(e.ui.dialogs, 1, choice)
            self.assertEqual(e.closed, expected, choice)
            self.assertEqual(len(e.shutdown), 1 if expected else 0, choice)

    def test_baseline_not_yet_known_asks(self):
        e = Env()                                                       # sig_clean = None: kurz nach dem Start
        e.ui.choice = "save"
        e.quit()
        self.assertEqual(e.ui.dialogs, 1)

    def test_restored_state_asks_even_if_unchanged_since(self):
        e = Env()
        e.AUTOSAVE["sig_clean"] = False                                 # nach dem Wiederherstellen einer Sicherung
        e.ui.choice = "nosave"
        e.quit()
        self.assertEqual(e.ui.dialogs, 1)
        self.assertEqual(e.closed, [False])

    def test_restored_patterns_ask(self):  # v1.07
        env = Env()  # v1.07
        env.AUTOSAVE["sig_clean"] = env.sig  # v1.07
        self.assertTrue(env.page.saving.nothing_to_save())  # v1.07
        env.restored.append(("Muster", "x.vor_wiederherstellen.json"))  # v1.07
        self.assertFalse(env.page.saving.nothing_to_save())  # v1.07

    def test_autosave_does_not_count_as_saved(self):
        e = Env()
        e.clean_at_start()
        e.sig = ("blatt", 2)
        e.AUTOSAVE["sig_saved"] = e.sig                                 # nur zwischengesichert: die Datei ist noch alt
        e.ui.choice = "nosave"
        e.quit()
        self.assertEqual(e.ui.dialogs, 1)
        self.assertEqual(e.closed, [False])

    def test_busy_or_running_asks(self):
        for key, holder in (("busy", "state"), ("running", "AUTOSAVE")):
            e = Env()
            e.clean_at_start()
            getattr(e, holder)[key] = True
            e.ui.choice = "save"
            e.quit()
            self.assertEqual(e.ui.dialogs, 2 if key == "busy" else 1, key)  # v1.05: laufender Vorgang fragt vorher eigens nach

    def test_running_job_can_be_kept(self):  # v1.05
        e = Env()
        e.clean_at_start()
        e.state["busy"] = True
        e.ui.choice = False                                             # „Warten“
        e.quit()
        self.assertEqual((e.ui.dialogs, e.closed, e.shutdown), (1, [], []))

    def test_unreadable_signature_asks(self):
        e = Env()
        e.clean_at_start()
        e.sig_error = True
        e.ui.choice = "save"
        e.quit()
        self.assertEqual(e.ui.dialogs, 1)

    def test_baseline_is_set_once_by_first_tick(self):
        e = Env()
        e.tick()
        self.assertEqual(e.AUTOSAVE["sig_clean"], ("blatt", 1))
        self.assertEqual(e.AUTOSAVE["sig_saved"], ("blatt", 1))
        e.sig = ("blatt", 2)                                            # Aenderung: Zwischensicherung, aber der Bezugsstand bleibt
        e.tick()
        self.assertEqual(e.saved_calls, 1)
        self.assertEqual(e.AUTOSAVE["sig_clean"], ("blatt", 1))
        e.ui.choice = "save"
        e.quit()
        self.assertEqual(e.ui.dialogs, 1)

    def test_tick_does_not_overwrite_restored_marker(self):
        e = Env()
        e.AUTOSAVE["sig_clean"] = False
        e.tick()
        self.assertIs(e.AUTOSAVE["sig_clean"], False)

    def test_start_connect_quit_without_change(self):
        e = Env()
        e.tick()                                                        # Start: der geladene Stand ist der Bezug
        e.tick()                                                        # Verbinden aendert die Tabellen nicht
        e.quit()
        self.assertEqual(e.ui.dialogs, 0)
        self.assertEqual(e.closed, [True])

    def test_power_unchanged_asks_only_for_confirmation(self):
        for reboot, action in ((True, "reboot"), (False, "poweroff")):
            e = Env()
            e.clean_at_start()
            e.ui.choice = "save"
            e.power(reboot)
            self.assertEqual(e.ui.dialogs, 1)                          # die Bestaetigung bleibt (der ganze Rechner wird neu gestartet)
            self.assertNotIn("Ohne Speichern (O)", e.ui.buttons)       # aber keine Frage nach dem Speichern
            self.assertFalse(any("Mit \"Speichern\"" in x for x in e.ui.labels), e.ui.labels)
            self.assertEqual(e.closed, [True])                         # gesichert wird trotzdem
            self.assertEqual(e.popen, [["sudo", "-n", "systemctl", action]])
            self.assertEqual(e.notified, [("reboot" if reboot else "poweroff", True)])

    def test_power_unchanged_cancel_does_nothing(self):
        e = Env()
        e.clean_at_start()
        e.ui.choice = None
        e.power(True)
        self.assertEqual(e.closed, [])
        self.assertEqual(e.popen, [])

    def test_power_changed_asks_as_before(self):
        for choice, expected in (("save", [True]), ("nosave", [False])):
            e = Env()
            e.clean_at_start()
            e.sig = ("blatt", 2)
            e.ui.choice = choice
            e.power(True)
            self.assertIn("Ohne Speichern (O)", e.ui.buttons)
            self.assertTrue(any("Mit \"Speichern\"" in x for x in e.ui.labels), e.ui.labels)
            self.assertEqual(e.closed, expected)
            self.assertEqual(len(e.popen), 1)

    def test_power_without_sudo_rule_shows_no_dialog(self):
        e = Env()
        e.clean_at_start()
        e.sudo_ok = False
        e.power(True)
        self.assertEqual(e.ui.dialogs, 0)
        self.assertEqual(e.closed, [])
        self.assertEqual(len(e.ui.notes), 1)

    def test_sources_set_the_baseline_on_save_and_restore(self):
        self.assertRegex(SRC, r'_AUTOSAVE\["sig_clean"\] = _AUTOSAVE\["sig_saved"\]')                       # dauerhaftes Speichern (Strg+S)
        self.assertEqual(SRC.count('_AUTOSAVE["sig_clean"] = False'), 3)                                    # Wiederherstellen, Sicherungsdatei oeffnen, mark_unsaved  # v1.04


if __name__ == "__main__":
    unittest.main(verbosity=2)
