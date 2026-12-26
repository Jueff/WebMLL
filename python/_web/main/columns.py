# Datei-Version: 1.00 (2026-12-25) - columns.py
# ----------------------------------------------------------------------------------------------
# Name:           columns.py
# Path:           _web/main/columns.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu (Version 6.74, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Spalten: welche Spalte eines Blatts welche Bedeutung hat (Symbol, Aktiv, Typ, schreibgeschuetzt, Tooltip), letzte Spalte und letzte Zeile,
Start LedNr neu berechnen.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import logging
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class Columns:
    """Spalten der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page

    def icon_column(self, ws):
        """0-basierter Index der Symbolspalte eines Datenblatts (sonst None)."""
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        try:
            if M28.Is_Data_Sheet(ws):                 # erst pruefen: Make_sure_... meldet bei Nicht-Datenblaettern einen Fehler
                M25.Make_sure_that_Col_Variables_match(ws)
                return int(M25.MacIcon_Col) - 1
        except Exception:                        # noqa: BLE001
            logger.debug("Symbolspalte nicht ermittelbar", exc_info=True)
        return None

    def is_libraries_sheet(self, ws) -> bool:
        import proggen.M02_Public as M02
        return ws.Name == M02.LIBRARYS__SH

    def library_select_column(self) -> int:
        """0-basierter Index der Spalte "Select" des Blatts Libraries (dort steht der Haken der zu installierenden Zeilen)"""
        import proggen.M37_Inst_Libraries as M37
        return int(M37.SelectRow_Col) - 1

    def led_channel_editable(self) -> bool:  # v5.51
        """Einstellung LedChannelEditable (Programm Generator, Vorgabe aus): Spalte LED/Sound Kanal von Hand aenderbar"""  # v5.51
        try:  # v5.51
            return str(self.page.ctrl.getConfigData("LedChannelEditable") or "").strip().lower() in ("1", "true", "ja", "yes", "an", "ein", "on")  # v5.51
        except Exception:                        # noqa: BLE001  # v5.51
            return False  # v5.51

    def readonly_columns(self, ws):  # v3.72
        """0-basierte Indizes der Spalten eines Datenblatts, die nicht von Hand bearbeitet werden: Symbol, Aktiv (Haken: Klick oder Leertaste)
        und alle Spalten ab LED Nr (vom Programm berechnet, wie in Excel gesperrt). Sonst leere Menge."""  # v3.72
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        try:  # v3.72
            if M28.Is_Data_Sheet(ws):  # v3.72
                M25.Make_sure_that_Col_Variables_match(ws)  # v3.72
                cols = set(range(int(M25.LED_Nr__Col) - 1, 1024))  # v3.72
                cols.add(int(M02.Enable_Col) - 1)  # v3.72
                if self.led_channel_editable() and int(M25.LED_Cha_Col) > 0:  # v5.51: Einstellung LedChannelEditable: die Spalte LED/Sound Kanal ist von Hand aenderbar (Eingabe, Ausfuellen nach unten, Einfuegen)
                    cols.discard(int(M25.LED_Cha_Col) - 1)  # v5.51
                if int(M25.MacIcon_Col) > 0:  # v3.72
                    cols.add(int(M25.MacIcon_Col) - 1)  # v3.72
                return cols  # v3.72
        except Exception:                        # noqa: BLE001  # v3.72
            logger.debug("Schreibgeschuetzte Spalten nicht ermittelbar", exc_info=True)  # v3.72
        return set()  # v3.72

    def enable_column(self, ws):
        """0-basierter Index der Spalte "Aktiv" (Haken) eines Datenblatts, beim Blatt Libraries der Spalte "Select"."""
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        if self.is_libraries_sheet(ws):
            return self.library_select_column()
        try:
            if M28.Is_Data_Sheet(ws):                 # erst pruefen: Make_sure_... meldet bei Nicht-Datenblaettern einen Fehler
                M25.Make_sure_that_Col_Variables_match(ws)
                return int(M02.Enable_Col) - 1
        except Exception:                        # noqa: BLE001
            logger.debug("Aktiv-Spalte nicht ermittelbar", exc_info=True)
        return None

    def typ_column(self, ws):  # v2.14
        """0-basierter Index der Spalte Typ (AnAus, Tast, Rot, Gruen) eines Datenblatts, sonst None (fuer die uebersetzte Anzeige der Tokens, nur mit M09.CANONICAL_TOKENS)."""  # v2.14
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        try:  # v2.14
            if M28.Is_Data_Sheet(ws):  # v2.14
                M25.Make_sure_that_Col_Variables_match(ws)  # v2.14
                return int(M25.Inp_Typ_Col) - 1  # v2.14
        except Exception:                        # noqa: BLE001  # v2.14
            logger.debug("Spalte Typ nicht ermittelbar", exc_info=True)  # v2.14
        return None  # v2.14

    def tooltip_columns(self, ws):
        """Beschreibung, Name und Konfiguration (G, K, L): Tooltip mit dem vollstaendigen Inhalt."""
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        try:
            if M28.Is_Data_Sheet(ws):                 # erst pruefen: Make_sure_... meldet bei Nicht-Datenblaettern einen Fehler
                M25.Make_sure_that_Col_Variables_match(ws)
                cols = {getattr(M25, n, None) for n in ("Descrip_Col", "LanName_Col", "Config__Col")}
                cols = {int(c) - 1 for c in cols if c}
                return cols or {6, 10, 11}
        except Exception:                        # noqa: BLE001
            logger.debug("Tooltip-Spalten nicht ermittelbar", exc_info=True)
        return None

    def last_column(self, ws):
        """Anzahl der angezeigten Spalten eines Datenblatts (bis Spalte Q, M30.LastColumnDatSheet); sonst alle.
        Mit dem Knopf "Alle Spalten" (state["all_cols"]) werden bei Datenblaettern ebenfalls alle Spalten angezeigt."""
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        import proggen.M30_Tools as M30
        if self.page.state.get("all_cols"):  # v1.56
            return None  # v1.56
        try:
            if M28.Is_Data_Sheet(ws):                 # erst pruefen: Make_sure_... meldet bei Nicht-Datenblaettern einen Fehler
                M25.Make_sure_that_Col_Variables_match(ws)
                return int(M30.LastColumnDatSheet())
        except Exception:                        # noqa: BLE001
            logger.debug("LastColumnDatSheet nicht ermittelbar", exc_info=True)
        return None

    def last_entry_row(self, ws) -> int:
        """Letzte Zeile (1-basiert) mit Eintraegen. M30.LastUsedRow liefert hier die ganze Tabellenlaenge, weil die leeren
        Zeilen am Ende formatiert sind. Datenblaetter: nur die Eingabespalten (Filter ... Beleuchtung) zaehlen, nicht der
        Haken in Aktiv und nicht die berechneten Spalten. Wird je Blatt zusammen mit dem Aenderungszaehler gemerkt."""
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        sh = ws.tksheet
        cached = getattr(ws, "_mll_last_entry", None)
        if cached and cached[0] == sh.version:
            return cached[1]
        floor, cols = 0, None
        try:
            if M28.Is_Data_Sheet(ws):                 # erst pruefen: Make_sure_... meldet bei Nicht-Datenblaettern einen Fehler
                M25.Make_sure_that_Col_Variables_match(ws)
                floor = int(M02.FirstDat_Row) - 1
                enable = int(M02.Enable_Col) - 1
                cols = [c for c in range(int(M25.Config__Col)) if c != enable]
        except Exception:                            # noqa: BLE001
            floor, cols = 0, None
        data = sh.data
        last = 0
        for r in range(len(data) - 1, floor - 1, -1):
            row = data[r]
            cells = row if cols is None else [row[c] for c in cols if c < len(row)]
            if any(v is not None and str(v).strip() != "" for v in cells):
                last = r + 1
                break
        ws._mll_last_entry = (sh.version, last)
        return last

    def recalc_led_start(self, ws) -> None:  # v5.52
        """Start LedNr aller Zeilen neu berechnen (wie nach einer Aenderung des Kanals im Makro-Dialog); die Ereignisse sind aus, damit nichts doppelt laeuft"""  # v5.52
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import ExcelAPI.XLA_Application as X02
        old_events = X02.Application.EnableEvents  # v5.52
        X02.Application.EnableEvents = False  # v5.52
        try:  # v5.52
            ws.Activate()  # v5.52
            M25.Make_sure_that_Col_Variables_match(ws)  # v5.52
            M20.Update_Start_LedNr()  # v5.52
        except Exception:  # noqa: BLE001  # v5.52
            logger.exception("Start LedNr konnten nicht neu berechnet werden")  # v5.52
        finally:  # v5.52
            X02.Application.EnableEvents = old_events  # v5.52
