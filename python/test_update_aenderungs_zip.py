# Datei-Version: 1.00 (2026-12-30) - test_update_aenderungs_zip.py
# ----------------------------------------------------------------------------------------------
# Name:           test_update_aenderungs_zip.py
# Path:           test_update_aenderungs_zip.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu (Version 7.15)
# ----------------------------------------------------------------------------------------------
"""Update Testversion: Änderungs-ZIPs (nur die seit einer Version geänderten Dateien) erkennen, prüfen und einspielen."""
import json
import os
import shutil
import tempfile
import unittest
import zipfile
from unittest import mock

import release_tools
import userdata
from _web import web_update as wu

NAME = "Aenderungen_seit_Stand_7.13_Stand_7.14.zip"
OLD, NEW = "7.13 (2026-12-29)", "7.14 (2026-12-30)"


def main_file(version, required):
    return '# Datei-Version: %s - webmobaledlib.py\nREQUIRED_FILES = %r\nVERSION = "%s"\n' % (version[:4], required, version)


def module(version, text="x = 1\n"):
    return "# Datei-Version: %s (2026-12-30) - Test\n%s" % (version, text)


class PatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.project = os.path.join(self.tmp, "python")
        self.data = os.path.join(self.tmp, "daten")
        os.makedirs(self.data)
        patcher = mock.patch.object(userdata, "path", lambda *parts: os.path.join(self.data, *parts))
        patcher.start()
        self.addCleanup(patcher.stop)
        for rel, text in {"webmobaledlib.py": main_file(OLD, {"_web/a.py": "1.00", "b.py": "1.00"}), "_web/a.py": module("1.00"), "b.py": module("1.00"),
                          "alt.py": module("1.00"), "eigene.txt": "vom Anwender"}.items():
            self.write(rel, text)
        manifest = release_tools.build_manifest(self.project)
        del manifest["files"]["eigene.txt"]
        manifest["file_count"] -= 1
        self.write(release_tools.MANIFEST_NAME, json.dumps(manifest, indent=0, sort_keys=True))
        self.patch_files = {"webmobaledlib.py": main_file(NEW, {"_web/a.py": "1.01", "b.py": "1.00", "neu/c.py": "1.00"}),
                            "_web/a.py": module("1.01", "x = 22\n"), "neu/c.py": module("1.00")}

    def write(self, rel, text):
        path = os.path.join(self.project, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)

    def read(self, rel):
        with open(os.path.join(self.project, *rel.split("/")), encoding="utf-8") as fh:
            return fh.read()

    def exists(self, rel):
        return os.path.exists(os.path.join(self.project, *rel.split("/")))

    def make_zip(self, info=True, base="7.13", deleted=(), change=None):
        """Änderungs-ZIP mit Prüfliste (ab 7.15) oder ohne (bis 7.14); change: Dateien nach dem Erzeugen der Prüfliste ändern"""
        path = os.path.join(self.tmp, "webmobaledlib.zip")
        raw = {rel: text.encode("utf-8") for rel, text in self.patch_files.items()}
        with zipfile.ZipFile(path, "w") as zf:
            for rel, data in {**raw, **(change or {})}.items():
                zf.writestr("python/" + rel, data)
            zf.writestr("HOC_intern.md", "intern")
            zf.writestr("wiki/webmobaledlib/ota.txt", "Wiki")
            if info:
                zf.writestr(release_tools.PATCH_NAME, json.dumps(release_tools.build_patch_info(raw, base, NEW, deleted)))
        return path

    def install(self, path, name="", version=OLD):
        release, plan = wu.prepare(path, self.project, version, name)
        return plan, wu.apply(self.project, release, plan)

    def refused(self, path, text, name="", version=OLD):
        before = {rel: self.read(rel) for rel in release_tools.iter_files(self.project)}
        with self.assertRaises(wu.UpdateError) as caught:
            wu.prepare(path, self.project, version, name)
        self.assertIn(text, str(caught.exception))
        self.assertEqual(before, {rel: self.read(rel) for rel in release_tools.iter_files(self.project)})

    def check_installed(self):
        self.assertIn(NEW, self.read("webmobaledlib.py"))
        self.assertTrue(self.exists("neu/c.py"))
        self.assertEqual(self.read("eigene.txt"), "vom Anwender")
        self.assertFalse(self.exists("HOC_intern.md"))
        self.assertFalse(self.exists("wiki"))
        manifest = release_tools.load_installed_manifest(self.project)
        self.assertEqual(manifest["version"], NEW)
        self.assertEqual(release_tools.check_installation(self.project, hashes=True), [])
        self.assertEqual(set(wu.read_manifest()["files"]) - {release_tools.MANIFEST_NAME}, set(manifest["files"]))

    def test_mit_pruefliste(self):
        plan, result = self.install(self.make_zip(deleted=["alt.py", "eigene.txt", "nie_da.py"]))
        self.assertEqual(plan.delete, ["alt.py"], "eigene Dateien bleiben, auch wenn die ZIP sie nennt")
        self.assertFalse(self.exists("alt.py"))
        self.check_installed()
        self.assertFalse(os.path.exists(os.path.join(self.data, "release_cache")), "repair.py braucht ein vollständiges Release")
        self.assertTrue(wu.prepare(self.make_zip(), self.project, NEW)[1].empty)

    def test_bis_714_zaehlt_der_dateiname(self):
        for name in (NAME, "Aenderungen_seit_Stand_6.77_Stand_7.14 (1).zip", "https://example.org/x/" + NAME + "?raw=1"):
            with self.subTest(name=name):
                self.assertEqual(wu.prepare(self.make_zip(info=False), self.project, OLD, name)[1].delete, [])
        self.install(self.make_zip(info=False), NAME)
        self.assertTrue(self.exists("alt.py"))
        self.check_installed()

    def test_ohne_erkennbare_ausgangsversion(self):
        self.refused(self.make_zip(info=False), "Ausgangsversion", "download.zip")

    def test_ausgangsversion_zu_neu(self):
        self.refused(self.make_zip(), "setzt auf Version 7.13 auf", version="7.12 (2026-12-29)")

    def test_kein_rueckschritt(self):
        self.refused(self.make_zip(), "neuere Version", version="7.15 (2026-12-30)")

    def test_unvollstaendige_installation(self):
        self.write("b.py", module("0.99"))
        self.refused(self.make_zip(), "b.py")

    def test_beschaedigter_inhalt(self):
        self.refused(self.make_zip(change={"_web/a.py": b"# kaputt\n"}), "_web/a.py")

    def test_pfad_nach_aussen(self):
        self.refused(self.make_zip(deleted=["../daten/x"]), "Pfad")

    def test_von_hand_entpackt(self):
        """Meldung eines Testers: 7.14 von Hand über 7.13 entpackt, danach „andere Größe“ für jede geänderte Datei"""
        for rel, text in self.patch_files.items():
            self.write(rel, text)
        self.assertEqual(release_tools.check_installation(self.project), [])
        os.remove(os.path.join(self.project, "b.py"))
        self.assertEqual(release_tools.check_installation(self.project), ["fehlt: b.py"])
        self.write("b.py", module("1.00"))
        plan, _result = self.install(self.make_zip(), version=NEW)                 # dieselbe ZIP über das Menü bringt die Prüfliste in Ordnung
        self.assertEqual((plan.new, plan.changed), ([], [release_tools.MANIFEST_NAME]))
        self.check_installed()

    def test_naechste_zip_nach_entpacken_von_hand(self):
        """Die Prüfliste steht noch auf 7.12, von Hand kam 7.13: Auch b.py gilt danach mit dem Stand auf der Festplatte"""
        manifest = json.loads(self.read(release_tools.MANIFEST_NAME))
        manifest["version"] = "7.12 (2026-12-29)"
        self.write(release_tools.MANIFEST_NAME, json.dumps(manifest))
        self.write("b.py", module("1.05", "y = 12345\n"))
        self.install(self.make_zip())
        self.check_installed()

    def test_fehler_stellt_alten_stand_her(self):
        release, plan = wu.prepare(self.make_zip(deleted=["alt.py"]), self.project, OLD)
        before = {rel: self.read(rel) for rel in release_tools.iter_files(self.project) + [release_tools.MANIFEST_NAME]}
        write_one = wu._write_one

        def failing(zf, rel, project, relpath):
            if relpath == release_tools.MANIFEST_NAME:
                raise wu._Failed(relpath, "gesperrt")
            write_one(zf, rel, project, relpath)
        with mock.patch.object(wu, "_write_one", failing), self.assertRaises(wu.UpdateError):
            wu.apply(self.project, release, plan)
        self.assertEqual(before, {rel: self.read(rel) for rel in release_tools.iter_files(self.project) + [release_tools.MANIFEST_NAME]})

    def test_vollstaendiges_release_wie_bisher(self):
        for rel, text in self.patch_files.items():
            self.write(rel, text)
        os.remove(os.path.join(self.project, "eigene.txt"))
        self.write(release_tools.MANIFEST_NAME, json.dumps(release_tools.build_manifest(self.project)))
        path = os.path.join(self.tmp, "voll.zip")
        release_tools.build_zip(self.project, path)
        self.write("b.py", module("1.00", "z = 3\n"))
        plan, _result = self.install(path, NAME)
        self.assertEqual(plan.changed, ["b.py"])
        self.assertTrue(os.path.exists(os.path.join(self.data, "release_cache", "webmobaledlib_7.14.zip")))


if __name__ == "__main__":
    unittest.main()
