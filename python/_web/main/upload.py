# Datei-Version: 1.07 (2026-12-28) - upload.py
# ----------------------------------------------------------------------------------------------
# Name:           upload.py
# Path:           _web/main/upload.py
# Version:        1.07
# Last Update:    2026-12-28
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.07  2026-12-28  Issue 65, Schritt 6: Hochladen nach der Wahl des Blatts statt mit Rückfrage. Zeilen mit '# v1.07'
#   1.06  2026-12-28  Issue 65, Schritt 3: ESP32-Setup und minimale Firmware laufen über proggen/M43_ESP32_OTA.py, Bauen und Flashen stehen nicht mehr in der Oberfläche. Zeilen mit '# v1.06'
#   1.05  2026-12-27  Issue 334: Die minimale Firmware per USB zählt in SHARED_JOBS["flash"] mit, damit dabei keine gemerkten Geräte vergessen werden. Zeilen mit '# v1.05'
#   1.04  2026-12-27  PR 369 (Jueff): Setup übertragen wird auch abgewiesen, wenn es in einem anderen Browserfenster läuft (SHARED_JOBS). Zeilen mit '# v1.04'
#   1.03  2026-12-25  Setup übertragen: ein zweiter Aufruf während eines laufenden Vorgangs (Doppelklick, F5) wird ganz abgewiesen; bisher verband er mitten im Hochladen wieder mit der LichtMaschine. Zeilen mit '# v1.03'
#   1.02  2026-12-26  Issue 333: Diagnose nach 25 s über web_logging.start_hang_dump statt faulthandler.dump_traceback_later (stürzte ab, weil der C-Thread die Aufrufe ohne GIL las). Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.70, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Hochladen: Setup uebertragen (USB, ESP32 ueber WLAN), Setup simulieren, minimale ESP32-Firmware.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import logging
import os
import re
import threading  # v1.05

from nicegui import run, ui

import userdata
from _web import web_esp32_ota
from _web import web_logging  # v1.02
from headless import headless_esp32_ota
from headless import headless_ports as HP  # v1.05
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

from _web.web_shared_jobs import SHARED_JOBS  # v1.04: Vorgaenge aller Browserfenster (Zaehler "transfer" setzt diese Datei)


class Upload:
    """Hochladen der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.minimal_state = {"running": False}  # v3.40a
        self.transferring = False  # v1.03

    def minimal_done(self):  # v4.27
        """True, wenn der letzte Lauf im Log-Fenster der Upload der Minimalen Firmware war und der beendet ist (das Formular OTA haelt busy weiter)."""
        return self.minimal_state.get("done_id") == self.page.ctrl.weblog.run_id

    async def simulate_setup(self):  # v3.58
        """Knopf Setup simulieren: wie Setup uebertragen, aber nur an den Simulator (nicht an die LichtMaschine); die Einstellungen aendern sich dabei nicht"""  # v3.58  # v5.74
        from _web import web_sim_ui
        await web_sim_ui.simulate_setup(self.page.commands.run_command(self.page.generator.upload_to_ARDUINO_Button_click, "Setup simulieren"))  # v6.28  # v1.01

    async def transfer_setup(self):  # v4.14
        """Setup uebertragen und danach mit der LichtMaschine verbinden, auf die uebertragen wurde (Einstellung AutoConnect)"""  # v4.14  # v5.74
        import proggen.M08_ARDUINO as ota_arduino
        if self.transferring or self.page.state.get("busy") or SHARED_JOBS["transfer"]:  # v1.03: nichts anfassen, sonst wird weiter unten während des laufenden Vorgangs verbunden  # v1.04: auch ein Setup uebertragen in einem anderen Browserfenster
            ui.notify(tr("Es läuft noch ein Vorgang - bitte warten."), type="warning")  # v1.03
            return  # v1.03
        self.transferring = True  # v1.03: auch während der Dialoge und des Verbindens danach
        SHARED_JOBS["transfer"] += 1  # v1.04: fuer die anderen Browserfenster (auch waehrend der Dialoge)
        try:  # v1.03
            ota_arduino.Last_Upload.update(ok=False, host="")  # v4.14  # v1.03
            was_open = self.page.connection._open_connection()  # v6.30: Verbindung vor dem Vorgang merken  # v1.03
            await self._transfer_setup()  # v4.14  # v1.03
            upload_ok = bool(ota_arduino.Last_Upload.get("ok"))  # v6.30  # v1.03
            await self.page.connection.connect_after_upload()  # v4.14  # v1.03
            if not upload_ok and was_open:  # v6.30: Kompilieren oder Hochladen ist fehlgeschlagen: die LichtMaschine läuft mit der alten Firmware weiter, die Verbindung wieder aufbauen  # v1.03
                await self.page.connection.restore_connection(was_open)  # v6.30  # v1.03
        finally:  # v1.03
            SHARED_JOBS["transfer"] = max(0, SHARED_JOBS["transfer"] - 1)  # v1.04
            threading.Thread(target=HP.recheck, name="port-recheck", daemon=True).start()  # v1.05
            self.transferring = False  # v1.03

    async def _transfer_setup(self):  # v4.14 (vorher transfer_setup)
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M43_ESP32_OTA as M43  # v1.06
        import proggen.M28_Diverse as ota_options
        board = self.page.connection.wlan_board()  # v1.07
        usb = self.page.commands.run_command(self.page.generator.upload_to_ARDUINO_Button_click, "Setup übertragen")  # v1.01
        settings = headless_esp32_ota.load_settings()
        if not board or not settings["wifi"] or (os.name != "nt" and not ota_options.Is_PlatformIO()):
            await usb()
            return
        transport = await web_esp32_ota.choose_transport(settings)  # v1.07: Wahl des Blatts, gefragt wird nur einmal
        if transport is None:  # v1.07
            return  # v1.07
        settings = dict(settings, transport=transport)  # v1.07
        password = settings["password"]
        if settings["ota"] and not re.fullmatch(r"[!-~]{1,64}", password or ""):  # v4.03: Passwort fehlt auf diesem Rechner (Arbeitsmappe von einem anderen PC)
            answer = await web_esp32_ota.ask_password(allow_no_ota=(transport == "usb"))  # v4.03
            if answer is None:  # v4.03
                return  # v4.03
            if answer == "":  # v4.03: nur fuer diese Uebertragung ohne OTA
                settings = dict(settings, ota=False)  # v4.03
            else:  # v4.03
                password = answer  # v4.03
                try:  # v4.03
                    headless_esp32_ota.save_settings(dict(settings, password=answer))  # v4.03
                except (ValueError, OSError) as ex:  # v4.03
                    ui.notify(str(ex), type="negative")  # v4.03
                    return  # v4.03
        host = upload_password = ""  # v1.07
        if transport == "wlan":  # v1.07
            host = web_esp32_ota.target_address(settings)  # v1.07
            await run.io_bound(self.page.ctrl.disconnect)  # v1.07: der Geraetekanal nimmt nur eine Verbindung an
            upload_password = await web_esp32_ota.device_password(host, password)  # v1.07: vor dem Kompilieren melden, wenn das Geraet nicht antwortet; kein Wechsel auf USB
            if upload_password is None:  # v1.07
                return  # v1.07
        port = str(self.page.state["ws"].Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value)

        def transfer():
            M43.Compile_and_Upload_ESP32_Setup(  # v1.06
                self.page.ctrl, board, port, host=host, upload_password=upload_password,  # v3.94
                password=password, hostname=settings["hostname"], ota=settings["ota"],  # v3.94
                firewall_hint=web_esp32_ota.HINT_FIREWALL, network_settings=settings,  # v3.94  # v4.79
            )  # v3.94

        await self.page.commands.run_command(transfer, "ESP32-Setup übertragen")()  # v1.01

    async def minimal_firmware(self):  # v3.39
        """Reiter OTA: minimale Firmware (DCC + Heartbeat-LED, WLAN und OTA an) ueber USB auf den ESP32 laden"""
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M43_ESP32_OTA as M43  # v1.06
        board = self.page.connection.esp32_board()
        if not board:
            ui.notify(tr("Nur mit der Zentrale ESP32 möglich."), type="warning")
            return
        settings = headless_esp32_ota.load_settings()
        port = str(self.page.state["ws"].Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value)
        # nicht ueber run_command: Das Formular ARDUINO Einstellungen laeuft selbst als Befehl und haelt state["busy"] (sonst kam immer "Es laeuft noch ein Vorgang")  # v3.40a
        if self.minimal_state["running"]:
            ui.notify(tr("Es läuft noch ein Vorgang – bitte warten."), type="warning")
            return
        self.minimal_state["running"] = True
        SHARED_JOBS["flash"] = SHARED_JOBS.get("flash", 0) + 1  # v1.05
        ws = self.page.state["ws"]

        def work():
            # import faulthandler  # v4.28  # v1.02 (entfallen)
            # dump = None  # v4.28  # v1.02 (entfallen)
            # try:  # v4.28: Diagnose: steht der Vorgang nach 25 s noch, wird der Stand aller Threads in hang_dump.txt geschrieben
            #     dump = open(os.path.join(userdata.data_dir(), "hang_dump.txt"), "w", encoding="utf-8")  # v4.28  # v1.02 (entfallen)
            #     faulthandler.dump_traceback_later(25, repeat=False, file=dump)  # v4.28  # v1.02 (entfallen)
            # except Exception:  # noqa: BLE001  # v4.28  # v1.02 (entfallen)
            #     logger.debug("hang_dump.txt nicht angelegt", exc_info=True)  # v4.28  # v1.02 (entfallen)
            hang_dump = web_logging.start_hang_dump(os.path.join(userdata.data_dir(), "hang_dump.txt"))  # v1.02: Diagnose: steht der Vorgang nach 25 s noch, wird der Stand aller Threads geschrieben
            try:  # v4.28
                ws.Activate()  # v4.28
                M43.Upload_Minimal_Firmware(self.page.ctrl, board, port, settings, self.page.version.split()[0])  # v1.06
            finally:  # v4.28
                # try:  # v4.28  # v1.02 (entfallen)
                #     faulthandler.cancel_dump_traceback_later()  # v4.28  # v1.02 (entfallen)
                #     if dump is not None:  # v4.28  # v1.02 (entfallen)
                #         dump.close()  # v4.28  # v1.02 (entfallen)
                # except Exception:  # noqa: BLE001  # v4.28  # v1.02 (entfallen)
                #     pass  # v4.28  # v1.02 (entfallen)
                web_logging.stop_hang_dump(hang_dump)  # v1.02
        try:
            await run.io_bound(work)
        finally:
            SHARED_JOBS["flash"] -= 1  # v1.05
            threading.Thread(target=HP.recheck, name="port-recheck", daemon=True).start()  # v1.05
            self.minimal_state["running"] = False
            self.minimal_state["done_id"] = self.page.ctrl.weblog.run_id  # v4.27: Lauf im Log-Fenster ist zu Ende, auch wenn das Formular noch busy ist
