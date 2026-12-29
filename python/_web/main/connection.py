# Datei-Version: 1.09 (2026-12-29) - connection.py
# ----------------------------------------------------------------------------------------------
# Name:           connection.py
# Path:           _web/main/connection.py
# Version:        1.09
# Last Update:    2026-12-29
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.09  2026-12-27  Nach dem angebotenen Update des rechten Arduino wird gleich das Programm der LichtMaschine übertragen Den rechten Arduino prüft nur das bediente Browserfenster, mit dessen Blatt; 'ignoriert' wird nur nach dem Klick auf Ignorieren gespeichert.
#   1.08  2026-12-26  Nach der ersten Verbindung mit dem Nano die Firmware des rechten Arduino prüfen und das Aktualisieren anbieten (check_right_arduino); Version in der Verbindungsanzeige. Nach einem Wechsel des Protokolls neu prüfen, bei CAN nicht; 'Ignorieren' wird sofort gespeichert. Zeilen mit '# v1.04'
#   1.07  2026-12-28  Issue 290: CH340, CH341 und FTDI als möglicher ESP32; Nano-Bootloader vor der ESP32-Prüfung, modales Wartefenster (Zusammenführung mit main)
#   1.06  2026-12-28  Nach dem Hochladen per USB (Nano, ESP32, Pico): 0,3 s statt 2 s warten, mindestens drei Versuche im Abstand 0,5 s (statt zwei mit 2 s); schlagen sie sofort fehl (Anschluss fehlt noch, Pico startet neu), weitere Versuche bis USB_RETRY_SECONDS (Pull Request 462, Jueff). Zeilen mit '# v1.06'
#   1.05  2026-12-28  Issue 65, Schritt 6: Verbinden nach der Wahl des Blatts statt mit Rückfrage. Zeilen mit '# v1.05'
#   1.04  2026-12-27  PR 368 (Jueff): Automatisch verbinden nennt im Protokoll den Grund, wenn keine Verbindung zustande kommt. Zeilen mit '# v1.04'
#   1.03  2026-12-26  Issue 328: Anschlussliste aus headless_ports (is_present, list_ports). Zeilen mit '# v1.03'
#   1.02  2026-12-25  connect_after_upload und restore_connection verbinden nicht mehr, wenn nach 10 s noch ein Vorgang läuft (der Anschluss gehört ihm); gemeinsames Warten in _wait_until_idle. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.70, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Verbindung: mit der LichtMaschine verbinden und trennen, automatisch verbinden, Verbindung an das Blatt anpassen,
Verbindung nach dem Hochladen, Statuszeile und Knopf in der Kopfzeile.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import json
import logging
import os
import re
import time

from nicegui import run, ui

from _web import web_esp32_ota
from _web import web_active_window  # v1.09
from _web import web_startpage  # v1.05
from _web import web_tabs as _web_tabs
from _web.web_logic import (
    INCR_SAVE_DEFAULT, INCR_SAVE_PARAM, autoconnect_wait_idle, connect_device_label, parse_shortcut, translate_connect_status,
)
from headless import headless_esp32_ota
from headless import headless_ports as HP  # v1.03
from headless import headless_right_arduino as RA  # v1.08
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # v1.05: Ordner python

USB_RETRY_SECONDS = 4.0  # v1.06: so lange wird nach dem Hochladen per USB weiter versucht zu verbinden (Dauer der beiden früheren Pausen)
RIGHT_ARDUINO_IGNORED = "RightArduinoIgnored"  # v1.08: Einstellung: Befund, den der Anwender ignoriert hat
STATUS_TTL = 10.0                                             # Sekunden, die eine Meldung nach der letzten Aenderung stehen bleibt
STATUS_COLORS = {"green": "#2e7d32", "red": "#c62828", "orange": "#ef6c00", "blue": "#1565c0", "darkgreen": "#1b5e20"}


class Connection:
    """Verbindung der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.right_arduino_running = False  # v1.08
        self.right_arduino_asked = set()  # v1.08: in dieser Sitzung schon gefragt

    def refresh_status(self):
        """Alte Meldungen ausblenden: Waehrend ein Befehl laeuft bleibt die Meldung stehen, danach noch STATUS_TTL Sekunden."""
        self.check_right_arduino()  # v1.08
        now = time.monotonic()
        if self.page.state["busy"]:
            self.page.state["status_active"] = now
        try:  # v4.25: Log-Fenster: Schliessen erst nach dem Vorgang, Vorgang abbrechen nur waehrend er laeuft (Issue 28)
            other = bool(self.page.upload.minimal_state["running"])  # v4.25: Minimale Firmware per USB laeuft nicht ueber busy
            self.page.ctrl.weblog.set_running((self.page.state["busy"] or other) and not self.page.upload.minimal_done())  # v4.25  # v4.27
        except Exception:  # noqa: BLE001  # v4.25
            logger.debug("Log-Fenster: Zustand nicht gesetzt", exc_info=True)  # v4.25
        ref = max(getattr(self.page.ctrl, "statusmessage_time", 0.0), self.page.state.get("status_active", 0.0))
        text = self.page.ctrl.statusmessage_text if now - ref < STATUS_TTL else ""
        color = STATUS_COLORS.get(str(getattr(self.page.ctrl, "statusmessage_fg", "")).lower(), "#616161")
        if self.page.status_label.text != text:
            self.page.status_label.set_text(text)
        self.page.status_label.style(f"color: {color}")
        try:  # v5.42
            _conn_now = bool(self.page.ctrl.is_connection_open())  # v5.42
        except Exception:                                  # noqa: BLE001  # v5.42
            _conn_now = False  # v5.42
        try:  # v5.42
            _sheet_port = self._stored_ports()[0]  # v5.42
        except Exception:                                  # noqa: BLE001  # v5.42
            _sheet_port = ""  # v5.42
        conn = translate_connect_status(getattr(self.page.ctrl, "connectstatus_text", ""), connect_device_label(self.page.ctrl, _conn_now, _sheet_port))  # v2.91, v5.27, v5.42: Typ und Anschluss immer sichtbar
        _right = RA.current(self.page.ctrl) if _conn_now else None  # v1.08: Programm und Version des rechten Arduino, wenn bekannt
        if _right is not None and _right.version:  # v1.08
            conn += " (" + _right.text + ")"  # v1.08
        if self.page.conn_label.text != conn:
            self.page.conn_label.set_text(conn)
        self.page.conn_label.style("color: " + STATUS_COLORS.get(str(getattr(self.page.ctrl, "connectstatus_fg", "")).lower(), "#616161"))
        try:  # v2.01
            connected = bool(self.page.ctrl.is_connection_open())  # v2.01
        except Exception:                                  # noqa: BLE001  # v2.01
            connected = False  # v2.01
        _busy = bool(getattr(self.page.ctrl, "connecting", False))  # v5.56: Verbindungsaufbau laeuft: beide Knoepfe grau, gesperrt, Verbinden...
        if _busy != self.page.state.get("connecting_shown"):  # v5.56
            self.page.state["connecting_shown"] = _busy  # v5.56
            if _busy:  # v5.56
                self.page.connect_btn.set_text(tr("Verbinden..."))  # v5.56
                self.page.connect_btn.props("color=grey"); self.page.connect_btn.disable()  # v5.56
                self.page.connect_arrow.props("color=grey"); self.page.connect_arrow.disable()  # v5.56
            else:  # v5.56
                self.page.connect_btn.enable()  # v5.56
                self.page.connect_arrow.enable()  # v5.56
                self.page.state["connected_shown"] = None  # v5.56: Text und Farbe neu setzen
        if _busy:  # v5.56
            return  # v5.56
        if self.page.state.get("connected_shown") != connected:                   # Knopf Mit ARDUINO verbinden: rot ohne Verbindung, gruen mit Verbindung  # v2.01
            self.page.state["connected_shown"] = connected  # v2.01
            self.page.connect_btn.set_text(tr("Trennen") if connected else tr("Mit LichtMaschine verbinden"))  # v3.83, v5.42: mit Verbindung heisst der Knopf Trennen  # v5.74
            self.page.connect_btn.props("color=positive" if connected else "color=negative")  # v2.01
            self.page.connect_arrow.props("color=positive" if connected else "color=negative")  # v4.14
            if connected:  # v4.14: die Verbindung merken: beim naechsten Start wird sie wiederhergestellt
                try:  # v4.14
                    self.page.ctrl.setConfigData("LastConnected", "1")  # v4.14
                except Exception:                              # noqa: BLE001  # v4.14
                    logger.debug("LastConnected nicht gespeichert", exc_info=True)  # v4.14
        try:  # v4.17: Tastenkombination fuers inkrementelle Speichern an den Browser melden (beim Aufbau und nach einer Aenderung der Einstellung)
            keytext = str(self.page.ctrl.getConfigData(INCR_SAVE_PARAM) or "").strip() or INCR_SAVE_DEFAULT  # v4.17
            if self.page.state.get("incr_key_sent") != keytext:  # v4.17
                self.page.state["incr_key_sent"] = keytext  # v4.17
                spec = parse_shortcut(keytext)  # v4.17
                ui.run_javascript("window.mllIncrKey = " + json.dumps(spec) + ";")  # v4.17
                if spec is None:  # v4.17
                    ui.notify(tr("Die Tastenkombination „{taste}“ für das inkrementelle Speichern ist ungültig. Beispiel: Strg+Umschalt+S. Es gilt keine Tastenkombination, der Menüpunkt geht weiter.", taste=keytext), type="warning")  # v4.17
        except Exception:                                  # noqa: BLE001  # v4.17
            logger.debug("Tastenkombination nicht gemeldet", exc_info=True)  # v4.17

    def check_right_arduino(self):  # v1.08
        """Liegt nach dem Verbinden ein neues Ergebnis der Abfrage des rechten Arduino vor (web_serial), es bewerten. Aufruf alle 0,5 s: so gilt es für jeden Weg des Verbindens."""
        if self.page.state["busy"] or self.page.state.get("ws") is None or self.right_arduino_running or getattr(getattr(self.page, "upload", None), "transferring", False):
            return
        if not web_active_window.is_current(getattr(self.page, "client", None)):  # v1.09: Ergebnis und erneutes Prüfen gehören dem bedienten Fenster
            return
        if getattr(self.page.ctrl, "right_arduino_recheck", False) and not self.page.ctrl.direct_mode_active:  # nach einem Wechsel des Protokolls; im Direktmodus später
            self.page.ctrl.right_arduino_recheck = False
            self.right_arduino_running = True
            ui.timer(0, self._right_arduino_recheck, once=True)
            return
        take = getattr(self.page.ctrl, "take_right_arduino", None)
        found = take() if take is not None else None
        if found is not None:
            self.right_arduino_running = True
            ui.timer(0, lambda: self._right_arduino_task(found), once=True)

    def right_arduino_wanted(self) -> bool:  # v1.08
        """Braucht das Protokoll des aktiven Blatts einen rechten Arduino? Bei CAN nicht."""
        import proggen.M02_Public as M02
        try:
            return str(self.page.state["ws"].Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL).Value).strip() in RA.TYPES
        except Exception:                                  # noqa: BLE001
            logger.debug("Protokoll des Blatts nicht lesbar", exc_info=True)
            return False

    def _save_right_arduino_ignored(self, key):  # v1.08
        self.page.ctrl.setConfigData(RIGHT_ARDUINO_IGNORED, key)
        self.page.ctrl.SaveConfigData()

    async def _right_arduino_recheck(self):  # v1.08
        """Der Anwender hat das Protokoll geändert: neu abfragen und auch dann wieder fragen, wenn er denselben Befund früher ignoriert hat."""
        try:
            self.right_arduino_asked.clear()
            self._save_right_arduino_ignored("")
            port = getattr(self.page.ctrl, "right_arduino_reconnect", None)
            self.page.ctrl.right_arduino_reconnect = None
            if port and not self.page.ctrl.is_connection_open():
                await asyncio.sleep(2)                     # der Arduino startet nach dem Hochladen neu
                await self.restore_connection({"target": port})  # beim Verbinden wird abgefragt
            else:
                await run.io_bound(self.page.ctrl.query_right_arduino_again)
        except Exception:                                  # noqa: BLE001
            logger.warning("Rechter Arduino nach dem Wechsel des Protokolls nicht geprüft", exc_info=True)
        finally:
            self.right_arduino_running = False             # das Ergebnis wertet der nächste Takt von check_right_arduino aus

    async def _right_arduino_task(self, found):  # v1.08
        import proggen.M08_ARDUINO as M08
        try:
            activate = getattr(self.page.state.get("ws"), "Activate", None)
            if activate is not None:
                activate()  # v1.09: bewertet wird das aktive Blatt, ein anderes Fenster kann ein anderes aktiviert haben
            problem = await run.io_bound(M08.Right_Arduino_Problem, found)
            if problem is None:
                return
            key, text = problem
            if key == RA.LED_OLD or key in self.right_arduino_asked:  # nur Hinweis: zuerst die LichtMaschine, oder in dieser Sitzung schon gefragt (zum Beispiel gleich nach dem Hochladen)
                if key != RA.LED_OLD or key not in self.right_arduino_asked:
                    ui.notify(text, type="warning", timeout=10000)
                self.right_arduino_asked.add(key)
                return
            if str(self.page.ctrl.getConfigData(RIGHT_ARDUINO_IGNORED) or "") == key:
                logger.info("Rechter Arduino: %s, vom Anwender ignoriert", key)
                return
            self.right_arduino_asked.add(key)
            logger.info("Rechter Arduino: %s, Aktualisieren wird angeboten", key)
            before, answer = self._open_connection(), []
            await self.page.commands.run_command(lambda: answer.append(M08.Offer_Right_Arduino_Update(text)), "Rechten Arduino aktualisieren")()
            if answer == ["ignored"]:
                self._save_right_arduino_ignored(key)
                return
            if answer == ["not_needed"]:  # v1.09: nicht gefragt, also nichts merken
                self.right_arduino_asked.discard(key)
                return
            if answer in (["ok"], ["uploaded"]):
                self.page.ctrl.forget_right_arduino()  # beim Verbinden gleich noch einmal prüfen
            if answer == ["ok"]:  # das Programm der LichtMaschine passt zum neuen Stand des rechten Arduino übertragen: wie der Knopf Setup übertragen, der danach verbindet
                await self.page.upload.transfer_setup()
            if before is not None and not self.page.ctrl.is_connection_open():
                await asyncio.sleep(2)  # der Arduino startet nach dem Hochladen neu
                await self.restore_connection(before)
        except Exception:                                  # noqa: BLE001
            logger.warning("Prüfung des rechten Arduino fehlgeschlagen", exc_info=True)
        finally:
            self.right_arduino_running = False

    async def _connect_command(self):
        await self.page.commands.run_command(lambda: self.page.ctrl.connect(), "Verbinden")()  # v1.01

    async def _connect_usb_command(self):  # v3.42: Antwort USB im Dialog WLAN oder USB: nicht erneut WLAN versuchen
        await self.page.commands.run_command(lambda: self.page.ctrl.connect(wlan=False), "Verbinden")()  # v1.01

    def wifi_target(self):  # v3.42
        """(Adresse, Passwort) der eingetragenen ESP32-WLAN-Verbindung des aktiven Blatts, sonst None -> USB"""
        if not self.wlan_board():  # v1.05
            return None
        wanted = headless_esp32_ota.load_settings()
        if headless_esp32_ota.transport_of(wanted) == "usb":  # v1.05: im Blatt ist USB gewaehlt; ohne Wahl wie bisher zuerst WLAN
            return None  # v1.05
        host = web_esp32_ota.target_address(wanted)
        return (host, wanted["password"]) if wanted["wifi"] and wanted["ota"] and host and wanted["password"] else None

    def after_connect(self):  # v2.01
        """Nach dem Verbinden (Knopf oder Menue): ein offener Reiter mit Direktmodus (Servo Einstellungen, DM Servo Einstellungen, Sound Test) startet ihn neu"""  # v2.01
        try:  # v2.01
            connected = bool(self.page.ctrl.is_connection_open())  # v2.01
        except Exception:                                  # noqa: BLE001  # v2.01
            connected = False  # v2.01
        if not connected:  # v2.01
            return  # v2.01
        try:  # v6.30: Das Gerät am Anschluss ist ein anderer Typ als im Blatt eingestellt: sichtbarer Hinweis (gesendet wird nach dem verbundenen Gerät, serial_transport.current_policy)
            import serial_transport as _ST  # v6.30
            conn_t, sheet_t = self._connected_type(), self._sheet_board_type()  # v6.30
            if _ST.type_mismatch(self._startmessage_type(), sheet_t):  # v6.32: Gerät ohne Typangabe (Startmeldung Ver 2 oder keine) gilt als unbekannt, keine Warnung
                logger.info("Verbunden ist %s, das Blatt ist für %s eingestellt", conn_t, sheet_t)  # v6.30
                ui.notify(tr("Verbunden ist ein {verbunden}, das Blatt ist aber für {blatt} eingestellt. Gesendet wird nach dem verbundenen Gerät. Bitte die LichtMaschine in den Hardware Optionen anpassen.", verbunden=conn_t, blatt=sheet_t), type="warning", timeout=15000)  # v6.30
        except Exception:                                  # noqa: BLE001  # v6.30
            logger.debug("Typ des verbundenen Geräts nicht verglichen", exc_info=True)  # v6.30
        page = self.page.state.get(self.page.tabs.value)  # v2.01
        if page is not None and hasattr(page, "on_connected"):  # v2.01
            try:  # v2.01
                page.on_connected()  # v2.01
            except Exception:                              # noqa: BLE001  # v2.01
                logger.warning("Reiter %s nach dem Verbinden nicht aktualisiert", self.page.tabs.value, exc_info=True)  # v2.01

    def usb_port_missing(self) -> bool:  # v4.04
        port = str(self.page.ctrl.getConfigData("serportname") or "").strip()
        return port == "" or port.upper() in ("NO DEVICE", "COM?")

    async def auto_connect_after_detect(self, client=None):  # v4.04  # v4.26: client = Seite des Befehls
        """Nach 'Board und USB Port erkennen' (LichtMaschine): gleich per USB verbinden. Wird gestartet, wenn das Optionsfenster geschlossen ist."""  # v5.74
        for _ in range(200):                           # der Befehl Optionen laeuft noch kurz weiter (busy): bis 20 s warten
            if not self.page.state["busy"]:
                break
            await asyncio.sleep(0.1)
        if self.page.state["busy"] or self.page.ctrl.is_connection_open() or self.usb_port_missing():
            return
        logger.info("Automatisch verbinden nach Board und USB Port erkennen")
        if client is None:  # v4.26
            logger.warning("Automatisch verbinden: kein Browserbezug")  # v4.26
            return  # v4.26
        from _web import web_dialogs as WD  # v1.07
        bridge = WD.set_bridge(asyncio.get_running_loop(), client)  # v1.07: das Wartefenster der Chip-Prüfung braucht den Browserbezug
        with client:  # v4.26: im Bezug der Seite (context.client, ui.notify)
            try:  # v1.07
                await run.io_bound(WD.in_own_context(lambda: self._silent_connect(None, False, chip_check=True)))  # v6.38: ohne Dialoge, nur USB (wie _connect_usb_command); bleibt die Info aus, prüft esptool einmalig den Chip (nur in diesem Ablauf nach der Geräteauswahl)  # v1.07
            finally:  # v1.07
                WD.clear_bridge(bridge)  # v1.07
            self.after_connect()  # v4.26

    async def connect_arduino(self):  # v2.01
        import proggen.M20_PageEvents_a_Functions as M20
        self.page.state["auto_connect_failed"] = False  # v5.38: der Anwender verbindet selbst: spaetere Reiterwechsel duerfen wieder einmal versuchen
        settings = headless_esp32_ota.load_settings()
        if self.usb_port_missing() and not self.wifi_target():  # v4.04: noch kein Anschluss: gleich das Fenster Board und USB Port erkennen oeffnen (Reiter Lichtmaschine)
            ui.notify(tr("Es ist noch kein USB-Anschluss eingestellt. Bitte „Board und USB Port erkennen“ drücken. Danach wird automatisch verbunden."), type="info")  # v4.04
            await self.page.commands.run_command(lambda: M20.Option_Dialog(), "Optionen")()  # v4.04  # v1.01
            return  # v4.04
        if self.wlan_board() and settings["wifi"] and settings["ota"]:  # v1.05
            transport = await web_esp32_ota.choose_transport(settings)  # v1.05: Wahl des Blatts, gefragt wird nur einmal
            if transport is None:
                return
            if transport == "wlan":  # v1.05
                host, password = web_esp32_ota.target_address(settings), settings["password"]  # v1.05
                if not password:  # v1.05: die Arbeitsmappe kommt von einem anderen PC
                    password = await web_esp32_ota.ask_password(allow_no_ota=False)  # v1.05
                    if not password:  # v1.05
                        return  # v1.05
                    headless_esp32_ota.save_settings(dict(headless_esp32_ota.load_settings(), password=password, transport="wlan"))  # v1.05
                if not self.wlan_connected_to(host):  # v1.05: der Geraetekanal nimmt nur eine Verbindung an
                    password = await web_esp32_ota.device_password(host, password)  # v1.05
                    if password is None:  # v1.05
                        return  # v1.05
                await self.page.commands.run_command(lambda: self.page.ctrl.connect_esp32(host, password), "ESP32 über WLAN verbinden")()  # v1.01
                if not self.page.ctrl.is_connection_open():
                    ui.notify(tr("Keine ESP32-WLAN-Verbindung. IP-Adresse, Firmware und OTA-Passwort prüfen."), type="negative")
                self.after_connect()
                return
            await self._connect_usb_command()  # v1.05
        else:  # v1.05
            await self._connect_command()  # v1.05
        self.after_connect()  # v2.01

    def wlan_connected_to(self, host):  # v1.05
        """Besteht schon eine WLAN-Verbindung zu dieser Adresse?"""
        current = self._open_connection()
        return bool(current and current["wlan"] and current["target"] == host)

    async def connect_from_header(self):  # v2.01
        """Knopf Mit LichtMaschine verbinden: ohne Verbindung verbinden; mit Verbindung trennen (v5.42)"""  # v2.01  # v5.74
        try:  # v2.01
            if self.page.ctrl.is_connection_open():  # v2.01
                await self.disconnect_arduino()  # v5.42: der Knopf heisst dann Trennen
                return  # v2.01
        except Exception:                                  # noqa: BLE001  # v2.01
            pass  # v2.01
        await self.connect_arduino()  # v2.01

    async def disconnect_arduino(self):  # v4.14
        """Verbindung trennen und merken, dass beim naechsten Start nicht automatisch verbunden werden soll"""  # v4.14
        await self.page.commands.run_command(lambda: self.page.ctrl.disconnect(), "Trennen")()  # v4.14  # v1.01
        try:  # v4.14
            self.page.ctrl.setConfigData("LastConnected", "0")  # v4.14
        except Exception:                                  # noqa: BLE001  # v4.14
            logger.debug("LastConnected nicht gespeichert", exc_info=True)  # v4.14

    async def reconnect_arduino(self):  # v4.14
        if self.page.ctrl.is_connection_open():  # v4.14
            await self.page.commands.run_command(lambda: self.page.ctrl.disconnect(), "Trennen")()  # v4.14  # v1.01
        await self.connect_arduino()  # v4.14

    async def change_board(self):  # v4.14
        """Board wechseln: Fenster Optionen mit Board und USB Port erkennen (Reiter LichtMaschine)"""  # v4.14  # v5.74
        import proggen.M20_PageEvents_a_Functions as M20
        await self.page.commands.run_command(lambda: M20.Option_Dialog(), "Optionen")()  # v4.14  # v1.01

    def _port_present(self, port) -> bool:  # v4.14
        """Gibt es den Anschluss (zum Beispiel COM3, /dev/ttyUSB0) im Rechner?"""  # v4.14
        port = str(port or "").strip()  # v4.14
        if port.isdigit():  # v4.14
            port = "COM" + port  # v4.14
        if not port or port.upper() in ("NO DEVICE", "COM?") or port.upper().startswith("IP:"):  # v4.14
            return False  # v4.14
        # try:  # v4.14  # v1.03 (entfallen)
            # from serial.tools import list_ports as _lp  # v4.14  # v1.03 (entfallen)
            # return any(str(cp.device).upper() == port.upper() for cp in _lp.comports(include_links=False))  # v4.14  # v1.03 (entfallen)
        # except Exception:                                  # noqa: BLE001  # v4.14  # v1.03 (entfallen)
            # return False  # v4.14  # v1.03 (entfallen)
        return HP.is_present(port)  # v1.03

    def _silent_connect(self, port=None, wlan=None, dtr=None, esp32=None, verify=None, chip_check=False):  # v4.14, v5.42  # v6.38: chip_check
        """Im Hintergrund-Thread: ohne Dialoge verbinden (ctrl.connect_silent: unter der Verbindungs-Sperre; eine schon offene Verbindung bleibt, es entsteht nie eine zweite).
        esp32=(Adresse, Passwort): per WLAN, sonst USB (port) bzw. wie ctrl.connect. verify: Funktion ohne Argument, False = wieder trennen."""  # v4.14, v5.42
        try:  # v4.14
            extra = {"chip_check": True} if chip_check else {}  # v6.38: chip_check nur im Ablauf nach der Geräteauswahl übergeben, die übrigen Aufrufe bleiben wie bisher
            return bool(self.page.ctrl.connect_silent(port=port, wlan=wlan, dtr=dtr, esp32=esp32, verify=verify, **extra))  # v6.38
        except Exception:                                  # noqa: BLE001  # v4.14
            logger.info("Stilles Verbinden fehlgeschlagen", exc_info=True)  # v4.14
            return False  # v4.14

    def _sheet_board_type(self):  # v4.90 (Issue 59): Typ der Lichtmaschine laut Blatt (Build Optionen): "ESP32", "Pico", "Nano" oder "" (nicht eingetragen)
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        try:  # v4.90
            opts = str(self.page.state["ws"].Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value or "").lower()  # v4.90
        except Exception:                                  # noqa: BLE001  # v4.90
            return ""  # v4.90
        if not opts.strip():  # v4.90
            return ""  # v4.90
        return "ESP32" if "esp32" in opts else ("Pico" if "rp2040" in opts else "Nano")  # v4.90

    def _search_lichtmaschine(self, own_port, other_port, want_type="", found_list=None, errors=None):  # v4.14  # v4.90: want_type = Typ laut Blatt  # v5.93: found_list = Liste, in die alle gefundenen Geraete (Anschluss, Typ) kommen  # v1.04: errors = Liste, in die ein Lesefehler der Anschlussliste kommt

        """Genau eine angeschlossene LichtMaschine (Nano, ESP32 oder Pico) suchen: (Anschluss, Typ) oder None. Der Anschluss der anderen Seite (LNet/DCC) wird ausgelassen."""  # v4.14  # v5.74
        import proggen.M07_COM_Port as _M07  # v4.14
        cands = []  # v4.14
        try:  # v4.14
            # from serial.tools import list_ports as _lp  # v4.14  # v1.03 (entfallen)
            # for cp in _lp.comports(include_links=False):  # v4.14  # v1.03 (entfallen)
                # if os.name != "nt" and re.match(r"^/dev/ttyS\d+$", str(cp.device)) and str(cp.hwid).strip().lower() in ("n/a", ""):  # v4.14  # v1.03 (entfallen)
                    # continue  # v4.14  # v1.03 (entfallen)
            for cp in HP.list_ports():  # v1.03
                t = _M07.Classify_Port(cp)  # v4.14
                if want_type and own_port and str(cp.device).upper() == own_port.upper():  # v1.07: nur der eigene Anschluss, sonst nicht raten
                    t = _M07.Port_Type_For(cp, want_type)  # v1.07
                if t:  # v4.14
                    cands.append((str(cp.device), t))  # v4.14
        except Exception:                                  # noqa: BLE001  # v4.14
            logger.debug("Anschlussliste nicht lesbar", exc_info=True)  # v4.14
            if errors is not None:  # v1.04
                errors.append("Anschlussliste nicht lesbar")  # v1.04
            return None  # v4.14
        if other_port:  # v4.14
            cands = [c for c in cands if c[0].upper() != other_port.upper()]  # v4.14
        if want_type:  # v4.90 (Issue 59): nur eine Lichtmaschine vom Typ des aktiven Blatts (nicht den Nano COM16 verbinden, wenn das Blatt einen ESP32 meint)
            cands = [c for c in cands if c[1] == want_type]  # v4.90
        own = [c for c in cands if own_port and c[0].upper() == own_port.upper()]  # v4.14
        if own:  # v4.14
            return own[0]  # v4.14
        if found_list is not None:  # v5.93
            found_list.extend(cands)  # v5.93
        return cands[0] if len(cands) == 1 else None  # v4.14: bei mehreren Geraeten nicht raten

    def _stored_ports(self):  # v4.14
        """(Anschluss der LichtMaschine, Anschluss LNet/DCC) aus der Konfiguration bzw. dem Blatt, sonst ''"""  # v4.14  # v5.74
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        def one(col):  # v4.14
            try:  # v4.14
                raw = str(self.page.state["ws"].Cells(M02.SH_VARS_ROW, col)).strip().lstrip("*").strip()  # v4.14
            except Exception:                              # noqa: BLE001  # v4.14
                return ""  # v4.14
            if raw.isdigit():  # v4.14
                return ("COM" + raw) if os.name == "nt" else ""  # v4.14
            return raw if raw.upper() not in ("COM?", "NO DEVICE") and not raw.upper().startswith("IP:") else ""  # v4.14
        own = str(self.page.ctrl.getConfigData("serportname") or "").strip()  # v4.14
        if own.isdigit():  # v4.14
            own = "COM" + own  # v4.14
        if own.upper() in ("NO DEVICE", "COM?") or own.upper().startswith("IP:"):  # v4.14
            own = ""  # v4.14
        if self._port_hint_flag():  # v5.42: negative Zahl im Blatt = Hinweis: zuerst dieser Anschluss (COM<n>)
            import proggen.M07_COM_Port as _M07h  # v6.30
            return _M07h.Port_Hint_From_Value(self.page.state["ws"].Cells(M02.SH_VARS_ROW, M25.COMPort_COL)), one(M25.COMPrtR_COL)  # v6.30: Hinweis *COM3, */dev/ttyUSB0 oder -3 (Excel) auf allen Plattformen
        return one(M25.COMPort_COL) or own, one(M25.COMPrtR_COL)  # v4.90 (Issue 59): der Anschluss des aktiven Blatts hat Vorrang vor der globalen Einstellung

    def _port_hint_flag(self) -> bool:  # v5.42: Blatt hat im Anschluss der Lichtmaschine eine negative Zahl (Hinweis fuer den Auto-Reconnect)
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        try:  # v5.42
            import proggen.M07_COM_Port as _M07h  # v6.30
            return bool(_M07h.Port_Hint_From_Value(self.page.state["ws"].Cells(M02.SH_VARS_ROW, M25.COMPort_COL)))  # v6.30: *COM3, */dev/ttyUSB0 oder -3 (Excel)
        except Exception:                                  # noqa: BLE001  # v5.42
            return False  # v5.42

    def _store_hint_port(self, port=""):  # v5.50: Der Anschluss im Blatt war eine negative Zahl (Hinweis) und die Verbindung ist zustande gekommen: den gefundenen Anschluss (COM3) ins Blatt eintragen
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        try:  # v5.50
            if not self._port_hint_flag() or self.page.state["ws"] is None or getattr(self.page.ctrl, "ARDUINO_IP", False):  # v5.50
                return  # v5.50
            found = str(getattr(self.page.ctrl, "ARDUINO_current_portname", "") or port or "").strip()  # v5.50
            if not found or found.upper().startswith("IP:") or found.upper() in ("NO DEVICE", "COM?"):  # v5.50
                return  # v5.50
            self.page.state["ws"].CellDict[M02.SH_VARS_ROW, M25.COMPort_COL] = found  # v5.50
            logger.info("Anschluss-Hinweis: Geraet gefunden, Anschluss %s ins Blatt eingetragen", found)  # v5.50
        except Exception:                                  # noqa: BLE001  # v5.50
            logger.debug("Anschluss nicht ins Blatt eingetragen", exc_info=True)  # v5.50

    def _connected_type(self) -> str:  # v5.42: Typ der offenen Verbindung aus der Startmeldung ('LEDs_AutoProg Ver 3: PICO ...'): "ESP32", "Pico" oder "Nano"
        msg = str(getattr(self.page.ctrl, "ARDUINO_startmessage", "") or "")  # v5.42: ARDUINO_boardtype ist immer leer
        m = re.search(r"Ver \d+: (\S+)", msg)  # v5.42
        tok = m.group(1).upper() if m else ""  # v5.42
        return "ESP32S3" if tok == "ESP32S3" else ("ESP32" if tok == "ESP32" else ("Pico" if tok == "PICO" else "Nano"))  # v5.42  # v6.38: ESP32S3 eigener Typ

    def _open_portname(self, fallback="") -> str:  # v6.45: Anschluss (COM25, /dev/ttyUSB0) bzw. Adresse der offenen Verbindung für Meldungen; nicht die Einstellung serportname (stand nach einem Gerätewechsel noch auf dem früheren Anschluss)
        return str(getattr(self.page.ctrl, "ARDUINO_current_portname", "") or fallback or "")  # v6.45

    def _startmessage_type(self) -> str:  # v6.32: Typ laut Startmeldung ('PICO', 'ESP32', 'AM328') oder '' wenn die Meldung keinen Typ nennt (Ver 2 "no configuration", keine Meldung)
        import serial_transport as _ST  # v6.32
        return _ST.connected_type_from_startmessage(getattr(self.page.ctrl, "ARDUINO_startmessage", ""))  # v6.32

    def _connected_type_ok(self) -> bool:  # v5.42: passt der verbundene Typ zum Blatt?
        want = self._sheet_board_type()  # v5.42
        import serial_transport as _ST  # v6.32
        return not _ST.type_mismatch(self._startmessage_type(), want)  # v6.32: unbekannter Typ (kein Ver 3) = passt, wie in _connected_type_known

    async def startup_autoconnect(self):  # v4.14
        """Beim Start (parallel zum Laden der Tabellen, im eigenen Thread): 1. die Verbindung wiederherstellen, die beim letzten Beenden aktiv war;
        2. sonst eine angeschlossene LichtMaschine (Nano, ESP32, Pico) suchen und, wenn es genau eine gibt, verbinden. Ohne Dialoge; abschaltbar in den Programm Einstellungen."""  # v4.14
        if not _web_tabs.is_auto_connect(self.page.ctrl) or self.page.ctrl.is_connection_open():  # v4.14
            return  # v4.14
        if not await autoconnect_wait_idle(self.page.state):  # v6.32: kurz warten, bis der Start (Laden der Datei) fertig ist (hoechstens 5 s); laeuft dann noch ein Vorgang (Kompilieren, Hochladen), nicht verbinden: der offene Anschluss blockiert den Upload
            logger.info("Automatisch verbinden: uebersprungen, es laeuft ein Vorgang (zum Beispiel Kompilieren oder Hochladen)")  # v6.32
            return  # v6.32
        last = str(self.page.ctrl.getConfigData("LastConnected") or "").strip() == "1"  # v4.14
        own_port, other_port = self._stored_ports()  # v4.14
        target = None  # v4.14
        try:  # v4.14
            target = self.wifi_target()  # v4.14
        except Exception:                                  # noqa: BLE001  # v4.14
            logger.debug("WLAN-Ziel nicht ermittelbar", exc_info=True)  # v4.14
        logger.info("Automatisch verbinden: letzte Verbindung aktiv=%s, Anschluss '%s', LNet/DCC '%s', WLAN-Ziel %s", last, own_port, other_port, target[0] if target else "-")  # v4.14
        ok, what = False, ""  # v4.14
        hint = self._port_hint_flag()  # v5.42
        if self.page.state["busy"]:  # v6.32: der Anwender hat inzwischen einen Vorgang gestartet (zum Beispiel Hochladen): nicht verbinden
            logger.info("Automatisch verbinden: uebersprungen, es laeuft ein Vorgang (zum Beispiel Kompilieren oder Hochladen)")  # v6.32
            return  # v6.32
        present = bool(target) or self._port_present(own_port)  # v1.04: ist der gespeicherte Anschluss da?
        tried = False  # v1.04: wurde ueber den gespeicherten Anschluss verbunden versucht?
        searched = False  # v1.04: wurde nach einer Lichtmaschine gesucht?
        found = None  # v1.04: Ergebnis der Suche (Anschluss, Typ)
        found_list = []  # v1.04: alle Geraete, die nach dem Filter uebrig bleiben
        search_errors = []  # v1.04: Lesefehler der Anschlussliste
        # if (last or hint) and (target or self._port_present(own_port)):  # v4.14, v5.42  # v1.04 (entfallen)
        if (last or hint) and present:  # v4.14, v5.42: der Hinweis zaehlt wie die letzte Verbindung
            tried = True  # v1.04
            what = target[0] if target else own_port  # v4.14
            ok = await run.io_bound(self._silent_connect, None if target else own_port, True if target else False, None, None, self._connected_type_ok if hint else None)  # v4.14: mit WLAN-Ziel zuerst WLAN (dann USB), sonst USB am eingestellten Anschluss; v5.42: am Hinweis-Anschluss ein anderes Geraet = wieder trennen (unter der Sperre)
        if not ok and not self.page.ctrl.is_connection_open() and not hint and not self.page.state["busy"]:  # v4.14, v5.42: mit Hinweis keine Suche (der Anwender sucht wie bisher); v6.32: nicht waehrend eines Vorgangs
            searched = True  # v1.04
            found = await run.io_bound(self._search_lichtmaschine, own_port, other_port, self._sheet_board_type(), found_list, search_errors)  # v4.90: Typ des Blatts beachten; v5.93: found_list fuers Protokoll
            if found:  # v4.14
                dev, typ = found  # v4.14
                logger.info("Automatisch verbinden: gefunden %s (%s)", dev, typ)  # v4.14
                what = dev  # v4.14
                ok = await run.io_bound(self._silent_connect, dev, False, True if typ == "Pico" else None)  # v4.14
                if ok:  # v4.14
                    try:  # v4.14
                        self.page.ctrl.setConfigData("serportname", dev)  # v4.14
                    except Exception:                      # noqa: BLE001  # v4.14
                        logger.debug("Anschluss nicht gespeichert", exc_info=True)  # v4.14
        if ok:  # v4.14
            if hint:  # v5.50
                self._store_hint_port(what)  # v5.50
            ui.notify(tr("Mit der LichtMaschine verbunden ({port}).", port=what), type="positive")  # v4.14  # v5.74
            self.after_connect()  # v4.14
        else:  # v4.14
            why = []  # v1.04: Grund, warum nicht verbunden wurde
            if (last or hint) and not present:  # v1.04
                why.append("gespeicherter Anschluss '%s' ist nicht im Rechner vorhanden" % own_port)  # v1.04
            if hint:  # v1.04
                why.append("Anschluss-Hinweis im Blatt, keine Suche")  # v1.04
            if tried and not ok:  # v1.04
                why.append("Verbindung zu '%s' fehlgeschlagen" % what)  # v1.04
            if searched:  # v1.04
                if found and not ok:  # v1.04
                    why.append("gefundenes Geraet %s (%s): Verbindung fehlgeschlagen" % (found[0], found[1]))  # v1.04
                elif not found and search_errors:  # v1.04
                    why.append("Suche nicht moeglich: Anschlussliste nicht lesbar (Details im Log bei DEBUG)")  # v1.04
                elif not found and not found_list:  # v1.04
                    why.append("keine Lichtmaschine (Nano, ESP32, Pico) gefunden")  # v1.04
                elif not found and len(found_list) > 1:  # v1.04
                    why.append("%d Geraete gefunden (%s), nur ein einzelnes Geraet wird automatisch verbunden" % (len(found_list), ", ".join("%s %s" % (d, t) for d, t in found_list)))  # v1.04
            # logger.info("Automatisch verbinden: keine Verbindung hergestellt")  # v4.14  # v1.04 (entfallen)
            logger.info("Automatisch verbinden: keine Verbindung hergestellt (%s)", "; ".join(why) if why else "Grund unbekannt")  # v4.14, v1.04: Grund

    async def connection_after_restore(self):  # v5.42
        """Nach 'Zwischengespeicherter Stand' wiederherstellen: Typ (Nano, ESP32, Pico) oder Anschluss im Blatt koennen andere sein als die offene Verbindung.
        Dann die Verbindung trennen und die LichtMaschine des Blatts suchen und verbinden (Autoconnect). Ohne offene Verbindung geschieht nichts."""
        try:  # v5.42
            if not self.page.ctrl.is_connection_open() or self.page.state["ws"] is None:  # v5.42
                return  # v5.42
            sheet_type = self._sheet_board_type()  # v5.42: "ESP32", "Pico", "Nano" oder "" (nicht eingetragen)
            conn_type = self._connected_type()  # v5.42
            type_changed = bool(sheet_type) and sheet_type != conn_type  # v5.42
            sheet_port, other_port = self._stored_ports()  # v5.42
            current = str(getattr(self.page.ctrl, "ARDUINO_current_portname", "") or "").strip()  # v5.42
            via_ip = bool(getattr(self.page.ctrl, "ARDUINO_IP", False))  # v5.42
            port_changed = (not via_ip) and bool(sheet_port) and current.upper() != sheet_port.upper()  # v5.42
            logger.info("Wiederhergestellt: Blatt-Typ '%s' (offen '%s'), Anschluss '%s' (offen '%s')", sheet_type or "-", conn_type, sheet_port or "-", current or "-")  # v5.42
            if not (type_changed or port_changed):  # v5.42
                return  # v5.42
            hint_now = self._port_hint_flag()  # v5.42

            def _reconnect_for_sheet():  # v5.42: im Hintergrund-Thread; Trennen und Neu verbinden unter derselben Sperre (kein anderer Verbindungsaufbau dazwischen)
                with self.page.ctrl._conn_lock:  # v5.42
                    self.page.ctrl.disconnect()  # v5.42
                    if sheet_port and not type_changed and self._port_present(sheet_port):  # v5.42: gleicher Typ, Anschluss im Rechner da
                        if self._silent_connect(sheet_port, False, True if conn_type == "Pico" else None):  # v5.42
                            return sheet_port  # v5.42
                    if not hint_now:  # v5.42: sonst die Lichtmaschine des Blatt-Typs suchen (nicht bei Hinweis)
                        found = self._search_lichtmaschine(sheet_port, other_port, sheet_type)  # v5.42
                        if found:  # v5.42
                            dev, typ = found  # v5.42
                            if self._silent_connect(dev, False, True if typ == "Pico" else None):  # v5.42
                                return dev  # v5.42
                return ""  # v5.42
            what = await run.io_bound(_reconnect_for_sheet)  # v5.42
            ok = bool(what)  # v5.42
            if ok:  # v5.42
                if hint_now:  # v5.50
                    self._store_hint_port(what)  # v5.50
                try:  # v5.42
                    self.page.ctrl.setConfigData("serportname", what)  # v5.42
                except Exception:                      # noqa: BLE001  # v5.42
                    logger.debug("Anschluss nicht gespeichert", exc_info=True)  # v5.42
                ui.notify(tr("Mit der LichtMaschine verbunden ({port}).", port=what), type="positive")  # v5.42  # v5.74
                self.after_connect()  # v5.42
            else:  # v5.42
                logger.info("Wiederhergestellt: keine passende LichtMaschine gefunden")  # v5.42  # v5.74
                ui.notify(tr("Die Verbindung wurde getrennt, weil Typ oder Anschluss im wiederhergestellten Stand anders sind. Bitte „Mit LichtMaschine verbinden“ drücken."), type="warning")  # v5.42  # v5.74
        except Exception:                                  # noqa: BLE001  # v5.42
            logger.debug("Verbindung nach dem Wiederherstellen nicht angepasst", exc_info=True)  # v5.42

    async def sync_connection_to_sheet(self, ws, force=False, restart=True):  # v4.90 (Issue 59)  # v5.61: force = auch beim selben Anschluss neu verbinden (Direktmodus des Monitors -> EFFECT Mode)  # v4.92: auch WLAN (ESP32) und der Wechsel zwischen WLAN und USB
        """Blattwechsel: Gehoert zum neuen Blatt eine andere Verbindung (USB-Anschluss oder ESP32 per WLAN) als die offene, die Verbindung schliessen und die des Blatts aufbauen.
        Ohne Verbindung im Blatt (kein Anschluss, kein WLAN-Ziel) oder ohne offene Verbindung geschieht nichts."""  # v4.90
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        try:  # v4.90
            if not self.page.ctrl.is_connection_open() or self.page.state["ws"] is not ws:  # v4.91
                return  # v4.90
            sheet_port, _ = self._stored_ports()  # v4.90: Anschluss des aktiven Blatts (sonst globale Einstellung)
            raw = str(ws.Cells(M02.SH_VARS_ROW, M25.COMPort_COL)).strip().lstrip("*").strip()  # v4.90
            has_usb = not (raw == "" or raw.upper() in ("COM?", "NO DEVICE") or not sheet_port)  # v4.92
            target = None  # v4.92
            try:  # v4.92
                target = self.wifi_target()  # v4.92: ESP32 mit WLAN und OTA im aktiven Blatt
            except Exception:                              # noqa: BLE001  # v4.92
                logger.debug("WLAN-Ziel nicht ermittelbar", exc_info=True)  # v4.92
            current = str(getattr(self.page.ctrl, "ARDUINO_current_portname", "") or "").strip()  # v4.90
            via_ip = bool(getattr(self.page.ctrl, "ARDUINO_IP", False))  # v4.92
            if force and target is None and not has_usb and current and not via_ip:  # v5.61: Blatt ohne Anschluss: im EFFECT Mode am bisherigen Anschluss neu verbinden
                sheet_port, has_usb = current, True  # v5.61
            if target is None and not has_usb:  # v4.92: das Blatt hat keine eigene Verbindung: Verbindung bleibt
                want, have = self._sheet_board_type(), self._connected_type()  # v5.61: ausser sie gehoert zu einer anderen Lichtmaschine (Typ laut Blatt, Typ aus der Startmeldung)
                if want and self._connected_type_known() and have != want and not force and not self.page.state["busy"]:  # v5.61
                    logger.info("Blattwechsel %s: Blatt ohne eigene Verbindung, Blatt-Typ '%s', verbunden '%s': Verbindung getrennt", ws.Name, want, have)  # v5.61
                    await run.io_bound(self._disconnect_locked)  # v5.61
                    ui.notify(tr("Die Verbindung wurde getrennt, weil das Blatt für eine andere LichtMaschine ({want}) gilt als die verbundene ({have}).", want=want, have=have), type="warning")  # v5.61  # v5.74
                return  # v4.92
            logger.info("Blattwechsel %s: USB-Anschluss '%s', WLAN-Ziel %s, offene Verbindung '%s' (WLAN: %s)", ws.Name, sheet_port if has_usb else "-", target[0] if target else "-", current, via_ip)  # v4.91  # v4.92
            if target is not None:  # v4.92
                if via_ip and current == target[0] and not force:  # v4.92: schon mit diesem ESP32 verbunden
                    return  # v4.92
            elif not via_ip and current.upper() == sheet_port.upper() and not force:  # v4.92: schon mit diesem Anschluss verbunden
                return  # v4.92
            for _ in range(50):                            # laeuft noch ein Befehl: kurz warten  # v4.90
                if not self.page.state["busy"]:  # v4.90
                    break  # v4.90
                await asyncio.sleep(0.1)  # v4.90
            if self.page.state["busy"] or self.page.state["ws"] is not ws:  # v4.92
                logger.info("Blattwechsel: Verbindung bleibt (beschaeftigt=%s)", self.page.state["busy"])  # v4.92
                return  # v4.92
            ok, what = False, ""  # v4.92
            if target is not None:  # v4.92
                logger.info("Blattwechsel: Verbindung %s -> WLAN %s", current, target[0])  # v4.92
                ok = await run.io_bound(self._switch_wifi, target[0], target[1])  # v4.92
                what = target[0]  # v4.92
            if not ok and has_usb and self._port_present(sheet_port):  # v4.92: kein WLAN-Ziel oder nicht erreichbar: USB-Anschluss des Blatts
                logger.info("Blattwechsel: Verbindung %s -> %s", current, sheet_port)  # v4.90
                hint_verify = (lambda: (not self._connected_type_known()) or self._connected_type_ok()) if self._port_hint_flag() else None  # v5.61: Hinweis-Anschluss (negative Zahl): meldet sich dort eine andere Lichtmaschine, wieder trennen (und den Anschluss nicht ins Blatt eintragen)
                ok = await run.io_bound(self._switch_connection, sheet_port, self._sheet_board_type() == "Pico", hint_verify)  # v4.90  # v5.61
                what = sheet_port  # v4.92
                if ok:  # v4.92
                    self._store_hint_port(sheet_port)  # v5.50: negative Zahl im Blatt (Hinweis): den gefundenen Anschluss eintragen
                    try:  # v4.90
                        self.page.ctrl.setConfigData("serportname", sheet_port)  # v4.90
                    except Exception:                      # noqa: BLE001  # v4.90
                        logger.debug("Anschluss nicht gespeichert", exc_info=True)  # v4.90
            if ok:  # v4.92
                ui.notify(tr("Mit der LichtMaschine verbunden ({port}).", port=what), type="positive")  # v4.90  # v5.74
                if self._connected_type_known() and not self._connected_type_ok():  # v5.61: am eingestellten Anschluss meldet sich ein anderer Typ als im Blatt: warnen (der Anschluss bleibt, der Anwender hat ihn eingestellt)
                    ui.notify(tr("Achtung: Am Anschluss {port} meldet sich eine andere LichtMaschine ({have}) als im Blatt eingestellt ({want}).", port=what, have=self._connected_type(), want=self._sheet_board_type()), type="warning")  # v5.61  # v5.74
                if restart:  # v5.62: beim Reiterwechsel startet der Reiter den Direktmodus danach selbst
                    self.after_connect()  # v4.90
            else:  # v4.92
                logger.info("Blattwechsel: keine Verbindung hergestellt")  # v4.92
                await run.io_bound(self._disconnect_locked)  # v5.61: keine Verbindung zu einer anderen Lichtmaschine stehen lassen (der Anschluss des Blatts fehlt oder meldet sich nicht)
                ui.notify(tr("Die Verbindung zum Gerät des Blatts ({port}) ist nicht möglich. Die bisherige Verbindung wurde getrennt. Bitte „Mit LichtMaschine verbinden“ drücken.", port=(target[0] if target else sheet_port)), type="warning")  # v5.61  # v5.74
        except Exception:                                  # noqa: BLE001  # v4.90
            logger.debug("Verbindung nicht an das Blatt angepasst", exc_info=True)  # v4.90

    def _switch_wifi(self, host, password):  # v4.92: im Hintergrund-Thread
        with self.page.ctrl._conn_lock:  # v5.42: Trennen und Verbinden zusammen (kein anderer Verbindungsaufbau dazwischen)
            try:  # v4.92
                self.page.ctrl.disconnect()  # v4.92
            except Exception:                              # noqa: BLE001  # v4.92
                logger.debug("Trennen vor dem Wechsel fehlgeschlagen", exc_info=True)  # v4.92
            return self._silent_connect(None, None, None, (host, password))  # v4.92

    def _connected_type_known(self) -> bool:  # v5.61: gibt es eine Startmeldung der verbundenen Lichtmaschine (sonst ist der Typ unbekannt und es wird nichts getrennt oder gewarnt)
        return bool(re.search(r"Ver \d+: \S+", str(getattr(self.page.ctrl, "ARDUINO_startmessage", "") or "")))  # v5.61

    def _disconnect_locked(self):  # v5.61: im Hintergrund-Thread: eine offene Verbindung unter der Verbindungs-Sperre trennen
        with self.page.ctrl._conn_lock:  # v5.61
            try:  # v5.61
                if self.page.ctrl.is_connection_open():  # v5.61
                    self.page.ctrl.disconnect()  # v5.61
            except Exception:                              # noqa: BLE001  # v5.61
                logger.debug("Trennen fehlgeschlagen", exc_info=True)  # v5.61

    def _switch_connection(self, port, dtr, verify=None):  # v5.61: im Hintergrund-Thread
        with self.page.ctrl._conn_lock:  # v5.42: Trennen und Verbinden zusammen (kein anderer Verbindungsaufbau dazwischen)
            try:  # v4.90
                self.page.ctrl.disconnect()  # v4.90
            except Exception:                              # noqa: BLE001  # v4.90
                logger.debug("Trennen vor dem Wechsel fehlgeschlagen", exc_info=True)  # v4.90
            return self._silent_connect(port, False, True if dtr else None, None, verify)  # v5.61

    def _connect_for_sheet(self):  # v6.56: im Hintergrund-Thread: mit dem Geraet des aktiven Blatts verbinden (WLAN-Ziel oder USB-Anschluss wie bei sync_connection_to_sheet)
        target = self.wifi_target()  # v6.56
        if target is not None:  # v6.56
            return self._silent_connect(None, None, None, target)  # v6.56
        port, _ = self._stored_ports()  # v6.56
        if port and self._port_present(port):  # v6.56
            return self._silent_connect(port, False, True if self._sheet_board_type() == "Pico" else None)  # v6.56
        return False  # v6.56

    async def _wait_until_idle(self):  # v1.02
        """Bis zu 10 s warten, bis der Befehl beendet ist. False: es läuft noch einer, dann darf nicht verbunden werden."""  # v1.02
        for _ in range(100):  # v1.02
            if not self.page.state["busy"]:  # v1.02
                return True  # v1.02
            await asyncio.sleep(0.1)  # v1.02
        logger.info("Nicht verbunden: es läuft noch ein Vorgang")  # v1.02
        return False  # v1.02

    async def connect_after_upload(self):  # v4.14
        """Nach dem Hochladen zur LichtMaschine: mit dieser LichtMaschine verbinden (nach einer WLAN-Uebertragung ueber WLAN)."""  # v4.14  # v5.74
        import proggen.M08_ARDUINO as ota_arduino
        info = dict(ota_arduino.Last_Upload)  # v4.14
        ota_arduino.Last_Upload.update(ok=False, host="")  # v4.14
        if not info.get("ok") or not _web_tabs.is_auto_connect(self.page.ctrl):  # v4.14
            return  # v4.14
        # for _ in range(100): ... await asyncio.sleep(0.1)  # v4.14  # v1.02 (entfallen: jetzt _wait_until_idle)
        if not await self._wait_until_idle():  # v1.02
            return  # v1.02
        host = info.get("host") or ""  # v4.14
        ok = False  # v4.14
        ws_up = self.page.state["ws"]  # v6.56: das Blatt, von dem aus hochgeladen wurde
        if host:  # v4.14: der ESP32 startet nach dem Update neu: einige Sekunden warten, dann bis zu 5 Versuche
            password = headless_esp32_ota.load_settings().get("password", "")  # v4.14
            await asyncio.sleep(6)  # v4.14
            for _ in range(5):  # v4.14
                if self.page.state["ws"] is not ws_up:  # v6.56: waehrend des Wartens wurde das Blatt gewechselt: nicht mehr mit dem Geraet des alten Blatts verbinden
                    break  # v6.56
                ok = await run.io_bound(self._silent_connect, None, None, None, (host, password))  # v4.14
                if ok:  # v4.14
                    break  # v4.14
                await asyncio.sleep(3)  # v4.14
        else:  # v4.14: Nano, ESP32 und Pico per USB: der Arduino startet nach dem Hochladen neu
            # await asyncio.sleep(2)  # v4.14  # v1.06 (entfallen)
            await asyncio.sleep(0.3)  # v1.06: kurze Wartezeit statt 2 s; die Anfrage '#?' wiederholt _silent_connect selbst (web_serial, alle 100 ms), fehlt der Anschluss noch, wiederholt diese Schleife
            # for _ in range(2):  # v4.14  # v1.06 (entfallen)
            start, tries = time.monotonic(), 0  # v1.06
            while tries < 3 or time.monotonic() - start < USB_RETRY_SECONDS:  # v1.06: fehlt der Anschluss noch, sind drei Versuche schon nach gut 1 s vorbei
                tries += 1  # v1.06
                if self.page.state["ws"] is not ws_up:  # v6.56
                    break  # v6.56
                ok = await run.io_bound(self._silent_connect, None, False, None)  # v4.14
                if ok:  # v4.14
                    break  # v4.14
                # await asyncio.sleep(2)  # v4.14  # v1.06 (entfallen)
                await asyncio.sleep(0.5)  # v1.06
        if self.page.state["ws"] is not ws_up:  # v6.56: Blatt gewechselt (der Blattwechsel konnte die Verbindung nicht anpassen, sie war gerade zu): die Verbindung gehoert jetzt zum neuen Blatt
            if ok:  # v6.56: schon mit dem Geraet des alten Blatts verbunden: auf das des neuen Blatts umstellen (meldet und startet den Reiter selbst)
                await self.sync_connection_to_sheet(self.page.state["ws"])  # v6.56
                return  # v6.56
            else:  # v6.56: noch nicht verbunden: gleich mit dem Geraet des neuen Blatts
                ok, host = await run.io_bound(self._connect_for_sheet), ""  # v6.56
        if ok:  # v4.14
            ui.notify(tr("Mit der LichtMaschine verbunden ({port}).", port=self._open_portname(host)), type="positive")  # v6.45
            self.after_connect()  # v4.14
        else:  # v4.14
            ui.notify(tr("Nach dem Hochladen konnte nicht mit der LichtMaschine verbunden werden. Bitte „Mit LichtMaschine verbinden“ drücken."), type="warning")  # v4.14  # v5.74

    def wlan_board(self):  # v1.05
        """Wie esp32_board, aber nur, wenn die LichtMaschine laut csv/Lichtmaschinen_prop.json ueber WLAN betrieben werden darf"""
        board = self.esp32_board()
        return board if board and web_startpage.wlan_allowed("ESP32", ROOT) else ""

    def esp32_board(self):
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        options = str(self.page.state["ws"].Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value)
        match = re.search(r"(?<![\w:])esp32:esp32:esp32(?=[:\s]|$)(?::[\w=,.-]+)?", options)
        return match.group(0) if match else ""

    def _open_connection(self):  # v6.30: die offene Verbindung (Anschluss oder WLAN-Adresse, Typ) oder None
        try:  # v6.30
            if not self.page.ctrl.is_connection_open():  # v6.30
                return None  # v6.30
            return {"target": str(getattr(self.page.ctrl, "ARDUINO_current_portname", "") or ""), "wlan": bool(getattr(self.page.ctrl, "ARDUINO_IP", False)), "type": self._connected_type()}  # v6.30
        except Exception:                                  # noqa: BLE001  # v6.30
            logger.debug("Offene Verbindung nicht ermittelt", exc_info=True)  # v6.30
            return None  # v6.30

    async def restore_connection(self, before):  # v6.30
        """Nach einem fehlgeschlagenen Kompilieren oder Hochladen: wieder mit derselben LichtMaschine verbinden (USB-Anschluss oder WLAN-Adresse wie vorher). Vor dem Vorgang
        wird die Verbindung getrennt, damit der Anschluss frei ist; die LichtMaschine selbst wurde nicht veraendert."""  # v6.30
        # for _ in range(100): ... await asyncio.sleep(0.1)  # v6.30  # v1.02 (entfallen: jetzt _wait_until_idle)
        if not await self._wait_until_idle():  # v1.02
            return  # v1.02
        target = before.get("target") or ""  # v6.30
        if before.get("wlan") and target:  # v6.30
            password = headless_esp32_ota.load_settings().get("password", "")  # v6.30
            ok = await run.io_bound(self._silent_connect, None, None, None, (target, password))  # v6.30
        else:  # v6.30
            ok = await run.io_bound(self._silent_connect, target or None, False, True if before.get("type") == "Pico" else None)  # v6.30
        logger.info("Nach dem fehlgeschlagenen Vorgang wieder verbunden: %s (%s)", "ja" if ok else "nein", target or "-")  # v6.30
        if ok:  # v6.30
            ui.notify(tr("Mit der LichtMaschine verbunden ({port}).", port=self._open_portname(target)), type="positive")  # v6.45
            self.after_connect()  # v6.30
        else:  # v6.30
            ui.notify(tr("Nach dem Hochladen konnte nicht mit der LichtMaschine verbunden werden. Bitte „Mit LichtMaschine verbinden“ drücken."), type="warning")  # v6.30
