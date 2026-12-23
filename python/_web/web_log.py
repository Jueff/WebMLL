# Datei-Version: 1.23 (2026-12-23) - web_log.py
# ----------------------------------------------------------------------------------------------
# Name:           web_log.py
# Path:           _web/web_log.py
# Version:        1.23
# Last Update:    2026-12-23
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.23  2026-12-23  Neu set_progress(value, text): Fortschrittsleiste unter der Titelzeile, erst sichtbar, wenn der Upload beginnt (sonst ausgeblendet). Der Fortschritt wird aus der Ausgabe gelesen (esptool 'Writing at ... (NN %)' mit Bereichen wie in headless_zugziel, avrdude '|####| NN%', espota 'Uploading ... NN%'), bei ProgGen und Zugzielanzeiger (jeder Upload im Fenster Kompilieren und Hochladen). Die Leiste hat das Format des Update-Dialogs der webMLL (ui.linear_progress ohne Prozentzahl in der Leiste, darunter der Text 'Upload-Fortschritt: NN %' in klein und grau); kein Rueckwaertsgleiten, 100 % sobald esptool fertig ist ('Hard resetting via'), am Ende gruen oder rot (finish_progress, von close_later_if_ok und beim Ende des Vorgangs in set_running). Zeilen mit '# v1.23'
#   1.22  2026-12-22  Nach einem Neuladen der Seite erschien das Fenster nicht mehr (Aufbau und Upload liefen unsichtbar): das Fenster wird fuer die neue Seite neu angelegt. Zeilen mit '# v1.22'
#   1.21  2026-12-18  Compiler-Zeilen (Compiling ...) und Fortschritt beim Hochladen (Loading into Flash, Verifying Flash) ersetzen im Fenster die vorige Zeile statt untereinander zu stehen; das Protokoll enthaelt weiterhin jede Zeile (rewrite_overwrite_lines in web_ansi 1.01). Zeilen mit '# v1.21'
#   1.20  2026-12-17  Neu hold_open(seconds): das Fenster bleibt mindestens so lange offen, auch wenn die Einstellung 'Fenster nach Erfolg schliessen' kuerzer ist (schnelles Update, Konfiguration schon aktuell). Ein neuer Lauf hebt es auf. Zeilen mit '# v1.20'
#   1.19  2026-12-13  Simulator: Extensions, Cache, Compiler-Anbindung (Pull Request, siehe Beschreibung)
#   1.18  2026-11-30  Pull Request 102 (Jueff, dort 1.17), Version 5.81: Fenster Kompilieren und Hochladen: nach dem Ende des Befehls ist Schliessen sofort aktiv und Vorgang abbrechen gesperrt (mark_finished); vorher blieb Vorgang abbrechen bis zu 4,5 s aktiv, obwohl das Fenster nach 5 s von selbst schloss. Zeilen mit '# v1.17'
#   1.17  2026-11-30  Log-Fenster nach Neuladen der Seite (Setup uebertragen): ValueError beim Loeschen der Zeilen eines nicht mehr vorhandenen Clients wird wie RuntimeError behandelt, kein Fehler mehr in der Ereignisschleife (Fehlermeldung eines Testers, Ubuntu). Zeilen mit '# v1.17'
#   1.16  2026-11-27  Farben und Cursor im Log-Fenster: die Ausgabe von PlatformIO (mit PLATFORMIO_FORCE_ANSI) wird im Terminal-Emulator web_ansi ausgewertet (Farben innerhalb einer Zeile, Fortschrittsanzeigen mit CR werden an Ort und Stelle ersetzt). Die Zeilen werden als HTML gezeigt, nicht mehr mit ui.log; das Protokoll erhaelt Klartext. Zeilen mit '# v1.16'
#   1.15  2026-11-26  Beim Verschieben des Fensters hakte es, wenn gleichzeitig Meldungen kamen: die Zeilen werden gesammelt und alle 0,1 s auf einmal angezeigt; waehrend des Ziehens (Ereignis mll_log_drag) werden sie zurueckgehalten und nach dem Loslassen angezeigt; das Ziehen selbst ist leichter (ein Schritt je Bild, keine Layout-Abfrage je Mausbewegung, Zeiger-Ereignisse am Fenster). Test: test_log_drag.py. Zeilen mit '# v1.15'
#   1.14  2026-11-26  (Fassung mit Wiederholung, bis der Browser das Fenster aufgebaut hat) Das Fenster Kompilieren und Hochladen schwebt und laesst sich an der Titelzeile verschieben (die Seite dahinter bleibt bedienbar); die Position bleibt beim erneuten Oeffnen erhalten, Doppelklick auf die Titelzeile setzt sie zurueck. Zeilen mit '# v1.14'
#   1.13  2026-11-25  Issue 60 (Rueckmeldung zu 5.12): Knoepfe Vorgang abbrechen und Schliessen flackerten weiter beim Setup uebertragen: Zaehler der ruhigen Abfragen wird bei neuem Lauf und show() zurueckgesetzt; solange in den letzten 3 s Ausgabe kam, gilt der Vorgang als laufend
#   1.12  2026-11-23  Issue 60: Knoepfe Vorgang abbrechen und Schliessen flackerten waehrend Kompilieren/Hochladen: das Ende des Vorgangs wird erst nach 3 Abfragen (1,5 s) gemeldet
#   1.11  2026-11-20  Erfolgsfenster schliesst sich nach konfigurierbarer Verzögerung automatisch (MLL_WEBLOG_CLOSE_DELAY, 0 = sofort)
#   1.10  2026-11-19  Vorgang abbrechen beendet zuerst einen laufenden ESP32-Build oder -Upload (headless_esp32_ota.cancel_running), sonst wie bisher
#   1.09  2026-11-19  run_id: Nummer des Laufs im Fenster; Schliessen wird auch dann aktiv, wenn ein umgebendes Formular (OTA) noch als beschaeftigt gilt (Minimale Firmware per USB)
#   1.08  2026-11-19  Schliessen erst aktiv, wenn der Vorgang fertig ist; Vorgang abbrechen nur, solange er laeuft (set_running; Issue 28, Juergen)
#   1.07  2026-11-17  Kein Fehler mehr in der Ereignisschleife, wenn die Browserseite beim Kompilieren geschlossen oder neu geladen wurde (Log-Element gehoert zu einem geloeschten Client)
#   1.06  2026-11-11  Meldungen der ARDUINO IDE zum Netzwerk (JmDNS: javax.jmdns, dns[response, Hexdump, Steuerzeichen) werden weder angezeigt noch ins Protokoll geschrieben (tausende Zeilen je Minute auf einem Raspberry Pi mit verlaengertem Rechnernamen); eine Zeile im Protokoll nennt es je Lauf (fruehere Versionen ohne Eintrag)
# ----------------------------------------------------------------------------------------------
"""Log-Fenster fuer Kompilieren und Hochladen (Ersatz fuer ARDUINOMonitorPage).

WebLog bietet dieselben Methoden wie das Textfenster der Tk-Seite
(delete_text_from_textwindow, add_text_to_textwindow, update). Die Texte kommen aus dem
Worker-Thread, in dem das Makro (Kompilieren/Hochladen) laeuft, und erscheinen live im Browser.
Das Fenster bleibt nach dem Lauf offen, damit man das Ergebnis lesen kann.

Jede Zeile steht ausserdem im Protokoll (Logger webmobaledlib.arduino, Stufe INFO, Zeilen mit Fehlermarkierung WARNING), damit sich ein Lauf
(Kompilieren, Hochladen, Installation der Boards und Bibliotheken) auch spaeter in der Datei webmobaledlib.log nachlesen laesst.
"""
from __future__ import annotations

import logging
import os
import re  # v1.06
import threading  # v1.16
import time  # v1.13

from _web import web_dialogs as wd
from _web.web_ansi import AnsiScreen, rewrite_overwrite_lines, split_overwrite_tail  # v1.16: Terminal-Emulator (Farben, CR, Cursor); v1.21: Zeilen ersetzen
try:  # v1.05
    from _web.web_i18n import tr  # v1.05
except ImportError:                                   # aeltere Installation ohne web_i18n.py: Texte bleiben deutsch  # v1.05
    def tr(text, **values):  # v1.05
        return text.format(**values) if values else text  # v1.05

logger = logging.getLogger(__name__)
arduino_log = logging.getLogger("webmobaledlib.arduino")           # Ausgabe der Laeufe im Protokoll

IDE_NOISE_MARKERS = ('javax.jmdns', 'dns[response', 'dns[query', 'Picked up JAVA_TOOL_OPTIONS')  # v1.06: Meldungen der Java-Bibliothek der IDE (Suche nach Boards im Netz), die mit dem Hochladen nichts zu tun haben
IDE_NOISE_HEXDUMP = re.compile(r"^\s*\d+: [0-9a-f]{16} [0-9a-f]{16}")  # v1.06: Hexdump eines DNS-Pakets


def is_ide_network_noise(line) -> bool:  # v1.06
    """True fuer Zeilen der IDE zur Netzwerksuche (JmDNS): Marker, Hexdump eines DNS-Pakets oder Zeilen mit Steuerzeichen (Paketinhalt)"""  # v1.06
    text = str(line)  # v1.06
    return any(m in text for m in IDE_NOISE_MARKERS) or bool(IDE_NOISE_HEXDUMP.match(text)) or "\x00" in text  # v1.06


_PROGRESS_CSS = """
.mll-log-progress .q-linear-progress__model--determinate { transition: none !important; animation: none !important; }
"""  # v1.23: beim ersten echten Wert nicht vom animierten Fuellstand rueckwaerts gleiten
_SGR = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")  # v1.23: Farbfolgen vor der Auswertung entfernen
_UPLOAD_LINE = re.compile(r"(?i)(Writing at|Uploading|\|\s*#+\s*\|)")  # v1.23: Zeilen eines Uploads (esptool, espota, avrdude)
HIGHLIGHT_CLASSES = {"Error": "text-red-8", "OK": "text-green-8", "O": "text-green-8", "Warn": "text-yellow-8"}  # v1.19
try:
    CLOSE_DELAY = max(0, min(300, int(os.environ.get("MLL_WEBLOG_CLOSE_DELAY", "5"))))
except ValueError:
    CLOSE_DELAY = 5
DEFAULT_TITLE = "Kompilieren und Hochladen"
INSTALL_TITLE = "Installation der Boards und Bibliotheken"


# Verschieben des schwebenden Fensters (v1.14): Titelzeile ziehen; die Verschiebung merkt sich der Browser (window.__mllLogPos), Doppelklick setzt sie zurueck
_DRAG_JS = """
(function setup(cardId, headId, tries){
  const find = id => document.getElementById('ng-' + id) || document.getElementById('c' + id);  // NiceGUI 4: ng-<Nr>, aeltere Versionen: c<Nr>
  const card = find(cardId), head = find(headId);
  if (!card || !head) {  // das Fenster wird nach dem Oeffnen erst vom Browser aufgebaut: kurz warten
    if (tries < 100) setTimeout(() => setup(cardId, headId, tries + 1), 50);
    return;
  }
  const st = window.__mllLogPos || (window.__mllLogPos = {x: 0, y: 0});
  const place = () => { card.style.transform = 'translate(' + st.x + 'px,' + st.y + 'px)'; };
  place();
  if (head.__mllDrag) return;
  head.__mllDrag = true;
  head.style.cursor = 'move';
  head.style.userSelect = 'none';
  head.style.touchAction = 'none';
  head.title = 'Zum Verschieben ziehen, Doppelklick: Ausgangsposition';
  const notify = on => { try { emitEvent('mll_log_drag', {on: on}); } catch (err) {} };  // der Server haelt waehrend des Ziehens die Meldungen zurueck
  head.addEventListener('dblclick', e => { if (e.target.closest('button')) return; st.x = 0; st.y = 0; place(); });
  head.addEventListener('pointerdown', e => {
    if (e.target.closest('button') || e.button > 0) return;
    const sx = e.clientX, sy = e.clientY, ox = st.x, oy = st.y;
    const r0 = card.getBoundingClientRect();  // einmal messen (Ausgangslage), nicht bei jeder Mausbewegung
    const W = window.innerWidth, H = window.innerHeight;
    let nx = ox, ny = oy, queued = false;
    const frame = () => { queued = false; st.x = nx; st.y = ny; place(); };
    const mv = ev => {
      let dx = ox + ev.clientX - sx, dy = oy + ev.clientY - sy;
      const top = r0.top + (dy - oy), left = r0.left + (dx - ox);
      if (top < 0) dy -= top;                                  // die Titelzeile bleibt im sichtbaren Bereich
      if (top > H - 40) dy -= top - (H - 40);
      if (left + r0.width < 80) dx += 80 - (left + r0.width);
      if (left > W - 80) dx -= left - (W - 80);
      nx = dx; ny = dy;
      if (!queued) { queued = true; requestAnimationFrame(frame); }  // hoechstens eine Aenderung je Bild
    };
    const up = () => {
      window.removeEventListener('pointermove', mv);
      window.removeEventListener('pointerup', up);
      window.removeEventListener('pointercancel', up);
      st.x = nx; st.y = ny; place();
      notify(false);
    };
    window.addEventListener('pointermove', mv);
    window.addEventListener('pointerup', up);
    window.addEventListener('pointercancel', up);
    notify(true);
  });
})(%d, %d, 0);
"""


class WebLog:
    def __init__(self, controller):
        self.ctrl = controller
        # self.lines: list[tuple[str, str]] = []        # (Text, Klassen) fuer spaeteres Oeffnen  # v1.16 (entfallen)
        # self._pending = []  # v1.15 (entfallen, v1.16)
        self._screen = AnsiScreen(max_rows=3000, on_line_end=self._on_line_end)  # v1.16: Inhalt des Fensters (Terminal-Emulator)
        self._lock = threading.Lock()  # v1.16: der Worker-Thread schreibt, der Ereignis-Thread zeigt an
        self._view = []  # v1.16: HTML der Zeilen, die im Browser stehen
        self._elems = []  # v1.16: die dazu gehoerenden Elemente
        self._client = None  # v1.16: Browser-Sitzung des Fensters (zum Rollen)
        self._overwrite_open = False  # v1.21: die letzte Compiler- oder Fortschrittszeile kann noch ersetzt werden
        self._skip_log = 0  # v1.21: LF, die eine ersetzte Zeile abschliessen; ihre Zeile ist schon protokolliert
        self._tail = ""  # v1.21: unvollstaendiger Anfang einer Compiler- oder Fortschrittszeile, Rest folgt im naechsten Block
        self._noise_count = 0  # v1.06
        self._log = None
        self._dialog = None
        self._loop = None
        self._close_handle = None
        self._close_note = None                       # verhindert doppelte Meldungen beim mehrfachen Aufruf
        self.last_result = None                       # "OK" oder "Error": Ergebnis der letzten Befehlszeile (execute_shell_cmd)
        self.close_delay = CLOSE_DELAY                # v1.11: konfigurierbar per ENV MLL_WEBLOG_CLOSE_DELAY (0 = sofort schliessen)
        self.title = DEFAULT_TITLE
        self._title_label = None
        self._running = False                         # v1.08: laeuft gerade ein Vorgang? (steuert Schliessen und Vorgang abbrechen)
        self._btn_cancel = None  # v1.08
        self._btn_close = None  # v1.08
        self.run_id = 0  # v1.09: wird mit jedem neuen Lauf (delete_text_from_textwindow) hochgezaehlt
        self._flush_scheduled = False  # v1.15
        self._dragging = False  # v1.15: der Anwender verschiebt gerade das Fenster
        self._drag_since = 0.0  # v1.15
        self._hold_until = 0.0  # v1.20: vorher schliesst sich das Fenster nicht von selbst (hold_open)
        self._prog_box = self._prog_bar = self._prog_label = None  # v1.23: Fortschrittsanzeige (set_progress)
        self._prog_usb = None  # v1.23: esptool-Bereiche des laufenden Uploads (UsbFlashProgress, erst bei Bedarf geladen)
        self._prog_last = -1  # v1.23: letzter angezeigter Wert (nie rueckwaerts)
        self._prog_tail = ""  # v1.23: unvollstaendige Zeile fuer die Auswertung

    # ------------------------------------------------------------------ Schnittstelle der Tk-Seite
    def delete_text_from_textwindow(self):
        # self.lines.clear()  # v1.16 (entfallen)
        with self._lock:  # v1.16
            self._screen.clear()  # v1.16: neuer Lauf, leerer Inhalt
            self._overwrite_open = False  # v1.21
            self._skip_log = 0  # v1.21
            self._tail = ""  # v1.21
        self._noise_count = 0  # v1.06
        arduino_log.info("----- %s: neuer Lauf -----", self.title)
        self._running = True  # v1.08: neuer Lauf
        self._idle_polls = 0  # v1.13: Zaehler der ruhigen Abfragen neu beginnen
        self._last_activity = time.monotonic()  # v1.13
        self.run_id += 1  # v1.09
        self._hold_until = 0.0  # v1.20: neuer Lauf, kein Mindestzeitraum mehr
        self._on_loop(self._apply_running)  # v1.08
        self._on_loop(self._cancel_close)
        self._on_loop(self._request_flush)  # v1.16: die Anzeige leert sich beim naechsten Abgleich
        self._reset_progress()  # v1.23
        # self._on_loop(self._pending.clear)  # v1.15 (entfallen, v1.16)
        # self._on_loop(lambda: self._log.clear() if self._log is not None else None)  # v1.16 (entfallen)

    def add_text_to_textwindow(self, text="", nl="", highlight=None):
        classes = HIGHLIGHT_CLASSES.get(highlight, "")
        self._feed_progress(str(text) + str(nl))  # v1.23: Fortschritt eines Uploads aus der Ausgabe
        if highlight == "Error":
            self.last_result = "Error"
        elif highlight in ("OK", "O"):
            self.last_result = "OK"
        txt = str(text) + str(nl)
        if txt == "":
            return
        self._last_activity = time.monotonic()  # v1.13: Ausgabe im Gang = Vorgang laeuft
        # if txt.endswith("\n"):                 # ein abschliessender Zeilenumbruch erzeugt keine Leerzeile  # v1.16 (entfallen)
        #     txt = txt[:-1]
        # for line in txt.split("\n"):  # v1.16 (entfallen): Zeile fuer Zeile, Netzwerkmeldungen (v1.06), Protokoll, _enqueue (v1.15)
        #     if is_ide_network_noise(line):
        #         self._noise_count = getattr(self, "_noise_count", 0) + 1
        #         continue
        #     self.lines.append((line, classes))
        #     self._last_activity = time.monotonic()
        #     if line.strip():
        #         arduino_log.log(logging.WARNING if highlight == "Error" else logging.INFO, "%s", line)
        #     self._on_loop(lambda l=line, c=classes: self._enqueue(l, c))
        # v1.16: der Text geht durch den Terminal-Emulator: Farben, CR (Fortschritt ueberschreibt die Zeile), Cursor und Loeschen.
        # Zeilen, die mit LF enden, werden in _on_line_end protokolliert bzw. ausgeblendet (Netzwerkmeldungen der IDE).
        with self._lock:
            txt, self._tail = split_overwrite_tail(self._tail + txt)  # v1.21: Block endet mitten in einer Zeile: Rest merken
            txt, self._overwrite_open, logged, closed = rewrite_overwrite_lines(txt, self._overwrite_open)  # v1.21: Compiler- und Fortschrittszeilen ersetzen die vorige Zeile
            for line in logged:  # v1.21: diese Zeilen haben kein LF, also protokolliert hier
                arduino_log.info("%s", line)  # v1.21
            self._skip_log += closed  # v1.21
            self._screen.write(txt, classes)
        self._on_loop(self._request_flush)  # v1.16

    def update(self):
        pass

    def destroy(self):
        pass

    # ------------------------------------------------------------------ Anzeige
    def set_title(self, text):
        """Titel des Fensters aendern (Kompilieren und Hochladen / Installation der Boards und Bibliotheken)"""
        if text == self.title:
            return
        self.title = text
        arduino_log.info("----- %s -----", text)
        self._on_loop(lambda: self._title_label.set_text(text) if self._title_label is not None else None)

    def show(self):
        """Fenster oeffnen (aus dem Worker-Thread). Im Hauptthread nicht moeglich -> nur protokollieren."""
        if not wd.bridge_usable():
            logger.info("Log-Fenster ohne Bruecke nicht anzeigbar")
            return
        self._loop = wd._bridge["loop"]
        self._running = True  # v1.08: show() kommt aus dem Worker-Thread eines laufenden Vorgangs
        self._idle_polls = 0  # v1.13
        self._last_activity = time.monotonic()  # v1.13
        wd.call_in_loop(self._show_async, default=None)

    async def _show_async(self):
        from nicegui import ui
        client = wd._bridge["client"]
        # if self._dialog is None or self._log is None:  # v1.22 (entfallen)
        if self._dialog is None or self._log is None or self._client is not client:  # v1.22: das Fenster gehoert zu einer frueheren Seite (neu geladen)
            with client:
                self._dialog = ui.dialog().props("seamless position=bottom")
                ui.on("mll_log_drag", self._on_drag)  # v1.15
                with self._dialog, ui.card().classes("w-[1100px] max-w-[96vw] mll-bottom-card").style(wd.BOTTOM_LIFT) as self._card:  # v1.14
                    with ui.row().classes("items-center w-full") as self._head:  # v1.14: Titelzeile = Griff zum Verschieben
                        self._title_label = ui.label(self.title).classes("text-h6")
                        ui.space()
                        # ui.button("Vorgang abbrechen", on_click=self._terminate).props("color=negative outline dense")  # v1.08 (entfallen)
                        # ui.button("Schließen", on_click=self._dialog.close).props("flat dense")  # v1.08 (entfallen)
                        self._btn_cancel = ui.button("Vorgang abbrechen", on_click=self._terminate).props("color=negative outline dense")  # v1.08
                        self._btn_close = ui.button("Schließen", on_click=self._dialog.close).props("flat dense")  # v1.08
                    ui.add_css(_PROGRESS_CSS)  # v1.23
                    with ui.column().classes("w-full gap-1") as self._prog_box:  # v1.23: Fortschritt beim Hochladen im Format des Update-Dialogs, nur wenn set_progress ihn zeigt
                        self._prog_bar = ui.linear_progress(value=0, show_value=False).classes("w-full mll-log-progress")  # v1.23: wie im Update-Dialog der webMLL
                        self._prog_label = ui.label("").classes("text-caption text-grey-8")  # v1.23
                    self._prog_box.set_visibility(False)  # v1.23
                    # self._log = ui.log(max_lines=3000).classes("w-full mll-log").style(  # v1.16 (entfallen)
                    #     "height: 36vh; min-height: 8rem; max-height: calc(100vh - 16rem); font-family: monospace; font-size: 12px; white-space: pre")
                    # for line, classes in self.lines:  # v1.16 (entfallen)
                    #     self._log.push(line, classes=classes or None)
                    # self._pending.clear()  # v1.15 (entfallen, v1.16)
                    # v1.16: statt ui.log eine Spalte mit HTML-Zeilen (Farben innerhalb einer Zeile); Rollen ueber _scroll_down
                    self._log = ui.column().classes("w-full mll-log").style(
                        "height: 36vh; min-height: 8rem; max-height: calc(100vh - 16rem); overflow-y: auto; gap: 0; font-family: monospace; font-size: 12px; white-space: pre")
                self._view = []  # v1.16: das Fenster ist neu (oder wieder geoeffnet): alle Zeilen werden gezeigt
                self._elems = []  # v1.16
                self._client = client  # v1.16
                self._sync_view()  # v1.16
        self._apply_running()  # v1.08
        self._cancel_close()
        self._dialog.open()
        try:  # v1.14: schwebend und verschiebbar
            client.run_javascript(_DRAG_JS % (self._card.id, self._head.id))  # v1.14
        except Exception:                              # noqa: BLE001  # v1.14
            logger.debug("Log-Fenster nicht verschiebbar", exc_info=True)  # v1.14

    def set_running(self, running):  # v1.08
        """Laeuft ein Vorgang? Dann ist nur Vorgang abbrechen aktiv, sonst nur Schliessen (Aufruf aus dem Zeitgeber der Seite, im Ereignis-Thread)."""
        running = bool(running)
        if not running and time.monotonic() - getattr(self, "_last_activity", 0.0) < 3.0:  # v1.13: in den letzten 3 s kam Ausgabe: der Vorgang laeuft noch (auch wenn busy kurz zurueckgesetzt war)
            running = True  # v1.13
        if running:  # v1.12
            self._idle_polls = 0  # v1.12
        elif self._running:  # v1.12: Ende des Vorgangs erst melden, wenn es 3 Abfragen (1,5 s) hintereinander so ist: kein Flackern der Knoepfe, wenn ein kurzer Befehl den Zustand kurz zuruecksetzt (Issue 60)
            self._idle_polls = getattr(self, "_idle_polls", 0) + 1  # v1.12
            if self._idle_polls < 3:  # v1.12
                return  # v1.12
        # if running == self._running:  # v1.12 (entfallen: gleiche Pruefung folgt)
        if running == self._running:
            return
        self._running = running
        self._apply_running()
        if not running:  # v1.23: Vorgang zu Ende (auch Ablaeufe, die close_later_if_ok nicht aufrufen): Leiste gruen oder rot
            self._finish_progress_by_result()  # v1.23

    def mark_finished(self):  # v1.17
        """Der Befehl ist zu Ende (Aufruf nach dem Lauf): die Wartezeit von set_running (3 s nach der letzten Ausgabe und 3 ruhige Abfragen) entfaellt,
        beim naechsten Aufruf des Zeitgebers (sobald busy zurueckgesetzt ist) wird Vorgang abbrechen gesperrt und Schliessen aktiv. Vorher blieb Vorgang abbrechen bis zu 4,5 s aktiv, obwohl das Fenster sich nach 5 s von selbst schloss."""  # v1.17
        self._last_activity = 0.0  # v1.17
        self._idle_polls = 3  # v1.17

    def _reset_progress(self):  # v1.23: neuer Lauf
        self._prog_usb = None
        self._prog_last = -1
        self._prog_tail = ""
        self._on_loop(lambda: self.set_progress(None))

    def _feed_progress(self, text):  # v1.23: Worker-Thread; Zeile fuer Zeile (CR und LF), Rest bleibt fuer den naechsten Block
        try:
            segments = re.split(r"[\r\n]", self._prog_tail + text)
            self._prog_tail = segments.pop()
            for line in segments:
                line = _SGR.sub("", line)
                if self._prog_usb is None:
                    from headless.headless_zugziel import UsbFlashProgress  # erst bei Bedarf: die Datei ist nur fuer esptool-Bereiche da
                    self._prog_usb = UsbFlashProgress()
                overall = self._prog_usb.feed(line)  # esptool: Bereiche und 'Writing at ... (NN %)' zusammenrechnen
                if overall is None and self._prog_last >= 0 and re.search(r"(?i)Hard resetting via|^Leaving\.\.\.", line):  # esptool ist fertig (UsbFlashProgress meldet hoechstens 99 %)
                    overall = 100
                if overall is None:
                    if not _UPLOAD_LINE.search(line) or re.search(r"(?i)Writing at", line):  # Writing at ohne Bereich: nicht auswerten
                        continue
                    numbers = re.findall(r"(\d+(?:[.,]\d+)?)\s*%", line)  # avrdude und espota
                    if not numbers:
                        continue
                    overall = float(numbers[-1].replace(",", "."))
                percent = min(100, max(0, int(overall)))
                if percent <= self._prog_last:
                    continue
                self._prog_last = percent
                self.set_progress(percent / 100, tr("Upload-Fortschritt: {percent} %", percent=percent))
        except Exception:                              # noqa: BLE001  # die Anzeige darf das Protokoll nicht stoeren
            logger.debug("Fortschritt nicht ausgewertet", exc_info=True)

    def set_progress(self, value=None, text="", *, indeterminate=False):  # v1.23
        """Fortschritt unter der Titelzeile: value 0 bis 1 zeigt die Leiste mit dem Text, None blendet sie aus. indeterminate: animiert, bis der erste echte Wert kommt. Aufruf aus jedem Thread."""
        self._on_loop(lambda: self._apply_progress(value, text, indeterminate))

    def finish_progress(self, ok):  # v1.23
        """Ende des Vorgangs: die Leiste wird gruen (ok, bei 100 %) oder rot; ohne sichtbare Leiste passiert nichts."""
        self._on_loop(lambda: self._apply_progress_result(ok))

    def _apply_progress(self, value, text, indeterminate=False):  # v1.23
        if self._prog_box is None or wd.page_gone(self._client):  # das Fenster ist noch nicht aufgebaut oder gehoert zu einer frueheren Seite  # v1.23
            return
        self._prog_box.set_visibility(value is not None)
        bar = self._prog_bar
        if value is None:  # ausgeblendet: Anfangszustand fuer den naechsten Lauf
            bar.props(remove="indeterminate")
            bar.set_text_color("primary")
            bar.props("track-color=grey-3")
            return
        if indeterminate:
            bar.props("indeterminate rounded", remove="stripe reverse query")
        else:
            bar.props(remove="indeterminate")
        bar.set_value(min(1.0, max(0.0, float(value))))
        self._prog_label.set_text(str(text or ""))

    def _apply_progress_result(self, ok):  # v1.23
        if self._prog_box is None or wd.page_gone(self._client) or not self._prog_box.visible:  # v1.23
            return
        bar = self._prog_bar
        bar.props(remove="indeterminate")
        bar.set_text_color("positive" if ok else "negative")
        bar.props("track-color=green-2" if ok else "track-color=red-2")
        if ok:
            bar.set_value(1)

    def _finish_progress_by_result(self):  # v1.23
        result = getattr(self, "last_result", None)
        if result in ("OK", "Error"):
            self.finish_progress(result == "OK")

    def _apply_running(self):  # v1.08
        try:
            if self._btn_cancel is not None:
                self._btn_cancel.set_enabled(self._running)
            if self._btn_close is not None:
                self._btn_close.set_enabled(not self._running)
        except RuntimeError:                           # Browserseite wurde geschlossen/neu geladen
            self._btn_cancel = self._btn_close = None

    def _close_delay_for(self, setting_name, fallback=None):
        """Wert der Auto-Close-Option aus den Programm Einstellungen: 'sofort', '5 Sekunden', ..., 'nie' -> None."""
        if self.ctrl is None:
            return fallback
        try:
            raw = self.ctrl.getConfigData(setting_name)
            if raw is None or raw == "":
                raw = self.ctrl.getConfigData(setting_name + "Idx")
        except Exception:                                  # noqa: BLE001
            raw = None
        if raw is None or raw == "":
            return fallback
        if isinstance(raw, str):
            text = raw.strip()
            if text.lower() in ("sofort", "0"):
                return 0
            if text.lower() in ("5 sekunden", "5"):
                return 5
            if text.lower() in ("10 sekunden", "10"):
                return 10
            if text.lower() in ("30 sekunden", "30"):
                return 30
            if text.lower() in ("nie", "never", "no"):
                return None
            try:
                return max(0, int(float(text)))
            except ValueError:
                return fallback
        try:
            value = int(raw)
        except (TypeError, ValueError):
            return fallback
        if value == 0:
            return 0
        if value == 1:
            return 5
        if value == 2:
            return 10
        if value == 3:
            return 30
        if value == 4:
            return None
        return fallback

    def close_later_if_ok(self, *, on_error=False):
        """Nach einem Befehl: Fenster schliessen, wenn die letzte Ausgabe ein Erfolg war (z. B. Bibliotheken installieren).
        Bei Fehler wird nur dann automatisch geschlossen, wenn in den Einstellungen eine Zeit gesetzt wurde."""
        self.mark_finished()  # v1.17: der Befehl ist fertig: Schliessen sofort aktiv, nicht erst nach der Wartezeit von set_running
        self._finish_progress_by_result()  # v1.23: Fortschrittsleiste gruen oder rot
        if self.last_result == "OK":
            self.close_later(self._close_delay_for("SetupCloseOnSuccess", self.close_delay))
        elif on_error:
            delay = self._close_delay_for("SetupCloseOnError", 30)
            if delay is not None:
                self.close_later(delay)

    def hold_open(self, seconds):  # v1.20
        """Das Fenster bleibt ab jetzt mindestens seconds Sekunden offen (close_later wartet so lange; 'nie' bleibt nie)."""  # v1.20
        self._hold_until = max(self._hold_until, time.monotonic() + max(0, seconds))  # v1.20

    def close_later(self, seconds=None):
        """Nach einem erfolgreichen Lauf: Fenster nach einigen Sekunden schliessen (Zeit zum Lesen)."""
        if seconds is None:
            seconds = self.close_delay
        else:
            seconds = max(0, seconds)
        if seconds is None:
            return
        hold = self._hold_until - time.monotonic()  # v1.20
        if hold > 0:  # v1.20: hold_open: nicht vorher schliessen
            seconds = max(seconds, int(hold + 0.999))  # v1.20
        note = tr('Dieses Fenster schließt sich in {seconds} Sekunden.', seconds=seconds) if seconds > 0 else None
        if note is not None and self._close_note == note and self._close_handle is not None:
            return
        def schedule():
            self._cancel_close()
            if self._dialog is None or not self._dialog.value:        # nicht vorhanden oder schon geschlossen
                return
            if note is not None:
                # if not self.lines or self.lines[-1][0] != note:  # v1.16 (entfallen)
                #     self.lines.append((note, "text-grey-7"))
                #     self._push(note, "text-grey-7")
                with self._lock:  # v1.16
                    if self._screen.last_text() != note:
                        self._screen.write(note + "\n", "text-grey-7")
                self._request_flush()  # v1.16
                self._close_note = note
            else:
                self._close_note = None
            self._close_handle = self._loop.call_later(seconds, self._close_now)
        loop = self._loop or wd._bridge.get("loop")
        if loop is not None:
            self._loop = loop
            loop.call_soon_threadsafe(schedule)

    def _close_now(self):
        self._close_handle = None
        self._close_note = None
        if self._dialog is not None:
            self._dialog.close()

    def _cancel_close(self):
        if self._close_handle is not None:
            self._close_handle.cancel()
            self._close_handle = None
        self._close_note = None

    FLUSH_INTERVAL = 0.1  # v1.15: Sekunden zwischen zwei Aktualisierungen des Fensters
    DRAG_HOLD_MAX = 8.0  # v1.15: laenger werden Meldungen beim Ziehen nicht zurueckgehalten (falls das Loslassen nie ankommt)

    # def _enqueue(self, line, classes):  # v1.15 (entfallen, v1.16): im Ereignis-Thread
    #     self._pending.append((line, classes))
    #     if not self._flush_scheduled:
    #         self._flush_scheduled = True
    #         loop = self._loop or wd._bridge.get("loop")
    #         if loop is None:
    #             self._flush_scheduled = False
    #             return
    #         loop.call_later(self.FLUSH_INTERVAL, self._flush)
    #
    # def _flush(self):  # v1.15: alle gesammelten Zeilen auf einmal anzeigen (entfallen, v1.16 ersetzt durch _sync_view)
    #     pending, self._pending = self._pending, []
    #     for line, classes in pending:
    #         self._push(line, classes)

    def _request_flush(self):  # v1.16: im Ereignis-Thread; die Anzeige wird in FLUSH_INTERVAL aktualisiert (Aenderungen gesammelt)
        if self._flush_scheduled:
            return
        self._flush_scheduled = True
        loop = self._loop or wd._bridge.get("loop")
        if loop is None:
            self._flush_scheduled = False
            return
        loop.call_later(self.FLUSH_INTERVAL, self._flush)

    def _flush(self):  # v1.15: Anzeige aktualisieren, nicht waehrend das Fenster gezogen wird
        self._flush_scheduled = False
        if self._dragging:
            if time.monotonic() - self._drag_since < self.DRAG_HOLD_MAX:
                return                                  # nach dem Loslassen (_on_drag) wird nachgeholt
            self._dragging = False
        self._sync_view()

    def _sync_view(self):  # v1.16: Zeilen im Browser an den Inhalt des Terminal-Emulators angleichen; nur der geaenderte Teil wird neu aufgebaut
        if self._log is None:
            return
        if wd.page_gone(self._client):  # v1.22: Seite des Fensters gibt es nicht mehr: nichts anfassen, show() legt es neu an
            self._log, self._elems, self._view = None, [], []  # v1.22
            return  # v1.22
        from nicegui import ui
        with self._lock:
            rows = self._screen.html_rows()
        n = 0
        limit = min(len(rows), len(self._view))
        while n < limit and self._view[n] == rows[n]:
            n += 1
        if n == len(rows) == len(self._view):
            return
        try:
            for elem in self._elems[n:]:
                elem.delete()
            del self._elems[n:]
            del self._view[n:]
            with self._log:
                for html_row in rows[n:]:
                    self._elems.append(ui.html(html_row, sanitize=False))  # die Zeilen sind nur feste Farben und escapte Texte (web_ansi)
                    self._view.append(html_row)
            self._scroll_down()
        # except RuntimeError:                               # v1.07: Browserseite wurde geschlossen/neu geladen  # v1.17 (entfallen)
        except (RuntimeError, ValueError):                 # v1.07: Browserseite wurde geschlossen/neu geladen; v1.17: ValueError 'list.remove(x): x not in list' bei geloeschtem Client
            self._log = None
            self._elems = []
            self._view = []

    def _scroll_down(self):  # v1.16: wie ui.log: die neuesten Zeilen bleiben sichtbar
        if self._client is None or self._log is None:
            return
        js = ("(function(id){ const e = document.getElementById('ng-' + id) || document.getElementById('c' + id);"
              " if (e) e.scrollTop = e.scrollHeight; })(%d);" % self._log.id)
        try:
            self._client.run_javascript(js)
        except Exception:  # noqa: BLE001
            logger.debug("Log-Fenster: Rollen nicht moeglich", exc_info=True)

    def _on_line_end(self, text, is_error):  # v1.16: eine Zeile ist fertig (Worker-Thread, unter der Sperre). True: Zeile nicht zeigen
        if self._skip_log > 0:  # v1.21: die ersetzte Zeile ist schon protokolliert
            self._skip_log -= 1  # v1.21
            return False  # v1.21
        if is_ide_network_noise(text):  # v1.06: Netzwerkmeldungen der IDE nicht anzeigen und nicht protokollieren
            self._noise_count = getattr(self, "_noise_count", 0) + 1
            if self._noise_count == 1:
                arduino_log.info("Meldungen der ARDUINO IDE zum Netzwerk (JmDNS) werden nicht angezeigt und nicht protokolliert")
            return True
        if text.strip():
            arduino_log.log(logging.WARNING if is_error else logging.INFO, "%s", text.rstrip())
        return False

    def _on_drag(self, e):  # v1.15: Ereignis mll_log_drag des Browsers: Ziehen beginnt (on) oder endet
        try:
            on = bool((e.args or {}).get("on"))
        except Exception:                              # noqa: BLE001
            on = False
        self._dragging = on
        self._drag_since = time.monotonic()
        if not on:
            self._flush()

    # def _push(self, line, classes):  # v1.15 (entfallen, v1.16)
    #     if self._log is not None:
    #         try:  # v1.07
    #             self._log.push(line, classes=classes or None)
    #         except RuntimeError:
    #             self._log = None  # v1.07

    def _on_loop(self, fn):
        loop = self._loop or wd._bridge.get("loop")
        if loop is None:
            return
        loop.call_soon_threadsafe(fn)

    def _terminate(self):
        try:  # v1.10: laufender ESP32-Build oder -Upload?
            from headless import headless_esp32_ota as _ota  # v1.10
            if _ota.cancel_running():  # v1.10
                logger.info("ESP32-Build/Upload wird abgebrochen")  # v1.10
                return  # v1.10
        except Exception:  # noqa: BLE001  # v1.10
            logger.debug("cancel_running nicht verfuegbar", exc_info=True)  # v1.10
        cb = getattr(self.ctrl, "bindings", {}).get("Control-c")
        if cb:
            cb()
        else:
            logger.info("Kein laufender Vorgang zum Abbrechen")


class NullFrame:
    """Ersatz fuer Tk-Seiten, die es im Web nicht gibt (alle Aufrufe sind No-Ops)."""
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return lambda *a, **k: None
