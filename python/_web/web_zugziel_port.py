# Datei-Version: 1.00 (2026-12-21)
# Name: web_zugziel_port.py | Version: 1.00 | Author: Jürgen Winkler
# Path: _web/web_zugziel_port.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.00 2026-12-21 Geräteauswahl des Zugzielanzeigers über den gemeinsamen Dialog (web_device_select): gleiche Hardware ohne Kontrollkästchen, mit 'Unbekannte Ports zeigen' auch unbekannte Anschlüsse; ESP32 mit anderer Firmware und der verbundene Anschluss als 'Andere MobaLedLib Geräte' (Sicherheitsabfrage), ESP32-S3, Nano und Pico gesperrt; Firmware-Version in der Liste; speichert nichts im Blatt.
"""Quelle des generischen Geräteauswahl-Dialogs (web_device_select.select_device) für den Zugzielanzeiger.

ZzaPortForm liefert die ESP32-Liste und beantwortet die Fragen des Dialogs (Protokoll in web_device_select).
Es gibt kein Blatt, keine Build-Optionen und keinen Typwechsel. Die Liste kommt aus dem Betriebssystem (kein Anschluss wird dafür geöffnet);
die Firmware-Kennung (~MLLINFO) fragt ein Hintergrund-Thread je Anschluss einmal ab (wie bei der LichtMaschine), damit ein anderes MobaLedLib Gerät erkannt wird.
"""
from __future__ import annotations

import asyncio
import logging
import re
import sys
import threading

from _web.web_i18n import tr
from headless import headless_zugziel as data

logger = logging.getLogger(__name__)

ZZA_IMAGE = "/mll_images/ZZA_image.png"  # v1.00: Bild des Zugzielanzeigers (images/ZZA_image.png)
ZZA_TYPE = "ZUGZIELANZEIGER"  # v1.00: type laut ~MLLINFO
_GROUPS = ("Pro", "Servo", "Fremd", "unbekannt")  # v1.00: Zugzielanzeiger (ESP32), Andere MobaLedLib Geräte, Unbekannt (wie bei der LichtMaschine)


class ZzaPortForm:  # v1.00
    """Form-Stand des Dialogs: Liste der ESP32-Anschlüsse; alles, was die LichtMaschine betrifft, ist leer oder ohne Wirkung."""
    _sel_user = False
    isInitialised = False
    _ui = None

    def __init__(self, ports, *, preselect=None, text="", query=None, allow_foreign=False, connected=None):  # v1.00  # v1.00: connected = Anschluss der bestehenden LichtMaschine-Verbindung
        self._text = text
        self._rows = []
        self._sel_dev = None
        self._preselect = preselect
        self._show_unknown = False  # v1.00: Instanzwert (Kontrollkästchen des Dialogs)
        self._allow_foreign = bool(allow_foreign and query is not None)  # v1.00: ohne Abfrage kennt der Dialog nur den Zugzielanzeiger
        self._query = query if self._allow_foreign else None  # v1.00: dev -> {"type", "ver", "platform"} (öffnet den Anschluss)
        self._connected = self._norm(connected)  # v1.00: nur auflisten, nie öffnen: dort hält ProgGen die Verbindung
        self._ports = []  # v1.00: [(Anschluss, Beschreibung, Art)], Art: ESP32, ESP32S3, Nano, Pico oder unknown (headless_zugziel.port_kind)
        self._info = {}  # v1.00: Anschluss -> Antwort ({} = keine Antwort)
        self._queue = []  # v1.00
        self._busy = set()  # v1.00
        self._lock = threading.Lock()  # v1.00
        self._thread = None  # v1.00
        self._closed = False  # v1.00
        self._loop = None  # v1.00: Ereignisschleife der Seite (für die Anzeige nach einer Abfrage)
        self.refresh(ports)

    # ---- Liste
    def refresh(self, ports):  # v1.00: ports = [(Anschluss, Beschreibung)] oder [(Anschluss, Beschreibung, Art)]; bei Änderung die Liste neu zeichnen
        self._ports = [(p[0], p[1], p[2] if len(p) > 2 else "ESP32") for p in ports]  # v1.00
        for dev in [d for d in self._info if d not in {p[0] for p in self._ports}]:  # v1.00: abgesteckte Geräte vergessen
            self._info.pop(dev, None)
        self._rebuild()  # v1.00
        self._start_queries()  # v1.00

    @staticmethod
    def _norm(port):  # v1.00: ARDUINO_current_portname kann mit '*' beginnen
        return str(port or "").strip().lstrip("*").casefold()

    def _is_connected(self, dev):  # v1.00
        return bool(self._connected) and self._norm(dev) == self._connected

    def _actual(self, dev):  # v1.00: type laut ~MLLINFO ('' ohne Antwort oder noch nicht abgefragt)
        if self._allow_foreign and self._is_connected(dev):  # v1.00: mit der LichtMaschine verbunden: nicht abfragen, es ist eine LichtMaschine
            return "LICHTMASCHINE"
        return str((self._info.get(dev) or {}).get("type") or "").upper()

    def _is_foreign(self, dev):  # v1.00: ESP32 mit anderer Firmware als der Zugzielanzeiger
        actual = self._actual(dev)
        return self._allow_foreign and bool(actual) and actual != ZZA_TYPE

    def _rebuild(self, redraw=True):  # v1.00: Zeilen aus Anschlüssen und Antworten bilden, Auswahl nachführen
        rows = []
        for dev, desc, kind in self._ports:
            row = {"typ": "Pro", "shown": "ESP32", "dev": dev, "desc": desc, "usb": "", "offline": False, "block_hint": ""}
            if kind == "unknown":  # keine Plattform erkannt: erst mit 'Unbekannte Ports zeigen'
                if not self._show_unknown and not (self._allow_foreign and self._is_connected(dev)):  # v1.00: der verbundene Anschluss immer
                    continue
                row.update(typ="unbekannt", shown="")
            elif kind == "ESP32S3":  # gleiche Hardware, aber nicht für diese Firmware (nur klassischer ESP32)
                row.update(shown="ESP32-S3", block_hint=tr("Der Zugzielanzeiger läuft nur auf dem klassischen ESP32."))
            elif kind in ("Nano", "Pico"):  # identifiziertes Gerät anderer Hardware: mit dem Kontrollkästchen sichtbar, aber gesperrt
                if not self._show_unknown:
                    continue
                row.update(typ="Fremd", shown=kind, block_hint=tr("Der Zugzielanzeiger läuft nur auf dem ESP32."))
            elif self._is_foreign(dev):  # anderes MobaLedLib Gerät derselben Hardware: immer in der Liste
                row.update(typ="Servo", shown=self._actual(dev))
            if kind == "unknown" and self._is_connected(dev) and self._allow_foreign:  # v1.00: verbundener Anschluss ohne erkannte Plattform: auch ein anderes Gerät
                row.update(typ="Servo", shown=self._actual(dev))
            rows.append(row)

        def key(r):  # Gruppe, dann Nummer des Anschlusses
            m = re.search(r"(\d+)$", r["dev"])
            return (_GROUPS.index(r["typ"]), int(m.group(1)) if m else 0, r["dev"])
        rows.sort(key=key)
        old = [(r["dev"], r["typ"], r["shown"], self._info_version(r["dev"])) for r in self._rows]
        self._rows = rows
        sel = next((r for r in rows if r["dev"] == self._sel_dev), None)
        if sel is None or not self._is_selectable(sel) or (sel["typ"] != "Pro" and not self._sel_user):  # Auswahl weg, gesperrt oder (noch) ein anderes Gerät, das nicht der Anwender gewählt hat
            auto = [r["dev"] for r in rows if r["typ"] == "Pro" and self._is_selectable(r)]  # andere Geräte nie von selbst
            if self._preselect in auto:
                self._sel_dev = self._preselect
            elif len(auto) == 1:
                self._sel_dev = auto[0]
            else:
                self._sel_dev = None
        changed = old != [(r["dev"], r["typ"], r["shown"], self._info_version(r["dev"])) for r in rows]
        if redraw and changed and self._ui and self._ui.get("render_list"):
            self._ui["render_list"]()

    def _row(self, dev):  # v1.00
        return next((r for r in self._rows if r["dev"] == dev), None)

    def _is_selectable(self, r):  # v1.00: alles außer dem ESP32-S3 ist wählbar; ein anderes Gerät erst nach der Sicherheitsabfrage
        return not r["block_hint"]  # v1.00

    def _info_text(self, dev):  # v1.00
        return ""

    def _info_version(self, dev):  # v1.00: Version laut ~MLLINFO
        return str((self._info.get(dev) or {}).get("ver") or "")

    def _compute_new(self):  # v1.00: bei jeder Auswahl und beim Umschalten von 'Unbekannte Ports zeigen'
        self._rebuild()  # v1.00

    def _update_blocked_status(self):  # v1.00
        return None

    # ---- Abfrage der Firmware-Kennung (v1.01)
    def _start_queries(self):  # v1.00: jeder Anschluss einmal, nacheinander, im Hintergrund
        if self._query is None or self._closed:
            return
        with self._lock:
            for dev, _desc, kind in self._ports:
                if kind == "ESP32" and not self._is_connected(dev) and dev not in self._info and dev not in self._busy and dev not in self._queue:  # v1.00: der verbundene Anschluss wird nicht geöffnet
                    self._queue.append(dev)
            if self._queue and self._thread is None:
                self._thread = threading.Thread(target=self._work, name="zza-info", daemon=True)
                self._thread.start()

    def _work(self):  # v1.00
        while True:
            with self._lock:
                if self._closed or not self._queue:
                    self._thread = None
                    return
                dev = self._queue.pop(0)
                self._busy.add(dev)
            try:
                info = self._query(dev) or {}
            except Exception:  # noqa: BLE001
                logger.debug("Geräteabfrage %s fehlgeschlagen", dev, exc_info=True)
                info = {}
            with self._lock:
                self._busy.discard(dev)
                if any(p[0] == dev for p in self._ports):
                    self._info[dev] = info
            self._after_query()

    def _after_query(self):  # v1.00: Zeilen neu bilden und, wenn der Dialog offen ist, im Browser neu zeichnen
        try:
            ui_ = self._ui
            render = ui_.get("render_list") if ui_ else None
            loop = self._loop or (ui_ or {}).get("loop")
            self._rebuild(redraw=False)  # Worker-Thread: gezeichnet wird in der Ereignisschleife
            if render is not None and loop is not None:
                loop.call_soon_threadsafe(render)
        except Exception:  # noqa: BLE001
            logger.debug("Geräteliste nach der Abfrage nicht aktualisiert", exc_info=True)

    def close(self):  # v1.00: Dialog geschlossen: keine weiteren Abfragen
        with self._lock:
            self._closed = True
            self._queue.clear()

    # ---- Bild und Text
    def _board_view(self):  # v1.00
        return {"text": self._text, "red_hint": "", "image": ZZA_IMAGE}

    # ---- Typ: der Zugzielanzeiger hat keinen Typwechsel und speichert nichts
    def _keep_unknown(self):  # v1.00
        return False

    def _default_group(self):  # v1.00
        return "Pro"

    def _needs_confirm(self, row):  # v1.00: ein anderes MobaLedLib Gerät: Sicherheitsabfrage vor OK
        return bool(row) and row["typ"] == "Servo"

    def _is_other_type(self, row):  # v1.00: keine Typabfrage, Geräte anderer Hardware sind gesperrt
        return False

    def _type_options(self, dev):  # v1.00
        return []

    def _set_type(self, key, main):  # v1.00
        return True

    def _group_of_main(self, main):  # v1.00
        return "Pro"

    async def _before_accept(self, row):  # v1.00: ein bestätigtes anderes Gerät wird beim Übertragen nicht gesperrt
        if row is not None and self._needs_confirm(row):
            from headless import headless_firmware_identity as identity
            identity.confirm_foreign(row["dev"], ZZA_TYPE, self._actual(row["dev"]))


def confirm_other_texts():  # v1.00: Texte der Sicherheitsabfrage, einmal für Auswahl und WLAN-Upload
    return {
        "confirm_title": tr("Anderes MobaLedLib Gerät verwenden?"),  # derselbe Dialog wie bei der LichtMaschine
        "confirm_text": tr("An %1 ist kein Zugzielanzeiger angeschlossen, sondern ein anderes MobaLedLib Gerät (%2).\nDie Firmware dieses Geräts wird durch die Firmware des Zugzielanzeigers ersetzt.\n\nSoll dieses Gerät wirklich als Zugzielanzeiger verwendet werden?"),
        "yes_text": tr("Ja, verwenden"), "no_text_confirm": tr("Nein"),
    }


async def confirm_other_device(client, target, actual, *, shown=None):  # v1.00
    """Sicherheitsabfrage für einen Übertragungsweg ohne Geräteliste (WLAN). Nach 'Ja' sperrt die Geräteprüfung beim Hochladen nicht mehr. True = verwenden."""
    from _web.web_device_select import confirm_dialog
    from headless import headless_firmware_identity as identity
    t = confirm_other_texts()
    text = t["confirm_text"].replace("%1", str(shown or target)).replace("%2", str(actual))
    if not await confirm_dialog(client, t["confirm_title"], text, t["yes_text"], t["no_text_confirm"]):
        return False
    identity.confirm_foreign(target, ZZA_TYPE, actual)
    return True


async def choose_esp32_port(client, ports, *, preselect=None, allow_foreign=True, query=None, connected=None):  # v1.00  # v1.00: connected
    """Zeigt den Dialog der Geräteauswahl auf der Seite client. Rückgabe: Anschluss oder None (Abbrechen).

    ports: [(Anschluss, Beschreibung)] der ESP32. Während der Dialog offen ist, wird die Liste
    jede Sekunde neu gelesen (Anschlüsse, die nachträglich angesteckt werden).
    allow_foreign: auch ESP32 mit anderer Firmware zeigen (mit 'Unbekannte Ports zeigen') und nach Sicherheitsabfrage wählbar machen.
    query: Funktion dev -> {"type", "ver", "platform"}; Vorgabe headless_firmware_identity.query_usb_info.
    connected: Anschluss der bestehenden LichtMaschine-Verbindung (wird nicht geöffnet, gilt als LICHTMASCHINE)."""
    from nicegui import ui
    from _web.web_device_select import select_device  # v1.00: generischer Dialog

    if allow_foreign and query is None:  # v1.00
        from headless.headless_firmware_identity import query_usb_info as query
    form = ZzaPortForm(ports, preselect=preselect, text=tr("Die Firmware auf dem ausgewählten ESP32 wird ersetzt."),
                       query=query, allow_foreign=allow_foreign, connected=connected)
    form._loop = asyncio.get_running_loop()  # v1.00

    def tick():  # v1.00
        try:
            form.refresh(data.usb_port_rows() if form._allow_foreign else data.usb_port_list())  # v1.00
        except Exception:  # noqa: BLE001
            logger.debug("Geräteauswahl Zugzielanzeiger: Anschlüsse nicht gelesen", exc_info=True)

    spec = {
        "client": client,
        "title": tr("Geräteauswahl"),
        "text": form._text,
        "red_hint": "",
        "image": ZZA_IMAGE,
        "hint": tr("Das Gerät kann auch nachträglich angesteckt werden."),
        "buttons": [(3, tr("OK")), (2, tr("Abbrechen"))],
        "list_title": tr("Gefundene Geräte"),
        "unknown_text": tr("Unbekannte Ports zeigen"),  # v1.00
        "unknown_box": form._allow_foreign,  # v1.00: ohne andere Geräte gibt es nichts Unbekanntes zu zeigen
        "none_text": tr("Kein Gerät gefunden. Bitte das Gerät per USB anschließen."),
        "col_type": tr("Typ"), "col_port": tr("Port"), "col_usb": "", "col_version": tr("Version"),
        "col_name": tr("USB Kennung"), "offline_text": tr("offline"),
        "groups": {"Pro": tr("Zugzielanzeiger (ESP32)"), "Servo": tr("Andere MobaLedLib Geräte"), "Fremd": tr("MobaLedLib Geräte mit anderer Plattform"), "unbekannt": tr("Unbekannt")},  # v1.00
        "types": {"unbekannt": tr("unbekannt")},  # v1.00
        **confirm_other_texts(),  # v1.00: Sicherheitsabfrage, dieselben Texte wie beim WLAN-Upload
        "ask_text": "", "no_text": tr("Abbrechen"),  # v1.00: keine Typabfrage (_is_other_type ist immer False)
        "fw_mode": False,
    }
    dialog_flag = sys.modules.get("proggen.M07_COM_Port_New")  # v1.00: solange der Dialog offen ist, verbindet das stille Verbinden der LichtMaschine nicht
    if dialog_flag is not None and form._allow_foreign:
        dialog_flag.Device_Dialog_Open = True
    with client:
        timer = ui.timer(1.0, tick)
    try:
        pressed = await select_device(form, spec)
    finally:
        form.close()  # v1.00
        if dialog_flag is not None and form._allow_foreign:
            dialog_flag.Device_Dialog_Open = False
        timer.deactivate()
        try:
            timer.delete()
        except Exception:  # noqa: BLE001
            logger.debug("Zeitgeber nicht entfernt (Seite weg?)", exc_info=True)
    return form._sel_dev if pressed == 3 else None
