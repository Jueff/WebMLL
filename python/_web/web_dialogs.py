# Datei-Version: 1.28 (2026-12-30) - web_dialogs.py
# ----------------------------------------------------------------------------------------------
# Name:           web_dialogs.py
# Path:           _web/web_dialogs.py
# Version:        1.28
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.28  2026-12-30  Issue 537 (8.2): Angaben, die der eigene Vorgang nicht kennt, kommen aus dem gemeinsamen Bezug. Zeilen mit '# v1.28'
#   1.27  2026-12-27  busy_window: Wartefenster als with-Block, ohne Seite oder bei einem Fehler läuft die Aktion ohne Anzeige weiter. Es wartet nicht auf die Oberfläche (show_busy mit wait=False), sonst könnten sich Prüfung und Oberfläche gegenseitig blockieren. Zeilen mit '# v1.27'
#   1.26  2026-12-28  Issue 428: Bezug für Dialoge je Vorgang (set_bridge, clear_bridge), Dialoge erscheinen immer im Fenster ihres Vorgangs. Zeilen mit '# v1.26'
#   1.25  2026-12-24  Version 6.65 (Issue 241, Schritt C): die Fenster des geführten Dialogs stehen je in einer Datei in _web/forms/ (install_forms entfällt). Neu: pre_line; call_in_loop liefert ohne Browser das Standardergebnis
#   1.24  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.23  2026-12-24  Meldungen, Eingaben und Dateidialoge sind fest verbunden (Issue 241, Schritt B): install(), install_filedialogs() und redirect_messagebox() entfallen, kein Rueckfall mehr auf Tk. Ohne Browser: Standardergebnis, Protokoll, beim Start vormerken (no_browser_msgbox). Zeilen mit '# v1.23'
#   1.22  2026-12-23  Neu dialogs_waiting(): Zahl der Dialoge, auf deren Antwort ein Arbeitsthread gerade wartet (Hinweis 'Bitte warten' im Timeline Editor tritt solange zurueck, web_pattgen 1.29). Zeilen mit # v1.22
#   1.21  2026-12-21  Download- und Upload-Ordner (mll_dl_, mll_up_) liegen im aufgeräumten Temp-Ordner des Programmlaufs (headless_tempdir) statt je Vorgang unter dem Temp-Ordner des Systems. Zeilen mit # v1.21
#   1.20  2026-12-17  Neu: notify(text, type, seconds) zeigt aus dem Worker-Thread eine Meldung am Bildschirmrand, die nach einigen Sekunden verschwindet (schnelles Update: 'Schon übertragen'). Zeilen mit # v1.20
#   1.19  2026-12-14  Neu: web_msgbox_scroll (X02.MsgBoxScroll): Meldung mit rollbarem Text fuer lange Listen (Fehlerliste beim Kompilieren, M08_ARDUINO 1.49). Zeilen mit # v1.19
#   1.18  2026-12-02  Neu: update_busy(handle, text) aendert den Text des Hinweisfensters von show_busy waehrend die Aktion laeuft (Fortschrittsanzeige beim Importieren v. altem Prog.). Zeilen mit # v1.18
#   1.17  2026-11-30  Seiten waehlen: Knoepfe Alle auswaehlen / Keine auswaehlen statt des Hakens 'Daten aus allen Seiten uebernehmen' (Wunsch aus dem Forum). Zeilen mit '# v1.17'
#   1.16  2026-11-30  Neu: web_select_sheets (Dialog Seiten waehlen mit 'Daten aus allen Seiten uebernehmen', fuer MLL_PGF speichern). Zeilen mit '# v1.16'
#   1.15  2026-11-25  Nach dem Dialog Typ (DCC und Selectrix) bekommt die Tabelle den Tastaturfokus zurueck (refocus_grid), damit man ohne Mausklick weitertippen kann. Zeilen mit '# v1.15'
#   1.14  2026-11-24  Anzeigename MobaLedLib Studio statt webMobaLedLib in Texten der Oberflaeche. Zeilen mit '# v5.09'
#   1.13  2026-11-24  web_msgbox_labelled(..., extra={Rueckgabewert: Text}): zusaetzlicher Knopf direkt nach dem ersten (Ja, alle beim Laden einer PGF-Datei mit mehreren Seiten)
#   1.05  2026-10-17  redirect_messagebox(): tkinter.messagebox im Browser anzeigen (Patterngenerator); davor bis 1.04 nicht erfasst
#   1.06  2026-10-20  Web-Formular fuer UserForm_ConfirmLicense (LNet Lizenzbestimmungen): vorher Fehler 'HeadlessAppController' object has no attribute 'wait_window'
#   1.07  2026-10-28  open_url: Adresse in einem neuen Tab des Webbrowsers oeffnen
#   1.08  2026-10-28  show_busy und hide_busy: Hinweisfenster mit Drehzeichen fuer lange Aktionen
#   1.09  2026-11-01  color_input: Farbwahl geht rechts neben dem Pipettenknopf auf, nicht ueber den Knoepfen OK und Abbrechen
#   1.10  2026-11-14  Beschriftete Knoepfe (web_msgbox_labelled, X02.MsgBoxLabelled): Suchen/Weiter/Abbrechen statt Ja/Nein/Abbrechen; Abbrechen steht immer rechts (CSS in web_layout)
#   1.12  2026-11-22  color_input: das Eingabefeld zeigt die Farbe als Hintergrund (Tabelle faerben), Schrift schwarz oder weiss je nach Helligkeit
#   1.11  2026-11-21  Vorschlagsname beim Speichern unter ohne initialfile: fuer .json MobaLedLib_<Jahr.Monat.Tag_Std.Min.Sek> (Datum und Uhrzeit)
# ----------------------------------------------------------------------------------------------
"""Web-Dialoge fuer MsgBox und InputBox (NiceGUI) mit Bruecke aus dem Worker-Thread.

Prinzip: Die Makros (uebersetzter VBA-Code) laufen in einem Worker-Thread. Ruft dort Code
MsgBox/InputBox auf, wird der Dialog im Browser angezeigt, und der Worker-Thread wartet
(blockierend, wie in Excel), bis der Anwender geantwortet hat. Im Hauptthread (Event-Loop)
darf nie blockiert werden; dort (und beim Programmstart, wenn noch kein Browser verbunden ist) gilt das
Standardergebnis (Abbrechen/Nein), die Meldung steht im Protokoll und erscheint beim ersten Verbinden (headless_startup).

X02.MsgBox, X02.MsgBoxLabelled, X02.MsgBoxScroll, X02.Shell und G00.InputBox sind fest mit den Funktionen dieses Moduls verbunden.
Pro Befehl:  web_dialogs.set_bridge(loop, client) vor dem Start des Worker-Threads,
             web_dialogs.clear_bridge() danach.
"""
from __future__ import annotations

import asyncio
import concurrent.futures  # v1.27
import contextlib  # v1.27
import contextvars  # v1.26
import functools  # v1.26
import logging
import threading

logger = logging.getLogger(__name__)

# VBA-Konstanten (Standardwerte)
vbOKOnly, vbOKCancel, vbAbortRetryIgnore, vbYesNoCancel, vbYesNo, vbRetryCancel = 0, 1, 2, 3, 4, 5
vbCritical, vbQuestion, vbExclamation, vbInformation = 16, 32, 48, 64
vbOK, vbCancel, vbAbort, vbRetry, vbIgnore, vbYes, vbNo = 1, 2, 3, 4, 5, 6, 7

BUTTONS = {
    vbOKOnly: [("OK", vbOK)],
    vbOKCancel: [("OK", vbOK), ("Abbrechen", vbCancel)],
    vbAbortRetryIgnore: [("Abbruch", vbAbort), ("Wiederholen", vbRetry), ("Ignorieren", vbIgnore)],
    vbYesNoCancel: [("Ja", vbYes), ("Nein", vbNo), ("Abbrechen", vbCancel)],
    vbYesNo: [("Ja", vbYes), ("Nein", vbNo)],
    vbRetryCancel: [("Wiederholen", vbRetry), ("Abbrechen", vbCancel)],
}
ICONS = {vbCritical: ("error", "negative"), vbQuestion: ("help", "primary"),
         vbExclamation: ("warning", "warning"), vbInformation: ("info", "primary")}

DIALOG_TIMEOUT = 3600          # Sekunden; danach gilt der Dialog als abgebrochen

# _bridge: dict = {"loop": None, "client": None}  # v1.26 (entfallen)
_own_bridge: contextvars.ContextVar = contextvars.ContextVar("mll_dialog_bridge", default=None)      # Bezug des eigenen Vorgangs  # v1.26
_bridges: list = []                                       # Bezüge aller laufenden Vorgänge, der neueste zuletzt  # v1.26


class _Bridge(dict):  # v1.26
    """Bezug zum Browserfenster: der des eigenen Vorgangs, in Threads ohne eigenen Bezug der zuletzt gesetzte"""  # v1.26

    def __getitem__(self, key):  # v1.26
        own = _own_bridge.get()  # v1.26
        return own[key] if own is not None else dict.__getitem__(self, key)  # v1.26

    def get(self, key, default=None):  # v1.26
        own = _own_bridge.get()  # v1.26
        # return own.get(key, default) if own is not None else dict.get(self, key, default)  # v1.26  # v1.28 (entfallen)
        return own.get(key, default) if own is not None and key in own else dict.get(self, key, default)  # v1.26  # v1.28


_bridge = _Bridge(loop=None, client=None)  # v1.26

# Fenster am unteren Rand (seamless, position=bottom) werden vom Rand abgehoben: Auf manchen Systemen verdeckt die Taskleiste von Windows die untere Kante
# des Browserfensters (auch im Vollbild), und das Fenster sah aus, als gehe es unten weiter. Etwa 3 rem plus 2 % der Fensterhoehe.
BOTTOM_LIFT = "margin-bottom: calc(3rem + 2vh)"


def hotkeys(labels: list[str]) -> list[str]:
    """Tastenkuerzel je Knopf: Anfangsbuchstabe, bei Doppelungen der naechste freie Buchstabe."""
    used: set[str] = set()
    keys = []
    for label in labels:
        key = ""
        for ch in label:
            if ch.isalpha() and ch.upper() not in used:
                key = ch.upper()
                break
        used.add(key)
        keys.append(key)
    return keys


def buttons_for(msg_type: int):
    return BUTTONS.get(msg_type & 7, BUTTONS[vbOKOnly])


def icon_for(msg_type: int):
    return ICONS.get(msg_type & 0x70)


def clean_text(text) -> str:
    """VBA-Zeilenumbrueche (vbCr, vbCrLf) in normale umwandeln."""
    return str(text if text is not None else "").replace("\r\n", "\n").replace("\r", "\n")


def default_result(msg_type: int) -> int:
    """Ergebnis, wenn der Dialog nicht beantwortet werden konnte (wie Abbrechen/Nein)."""
    codes = [c for _, c in buttons_for(msg_type)]
    for wanted in (vbCancel, vbNo, vbOK):
        if wanted in codes:
            return wanted
    return codes[-1]


# --------------------------------------------------------------------------- Bruecke
def set_bridge(loop, client):
    # _bridge["loop"], _bridge["client"] = loop, client  # v1.26 (entfallen)
    """Bezug für den Vorgang, der jetzt beginnt. Den Worker mit in_own_context starten, danach clear_bridge mit der Rückgabe aufrufen."""  # v1.26
    own = {"loop": loop, "client": client}  # v1.26
    _bridges.append(own)  # v1.26
    _own_bridge.set(own)  # v1.26
    _bridge.update(own)  # v1.26
    return own  # v1.26


# def clear_bridge():  # v1.26 (entfallen)
    # _bridge["loop"] = _bridge["client"] = None  # v1.26 (entfallen)
def clear_bridge(own=None):  # v1.26
    """Bezug eines Vorgangs entfernen, die Bezüge anderer Vorgänge bleiben. Ohne Angabe: der des eigenen Vorgangs"""  # v1.26
    own = own if own is not None else _own_bridge.get()  # v1.26
    _bridges[:] = [b for b in _bridges if b is not own]  # v1.26
    if _own_bridge.get() is own:  # v1.26
        _own_bridge.set(None)  # v1.26
    _bridge.update(_bridges[-1] if _bridges else {"loop": None, "client": None})  # v1.26


def in_own_context(fn):  # v1.26
    """fn so verpacken, dass der Bezug dieses Vorgangs auch im Worker-Thread gilt (run.io_bound gibt ihn nicht weiter)"""  # v1.26
    return functools.partial(contextvars.copy_context().run, fn)  # v1.26


def bridge_usable() -> bool:
    return _bridge["loop"] is not None and threading.current_thread() is not threading.main_thread()


def page_gone(client=None) -> bool:
    """True, wenn die Seite (der Client) schon geloescht ist: neu geladen, Reiter geschlossen, Browser eingeschlafen"""
    client = client if client is not None else _bridge.get("client")
    return bool(getattr(client, "_deleted", False))


def color_input(ui, **kwargs):  # v1.09
    """ui.color_input mit einer Farbwahl, die RECHTS neben dem Pipettenknopf aufgeht und nicht darunter: darunter lag sie ueber den Knoepfen OK und Abbrechen des Fensters
    (man musste erst irgendwo hinklicken, damit sie wieder verschwand). Die Farbwahl ist das Menue der Eingabe (color_input.picker); gibt es es in einer anderen Fassung von
    NiceGUI nicht, bleibt alles wie in NiceGUI."""
    entry = ui.color_input(**kwargs)  # v1.09
    picker = getattr(entry, "picker", None)  # v1.09
    if picker is not None and hasattr(picker, "props"):  # v1.09
        picker.props('anchor="top right" self="top left"')  # v1.09

    def _paint(value):  # v1.12: Feld in der Farbe einfaerben (ungueltiger Wert: Standard)
        import re as _re  # v1.12
        text = str(value or "").strip()  # v1.12
        if _re.fullmatch(r"#[0-9a-fA-F]{3}", text):  # v1.12
            text = "#" + "".join(c * 2 for c in text[1:])  # v1.12
        if not _re.fullmatch(r"#[0-9a-fA-F]{6}", text):  # v1.12
            entry.props('input-style=""')  # v1.12
            return  # v1.12
        red, green, blue = (int(text[i:i + 2], 16) for i in (1, 3, 5))  # v1.12
        fg = "#000000" if (0.299 * red + 0.587 * green + 0.114 * blue) > 150 else "#ffffff"  # v1.12
        entry.props(f'input-style="background-color: {text}; color: {fg}; padding-left: 6px"')  # v1.12
    try:  # v1.12
        _paint(entry.value)  # v1.12
        entry.on_value_change(lambda e: _paint(e.value))  # v1.12
    except Exception:                                   # noqa: BLE001  # v1.12
        logger.debug("color_input: Farbe nicht angezeigt", exc_info=True)  # v1.12
    return entry  # v1.09


def refocus_grid(delays=(300, 700, 1300)) -> None:  # v1.15
    """Nach einem Dialog der Tabelle den Tastaturfokus zurueckgeben (Zelle, die der Anwender zuletzt selbst angesteuert hat, nicht die vom Server gesetzte Auswahl). Aus dem Event-Loop, im Kontext des Clients.
    Drei Versuche (nach dem Ausblenden des Dialogs und nach dem Neuzeichnen der Tabelle, das den Fokus erneut verlieren kann); window.mllRefocus tut nichts, wenn ein Dialog offen ist oder der Fokus schon in der Tabelle oder in einem Eingabefeld liegt."""  # v1.15
    try:  # v1.15
        from nicegui import ui  # v1.15
        for delay in delays:  # v1.15
            ui.run_javascript("setTimeout(() => { if (window.mllRefocus) window.mllRefocus(); }, %d);" % delay)  # v1.15
    except Exception:                                   # noqa: BLE001  # v1.15
        logger.debug("Fokus der Tabelle nicht zurueckgegeben", exc_info=True)  # v1.15


def safe_delete(element) -> None:
    """Dialog (oder anderes Element) entfernen. Ist die Seite inzwischen weg, ist er schon fort: dann ohne Warnung und Fehler. Ohne diesen
    Schutz meldet NiceGUI "Client has been deleted but is still being used", und delete() wirft ValueError (list.remove(x))."""
    try:
        if page_gone(getattr(element, "client", None)):
            return
        element.delete()
    except Exception:                                   # noqa: BLE001
        logger.debug("Element nicht entfernt (Seite weg?)", exc_info=True)


# def show_busy(text, title=""):  # v1.08  # v1.27 (entfallen)
def show_busy(text, title="", wait=True):  # v1.27
    """Hinweisfenster mit Drehzeichen und ohne Knopf, solange eine lange Aktion laeuft (zum Beispiel git installieren); nur aus dem Worker-Thread.
    Rueckgabe: ein Handle fuer hide_busy, None wenn es keine Seite gibt.
    wait False: nicht auf die Oberfläche warten (der Aufrufer hält vielleicht eine Sperre, auf die sie wartet)."""
    async def _go():  # v1.08
        from nicegui import ui  # v1.08
        with _bridge["client"]:  # v1.08
            with ui.dialog().props("persistent") as dlg, ui.card().classes("min-w-[380px] max-w-[640px]"):  # v1.08
                with ui.row().classes("items-center no-wrap"):  # v1.08
                    ui.spinner(size="lg")  # v1.08
                    ui.label(clean_text(title) or "MobaLedLib Studio").classes("text-h6")  # v1.08  # v5.09
                dlg.busy_label = ui.label(clean_text(text)).style("white-space: pre-line")  # v1.18: Beschriftung merken, update_busy aendert sie
            dlg.open()  # v1.08
        return dlg  # v1.08
    if not _bridge.get("loop") or not _bridge.get("client"):  # v1.08
        return None  # v1.08
    if not wait:  # v1.27
        return asyncio.run_coroutine_threadsafe(_go(), _bridge["loop"])  # v1.27
    return call_in_loop(_go, default=None)  # v1.08


@contextlib.contextmanager  # v1.27
def busy_window(text, title=""):  # v1.27
    """show_busy als with-Block: aus jedem Thread aufrufbar, ohne Seite ohne Anzeige; eine fehlende Anzeige bricht die Aktion nie ab"""
    handle = None  # v1.27
    try:  # v1.27
        if bridge_usable():  # v1.27
            handle = show_busy(text, title, False)  # v1.27: ohne Warten, die Prüfung läuft auch unter der Verbindungssperre
    except Exception:  # noqa: BLE001  # v1.27
        logger.debug("Wartefenster nicht gezeigt", exc_info=True)  # v1.27
    try:  # v1.27
        yield handle  # v1.27
    finally:  # v1.27
        try:  # v1.27
            hide_busy(handle)  # v1.27
        except Exception:  # noqa: BLE001  # v1.27
            logger.debug("Wartefenster nicht geschlossen", exc_info=True)  # v1.27


def update_busy(handle, text) -> None:  # v1.18
    """Den Text des Hinweisfensters von show_busy aendern (zum Beispiel: welche Seite gerade bearbeitet wird); nur aus dem Worker-Thread, handle None: nichts tun."""  # v1.18
    if handle is None:  # v1.18
        return  # v1.18

    async def _set():  # v1.18
        label = getattr(handle, "busy_label", None)  # v1.18
        if label is not None:  # v1.18
            label.set_text(clean_text(text))  # v1.18
    try:  # v1.18
        call_in_loop(_set)  # v1.18
    except Exception:  # noqa: BLE001  # v1.18: eine fehlende Anzeige darf die Aktion nie abbrechen
        logger.exception("update_busy")  # v1.18


def hide_busy(handle) -> None:  # v1.08
    """Das Hinweisfenster von show_busy schliessen (handle None: nichts tun)."""  # v1.08
    if handle is None:  # v1.08
        return  # v1.08

    if isinstance(handle, concurrent.futures.Future):  # v1.27: von show_busy(wait=False), ebenfalls ohne Warten schließen
        async def _close_opened():  # v1.27
            try:  # v1.27
                dlg = await asyncio.wrap_future(handle)  # v1.27: das Öffnen ist vielleicht noch nicht fertig
                dlg.close()  # v1.27
                safe_delete(dlg)  # v1.27
            except Exception:  # noqa: BLE001  # v1.27
                logger.debug("Wartefenster nicht geschlossen", exc_info=True)  # v1.27
        asyncio.run_coroutine_threadsafe(_close_opened(), _bridge["loop"])  # v1.27
        return  # v1.27

    async def _close():  # v1.08
        handle.close()  # v1.08
        safe_delete(handle)  # v1.08
    call_in_loop(_close)  # v1.08


def notify(text, type="info", seconds=10) -> bool:  # v1.20
    """Meldung am Bildschirmrand, die nach seconds Sekunden verschwindet (nur aus dem Worker-Thread, ohne Warten). True, wenn der Browser sie bekam."""  # v1.20
    async def _go():  # v1.20
        from nicegui import ui  # v1.20
        with _bridge["client"]:  # v1.20
            ui.notify(clean_text(text), type=type, timeout=int(seconds * 1000), multi_line=True, close_button="OK", position="center")  # v1.20
        return True  # v1.20
    if not _bridge.get("loop") or not _bridge.get("client"):  # v1.20
        return False  # v1.20
    try:  # v1.20
        return bool(call_in_loop(_go, default=False))  # v1.20
    except Exception:  # noqa: BLE001  # v1.20: eine fehlende Meldung darf den Vorgang nie abbrechen
        logger.debug("notify", exc_info=True)  # v1.20
        return False  # v1.20


def open_url(url) -> bool:  # v1.07
    """Adresse in einem neuen Tab des Webbrowsers oeffnen (nur aus dem Worker-Thread). True, wenn der Browser den Auftrag bekam."""  # v1.07
    async def _go():  # v1.07
        from nicegui import ui  # v1.07
        with _bridge["client"]:  # v1.07
            ui.navigate.to(url, new_tab=True)  # v1.07
        return True  # v1.07
    if not _bridge.get("loop") or not _bridge.get("client"):  # v1.07
        return False  # v1.07
    return bool(call_in_loop(_go, default=False))  # v1.07


_waiting = [0]  # v1.22
_waiting_lock = threading.Lock()  # v1.22


def dialogs_waiting() -> int:  # v1.22
    """Zahl der Dialoge, auf deren Antwort ein Arbeitsthread gerade wartet"""
    return _waiting[0]


def call_in_loop(coro_func, *args, default=None):
    """Nur aus dem Worker-Thread: Coroutine im Event-Loop ausfuehren und auf das Ergebnis warten. Ohne Browser gilt default (Abbruch)."""
    if not bridge_usable():
        logger.warning("Fenster %s.%s: kein Browser verbunden, gilt als Abbruch", getattr(coro_func, "__module__", ""), getattr(coro_func, "__name__", coro_func))
        return default
    with _waiting_lock:  # v1.22
        _waiting[0] += 1
    try:  # v1.22
        return _call_in_loop(coro_func, *args, default=default)
    finally:  # v1.22
        with _waiting_lock:
            _waiting[0] -= 1


def _call_in_loop(coro_func, *args, default=None):  # v1.22: bisher call_in_loop
    fut = asyncio.run_coroutine_threadsafe(coro_func(*args), _bridge["loop"])
    try:
        return fut.result(timeout=DIALOG_TIMEOUT)
    except Exception:                                   # noqa: BLE001  (Timeout, Browser weg ...)
        if page_gone():
            logger.info("Die Seite ist nicht mehr vorhanden: Dialog nicht beantwortet, Standardergebnis")
        else:
            logger.exception("Dialog nicht beantwortet, verwende Standardergebnis")
        fut.cancel()
        return default


# --------------------------------------------------------------------------- Dialoge (Event-Loop)
async def _msgbox_async(prompt, msg_type, title, labels=None, extra=None):  # v1.13 (extra)
    from nicegui import ui
    client = _bridge["client"]
    with client:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("min-w-[380px] max-w-[640px]"):
            with ui.row().classes("items-center"):
                icon = icon_for(msg_type)
                if icon:
                    ui.icon(icon[0], color=icon[1]).classes("text-3xl")
                ui.label(clean_text(title) or "MobaLedLib Studio").classes("text-h6")  # v5.09
            ui.label(clean_text(prompt)).style("white-space: pre-line")
            with ui.row().classes("justify-end w-full"):
                btns = buttons_for(msg_type)
                if labels:  # v1.10: eigene Beschriftung je Rueckgabewert
                    btns = [(labels.get(c, lab), c) for lab, c in btns]  # v1.10
                if extra:  # v1.13: zusaetzliche Knoepfe direkt nach dem ersten
                    btns = btns[:1] + [(lab, c) for c, lab in extra.items()] + btns[1:]  # v1.13
                codes = [c for _, c in btns]
                cancel_code = (vbCancel if vbCancel in codes else vbOK if codes == [vbOK]
                               else vbNo if vbNo in codes else None)
                keys = hotkeys([lab for lab, _ in btns]) if len(btns) > 1 else [""] * len(btns)
                for (label, code), key in zip(btns, keys):
                    # bei mehreren Knoepfen den Kuerzel-Buchstaben anzeigen: "Nein (N)"
                    b = ui.button(f"{label} ({key})" if key else label, on_click=lambda c=code: dlg.submit(c))
                    if key:
                        b.props(f"data-key={key}")
                    if code == codes[0]:
                        b.classes("mll-default")            # Enter
                    if code == cancel_code:
                        b.classes("mll-cancel")             # Esc
        result = await dlg
        safe_delete(dlg)
    return result


async def _inputbox_async(message, title, default):
    from nicegui import ui
    client = _bridge["client"]
    with client:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("min-w-[380px] max-w-[640px]"):
            ui.label(clean_text(title) or "MobaLedLib Studio").classes("text-h6")  # v5.09
            ui.label(clean_text(message)).style("white-space: pre-line")
            entry = ui.input(value=str(default if default is not None else "")).props("autofocus").classes("w-full")
            entry.on("keydown.enter", lambda: dlg.submit(entry.value))
            with ui.row().classes("justify-end w-full"):
                ui.button("OK", on_click=lambda: dlg.submit(entry.value)).classes("mll-default")
                ui.button("Abbrechen", on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
        result = await dlg
        safe_delete(dlg)
    return result


# --------------------------------------------------------------------------- Ersatzfunktionen
def _log_msgbox(message, title):
    """Diagnose: Text der Meldung und die aufrufenden Funktionen ins Protokoll (wo kommt eine Meldung her?)"""
    try:
        import os
        import traceback
        frames = [f"{os.path.basename(f.filename)}:{f.name}" for f in traceback.extract_stack(limit=9)[:-2]]
        logger.info("MsgBox '%s': %s | aufgerufen von: %s", title, str(message).replace("\n", " ")[:200], " > ".join(frames[-5:]))
    except Exception:                                      # noqa: BLE001
        pass


def no_browser_msgbox(message, msg_type=vbOKOnly, title="") -> int:  # v1.23
    """Meldung ohne Browser: ins Protokoll, beim Programmstart zusaetzlich vormerken (headless_startup zeigt sie beim ersten Verbinden)."""
    from headless import headless_startup
    kind = "askyesno" if len(buttons_for(msg_type)) > 1 else "showinfo"
    logger.warning("Meldung ohne Browser (%s): %s - %s", kind, title, message)
    headless_startup.record_message(kind, title, message)
    return default_result(msg_type)


def web_msgbox(ErrorMessage, msg_type=vbOKOnly, ErrorTitle=""):
    _log_msgbox(ErrorMessage, ErrorTitle)
    if bridge_usable():
        return call_in_loop(_msgbox_async, ErrorMessage, msg_type, ErrorTitle, default=default_result(msg_type))
    return no_browser_msgbox(ErrorMessage, msg_type, ErrorTitle)


def web_msgbox_labelled(ErrorMessage, msg_type=vbOKOnly, ErrorTitle="", labels=None, extra=None):  # v1.13 (extra)
    """Wie MsgBox, aber mit eigener Beschriftung der Knoepfe: labels = {Rueckgabewert: Text}, z.B. {vbYes: "Suchen", vbNo: "Weiter"}.
    Rueckgabewerte und Reihenfolge bleiben die der VBA-Knopfart (bestaetigen links, Abbrechen rechts)."""
    _log_msgbox(ErrorMessage, ErrorTitle)
    if bridge_usable():
        return call_in_loop(_msgbox_async, ErrorMessage, msg_type, ErrorTitle, labels, extra, default=default_result(msg_type))  # v1.13
    return no_browser_msgbox(ErrorMessage, msg_type, ErrorTitle)


async def _msgbox_scroll_async(prompt, msg_type, title):  # v1.19
    from nicegui import ui  # v1.19
    client = _bridge["client"]  # v1.19
    with client:  # v1.19
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[900px] max-w-[96vw]"):  # v1.19
            with ui.row().classes("items-center"):  # v1.19
                icon = icon_for(msg_type)  # v1.19
                if icon:  # v1.19
                    ui.icon(icon[0], color=icon[1]).classes("text-3xl")  # v1.19
                ui.label(clean_text(title) or "MobaLedLib Studio").classes("text-h6")  # v1.19
            with ui.scroll_area().classes("w-full").style("height: 50vh"):  # v1.19: lange Texte rollen
                ui.label(clean_text(prompt)).style("white-space: pre-wrap; font-family: monospace; font-size: 12px")  # v1.19
            with ui.row().classes("justify-end w-full"):  # v1.19
                ui.button("Schließen", on_click=lambda: dlg.submit(vbOK)).classes("mll-default mll-cancel")  # v1.19
        result = await dlg  # v1.19
        safe_delete(dlg)  # v1.19
    return result  # v1.19


def web_msgbox_scroll(ErrorMessage, msg_type=vbOKOnly, ErrorTitle=""):  # v1.19
    """Wie MsgBox mit einem Knopf, aber der Text rollt (lange Listen)."""  # v1.19
    _log_msgbox(ErrorMessage, ErrorTitle)  # v1.19
    if bridge_usable():  # v1.19
        return call_in_loop(_msgbox_scroll_async, ErrorMessage, msg_type, ErrorTitle, default=vbOK)  # v1.19
    return no_browser_msgbox(ErrorMessage, msg_type, ErrorTitle)  # v1.19


def web_inputbox(Message, Title="", Default=""):
    """VBA-InputBox: liefert den Text, bei Abbrechen einen leeren String."""
    if bridge_usable():
        res = call_in_loop(_inputbox_async, Message, Title, Default, default=None)
        return "" if res is None else str(res)
    no_browser_msgbox(Message, vbOKCancel, Title)  # v1.23
    return ""  # v1.23: wie Abbrechen


async def _link_async(url):
    from nicegui import ui
    with _bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):
            ui.label("Link öffnen").classes("text-h6")
            ui.label("Die Funktion möchte diese Seite öffnen:")
            ui.link(url, url, new_tab=True).on("click", lambda: dlg.submit(True))       # der Link oeffnet sich im neuen Reiter, der Dialog schliesst sich
            with ui.row().classes("justify-end w-full"):
                ui.button("Schließen", on_click=lambda: dlg.submit(True)).classes("mll-default mll-cancel")
        await dlg
        safe_delete(dlg)


def web_shell(*args, **kwargs):
    """Shell("Explorer \"http://...\"") soll die Seite im Browser des Anwenders oeffnen, nicht auf dem Server."""
    import re
    cmd = str(args[0]) if args else ""
    m = re.search(r'https?://[^"\s]+', cmd)
    if bridge_usable() and m:
        call_in_loop(_link_async, m.group(0), default=None)
        return 0
    import subprocess  # v1.23
    subprocess.run(cmd, shell=True)  # v1.23
    return None  # v1.23


# ---------------------------------------------------------------------------- Fenster aus _web/forms
def pre_line(label):
    return label.style("white-space: pre-line")


# =========================================================================== Dateidialoge (Download/Upload)
# Dateidialoge (X02.Application.GetOpenFilename, GetSaveAsFilename, ...):
#   Laden:      Upload-Dialog im Browser; die Datei landet in einem temporaeren Ordner auf dem Server, ihr Pfad
#               wird zurueckgegeben.
#   Speichern:  ein temporaerer Pfad wird zurueckgegeben; nach dem Befehl wird die Datei per Download an den
#               Browser geschickt (take_downloads() in webmobaledlib.py).
import os
# import tempfile  # v1.21 (entfallen)
import time  # v1.11

from headless import headless_tempdir  # v1.21

_downloads: list[tuple[str, str]] = []


def take_downloads() -> list[tuple[str, str]]:
    out = list(_downloads)
    _downloads.clear()
    return out


def _accept_from_filetypes(filetypes) -> str:
    exts = []
    for _label, pattern in (filetypes or []):
        for p in str(pattern).split():
            if p.startswith("*.") and p != "*.*":
                exts.append(p[1:])
    return ",".join(exts)


async def _read_upload(e):
    """Name und Inhalt eines Uploads (NiceGUI 2: e.content, NiceGUI 3: e.file)."""
    content = getattr(e, "content", None)
    if content is not None:
        return getattr(e, "name", "upload"), content.read()
    f = getattr(e, "file", None)
    return getattr(f, "name", "upload"), await f.read()


async def _upload_async(title, accept):
    from nicegui import ui
    with _bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):
            ui.label(title or "Datei auswählen").classes("text-h6")

            async def on_upload(e):
                name, data = await _read_upload(e)
#                 folder = tempfile.mkdtemp(prefix="mll_up_")  # v1.21 (entfallen)
                folder = headless_tempdir.new_folder("mll_up_")  # v1.21
                path = os.path.join(folder, os.path.basename(str(name)) or "upload")
                with open(path, "wb") as fh:
                    fh.write(data if isinstance(data, (bytes, bytearray)) else str(data).encode("utf-8"))
                dlg.submit(path)
            up = ui.upload(on_upload=on_upload, auto_upload=True, max_files=1,
                           label="Datei hierher ziehen oder zum Auswählen klicken").classes("w-full")
            if accept:
                up.props(f'accept="{accept}"')
            with ui.row().classes("justify-end w-full"):
                ui.button("Abbrechen", on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
        res = await dlg
        safe_delete(dlg)
    return res


# v1.16: Seiten waehlen (MLL_PGF speichern): wie der Excel Dialog. Rueckgabe: Liste der gewaehlten Seitennamen oder None (Abbrechen)
async def _select_sheets_async(title, names, preselected):  # v1.16
    from nicegui import ui  # v1.16
    with _bridge["client"]:  # v1.16
        with ui.dialog().props("persistent") as dlg, ui.card().classes("min-w-[380px] max-w-[640px]").style("max-height: 96vh; display: flex; flex-direction: column; flex-wrap: nowrap"):  # v1.16
            ui.label(clean_text(title) or "MobaLedLib Studio").classes("text-h6")  # v1.16
            ui.label("Bitte die Seiten wählen, deren Daten gespeichert werden sollen.").classes("text-grey-8")  # v1.16
            boxes = {}  # v1.16
            # (v1.17 entfallen: Haken 'Daten aus allen Seiten uebernehmen' mit on_all/on_one, ersetzt durch die Knoepfe Alle/Keine auswaehlen)
            def set_all(val):  # v1.17: setzt nur die Haken, der Anwender kann danach einzelne wieder aendern
                for b in boxes.values():  # v1.17
                    b.set_value(val)  # v1.17

            with ui.row().classes("gap-2"):  # v1.17
                ui.button("Alle auswählen", on_click=lambda: set_all(True)).props("outline dense")  # v1.17
                ui.button("Keine auswählen", on_click=lambda: set_all(False)).props("outline dense")  # v1.17
            with ui.column().classes("w-full gap-0").style("overflow-y: auto; flex: 1 1 auto; min-height: 0; flex-wrap: nowrap; max-height: 50vh"):  # v1.16
                for n in names:  # v1.16
                    boxes[n] = ui.checkbox(n, value=n in preselected)  # v1.17

            def ok():  # v1.16
                chosen = [n for n in names if boxes[n].value]  # v1.16
                if not chosen:  # v1.16
                    ui.notify("Bitte mindestens eine Seite wählen.", type="warning")  # v1.16
                    return  # v1.16
                dlg.submit(chosen)  # v1.16
            with ui.row().classes("justify-end w-full").style("flex: 0 0 auto"):  # v1.16
                ui.button("OK", on_click=ok).classes("mll-default")  # v1.16
                ui.button("Abbrechen", on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")  # v1.16
        res = await dlg  # v1.16
        safe_delete(dlg)  # v1.16
    return res  # v1.16


def web_select_sheets(title, names, preselected):  # v1.16
    """Nur aus dem Worker-Thread. Rueckgabe: Liste der Seitennamen, None (Abbrechen) oder False, wenn kein Browser da ist (dann gilt die bisherige Auswahl)."""  # v1.16
    if not bridge_usable():  # v1.16
        return False  # v1.16
    return call_in_loop(_select_sheets_async, title, list(names), list(preselected), default=None)  # v1.16


def web_askopenfilename(*args, **kwargs):
    if not bridge_usable():
        logger.warning("Datei auswaehlen: kein Browser verbunden")  # v1.23
        return ""  # v1.23
    path = call_in_loop(_upload_async, kwargs.get("title"), _accept_from_filetypes(kwargs.get("filetypes")), default=None)
    return path or ""


def web_asksaveasfilename(*args, **kwargs):
    if not bridge_usable():
        logger.warning("Datei speichern: kein Browser verbunden")  # v1.23
        return ""  # v1.23
    name = os.path.basename(str(kwargs.get("initialfile") or ""))  # v1.11
    if not name:  # v1.11: .json (Workbook): MobaLedLib_2026.11.20_20.05.03
        name = ("MobaLedLib_" + time.strftime("%Y.%m.%d_%H.%M.%S")) if str(kwargs.get("defaultextension") or "").lower() == ".json" else "mobaledlib"  # v1.11
    ext = kwargs.get("defaultextension") or ""
    if ext and not name.lower().endswith(ext.lower()):
        name += ext
#     path = os.path.join(tempfile.mkdtemp(prefix="mll_dl_"), name)  # v1.21 (entfallen)
    path = os.path.join(headless_tempdir.new_folder("mll_dl_"), name)  # v1.21
    _downloads.append((path, name))
    return path
