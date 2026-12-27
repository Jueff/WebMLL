# Datei-Version: 1.03 (2026-12-27) - sim_ext_gen.py
# ----------------------------------------------------------------------------------------------
# Name:           sim_ext_gen.py
# Path:           simulator_linux/sim_ext_gen.py
# Version:        1.03
# Last Update:    2026-12-27
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-27  Tag/Nacht-Zeitgeber rechnet wie LEDs_AutoProg.ino mit ganzen ms und ist überlaufsicher (Issue 373)
#   1.02  2026-12-22  Tag/Nacht-Zeitgeber zählt ab Simulatorstart (vorher ab PC-Start: ein Tag dauerte nur Sekunden); erneutes Öffnen setzt Uhrzeit und Extensions zurück
#   1.01  2026-12-13  #ifdef-Schalter der Extension-Header (z.B. _PeterDebug) werden uebernommen; #define ohne Wert und /* */-Kommentare werden erkannt
#   1.00  2026-12-13  Simulator: Extensions, Cache, Compiler-Anbindung (Pull Request, siehe Beschreibung)
# ----------------------------------------------------------------------------------------------
"""Erzeugt sim_extensions.cpp: die im Simulator lauffaehigen Extensions als Objekte, die der Wrapper
(wrapper_linux.cpp) ueber SimExtensionsSetup und SimExtensionsLoop aufruft.

Die Datei ist reines C++ ohne Abhaengigkeit von webMLL, damit sie ohne Programm-Umgebung getestet werden kann."""
import re


def split_includes(text):
    """'A.h, B.h' -> ['A.h', 'B.h'] (leere Eintraege und None werden weggelassen)."""
    if not text:
        return []
    return [part.strip() for part in str(text).split(",") if part.strip()]


_DEFINE = re.compile(r"^\s*#define\s+([A-Za-z_]\w*)(?:\s+(.*?))?\s*(?:/\*.*?\*/|//.*)?\s*$")  # v1.01: Wert optional (#define _PeterDebug); /* */ und // als Kommentar
_IDENT = re.compile(r"[A-Za-z_]\w*")
_COND = re.compile(r"^\s*#\s*(?:ifdef|ifndef|if\s+defined\s*\(?|if\s+!\s*defined\s*\(?)\s*([A-Za-z_]\w*)")  # v1.01


def condition_names(header_texts):
    """Namen, die in den Extension-Headern per #ifdef, #ifndef oder #if defined(...) abgefragt werden (z.B. _PeterDebug).
    Nur diese Schalter bekommt der Simulator aus LEDs_AutoProg.h mit, auch wenn sie nicht als Argument vorkommen."""  # v1.01
    names = set()  # v1.01
    for text in header_texts:  # v1.01
        for raw in (text or "").splitlines():  # v1.01
            m = _COND.match(raw)  # v1.01
            if m:  # v1.01
                names.add(m.group(1))  # v1.01
    return names  # v1.01


def collect_defines(header_text, ctors, extra_names=()):
    """#define-Zeilen aus der erzeugten Konfigurationsdatei (LEDs_AutoProg.h), deren Namen in den Konstruktor-Argumenten
    oder in extra_names (Schalter aus den Extension-Headern, siehe condition_names) vorkommen.
    Rueckgabe: C++-Zeilen mit #ifndef-Schutz (z.B. Var1 steht dort als '#define Var1  0  // ...')."""
    names = set(extra_names)  # v1.01
    for line in ctors:
        if "(" in line:
            names.update(_IDENT.findall(line.split("(", 1)[1]))
    found = []
    if not header_text:
        return found
    for raw in header_text.splitlines():
        m = _DEFINE.match(raw)
        if m and m.group(1) in names and m.group(1) not in [f[0] for f in found]:
            found.append((m.group(1), m.group(2) or ""))  # v1.01: leerer Wert bleibt leer
    return ["#ifndef %s\n#define %s%s\n#endif" % (n, n, (" " + v) if v else "") for n, v in found]  # v1.01


DAYNIGHT_OFF = """void SimDayAndNightReset()
{
}

void SimDayAndNightUpdate(MobaLedLib_C& m)
{
  (void)m;  // kein Tag/Nacht-Zeitgeber in dieser Konfiguration
}
"""

# Kopie von Update_DayAndNightTimer() aus LEDs_AutoProg.ino (ohne die Debug-Ausgabe auf Serial).
DAYNIGHT_ON = """static uint32_t simLastTimeUpdate = 0;  // v1.03
static bool simTimerStarted = false;
static uint8_t simOldDayInp = INP_OFF;

void SimDayAndNightReset()  // wie ein Reset der LichtMaschine
{
  simTimerStarted = false;
  simOldDayInp = INP_OFF;
  Darkness = 0;
  DayState = Unknown;
}

void SimDayAndNightUpdate(MobaLedLib_C& m)
{
  #ifdef DayAndNightTimer_InCh // The Day/Night change is triggered by a variable
    uint8_t Inp = m.Get_Input(DayAndNightTimer_InCh);
    if (simOldDayInp != Inp)
       {
       simOldDayInp = Inp;
       if (Inp == INP_ON)
            {
            DayState = SunSet;
            #ifndef KeepDarknessCtr
               Darkness = 0;
            #endif
            }
       else {
            DayState = SunRise;
            #ifndef KeepDarknessCtr
               Darkness = 255;
            #endif
            }
       }
  #endif

  // millis() des Simulators zählt nicht ab Simulatorstart, deshalb beim ersten Aufruf setzen
  if (!simTimerStarted)
     {
     simTimerStarted = true;
     simLastTimeUpdate = (uint32_t)millis();  // v1.03
     }
  const uint32_t Period = (uint32_t)DayAndNightTimer_Period;  // v1.03
  if ((uint32_t)millis() - simLastTimeUpdate >= Period)  // v1.03
     {
     simLastTimeUpdate += Period;  // v1.03
     if (DayState == SunSet)
          {
          if (Darkness < 255)
               {
               DayState = SunSet;
               Darkness++;
               }
          #ifndef DayAndNightTimer_InCh
            else DayState = SunRise;
          #endif
          }
     else { // DayState = SunRise or Unknown
          if (Darkness > 0)
               Darkness--;
          #ifndef DayAndNightTimer_InCh
            else DayState = SunSet;
          #endif
          }
     }
}
"""


def _header_define(header_text, name):
    """Wert von '#define <name> <wert>' aus der erzeugten Konfigurationsdatei oder None."""
    m = re.search(r"^\s*#define\s+" + name + r"\s+(.+?)\s*(?://.*)?$", header_text or "", re.M)
    return None if m is None else m.group(1)


def collect_daynight(header_text):
    """C++-Block fuer das Tag/Nacht-Makro DayAndNightTimer (SimDayAndNightUpdate).
    Ohne DayAndNightTimer_Period in LEDs_AutoProg.h nur eine leere Funktion."""
    period = _header_define(header_text, "DayAndNightTimer_Period")
    if period is None:
        return DAYNIGHT_OFF
    lines = ["#define DayAndNightTimer_Period " + period]
    inch = _header_define(header_text, "DayAndNightTimer_InCh")
    if inch is not None:
        lines.append("#define DayAndNightTimer_InCh " + inch)
    return "\n".join(lines) + "\n" + DAYNIGHT_ON


def render_source(ctors, includes, v2, defines=(), daynight=DAYNIGHT_OFF):
    """C++-Quelltext fuer die Extensions.
    ctors:    Konstruktor-Zeilen wie in der Konfiguration, z.B. 'P_ScheduleExtension(0, 1)'
    includes: Header-Dateinamen der Extensions, z.B. ['P_ScheduleMLX.h']
    v2:       True, wenn eine Extension die Schnittstelle V2 (Ext_Addr_T) braucht"""
    for line in ctors:
        if "\n" in line or "\r" in line:
            raise ValueError("Konstruktor-Zeile mit Zeilenumbruch: " + repr(line))
    n = len(ctors)
    out = [
        "// erzeugt von webMLL (M38_Extensions, sim_ext_gen.py) fuer den Simulator, nicht von Hand aendern",
        "#include <MobaLedLib.h>",
        "#include <Helpers.h>",  # v1.00: Ausgabe der Extensions (printf_serial) im Simulator
    ]
    if v2:
        out.append("#define USE_EXTENSIONS_V2")
    out.append("#include <MLLExtension.h>")
    out.append("// Plattformpruefung der Extension-Header: der Simulator ist kein AVR/ESP32/Pico, nur fuer diese Dateien")
    out.append("#define AVR")
    out.extend(defines)
    for header in includes:
        out.append("#include <" + header + ">")
    out.append("")
    out.append("#define SIM_EXT_COUNT " + str(n))
    if n > 0:
        news = ",\n".join("  new " + line for line in ctors)
        out.append("MLLExtension* simExtensions[SIM_EXT_COUNT] = {")
        out.append(news)
        out.append("};")
    else:
        out.append("MLLExtension* simExtensions[1] = { 0 };")
    names = [line.split("(", 1)[0].strip() for line in ctors] or [""]  # v1.00
    out.append("const char* simExtensionNames[SIM_EXT_COUNT > 0 ? SIM_EXT_COUNT : 1] = { " + ", ".join('"%s"' % nm for nm in names) + " };")  # v1.00
    out.append("int simExtensionCount = SIM_EXT_COUNT;")
    out.append("")
    out.append("void SimDayAndNightReset();")  # v1.02
    out.append("")  # v1.02
    out.append("static void SimExtensionsRecreate()")  # v1.02: neue Objekte, damit kein Zustand vom letzten Lauf bleibt
    out.append("{")  # v1.02
    for index, line in enumerate(ctors):  # v1.02
        out.append("  delete static_cast<%s*>(simExtensions[%d]);" % (line.split("(", 1)[0].strip(), index))  # v1.02
        out.append("  simExtensions[%d] = new %s;" % (index, line))  # v1.02
    out.append("}")  # v1.02
    out.append("")  # v1.02
    out.append("void SimExtensionsSetup(MobaLedLib_C& m)")
    out.append("{")
    out.append("  static bool started = false;")  # v1.02
    out.append("  if (started) { SimExtensionsRecreate(); SimDayAndNightReset(); }")  # v1.02: Simulator wurde erneut geöffnet
    out.append("  started = true;")  # v1.02
    out.append("  for (int i = 0; i < simExtensionCount; i++) { SimSerialPrefix = simExtensionNames[i]; simExtensions[i]->setup(m); }")  # v1.00
    out.append("  SimSerialPrefix = \"\";")  # v1.00
    out.append("}")
    out.append("")
    out.append("void SimDayAndNightUpdate(MobaLedLib_C& m);")
    out.append("")
    out.append("void SimExtensionsLoop(MobaLedLib_C& m)")
    out.append("{")
    out.append("  for (int i = 0; i < simExtensionCount; i++) { SimSerialPrefix = simExtensionNames[i]; simExtensions[i]->loop(m); }")  # v1.00
    out.append("  SimSerialPrefix = \"\";")  # v1.00
    out.append("  SimDayAndNightUpdate(m);  // wie Update_DayAndNightTimer() in loop() der Skizze")
    out.append("}")
    out.append("")
    out.append(daynight)
    return "\n".join(out)
