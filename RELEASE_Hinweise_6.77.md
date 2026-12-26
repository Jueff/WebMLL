Datei-Version: 1.48 (2026-12-26) - RELEASE_Hinweise_6.77.md
Gilt für MobaLedLib Studio 6.77 (Test-Release V4.1.0)

# MobaLedLib Studio 6.77 (Test-Release V4.1.0)

Anhänge dieses Releases: `webmobaledlib.zip` (Programm, mit `zip_erstellen.bat` Version 1.12 gebaut, `ROOT_IN_ZIP=1`), `START_HIER.txt` (erste Schritte), `ANLEITUNG_Installation.pdf` (Anleitung, Version 6.77) und `BETATEST_Checkliste.pdf` (Checkliste für Betatester, Version 4.98).
Installation: siehe `START_HIER.txt` und den Schnellstart der Anleitung. Aktualisieren: Menü **Hilfe → Update Testversion ...** und `test_V4.1.0-6.77` auswählen (das normale Update bietet Test-Releases nicht an), danach das Programm **neu starten** und die Seite mit Strg+F5 neu laden.

## Wichtig beim Aktualisieren

- **Update von 3.92 oder älter:** Das ZIP enthält ab diesem Release `START_HIER.txt` im obersten Ordner. Der Update-Code bis 3.92 weist so ein ZIP ab („Das ZIP enthält nicht den Ordner python …“). Wer 3.92 oder älter hat, aktualisiert zuerst auf 3.93 und dann auf 4.33, oder lädt das ZIP von Hand (siehe Anleitung, Kapitel 7).
- **Nach dem Update das Programm neu starten** und die Seite neu laden. Oben darf keine rote Meldung stehen.
- **Neues Programmsymbol (4.10):** Für die Verknüpfung auf dem Desktop den Installer noch einmal ausführen.

## Neu seit Version 6.61 (bis 6.77)

**Neu seit 6.61 (6.62 bis 6.77), Test-Release V4.1.0:**
- **Aufgeräumt (6.62 bis 6.71 und 6.73 bis 6.75, Issues 241 und 234):** Die alte Fenstertechnik (Tk) aus der Zeit vor der Weboberfläche ist entfernt, der Programmcode ist auf mehrere Dateien verteilt. Aussehen und Bedienung bleiben gleich.
- **Umfang:** Gegenüber V4.0.1 sind 167 Dateien gelöscht, 71 neu und 174 geändert, von jetzt insgesamt 2487.
- **Rückfrage beim Update:** Das Update von V4.0.1 löscht 167 Dateien des alten Programms und fragt vorher nach. Bitte „Ja, 167 Dateien löschen und aktualisieren“ wählen, vorausgewählt ist „Abbrechen“. Die eigene Konfiguration bleibt erhalten.
- **Virenscanner:** Das Update ändert und löscht in kurzer Zeit über 400 Dateien. Manche Virenscanner halten das für Ransomware und warnen. Kommt die Warnung genau während des Updates und nennt sie MobaLedLib Studio oder Python und den Programmordner, kann der Vorgang zugelassen werden.
- **Farbtest (6.76 und 6.77):** Mit verbundener LichtMaschine reagieren Farbtest, Servo Test und der Wechsel zwischen den Reitern schneller. Der Farbkreis staut sich auf langsamen Rechnern nicht mehr.
- **Blatt duplizieren (6.72):** Die Tabelle zeigt danach immer die Kopie.
- **Timeline Editor (6.65):** Beim Export verschwindet das Hinweisband der Zeilenauswahl nach „Abbrechen“.
- **Firmware:** Unverändert gegenüber V4.0.1. Wer von V4.0.1 kommt, muss sie nicht neu hochladen.
- **Python:** Python 3.10 wird in V4.1.0 weiter unterstützt. Eine spätere Version wird Python 3.11 oder neuer brauchen.
- **Version der Bibliothek:** Die Bibliothek MobaLedLib bleibt bei 3.6.0, deshalb steht im Programm und in der Startmeldung der LichtMaschine weiter 3.6.0.
- **Geprüft:** Windows mit LichtMaschine und Raspberry Pi (ESP32 über USB und WLAN, Pico Zero) von Harold. Noch zu prüfen: Neuinstallation unter Windows, Linux und auf dem Mac.

Ältere Änderungen: siehe HOC_Anwender.md.
