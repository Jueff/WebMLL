# Datei-Version: 1.00 (2026-12-13) - build_snapshot.py
# Name:           build_snapshot.py
# Path:           simulator_linux/build_snapshot.py
# Author:         Jürgen Winkler
# Version:        1.00
# Last Update:    13.12.2026
# History of Change:
#   1.00  2026-12-13  Simulator: Extensions, Cache, Compiler-Anbindung (Pull Request, siehe Beschreibung)
#                     Standardziel Configuration/default/x64/MobaLedLibWrapper.dll; wird benutzt, wenn kein g++ vorhanden ist.
"""Snapshot-DLL des Simulators ohne Extensions bauen.

Aufruf im Ordner python:
    python simulator_linux/build_snapshot.py --cxx "C:/Users/<Name>/tools/w64devkit/bin/g++.exe"

Ohne --cxx wird "g++" aus dem PATH genommen. Ohne --out wird die Datei
Configuration/default/x64/MobaLedLibWrapper.dll ersetzt. Die Quellen sind dieselben wie beim
Bau mit Extensions (build_simulator.py); nur die Liste der Extensions ist leer.
Nach jeder Änderung unter simulator_linux/ den Snapshot neu bauen.
"""

import argparse
import os
import platform
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PYTHON_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_simulator as BS  # noqa: E402
import sim_ext_gen as G  # noqa: E402


def _default_out():
    """Standardziel: Windows x64 die DLL, Linux x86_64 die .so (ueber Configuration/default, mitgeliefert)."""
    if os.name == "nt":
        return os.path.join(PYTHON_DIR, "Configuration", "default", "x64", "MobaLedLibWrapper.dll")
    if platform.machine().lower() in ("x86_64", "amd64"):
        return os.path.join(PYTHON_DIR, "Configuration", "default", "linux_x64", "libMobaLedLibWrapper.so")
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Snapshot-DLL des Simulators ohne Extensions bauen")
    ap.add_argument("--cxx", default="g++", help="C++-Übersetzer (g++ mit vollem Pfad, zum Beispiel von w64devkit)")
    ap.add_argument("--out", default=None,
                    help="Zieldatei (Standard: Configuration/default/x64/MobaLedLibWrapper.dll unter Windows, Configuration/default/linux_x64/libMobaLedLibWrapper.so unter Linux x86_64)")
    ap.add_argument("--libsrc", default=os.path.join(PYTHON_DIR, "libraries", "MobaLedLib", "src"),
                    help="Quellordner der Bibliothek MobaLedLib")
    a = ap.parse_args(argv)
    if a.out is None:
        a.out = _default_out()
        if a.out is None:
            print("Kein Standardziel fuer diese Plattform, bitte --out angeben.", file=sys.stderr)
            return 1

    cxx = BS.short_path(a.cxx) if os.path.isabs(a.cxx) else a.cxx  # Pfade mit Umlauten: 8.3-Kurzform
    work = tempfile.mkdtemp(prefix="mll_snapshot_")
    try:
        ext_file = os.path.join(work, "sim_extensions.cpp")
        with open(ext_file, "w", encoding="utf-8") as f:
            f.write(G.render_source([], [], False))  # keine Extensions
        try:
            dest = BS.build(a.libsrc, os.path.join(HERE, "Arduino-stub"),
                            os.path.join(HERE, "wrapper_linux.cpp"), ext_file, [],
                            os.path.join(work, "out"), cxx=cxx)
        except BS.BuildError as e:
            print("Snapshot nicht gebaut: " + str(e), file=sys.stderr)
            return 1
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        shutil.copy2(dest, a.out)
        print("Snapshot geschrieben: " + os.path.abspath(a.out))
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
