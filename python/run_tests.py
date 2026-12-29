# Datei-Version: 1.01 (2026-12-28) - run_tests.py
# ----------------------------------------------------------------------------------------------
# Name:           run_tests.py
# Path:           run_tests.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Jürgen Winkler, Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Issue 455: Warnung, wenn andere Paketversionen installiert sind als in install/constraints-web.txt. Zeilen mit '# v1.01'
#   1.00  2026-12-13  Neu: ein gemeinsamer Aufruf für alle test_*.py (Windows, Linux, Raspberry Pi, macOS)
# ----------------------------------------------------------------------------------------------
"""Alle Tests des Projekts mit einem Aufruf:

    python run_tests.py                  alle test_*.py
    python run_tests.py servo serial     nur Dateien, deren Name einen der Begriffe enthält (test_servo_slider, test_serial_transport ...)
    python run_tests.py --timeout 120    Zeitgrenze je Datei in Sekunden (Vorgabe 300)

Jede Datei läuft in einem eigenen Prozess, denn einige Tests ersetzen Module oder starten NiceGUI und stören sich sonst gegenseitig (zum Beispiel melden mehrere
Dateien in einem gemeinsamen unittest-Lauf 'protocol loop not known'). Dateien mit unittest-Tests laufen mit 'python -m unittest <Datei>'; Dateien, die
unittest nicht erkennt (Skripte mit eigener Auswertung), werden direkt gestartet und gelten bei Rückgabewert 0 als bestanden. Testseiten, die einen
Server für den Browser starten (ui.run, ohne unittest), werden als 'Handtest' übersprungen.
Rückgabewert: 0, wenn alle bestanden haben, sonst 1."""
import argparse
import glob
import importlib.metadata  # v1.01
import os
import re  # v1.01
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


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


def run_one(name: str, timeout: int):
    """(Status, Kurztext) einer Testdatei: 'ok', 'FEHLER', 'ZEIT' oder 'ok (Skript)'"""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    with open(os.path.join(HERE, name + ".py"), encoding="utf-8", errors="replace") as handle:
        source = handle.read()
    if "ui.run(" in source and "unittest" not in source:                    # Testseite zum Ausprobieren im Browser (startet einen Server und endet nie)
        return "Handtest", "übersprungen: Testseite, die im Browser bedient wird"
    try:
        done = subprocess.run([sys.executable, "-m", "unittest", name], cwd=HERE, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        output = (done.stdout or "") + (done.stderr or "")
        if "NO TESTS RAN" in output or "Ran 0 tests" in output:
            done = subprocess.run([sys.executable, name + ".py"], cwd=HERE, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
            output = (done.stdout or "") + (done.stderr or "")
            return ("ok (Skript)" if done.returncode == 0 else "FEHLER"), output
        return ("ok" if done.returncode == 0 else "FEHLER"), output
    except subprocess.TimeoutExpired:
        return "ZEIT", "Zeitgrenze von %d s überschritten" % timeout


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Alle test_*.py des Projekts, je Datei ein eigener Prozess")
    parser.add_argument("filter", nargs="*", help="Teile des Dateinamens")
    parser.add_argument("--timeout", type=int, default=300, help="Sekunden je Datei (Vorgabe 300)")
    args = parser.parse_args(argv)
    names = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(HERE, "test_*.py")))
    if args.filter:
        names = [n for n in names if any(part.lower() in n.lower() for part in args.filter)]
    differences = package_differences()  # v1.01
    if differences:  # v1.01
        print("WARNUNG: Andere Paketversionen als beim Anwender (install/constraints-web.txt): " + ", ".join(differences), flush=True)  # v1.01
    failed = []
    start = time.time()
    for name in names:
        t0 = time.time()
        status, output = run_one(name, args.timeout)
        print("%-12s %-45s %5.1f s" % (status, name, time.time() - t0), flush=True)
        if status in ("FEHLER", "ZEIT"):
            failed.append(name)
            print("\n".join("    " + line for line in output.strip().splitlines()[-15:]), flush=True)
    print("\n%d Dateien, %d fehlgeschlagen, %.0f s" % (len(names), len(failed), time.time() - start))
    if failed:
        print("Fehlgeschlagen: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
