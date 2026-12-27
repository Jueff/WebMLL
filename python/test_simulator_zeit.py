# Datei-Version: 1.01 (2026-12-27) - test_simulator_zeit.py
# ----------------------------------------------------------------------------------------------
# Name:           test_simulator_zeit.py
# Path:           test_simulator_zeit.py
# Version:        1.01
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-27  Issue 356: Temp-Ordner ueber headless_tempdir.new_folder, er wird beim Beenden geloescht
#   1.00  2026-12-22  Tag/Nacht-Zeit im Simulator, Zurücksetzen beim erneuten Öffnen, Phasenwechsel in P_Schedule
# ----------------------------------------------------------------------------------------------
"""Baut den Simulator mit den echten Quellen (Bibliothek, Wrapper, P_Schedule, P_ScheduleDuo) und lässt ihn laufen.
Ohne C++-Übersetzer werden die Tests übersprungen."""
import ctypes
import os
import time
import unittest

import simulator_linux.build_simulator as BS
import simulator_linux.compiler_install as CI
import simulator_linux.sim_ext_gen as SEG

HERE = os.path.dirname(os.path.abspath(__file__))
CXX = CI.find_compiler()

# Test-Extension: legt Darkness (Variablen 200..207) und DayState (208) in Variablen ab
PROBE = """#pragma once
#include <MLLExtension.h>
class TimeProbe : public MLLExtension
{
public:
  TimeProbe() {}
  void setup(MobaLedLib_C&) {}
  void loop(MobaLedLib_C& m)
  {
    for (uint8_t b = 0; b < 8; b++) m.Set_Input(200 + b, (Darkness >> b) & 1);
    m.Set_Input(208, DayState == SunSet);
  }
};
"""

ENABLE, LED = 220, 210


def build(period):
    from headless import headless_tempdir
    tmp = headless_tempdir.new_folder("test_sim_zeit_")
    with open(os.path.join(tmp, "TimeProbe.h"), "w", encoding="utf-8") as fh:
        fh.write(PROBE)
    ctors = ["TimeProbe()",
             "P_ScheduleExtension(%d, %d, %d, 13, 0, 14, 0, 0)" % (LED, LED, ENABLE),
             "P_ScheduleDuoExtension(212, 212, %d, 15, 0, 16, 0, 0, 18, 0, 19, 0, 0)" % ENABLE]
    daynight = SEG.collect_daynight("#define DayAndNightTimer_Period %s\n" % period)
    ext_file = os.path.join(tmp, "sim_extensions.cpp")
    with open(ext_file, "w", encoding="utf-8") as fh:
        fh.write(SEG.render_source(ctors, ["TimeProbe.h", "P_ScheduleMLX.h", "P_ScheduleDuoMLX.h"], False, (), daynight))
    sim = os.path.join(HERE, "simulator_linux")
    libs = os.path.join(HERE, "libraries")
    dirs = [tmp, os.path.join(libs, "P_ScheduleMLX", "src"), os.path.join(libs, "P_ScheduleDuoMLX", "src")]
    path = BS.build(os.path.join(libs, "MobaLedLib", "src"), os.path.join(sim, "Arduino-stub"),
                    os.path.join(sim, "wrapper_linux.cpp"), ext_file, dirs, os.path.join(tmp, "out"), cxx=CXX)
    dll = ctypes.CDLL(path)
    dll.GetInput.argtypes = [ctypes.c_char]
    dll.GetInput.restype = ctypes.c_ubyte
    dll.SetInput.argtypes = [ctypes.c_char, ctypes.c_char]
    return dll


class SimRun:
    def __init__(self, dll):
        self.dll = dll

    def open(self):  # wie "Simulator öffnen": neue MobaLedLib, Variablen gelöscht
        self.dll.CreateSampleConfig()
        self.set(ENABLE, 1)

    def set(self, var, value):
        self.dll.SetInput(bytes([var]), bytes([value]))

    def get(self, var):
        return self.dll.GetInput(bytes([var])) & 1

    def clock(self):  # MLL-Zeit in Ticks: 256 = 12 Uhr, 512 = Mitternacht
        darkness = sum(self.get(200 + b) << b for b in range(8))
        return darkness + 256 if self.get(208) else 256 - darkness

    def step(self):
        self.dll.Update()
        time.sleep(0.001)

    def wait_led(self, value, timeout=8.0):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            self.step()
            if self.get(LED) == value:
                return True
        return False


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestZeit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sim = SimRun(build("234.375"))  # Tag dauert 2 Minuten

    def _run(self, seconds):
        start = time.monotonic()
        while time.monotonic() - start < seconds:
            self.sim.dll.Update()
            time.sleep(0.02)
        return time.monotonic() - start

    def test_speed_and_restart(self):
        self.sim.open()
        self.sim.dll.Update()
        self.assertEqual(self.sim.clock(), 256)  # Start um 12 Uhr
        elapsed = self._run(1.5)
        ticks = self.sim.clock() - 256
        self.assertAlmostEqual(ticks, elapsed / 0.234375, delta=2)
        self.sim.open()  # erneut öffnen
        self.sim.dll.Update()
        self.assertEqual(self.sim.clock(), 256)


@unittest.skipUnless(CXX, "kein C++-Übersetzer (g++) gefunden")
class TestSchedule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sim = SimRun(build("4.0"))  # Tag dauert rund 2 Sekunden

    def test_led_off_from_outside_does_not_block(self):
        self.sim.open()
        self.assertTrue(self.sim.wait_led(1))
        self.sim.set(LED, 0)  # LED ist schon aus, wenn die Aus-Zeit kommt
        self.assertTrue(self.sim.wait_led(1), "P_Schedule schaltet nie wieder ein")

    def test_reopen_while_led_on(self):
        self.sim.open()
        self.assertTrue(self.sim.wait_led(1))
        self.sim.open()
        self.assertEqual(self.sim.get(LED), 0)
        self.assertTrue(self.sim.wait_led(1), "nach erneutem Öffnen wird nicht mehr geschaltet")
        self.assertTrue(self.sim.wait_led(0))


if __name__ == "__main__":
    unittest.main()
