# Datei-Version: 1.02 (2026-12-28) - web_file_problems.py
# ----------------------------------------------------------------------------------------------
# Name:           web_file_problems.py
# Path:           _web/web_file_problems.py
# Version:        1.02
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Issue 432: Meldung zur gescheiterten Übernahme von Einstellungen. Zeilen mit '# v1.02'
#   1.01  2026-12-28  Issue 437: Meldung zu den Einstellungen des Tabellenabgleichs. Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu (Version 7.03, Issues 417 und 418): Meldungen zu unlesbaren Dateien
# ----------------------------------------------------------------------------------------------
"""Texte der Meldungen zu Dateien, die sich beim Start nicht lesen ließen (headless/headless_safe_file.py)."""
from headless import headless_safe_file
from _web.web_i18n import tr


def take_texts():
    """Die gemerkten Meldungen abholen, in der eingestellten Sprache"""
    return [_text(problem) for problem in headless_safe_file.take_problems()]


def _text(problem):
    path = problem["path"]
    if problem["kind"] == "settings":
        text = tr("Die Programm Einstellungen in {datei} konnten nicht gelesen werden. Es gelten die Vorgaben, bitte die Einstellungen prüfen.", datei=path)
    elif problem["kind"] == "sync":  # v1.01
        text = tr("Die Einstellungen des Tabellenabgleichs in {datei} konnten nicht gelesen werden. Es gelten die Vorgaben.", datei=path)  # v1.01
    elif problem["kind"] == "transfer":  # v1.02
        text = tr("Die Einstellungen aus der ZIP-Datei konnten nicht übernommen werden ({meldung}). Es gelten die bisherigen Einstellungen. Beim nächsten Start versucht es das Programm noch einmal.", meldung=problem["error"])  # v1.02
    elif problem["kind"] == "transfer_end":  # v1.02
        text = tr("Die Einstellungen aus der ZIP-Datei konnten nicht übernommen werden ({meldung}). Es gelten die bisherigen Einstellungen. Bitte die ZIP-Datei noch einmal einlesen.", meldung=problem["error"])  # v1.02
    elif problem["kind"] == "old":
        text = tr("Die Tabellen in {datei} stammen aus einer zu alten Version und wurden nicht geladen.", datei=path)
    elif problem["kind"] == "patterns":
        text = tr("Die gespeicherten Muster des Timeline Editors in {datei} konnten nicht oder nicht vollständig geladen werden.", datei=path)
    else:
        text = tr("Die gespeicherten Tabellen in {datei} konnten nicht oder nicht vollständig geladen werden. Eine frühere Sicherung lässt sich über „Datei → Sicherungsdatei öffnen …“ laden.", datei=path)
    if problem["copy"]:
        text += " " + tr("Die bisherige Datei ist aufgehoben als {kopie}.", kopie=problem["copy"])
    return text
