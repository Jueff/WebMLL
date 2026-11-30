Startprogramme fuer die Startseite von MobaLedLib Studio (Version 5.35)
=====================================================================

Hier liegen die Programme, die der Knopf "Anfangen" der Startseite in die Tabelle der gewaehlten Zentrale laedt.
Die Dateien sind MLL_pgf-Dateien (Programm Generator: Datei -> PGF-Datei speichern).

Namen (ohne Leerzeichen, genau so geschrieben):

  <LichtMaschine>_<Zentrale>.MLL_pgf    zum Beispiel  Pico_Zero_MoLLi_Selectrix.MLL_pgf
  <LichtMaschine>.MLL_pgf               zum Beispiel  Pico_Zero_MoLLi.MLL_pgf

Das Programm sucht zuerst die Datei fuer die Kombination, dann die Datei der LichtMaschine allein.
Gibt es keine, wird die leere Tabelle der Zentrale geoeffnet und die Startseite weist darauf hin.

LichtMaschine (Teil des Namens): Der Name steht pro Produkt im Feld "program" der Datei csv/Lichtmaschinen_prop.json.
  Classic_Mini        LichtMaschine Classic und LichtMaschine Mini (Arduino Nano)
  Pro                 LichtMaschine Pro (ESP32)
  Pico_Zero_MoLLi     LichtMaschine Pico Zero und LichtMaschine MoLLi (Raspberry Pi Pico)

Zentrale (Teil des Namens, nur fuer die Datei der Kombination):
  DCC, Selectrix, LNet, CAN     ("Ohne Zentrale" benutzt die Tabelle DCC, also DCC)

Die Datei wird in die aktive Tabelle der Zentrale geladen (wie "PGF-Datei lesen" mit Ziel aktive Tabelle).
