# Datei-Version: 1.04 (2026-12-30) - headless_process.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_process.py
# Path:           headless/headless_process.py
# Version:        1.04
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-30  Issue 498: EXTRA_ENV gilt für alle Befehle (Zertifikate von Windows für PlatformIO). Zeilen mit '# v1.04'
#   1.03  2026-12-30  Issue 531: any_running meldet jeden laufenden Befehl, auch solche mit eigenem Vorgang. Zeilen mit '# v1.03'
#   1.02  2026-12-28  Issue 65, Schritt 4: ein Abbruch durch den Anwender kommt als Cancelled (ein ValueError). Zeilen mit '# v1.02'
#   1.01  2026-12-28  Issue 65, Schritt 2: run und tool_env nehmen eine eigene Umgebung an (env). Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu (Issue 65, Schritt 1): eine Ausführung für alle Befehle zum Kompilieren und Hochladen. Zusammengelegt aus headless_upload.py 1.02
#                     (_pio_env, _spawn_kwargs, _kill_tree, Leseschleife) und headless_esp32_ota.py 1.27 (run_streaming, cancel_running, Zeitgrenze, Maskierung)
# ----------------------------------------------------------------------------------------------
"""Befehle zum Kompilieren und Hochladen ausführen: starten, Ausgabe lesen, Geheimnisse maskieren, Zeitgrenze, Abbrechen.

Hier steht nur Python-Standardbibliothek, damit auch headless_esp32_ota und headless_zugziel das Modul ohne den Programm Generator benutzen können.

    run(command, report)                 ein Befehl, die Ausgabe geht sofort an report
    with operation() as job:             mehrere Befehle als ein Vorgang: Abbrechen wirkt auch zwischen den Befehlen
        run(...); job.wait(5); run(...)
    cancel_running()                     den laufenden Vorgang abbrechen (Knopf im Fenster Kompilieren und Hochladen)
"""
import codecs
import contextlib
import logging
import os
import platform
import subprocess
import threading

CANCELLED = "Der Vorgang wurde abgebrochen."
TIMED_OUT = "Der Vorgang hat zu lange gedauert und wurde beendet."


class Cancelled(ValueError):  # v1.02
    """Der Anwender hat den Vorgang abgebrochen (keine Fehlermeldung noetig)"""


EXTRA_ENV = {}                                                          # zusätzliche Umgebung aller Befehle, eine Einstellung des Anwenders geht vor  # v1.04


def tool_env(ansi=True, base=None):  # v1.01
    """Umgebung der Befehle. Die Ausgabe wird als UTF-8 gelesen: ohne die Vorgabe schreibt PlatformIO unter Windows cp1252 (Umlaute in Pfaden).
    ansi: PlatformIO schreibt Farben und Fortschrittsanzeigen auch durch die Pipe, das Log-Fenster wertet sie aus (_web/web_ansi.py).
    Eine eigene Einstellung des Anwenders (PLATFORMIO_NO_ANSI usw.) bleibt erhalten."""
    env = dict(os.environ if base is None else base)  # v1.01
    if ansi:
        env.setdefault("PLATFORMIO_FORCE_ANSI", "true")
    env["PYTHONIOENCODING"] = "utf-8"
    for key, value in EXTRA_ENV.items():  # v1.04
        env.setdefault(key, value)  # v1.04
    return env


def spawn_kwargs():
    """Popen-Parameter, damit der Prozess samt Kindprozessen abgebrochen werden kann (Linux, macOS: eigene Prozessgruppe)."""
    return {} if platform.system() == "Windows" else {"start_new_session": True}


def kill_tree(proc):
    """Beendet den Prozess UND alle seine Kindprozesse. Sonst laufen scons, avrdude oder esptool weiter und belegen den Anschluss."""
    if proc is None or proc.poll() is not None:
        return
    try:
        if platform.system() == "Windows":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True, timeout=15,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            return
        import signal
        with contextlib.suppress(ProcessLookupError):
            os.killpg(proc.pid, signal.SIGTERM)                         # start_new_session: die Prozessgruppe hat die Nummer des Prozesses
            with contextlib.suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=3)
            os.killpg(proc.pid, signal.SIGKILL)                         # was SIGTERM überstanden hat, auch Kindprozesse ohne ihren Elternprozess
    except Exception:                                                   # noqa: BLE001
        logging.exception("Prozessbaum nicht beendet")
        with contextlib.suppress(Exception):
            proc.kill()


class Job:
    """Ein Vorgang aus einem oder mehreren Befehlen."""

    def __init__(self):
        self.proc = None
        self._cancelled = threading.Event()

    @property
    def cancelled(self):
        return self._cancelled.is_set()

    def running(self):
        return self.proc is not None and self.proc.poll() is None

    def cancel(self):
        """Abbrechen. Kommt sofort zurück: das Beenden dauert unter Linux bis zu 3 Sekunden und würde die Oberfläche anhalten."""
        self._cancelled.set()
        if self.running():
            threading.Thread(target=kill_tree, args=(self.proc,), name="kill-process-tree", daemon=True).start()

    def wait(self, seconds):
        """Pause zwischen zwei Befehlen. ValueError, wenn der Vorgang dabei oder vorher abgebrochen wurde."""
        if self._cancelled.wait(seconds):
            raise Cancelled(CANCELLED)  # v1.02


_local = threading.local()                                              # Vorgang dieses Threads
_jobs = []                                                              # laufende Vorgänge, der neueste zuletzt
_jobs_lock = threading.Lock()


@contextlib.contextmanager
def operation():
    """Vorgang aus mehreren Befehlen dieses Threads. Innerhalb eines Vorgangs gehört ein weiterer zum äußeren."""
    outer = getattr(_local, "job", None)
    if outer is not None:
        yield outer
        return
    job = Job()
    _local.job = job
    with _jobs_lock:
        _jobs.append(job)
    try:
        yield job
    finally:
        _local.job = None
        with _jobs_lock:
            _jobs.remove(job)


def cancel_running():
    """Bricht den neuesten laufenden Vorgang ab. True, wenn einer lief."""
    with _jobs_lock:
        job = _jobs[-1] if _jobs else None
    if job is None:
        return False
    job.cancel()
    return True


_running = 0                                                            # laufende Befehle aller Vorgänge, auch der eigenen (job)  # v1.03


def any_running():  # v1.03
    """Läuft gerade ein Befehl zum Bauen oder Hochladen? Anders als busy() auch einer mit eigenem Vorgang (execute_shell_cmd)."""  # v1.03
    return _running > 0  # v1.03


def busy():
    """Läuft gerade ein Vorgang?"""
    return bool(_jobs)


def run(command, report, *, timeout=None, secrets=(), shell=False, ansi=True, whole_lines=False, job=None, env=None):  # v1.01
    """Führt einen Befehl aus und liefert seinen Rückgabewert. Die Ausgabe (auch die Fehlerausgabe) geht sofort als Text an report.
    whole_lines: nur bis zum letzten Zeilenende oder Rücklauf weitergeben. Mit secrets ist das immer so, sonst könnte ein Geheimnis auf zwei Teile
    verteilt sein und unmaskiert durchgehen.
    env: Umgebung statt der des Programms (UTF-8 und Farben kommen immer dazu)
    job: eigener Vorgang des Aufrufers, den cancel_running nicht kennt. Ohne job gilt operation().
    ValueError bei Abbruch und wenn timeout (Sekunden) überschritten ist."""
    if job is None:
        with operation() as current:
            return run(command, report, timeout=timeout, secrets=secrets, shell=shell, ansi=ansi, whole_lines=whole_lines, job=current, env=env)  # v1.01
    global _running  # v1.03
    job.wait(0)                                                         # schon abgebrochen: nicht mehr starten
    secrets = sorted((s for s in secrets if s), key=len, reverse=True)  # das längste zuerst: eines kann im anderen stecken
    whole_lines = whole_lines or bool(secrets)
    with _jobs_lock:  # v1.03
        _running += 1  # v1.03
    try:  # v1.03
        return _run(command, report, timeout, secrets, shell, ansi, whole_lines, job, env)  # v1.03
    finally:  # v1.03
        with _jobs_lock:  # v1.03
            _running -= 1  # v1.03


def _run(command, report, timeout, secrets, shell, ansi, whole_lines, job, env):  # v1.03
    """Rumpf von run: starten, lesen, beenden"""  # v1.03
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, shell=shell,
                            env=tool_env(ansi, env), **spawn_kwargs())
    job.proc = proc
    if job.cancelled:                                                   # Abbruch genau während des Starts
        job.cancel()
    timed_out = threading.Event()

    def on_timeout():
        timed_out.set()
        kill_tree(proc)

    timer = None
    if timeout is not None:
        timer = threading.Timer(timeout, on_timeout)
        timer.daemon = True
        timer.start()

    def emit(part):
        for secret in secrets:
            part = part.replace(secret, "********")
        if part:
            report(part)

    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    pending = ""                                                        # Rest nach dem letzten Zeilenende (nur whole_lines)
    try:
        while True:                                                     # read1 liefert, was schon da ist: Fortschrittsanzeigen (CR ohne LF) kommen sofort
            chunk = proc.stdout.read1(4096)
            if not chunk:
                break
            pending += decoder.decode(chunk)
            cut = max(pending.rfind("\n"), pending.rfind("\r")) + 1 if whole_lines else len(pending)
            part, pending = pending[:cut], pending[cut:]
            emit(part)
        emit(pending + decoder.decode(b"", final=True))
        proc.wait()
    finally:
        if timer is not None:
            timer.cancel()
        kill_tree(proc)                                                 # nur nach einem Fehler in report läuft er hier noch
        job.proc = None
        with contextlib.suppress(Exception):
            proc.stdout.close()
    job.wait(0)
    if timed_out.is_set():
        raise ValueError(TIMED_OUT)
    return proc.returncode
