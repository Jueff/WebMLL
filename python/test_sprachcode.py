# -*- coding: utf-8 -*-
# Datei-Version: 1.00 (2026-12-18) - test_sprachcode.py
# Test für ExcelAPI.XLA_Application._system_sprachcode (Ersatz für locale.getdefaultlocale)
import os
import sys
import unittest
import warnings
import locale

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class SystemSprachcodeTest(unittest.TestCase):

    def setUp(self):
        import ExcelAPI.XLA_Application as XLA
        self.func = XLA._system_sprachcode

    def test_liefert_none_oder_sprachcode(self):
        result = self.func()
        self.assertTrue(result is None or (isinstance(result, str) and result[:2].isalpha()),
                        "unerwarteter Wert: %r" % (result,))

    def test_gleiche_sprache_wie_getdefaultlocale(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            old = locale.getdefaultlocale()[0]
        result = self.func()
        if old is None:
            self.skipTest("getdefaultlocale liefert keine Sprache")
        self.assertIsNotNone(result)
        self.assertEqual(old[:2].lower(), result[:2].lower())

    @unittest.skipUnless(sys.platform == "win32", "Windows-API")
    def test_windows_nicht_englischer_name(self):
        # getlocale() liefert unter Windows Namen wie 'German_Austria'; der Sprachcode muss 'de-AT' o. ä. sein
        result = self.func()
        self.assertIsNotNone(result)
        self.assertIn(result[2:3], ("-", "_"))


if __name__ == "__main__":
    unittest.main()
