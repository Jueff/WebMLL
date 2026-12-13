# Datei-Version: 1.00 (2026-12-13) - web_sim_ui.py
# ----------------------------------------------------------------------------------------------
# Name:           web_sim_ui.py
# Path:           _web/web_sim_ui.py
# Version:        1.00
# Last Update:    2026-12-13
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-13  Simulator-Teile aus webmobaledlib.py: Karte im Browser anlegen, Sichtbarkeit des Knopfs Setup simulieren, Ablauf Setup simulieren
# ----------------------------------------------------------------------------------------------
"""Die Teile des LED-Simulators, die in der Seite der Oberflaeche gebraucht werden.
webmobaledlib.py ruft nur diese Funktionen auf; die Simulator-Logik selbst steht in proggen/M39_Simulator.py."""
import proggen.M39_Simulator as M39

_sim_button = {"b": None}  # der Knopf Setup simulieren in der Werkzeugleiste


def attach_card():
    """Schwebende Karte mit den LEDs in die Seite einbauen (Anzeige im Browser)."""
    from _web import web_simulator
    web_simulator.attach()


def register_button(button):
    """Der Werkzeugleiste den Knopf Setup simulieren merken, damit seine Sichtbarkeit gesetzt werden kann."""
    _sim_button["b"] = button


def apply_visibility():
    """Der Knopf Setup simulieren erscheint nur mit der Option Simulator anzeigen (Programm Einstellungen, Spezialeinstellungen)."""
    if _sim_button["b"] is not None:
        _sim_button["b"].set_visibility(bool(M39.Sim_Select_Enabled()))


async def simulate_setup(upload):
    """Knopf Setup simulieren: wie Setup uebertragen, aber nur an den Simulator (nicht an die LichtMaschine).
    upload ist der Befehl zum Uebertragen (ohne Argumente aufrufbar)."""
    M39.Set_Sim_Override(3)
    try:
        await upload()
    finally:
        M39.Set_Sim_Override(None)
