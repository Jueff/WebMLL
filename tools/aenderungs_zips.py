# Datei-Version: 1.00 (2026-12-03) - aenderungs_zips.py
# gilt für Version 6.05
"""Baut die beiden Änderungs-ZIPs nach jeder Änderung.

Aufruf (im Projektordner, neben python/ und wiki/):
    python tools/aenderungs_zips.py <vorige Version> <neue Version> <geänderte Datei> [weitere Dateien ...]
Beispiel:
    python tools/aenderungs_zips.py 6.05 6.06 python/webmobaledlib.py python/_web/web_tabs.py HOC_intern.md HOC_Anwender.md

Dateien: Pfade relativ zum Projektordner (python/..., wiki/webmobaledlib/*.txt, HOC_*.md).
Es entstehen im Ordner ausgabe/ (oder mit --ausgabe <Ordner>):
  Aenderungen_seit_Stand_<vorige>_Stand_<neu>.zip     nur die genannten Dateien
  Aenderungen_seit_Stand_4.93_Stand_<neu>.zip         alle Dateien seit Stand 4.93
Die Liste "alle Dateien seit 4.93" steht in tools/geaendert_seit_4.93.txt und wird hier ergänzt.
Die ZIPs enthalten die aktuellen Dateien aus dem Projektordner.
"""
import argparse
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTE = os.path.join(ROOT, "tools", "geaendert_seit_4.93.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vorige")
    ap.add_argument("neu")
    ap.add_argument("dateien", nargs="+")
    ap.add_argument("--ausgabe", default=os.path.join(ROOT, "ausgabe"))
    a = ap.parse_args()
    dateien = [d.replace("\\", "/") for d in a.dateien]
    fehlt = [d for d in dateien if not os.path.isfile(os.path.join(ROOT, d))]
    if fehlt:
        sys.exit("Datei nicht gefunden: " + ", ".join(fehlt))
    bisher = []
    if os.path.isfile(LISTE):
        bisher = [z.strip() for z in open(LISTE, encoding="utf-8") if z.strip()]
    alle = list(dict.fromkeys(bisher + dateien))
    with open(LISTE, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(alle) + "\n")
    os.makedirs(a.ausgabe, exist_ok=True)
    for name, liste in ((f"Aenderungen_seit_Stand_{a.vorige}_Stand_{a.neu}.zip", dateien),
                        (f"Aenderungen_seit_Stand_4.93_Stand_{a.neu}.zip", alle)):
        pfad = os.path.join(a.ausgabe, name)
        with zipfile.ZipFile(pfad, "w", zipfile.ZIP_DEFLATED) as z:
            for d in liste:
                z.write(os.path.join(ROOT, d), d)
        print(f"{pfad}: {len(liste)} Dateien")
    # veraltetes kumulatives ZIP der vorigen Version entfernen
    alt = os.path.join(a.ausgabe, f"Aenderungen_seit_Stand_4.93_Stand_{a.vorige}.zip")
    if os.path.isfile(alt):
        os.remove(alt)


if __name__ == "__main__":
    main()
