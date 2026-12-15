# Datei-Version: 1.00 (2026-12-14) - test_dyn_config_retry.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dyn_config_retry.py
# Path:           test_dyn_config_retry.py
# Version:        1.00
# Last Update:    2026-12-14
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-14  Neu: send_blob wiederholt die ganze Übertragung, wenn die Antwort auf einen DATA-Block ausbleibt
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "headless"))
import headless_dyn_config as DC  # noqa: E402

SIG = "0123456789abcdef"


class FakeLink:
    """Nachbildung von Link: send/read/clear. 'silent' = Liste (Durchlauf, Blocknummer), auf die keine Antwort kommt."""

    def __init__(self, silent=(), always_silent=False, error_on_data=False):
        self.sent = []
        self.silent = set(silent)
        self.always_silent = always_silent
        self.error_on_data = error_on_data
        self.run = 0
        self.block = 0
        self.pending = None
        self.pos = 0

    def clear(self):
        pass

    def send(self, line):
        self.sent.append(line)
        if line.startswith("~MLLCFG BEGIN"):
            self.run += 1
            self.block = 0
            self.pos = 0
            self.pending = "READY"
        elif line.startswith("~MLLCFG DATA"):
            n = len(bytes.fromhex(line.split()[3]))
            self.block += 1
            if self.error_on_data:
                raise DC.DynConfigError("Fehler vom Geraet: test")
            if self.always_silent or (self.run, self.block) in self.silent:
                self.pending = None
            else:
                self.pos += n
                self.pending = "ACK %d" % self.pos
        elif line == "~MLLCFG END":
            self.pending = "OK"
        else:
            self.pending = None

    def read(self, kind, timeout):
        msg, self.pending = self.pending, None
        return msg if msg is not None and msg.startswith(kind) else None

    def count(self, text):
        return sum(1 for s in self.sent if s.startswith(text))


def make_blob():
    return DC.pack_blob(bytes(i % 251 for i in range(700)), b"\x15\x40\x01", b"", b"", b"\x2c\x01\x01", 5, SIG)


class SendBlobRetryTests(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(DC, "SEND_RETRY_PAUSE", 0)
        p.start()
        self.addCleanup(p.stop)
        self.blob = make_blob()
        self.assertGreater(len(self.blob), 2 * DC.CHUNK_BYTES)

    def test_ok_ohne_wiederholung(self):
        link = FakeLink()
        DC.send_blob(link, self.blob)
        self.assertEqual(link.count("~MLLCFG BEGIN"), 1)
        self.assertEqual(link.count("~MLLCFG END"), 1)

    def test_zweiter_block_ohne_antwort_wird_wiederholt(self):
        link = FakeLink(silent=[(1, 2)])
        done = []
        DC.send_blob(link, self.blob, lambda a, b: done.append(a))
        self.assertEqual(link.count("~MLLCFG BEGIN"), 2)
        self.assertEqual(link.count("~MLLCFG ABORT"), 1)
        self.assertEqual(link.count("~MLLCFG END"), 1)
        self.assertEqual(done[-1], len(self.blob))

    def test_zwei_wiederholungen_dann_ok(self):
        link = FakeLink(silent=[(1, 2), (2, 1)])
        DC.send_blob(link, self.blob)
        self.assertEqual(link.count("~MLLCFG BEGIN"), 3)

    def test_dauerhaft_ohne_antwort(self):
        link = FakeLink(always_silent=True)
        with self.assertRaises(DC.DynConfigError) as ctx:
            DC.send_blob(link, self.blob)
        self.assertEqual(str(ctx.exception), "Keine Antwort auf DATA 0")
        self.assertEqual(link.count("~MLLCFG BEGIN"), DC.SEND_ATTEMPTS)
        self.assertEqual(link.sent[-1], "~MLLCFG ABORT")

    def test_fehler_vom_geraet_wird_nicht_wiederholt(self):
        link = FakeLink(error_on_data=True)
        with self.assertRaises(DC.DynConfigError) as ctx:
            DC.send_blob(link, self.blob)
        self.assertTrue(str(ctx.exception).startswith("Fehler vom Geraet"))
        self.assertEqual(link.count("~MLLCFG BEGIN"), 1)


if __name__ == "__main__":
    unittest.main()
