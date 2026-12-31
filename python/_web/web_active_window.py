# Datei-Version: 1.00 (2026-12-28) - web_active_window.py
# ----------------------------------------------------------------------------------------------
# Name:           web_active_window.py
# Path:           _web/web_active_window.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu: gemeinsame Rückrufe gehen an das bediente Browserfenster. Vorher galt das zuletzt aufgebaute: mit einem zweiten Fenster öffnete "Verbinden" den Anschluss von dessen Blatt.
# ----------------------------------------------------------------------------------------------
"""Das bediente Browserfenster.

Verbindung, Arbeitsmappe und Controller gibt es einmal je Programm, das aktive Blatt aber je Browserfenster. Rückrufe, die der Controller oder
ein Modul nur einmal kennt (Anschluss des Blatts, WLAN-Ziel, Verbinden nach der Erkennung ...), registriert jedes Fenster hier mit hook().
Aufgerufen wird der Rückruf von:
  1. dem Fenster, dessen Befehl gerade läuft (running), sonst
  2. dem verbundenen Fenster mit der letzten Eingabe (Maus, Taste, Fenster nach vorn geholt), sonst
  3. dem zuletzt aufgebauten Fenster.
"""
import contextlib
import itertools
import logging

logger = logging.getLogger("webmobaledlib")

EVENT = "mll_window_active"
# Aufnahmephase (true): das Ereignis ist vor dem Klick beim Server, der darauf folgende Befehl gilt schon für dieses Fenster
JS = """<script>
(function () {
  const active = () => { if (typeof emitEvent === 'function') emitEvent('mll_window_active'); };
  document.addEventListener('pointerdown', active, true);
  document.addEventListener('keydown', e => { if (!e.repeat) active(); }, true);
  window.addEventListener('focus', active);
})();
</script>"""


class _Window:
    def __init__(self, client, built):
        self.client = client
        self.built = built          # Reihenfolge des Aufbaus
        self.used = 0               # Reihenfolge der letzten Eingabe, 0 = noch keine
        self.hooks = {}


_windows = {}                       # Client-Kennung -> _Window
_running = []                       # Fenster der laufenden Befehle
_order = itertools.count(1)


def _window(client):
    return _windows.get(getattr(client, "id", None))


def register(client):
    """Fenster aufnehmen (mehrfach möglich)"""
    window = _window(client)
    if window is None:
        window = _windows[client.id] = _Window(client, next(_order))
    return window


def attach(ui, client):
    """Beim Seitenaufbau: Eingaben dieses Fensters melden lassen"""
    register(client)
    ui.add_head_html(JS)
    ui.on(EVENT, lambda _e=None: touch(client))
    client.on_delete(lambda *_: forget(client))


def forget(client):
    _windows.pop(getattr(client, "id", None), None)


def touch(client):
    """Der Anwender hat in diesem Fenster etwas eingegeben"""
    window = _window(client)
    if window is not None:
        window.used = next(_order)


@contextlib.contextmanager
def running(client):
    """Solange ein Befehl dieses Fensters läuft, gelten seine Rückrufe, auch wenn der Anwender in einem anderen klickt"""
    window = _window(client)
    if window is None:
        yield
        return
    _running.append(window)
    try:
        yield
    finally:
        _running.remove(window)


def is_current(client):
    """Ist client das bediente Fenster? Für Abläufe, die nur ein Fenster übernehmen darf. Ein nicht aufgenommenes Fenster (Tests) gilt als bedient."""
    window = _window(client)
    return window is None or _current() is window


def _current(name=None):
    """Das bediente Fenster (mit name: unter denen, die diesen Rückruf haben) oder None"""
    for window in reversed(_running):
        if name is None or name in window.hooks:
            return window
    windows = [w for w in list(_windows.values()) if name is None or name in w.hooks]
    connected = [w for w in windows if getattr(w.client, "has_socket_connection", True)]
    return max(connected or windows, key=lambda w: (w.used, w.built), default=None)


def hook(client, name, func):
    """Rückruf name des Fensters client eintragen. Rückgabe: Funktion für die gemeinsame Stelle, sie ruft den Rückruf des bedienten Fensters auf.
    Wird ein aufgenommenes Fenster als erstes Argument übergeben (Verbinden nach der Erkennung), gilt dieses."""
    register(client).hooks[name] = func

    def call(*args):
        window = _window(args[0]) if args else None
        if window is None or name not in window.hooks:
            window = _current(name)
        return (window.hooks[name] if window is not None else func)(*args)
    return call


def broadcast(client, name, func):
    """Wie hook(), ruft aber den Rückruf aller Fenster auf (Aufräumen: jedes Fenster prüft selbst, ob es betroffen ist)"""
    register(client).hooks[name] = func

    def call(*args):
        for window in list(_windows.values()):
            if name in window.hooks:
                window.hooks[name](*args)
    return call
