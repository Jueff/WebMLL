# Datei-Version: 1.01 (2026-12-23) - test_nano_speicher.py
# ----------------------------------------------------------------------------------------------
# Name:           test_nano_speicher.py
# Path:           test_nano_speicher.py
# Version:        1.01
# Last Update:    2026-12-23
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-23  Neu: Read_Numbers() aus LEDs_AutoProg.ino (Ersatz für sscanf) mit g++ übersetzen und mit sscanf vergleichen.
#   1.01  2026-12-23  Version 6.61: test_kein_sscanf beachtet Kommentarzeilen nicht (ersetzte Zeilen bleiben als Kommentar stehen). Zeilen mit '# v1.01'
# ----------------------------------------------------------------------------------------------
"""Read_Numbers() aus LEDs_AutoProg.ino ersetzt sscanf (Nano: weniger Flash). Der Test übersetzt die echte Funktion aus dem Sketch mit g++ und vergleicht sie mit sscanf."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from simulator_linux import compiler_install

HERE = os.path.dirname(os.path.abspath(__file__))
INO = os.path.join(HERE, "LEDs_AutoProg", "LEDs_AutoProg.ino")

MAIN = r'''
static int bad = 0, n = 0;
static void chk(const char *b, int base, int max)
{
  uint16_t a[5] = {0}, s[5] = {0};
  int ca = Read_Numbers(b+1, base, a, max);
  int cs = base == 16 ? sscanf(b, "L %hx %hx %hx %hx %hx", s, s+1, s+2, s+3, s+4) : max == 3 ? sscanf(b+1, "%hu %hu %hu", s, s+1, s+2) : sscanf(b+1, "%hu %hu", s, s+1);
  if (cs < 0) cs = 0;
  n++;
  if (ca != cs || memcmp(a, s, sizeof(uint16_t)*ca)) { bad++; printf("'%s': neu %d, sscanf %d\n", b, ca, cs); }
}
int main()
{
  const char *l[] = {"L1 64 0 0 1", "L00 00 00 00 FF", "L 00 00 00 00 7FFF", "L 00 00 00 00 FFFF", "L 0 0 0 0 0", "L 0001 64 00 00 01", "L 0010 ff A0 0b 001", "L 1 2 3", "L", "L x", "L 1 2 3 4 5 6", "L 1 2 g 4 5"};
  for (auto x : l) chk(x, 16, 5);
  const char *d[] = {"@ 319 00 01", "@ 2047 01 00", "@10239 01 01", "@ 12", "@", "@ 1 x 1"};
  for (auto x : d) chk(x, 10, 3);
  chk("$ 123 00", 10, 2); chk("$ 12", 10, 2);
  srand(1);
  char b[64];
  for (int i = 0; i < 20000; i++)
  {
    sprintf(b, rand() & 1 ? "L %x %x %x %x %x" : "L %04X %02X %02X %02X %03X", rand()%4096, rand()%256, rand()%256, rand()%256, rand()%65536);
    chk(b, 16, 5);
    sprintf(b, "@ %d %02d %02d", rand()%16384, rand()%2, rand()%2);
    chk(b, 10, 3);
  }
  printf("%d Vergleiche, %d Abweichungen\n", n, bad);
  return bad != 0;
}
'''


def sketch():
    with open(INO, encoding="utf-8") as f:
        return f.read()


class NanoSpeicher(unittest.TestCase):
    def test_kein_sscanf(self):
        # self.assertFalse("sscanf(" in sketch(), "sscanf braucht auf dem Nano etwa 1,8 kByte Flash: Read_Numbers benutzen")  # v1.01 (entfallen)
        code = [line for line in sketch().splitlines() if not line.lstrip().startswith("//")]  # v1.01
        self.assertFalse(any("sscanf(" in line for line in code), "sscanf braucht auf dem Nano etwa 1,8 kByte Flash: Read_Numbers benutzen")  # v1.01

    def test_wie_sscanf(self):
        gxx = compiler_install.find_compiler()
        if not gxx:
            self.skipTest("kein g++ gefunden")
        func = re.search(r"^uint8_t Read_Numbers\(.*?^}", sketch(), re.M | re.S).group(0)
        folder = tempfile.mkdtemp(prefix="mll_numbers_")
        try:
            with open(os.path.join(folder, "t.cpp"), "w", encoding="utf-8") as f:
                f.write("#include <cstdio>\n#include <cstdint>\n#include <cstdlib>\n#include <cstring>\n" + func + MAIN)
            exe = os.path.join(folder, "t.exe")
            env = dict(os.environ, PATH=os.path.dirname(gxx) + os.pathsep + os.environ.get("PATH", ""))
            r = subprocess.run([gxx, "-O1", "t.cpp", "-o", "t.exe"], cwd=folder, env=env, capture_output=True, text=True, errors="replace", timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            r = subprocess.run([exe], cwd=folder, env=env, capture_output=True, text=True, errors="replace", timeout=60)
            self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr)
            self.assertIn("40020 Vergleiche, 0 Abweichungen", r.stdout)
        finally:
            shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
