# Datei-Version: 1.03 (2026-12-30) - run_tests.py
# ----------------------------------------------------------------------------------------------
# Name:           run_tests.py
# Path:           run_tests.py
# Version:        1.03
# Last Update:    2026-12-30
# Author:         Jürgen Winkler, Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-30  Der Firmware-Build (test_firmware_build) läuft nur noch mit --firmware oder wenn er beim Namen genannt wird, dann mit längerer Zeitgrenze. Zeilen mit '# v1.03'
#   1.02  2026-12-29  Dateien laufen gleichzeitig (--jobs), eigener Datenordner je Datei, Fehlschläge werden danach einmal in Ruhe wiederholt, Zeitgrenze beendet auch Kindprozesse. Zeilen mit '# v1.02'
#   1.01  2026-12-28  Issue 455: Warnung, wenn andere Paketversionen installiert sind als in install/constraints-web.txt. Zeilen mit '# v1.01'
#   1.00  2026-12-13  Neu: ein gemeinsamer Aufruf für alle test_*.py (Windows, Linux, Raspberry Pi, macOS)
# ----------------------------------------------------------------------------------------------
"""Alle Tests des Projekts mit einem Aufruf:

    python run_tests.py                  alle test_*.py ohne den Firmware-Build
    python run_tests.py --firmware       zusätzlich test_firmware_build (baut alle Firmware-Varianten, dauert viele Minuten; vor einer Release)
    python run_tests.py firmware_build   nur den Firmware-Build
    python run_tests.py servo serial     nur Dateien, deren Name einen der Begriffe enthält (test_servo_slider, test_serial_transport ...)
    python run_tests.py --timeout 120    Zeitgrenze je Datei in Sekunden (Vorgabe 300)
    python run_tests.py --jobs 1         nacheinander wie früher (Vorgabe: halbe Zahl der Prozessorkerne, höchstens 12)

Jede Datei läuft in einem eigenen Prozess, denn einige Tests ersetzen Module oder starten NiceGUI und stören sich sonst gegenseitig (zum Beispiel melden mehrere
Dateien in einem gemeinsamen unittest-Lauf 'protocol loop not known'). Dateien mit unittest-Tests laufen mit 'python -m unittest <Datei>'; Dateien, die
unittest nicht erkennt (Skripte mit eigener Auswertung), werden direkt gestartet und gelten bei Rückgabewert 0 als bestanden. Testseiten, die einen
Server für den Browser starten (ui.run, ohne unittest), werden als 'Handtest' übersprungen.
Die Dateien laufen gleichzeitig, die langsamsten des letzten Laufs zuerst. Einige Tests messen echte Zeiten und können unter Last scheitern: Jede fehlgeschlagene Datei
läuft deshalb am Ende noch einmal allein. Besteht sie dann, steht 'ok (2. Lauf)' in der Zeile und die Datei wird am Ende genannt.
Rückgabewert: 0, wenn alle bestanden haben, sonst 1."""
import argparse
import concurrent.futures  # v1.02
import glob
import importlib.metadata  # v1.01
import json  # v1.02
import os
import re  # v1.01
import shutil  # v1.02
import signal  # v1.02
import subprocess
import sys
import tempfile  # v1.02
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TIMES_FILE = os.path.join(tempfile.gettempdir(), "webmll_test_zeiten.json")  # v1.02: Dauer je Datei aus dem letzten Lauf (nur für die Reihenfolge)
RETRY_JOBS = 1  # v1.02: Wiederholungen einzeln, damit Zeitmessungen nicht gestört werden
_running = set()  # v1.02: laufende Prozesse (für Strg+C)
FIRMWARE_TEST = "test_firmware_build"  # v1.03
FIRMWARE_TIMEOUT = 1800  # v1.03: Sekunden, die Vorgabe von 300 s reicht für den Firmware-Build nicht


def package_differences(path: str = "", installed=None, python=None) -> list:  # v1.01
    """Zeilen zu den Paketen, deren installierte Version von install/constraints-web.txt abweicht. Nicht installierte Pakete zählen nicht."""  # v1.01
    installed = installed or importlib.metadata.version  # v1.01
    python = python or sys.version_info[:2]  # v1.01
    result = []  # v1.01
    with open(path or os.path.join(HERE, "install", "constraints-web.txt"), encoding="utf-8") as handle:  # v1.01
        for line in handle:  # v1.01
            found = re.match(r'([A-Za-z0-9_.-]+)==([^;\s]+)\s*(?:;\s*python_version\s*(>=|<)\s*"(\d+)\.(\d+)")?', line)  # v1.01
            if not found:  # v1.01
                continue  # v1.01
            name, wanted, sign, major, minor = found.groups()  # v1.01
            if sign and (python >= (int(major), int(minor))) != (sign == ">="):  # v1.01
                continue  # v1.01
            try:  # v1.01
                version = installed(name)  # v1.01
            except importlib.metadata.PackageNotFoundError:  # v1.01
                continue  # v1.01
            if version != wanted:  # v1.01
                result.append("%s %s (Anwender: %s)" % (name, version, wanted))  # v1.01
    return result  # v1.01


def kill_tree(proc) -> None:  # v1.02
    """Prozess mit allen Kindprozessen beenden (in einer venv unter Windows ist python.exe nur der Starter des eigentlichen Prozesses)"""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
    if proc.poll() is None:
        proc.kill()


def run_process(command, env, timeout: int):  # v1.02
    """(Rückgabewert, Ausgabe). Bei Überschreiten der Zeitgrenze subprocess.TimeoutExpired, der Prozess ist dann mit seinen Kindprozessen beendet"""
    proc = subprocess.Popen(command, cwd=HERE, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                            start_new_session=os.name != "nt")
    _running.add(proc)
    try:
        output = proc.communicate(timeout=timeout)[0]
    except subprocess.TimeoutExpired:
        kill_tree(proc)
        proc.communicate()
        raise
    finally:
        _running.discard(proc)
    return proc.returncode, output or ""


def run_one(name: str, timeout: int):
    """(Status, Kurztext) einer Testdatei: 'ok', 'FEHLER', 'ZEIT' oder 'ok (Skript)'"""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    with open(os.path.join(HERE, name + ".py"), encoding="utf-8", errors="replace") as handle:
        source = handle.read()
    if "ui.run(" in source and "unittest" not in source:                    # Testseite zum Ausprobieren im Browser (startet einen Server und endet nie)
        return "Handtest", "übersprungen: Testseite, die im Browser bedient wird"
    data = ""  # v1.02
    if not env.get("MLL_DATA_DIR"):  # v1.02: gleichzeitige Tests teilen sich sonst den echten Datenordner des Anwenders
        data = env["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_testlauf_")  # v1.02
    try:
        # done = subprocess.run([sys.executable, "-m", "unittest", name], cwd=HERE, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)  # v1.02 (entfallen)
        # output = (done.stdout or "") + (done.stderr or "")  # v1.02 (entfallen)
        # if "NO TESTS RAN" in output or "Ran 0 tests" in output:  # v1.02 (entfallen)
            # done = subprocess.run([sys.executable, name + ".py"], cwd=HERE, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)  # v1.02 (entfallen)
            # output = (done.stdout or "") + (done.stderr or "")  # v1.02 (entfallen)
            # return ("ok (Skript)" if done.returncode == 0 else "FEHLER"), output  # v1.02 (entfallen)
        # return ("ok" if done.returncode == 0 else "FEHLER"), output  # v1.02 (entfallen)
        if "unittest.main" in source or "TestCase" in source:  # v1.02: Skripte mit eigener Auswertung nicht erst vergeblich mit unittest starten
            code, output = run_process([sys.executable, "-m", "unittest", name], env, timeout)  # v1.02
            if "NO TESTS RAN" not in output and "Ran 0 tests" not in output:
                return ("ok" if code == 0 else "FEHLER"), output
        code, output = run_process([sys.executable, name + ".py"], env, timeout)  # v1.02
        return ("ok (Skript)" if code == 0 else "FEHLER"), output
    except subprocess.TimeoutExpired:
        return "ZEIT", "Zeitgrenze von %d s überschritten" % timeout
    finally:  # v1.02
        if data:  # v1.02
            shutil.rmtree(data, ignore_errors=True)  # v1.02


def load_times() -> dict:  # v1.02
    try:
        with open(TIMES_FILE, encoding="utf-8") as handle:
            times = json.load(handle)
        return {k: float(v) for k, v in times.items()}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


def run_all(names, timeout: int, jobs: int, report) -> None:  # v1.02
    """Alle Dateien mit jobs gleichzeitigen Prozessen; report(Name, Status, Ausgabe, Sekunden) im Hauptthread, sobald eine fertig ist"""
    def timed(name):
        t0 = time.monotonic()
        status, output = run_one(name, max(timeout, FIRMWARE_TIMEOUT) if name == FIRMWARE_TEST else timeout)  # v1.03
        return name, status, output, time.monotonic() - t0
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=jobs)
    try:
        for future in concurrent.futures.as_completed([pool.submit(timed, name) for name in names]):
            report(*future.result())
    except BaseException:                                                   # Strg+C: nichts Neues starten, laufende Tests beenden
        pool.shutdown(wait=False, cancel_futures=True)
        for proc in list(_running):
            kill_tree(proc)
        raise
    pool.shutdown()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Alle test_*.py des Projekts, je Datei ein eigener Prozess")
    parser.add_argument("filter", nargs="*", help="Teile des Dateinamens")
    parser.add_argument("--timeout", type=int, default=300, help="Sekunden je Datei (Vorgabe 300)")
    parser.add_argument("--jobs", type=int, default=max(1, min(12, (os.cpu_count() or 2) // 2)), help="gleichzeitige Dateien (Vorgabe %(default)s)")  # v1.02
    parser.add_argument("--firmware", action="store_true", help="auch den langsamen Firmware-Build (test_firmware_build)")  # v1.03
    args = parser.parse_args(argv)
    names = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(HERE, "test_*.py")))
    if args.filter:
        names = [n for n in names if any(part.lower() in n.lower() for part in args.filter)]
    named = any("firmware_build" in part.lower() for part in args.filter)  # v1.03
    skipped = FIRMWARE_TEST in names and not (args.firmware or named)  # v1.03: ein Filter wie 'firmware' zieht den Build nicht mit
    if skipped:  # v1.03
        names.remove(FIRMWARE_TEST)  # v1.03
    differences = package_differences()  # v1.01
    if differences:  # v1.01
        print("WARNUNG: Andere Paketversionen als beim Anwender (install/constraints-web.txt): " + ", ".join(differences), flush=True)  # v1.01
    jobs = max(1, args.jobs)  # v1.02
    times = load_times()  # v1.02
    if jobs > 1:  # v1.02: langsame zuerst, unbekannte ganz vorn
        names.sort(key=lambda n: -times.get(n, float("inf")))  # v1.02
    # failed = []  # v1.02 (entfallen)
    failed, second = [], []  # v1.02
    start = time.time()
    # for name in names:  # v1.02 (entfallen)
        # t0 = time.time()  # v1.02 (entfallen)
        # status, output = run_one(name, args.timeout)  # v1.02 (entfallen)
        # print("%-12s %-45s %5.1f s" % (status, name, time.time() - t0), flush=True)  # v1.02 (entfallen)

    def show(name, status, output, seconds):  # v1.02
        print("%-12s %-45s %5.1f s" % (status, name, seconds), flush=True)
        if status in ("FEHLER", "ZEIT"):
            failed.append(name)
            print("\n".join("    " + line for line in output.strip().splitlines()[-15:]), flush=True)

    def first(name, status, output, seconds):  # v1.02
        times[name] = round(seconds, 1)
        if jobs > 1 and status == "FEHLER":                                 # erst nach der Wiederholung werten
            second.append(name)
            print("%-12s %-45s %5.1f s" % ("Wiederholen", name, seconds), flush=True)
        else:
            show(name, status, output, seconds)

    def again(name, status, output, seconds):  # v1.02
        if status.startswith("ok"):
            unstable.append(name)
            status = "ok (2. Lauf)"
        show(name, status, output, seconds)

    unstable = []  # v1.02
    run_all(names, args.timeout, jobs, first)  # v1.02
    if second:  # v1.02
        run_all(sorted(second, key=lambda n: -times[n]), args.timeout, min(jobs, RETRY_JOBS), again)  # v1.02
    try:  # v1.02
        with open(TIMES_FILE, "w", encoding="utf-8") as handle:  # v1.02
            json.dump(times, handle)  # v1.02
    except OSError:  # v1.02
        pass  # v1.02
    print("\n%d Dateien, %d fehlgeschlagen, %.0f s" % (len(names), len(failed), time.time() - start))
    if skipped:  # v1.03
        print("Ausgelassen: %s (mit --firmware starten)" % FIRMWARE_TEST)  # v1.03
    if unstable:  # v1.02
        print("Erst im 2. Lauf bestanden: " + ", ".join(sorted(unstable)))  # v1.02
    if failed:
        # print("Fehlgeschlagen: " + ", ".join(failed))  # v1.02 (entfallen)
        print("Fehlgeschlagen: " + ", ".join(sorted(failed)))  # v1.02
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
