# Datei-Version: 1.02 (2026-12-24) - test_firmware_build.py
# ----------------------------------------------------------------------------------------------
# Name:           test_firmware_build.py
# Path:           test_firmware_build.py
# Version:        1.02
# Last Update:    2026-12-24
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-18  Neu: Firmware-Varianten bauen (Nano, Pico, ESP32, ESP32-S3 mit DCC; ESP32 mit DCC und DMX, Selectrix, LNet, CAN; ohne und mit schnellem Upload; OTA-Firmware). Zeilen mit '# v1.00'
#   1.01  2026-12-21  Konfigurationstests: Platinen-Gruppen (Nano, Pico, ESP32, ESP32-S3), je Platine nur die passende Variante (Nano ohne schnellen Upload, sonst schnell), Konfigurationen in ihrem Blattnamen laden, Fehlerzeilen des Build-Protokolls, Dauer je Lauf. Zeilen mit '# v1.01'
#   1.02  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_firmware_build.py [-v]

Erzeugt die Kopfdatei jeder Variante mit dem echten Generator (headless, Arbeitsmappe wie in test_esp32s3.py)
in einem eigenen temporaeren Ordner und uebersetzt sie mit PlatformIO (pio run -e <Umgebung>).
Der Quellordner LEDs_AutoProg im Repository wird nicht veraendert.

Varianten:
  Nano (nano_new, nano_old, nano_full)  DCC, ohne schnellen Upload (Schnelles Update gibt es nur fuer ESP32 und Pico)
  Pico                                   DCC, ohne und mit schnellem Upload (kein OTA)
  ESP32                                  DCC, ohne und mit schnellem Upload; mit schnellem Upload und OTA (initiale OTA-Firmware)
  ESP32 (Protokolle)                     mit schnellem Upload, ohne OTA: DCC mit DMX, Selectrix, LNet, CAN
  ESP32-S3 (esp32s3)                     DCC, ohne, mit schnellem Upload und mit OTA

Geprueft: Protokoll-Define, MLL_DYNAMIC_CONFIG (schneller Upload) und Konfigurationsdatei, Kompilieren mit PlatformIO,
bei OTA die Groesse der Firmware gegen den OTA-Steckplatz der Partitionstabelle.
Nicht geprueft: echte Hardware, Hochladen (USB oder WLAN), OTA-Upload, Oberflaeche (NiceGUI).
Die Builds brauchen PlatformIO mit installierten Plattformen und Internet fuer den ersten Lauf; ohne pio werden sie uebersprungen.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
LED_DIR = os.path.join(ROOT, "LEDs_AutoProg")
os.environ["MLL_HEADLESS"] = "1"
os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_fw_")
sys.path.insert(0, ROOT)
os.chdir(ROOT)

PIO_TIMEOUT = 1800          # Sekunden je Build (der erste ESP32-Lauf laedt Werkzeuge nach)
BUILD_CACHE_DIR = os.path.join(tempfile.gettempdir(), "mll_fw_build_cache" + os.environ.get("MLL_CACHE_SUFFIX", ""))  # Build-Ordner, ein Unterordner je Umgebung; Parallelgruppen bekommen eigene Wurzeln (MLL_CACHE_SUFFIX)
VERBOSE = any(a in ("-v", "--verbose") for a in sys.argv[1:]) or os.environ.get("MLL_VERBOSE") == "1"  # v1.01
PIO_ERROR_MARK = "  PIO> "  # v1.01: Kennzeichnung der Fehlerzeilen aus dem Build-Protokoll (Zusammenfassung im Parallellauf)
PIO_ERROR_PATTERN = re.compile(r"(?i)\berror\b|undefined reference|fatal|\*\*\*|no such file|not declared|was not declared")  # v1.01
PASSWORD = "mll-test-pw"    # nur fuer den Testlauf, kein echtes Passwort

# Name, Platine, Protokollseite, schneller Upload, OTA, DMX, PlatformIO-Umgebung
CASES = [
    ("nano_new",         "NANO_NEW",   "DCC",       False, False, False, "nano_new"),
    ("nano_old",         "NANO_OLD",   "DCC",       False, False, False, "nano_old"),
    ("nano_full",        "NANO_FULL",  "DCC",       False, False, False, "nano_full"),
    ("pico_v1",          "PICO",       "DCC",       False, False, False, "pico"),
    ("pico_schnell",     "PICO",       "DCC",       True,  False, False, "pico"),
    ("esp32_v1",         "ESP32",      "DCC",       False, False, False, "esp32"),
    ("esp32_schnell",    "ESP32",      "DCC",       True,  False, False, "esp32"),
    ("esp32_schnell_ota", "ESP32",     "DCC",       True,  True,  False, "esp32"),
    ("esp32_dcc_dmx",    "ESP32",      "DCC",       True,  False, True,  "esp32"),
    ("esp32_selectrix",  "ESP32",      "Selectrix", True,  False, False, "esp32"),
    ("esp32_lnet",       "ESP32",      "LNet",      True,  False, False, "esp32"),
    ("esp32_can",        "ESP32",      "CAN",       True,  False, False, "esp32"),
    ("esp32s3_v1",       "ESP32S3",    "DCC",       False, False, False, "esp32s3"),
    ("esp32s3_schnell",  "ESP32S3",    "DCC",       True,  False, False, "esp32s3"),
    ("esp32s3_schnell_ota", "ESP32S3", "DCC",       True,  True,  False, "esp32s3"),
]

PROTOCOL_DEFINE = {"DCC": "USE_PROTOCOL_DCC", "Selectrix": "USE_PROTOCOL_SELECTRIX", "LNet": "USE_PROTOCOL_LNET", "CAN": "USE_PROTOCOL_CAN"}


def pio_command():
    return shutil.which("pio")


class WorkbookTestCase(unittest.TestCase):
    """Eine Arbeitsmappe fuer alle Varianten (wie test_esp32s3.py)."""
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M30_Tools as M30
        import proggen.M28_Diverse as M28
        import proggen.M08_ARDUINO as M08
        import proggen.M06_Write_Header as M06
        import proggen.M42_Dyn_Config as M42
        import proggen.M18a_Load_PicoConfig as M18a
        cls.M18a = M18a
        import ExcelAPI.XLA_Application as P01
        cls.M02, cls.M25, cls.M30, cls.M28, cls.M08, cls.M06, cls.M42, cls.P01 = M02, M25, M30, M28, M08, M06, M42, P01
        cls._saved_workbook_path = M08.GetWorkbookPath

    @classmethod
    def tearDownClass(cls):
        cls.M08.GetWorkbookPath = cls._saved_workbook_path

    def generate(self, board_name, page, fast, dmx):
        """Erzeugt die Kopfdatei in einem neuen Ordner. Gibt den Ordner zurueck (mit LEDs_AutoProg, platformio.ini, libraries)."""
        M02, M25, M30, M42, M08, M06, P01 = self.M02, self.M25, self.M30, self.M42, self.M08, self.M06, self.P01
        return self.generate_board(getattr(M02, "BOARD_" + board_name), page, fast, dmx)

    def generate_board(self, board, page, fast, dmx):
        """Wie generate, aber mit der Platinen-Zeichenkette (z. B. aus einer geladenen Konfiguration)."""
        M02, M25, M30, M42, M08, M06, P01 = self.M02, self.M25, self.M30, self.M42, self.M08, self.M06, self.P01
        board_name = board
        out = tempfile.mkdtemp(prefix="mll_fw_")
        shutil.copytree(LED_DIR, os.path.join(out, "LEDs_AutoProg"), ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(os.path.join(ROOT, "libraries"), os.path.join(out, "libraries"), ignore=shutil.ignore_patterns("__pycache__", ".pio"))
        shutil.copytree(os.path.join(ROOT, "Boards"), os.path.join(out, "Boards"))  # boards_dir = Boards (z. B. nanoatmega328full)
        M08.GetWorkbookPath = lambda: out
        # Jede Protokollseite hat ein eigenes Blatt (DCC, Selectrix, LNet, CAN). Blatt waehlen, Spalten
        # festlegen (setzt BUILDOP_COL neu), dann erst die Platine eintragen; sonst landet sie in der falschen Spalte.
        P01.ActiveWorkbook.Sheets(page).Select()
        M25.Make_sure_that_Col_Variables_match()
        P01.CellDict[M02.SH_VARS_ROW, M25.BUILDOP_COL] = board
        M30.Clear_Platform_Parameter_Cache()
        M42.Set_Option(fast)
        row = M02.FirstDat_Row
        if dmx:
            P01.CellDict[row, M02.Enable_Col] = "x"
            P01.CellDict[row, M25.Config__Col] = "// Use_DMX512()"
            P01.CellDict[row, M25.LED_Cha_Col] = 0
        try:
            ok = M06.Create_HeaderFile(False, HeaderOnly=True, DynamicConfig=fast)
        finally:
            if dmx:
                P01.CellDict[row, M02.Enable_Col] = ""
                P01.CellDict[row, M25.Config__Col] = ""
        self.assertTrue(ok, "Create_HeaderFile ist fehlgeschlagen (Platine %s, Seite %s)" % (board_name, page))
        if not os.path.isfile(os.path.join(out, "platformio.ini")):
            M08.Write_PIO_Project(M08.PIO_Environment(board), os.path.join(out, "LEDs_AutoProg") + os.sep)
        return out

    def run_pio(self, project, env):
        pio = pio_command()
        if not pio:
            self.skipTest("PlatformIO (pio) ist nicht installiert")
        # Ein Build-Ordner je Umgebung, bleibt zwischen den Tests erhalten (schon uebersetzte Dateien werden wiederverwendet).
        # Die Tests laufen nacheinander, deshalb gibt es keinen gleichzeitigen Zugriff auf diesen Ordner.
        environment = dict(os.environ, PLATFORMIO_BUILD_DIR=BUILD_CACHE_DIR)
        proc = subprocess.run([pio, "run", "-d", project, "-e", env], capture_output=True, text=True, errors="replace",
                              timeout=PIO_TIMEOUT, env=environment)
        return proc.returncode, (proc.stdout + proc.stderr)

    def check_header(self, project, page, fast, dmx, ota):
        with open(os.path.join(project, "LEDs_AutoProg", "LEDs_AutoProg.h"), encoding="utf-8", errors="replace") as f:
            header = f.read()
        self.assertIn("#define " + PROTOCOL_DEFINE[page], header, "Protokoll %s fehlt in der Kopfdatei" % page)
        if fast:
            self.assertIn("#define MLL_DYNAMIC_CONFIG", header,
                          "Schneller Upload: die Konfiguration wurde nicht getrennt (Generator ist auf das ganze Programm zurueckgefallen, siehe Ausgabe)")
            self.assertTrue(os.path.isfile(os.path.join(project, "Configuration", "dyn", "mllcfg.bin")), "Konfigurationsdatei mllcfg.bin fehlt")
        else:
            self.assertNotIn("#define MLL_DYNAMIC_CONFIG", header, "Ohne schnellen Upload darf keine Konfigurationsdatei entstehen")
        if dmx:
            self.assertIn("#define USE_DMX_PIN", header, "DMX-Kanal fehlt in der Kopfdatei")
        if ota:
            with open(os.path.join(project, "LEDs_AutoProg", "LEDs_AutoProg.ino"), encoding="utf-8", errors="replace") as f:
                ino = f.read()
            self.assertIn("#define USE_OTA", ino, "OTA-Teil fehlt im Quellcode")

    def fail_pio(self, env, rc, output):  # v1.01
        """Build-Fehler melden. Das ganze Protokoll wird in eine Datei geschrieben; mit -v stehen die Fehlerzeilen in der Ausgabe."""
        logfile = os.path.join(tempfile.gettempdir(), "mll_fw_pio_%s_%s.log" % (env, re.sub(r"\W", "_", self.id().split(".")[-1])))
        with open(logfile, "w", encoding="utf-8", errors="replace") as f:
            f.write(output)
        lines = output.splitlines()
        text = "pio run -e %s ist fehlgeschlagen (Rueckgabe %d), Protokoll: %s\n" % (env, rc, logfile)
        if VERBOSE:
            errors = [l for l in lines if PIO_ERROR_PATTERN.search(l)]
            text += "Fehlerzeilen (%d):\n%s\n" % (len(errors), "\n".join(PIO_ERROR_MARK + l for l in errors[:80]))
        text += "Ende des Protokolls:\n" + "\n".join(lines[-40:])
        self.fail(text)

    def build_dir(self, project, env):
        """Build-Ordner der Umgebung (siehe run_pio: PLATFORMIO_BUILD_DIR = BUILD_CACHE_DIR, darunter die Umgebung)."""
        return os.path.join(BUILD_CACHE_DIR, env)

    def check_ota_size(self, project, env):
        """Die initiale OTA-Firmware muss in den OTA-Steckplatz der Partitionstabelle passen."""
        import headless.headless_esp32_ota as OTA
        build = self.build_dir(project, env)
        with open(os.path.join(build, "firmware.bin"), "rb") as f:
            firmware = f.read()
        with open(os.path.join(build, "partitions.bin"), "rb") as f:
            slots = OTA.ota_partitions(f.read())
        app = slots.get((0, 0x10))
        self.assertIsNotNone(app, "Kein OTA-Steckplatz (app0) in der Partitionstabelle")
        self.assertLessEqual(len(firmware), app[1], "Firmware (%d Byte) passt nicht in den OTA-Steckplatz (%d Byte)" % (len(firmware), app[1]))


class FirmwareBuildTests(WorkbookTestCase):
    """Eine Methode je Variante: Kopfdatei pruefen, mit PlatformIO bauen (bei OTA zusaetzlich die Groesse pruefen)."""


def make_test(name, board, page, fast, ota, dmx, env):
    def test(self):
        project = self.generate(board, page, fast, dmx)
        if ota:
            from headless.headless_esp32_ota import prepare_ota_sketch
            from pathlib import Path
            prepare_ota_sketch(Path(project) / "LEDs_AutoProg", PASSWORD, "mll-test", True, None)
        self.check_header(project, page, fast, dmx, ota)
        rc, output = self.run_pio(project, env)
        if rc != 0:
            self.fail_pio(env, rc, output)  # v1.01
        build = self.build_dir(project, env)
        self.assertTrue(os.path.isfile(os.path.join(build, "firmware.bin")) or os.path.isfile(os.path.join(build, "firmware.hex")),
                        "Die fertige Firmware fehlt im Ordner " + build)
        if ota:
            self.check_ota_size(project, env)
    return test


for _name, _board, _page, _fast, _ota, _dmx, _env in CASES:
    setattr(FirmwareBuildTests, "test_" + _name, make_test(_name, _board, _page, _fast, _ota, _dmx, _env))


CONFIG_DIR = os.path.join(ROOT, "testConfigurations")
# Am Nano gibt es keinen schnellen Upload: dort gilt "ohne_schnell", sonst "schnell" (je Datei wird nur eine Variante gebaut).
CONFIG_VARIANTS = [("schnell", True, False), ("ohne_schnell", False, False)]  # weitere Variante bei Bedarf: ("schnell_ota", True, True)


def read_pgf_info(path):
    """Seite (DCC, CAN, ...) und Platine aus der Datei lesen: Zeile 'Sheet:<TAB>Seite<TAB>Name' und 'Board<TAB>--board ...'."""
    page, board = "", ""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("Sheet:\t") and not page:
                page = line.split("\t")[1] if len(line.split("\t")) > 1 else ""
            elif line.startswith("Board\t") and not board:
                board = line.split("\t", 1)[1].strip()
    return page, board


class ConfigurationBuildTests(WorkbookTestCase):
    """Jede .MLL_pgf in testConfigurations wird in das Blatt ihrer Seite geladen und mit der Platine der Datei gebaut."""

    def load_config(self, path, page):
        P01, M02, M25 = self.P01, self.M02, self.M25
        sheet = P01.ActiveWorkbook.Sheets(page)
        sheet.Select()
        # Read_PGF haengt die Zeilen an: ohne Leeren wuerde jede Konfiguration zum Programm der vorigen dazukommen
        # (doppelte Zielvariablen). Nur der Programmbereich ab der ersten Datenzeile, die Kopfzeilen bleiben.
        sheet.Range("A%d:CZ3000" % M02.FirstDat_Row).ClearContents()
        self.assertTrue(self.M18a.Read_PGF(path, ToActiveSheet=True), "Konfiguration konnte nicht geladen werden: " + os.path.basename(path))
        M25.Make_sure_that_Col_Variables_match()


def make_config_test(path, variant, fast, ota):
    def test(self):
        # Die Platine steht in der Datei (Zeile "Board<TAB>--board ..."). Nach dem Laden zeigt die Zelle
        # oft "AutoDet ..." (Erkennung am Anschluss), deshalb die Datei lesen.
        page, board = read_pgf_info(path)
        self.assertTrue(board.startswith("--board"), "Keine Platine in der Konfiguration: " + os.path.basename(path))
        self.assertIn(page, PROTOCOL_DEFINE, "Unbekannte Seite '%s' in der Konfiguration: %s" % (page, os.path.basename(path)))
        env = self.M08.PIO_Environment(board)
        if ota and not env.startswith("esp32"):
            self.skipTest("OTA gibt es nur fuer ESP32 (Umgebung %s)" % env)
        if fast and env.startswith("nano"):
            self.skipTest("Schneller Upload gibt es am Nano nicht")
        if not ota and not fast and not env.startswith("nano"):
            self.skipTest("Ohne schnellen Upload wird nur am Nano gebaut (sonst gilt die Variante schnell)")
        self.load_config(path, page)
        project = self.generate_board(board, page, fast, False)
        if ota:
            from pathlib import Path
            from headless.headless_esp32_ota import prepare_ota_sketch
            prepare_ota_sketch(Path(project) / "LEDs_AutoProg", PASSWORD, "mll-test", True, None)
        self.check_header(project, page, fast, False, ota)
        rc, output = self.run_pio(project, env)
        if rc != 0:
            self.fail_pio(env, rc, output)  # v1.01
        build = self.build_dir(project, env)
        self.assertTrue(os.path.isfile(os.path.join(build, "firmware.bin")) or os.path.isfile(os.path.join(build, "firmware.hex")),
                        "Die fertige Firmware fehlt im Ordner " + build)
        if ota:
            self.check_ota_size(project, env)
    return test


def config_variants_for(path):  # v1.01
    """Nur die Variante, die zur Platine der Datei passt: Nano nur 'ohne_schnell', ESP32 und Pico nur 'schnell'."""
    _page, _board = read_pgf_info(path)
    _is_nano = "atmega328" in _board or "arduino:avr:nano" in _board
    return [v for v in CONFIG_VARIANTS if (v[0] == "ohne_schnell") == _is_nano]


if os.path.isdir(CONFIG_DIR):
    for _file in sorted(os.listdir(CONFIG_DIR)):
        if _file.lower().endswith(".mll_pgf"):
            _stem = re.sub(r"\W", "_", os.path.splitext(_file)[0])
            for _variant, _fast, _ota in config_variants_for(os.path.join(CONFIG_DIR, _file)):
                setattr(ConfigurationBuildTests, "test_config_%s_%s" % (_stem, _variant),
                        make_config_test(os.path.join(CONFIG_DIR, _file), _variant, _fast, _ota))


# Parallel nach Umgebung: je Gruppe ein eigener Prozess mit eigenem Build-Ordner. Gemeinsame Build-Ordner
# gleichzeitig zu benutzen fuehrt zu Konflikten (gesperrte Dateien, project.checksum).
# Die Gruppen heissen nach dem Hardwaretyp. Konfigurationen laufen in der Gruppe ihrer Platine.
# Die Filter wirken gross-/kleinschreibungssensitiv (Konfigurationsnamen: config_AM328_, config_PICO_, config_ESP32_).
PARALLEL_GROUPS = {
    "Nano": ["nano", "config_AM328_"],
    "Pico": ["pico", "config_PICO_"],
    "ESP32": ["esp32_", "config_ESP32_"],
    "ESP32-S3": ["esp32s3", "config_ESP32S3_"],
}


def format_duration(seconds):  # v1.01
    """Sekunden als 'H h M min S s'."""
    total = int(round(seconds))
    return "%d h %d min %d s" % (total // 3600, total % 3600 // 60, total % 60)


class _DauerStream:  # v1.01
    """Schreibt die Zeile 'Ran N tests in X.XXXs' von unittest mit Stunden, Minuten und Sekunden."""
    def __init__(self, stream):
        self._stream = stream

    def write(self, text):
        text = re.sub(r"^(Ran \d+ tests? in )([\d.]+)s", lambda m: "%s%s (%ss)" % (m.group(1), format_duration(float(m.group(2))), m.group(2)), text)
        return self._stream.write(text)

    def __getattr__(self, name):
        return getattr(self._stream, name)


def run_parallel():
    start = time.time()
    logdir = tempfile.mkdtemp(prefix="mll_fw_logs_")
    procs = []
    for group, patterns in PARALLEL_GROUPS.items():
        args = [sys.executable, os.path.abspath(__file__), "--seriell", "-v"]
        for pattern in patterns:
            args += ["-k", pattern]
        logpath = os.path.join(logdir, "gruppe_%s.txt" % group)
        log = open(logpath, "w", encoding="utf-8", errors="replace")
        env = dict(os.environ, MLL_CACHE_SUFFIX="_" + group, MLL_VERBOSE="1" if VERBOSE else "0")  # v1.01
        procs.append((group, logpath, log, subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, env=env)))
    failed = False
    for group, logpath, log, proc in procs:
        code = proc.wait()
        log.close()
        failed = failed or code != 0
        print("Gruppe %s (Exit %d), Protokoll: %s" % (group, code, logpath))
        with open(logpath, encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.startswith(("Ran ", "OK", "FAILED", "FAIL: ", "ERROR: ")) or (VERBOSE and line.startswith(PIO_ERROR_MARK)):  # v1.01
                    print("   " + line.rstrip())
    print("Gesamtdauer: %s (%.0fs)" % (format_duration(time.time() - start), time.time() - start))  # v1.01
    return 1 if failed else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--seriell" in args or any(not a.startswith("-") for a in args) or "-k" in args:
        # Einzelne Tests oder Filter: wie bisher mit unittest, ohne Parallelisierung
        sys.argv = [sys.argv[0]] + [a for a in args if a != "--seriell"]
        unittest.main(testRunner=unittest.TextTestRunner(stream=_DauerStream(sys.stderr), verbosity=2 if VERBOSE else 1))  # v1.01
    else:
        sys.exit(run_parallel())
