# Datei-Version: 1.00 (2026-12-13) - test_simulator_default_so.py
# Tests fuer den Linux-Rueckfall (M39 1.28): ohne g++ die mitgelieferte Bibliothek Configuration/default/linux_<arch>,
# und die Standardausgabe von build_snapshot.py (1.02). Der Dialog wird nachgebildet.
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proggen.M39_Simulator as M39
import proggen.M38_Extensions as M38
import simulator_linux.compiler_install as CI
import simulator_linux.build_snapshot as BSN
import _web.web_dialogs as WD
from vb2py.vbconstants import vbOK, vbCancel


class TestLinuxFallback(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        M39._sim_has_ext = False
        patcher = mock.patch.object(M39.M09, "Get_Language_Str", side_effect=lambda text, *a, **k: text)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _default_dir(self, with_file):
        if with_file:
            open(os.path.join(self.tmp.name, "libMobaLedLibWrapper.so"), "w").close()
        return self.tmp.name

    def test_fallback_used_when_build_fails(self):
        with mock.patch.object(M39, "_build_simulator", return_value=None), \
             mock.patch.object(M39, "_so_default", return_value=self._default_dir(True)):
            self.assertEqual(M39._so_file(), os.path.join(self.tmp.name, "libMobaLedLibWrapper.so"))

    def test_no_file_no_fallback(self):
        with mock.patch.object(M39, "_build_simulator", return_value=None), \
             mock.patch.object(M39, "_so_default", return_value=self._default_dir(False)):
            self.assertIsNone(M39._so_file())

    def test_built_library_wins(self):
        with mock.patch.object(M39, "_build_simulator", return_value="/built/lib.so"), \
             mock.patch.object(M39, "_so_default", return_value=self._default_dir(True)):
            self.assertEqual(M39._so_file(), "/built/lib.so")

    def test_extensions_warning_shown_once(self):
        M39._fallback_notified = False
        M39._sim_has_ext = True
        with mock.patch.object(M39, "_build_simulator", return_value=None), \
             mock.patch.object(M39, "_so_default", return_value=self._default_dir(True)), \
             mock.patch.object(M39, "_Log"), mock.patch.object(M39.P01, "MsgBox") as box:
            M39._so_file()
            M39._so_file()
            self.assertEqual(box.call_count, 1)
        M39._sim_has_ext = False
        M39._fallback_notified = False

    def test_linux_dialog_ohne_extensions_returns_true(self):
        with mock.patch.object(M38, "Get_Simulator_Extension_Info", return_value={"ctors": ["x"], "problems": []}), \
             mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="other"), \
             mock.patch.object(M39, "_so_default", return_value=self._default_dir(True)), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbOK) as box:
            self.assertTrue(M39._ensure_compiler())
            self.assertEqual(box.call_args[0][3][vbOK], "Ohne Extensions")

    def test_linux_dialog_abbrechen_stops(self):
        with mock.patch.object(M38, "Get_Simulator_Extension_Info", return_value={"ctors": ["x"], "problems": []}), \
             mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="other"), \
             mock.patch.object(M39, "_so_default", return_value=self._default_dir(True)), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbCancel):
            self.assertFalse(M39._ensure_compiler())


class TestLinuxArch(unittest.TestCase):
    def test_arch_names(self):
        for machine, arch in [("x86_64", "x64"), ("AMD64", "x64"), ("aarch64", "arm64"), ("armv7l", "arm")]:
            with mock.patch.object(M39.platform, "machine", return_value=machine):
                self.assertEqual(M39._linux_arch(), arch, machine)


class TestSnapshotDefaultOut(unittest.TestCase):
    def test_windows_default(self):
        with mock.patch.object(BSN.os, "name", "nt"):
            self.assertTrue(BSN._default_out().replace("\\", "/").endswith("Configuration/default/x64/MobaLedLibWrapper.dll"))

    def test_linux_default(self):
        with mock.patch.object(BSN.os, "name", "posix"), mock.patch.object(BSN.platform, "machine", return_value="x86_64"):
            self.assertTrue(BSN._default_out().replace("\\", "/").endswith("Configuration/default/linux_x64/libMobaLedLibWrapper.so"))

    def test_other_linux_arch_has_no_default(self):
        with mock.patch.object(BSN.os, "name", "posix"), mock.patch.object(BSN.platform, "machine", return_value="aarch64"):
            self.assertIsNone(BSN._default_out())


if __name__ == "__main__":
    unittest.main()
