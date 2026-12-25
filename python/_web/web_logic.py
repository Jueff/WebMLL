# Datei-Version: 1.00 (2026-12-24) - web_logic.py
# ----------------------------------------------------------------------------------------------
# Name:           web_logic.py
# Path:           _web/web_logic.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu (Version 6.67, Issue 234): reine Logik der Hauptseite aus webmobaledlib.py (ohne Oberflaeche, einzeln testbar)
# ----------------------------------------------------------------------------------------------
"""Logik der Hauptseite ohne Oberflaeche: Verbindungstexte, Haken der Spalte Aktiv, Tastenkombinationen, Spalten der Tabelle, Darstellung.

webmobaledlib.py uebernimmt die Namen von hier."""
import asyncio
import logging
import re

try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


def connect_device_label(ctrl, connected, sheet_port=""):  # v5.42
    """Typ und Anschluss der LichtMaschine fuer die Verbindungsmeldung, z. B. 'Pro/COM3'. Verbunden: der aktive Anschluss, sonst der des Blatts (sheet_port)."""  # v5.74
    port = str(getattr(ctrl, "ARDUINO_current_portname", "") or "").strip() if connected else ""  # v5.42
    if not connected and str(getattr(ctrl, "connectstatus_text", "")).strip() in ("Verbindung verloren", tr("Verbindung verloren")):  # v5.58: nach einem Verbindungsverlust der verlorene Anschluss
        port = str(getattr(ctrl, "lost_port", "") or "").strip()  # v5.58
    if not port:  # v5.42
        port = str(sheet_port or "").strip()  # v5.42: nur der Anschluss des Blatts, nicht die globale Einstellung
        if port.isdigit():  # v5.42
            port = "COM" + port  # v5.42
        if port.upper() in ("NO DEVICE", "COM?") or port.upper().startswith("IP:"):  # v5.42
            port = ""  # v5.42
    try:  # v5.42
        import proggen.M02a_Public as _M02a  # v5.42
        import proggen.M02_Public as _M02  # v5.42
        bt = _M02a.Get_BoardTyp()  # v5.42
        typ = "Pro" if bt == _M02.HT_ESP32 else ("Pico" if bt == _M02.HT_PICO else "Classic")  # v5.42
        if typ == "Pro" and port:  # v6.38: der Chip am Anschluss bestimmt den Namen (ESP32-S3: Pro-S3)
            import headless.headless_usb_detect as _UD  # v6.38
            typ = _UD.display_name(_UD.chip_for_device(port), typ)  # v6.38
    except Exception:                                                      # noqa: BLE001  # v5.42
        logger.debug("Typ der LichtMaschine fuer die Verbindungsmeldung nicht lesbar", exc_info=True)  # v5.42  # v5.74
        typ = ""  # v5.42
    return "/".join(x for x in (typ, port) if x)  # v5.42


async def autoconnect_wait_idle(state, wait=5.0, step=0.1):  # v6.32
    """Wartet hoechstens 'wait' Sekunden, bis kein Vorgang (state['busy']: Laden, Kompilieren, Hochladen, ...) mehr laeuft. True = frei, False = noch ein Vorgang aktiv.
    Der automatische Verbindungsaufbau beim Start verbindet nur bei True: ein offener Anschluss blockiert sonst den Upload (esptool: 'Could not open COM3')."""  # v6.32
    for _ in range(max(1, int(wait / step))):  # v6.32
        if not state.get("busy"):  # v6.32
            return True  # v6.32
        await asyncio.sleep(step)  # v6.32
    return not state.get("busy")  # v6.32
MONITOR_LEAVE_TABS = ("pg", "farb", "patt", "servo1", "servo2", "sound", "dcc")  # v5.62  # v6.09: auch Timeline Editor2  # v6.28


def monitor_left_for_sheet(old_tab, new_tab):  # v5.60
    """Wechsel vom Seriellen Monitor (mon) in den Programm Generator (pg), Farb Test, Servo Test, Sound Test, DCC Keyboard oder Patterngenerator: die Verbindung gehoert dann wieder zum Blatt (Board, Anschluss, EFFECT Mode)."""  # v5.60  # v5.62
    return old_tab == "mon" and new_tab in MONITOR_LEAVE_TABS  # v5.60  # v5.62


def translate_connect_status(text, device=""):  # v2.91, v5.42: device = 'Pro/COM3' wird angezeigt
    """Verbindungsstatus (kommt aus dem Controller auf Deutsch: 'Nicht verbunden', 'Nicht Verbunden', 'Verbunden COM5 - EFFECT Mode') in der eingestellten Sprache"""  # v2.91
    t = str(text or "")  # v2.91
    if t.strip() in ("Verbindung verloren", tr("Verbindung verloren")):  # v5.58: wie Nicht verbunden mit Typ und Anschluss
        return tr("Verbindung verloren") + (" - " + device if device else "")  # v5.58
    if t.strip().lower() == "nicht verbunden":  # v2.91
        return tr("Nicht verbunden") + (" - " + device if device else "")  # v2.91, v5.42
    m = re.fullmatch(r"Verbunden (.+) - (EFFECT|DIRECT) Mode", t)  # v2.91
    if m and device:  # v5.42
        return tr("Verbunden mit ") + device + " - " + m.group(2) + " Mode"  # v5.42
    if m:  # v2.91
        return tr("Verbunden {port} - " + m.group(2) + " Mode", port=m.group(1))  # v2.91
    return tr(t) if t.strip() else t  # v2.91


def plan_active_toggle(rows, active_of, has_content, hook="*"):  # v2.93
    """Leertaste in der Tabelle: Welcher Wert kommt in die Spalte Aktiv, und in welche Zeilen?
    rows: die markierten Zeilen; active_of(r): Inhalt der Zelle Aktiv; has_content(r): False bei ganz leeren Zeilen (die bleiben unveraendert).
    Massgeblich ist die oberste markierte Zeile mit Inhalt: hat sie einen Haken, wird er bei allen entfernt, sonst bei allen gesetzt.
    Rueckgabe: (neuer Wert, Zeilen, die geschrieben werden muessen)"""  # v2.93
    rows = sorted(set(rows))  # v2.93

    def used(r):  # v6.33: Issue 187: eine sonst leere Zeile, in der nur der Haken steht, zaehlt mit (der Haken liess sich vorher nicht entfernen)
        return has_content(r) or str(active_of(r)).strip() != ""  # v6.33
    first = next((r for r in rows if used(r)), None)  # v6.33
    if first is None:  # v2.93
        return hook, []  # v2.93
    target = "" if str(active_of(first)).strip() != "" else hook  # v2.93
    todo = [r for r in rows if used(r) and (str(active_of(r)).strip() != "") != (target != "")]  # v6.33
    return target, todo  # v2.93


def apply_active_toggle(ws, rows, ec, value, X02, M20, M25):  # v2.93
    """Schreibt value in die Spalte Aktiv (0-basiert ec) der Zeilen (0-basiert). Ohne Ereignisse je Zelle (jedes Ereignis rechnet die LED-Nummern neu);
    danach EINE Neuberechnung wie in Global_Worksheet_SelectionChange des Excel-Programms."""  # v2.93
    ws.Activate()  # v2.93
    old_events = X02.Application.EnableEvents  # v2.93
    X02.Application.EnableEvents = False  # v2.93
    try:  # v2.93
        for r in rows:  # v2.93
            X02.CRange(r + 1, ec + 1, ws=ws).Value = value  # v2.93
    finally:  # v2.93
        X02.Application.EnableEvents = old_events  # v2.93
    M25.Make_sure_that_Col_Variables_match(ws)  # v2.93
    M20.Update_Start_LedNr()  # v2.93
INCR_SAVE_PARAM = "IncrSaveKey"  # v4.17
INCR_SAVE_DEFAULT = "Strg+Umschalt+S"  # v4.17


def parse_shortcut(text):  # v4.17
    """'Strg+Umschalt+S' -> {'ctrl': True, 'shift': True, 'alt': False, 'key': 's'}; None, wenn die Angabe nicht zu verstehen ist oder weder Strg noch Alt noch eine F-Taste enthaelt
    (sonst wuerde eine einfache Buchstabentaste beim Tippen ausgeloest). Erlaubt: Strg/Ctrl/Cmd, Umschalt/Shift, Alt, dazu ein Zeichen oder F1 bis F24."""  # v4.17
    names = {"strg": "ctrl", "ctrl": "ctrl", "control": "ctrl", "ctl": "ctrl", "cmd": "ctrl", "meta": "ctrl", "umschalt": "shift", "shift": "shift", "alt": "alt"}  # v4.17
    mods = {"ctrl": False, "shift": False, "alt": False}  # v4.17
    key = ""  # v4.17
    parts = [p.strip() for p in str(text or "").replace(" ", "").split("+")]  # v4.17
    if parts and parts[-1] == "" and len(parts) >= 2:  # v4.17: 'Strg++' = Plus-Taste
        parts = parts[:-2] + ["+"]  # v4.17
    for i, part in enumerate(parts):  # v4.17
        low = part.lower()  # v4.17
        if i < len(parts) - 1:  # v4.17
            if low not in names:  # v4.17
                return None  # v4.17
            mods[names[low]] = True  # v4.17
        else:  # v4.17
            if re.fullmatch(r"f([1-9]|1[0-9]|2[0-4])", low) or len(part) == 1:  # v4.17
                key = low  # v4.17
            else:  # v4.17
                return None  # v4.17
    if not key or not (mods["ctrl"] or mods["alt"] or re.fullmatch(r"f\d+", key)):  # v4.17
        return None  # v4.17
    return {**mods, "key": key}  # v4.17


def event_col_id(a: dict) -> str:
    """Spalten-ID eines AG-Grid-Ereignisses. cellValueChanged liefert 'colId', cellClicked
    nicht in jeder Version; dann steht sie in 'colDef' oder 'column'."""
    if a.get("colId"):
        return str(a["colId"])
    for key in ("colDef", "column"):
        d = a.get(key)
        if isinstance(d, dict):
            for k in ("colId", "field"):
                if d.get(k):
                    return str(d[k])
    return ""


def decor_signature(rows) -> frozenset:  # v1.52
    """Zellen mit Symbol oder Testtaste: {(Zeile, Feld)}. Aendert sich diese Menge (Symbol oder Knopf kommt dazu oder faellt weg), wird die ganze
    Tabelle gesendet; die gezielte Aktualisierung zeigte neue Symbole und Knoepfe einer neuen Zeile nicht (Pruefung mit MLL_GRID_UPDATE=full)."""
    return frozenset((r["_r"], k) for r in rows for key in ("_img", "_tb") for k in (r.get(key) or {}))  # v1.52


def renderer_columns(rows) -> set:  # v1.50
    """Spalten, deren Zellen der Renderer aus Zusatzfeldern der Zeile zeichnet (Testknoepfe _tb, Symbole _img). AG Grid zeichnet solche
    Zellen bei einer Aktualisierung nur neu, wenn sich der Zellwert aendert: nach applyTransaction muessen sie mit refreshCells(force) neu gezeichnet werden."""
    cols = set()  # v1.50
    for r in rows:  # v1.50
        cols.update((r.get("_tb") or {}).keys())  # v1.50
        cols.update((r.get("_img") or {}).keys())  # v1.50
    return cols  # v2.23


def style_columns(old_rows, new_rows) -> set:  # v2.23
    """Spalten, in denen sich der Stil (Hintergrund- und Schriftfarbe, Feld _st) einer Zeile zwischen dem Stand des Browsers (old_rows) und dem neuen Stand
    (new_rows) unterscheidet. AG Grid wertet cellStyle nach applyTransaction nur fuer Zellen neu aus, deren Wert sich aendert: Eine neue oder entfernte Farbe
    (Zeilen faerben, ganze Zeile an oder aus) blieb in allen anderen Spalten stehen, nur Typ und Symbol (Renderer, refreshCells) zeigten sie."""
    old_by_id = {r["_r"]: (r.get("_st") or {}) for r in old_rows}  # v2.23
    cols = set()  # v2.23
    for r in new_rows:  # v2.23
        old_st, new_st = old_by_id.get(r["_r"], {}), (r.get("_st") or {})  # v2.23
        if old_st != new_st:  # v2.23
            cols.update(k for k in set(old_st) | set(new_st) if old_st.get(k) != new_st.get(k))  # v2.23
    return cols  # v1.50


def icon_column_width(scale: float = 1.0) -> int:  # v6.16
    """Breite der Spalte Icon in Pixeln: Symbol (18 px wie im cell_renderer_js), Rand der Zelle (2 x 2 px, CSS mll-icon-col) und Rahmen, mit der Schriftgroesse der Tabelle skaliert"""  # v6.16
    return int(round(18 * scale)) + 4 + 4  # v6.16
TOOLBAR_ICON_PX = 80                                       # Breite der Symbole der Werkzeugleiste bei 100 %


def icon_scale(ctrl) -> float:
    """PGIconSize (Programm Einstellungen) in Prozent: 100 = normal, 50 = halb so gross. Werte unter 10 (z. B. der
    Vorgabewert 1 der Parameterbeschreibung) gelten als "nicht eingestellt" und ergeben 100 %."""
    try:
        v = float(ctrl.getConfigData("PGIconSize"))
    except (TypeError, ValueError):
        v = 100.0
    if v < 10:
        v = 100.0
    return min(v, 300.0) / 100.0


def theme_choice(ctrl):  # v4.47: gewaehlte Stufe: "hell", "kontrast", "dunkel" oder "system"
    try:  # v4.47
        raw = str(ctrl.getConfigData("ThemeMode") or "").strip().lower()  # v4.47
        if raw in ("", "none"):  # v4.47
            raw = str(ctrl.getConfigData("ThemeModeIdx") or "").strip().lower()  # v4.47
    except Exception:                                      # noqa: BLE001  # v4.47
        raw = ""  # v4.47
    if raw in ("hell mit kontrast", "light with contrast", "1"):  # v4.47
        return "kontrast"  # v4.47
    if raw in ("dunkel mit tabelle", "dark with table", "3"):  # v4.48
        return "dunkeltabelle"  # v4.48
    if raw in ("dunkel", "dark", "2"):  # v4.47
        return "dunkel"  # v4.47
    if raw in ("wie system", "system", "auto", "4"):  # v4.47  # v4.48
        return "system"  # v4.47
    return "hell"  # v4.47


def theme_value(ctrl):  # v4.44 (Issue 51)
    """Einstellung Darstellung der Oberflaeche: False = hell (Vorgabe, auch Hell mit Kontrast), True = dunkel, None = wie System"""
    c = theme_choice(ctrl)  # v4.47
    return True if c in ("dunkel", "dunkeltabelle") else (None if c == "system" else False)  # v4.47  # v4.48
