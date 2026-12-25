# Datei-Version: 1.02 (2026-12-25) - release_bauen.py
# gilt für Version 6.67
# History of Change
#   1.00  2026-12-03  Neu
#   1.01  2026-12-14  Entfernte Dateien (tools/entfernt_seit_4.93.txt) nicht mehr aus dem vorigen Paket übernehmen (PR 165, Issue 163)
#   1.02  2026-12-25  RELEASE_Hinweise nur noch ab dem letzten offiziellen Release (Harold): neue Option --offiziell, ältere
#                     Abschnitte entfallen (Verlauf: HOC_Anwender.md)
"""Baut Release_Stand_<neu>.zip (das Lieferpaket, nicht das GitHub-Release; das baut zip_erstellen.bat).

Aufruf (im Projektordner, neben python/ und wiki/):
    python tools/release_bauen.py --neu 6.06 --vorige 6.05 --vorpaket Release_Stand_6.05.zip \
        --notizen neu_606.md --forum forum_606.txt [--offiziell 6.05] [--datum 2026-12-10] [--ausgabe ausgabe]

Voraussetzungen:
  * Das vorige Release-Paket (--vorpaket): daraus kommen die alten Dateien und die alten Texte.
  * tools/geaendert_seit_4.93.txt: Liste der Dateien seit Stand 4.93 (pflegt tools/aenderungs_zips.py).
  * tools/entfernt_seit_4.93.txt (optional): entfernte Dateien, die nicht mehr ins Dateien-ZIP kommen.  # v1.01
  * --notizen: Markdown-Abschnitt für RELEASE_Hinweise, beginnt mit '**Neu seit <vorige> (<erste> bis <neu>):**'.
  * --offiziell: Version des letzten offiziellen Releases (Vorgabe: --vorige). Angeben, wenn --vorige ein Test-Release ist.  # v1.02
    RELEASE_Hinweise enthält nur die Abschnitte seit dieser Version, ältere aus dem vorigen Paket entfallen.  # v1.02
  * --forum: Text für das Forum (Forum_Aenderungen_<neu>.txt).
  * pandoc und wkhtmltopdf für die beiden PDF (fehlen sie, werden die PDF des vorigen Releases übernommen, mit Warnung).
Vorher: Dateiversionen in python/install/ANLEITUNG_Installation.md und BETATEST_Checkliste.md angehoben,
Checkliste um neue Punkte ergänzt, HOC-Dateien auf den neuen Stand gebracht.
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = ("<style>body{max-width:none!important;padding:0!important;margin:0!important;font-family:DejaVu Sans,Arial,sans-serif;"
       "font-size:10.5pt;line-height:1.4;margin:0}h1,h2,h3{color:#1a3a5c}h1{font-size:19pt}h2{font-size:15pt;border-bottom:1px solid #aaa}"
       "h3{font-size:12.5pt}table{border-collapse:collapse;width:100%;margin:8px 0}td,th{border:1px solid #999;padding:3px 6px;"
       "vertical-align:top;font-size:9.5pt}th{background:#e8eef5}code,pre{background:#f3f3f3;font-size:9pt}pre{padding:6px;"
       "white-space:pre-wrap}img{max-width:100%}tr{page-break-inside:avoid}</style>")


def rd(p):
    return open(p, encoding="utf-8", newline="").read()


def wr(p, s):
    open(p, "w", encoding="utf-8", newline="").write(s)


def naechste(v):  # '1.25' -> '1.26'
    a, b = v.split(".")
    return f"{a}.{int(b) + 1:02d}"


def datei_version(pfad):
    if not os.path.isfile(pfad) or not pfad.endswith((".py", ".md", ".js", ".csv", ".txt")):
        return None
    h = rd(pfad)[:1500]
    m = re.search(r"Datei-Version:\s*(\d+\.\d+)", h) or re.search(r"(?:^|\n)\W*Version:\s+(\d+\.\d+)", h)
    return m.group(1) if m else None


def seitenstand(pfad):
    m = re.search(r"Seitenstand (\d+\.\d+)", rd(pfad)[:400])
    return m.group(1) if m else "?"


def zahl(v):  # v1.02: '6.54' -> (6, 54), zum Vergleichen
    a, b = v.split(".")
    return int(a), int(b)


def hinweise_seit(alt, notizen, offiziell, neu):  # v1.02
    """Release-Hinweise mit den Abschnitten seit dem letzten offiziellen Release: neuer Abschnitt, dann passende alte."""
    i = re.search(r"(?m)^## Neu seit ", alt)
    if not i:
        sys.exit("In RELEASE_Hinweise wurde keine Überschrift '## Neu seit ...' gefunden")
    ende = re.search(r"(?m)^## ", alt[i.end():])
    teil = alt[i.start():i.end() + ende.start()] if ende else alt[i.start():]
    starts = [m.start() for m in re.finditer(r"(?m)^\*\*Neu seit \d+\.\d+", teil)] + [len(teil)]
    if len(starts) == 1:
        sys.exit("In RELEASE_Hinweise wurde kein Abschnitt '**Neu seit ...:**' gefunden")
    bleiben = [notizen.strip()]
    for a, b in zip(starts, starts[1:]):
        abschnitt = teil[a:b].strip()
        if zahl(re.match(r"\*\*Neu seit (\d+\.\d+)", abschnitt).group(1)) >= zahl(offiziell):
            bleiben.append(abschnitt)
    return (alt[:i.start()] + f"## Neu seit Version {offiziell} (bis {neu})\n\n" + "\n\n".join(bleiben)
            + "\n\nÄltere Änderungen: siehe HOC_Anwender.md.\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--neu", required=True)
    ap.add_argument("--vorige", required=True)
    ap.add_argument("--vorpaket", required=True)
    ap.add_argument("--notizen", required=True)
    ap.add_argument("--forum", required=True)
    ap.add_argument("--offiziell", default=None)  # v1.02
    ap.add_argument("--datum", default=datetime.date.today().isoformat())
    ap.add_argument("--ausgabe", default=os.path.join(ROOT, "ausgabe"))
    a = ap.parse_args()
    V, VP, D = a.neu, a.vorige, a.datum
    W = ROOT
    liste = os.path.join(W, "tools", "geaendert_seit_4.93.txt")
    if not os.path.isfile(liste):
        sys.exit("tools/geaendert_seit_4.93.txt fehlt (wird von tools/aenderungs_zips.py angelegt)")
    arbeit = tempfile.mkdtemp(prefix="release_")
    pre = os.path.join(arbeit, "pre")
    pkg = os.path.join(arbeit, "pkg")
    os.makedirs(pkg)
    zipfile.ZipFile(a.vorpaket).extractall(pre)

    def vorn(muster):
        t = [f for f in os.listdir(pre) if re.fullmatch(muster, f)]
        if len(t) != 1:
            sys.exit(f"im vorigen Paket nicht eindeutig: {muster} -> {t}")
        return t[0]

    # 1. Dateien-ZIP: alte Dateien, ersetzt durch die aktuellen Dateien der Liste
    zo = zipfile.ZipFile(os.path.join(pre, vorn(r"webmobaledlib_Dateien_Stand_.*\.zip")))
    # alt = [n for n in zo.namelist() if not n.endswith("/")]  # v1.01 (entfallen)
    weg_liste = os.path.join(W, "tools", "entfernt_seit_4.93.txt")  # v1.01
    weg = set()  # v1.01
    if os.path.isfile(weg_liste):  # v1.01
        weg = {z.strip() for z in open(weg_liste, encoding="utf-8") if z.strip() and not z.strip().startswith("#")}  # v1.01
    alt = [n for n in zo.namelist() if not n.endswith("/") and n not in weg]  # v1.01: entfernte Dateien nicht übernehmen
    if weg:  # v1.01
        print("entfernt (nicht im Dateien-ZIP):", len([n for n in zo.namelist() if n in weg]))  # v1.01
    chg = [z.strip() for z in open(liste, encoding="utf-8") if z.strip().startswith("python/")]
    alle = list(dict.fromkeys(alt + chg))
    geaendert = []
    with zipfile.ZipFile(os.path.join(pkg, f"webmobaledlib_Dateien_Stand_{V}.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in alle:
            fp = os.path.join(W, f)
            if os.path.isfile(fp):
                z.write(fp, f)
                if f not in alt or open(fp, "rb").read() != zo.read(f):
                    geaendert.append(f)
            else:
                z.writestr(f, zo.read(f))
                print("alt (im Projekt nicht vorhanden, aus dem vorigen Paket):", f)
    print("geändert gegenüber", VP, ":", len(geaendert))

    # 2. Wiki-ZIP und geänderte Seiten
    wz_alt = zipfile.ZipFile(os.path.join(pre, vorn(r"webmobaledlib_Wiki_Gesamt_Stand_.*\.zip")))
    wdir = os.path.join(W, "wiki", "webmobaledlib")
    wiki_geaendert = []
    with zipfile.ZipFile(os.path.join(pkg, f"webmobaledlib_Wiki_Gesamt_Stand_{V}.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(wdir)):
            fp = os.path.join(wdir, f)
            if os.path.isfile(fp):
                z.write(fp, f"wiki/webmobaledlib/{f}")
                n = f"wiki/webmobaledlib/{f}"
                if n not in wz_alt.namelist() or wz_alt.read(n) != open(fp, "rb").read():
                    wiki_geaendert.append(f"{f[:-4]} {seitenstand(fp)}")
        lm = os.path.join(W, "wiki", "LIESMICH_Wiki_Gesamt.md")
        if os.path.isfile(lm):
            z.write(lm, "wiki/LIESMICH_Wiki_Gesamt.md")

    # 3. unveränderte Dateien aus dem vorigen Paket, HOC aus dem Projekt
    for f in ("DATEIEN_IM_PAKET_Issue26.md", "RELEASE_Ablauf.md", "zip_erstellen.bat", "README.md", "START_HIER.md", "START_HIER.txt"):
        if os.path.isfile(os.path.join(pre, f)):
            shutil.copy(os.path.join(pre, f), os.path.join(pkg, f))
    for f in os.listdir(pre):
        if f.startswith("webmobaledlib_Firmware_"):
            shutil.copy(os.path.join(pre, f), os.path.join(pkg, f))
    for f in ("HOC_intern.md", "HOC_Anwender.md", "DATENUEBERTRAGUNG.md"):
        src = os.path.join(W, f) if os.path.isfile(os.path.join(W, f)) else os.path.join(pre, f)
        shutil.copy(src, os.path.join(pkg, f))

    # 4. PDF
    pandoc, wk = shutil.which("pandoc"), shutil.which("wkhtmltopdf")
    css = os.path.join(arbeit, "css.html")
    wr(css, CSS)
    for md, pdf in (("ANLEITUNG_Installation.md", "ANLEITUNG_Installation.pdf"), ("BETATEST_Checkliste.md", "BETATEST_Checkliste.pdf")):
        if pandoc and wk:
            src = os.path.join(W, "python", "install", md)
            t = os.path.join(arbeit, pdf + ".html")
            subprocess.check_call([pandoc, "-f", "gfm", "-t", "html5", "-s", "--metadata", "title=x", "-H", css, "-o", t, src],
                                  cwd=os.path.dirname(src))
            h = re.sub(r'<header id="title-block-header">.*?</header>', "", rd(t), flags=re.S)
            wr(t, h)
            subprocess.check_call([wk, "-q", "--enable-local-file-access", "-s", "A4", "-T", "15", "-B", "15", "-L", "15", "-R", "15",
                                   t, os.path.join(pkg, pdf)], stderr=subprocess.DEVNULL)
        else:
            print("WARNUNG: pandoc oder wkhtmltopdf fehlt, PDF vom vorigen Paket übernommen:", pdf)
            shutil.copy(os.path.join(pre, pdf), os.path.join(pkg, pdf))

    # 5. VERSIONEN
    ckl = rd(os.path.join(W, "python", "install", "BETATEST_Checkliste.md"))
    cl = re.search(r"Datei-Version: (\S+) \(", ckl[:300]).group(1)
    punkte = max(int(m) for m in re.findall(r"(?m)^(\d+)\. \*\*", ckl))
    vf = vorn(r"VERSIONEN_Stand_.*\.txt")
    v = rd(os.path.join(pre, vf))
    out = []
    for line in v.split("\n"):
        m = re.match(r"^(\S+\.(?:py|js))(\s+)(\d+\.\d+)$", line)
        if m:
            nv = datei_version(os.path.join(W, "python", m.group(1)))
            if nv and nv != m.group(3):
                line = m.group(1).ljust(36) + " " + nv
        out.append(line)
    v = "\n".join(out)
    erste = re.search(r"\*\*Neu seit .*? \((\d+\.\d+) bis ", rd(a.notizen))
    sec = [f"Neu seit {VP} (Versionen {erste.group(1) if erste else '?'} bis {V}), geaenderte Dateien (alle: webmobaledlib_Dateien_Stand_{V}.zip):"]
    for n in geaendert:
        p = n[len("python/"):]
        sec.append(p.ljust(36) + " " + (datei_version(os.path.join(W, "python", p)) or ""))
    if wiki_geaendert:
        sec.append("wiki/: " + ", ".join(wiki_geaendert) + " (im Wiki-Paket)")
    sec.append(f"Ausserhalb des Ordners python: HOC_intern.md, HOC_Anwender.md (Stand {V})")
    m = re.search(r"(?m)^Neu seit .*geaenderte Dateien", v)
    k = m.start() if m else len(v)
    v = v[:k] + "\n".join(sec) + "\n\n" + v[k:]
    v = re.sub(r"Release-Stand \S+ \(webmobaledlib.py Version \S+\)", f"Release-Stand {D} (webmobaledlib.py Version {V})", v, count=1)
    m = re.search(r"Datei-Version: (\d+\.\d+) \(\S+\) - VERSIONEN_Stand_\S+\.txt", v)
    v = v.replace(m.group(0), f"Datei-Version: {naechste(m.group(1))} ({D}) - VERSIONEN_Stand_{V}_{D}.txt", 1)
    v = re.sub(r"(BETATEST_Checkliste.pdf = Version )\S+", r"\g<1>" + cl, v)
    v = re.sub(r"(ANLEITUNG_Installation.pdf = Version )\S+", r"\g<1>" + V, v)
    v = v.replace(f"Stand_{VP}.zip", f"Stand_{V}.zip").replace(f"HOC_Anwender.md (Stand {VP})", f"HOC_Anwender.md (Stand {V})")
    v = re.sub(r"(webmobaledlib.py\s+)\d+\.\d+", r"\g<1>" + V, v, count=1)
    v = re.sub(r"(install/BETATEST_Checkliste.md\s+)\d+\.\d+(\s+\(Punkte bis )\d+", r"\g<1>" + cl + r"\g<2>" + str(punkte), v)
    wr(os.path.join(pkg, f"VERSIONEN_Stand_{V}_{D}.txt"), v)

    # 6. RELEASE_Hinweise
    h = rd(os.path.join(pre, vorn(r"RELEASE_Hinweise_.*\.md")))
    m = re.search(r"Datei-Version: (\d+\.\d+) \(\S+\) - RELEASE_Hinweise_\S+\.md", h)
    h = h.replace(m.group(0), f"Datei-Version: {naechste(m.group(1))} ({D}) - RELEASE_Hinweise_{V}.md", 1)
    h = h.replace(f"Gilt für MobaLedLib Studio {VP}", f"Gilt für MobaLedLib Studio {V}").replace(f"# MobaLedLib Studio {VP}", f"# MobaLedLib Studio {V}")
    h = h.replace(f"(Anleitung, Version {VP})", f"(Anleitung, Version {V})")
    h = re.sub(r"\(Checkliste für Betatester, Version [\d.]+\)", f"(Checkliste für Betatester, Version {cl})", h)
    # h = h.replace(f"(3.94 bis {VP})", f"(3.94 bis {V})")  # v1.02 (entfallen)
    # m = re.search(r"(?m)^\*\*Neu seit .*?:\*\*", h)  # v1.02 (entfallen)
    # if not m:  # v1.02 (entfallen)
    #     sys.exit("In RELEASE_Hinweise wurde kein Abschnitt '**Neu seit ...:**' gefunden")  # v1.02 (entfallen)
    # h = h[:m.start()] + rd(a.notizen).rstrip("\n") + "\n\n" + h[m.start():]  # v1.02 (entfallen)
    h = hinweise_seit(h, rd(a.notizen), a.offiziell or VP, V)  # v1.02
    wr(os.path.join(pkg, f"RELEASE_Hinweise_{V}.md"), h)
    shutil.copy(a.forum, os.path.join(pkg, f"Forum_Aenderungen_{V}.txt"))

    # 7. Gesamt-ZIP
    os.makedirs(a.ausgabe, exist_ok=True)
    ziel = os.path.join(a.ausgabe, f"Release_Stand_{V}.zip")
    if os.path.exists(ziel):
        os.remove(ziel)
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(pkg)):
            z.write(os.path.join(pkg, f), f)
    print(ziel)
    print(zipfile.ZipFile(ziel).namelist())
    shutil.rmtree(arbeit, ignore_errors=True)


if __name__ == "__main__":
    main()
