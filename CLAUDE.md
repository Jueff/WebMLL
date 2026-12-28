# CLAUDE.md – MobaLedLib Studio (webMobaLedLib)
*Datei-Version: 1.34 (2026-12-28), gilt für Version 7.04*

Projekt: NiceGUI-Webversion „MobaLedLib Studio“ (Port des Excel-/Tk-Programms pyMobaLedLib), Entwickler Harold Linke. Repository auf GitHub: haroldlinke/WebMLL. Aktueller Stand beim Anlegen dieser Datei: **6.05 (2026-12-03)**, letzter Release **Release_Stand_6.05**.

## Arbeitsweise (feste Regeln von Harold)
- **Antworten immer auf Deutsch.** In sichtbaren Texten die Schreibweise **„LichtMaschine“**.
- **Version:** Maßgeblich ist `VERSION = "x.yy (Datum)"` in `python/webmobaledlib.py`. Es darf genau **eine** aktive VERSION-Zeile geben, ältere stehen als Kommentar. Updater und `release_tools.py` lesen diese Zeile.
- **Jede geänderte Python-Datei** bekommt einen Header: Datei-Version, Name, Path (relativ zu `python/`), Version, Last Update, Author: Harold Linke, Licence: LGPL V2.1, History of Change (Version, Datum, Beschreibung). Kein Header vorhanden: einfügen. Bei jeder Änderung Header und History aktualisieren. Die History enthält höchstens die **30 neuesten Einträge** (Harold 2026-12-24), ältere beim Aktualisieren löschen.
- **Geänderte Zeilen** bekommen `# vX.YY` (X.YY = Dateiversion). **Ersetzte Zeilen** bleiben als Kommentar stehen, markiert mit `# vX.YY (entfallen)`. Bei großen Umbauten vorher fragen. **Ausnahme Aufräumen (Issue 241, Harold 2026-12-24):** gelöschter Code wird ganz gelöscht, nicht auskommentiert; auskommentierte Zeilen von vor 6.20 sind seit 6.64 entfernt.
- **Jede Datei, die geliefert wird**, trägt oben eine Versionsnummer. Dokumente (Anleitung, Checkliste, Release-Hinweise, Wiki-Seiten) tragen Datei-Version **und** „gilt für Version X“.
- **REQUIRED_FILES** in `webmobaledlib.py`: Für jede geänderte Datei die Mindestversion eintragen (seit 7.04 je Datei genau ein Eintrag, alphabetisch, vorhandenen Eintrag ändern; `test_required_files.py` prüft das), sonst erkennt der Updater die Änderung nicht.
- **Neue Texte** (`tr(...)`) kommen als Zeile ans Ende von `python/csv/Languages.csv` (9 Spalten: `Web`, leer, Deutsch, Englisch, Niederländisch, Französisch, Italienisch, Spanisch, Dänisch; Trennzeichen `;`; Felder mit `;` in Anführungszeichen; Platzhalter wie `{name}` in allen Sprachen gleich). Mindestens Deutsch eintragen, Übersetzungen nachziehen.
- **Parameternamen** eines Makros stehen in `python/csv/Lib_Macros.csv` (zum Beispiel `MinHue`, `MaxHue`), nicht in `Define_substitutes.txt`. Fehler in 6.04 durch Verwechslung.
- **Anwender sollen nie von Hand** in wichtigen Dateien (zum Beispiel `start_windows.bat`) ändern müssen. Einstellungen gehören als Option in die Einstellungen der Oberfläche.
- **GitHub** kann Claude nicht selbst beschreiben: Antworten auf Issues, Pull Requests und Forumsbeiträge als **Entwurf** liefern.

## Lieferung nach jeder Änderung
Skripte im Ordner `tools/` (Projektordner, neben `python/`):
- `python tools/aenderungs_zips.py <vorige> <neu> <Dateien…>` baut beide Änderungs-ZIPs nach `ausgabe/` und pflegt `tools/geaendert_seit_6.77.txt` (Basis des kumulativen ZIPs, Option `--basis`) sowie `tools/geaendert_seit_4.93.txt` (für `release_bauen.py`).
- `python tools/release_bauen.py --neu X --vorige Y --vorpaket Release_Stand_Y.zip --notizen neu.md --forum forum.txt` baut `Release_Stand_X.zip` (braucht pandoc und wkhtmltopdf für die PDF). War das vorige Paket ein Test-Release: `--offiziell <Version des letzten offiziellen Releases>` angeben. Die Release-Hinweise enthalten nur die Änderungen seit dem letzten offiziellen Release (Harold, 2026-12-25). Kopfzeile der Skripte lesen.

Nur die geänderten Dateien, mit kurzer Liste (Datei, Version, Änderung). Zwei ZIPs, in der Struktur der `webmobaledlib.zip`:
1. `Aenderungen_seit_Stand_6.77_Stand_<neu>.zip` (kumulativ, alle Änderungen seit 6.77, Harold 2026-12-26; vorher seit 6.31, davor seit 4.93)
2. `Aenderungen_seit_Stand_<vorige>_Stand_<neu>.zip` (nur seit der letzten Version)

Inhalt: Python-Dateien unter `python/…`, Wiki-Seiten unter `wiki/webmobaledlib/*.txt`, `HOC_intern.md` und `HOC_Anwender.md` im Hauptordner.
- **HOC_intern.md:** pro Version ein Abschnitt mit Anlass und Tabelle „Datei, Version, Änderung“.
- **HOC_Anwender.md:** pro Version „Neue Funktionen:“ und „Korrekturen:“, je Punkt ein kurzer Satz.
- Beide HOC-Dateien enthalten nur die Versionen **6.xx** (Harold 2026-12-24).
- Nach der Änderung `python -c "import ast; ast.parse(...)"` für jede geänderte Python-Datei und vorhandene Tests laufen lassen (`python/test_*.py`).
- **`test_firmware_build.py` läuft nur beim Erzeugen einer Release oder wenn es manuell gestartet wird.** Bei normalen Testläufen wird er ausgelassen, auch nicht bei Änderungen an C++-Code (`.h`, `.ino`, `.cpp`). Grund: Der Test (PlatformIO-Build) ist langsam und scheitert ohne Toolchain.
- Mehrere zusammengehörige Dateien immer in **einer** ZIP liefern.

## Wünsche und Releases
- Gesammelte Wünsche erst bauen, wenn Harold **„umsetzen“** schreibt (vorher nach Aufwand sortiert antworten). Blockierende Fehler von Testern gern sofort einzeln.
- Einen vollständigen **Release** (ZIP, PDFs, Versionsliste) nur, wenn Harold **„Release“** oder „Release-Stand“ schreibt.
- **Release-Inhalt** (Release_Stand_<V>.zip): `webmobaledlib_Dateien_Stand_<V>.zip` (alte Dateien plus geänderte aus der kumulativen ZIP), `webmobaledlib_Wiki_Gesamt_Stand_<V>.zip`, `ANLEITUNG_Installation.pdf`, `BETATEST_Checkliste.pdf` (aus den `.md` unter `python/install/`, Pandoc und wkhtmltopdf), `VERSIONEN_Stand_<V>_<Datum>.txt` (Abschnitt „Neu seit <vorigem Release>“), `RELEASE_Hinweise_<V>.md` (nur Änderungen seit dem letzten offiziellen Release), `Forum_Aenderungen_<V>.txt`, `HOC_intern.md`, `HOC_Anwender.md`, `DATENUEBERTRAGUNG.md`, `README.md`, `START_HIER.md/.txt`, `RELEASE_Ablauf.md`, `DATEIEN_IM_PAKET_Issue26.md`, `zip_erstellen.bat`, ESP32-OTA-Firmware-ZIP (Stand 3.37). Gebaut wird es mit `tools/release_bauen.py`; der Ablauf für das GitHub-Release steht in `RELEASE_Ablauf.md` (das baut `zip_erstellen.bat`).
- Vor dem Release: Checkliste (`BETATEST_Checkliste.md`) um die neuen Punkte ergänzen (zuletzt bis Punkt 485), Datei-Versionen anheben.

## Technik, die man kennen sollte
- Update-Reihenfolge: `web_update.version_key` nimmt das letzte alleinstehende Zahlenpaar aus Tag oder Name (6.00 ist größer als 5.99).
- Import aus dem Excel-Programm: `python/proggen/M17_Import_old_Data.py`, `M18_Save_Load.py` (Funktion `__Copy_and_Clear_Sheet`, Schleife begrenzt seit 5.96).
- Startseite: `python/_web/web_startpage.py`; Einstellungen: `_web/web_tabs.py` (Parameter) und `_web/web_params.py` (Gruppen).
- Fenster: je Fenster eine Datei in `python/_web/forms/` (seit 6.65), angelegt in `F00_mainbuttons.init_UserForms` und `pattgen/D00_Forms.init_UserForms`. Der Dialog läuft über `web_dialogs.call_in_loop`, ohne Browser gilt Abbrechen.
- Hauptdatei (seit 6.67): Logik ohne Oberfläche in `_web/web_logic.py`, Startfunktionen in `_web/web_start.py`, JavaScript und CSS in `_web/mll_js/` (je Datei ein Kopf bis zur ersten Leerzeile, geladen von `_web/web_js.py`). Seitenaufbau `build_page()` und `main()` bleiben in `webmobaledlib.py`.
- Bereiche der Hauptseite (seit 6.68): `build_page()` ist in sieben Paketen nach `_web/main/` aufgeteilt (Issue 234, fertig mit 6.75), je Bereich eine Klasse (`saving.py`, `quit.py`, seit 6.69 `update.py`, `printing.py`, `search.py`, seit 6.70 `connection.py`, `upload.py`, seit 6.71 `sheet_tabs.py`, `graphics.py`, seit 6.73 `editing.py`, `dcc_buttons.py`, seit 6.74 `table.py`, `columns.py`, `selection.py`, `commands.py`, `toolbar.py`, seit 6.75 `tab_pages.py`, `settings.py`, `menu.py`, `startup.py`), gemeinsames Objekt `MainPage` (`main_page.py`), je Browserfenster neu. Zugriff nur über `self.page`. In `build_page()` bleiben Kopfzeile, Reiterleiste, Suchfeld, Tabelle und das Verbinden der Bereiche; Elemente, die ein Bereich schon beim Aufbau braucht, dort gleich nach dem Anlegen in `main_page` eintragen. Neue Funktionen der Hauptseite kommen in den passenden Bereich, nicht in `build_page()`.
- Serielle Anschlüsse (seit 6.80, Issue 328): Liste und Einordnung nur über `headless/headless_ports.py` (`list_ports`, `find_port`, `is_present`, `classify`), nie `comports()` direkt; `test_headless_ports.py` prüft das. Der einzige Aufruf von `comports()` steht seit 6.95 in `serial_transport.list_com_ports`, das `headless_ports` benutzt. Einen Anschluss der Programmverbindung nie direkt mit `close()` schließen, sondern über `close_when_idle` in `_web/web_serial.py` (seit 6.79, Issue 333). Unter Windows nie mit `read()` auf Daten warten, solange ein anderer Thread schließen könnte: der Treiber des Uno bricht das Lesen nicht ab, der Anschluss bleibt belegt (6.81, `_read_byte`).
- Befehle zum Kompilieren und Hochladen (seit 6.96, Issue 65): nur über `headless/headless_process.py` starten (`run`, mehrere Befehle in `operation()`), nie mit eigenem `Popen` und Leseschleife. Dort stehen UTF-8, Prozessgruppe, Zeitgrenze, Maskierung und Abbrechen für alle Upload-Wege; `test_headless_process.py` prüft das. Das Modul importiert nur die Standardbibliothek.
- PlatformIO (seit 6.97, Issue 65): pio, Pakete, Build-Ordner, esptool und espota nur über `headless/headless_pio.py`, nie den Ordner `.platformio` selbst zusammensetzen. Im Programm Generator weiter `M08.Find_PIO` (legt zusätzlich `pio.cmd` für Smart App Control an). Ein Projekt neben der LichtMaschine bekommt mit `environ(<Name>)` einen eigenen Arbeitsbereich. `test_headless_pio.py` prüft das.
- ESP32 mit WLAN (seit 6.98, Issue 65): Setup übertragen und minimale Firmware laufen über `proggen/M43_ESP32_OTA.py`, nie Bauen oder Flashen in die Oberfläche schreiben. Der ESP32-S3 geht immer über den normalen Weg in M08. `test_esp32_ota_ablauf.py` prüft den Ablauf.
- Vor- und Nacharbeit beim Hochladen (seit 6.99, Issue 65): alle Upload-Wege benutzen aus `proggen/M08_ARDUINO.py` `Run_Fast_Update`, `Report_Failure`/`Show_Build_Failed`/`Show_Upload_Failed`, `Send_Config_After_Flash` und `Show_Upload_Done`. Eigene Meldungen je Weg nur für Fehler vor dem Bauen. Nach „Vorgang abbrechen“ kommt keine Meldung.
- Mehrere ESP32 im WLAN (seit 7.00, Issue 288): Die Firmware meldet ihre MAC-Adresse als `id=` in `~MLLINFO`, das Blatt merkt sie sich in `esp32_wlan["device"]` (`known_device`, `remember_device` in `headless_esp32_ota.py`). Vorhandene Hostnamen nie ändern, sonst findet das Programm das Gerät nicht mehr. Neue Blätter benennt `name_new_sheet`.
- USB oder WLAN (seit 7.01, Issue 65): Die Wahl steht je Blatt in `esp32_wlan["transport"]` (`usb`, `wlan`, leer = noch nicht gewählt). Nur `choose_transport` in `_web/web_esp32_ota.py` fragt, und nur einmal. Hochladen wechselt nie von selbst von WLAN auf USB. Welche LichtMaschine WLAN darf, steht in `transports` in `csv/Lichtmaschinen_prop.json`.
- Dateien der Anwender (seit 7.03, Issues 416 bis 419): Tabellen und Einstellungen nur über `headless/headless_safe_file.py` schreiben (`write_json`: Hilfsdatei, dann ersetzen, Fehler an den Aufrufer), unlesbare mit `keep_broken` aufheben, nie still überschreiben. Speichern, Zwischensicherung und Wiederherstellen in `_web/main/saving.py` umfassen auch die Mappen in `OTHER_WORKBOOKS` (Muster des Timeline Editors). `test_datenverlust.py` prüft das.
- Testwerkzeug Fake-Geräte (seit 6.95, Pull Request 407): `python/fake_start.py` spielt unter Windows an einem com0com-Paar ein Gerät vor, Anleitung in `python/fakedevice.md`. Ohne com0com und ohne gestartetes Fake ändert es nichts. Ändert sich eine Meldung der Firmware (`#?`, `~MLLINFO`, Startmeldung) oder kommt ein Gerät in `Lichtmaschinen_prop.json` dazu, `fake_firmware.py` und `test_fake_firmware.py` anpassen.
- Tabellen des Programm Generators (seit 6.92): Alle zwölf Blätter kommen nur aus `python/csv/<Name>.csv` (seit 6.93 ohne `Lib_Macros_ext.csv`), die frühere Excel-Datei `Prog_Generator_MobaLedLib.xlsm` ist entfernt (letzter Stand mit VBA-Code: Git-Historie, Version 6.91). In `Config.csv` nie Zeilen einfügen oder verschieben: `Named_Ranges.csv` und die gespeicherten Einstellungen der Anwender hängen an den Zeilennummern. `Languages.csv` enthält seit 6.93 auch die Texte der Web-Oberfläche (früher `Web_Languages.csv`): Zeilen mit dem Typ `Web` stehen hinter der Tabelle, kommen nicht in das Blatt und werden von `_web/web_i18n.py` gelesen (`catalog_rows`). `openpyxl` braucht nur noch „Importieren v. altem Programm“. Makros und Parameter von Extensions (`EX.…`) gehören nicht in diese Dateien, das Programm trägt sie beim Start ein. `test_tabellen_csv.py` prüft das.
- Tk: Seit 6.66 importiert keine Datei mehr `tkinter`; `python/test_ohne_tk_grundlage.py` prüft das. Meldungen über `P01.MsgBox`, Dateien über `web_dialogs`. Einzige Ausnahme: Auswahl von `g++` in `simulator_linux/compiler_install.py` (eigener Prozess).
- Farbbalken im Parameterdialog: `_web/forms/macro_params.py` (`HUE_KEYS`, `_add_hue_row`, „An LED zeigen“).
- PlatformIO unter Linux: die Platine liegt in `python/Boards/`, die `platformio.ini` nennt `boards_dir = Boards` (Issue 112).
- Windows und Umlaute im Benutzerprofil (z. B. `C:\Users\Jürgen`): Dateien, die Windows-Programme aufrufen (`pio.cmd`, Stapel- und `.cmd`-Dateien, Startdateien), nie mit `encoding='ascii', errors='replace'` schreiben. Das `?` ersetzt das Zeichen still, der Aufruf findet dann die Datei nicht (Issue 151). Pfade für Befehlsdateien über `GetShortPath` (Windows-API `GetShortPathNameW`) in die 8.3-Form bringen und mit `isascii()` prüfen; ist der Pfad nicht ASCII, lieber einen Fehler melden. Tests dazu in `python/test_pio_umlaut.py`.
- Die DCC-Testtasten senden `@<Adresse> <Richtung> 01`. Der rote Taster, der nach dem Einschalten erst beim zweiten Druck reagiert, ist ein **Firmware-Fehler** (ENABLE_STORE_STATUS, Jürgen Winkler, ab 10.12. wieder da), nicht im Studio.

## Offene Punkte (Stand 6.05)
1. **Issue 112** (nanoatmega328full unter Linux): Fix 6.01 ist **nicht an Hardware getestet**. Antwortentwurf fehlt.
2. **Forumsantwort zu Wunsch 1 (Rückgängig):** Strg+Z/Strg+Y und „Inkrementell speichern“ gibt es schon, Entwurf fehlt.
3. **Übersetzungen** der neuen Texte (Startseite, Import, Startmeldungen, „An LED zeigen“): Vorschläge von Claude, von Muttersprachlern prüfen lassen.
4. **Servo Test:** Verzögerung und Reset-Dialog unter Ubuntu mit Nano (Tester); sehr langsame PCs (um 0,9 GHz) ruckeln beim Servo Test. Keine Code-Änderung.
5. **PatternConfigurator-Einstellungen** aus Excel werden beim Import nicht übernommen.
6. Wiki: fehlende Bilder; Ursache für „Neustart nach Update“ unter Ubuntu mit Firefox; Pull Request 84 (moosbewohner) prüfen; Layout auf dem iPad; zurückgestellte Ideen zu LM-Ausgängen.
7. Neu seit 6.02 bis 6.05 (Makroauswahl verschieben, Startmeldungen, Farbbalken) nur per Test oder von Harold am PC geprüft, nicht auf dem iPad oder an Hardware.

## Erste Schritte in einer neuen Sitzung
1. `HOC_intern.md` (oberster Abschnitt) und diese Datei lesen.
2. `VERSION` in `python/webmobaledlib.py` prüfen: muss zum letzten HOC-Eintrag passen.
3. Bei einer Aufgabe zuerst die betroffenen Dateien lesen, dann nach den Regeln oben ändern.
