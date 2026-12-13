# Datei-Version: 1.01 (2026-12-13) - build_simulator.py
# ----------------------------------------------------------------------------------------------
# Name:           build_simulator.py
# Path:           simulator_linux/build_simulator.py
# Version:        1.00
# Last Update:    2026-12-13
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-13  Neubau nur auf Anforderung (allow_build): ohne passenden Cache wird nicht gebaut, sondern CacheMissing gemeldet
#   1.00  2026-12-13  Simulator: Extensions, Cache, Compiler-Anbindung (Pull Request, siehe Beschreibung)
#                     mit den Extensions; Ergebnis im Ordner cache_<Hash>, bei gleichem Hash kein Neubau
# ----------------------------------------------------------------------------------------------
"""Simulator aus den Quellen bauen.

Eingaben: Bibliothek MobaLedLib (src), Arduino-Stub, Wrapper (wrapper_linux.cpp), die erzeugte sim_extensions.cpp
und die Include-Ordner der Extensions. Der Hash ueber alle diese Dateien (und Compiler, Flags, Architektur) bestimmt den
Ordner cache_<Hash>; gibt es ihn schon, wird nichts neu uebersetzt.

Windows: g++ aus MinGW-w64 (zum Beispiel MSYS2 oder w64devkit) muss im PATH sein. Ohne g++ meldet build() einen Fehler."""
import hashlib
import json  # v1.00
import os
import platform
import shutil
import subprocess
import tempfile

CORE = ["AnalogPattern.cpp", "Counter.cpp", "House.cpp", "Logic.cpp", "MobaLedLib.cpp", "RandFunc.cpp", "Schedule.cpp", "WeldingLight.cpp", "Helpers.cpp"]
STUB = ["Arduino.cpp", "FastLEDStub.cpp"]
FLAGS = ["-O2", "-std=gnu++17", "-fpermissive", "-w", "-include", "cstdio", "-include", "Arduino.h"]  # v1.00: Helpers.cpp braucht vsnprintf und Serial ohne eigenes Include
SOURCE_EXT = (".h", ".hpp", ".cpp")


BLOCKED_WINERRORS = (1260, 4551)  # v1.00: Windows (Anwendungssteuerung, Smart App Control) blockiert den Start


class BuildError(Exception):
    pass


class CacheMissing(BuildError):  # v1.01: kein fertiger Bau fuer die aktuellen Quellen, und kein Neubau erlaubt
    pass  # v1.01


def lib_name():
    return "MobaLedLibWrapper.dll" if os.name == "nt" else "libMobaLedLibWrapper.so"


def short_path(path):
    """Windows: 8.3-Kurzform, wenn der Pfad Umlaute enthaelt (Benutzerprofil mit ü). Die Kurzform muss ASCII sein."""
    if os.name != "nt" or path.isascii():
        return path
    import ctypes
    buf = ctypes.create_unicode_buffer(1024)
    n = ctypes.windll.kernel32.GetShortPathNameW(path, buf, 1024)
    if n == 0 or not buf.value.isascii():
        raise BuildError("Der Pfad enthaelt Umlaute und hat keine 8.3-Kurzform (Windows-Einstellung NtfsDisable8dot3NameCreation): " + path)
    return buf.value


def source_files(folder):
    """Alle Quelldateien unter folder, sortiert (fuer den Hash)."""
    found = []
    for root, _dirs, files in os.walk(folder):
        for name in files:
            if name.lower().endswith(SOURCE_EXT):
                found.append(os.path.join(root, name))
    return sorted(found)


def source_hash(files, extra):
    """SHA-256 ueber den Inhalt aller Dateien (Pfad relativ ist nicht noetig, der Name steckt im Inhalt) und die Zusatzangaben."""
    digest = hashlib.sha256()
    for path in sorted(files):
        digest.update(os.path.basename(path).encode("utf-8") + b"\0")
        with open(path, "rb") as fh:
            digest.update(fh.read())
        digest.update(b"\0")
    digest.update(extra.encode("utf-8"))
    return digest.hexdigest()


def cache_dir_for(outdir, digest):
    return os.path.join(outdir, "cache_" + digest[:16])


def _first_line(text):
    lines = text.strip().splitlines()
    return lines[0] if lines else ""


STATE_FILE = "sim_cache_state.json"  # v1.00: liegt im Konfigurationsordner, je Plattform und Blatt der zuletzt benutzte Cache


def _load_state(config_dir):  # v1.00
    try:
        with open(os.path.join(config_dir, STATE_FILE), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def remember_cache(outdir, sheet, cache_name):  # v1.00: den benutzten Cache dieses Blatts merken
    config_dir = os.path.dirname(os.path.abspath(outdir))
    state = _load_state(config_dir)
    state.setdefault(os.path.basename(outdir), {})[sheet or "_"] = cache_name
    with open(os.path.join(config_dir, STATE_FILE), "w", encoding="utf-8") as fh:
        json.dump(state, fh, ensure_ascii=False, indent=1)


def referenced_caches(outdir):  # v1.00: Namen der Cache-Ordner, die ein Blatt dieser Plattform zuletzt benutzt hat
    state = _load_state(os.path.dirname(os.path.abspath(outdir)))
    return set(state.get(os.path.basename(outdir), {}).values())


def prune_caches(outdir, keep_dir):  # v1.00: Cache-Ordner, die zu einem frueheren Stand gehoeren, entfernen; gesperrte (laufende) DLLs bleiben
    if not os.path.isdir(outdir):
        return
    keep = os.path.abspath(keep_dir)
    kept_names = referenced_caches(outdir) | {os.path.basename(keep)}  # v1.00: Caches der Blaetter bleiben
    for name in os.listdir(outdir):
        path = os.path.join(outdir, name)
        if name.startswith("cache_") and os.path.isdir(path) and os.path.abspath(path) != keep and name not in kept_names:
            shutil.rmtree(path, ignore_errors=True)


def prune_at_start(config_dir):  # v1.00: beim Programmstart; je Plattform-Ordner (win_..., linux_...) nur den neuesten cache_-Ordner behalten
    removed = []
    if not os.path.isdir(config_dir):
        return removed
    for plat in os.listdir(config_dir):
        plat_dir = os.path.join(config_dir, plat)
        if not os.path.isdir(plat_dir) or not (plat.startswith("win_") or plat.startswith("linux_")):
            continue
        caches = [os.path.join(plat_dir, n) for n in os.listdir(plat_dir)
                  if n.startswith("cache_") and os.path.isdir(os.path.join(plat_dir, n))]
        if len(caches) < 2:
            continue
        newest = max(caches, key=os.path.getmtime)
        keep_names = referenced_caches(plat_dir) or {os.path.basename(newest)}  # v1.00: gemerkte Caches der Blaetter, sonst den neuesten
        for path in caches:
            if os.path.basename(path) not in keep_names:
                shutil.rmtree(path, ignore_errors=True)
                if not os.path.exists(path):
                    removed.append(path)
    return removed


def build(lib_src, stub_dir, wrapper, ext_file, ext_dirs, outdir, cxx="g++", notify=None, sheet=None, allow_build=True):  # v1.00: sheet = Tabellenblatt; v1.01: allow_build=False baut nicht neu
    """Simulator bauen (oder den vorhandenen Cache nehmen). Rueckgabe: Pfad der fertigen Bibliothek."""
    tool = shutil.which(cxx)
    if tool is None:
        raise BuildError("Der C++-Übersetzer '" + cxx + "' fehlt. Linux: sudo apt install build-essential. "
                         "Windows: im Dialog den Download bestaetigen oder mit \"Pfad angeben\" einen vorhandenen g++ waehlen.")  # v1.00
    try:  # v1.00
        ver = subprocess.run([tool, "--version"], capture_output=True, text=True)  # v1.00
    except OSError as e:  # v1.00
        if getattr(e, "winerror", None) in BLOCKED_WINERRORS:  # v1.00: Windows blockiert den Start
            raise BuildError("Windows blockiert den C++-Übersetzer g++ (Smart App Control oder Anwendungssteuerung): " + tool + ". "  # v1.00
                             "Die Extensions laufen dann nicht; der Simulator nimmt die vorkompilierte Version ohne Extensions. "  # v1.00
                             "Die Einstellung liegt bei Windows: Einstellungen > Datenschutz & Sicherheit > Windows-Sicherheit > App- und Browsersteuerung.")  # v1.00
        raise  # v1.00
    version = _first_line(ver.stdout)
    lib_files = source_files(lib_src) + source_files(stub_dir) + [wrapper, ext_file]
    for folder in ext_dirs:
        lib_files += source_files(folder)
    extra = "|".join([version, platform.machine(), platform.system(), " ".join(FLAGS)])
    digest = source_hash(lib_files, extra)
    dest = os.path.join(cache_dir_for(outdir, digest), lib_name())
    if os.path.isfile(dest):
        remember_cache(outdir, sheet, os.path.basename(os.path.dirname(dest)))  # v1.00
        prune_caches(outdir, os.path.dirname(dest))  # v1.00
        if allow_build and notify is not None:  # v1.01: Setup simulieren: Hinweis, dass kein Neubau noetig war
            notify("Simulator passt zu den aktuellen Quellen, der vorhandene Bau wird verwendet.")  # v1.01
        return dest
    if not allow_build:  # v1.01: nur Setup simulieren darf neu bauen
        raise CacheMissing("Der Simulator passt nicht zu den aktuellen Quellen und ist dafuer noch nicht gebaut. Mit Setup simulieren wird er neu gebaut.")  # v1.01
    if notify is not None:  # v1.00: nur bei einem Neubau, nicht bei einem Cache-Treffer
        notify("Der Simulator wird neu gebaut, weil sich die Quellen oder die Extensions geändert haben (einige Sekunden).")
        notify("Simulator-DLL wird gebaut: Compiler " + tool + " -> " + dest)  # v1.00

    tmp = tempfile.mkdtemp(prefix="mll_sim_")
    try:
        tmp_s = short_path(tmp)            # alles ab hier mit ASCII-Pfaden an g++
        src = os.path.join(tmp_s, "src")
        stub = os.path.join(tmp_s, "stub")
        inc = os.path.join(tmp_s, "inc")
        ext = os.path.join(tmp_s, "ext")
        for folder in (src, stub, inc, ext):
            os.makedirs(folder, exist_ok=True)
        shutil.copytree(lib_src, src, dirs_exist_ok=True)
        shutil.copytree(stub_dir, stub, dirs_exist_ok=True)
        shutil.copy2(wrapper, os.path.join(stub, os.path.basename(wrapper)))
        shutil.copy2(ext_file, os.path.join(ext, "sim_extensions.cpp"))
        ext_include = []
        for index, folder in enumerate(ext_dirs):
            target = os.path.join(ext, "e" + str(index))
            shutil.copytree(folder, target, dirs_exist_ok=True)
            ext_include.append("-I" + target)
        # Get_Input ist in der Bibliothek 'inline' definiert; der Wrapper ruft es von aussen auf (MSVC erzeugt die Funktion, g++ nicht)
        mobacpp = os.path.join(src, "MobaLedLib.cpp")
        with open(mobacpp, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        text = text.replace("inline int8_t MobaLedLib_C::Get_Input", "int8_t MobaLedLib_C::Get_Input")
        with open(mobacpp, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        # FastLED.h wird hier selbst erzeugt (Gross-/Kleinschreibung der Dateinamen ist bei Updates und ZIP-Programmen unsicher)
        for name in ("FastLED.h", "FASTLed.h"):
            with open(os.path.join(inc, name), "w", encoding="utf-8") as fh:
                fh.write('#include "FastLEDStub.h"\n')
        out = os.path.join(tmp_s, lib_name())
        args = [tool, "-shared", "-fPIC"] + FLAGS + ["-I" + src, "-I" + inc, "-I" + stub] + ext_include
        args += [os.path.join(src, name) for name in CORE]
        args += [os.path.join(stub, name) for name in STUB]
        args += [os.path.join(stub, os.path.basename(wrapper)), os.path.join(ext, "sim_extensions.cpp")]
        if os.name == "nt":
            args += ["-static"]   # v1.00: DLL ohne MinGW-Laufzeit (libgcc, libstdc++, libwinpthread) im PATH
        args += ["-o", out]
        res = subprocess.run(args, capture_output=True, text=True, cwd=tmp_s)
        if res.returncode != 0:
            tail = "\n".join((res.stdout + res.stderr).strip().splitlines()[-12:])
            raise BuildError("Der Simulator konnte nicht gebaut werden:\n" + tail)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(out, dest)
        remember_cache(outdir, sheet, os.path.basename(os.path.dirname(dest)))  # v1.00
        prune_caches(outdir, os.path.dirname(dest))  # v1.00: frueheren Stand entfernen
        return dest
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
