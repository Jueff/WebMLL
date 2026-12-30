# Datei-Version: 1.02 (2026-12-30) - web_start.py
# ----------------------------------------------------------------------------------------------
# Name:           web_start.py
# Path:           _web/web_start.py
# Version:        1.02
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-30  Ohne MLL_BROWSER: eine als App installierte Oberflaeche (Chrome/Edge, am Mac auch Safari; Name MobaLedLib Studio) wird selbst gesucht und geoeffnet. Zeilen mit '# v1.02'
#   1.01  2026-12-30  MLL_BROWSER und BROWSER gelten auch unter Windows (vor dem Standardbrowser), auch mit Anfuehrungszeichen oder als ganzer Pfad mit Leerzeichen. Zeilen mit '# v1.01'
#   1.00  2026-12-24  Neu (Version 6.67, Issue 234): Startparameter, Port, Browser und Neustart aus webmobaledlib.py (main() bleibt dort)
# ----------------------------------------------------------------------------------------------
"""Start des Programms: Startparameter, Port pruefen, Browser oeffnen, Neustart nach einem Update.

Der Ablauf (main) steht in webmobaledlib.py und benutzt die Funktionen von hier."""
import argparse
import json
import logging
import os
import re
import shutil
import socket
import subprocess
import sys
import time

import userdata
import win_console

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
logger = logging.getLogger("webmobaledlib")


def start_message(text: str, error: bool = True) -> bool:  # v6.26
    """Meldung beim Start als Fenster, wenn das Programm unter Windows ohne Konsolenfenster laeuft (sonst steht sie in der Konsole)"""  # v6.26
    return bool(win_console.message(text, error))  # v6.26


def parse_arguments():
    """Startparameter (siehe --help)"""
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default=None,  # v1.77
                        help="Adresse, auf der der Server lauscht (0.0.0.0: im ganzen Netz erreichbar); Umgebung: MLL_HOST; sonst die Einstellung Zugriff aus dem Netz in den Programm Einstellungen")  # v1.77
    parser.add_argument("--port", type=int, default=int(os.environ.get("MLL_PORT", "8080")), help="Umgebung: MLL_PORT")
    parser.add_argument("--no-browser", action="store_true", default=os.environ.get("MLL_NO_BROWSER") == "1",
                        help="Browser nicht automatisch oeffnen (Dienst ohne Bildschirm); Umgebung: MLL_NO_BROWSER=1")
    parser.add_argument("--loglevel", help="Stufe der Protokolldatei: DEBUG (Standard), INFO, WARNING, ERROR, CRITICAL; Umgebung: MLL_LOGLEVEL")
    parser.add_argument("--logfile", help="Name der Protokolldatei (im Datenordner; Standard webmobaledlib.log), \"stdout\" = keine Datei; Umgebung: MLL_LOGFILE")
    parser.add_argument("--restart", action="store_true", help=argparse.SUPPRESS)      # intern: nach einem Update auf das Ende der alten Instanz warten
    parser.add_argument("--open-if-running", action="store_true",
                        help="Laeuft die Oberflaeche schon, nur den Browser oeffnen und beenden (fuer die Starter unter Windows/macOS)")
    return parser.parse_known_args()[0]


def wait_for_old_instance(host: str, port: int) -> None:
    """Neustart nach einem Update: warten, bis die alte Instanz beendet ist (Port frei), hoechstens 120 s"""
    logger.info("Neustart: warte auf das Ende der alten Instanz (Port %s)", port)  # v5.69
    for _n in range(120):  # v5.69
        if not port_in_use(host, port):
            logger.info("Neustart: Port %s ist frei nach %s s", port, _n)  # v5.69
            break
        time.sleep(1.0)
    else:  # v5.69
        logger.error("Neustart: die alte Instanz hat den Port %s nach 120 s nicht freigegeben", port)  # v5.69


def running_instance_info(host: str, port: int):
    """Version und Prozessnummer der Instanz, die schon auf dem Port laeuft. None: keine Antwort oder eine aeltere Version ohne diese Abfrage"""
    import urllib.request
    check_host = "127.0.0.1" if host in ("", "0.0.0.0") else host
    try:
        with urllib.request.urlopen(f"http://{check_host}:{port}/mll-version", timeout=3) as resp:
            lines = resp.read().decode("utf-8", "replace").split("\n")
            if resp.status == 200 and lines[0].startswith("webmobaledlib "):
                return {"version": lines[0][len("webmobaledlib "):].strip(), "pid": lines[1].strip() if len(lines) > 1 else "?"}
    except Exception:                                   # noqa: BLE001  (nicht erreichbar, 404 einer alten Version, kein Programm von uns)
        pass
    return None


def port_owner(port: int) -> str:  # v6.21
    """Programm, das den Port belegt (Issue 126: ein fremdes Programm hielt 8080 besetzt): 'Name (Prozess 1234)', sonst ''. Darf nie scheitern."""  # v6.21
    try:  # v6.21
        if os.name == "nt":  # v6.21
            hidden = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}  # v6.21
            out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, timeout=10, **hidden).stdout  # v6.21
            pid = ""  # v6.21
            for line in out.splitlines():  # v6.21: lauschender Port: fremde Adresse 0.0.0.0:0 (unabhaengig von der Sprache von netstat)
                parts = line.split()  # v6.21
                if len(parts) >= 5 and parts[1].endswith(f":{port}") and parts[2] in ("0.0.0.0:0", "[::]:0"):  # v6.21
                    pid = parts[-1]  # v6.21
                    break  # v6.21
            if not pid.isdigit():  # v6.21
                return ""  # v6.21
            out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=10, **hidden).stdout  # v6.21
            name = out.strip().split(",")[0].strip('"') if out.strip().startswith('"') else ""  # v6.21
            return f"{name or '?'} (Prozess {pid})"  # v6.21
        if shutil.which("ss"):  # v6.21: Linux, Raspberry Pi (Name und Nummer nur fuer eigene Prozesse ohne sudo)
            out = subprocess.run(["ss", "-ltnpH", f"sport = :{port}"], capture_output=True, text=True, timeout=10).stdout  # v6.21
            m = re.search(r'users:\(\("([^"]+)",pid=(\d+)', out)  # v6.21
            if m:  # v6.21
                return f"{m.group(1)} (Prozess {m.group(2)})"  # v6.21
        if shutil.which("lsof"):  # v6.21: macOS
            out = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-Fpc"], capture_output=True, text=True, timeout=10).stdout  # v6.21
            pid = next((line[1:] for line in out.splitlines() if line.startswith("p")), "")  # v6.21
            name = next((line[1:] for line in out.splitlines() if line.startswith("c")), "")  # v6.21
            if pid:  # v6.21
                return f"{name or '?'} (Prozess {pid})"  # v6.21
    except Exception:                                   # noqa: BLE001  # v6.21
        logger.debug("Programm auf Port %s nicht ermittelt", port, exc_info=True)  # v6.21
    return ""  # v6.21


def notify_user(text: str) -> None:
    """Meldung auch zeigen, wenn kein Terminal da ist (Start per Symbol): Linux notify-send, macOS Mitteilung, Windows ohne Konsolenfenster ein Fenster"""  # v6.26
    try:
        if sys.platform.startswith("linux") and shutil.which("notify-send"):
            subprocess.Popen(["notify-send", "-a", "MobaLedLib Studio", "MobaLedLib Studio", text])  # v5.09
        elif sys.platform == "darwin":
            subprocess.Popen(["osascript", "-e", f"display notification {json.dumps(text)} with title \"MobaLedLib Studio\""])  # v5.09
        elif os.name == "nt":  # v6.26
            start_message(text, error=False)  # v6.26: Windows ohne Konsolenfenster: Fenster mit der Meldung
    except OSError:
        pass

# Browser, die unter Linux probiert werden, wenn der Standardweg (xdg-open) nichts oeffnet. Die Chromium-Familie zuerst: Nur dort gibt es "Speichern unter".
KNOWN_BROWSERS = ("google-chrome", "google-chrome-stable", "chrome", "chromium", "chromium-browser", "brave-browser", "brave", "brave-browser-stable",
                  "microsoft-edge", "microsoft-edge-stable", "vivaldi", "vivaldi-stable", "opera", "firefox", "epiphany", "falkon")


def _run_opener(cmd: list, timeout: float = 3.0) -> bool:
    """Befehl zum Oeffnen starten. Endet er mit Fehler (zum Beispiel xdg-open ohne eingetragenen Standardbrowser), gilt das als gescheitert.
    Laeuft er nach dem Zeitlimit noch (ein Browser, der in diesem Prozess weiterlaeuft), gilt es als geoeffnet."""
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=(os.name != "nt"))
    except OSError:
        return False
    try:
        return proc.wait(timeout=timeout) == 0
    except subprocess.TimeoutExpired:
        return True


def _browser_command(entry: str) -> list:  # v1.01
    """Eintrag aus MLL_BROWSER/BROWSER in Programm und Argumente zerlegen. Leer: Programm nicht gefunden."""  # v1.01
    import shlex  # v1.01
    if shutil.which(entry.strip().strip('"')):                        # nur ein Programm, auch ein Pfad mit Leerzeichen ohne Anfuehrungszeichen  # v1.01
        return [entry.strip().strip('"')]  # v1.01
    try:  # v1.01
        parts = shlex.split(entry, posix=(os.name != "nt"))  # v1.01
    except ValueError:                                                # Anfuehrungszeichen nicht geschlossen  # v1.01
        return []  # v1.01
    if os.name == "nt":                                               # ohne posix bleiben die Anfuehrungszeichen stehen  # v1.01
        parts = [p.replace('"', "") for p in parts]  # v1.01
    return parts if parts and shutil.which(parts[0]) else []  # v1.01


APP_URL = "http://localhost:8080"  # v1.02: nur fuer diese Adresse, eine installierte App gehoert zu genau einer Adresse
# v1.02: Verknuepfungen "MobaLedLib Studio*.lnk" mit --app-id im Startmenue und auf dem Desktop, die neueste zuerst
_APP_SEARCH = (  # v1.02
    "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $w=New-Object -ComObject WScript.Shell; "
    "Get-ChildItem ([Environment]::GetFolderPath('Programs')),([Environment]::GetFolderPath('Desktop')) -Recurse -Filter 'MobaLedLib Studio*.lnk' "
    "-ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | ForEach-Object { $s=$w.CreateShortcut($_.FullName); "
    "if ($s.Arguments -like '*--app-id=*') { $s.TargetPath + [char]9 + $s.Arguments } }")


def _find_mac_app(home: str) -> list:  # v1.02
    """App-Paket "MobaLedLib Studio.app" aus Chrome, Edge oder Safari (Zum Dock hinzufuegen), das neueste zuerst"""  # v1.02
    import plistlib  # v1.02
    apps = os.path.join(home, "Applications")  # v1.02
    paths = [os.path.join(apps, folder, "MobaLedLib Studio.app") for folder in ("", "Chrome Apps.localized", "Edge Apps.localized")]  # v1.02
    for path in sorted((p for p in paths if os.path.isdir(p)), key=os.path.getmtime, reverse=True):  # v1.02
        try:  # v1.02
            with open(os.path.join(path, "Contents", "Info.plist"), "rb") as handle:  # v1.02
                info = plistlib.load(handle)  # v1.02
        except (OSError, ValueError):  # v1.02
            continue  # v1.02
        if "CrAppModeShortcutID" in info or str(info.get("CFBundleIdentifier", "")).startswith("com.apple.Safari.WebApp"):  # v1.02: nur Web-Apps
            return ["open", path]  # v1.02
    return []  # v1.02


def _find_linux_app(folder: str) -> list:  # v1.02
    """Starter (.desktop) einer Chrome-, Chromium-, Edge- oder Brave-App mit dem Namen MobaLedLib Studio, der neueste zuerst"""  # v1.02
    import glob  # v1.02
    import shlex  # v1.02
    for path in sorted(glob.glob(os.path.join(glob.escape(folder), "*.desktop")), key=os.path.getmtime, reverse=True):  # v1.02
        entry, section = {}, ""  # v1.02
        try:  # v1.02
            with open(path, encoding="utf-8", errors="replace") as handle:  # v1.02
                for line in handle:  # v1.02
                    line = line.strip()  # v1.02
                    if line.startswith("["):  # v1.02
                        section = line  # v1.02
                    elif section == "[Desktop Entry]" and "=" in line:  # nicht die Zusatzaktionen  # v1.02
                        key, _eq, value = line.partition("=")  # v1.02
                        entry[key] = value  # v1.02
            if entry.get("Name") != "MobaLedLib Studio" or "--app-id=" not in entry.get("Exec", ""):  # v1.02: ohne --app-id ist es unser eigener Starter
                continue  # v1.02
            parts = [p for p in shlex.split(entry["Exec"]) if not re.fullmatch("%[a-zA-Z]", p)]  # v1.02: Platzhalter wie %U weglassen
        except (OSError, ValueError):  # v1.02
            continue  # v1.02
        if parts and shutil.which(parts[0]):  # v1.02
            return parts  # v1.02
    return []  # v1.02


def find_browser_app() -> list:  # v1.02
    """Befehl (Programm und Argumente) der als App installierten Oberflaeche, sonst []. Darf nie scheitern."""  # v1.02
    try:  # v1.02
        if sys.platform == "darwin":  # v1.02
            return _find_mac_app(os.path.expanduser("~"))  # v1.02
        if os.name != "nt":  # v1.02
            data = os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")  # v1.02
            return _find_linux_app(os.path.join(data, "applications"))  # v1.02
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _APP_SEARCH], capture_output=True, encoding="utf-8",  # v1.02
                             errors="replace", timeout=15, stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout  # v1.02
        for line in out.splitlines():  # v1.02
            target, _tab, arguments = line.strip().partition("\t")  # v1.02
            if re.split(r"[\\/]", target)[-1].lower() in ("chrome_proxy.exe", "msedge_proxy.exe") and os.path.isfile(target):  # nur diese Programme starten  # v1.02
                return [target] + [a.replace('"', "") for a in re.findall(r'(?:[^\s"]|"[^"]*")+', arguments)]  # v1.02
    except Exception:                                           # noqa: BLE001  # v1.02
        logger.debug("Suche nach der Browser-App fehlgeschlagen", exc_info=True)  # v1.02
    return []  # v1.02


def open_browser(url: str, timeout: float = 3.0) -> str:
    """Oeffnet die Adresse im Browser des Anwenders und gibt zurueck, auf welchem Weg das gelang (leer: gar nicht).
    Reihenfolge: Umgebungsvariable MLL_BROWSER (Programm, auch mit Argumenten), BROWSER, die installierte App (nur APP_URL), dann der Standardbrowser des Systems (Windows: Standard-App,
    macOS: open, Linux: xdg-open, gio open, sensible-browser, x-www-browser), dann bekannte Browser (Chrome, Chromium, Brave, Edge, Vivaldi, Opera,
    Firefox ...) und zuletzt das Modul webbrowser von Python. Ein Weg, der mit Fehler endet, wird uebersprungen."""
    # import shlex  # v1.01 (entfallen: jetzt in _browser_command)
    candidates = []
    for var in ("MLL_BROWSER", "BROWSER"):
        for entry in filter(None, os.environ.get(var, "").split(os.pathsep)):
            # parts = shlex.split(entry, posix=(os.name != "nt"))  # v1.01 (entfallen)
            # if parts and shutil.which(parts[0]):  # v1.01 (entfallen)
            parts = _browser_command(entry)  # v1.01
            if parts:  # v1.01
                candidates.append((f"{var} ({parts[0]})", [a.replace("%s", url) for a in parts] if any("%s" in a for a in parts) else parts + [url]))
    app = find_browser_app() if url == APP_URL and not candidates else []  # v1.02
    if app:  # v1.02: ohne Adresse, die App kennt sie selbst
        candidates.append(("installierte App", app))  # v1.02
    if os.name == "nt":
        pass                                                   # v1.02: ohne diese Zeile waere der Zweig leer
        # pass                                                   # Standard-App erst nach MLL_BROWSER/BROWSER (unten)  # v1.01  # v1.02 (entfallen)
    elif sys.platform == "darwin":
        candidates.append(("open (macOS)", ["open", url]))
    else:
        for name, cmd in (("xdg-open", ["xdg-open", url]), ("gio open", ["gio", "open", url]), ("sensible-browser", ["sensible-browser", url]),
                          ("x-www-browser", ["x-www-browser", url])):
            if shutil.which(cmd[0]):
                candidates.append((name, cmd))
        candidates += [(b, [b, url]) for b in KNOWN_BROWSERS if shutil.which(b)]
    for name, cmd in candidates:
        if _run_opener(cmd, timeout):
            return name
        logger.info("Browser-Aufruf ueber %s hat nicht geklappt", name)
    if os.name == "nt":  # v1.01
        try:  # v1.01
            os.startfile(url)                                  # noqa: S606  Standard-App fuer Webadressen  # v1.01
            return "Standardbrowser (Windows)"  # v1.01
        except OSError:  # v1.01
            pass  # v1.01
    try:
        import webbrowser
        if webbrowser.open(url):
            return "webbrowser (Python)"
    except Exception:                                           # noqa: BLE001
        logger.debug("webbrowser.open fehlgeschlagen", exc_info=True)
    return ""


def browser_host(host: str) -> str:  # v1.66
    """Adresse, mit der der Browser auf DIESEM Rechner den Server erreicht. Bei 0.0.0.0 (alle Adressen) localhost, sonst die Adresse, auf der der Server
    lauscht: Mit MLL_HOST=192.168.x.x lauscht er nicht auf localhost (Browser: Seite nicht gefunden)."""
    if host in ("", "0.0.0.0", "::", "127.0.0.1", "localhost"):                   # der Standard 127.0.0.1 bleibt bei localhost: gleiche Adresse wie bisher  # v1.66
        return "localhost"  # v1.66
    return f"[{host}]" if ":" in host and not host.startswith("[") else host  # v1.66


def open_browser_when_ready(host: str, port: int) -> None:
    """Wartet im Hintergrund, bis der Server Anfragen annimmt, und oeffnet dann den Browser (wie NiceGUI mit show=True, aber mit open_browser)."""
    check_host = "127.0.0.1" if host in ("", "0.0.0.0") else host

    def worker():
        for _ in range(480):                                    # bis zu 4 Minuten (langsamer Start)
            try:
                socket.create_connection((check_host, port), timeout=0.5).close()
                break
            except OSError:
                time.sleep(0.5)
        else:
            return
        url = f"http://{browser_host(host)}:{port}"  # v1.66
        method = open_browser(url)
        if method:
            logger.info("Browser geoeffnet (%s): %s", method, url)
        else:
            msg = f"Der Browser konnte nicht geoeffnet werden. Bitte die Adresse von Hand eingeben: {url}   (anderer Browser: Umgebungsvariable MLL_BROWSER)"
            logger.warning(msg)
            print("\n" + msg)
            notify_user(msg)

    import threading
    threading.Thread(target=worker, name="browser-oeffnen", daemon=True).start()


def spawn_restart() -> bool:
    """Neuen Prozess starten, der wartet, bis dieser beendet ist (--restart), und dann den Server startet (nach einem Update).
    Dieselben Argumente (Adresse, Port ...), ohne Browser: Der offene Reiter laedt sich selbst neu."""
    keep = [a for a in sys.argv[1:] if a not in ("--open-if-running", "--no-browser", "--restart")]
    cmd = [sys.executable, os.path.join(PROJECT, "webmobaledlib.py"), *keep, "--restart", "--no-browser"]
    try:
        log = open(os.path.join(userdata.data_dir(), "webmobaledlib-console.log"), "ab")
        kwargs = {"stdin": subprocess.DEVNULL, "stdout": log, "stderr": log, "cwd": PROJECT, "env": dict(os.environ, MLL_HEADLESS="1")}
        if os.name == "nt":
            kwargs["creationflags"] = 0x00000008 | 0x00000200          # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        proc = subprocess.Popen(cmd, **kwargs)  # v5.69
        logger.info("Neustart vorbereitet (neuer Prozess %s): %s", proc.pid, " ".join(cmd))  # v5.69
        return True
    except OSError:
        logger.exception("Neustart: der neue Prozess konnte nicht gestartet werden")
        return False


def port_in_use(host: str, port: int) -> bool:
    check_host = "127.0.0.1" if host in ("", "0.0.0.0") else host
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex((check_host, port)) == 0


def lan_addresses() -> list[str]:
    """IPv4-Adressen dieses Rechners im Netz (fuer die Anzeige beim Start)"""
    found = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))                 # es wird nichts gesendet, nur die Route bestimmt
            found.append(s.getsockname()[0])
    except OSError:
        pass
    return [a for a in found if not a.startswith("127.")]
