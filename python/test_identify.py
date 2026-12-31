# Datei-Version: 1.05 (2026-12-31) - test_identify.py
# ----------------------------------------------------------------------------------------------
# Name:           test_identify.py
# Path:           test_identify.py
# Version:        1.05
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.05  2026-12-31  Ersatzobjekte für Ident_LED_Offsets und Get_Ident_LEDs (M06 1.52)
#   1.04  2026-12-25  Ersatzobjekt für M02 um SF_PRO_SOUND_LED ergänzt (M06 1.50). Zeile mit '# v1.04'
#   1.03  2026-12-11  Ohne schnelles Update (DynMode falsch) bleiben die Mainboard_LED Defines in der Kopfdatei (M06 1.27, Remove_Mainboard_LED_Defines mit DynMode); Write_Identify_Defines schreibt MLL_IDENTIFY auch ohne Konfigurationsdatei (ESP32: MLL_STATUS_LED_OFFSET, Pico: MLL_LED_BUS_PINS); die ino bindet MLLAdminCommunication.h dafuer ein
#   1.02  2026-11-27  Pico: keine Mainboard_LED Defines mehr in der Kopfdatei (M06 1.26): Write_Pico_Mainboard_LED_Defines entfaellt, Remove_Mainboard_LED_Defines gilt auch fuer den Pico; MLLIdentify.h 1.01 setzt die Pins als Ausgang
#   1.01  2026-11-27  ESP32: Remove_Mainboard_LED_Defines entfernt die Zeilen #undef/#define Mainboard_LEDn aus dem Konfigurationstext, andere Boards und andere Zeilen bleiben (M06 1.23)
#   1.00  2026-11-23  Neu: Test von M06.Write_Pico_Mainboard_LED_Defines (Identify, Pico): fehlende Mainboard_LED1..3 werden als SI_0 geschrieben,
#                     von der Tabelle definierte (auch D3/D4/D5) nicht; andere Boards schreiben nichts; Proc_Special_Functions schreibt #undef vor jedes Mainboard_LEDn der Tabelle
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_identify.py
Die Funktionen werden mit ast aus proggen/M06_Write_Header.py geholt (M06 selbst braucht die ganze Programmumgebung) und mit Ersatzobjekten ausgefuehrt.
Nicht geprueft: Firmware auf echter Hardware, der Rest von M06."""
import ast
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
failures = 0
checks = 0


def check(name, cond, info=""):
    global failures, checks
    checks += 1
    if cond:
        print("ok     " + name)
    else:
        failures += 1
        print("FEHLER " + name + (" - " + repr(info) if info else ""))


def load_function(name):
    path = os.path.join(HERE, "proggen", "M06_Write_Header.py")
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ast.get_source_segment(src, fn)


def test():
    m06 = open(os.path.join(HERE, "proggen", "M06_Write_Header.py"), encoding="utf-8").read()
    code = [l for l in m06.splitlines() if not l.lstrip().startswith("#")]
    check("Pico: Write_Pico_Mainboard_LED_Defines ist entfallen (nicht mehr definiert, nicht aufgerufen)", not any("Write_Pico_Mainboard_LED_Defines" in l for l in code))
    ident = open(os.path.join(HERE, "LEDs_AutoProg", "MLLIdentify.h"), encoding="utf-8").read()
    check("Pico: MLLIdentify.h setzt die blinkenden Pins als Ausgang", "pinMode(mllIdentPins[i], OUTPUT)" in ident)


def proc_special(cmd):
    """Echte Proc_Special_Functions und Do_Replace_Sym_Pin_Name aus M06 mit Ersatzobjekten."""
    import vb2py.vbfunctions as vbf
    ns = dict(vars(vbf))
    m02 = types.SimpleNamespace(MB_LED_NR_STR='D2 D3 D4 D5 A3 A2 A1 D7 D8 D9 D10 D11 D12 D13 A4 A5 A0', MB_LED_PIN_NR='0  1  2  3  4  5  6  7  8  9  10  11  12  13  14 15 16',
                                SF_LED_TO_VAR='LED_to_Var(', SF_SERIAL_SOUND_PIN='SOUND_CHANNEL_DEFINITON(', SF_PRO_SOUND_LED='SOUND_PRO_DEFINITON(',  # v1.04
                                SF_NAME_LED_NUMBER='Name_LED_Number', SF_NAME_LED_OFFSET='Name_LED_Offset')
    ns.update({"M02": m02, "M06SW": types.SimpleNamespace(PIN_A3_Is_Used=lambda: False)})
    exec(load_function("Do_Replace_Sym_Pin_Name"), ns)
    exec(load_function("Proc_Special_Functions"), ns)
    return ns["Proc_Special_Functions"](5, cmd, 0, 0, 0)


def test_undef():
    ok, cmd = proc_special("Mainboard_LED(1, SI_1)")
    lines = [l.strip() for l in cmd.replace("\r\n", "\n").split("\n")]
    check("Tabelle Mainboard_LED(1, ...): #undef vor dem #define", ok and lines[0].startswith("#undef  Mainboard_LED1 ") and lines[1].split()[:3] == ["#define", "Mainboard_LED1", "SI_1"], cmd)
    ok, cmd = proc_special("Mainboard_LED(D3, INCH_DCC_1_RED)")
    lines = [l.strip() for l in cmd.replace("\r\n", "\n").split("\n")]
    check("Tabelle Mainboard_LED(D3, ...): D3 wird LED 1, #undef Mainboard_LED1", ok and lines[0].startswith("#undef  Mainboard_LED1 ") and lines[1].split()[:3] == ["#define", "Mainboard_LED1", "INCH_DCC_1_RED"], cmd)
    ok, cmd = proc_special("Mainboard_LED(13, SI_1)")
    check("LED 13: Heartbeat-Zeilen bleiben, #undef Mainboard_LED13 davor", ok and cmd.startswith("#undef  Mainboard_LED13 ") and "LED_HEARTBEAT_PIN A3" in cmd, cmd)


def test_esp32_mainboard_led_defines():
    cfg = ("  RGB_Heartbeat(5)\r\n"
           "#undef  Mainboard_LED1   /* no warning \"redefined\" if the LED is used more than once */\r\n"
           "  #define Mainboard_LED1  3 /* Excel row 11 */\r\n"
           "  #undef  Mainboard_LED2   /* no warning */\r\n"
           "  #define Mainboard_LED2  INCH_DCC_33_ONOFF /* Excel row 12 */\r\n"
           "  #undef  LED_HEARTBEAT_PIN  /* Use the heartbeat LED at pin A3 */\r\n"
           "  #define LED_HEARTBEAT_PIN A3\r\n"
           "  Button(INCH_DCC_33_ONOFF)\r\n")
    ns = {"M02": types.SimpleNamespace(HT_PICO="PICO", HT_ESP32="ESP32", HT_NANO="NANO"), "M02a": types.SimpleNamespace(Get_BoardTyp=lambda: "ESP32")}
    exec(load_function("Remove_Mainboard_LED_Defines"), ns)
    out = ns["Remove_Mainboard_LED_Defines"](cfg)
    check("ESP32: keine #undef/#define Mainboard_LEDn mehr", "Mainboard_LED" not in out, out)
    check("ESP32: die uebrigen Zeilen bleiben (Heartbeat, Makros)", "LED_HEARTBEAT_PIN A3" in out and "RGB_Heartbeat(5)" in out and "Button(INCH_DCC_33_ONOFF)" in out, out)
    check("ESP32: Zeilenenden bleiben", out.count("\r\n") == 4, out)
    ns["M02a"] = types.SimpleNamespace(Get_BoardTyp=lambda: "NANO")
    check("Nano: der Text bleibt unveraendert", ns["Remove_Mainboard_LED_Defines"](cfg) == cfg)
    ns["M02a"] = types.SimpleNamespace(Get_BoardTyp=lambda: "PICO")
    out = ns["Remove_Mainboard_LED_Defines"](cfg)
    check("Pico: keine #undef/#define Mainboard_LEDn mehr, die uebrigen Zeilen bleiben", "Mainboard_LED" not in out and "LED_HEARTBEAT_PIN A3" in out and "RGB_Heartbeat(5)" in out, out)
    ns["M02a"] = types.SimpleNamespace(Get_BoardTyp=lambda: "ESP32")
    check("ESP32: letzte Zeile ohne Zeilenende", ns["Remove_Mainboard_LED_Defines"]("  A\r\n  #define Mainboard_LED3  1") == "  A\r\n")


def test_ohne_schnelles_update():
    cfg = ("  #undef  Mainboard_LED1\r\n"
           "  #define Mainboard_LED1  INCH_DCC_33_ONOFF\r\n"
           "  Button(INCH_DCC_33_ONOFF)\r\n")
    for board in ("ESP32", "PICO"):
        ns = {"M02": types.SimpleNamespace(HT_PICO="PICO", HT_ESP32="ESP32", HT_NANO="NANO"), "M02a": types.SimpleNamespace(Get_BoardTyp=lambda b=board: b)}
        exec(load_function("Remove_Mainboard_LED_Defines"), ns)
        check(board + ": ohne schnelles Update bleiben die Mainboard_LED Defines", ns["Remove_Mainboard_LED_Defines"](cfg, False) == cfg)
        check(board + ": mit schnellem Update werden sie entfernt", "Mainboard_LED" not in ns["Remove_Mainboard_LED_Defines"](cfg, True))
    m06 = open(os.path.join(HERE, "proggen", "M06_Write_Header.py"), encoding="utf-8").read()
    check("Der Aufruf in M06 gibt DynMode weiter", "ConfigTxt = Remove_Mainboard_LED_Defines(ConfigTxt, DynMode)" in m06)

    class FP:
        lines = []

    def run(board, dyn, offset=7, controllers=()):
        out = []
        vb = types.SimpleNamespace(writeText=lambda fp, text, nl: out.append(text))
        ns = {"VBFiles": vb, "M02": types.SimpleNamespace(HT_PICO="PICO", HT_ESP32="ESP32", HT_NANO="NANO"),
              "M02a": types.SimpleNamespace(Get_BoardTyp=lambda: board), "WebMLL_Version": lambda: "6.22",
              "Status_LED_Offset": offset, "STATUS_LED_CHANNEL": 7, "Ident_LED_Offsets": [], "Get_Ident_LEDs": lambda: ([], True), "Write_No_Mainboard_LEDs": lambda fp: None,  # v1.05
              "M06SW": types.SimpleNamespace(Get_LED_Controller_List=lambda: list(controllers))}
        exec(load_function("Write_Identify_Defines"), ns)
        ns["Write_Identify_Defines"](FP(), dyn)
        return out

    out = run("ESP32", False, 12)
    check("ESP32 ohne schnelles Update: MLL_IDENTIFY, MLL_FW_VERSION und MLL_STATUS_LED_OFFSET 12", any(l.startswith("#define MLL_IDENTIFY") for l in out) and any(l.startswith('#define MLL_FW_VERSION "6.22"') for l in out) and any(l.startswith("#define MLL_STATUS_LED_OFFSET 12 ") for l in out), out)
    check("ESP32: kein MLL_LED_BUS_PINS", not any("MLL_LED_BUS_PINS" in l for l in out), out)
    out = run("ESP32", False, -1)
    check("ESP32 ohne Status Pixel (Offset -1): kein MLL_STATUS_LED_OFFSET", any(l.startswith("#define MLL_IDENTIFY") for l in out) and not any("MLL_STATUS_LED_OFFSET" in l for l in out), out)
    out = run("PICO", False, -1, [(0, "20", 0, 5), (1, "21", 5, 5), (2, "13", 10, 1), (3, "x", 11, 1)])
    check("Pico ohne schnelles Update: MLL_IDENTIFY und MLL_LED_BUS_PINS 13, 20, 21", any(l.startswith("#define MLL_IDENTIFY") for l in out) and any(l.startswith("#define MLL_LED_BUS_PINS 13, 20, 21 ") for l in out) and not any("MLL_STATUS_LED_OFFSET" in l for l in out), out)
    out = run("PICO", False, -1)
    check("Pico ohne LED Busse: kein MLL_LED_BUS_PINS", not any("MLL_LED_BUS_PINS" in l for l in out), out)
    out = run("ESP32", True)
    check("Mit schnellem Update: nur MLL_IDENTIFY (MLL_FW_VERSION schreibt M06 selbst)", len(out) == 1 and out[0].startswith("#define MLL_IDENTIFY"), out)
    check("Nano: nichts", run("NANO", False) == [] and run("NANO", True) == [])

    ino = open(os.path.join(HERE, "LEDs_AutoProg", "LEDs_AutoProg.ino"), encoding="utf-8").read()
    check("ino: MLLAdminCommunication.h wird mit MLL_IDENTIFY eingebunden", '#if defined(MLL_IDENTIFY)' in ino and '#include "MLLAdminCommunication.h"' in ino)
    check("ino: Empfang und MllIdentUpdate() auch mit MLL_IDENTIFY", ino.count("defined(MLL_DYNAMIC_CONFIG) || defined(MLL_IDENTIFY)") == 3 and ino.count("defined MLL_DYNAMIC_CONFIG || defined MLL_IDENTIFY") == 2)


if __name__ == "__main__":
    test()
    test_undef()
    test_esp32_mainboard_led_defines()
    test_ohne_schnelles_update()
    print("\n%d Pruefungen, %d Fehler" % (checks, failures))
    sys.exit(1 if failures else 0)
