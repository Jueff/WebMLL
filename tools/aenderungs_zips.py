# Datei-Version: 1.03 (2026-12-30) - aenderungs_zips.py
# gilt für Version 7.15
# History of Change:
#   1.03  2026-12-30  Jede ZIP enthält ihre Prüfliste aenderungen_manifest.json (Ausgangsversion, Prüfsummen, entfallene Dateien), damit das Update-Menü
#                     sie einspielen kann. Option --geloescht, Liste tools/geloescht_seit_<basis>.txt. Zeilen mit '# v1.03'
#   1.02  2026-12-26  Kumulatives ZIP setzt auf Stand 6.77 auf (Harold, 2026-12-26). Zeilen mit '# v1.02'
#   1.01  2026-12-15  Kumulatives ZIP setzt auf Stand 6.31 auf (Harold, 2026-12-15): Option --basis (Vorgabe 6.31), eigene Liste
#                     tools/geaendert_seit_<basis>.txt; die Liste seit 4.93 wird für tools/release_bauen.py weiter gepflegt. Zeilen mit '# v1.01'
#   1.00  2026-12-03  Neu
"""Baut die beiden Änderungs-ZIPs nach jeder Änderung.

Aufruf (im Projektordner, neben python/ und wiki/):
    python tools/aenderungs_zips.py <vorige Version> <neue Version> <geänderte Datei> [weitere Dateien ...]
Beispiel:
    python tools/aenderungs_zips.py 6.05 6.06 python/webmobaledlib.py python/_web/web_tabs.py HOC_intern.md HOC_Anwender.md

Dateien: Pfade relativ zum Projektordner (python/..., wiki/webmobaledlib/*.txt, HOC_*.md).
Es entstehen im Ordner ausgabe/ (oder mit --ausgabe <Ordner>):
  Aenderungen_seit_Stand_<vorige>_Stand_<neu>.zip     nur die genannten Dateien
  Aenderungen_seit_Stand_<basis>_Stand_<neu>.zip      alle Dateien seit Stand <basis> (Vorgabe 6.77, Option --basis)  # v1.02
Die Liste "alle Dateien seit <basis>" steht in tools/geaendert_seit_<basis>.txt und wird hier ergänzt.  # v1.01
Die Liste tools/geaendert_seit_4.93.txt wird weiter ergänzt (tools/release_bauen.py braucht sie).  # v1.01
Die ZIPs enthalten die aktuellen Dateien aus dem Projektordner.
Dateien, die mit dieser Version entfallen: --geloescht python/<Datei> [weitere ...]. Sie kommen in tools/geloescht_seit_<basis>.txt und aus den Listen
der geänderten Dateien heraus. Das Update löscht sie beim Anwender. python/webmobaledlib.py muss immer dabei sein.
In tools/entfernt_seit_4.93.txt (für release_bauen.py) sind sie weiter von Hand einzutragen.
"""
import argparse
import json  # v1.03
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python"))  # v1.03
import release_tools  # noqa: E402  # v1.03
LISTE = os.path.join(ROOT, "tools", "geaendert_seit_4.93.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vorige")
    ap.add_argument("neu")
    ap.add_argument("dateien", nargs="+")
    ap.add_argument("--ausgabe", default=os.path.join(ROOT, "ausgabe"))
    # ap.add_argument("--basis", default="6.31", help="Stand, auf dem das kumulative ZIP aufsetzt")  # v1.01  # v1.02 (entfallen)
    ap.add_argument("--basis", default="6.77", help="Stand, auf dem das kumulative ZIP aufsetzt")  # v1.02
    ap.add_argument("--geloescht", nargs="+", default=[], help="Dateien, die mit dieser Version entfallen")  # v1.03
    a = ap.parse_args()
    weg = [d.replace("\\", "/") for d in a.geloescht]  # v1.03
    dateien = [d.replace("\\", "/") for d in a.dateien]
    fehlt = [d for d in dateien if not os.path.isfile(os.path.join(ROOT, d))]
    if fehlt:
        sys.exit("Datei nicht gefunden: " + ", ".join(fehlt))
    noch_da = [d for d in weg if os.path.isfile(os.path.join(ROOT, d))]  # v1.03
    if noch_da:  # v1.03
        sys.exit("Als gelöscht genannt, aber noch vorhanden: " + ", ".join(noch_da))  # v1.03
    if "python/webmobaledlib.py" not in dateien:  # v1.03
        sys.exit("python/webmobaledlib.py fehlt: ohne neue VERSION lässt sich die ZIP nicht einspielen.")  # v1.03
    version = release_tools.installed_version(os.path.join(ROOT, "python"))  # v1.03
    if release_tools.version_key(version) != release_tools.version_key(a.neu):  # v1.03
        sys.exit(f"VERSION in webmobaledlib.py ist {version}, angegeben ist {a.neu}.")  # v1.03
    # bisher = []  # v1.01 (entfallen)
    # if os.path.isfile(LISTE):  # v1.01 (entfallen)
    #     bisher = [z.strip() for z in open(LISTE, encoding="utf-8") if z.strip()]  # v1.01 (entfallen)
    # alle = list(dict.fromkeys(bisher + dateien))  # v1.01 (entfallen)
    # with open(LISTE, "w", encoding="utf-8", newline="\n") as f:  # v1.01 (entfallen)
    #     f.write("\n".join(alle) + "\n")  # v1.01 (entfallen)
    # fortschreiben(LISTE, dateien)  # v1.01: Liste seit 4.93 fuer release_bauen.py  # v1.03 (entfallen)
    fortschreiben(LISTE, dateien, weg)  # v1.01: Liste seit 4.93 fuer release_bauen.py  # v1.03
    basis_liste = os.path.join(ROOT, "tools", f"geaendert_seit_{a.basis}.txt")  # v1.01
    # alle = fortschreiben(basis_liste, dateien)  # v1.01  # v1.03 (entfallen)
    alle = fortschreiben(basis_liste, dateien, weg)  # v1.01  # v1.03
    alle_weg = fortschreiben(os.path.join(ROOT, "tools", f"geloescht_seit_{a.basis}.txt"), weg, dateien)  # v1.03
    os.makedirs(a.ausgabe, exist_ok=True)
    # for name, liste in ((f"Aenderungen_seit_Stand_{a.vorige}_Stand_{a.neu}.zip", dateien),  # v1.01 (entfallen)
    #                     (f"Aenderungen_seit_Stand_4.93_Stand_{a.neu}.zip", alle)):  # v1.01 (entfallen)
    # for name, liste in ((f"Aenderungen_seit_Stand_{a.vorige}_Stand_{a.neu}.zip", dateien),  # v1.01  # v1.03 (entfallen)
    #                     (f"Aenderungen_seit_Stand_{a.basis}_Stand_{a.neu}.zip", alle)):  # v1.01  # v1.03 (entfallen)
    for name, liste, geloescht, seit in ((f"Aenderungen_seit_Stand_{a.vorige}_Stand_{a.neu}.zip", dateien, weg, a.vorige),  # v1.03
                                         (f"Aenderungen_seit_Stand_{a.basis}_Stand_{a.neu}.zip", alle, alle_weg, a.basis)):  # v1.03
        pfad = os.path.join(a.ausgabe, name)
        with zipfile.ZipFile(pfad, "w", zipfile.ZIP_DEFLATED) as z:
            for d in liste:
                z.write(os.path.join(ROOT, d), d)
            z.writestr(release_tools.PATCH_NAME, pruefliste(liste, geloescht, seit, version))  # v1.03
        print(f"{pfad}: {len(liste)} Dateien")
    # veraltetes kumulatives ZIP der vorigen Version entfernen
    # alt = os.path.join(a.ausgabe, f"Aenderungen_seit_Stand_4.93_Stand_{a.vorige}.zip")  # v1.01 (entfallen)
    for alt in (os.path.join(a.ausgabe, f"Aenderungen_seit_Stand_{a.basis}_Stand_{a.vorige}.zip"),  # v1.01
                os.path.join(a.ausgabe, f"Aenderungen_seit_Stand_4.93_Stand_{a.vorige}.zip")):  # v1.01
        if os.path.isfile(alt) and a.vorige != a.basis:  # v1.01
            os.remove(alt)


def pruefliste(dateien, geloescht, seit, version):  # v1.03
    """Inhalt von aenderungen_manifest.json: nur Dateien unter python/, die das Update beim Anwender einspielt oder löscht"""  # v1.03
    inhalt = {}  # v1.03
    for d in dateien:  # v1.03
        if d.startswith("python/"):  # v1.03
            with open(os.path.join(ROOT, d), "rb") as f:  # v1.03
                inhalt[d[len("python/"):]] = f.read()  # v1.03
    vorhanden = {d.lower() for d in release_tools.iter_files(os.path.join(ROOT, "python"))}      # nur andere Schreibweise: unter Windows dieselbe Datei  # v1.03
    entfallen = [d[len("python/"):] for d in geloescht if d.startswith("python/")]  # v1.03
    info = release_tools.build_patch_info(inhalt, seit, version, [d for d in entfallen if d.lower() not in vorhanden])  # v1.03
    return json.dumps(info, indent=0, sort_keys=True, ensure_ascii=False)  # v1.03


# def fortschreiben(liste, dateien):  # v1.01  # v1.03 (entfallen)
def fortschreiben(liste, dateien, ohne=()):  # v1.03
    """Ergaenzt die Liste (eine Datei je Zeile) um die geaenderten Dateien, nimmt die Dateien aus ohne heraus und gibt die ganze Liste zurueck."""  # v1.03
    bisher = []  # v1.01
    if os.path.isfile(liste):  # v1.01
        bisher = [z.strip() for z in open(liste, encoding="utf-8") if z.strip()]  # v1.01
    # alle = list(dict.fromkeys(bisher + dateien))  # v1.01  # v1.03 (entfallen)
    alle = [d for d in dict.fromkeys(bisher + dateien) if d not in set(ohne)]  # v1.03
    with open(liste, "w", encoding="utf-8", newline="\n") as f:  # v1.01
        f.write("\n".join(alle) + "\n")  # v1.01
    return alle  # v1.01


if __name__ == "__main__":
    main()
