# PeterScheulde MobaLedLib Extension 

The library adds Peters alternativ scheduler to MobaLedLib.

More information see https://wiki.mobaledlib.de.

Questions / suggestions / praise / ...
  mobaledlibl@gmx.de

**Revision History:**

**Ver.: 0.01** 26.03.2024: initial test release
**Ver.: 0.16** 18.10.2024: Erste fertige Version (Beta).
**Ver.: 0.17** 25.10.2024: Fehler, wenn 2 Hausobjekte verwendet wurden.
**Ver.: 0.18** 05.01.2025: Debuging: Dank Jürgen (jueff) gibt es jetzt keinen Kompilerfehler mehr mit Streaming.
					       Debuging: Wenn Zufall verkürzt wird, LED mit ausgeben.
					       Variablendefinition aus Modulen herausgenommen, da Probleme mit ESP32.
**Ver.: 0.19** 29.06.2025: DstVar global definiert.
					       Raspberry Pico hinzugefügt. Danke Gerald.
**Ver.: 0.20** 25.08.2025: Bei einem Neustart wird ein alter Einschaltbefehl sofort aktiviert. Beispiel die LED soll um 8 Uhr angehen.
						   Bisher musste ein mal Mitternacht abgewartet werden, bis der Schaltauftrag aktiviert wurde. 
						   Jetzt passiert es nach dem Reset.
**Ver.: 0.21** 26.02.2026  Übergabe-Parameter DstVar* und enableCh wahlweise 8 oder 16 Bit (DatVar hat dann 16 Bit bei ESP32 & RP20, 8Bit bei Nano)
						   Korrektur der Abarbeitung von mehreren Objekten.
						   Debugausgabe "SchaltzeitInfo" angepasst.
						   Proc_Schedule: Wenn xZufall == 0 ist, wird eine Zwangspause zwischen 2 Schaltungen eingefügt von 100 mSec.
**Ver.: 0.22** 06.03.2026  MobaLedLib.properties angepasst an pyMobaLedLib ab Version 7.1.6 (Danke Harold).
**Ver.: 0.23** 18.06.2026  Random anpassen wegen Pico 2W. Random darf nicht mit Zufall = 0 aufgerufen werden (Danke Jörn).
**Ver.: 0.24** 18.06.2026  Vergessene Debug-Info beseitigt.
**Ver.: 0.25**             Optimiert: RAM & Flash-Reduktion + non-blocking Pausentimer. 
                           Static-Optimierung: MyAktTime, Hilfsfunktionen & Konstanten statisch (RAM-Ersparnis bei mehreren Instanzen).
                           Weitere RAM/Flash-Optimierung für viele Instanzen (Nano/AVR):
                           - LED-Anzahl einmalig berechnet (keine Zählschleife)
                           - ToDoCntSum entfernt
                           -  Status als bool
                           - %512 durch &0x1FF ersetzt
                           - früher Return wenn Schaltzeit nicht erreicht
                           - gemeinsamer Pausentimer (statisch) für RAM-Ersparnis
                           - kein Blockieren in Proc_Schedule, wenn Schaltzeit nicht erreicht.
		                       Danke an Jürgen (@jueff).
**Ver.: 0.26** 12.11.2026  Debugausgabe korrigiert. Infotext Zufall-Berechnung hinzu.
**Ver.: 0.27** 02.12.2026  Sichere Schaltaufträge, wenn mehrere Objekte geschaltet werden (auch bei Zufall = 0).
**Ver.: 0.28** 03.12.2026  Fehler wenn mehrere Objekte geschaltet wurden.
                           Korrektur Loop in Proc_Schedule.
**Ver.: 0.29** 11.12.2026  Fehlerkorrektur Bei mehreren Objekten wurden nicht alle geschaltet und zur falschen Zeit. 
**Ver.: 0.30** 13.12.2026  Neue Routine für Debug-Ausgaben. Danke an Jürgen (Jueff).
                           LastSwitchMillis() wieder eingeführt, um die Schaltvorgänge bei Zufall = 0 zu verzögern. 
**Ver.: 0.31** 14.12.2026  Neustart: Wenn mehrere Objekte geschaltet werden, wird jetzt ein sofortiger Schaltauftrag ausgelöst.
**Ver.: 0.32** 16.12.2026	Vorschlag Jürgen (Jueff), noch nicht auf Hardware geprüft:
					1. ESP32: Die Schaltlogik läuft jetzt in loop2() statt loop(). loop() läuft auf Kern 1 und ruft Set_Input()
					   unabhängig von MobaLedLib.Update() (Kern 0, MLLTask) auf. Landet der Aufruf mitten in Update(), nachdem
					   das Muster der LED ausgewertet wurde, geht TURNED_ON in Inp_Processed() verloren: Die LED schaltet nicht.
					   delay(5) hat den Aufruf nur zufällig hinter das Ende von Update() geschoben. delay(5) entfällt,
					   in der Schleife gibt es kein delay (blockiert alles andere).
					2. ToDoCnt zählt nur noch LED's, die im Zielzustand stehen (vorher alle). Stand eine LED schon richtig,
					   wurde ToDoCnt nie 0 und die Schaltung blieb bis zum Neustart stehen.
**Ver.: 0.33** 17.12.2026	Vorschlag Jürgen (Jueff), noch nicht auf Hardware geprüft:
**Ver.: 0.34** 17.12.2026  Vorschlag (noch nicht auf Hardware geprüft): Schaltzeit gilt als erreicht, wenn sie seit dem letzten Tick überschritten wurde (statt exaktem Vergleich).
					1. Die Schaltlogik läuft immer in loop(), nie in loop2() (MLLMainLoop ruft extensions.loop() im Thread von MobaLedLib.Update() auf).
					2. Neustart: SwitchVal = MyAktTime() statt MyAktTime() + 1u (der exakte Vergleich wurde bei Zeitsprüngen übersprungen).
					                           


