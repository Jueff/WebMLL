# Datei-Version: 1.00 (2026-12-13) - compiler_install.py
# ----------------------------------------------------------------------------------------------
# Name:           compiler_install.py
# Path:           simulator_linux/compiler_install.py
# Version:        1.00
# Last Update:    2026-12-13
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-13  Simulator: Extensions, Cache, Compiler-Anbindung (Pull Request, siehe Beschreibung)
#                     Download der WinLibs-ZIP-Datei (GCC 15.2.0, MinGW-w64 14.0.0) nach Zustimmung im Programm,
#                     SHA-256 und Groesse aus der GitHub-Release-Seite, sicheres Entpacken. Linux/macOS: nur Hinweis.
# ----------------------------------------------------------------------------------------------
"""C++-Compiler fuer den Simulator mit Extensions.

Gesucht wird g++ im PATH. Unter Windows kann webMLL die Datei WinLibs (GCC 15.2.0, MinGW-w64 14.0.0, Thread-Modell posix)
nach Zustimmung des Anwenders herunterladen. Die Pruefsumme stammt von der GitHub-Release-Seite
(brechtsanders/winlibs_mingw, Release 15.2.0posix-14.0.0-msvcrt-r7). Die Datei wird erst nach der Pruefung entpackt.
Unter Linux und macOS gibt es keinen Download: der Compiler kommt aus der Distribution (Hinweis, siehe install_hint)."""
import hashlib
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile

WINLIBS_RELEASE = "15.2.0posix-14.0.0-msvcrt-r7"
WINLIBS_URL = "https://github.com/brechtsanders/winlibs_mingw/releases/download/" + WINLIBS_RELEASE + "/"

# Groesse und SHA-256 je Datei: GitHub-Release-API (Feld size und digest), Stand 2026-12-13
DOWNLOADS = {
    "win64": {
        "file": "winlibs-x86_64-posix-seh-gcc-15.2.0-mingw-w64msvcrt-14.0.0-r7.zip",
        "size": 268317266,
        "sha256": "9cd587d91ee7910dd8f9087e4bf9ac6b59a7ee594e1360601ba8a05355b9cefa",
        "dir": "winlibs-x64",
    },
    "win32": {
        "file": "winlibs-i686-posix-dwarf-gcc-15.2.0-mingw-w64msvcrt-14.0.0-r7.zip",
        "size": 267660403,
        "sha256": "ed7fb2db387834849af00216a609d36b3d65730ba28ca73c7d759360edaeb913",
        "dir": "winlibs-x86",
    },
}

CHUNK = 1024 * 1024


class InstallError(Exception):
    """Fehler beim Einrichten des Compilers; die Meldung ist fuer den Anwender gedacht."""


def platform_key():
    """'win64' oder 'win32' (nach der Bitbreite von Python, weil die DLL in diesen Prozess geladen wird), sonst 'other'."""
    if os.name == "nt":
        return "win64" if sys.maxsize > 2 ** 32 else "win32"
    return "other"


def compiler_root():
    """Ordner fuer die heruntergeladenen Compiler. Nur ASCII-Pfade: Benutzernamen mit Umlaut (C:\\Users\\Jürgen) wuerden den Aufruf brechen."""
    base = os.environ.get("PROGRAMDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
    root = os.path.join(base, "MobaLedLibStudio", "compiler")
    if not root.isascii():
        raise InstallError("Der Ordner fuer den Compiler hat Sonderzeichen im Pfad: " + root)
    return root


def _gxx_name():
    return "g++.exe" if os.name == "nt" else "g++"


def find_in_folder(folder, max_depth=3):
    """g++ in einem Ordner suchen (bin-Unterordner), nicht tiefer als max_depth Ebenen."""
    if not folder or not os.path.isdir(folder):
        return None
    base_depth = folder.rstrip(os.sep).count(os.sep)
    for root, dirs, files in os.walk(folder):
        if root.count(os.sep) - base_depth >= max_depth:
            dirs[:] = []
        if _gxx_name() in files:
            return os.path.join(root, _gxx_name())
    return None


def installed_path(key=None):
    """Pfad zu einem frueher heruntergeladenen Compiler oder None."""
    key = key or platform_key()
    if key not in DOWNLOADS:
        return None
    try:
        root = compiler_root()
    except InstallError:
        return None
    return find_in_folder(os.path.join(root, DOWNLOADS[key]["dir"]))


def known_folders():
    """Windows: bekannte Ordner mit einem g++ (w64devkit, MSYS2). Nur Ordner, die es gibt."""
    if os.name != "nt":
        return []
    home = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    msys = os.environ.get("MSYS2_ROOT") or "C:\\msys64"
    folders = [
        "C:\\w64devkit\\bin",
        os.path.join(home, "tools", "w64devkit", "bin"),
        os.path.join(msys, "ucrt64", "bin"),
        os.path.join(msys, "mingw64", "bin"),
    ]
    return [f for f in folders if os.path.isfile(os.path.join(f, _gxx_name()))]


def _path_file():
    return os.path.join(compiler_root(), "gxx_path.txt")


def remembered_path():
    """Von Hand angegebener g++ (Auswahlfenster) oder None."""
    try:
        with open(_path_file(), encoding="utf-8") as fh:
            path = fh.read().strip()
    except (OSError, InstallError):
        return None
    return path or None


def remember_path(path):
    """Den von Hand angegebenen g++ merken. Nur ASCII-Pfade, sonst Fehler."""
    if not path.isascii():
        raise InstallError("Der Pfad hat Sonderzeichen, bitte den Kurzpfad (8.3) angeben.")
    os.makedirs(compiler_root(), exist_ok=True)
    with open(_path_file(), "w", encoding="utf-8") as fh:
        fh.write(path)


def pick_path_dialog():
    """Auswahlfenster fuer g++ auf diesem Rechner. Laeuft als eigener Python-Prozess (Tk im Server-Thread waere unsicher).
    Rueckgabe: gewaehlter Pfad oder '' (Abbrechen)."""
    code = ("import tkinter as tk, tkinter.filedialog as fd\n"
            "r = tk.Tk(); r.withdraw(); r.attributes('-topmost', True)\n"
            "p = fd.askopenfilename(title='g++ suchen', filetypes=[('g++', 'g++.exe g++'), ('Alle Dateien', '*.*')])\n"
            "print(p)\n")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, encoding="utf-8", errors="replace", timeout=900, env=env)  # v1.00: UTF-8, nicht cp1252
    except (OSError, subprocess.SubprocessError):
        return ""
    lines = r.stdout.strip().splitlines()
    return lines[-1].strip() if lines else ""


def find_compiler(key=None):
    """Vor dem Download pruefen: g++ im PATH, dann bekannte Ordner (w64devkit, MSYS2), dann der
    bereits heruntergeladene Compiler. Gefunden gilt nur, was startet. None, wenn nichts da ist."""
    candidates = []
    found = shutil.which(_gxx_name())
    if found:
        candidates.append(found)
    try:
        manual = remembered_path()  # v1.00: von Hand angegeben
    except InstallError:
        manual = None
    if manual:
        candidates.append(manual)
    candidates += [os.path.join(f, _gxx_name()) for f in known_folders()]
    kept = installed_path(key)
    if kept:
        candidates.append(kept)
    for path in candidates:
        if check_compiler(path):
            return _ascii_path(path)
    return None


def last_blocked_path():  # v1.00: g++ (Pfad), den Windows zuletzt blockiert hat, sonst None
    return _blocked_path


def _ascii_path(path):
    """Windows: Pfad mit Umlaut als 8.3-Kurzpfad (ASCII), sonst unveraendert. Der Aufruf von g++ bricht sonst bei Sonderzeichen."""
    if os.name != "nt" or path.isascii():
        return path
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(32768)
        n = ctypes.windll.kernel32.GetShortPathNameW(path, buf, 32768)
        short = buf.value if n else ""
    except (AttributeError, OSError):
        short = ""
    return short if short and short.isascii() else path


def install_hint():
    """Hinweis fuer Linux und macOS: wie der Compiler installiert wird (ohne Download durch webMLL)."""
    if sys.platform == "darwin":
        return "macOS: Terminal öffnen und 'xcode-select --install' ausführen (Befehlszeilenwerkzeuge)."
    return ("Linux: Debian, Ubuntu, Raspberry Pi OS: 'sudo apt install build-essential'. "
            "Fedora: 'sudo dnf install gcc-c++'. Danach webMLL neu starten.")


def download(url, dest, size, sha256, timeout=60, progress=None):
    """Datei laden, Groesse und SHA-256 pruefen; erst dann liegt sie unter dest. Bei Fehler bleibt nichts zurueck."""
    part = dest + ".part"
    digest = hashlib.sha256()
    count = 0
    try:
        with urllib.request.urlopen(url, timeout=timeout) as src, open(part, "wb") as dst:
            while True:
                block = src.read(CHUNK)
                if not block:
                    break
                dst.write(block)
                digest.update(block)
                count += len(block)
                if progress:
                    progress(count, size)
    except OSError as e:
        _remove(part)
        raise InstallError("Download fehlgeschlagen: " + str(e))
    if count != size:
        _remove(part)
        raise InstallError("Download unvollständig: %d von %d Bytes" % (count, size))
    if digest.hexdigest() != sha256:
        _remove(part)
        raise InstallError("Prüfsumme stimmt nicht (SHA-256). Die Datei wird nicht verwendet.")
    os.replace(part, dest)


def _remove(path):
    try:
        os.remove(path)
    except OSError:
        pass


def unblock(path):
    """v1.07: Windows-Internetmarkierung (Zone.Identifier, 'Mark of the Web') vom Archiv entfernen. Sonst blockiert
    Smart App Control die entpackten Dateien. Fehlt die Markierung oder ist es kein Windows, passiert nichts."""
    if os.name != "nt":
        return
    try:
        os.remove(path + ":Zone.Identifier")
    except OSError:
        pass


def extract_zip(zip_path, target):
    """ZIP in einen neuen Ordner entpacken. Pfade mit '..' oder absolute Pfade werden abgelehnt."""
    os.makedirs(target, exist_ok=True)
    real_target = os.path.realpath(target)
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            name = info.filename.replace("\\", "/")
            if name.startswith("/") or ":" in name.split("/")[0] or ".." in name.split("/"):
                raise InstallError("Unzulässiger Pfad im Archiv: " + info.filename)
            out = os.path.realpath(os.path.join(real_target, *name.split("/")))
            if not out.startswith(real_target + os.sep) and out != real_target:
                raise InstallError("Unzulässiger Pfad im Archiv: " + info.filename)
        zf.extractall(target)


BLOCKED_WINERRORS = (1260, 4551)  # v1.00: Windows (Anwendungssteuerung, Smart App Control) blockiert den Start
_blocked_path = None  # v1.00: zuletzt gepruefter Pfad, den Windows blockiert hat


def check_compiler(path):
    """Startet g++ --version. True, wenn der Compiler antwortet."""
    global _blocked_path
    try:
        r = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=60)
    except OSError as e:
        if getattr(e, "winerror", None) in BLOCKED_WINERRORS:  # v1.00
            _blocked_path = path  # v1.00
        return False
    except subprocess.SubprocessError:
        return False
    text = r.stdout.lower()  # v1.00: WinLibs meldet "MinGW-W64 ... g++", nicht "GCC"
    return r.returncode == 0 and ("g++" in text or "gcc" in text)  # v1.00


def install(key=None, url=None, progress=None, verify=check_compiler):
    """Compiler herunterladen, pruefen, entpacken. Rueckgabe: Pfad zu g++. url nur fuer Tests (lokaler Server)."""
    key = key or platform_key()
    if key not in DOWNLOADS:
        raise InstallError("Für diese Plattform gibt es keinen Download. " + install_hint())
    spec = DOWNLOADS[key]
    root = compiler_root()
    os.makedirs(root, exist_ok=True)
    existing = installed_path(key)
    if existing:
        return existing
    archive = os.path.join(root, spec["file"])
    if not (os.path.isfile(archive) and os.path.getsize(archive) == spec["size"]):
        download(url or WINLIBS_URL + spec["file"], archive, spec["size"], spec["sha256"], progress=progress)
    target = os.path.join(root, spec["dir"])
    tmp = target + ".tmp"
    if os.path.isdir(tmp):
        shutil.rmtree(tmp, ignore_errors=True)
    unblock(archive)  # v1.00: Internetmarkierung vor dem Entpacken entfernen
    extract_zip(archive, tmp)
    gxx = find_in_folder(tmp)
    if gxx is None:
        shutil.rmtree(tmp, ignore_errors=True)
        raise InstallError("Im Archiv wurde kein g++ gefunden.")
    if os.path.isdir(target):
        shutil.rmtree(target, ignore_errors=True)
    os.replace(tmp, target)
    gxx = find_in_folder(target)
    if verify and not verify(gxx):
        raise InstallError("Der heruntergeladene Compiler startet nicht: " + gxx)
    _remove(archive)  # das ZIP ist nach dem Entpacken nicht mehr noetig
    return gxx
