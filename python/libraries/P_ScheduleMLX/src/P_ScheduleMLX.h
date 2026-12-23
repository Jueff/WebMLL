#pragma once
#ifndef __P_SCHEDULEEXTENSION__
#define __P_SCHEDULEEXTENSION__

#if !defined(AVR) && !defined(ESP32) && !defined(ARDUINO_RASPBERRY_PI_PICO) // Pico hinzugefügt 22.5.2025 gebo
#error Platform is not supported
#endif

#include <MLLExtension.h>

//#define _PeterDebug				// allgemeiner Debug
#if defined(_PeterDebug)
#include <Helpers.h>
#define sched_printf(Format, ...) printf_serial(F(Format), ##__VA_ARGS__) // V0.30
#else
#define sched_printf(Format, ...) // V0.30
#endif

/*
P_ScheduleExtension
V 0.01 	17.05.2024	Test mit 5 Parametern (Dest1, TestN, enableCh (SI_1), start und end) Mit Zufallszeit fest im Programm (x_zufall = 15).
V 0.02 	20.05.2024	Debug-Ausgabe hinzu.
V 0.03 	20.05.2024	Zufallswert über Variable aus Prog-Gen.
V 0.04	29.05.2024	Neue Version: Aufruf-Parameter:
          <= nicht realisiert, Parameterart verworfen!
V 0.05	17.06.2024  Eingabe über Uhrzeit. Damit neue Parameter:
            dstVar1				Erste Variable			Variable
            dstVarN				Letzte Variable			Variable
            enableCh			SI_1					Nummer der Enable Eingangs
            start_Std			Start-Stunde			0 - 23
            start_Min			Start-Minute			0 - 59
            end_Std				Ende-Stunde				0 - 23
            end_Min				Ende.Minute				0 - 59
            zufall				Zufall-Tick				0 - 99
          Umrechnung der Uhrzeit in Ticks erledigt.
V 0.06	01.07.2024	Erste funktionierende Realisierung.
          Uhr2Tick Funktion geprüft. Ok!
          Einzelfunktion mit einer Variablen geprüft. Ok
V 0.07	04.07.2024	Bei mehreren Variablen werden nicht immer alle geschaltet. Sie werden direkt hintereinander geschaltet.
V 0.08	07.07.2024	Jetzt werden alle Varablen geschaltet. Aber immer noch schnell in Random-Art.
V 0.09	09.07.2024	SwitchVal Überlauf/negativer Wert wird jetzt umgerechnet, alledings in der gleichen DatState.
V 0.10	21.07.2024	Eingeschränkte Funktion: Mehrere Objekte schalten fast gleichzeitig (Haus1 ... Haus5).
          Hinweis: Minimale Schaltzeit 1 Tick entspricht min. 3 Minuten!
V 0.11	25.08.2024	Umstellung auf neue Zeitrechnung. Mehrere Objekte werden aber fast gleichzeitig geschaltet.
V 0.12	28.08.2024	Prüfung der Schaltzeiten bei CalcSwitchVal, nicht befriedigend.
V 0.13	09.09.2024	Ist die Zeit zwischen ein und aus kleiner als der Zufallswert, wird 2/3 der Zeitdifferenz als Zufallswert verwendet.
V 0.14	16.10.2024	Debug erweitert. Ergebnis von CalcSwitchVal konnte > 512 sein, damit wurde eine Blockade ausgelöst.
          Probleme bei mehreren Varablen.
V 0.15	17.10.2024	Tests. Bei kurzer Schaltdifferenz wurde manchmal ein Schaltpunkt übersprungen.
V 0.16	21.10.2024	Neuer Umrechnungsfaktor, wenn Zufall > Schaltdifferenz (Wert zwischen ein und aus bzw. aus und ein).
          Beta-Version 1
V 0.17 	25.10.2024	Fehler bei der Abfrage nach Objekten (beginnen mit 0 nicht 1). Dadurch schalten 2 Objekte gleichzeitig.
          Debugausgabe, wenn Zufall programmtechnisch gekürzt wird.
          Beta-Version 2
V 0.18	05.01.2025	Debuging: Dank Jürgen (jueff) gibt es jetzt keinen Kompilerfehler mehr mit Streaming.
          Debuging: Wenn Zufall verkürzt wird, LED mit ausgeben.
          Variablendefinition aus Modulen herausgenommen, da Probleme mit ESP32.
V 0.19	29.06.2025	DstVar global definiert.
          Raspberry Pico hinzugefügt. Danke Gerald.
V 0.20	25.08.2025	Bei einem Neustart wird ein alter Einschaltbefehl sofort aktiviert. Beispiel: die LED soll um 8 Uhr angehen. Bisher musste ein mal
          Mitternacht abgewartet werden, bis der Schaltauftrag aktiviert wurde. Jetzt passiert es nach dem Reset.
          Nicht mehr benötigte Debug-Ausgaben entfernt.
          Variablen wieder bei den Funktionen.
V 0.21  03.12.2025	Übergabe-Parameter DstVar* und enableCh wahlweise 8 oder 16 Bit (DatVar hat dann 16 Bit bei ESP32 & RP2040, 8Bit bei Nano)
          Korrektur der Abarbeitung von mehreren Objekten.
          Debugausgabe "SchaltzeitInfo" angepasst.
          Proc_Schedule: Wenn xZufall == 0 ist, wird eine Zwangspause zwischen 2 Schaltungen eingefügt von 100 mSec.
V 0.22  06.03.2026	MobaLedLib.properties angepasst an pyMobaLedLib ab Version 7.1.6 (Danke Harold).
V 0.23  18.06.2026	Random anpassen wegen Pico 2W. Random darf nicht mit Zufall = 0 aufgerufen werden (Danke Jörn).
V 0.24	18.06.2026	Vergessene Debug-Info beseitigt.
V 0.25  Optimiert: RAM & Flash-Reduktion + non-blocking Pausentimer. 
        Static-Optimierung: MyAktTime, Hilfsfunktionen & Konstanten statisch (RAM-Ersparnis bei mehreren Instanzen).
        Weitere RAM/Flash-Optimierung für viele Instanzen (Nano/AVR):
        - LED-Anzahl einmalig berechnet (keine Zählschleife)
        - ToDoCntSum entfernt
        - Status als bool
        - %512 durch &0x1FF ersetzt
        - früher Return wenn Schaltzeit nicht erreicht
        - gemeinsamer Pausentimer (statisch) für RAM-Ersparnis
        - kein Blockieren in Proc_Schedule, wenn Schaltzeit nicht erreicht.
		Danke an Jürgen (@jueff).
V 0.26  12.11.2026  Debugausgabe korrigiert. Infotext Zufall-Berechnung hinzu.
V 0.27  02.12.2026  Sichere Schaltaufträge, wenn mehrere Objekte geschaltet werden (auch bei Zufall = 0).
V 0.28  03.12.2026  Fehler wenn mehrere Objekte geschaltet wurden.
                    Korrektur Loop in Proc_Schedule.
V 0.29  11.12.2026  Fehlerkorrektur Bei mehreren Objekten wurden nicht alle geschaltet und zur falschen Zeit. 
V 0.30  13.12.2026  Neue Routine für Debug-Ausgaben. Danke an Jürgen (Jueff).
					LastSwitchMillis() wieder eingeführt, um die Schaltvorgänge bei Zufall = 0 zu verzögern. 
V 0.31  14.12.2026  Neustart: Wenn mehrere Objekte geschaltet werden, wird jetzt ein sofortiger Schaltauftrag ausgelöst.
V 0.32  16.12.2026	Vorschlag Jürgen (Jueff), noch nicht auf Hardware geprüft:
					1. ESP32: Die Schaltlogik läuft jetzt in loop2() statt loop(). loop() läuft auf Kern 1 und ruft Set_Input()
					   unabhängig von MobaLedLib.Update() (Kern 0, MLLTask) auf. Landet der Aufruf mitten in Update(), nachdem
					   das Muster der LED ausgewertet wurde, geht TURNED_ON in Inp_Processed() verloren: Die LED schaltet nicht.
					   delay(5) hat den Aufruf nur zufällig hinter das Ende von Update() geschoben. delay(5) entfällt,
					   in der Schleife gibt es kein delay (blockiert alles andere).
					2. ToDoCnt zählt nur noch LED's, die im Zielzustand stehen (vorher alle). Stand eine LED schon richtig,
					   wurde ToDoCnt nie 0 und die Schaltung blieb bis zum Neustart stehen.
V 0.33  17.12.2026	Vorschlag Jürgen (Jueff), noch nicht auf Hardware geprüft:
					1. Die Schaltlogik läuft immer in loop(), nie in loop2(). Seit LEDs_AutoProg.ino (15.12.2026) ruft MLLMainLoop()
					   extensions.loop() im selben Thread wie MobaLedLib.Update() auf (ESP32: MLLTask, Kern 0). loop2() läuft auf dem
					   ESP32 auf dem anderen Kern und ist dafür nicht geeignet. Die Aufteilung ESP32 / andere Plattformen aus 0.32 entfällt.
					2. Neustart: SwitchVal = MyAktTime() statt MyAktTime() + 1u. Der Schaltzeitpunkt wird exakt verglichen. Nach einem langen
					   Start holt Update_DayAndNightTimer() die Zeit einen Schritt pro Durchlauf nach, MyAktTime springt dann zwischen zwei
					   20-fps-Aufrufen um mehrere Ticks und überspringt SwitchVal (vermutete Ursache, nicht gemessen). Mit MyAktTime() schaltet
					   die erste LED im selben Aufruf, die übrigen folgen über istLED unabhängig von der Zeit.
V 0.34  17.12.2026	Vorschlag Jürgen (Jueff), noch nicht auf Hardware geprüft:
					Schaltzeit gilt als erreicht, wenn sie seit dem letzten Tick überschritten wurde (TimeReached).
					Vorher exakter Vergleich: springt MyAktTime über die Schaltzeit, wurde sie übersprungen.
V 0.35  22.12.2026	Vorschlag Jürgen (Jueff), noch nicht auf Hardware geprüft:
					1. Stehen zur Schaltzeit alle LED's schon im Zielzustand, wechselt die Phase trotzdem (EndPhase). Vorher
					   wartete die Instanz für immer auf dieselbe Phase und schaltete nie wieder.
					2. setup() setzt den Merker für die Zeitrechnung zurück (Neustart im Simulator).
					

*/

#ifdef _PeterDebug
#define MyProg_MSG "0.35"  // Debugausgabe der Version
#endif

/*
Definition in InitDefs.h:
enum DayState_E : uint8_t	// --> don't change the sequence
    {
    Unknown = 0,
    SunSet  = 1,  	// 12 - 24 Uhr
    SunRise = 2		// 0 Uhr - 12 Uhr Sonnenaufgang
	}

// Results generated by Get_getInputut()
#define INP_OFF            0b00000000
#define INP_ON             0b00000011
#define INP_TURNED_ON      0b00000001
#define INP_TURNED_OFF     0b00000010
#define INP_INIT_OFF       0b00000110
 Es ist NICHT moeglich den Ausgang einer Logic Funktion mehrfach zu verwenden weil dadurch
 Zustaende verloren gehen. Die Eingaenge haben 4 verschiedene Zustaende
   INP_OFF            B00000000
   INP_ON             B00000011
   INP_TURNED_ON      B00000001
   INP_TURNED_OFF     B00000010
                              ^
 Die Logic Funktion setzt nur das Letzte Bit.
 Der vorangegabgegangene Zustand wird im Bit mit der Wertigkeit 2 gespeichert.
 Dieses Bit wird am einde einer Updateschleife gesetzt.
 Wenn mehrere Logic Funktionen in die gleiche Variable schreiben, dann wird der Letzte Zustand
 nicht richtig gesetzt => INP_TURNED_ON / _OFF geht verloren ;-(
 
 
 Zufall-Berechnung bei Aufrufen mit mehreren Adressen:
	xZufall wird für die Schaltzeit einzelner Adressen in Objekten mit mehreren Adressen verwendet.
	Bei Einzel_LED'
	Startzeit	Endzeit		Zufall    Adressen 		xZufall
	   10:00       14:00      40         6             6
	   10:00       14:00      15         6             2
	   10:00       14:00       5         6             0
	   
	Bei Einzel-Adressen ist der xZufall ohne Bedeutung (Standardwert 1)
	
 
*/

#ifndef inch_t
#define inch_t uint8_t
#endif

class P_ScheduleExtension : public MLLExtension
{
public:
  // Defines für my_FirstLedStatus
  static constexpr uint8_t myLedUnKnow = 0;
  static constexpr uint8_t myLedOn = 1;
  static constexpr uint8_t myLedOff = 2;

private:
  // --- Instanzspezifische Variablen (müssen pro Instanz getrennt sein) ---
  inch_t dstVar1;
  inch_t dstVarN;
  inch_t enableCh;
  uint8_t zufall;
  uint8_t ledCount;
  uint8_t ToDoCnt;
  uint16_t my_start;
  uint16_t my_end;
  uint16_t SwitchVal;
  bool neuStart;
  bool firstStateOn;
  uint8_t istLED = 0u;                         //  Anzahl zu geschaltete Objekte 0.27


  // --- Statische, gemeinsame Variablen für ALLE Instanzen (Header-Safe via Getter) ---
  // Da MyAktTime für alle Instanzen identisch ist, sparen wir hier RAM pro Instanz.
  static uint16_t& MyAktTime()
  {
    static uint16_t myAktTimeVal = 0;
    return myAktTimeVal;
  }

  #ifdef _PeterDebug
  uint8_t orgZufall = 0u;
  uint8_t neuZufall = 0u;
  uint8_t start_Std = 0u, start_Min = 0u, end_Std = 0u, end_Min = 0u;

  static uint16_t& Delta_MyAktTime()
  {
    static uint16_t val = 0u;
    return val;
  }

  static uint8_t& flagMitternacht()
  {
    static uint8_t val = 0u;
    return val;
  }
#endif

public:
  // Constructor
  //-----------------------------------------------------------------------------------------------
  P_ScheduleExtension(inch_t dstVar1, inch_t dstVarN, inch_t enableCh,
    uint8_t start_Std, uint8_t start_Min,
    uint8_t end_Std, uint8_t end_Min,
    uint8_t zufalltick)
    : dstVar1(dstVar1),
    dstVarN(dstVarN),
    enableCh(enableCh),
    zufall(zufalltick),
    ledCount((uint8_t)(dstVarN - dstVar1 + 1)),
    ToDoCnt(0),
    my_start(0),
    my_end(0),
    SwitchVal(0),
    neuStart(true),
    firstStateOn(true)
#ifdef _PeterDebug
    , orgZufall(zufalltick),
    neuZufall(zufalltick),
    start_Std(start_Std),
    start_Min(start_Min),
    end_Std(end_Std),
    end_Min(end_Min)
#endif
  {
    my_start = Uhr2Tick(start_Std, start_Min);
    my_end = Uhr2Tick(end_Std, end_Min);

    uint16_t z_diff;

    if (my_start < my_end)
    {
      z_diff = (my_end - my_start);
      if ((z_diff / 2u) <= zufall)
      {
        zufall = (uint8_t)((z_diff * 2u) / 5u);
      }
      z_diff = (uint16_t)((my_start + 512u) - my_end);
      if ((z_diff / 2u) <= zufall)
      {
        zufall = (uint8_t)((z_diff * 2u) / 5u);
      }
    }
    else
    {
      z_diff = (uint16_t)(512u - my_start + my_end);
      if ((z_diff / 2u) <= zufall)
      {
        zufall = (uint8_t)((z_diff * 2u) / 5u);
      }
    }

#ifdef _PeterDebug
    neuZufall = zufall;
#endif
  }

private:
  // Statische Hilfsfunktionen (benötigen keinen this-Zeiger -> effizienter im Code)
  //--------------------------------------
  static uint8_t P_RundenMinTakt(uint8_t Minuten)
  //--------------------------------------
  // Teile Minuten durch 3 und runde.
  // Das Runden der Minuten geschieht aus Speicherplatz-Gründen sehr einfach.
  {
    uint8_t minuteRund = Minuten / 3u;
    if ((Minuten % 3u) >= 2u) minuteRund++;
    return minuteRund;
  }

  //--------------------------------------------------
  static uint16_t Uhr2Tick(uint8_t x_stunde, uint8_t x_minute)
  //--------------------------------------------------
  // Umrechnung der Uhrzeit in MLL-Ticks
  {
    uint16_t takt = (uint16_t)x_stunde * 21u;
    if (x_stunde > 2u)  takt++;
    if (x_stunde > 6u)  takt++;
    if (x_stunde > 10u) takt++;
    if (x_stunde > 12u) takt++;
    if (x_stunde > 13u) takt++;
    if (x_stunde > 17u) takt++;
    if (x_stunde > 21u) takt++;
    takt += P_RundenMinTakt(x_minute);
    if (x_minute > 29u) takt++;
    return takt;
  }
  
 
    //----------------------------------------------------------------
  // V0.34: Schaltzeit gilt als erreicht, wenn sie seit dem letzten Tick ueberschritten wurde.
  // MyAktTime() kann zwischen zwei 20-fps-Aufrufen mehrere Ticks springen (Darkness holt nach einem Start nach).
  // Der exakte Vergleich hat dann die Schaltzeit uebersprungen.
  static uint16_t& PrevAktTime()
  {
    static uint16_t val = 0u;
    return val;
  }

  static bool& Gestartet()	// V0.35: setup() setzt den Merker zurück
  {
    static bool val = false;
    return val;
  }

  static void SetAktTime(uint16_t neu)
  {
    if (!Gestartet())	// V0.35
    {
      Gestartet() = true;	// V0.35
      MyAktTime() = neu;
      PrevAktTime() = neu;
      return;
    }
    if (neu != MyAktTime())
    {
      PrevAktTime() = MyAktTime();
      MyAktTime() = neu;
    }
  }

	//------------------------------------------
	// V 0.34: Ist sw genau die aktuelle Zeit, gibt sie sofort true zurück.
	// Sonst misst sie von prev (dem Wert vor dem letzten Sprung) aus:
	//  fCur ist die Strecke von prev bis cur.
	// fSw ist die Strecke von prev bis zur Schaltzeit.
	// Liegt die Schaltzeit auf dieser Strecke (fSw <= fCur), wurde sie im letzten Sprung überschritten, und das Ergebnis ist true.
	// fSw != 0 schließt den Fall sw == prev aus. Dieser Zeitpunkt wurde schon beim vorherigen Tick behandelt.
  static bool TimeReached(uint16_t sw)
  {
    const uint16_t cur = MyAktTime();
    if (sw == cur) return true;
    const uint16_t prev = PrevAktTime();
    const uint16_t fCur = (uint16_t)((cur - prev) & 0x1FFu);
    const uint16_t fSw = (uint16_t)((sw - prev) & 0x1FFu);
    return (fSw != 0u) && (fSw <= fCur);
  }

static void Proc_ScheduleMyTime(MobaLedLib_C&)
  //------------------------------------------
  // Neue MLL-Zeitrechnung aus Darkness & DayState ->  0/511 = Mitternacht, 256 = 12  Uhr Mittag
  // Wird regelmässig über LOOP aufgerufen.
  {
    if (DayState == SunSet)
    {
      SetAktTime((uint16_t)(Darkness + 256u));
    }
    else
    {
      SetAktTime((uint16_t)(256u - Darkness));
    }
  }

#ifdef _PeterDebug
 void AktUhrzeit()
  {
    if (Delta_MyAktTime() != MyAktTime())
    {
      uint16_t Minutes = ((uint32_t)MyAktTime() * 24u * 60u) / 512u;
      sched_printf("P_S- +Uhrzeit: %02d:%02d", (int)(Minutes/60), (int)(Minutes%60)); // V0.30
      sched_printf(" MyAktTime %d Darkness: %d", (int)MyAktTime, (int)Darkness); // V0.30
      sched_printf(" DayState %d\r\n", (int)DayState); // V0.30
      Delta_MyAktTime() = MyAktTime();
    }
  }

  void SchaltzeitInfo(uint8_t xLed, uint8_t xAnAus, uint8_t xZufall)
  {
    uint16_t Minutes = ((uint32_t)MyAktTime() * 24u * 60u) / 512u;
    if (xAnAus == myLedOn)
    {
      sched_printf("P_S- ++Schaltzeit: %02d:%02d", (int)(Minutes/60), (int)(Minutes%60)); // V0.30
      sched_printf(" Soll Ein: %02d:%02d", (int)start_Std, (int)start_Min); // V0.30
      sched_printf(" Zufall: %3d xZufall: %3d", (int)zufall, (int)xZufall); // V0.30
      sched_printf(" - LED: %4d Zustand: %d\r\n", (int)xLed, (int)xAnAus); // V0.30
    } else {
      sched_printf("P_S- --Schaltzeit: %02d:%02d", (int)(Minutes/60), (int)(Minutes%60)); // V0.30
      sched_printf(" Soll Aus: %02d:%02d", (int)end_Std, (int)end_Min); // V0.30
      sched_printf(" Zufall: %3d xZufall: %3d", (int)zufall, (int)xZufall); // V0.30
      sched_printf(" - LED: %4d Zustand: %d\r\n", (int)xLed, (int)xAnAus); // V0.30        }
    }
  }
#endif

  //--------------------------------------
  void CalcSwitchVal(bool forOnPhase)
  //--------------------------------------
  // Schaltzeit durch "Zufall" ermitteln.
  // Es werden 512 hinzugezählt, um einen negativen Übelauf (Schaltezeit - Zufall) zu umgehen.
  // Nach der Rundung werden diese wieder abgezogen. Ist das Ergebnis < 512 ist es der gerechnete neue Schaltwert.
  {
    const uint16_t targetBase = forOnPhase ? my_start : my_end;

    // V0.23: Pico 2W Absicherung gegen random(..., ...) mit zufall == 0
    if (zufall == 0u)
    {
      SwitchVal = (uint16_t)(512u + targetBase);
    }
    else
    {
      SwitchVal = (uint16_t)random((long)(512u + targetBase - zufall), (long)(512u + targetBase + zufall));
    }

    SwitchVal &= 0x01FFu;
    if (SwitchVal == 0u) SwitchVal = 1u;

    if (neuStart)
    {
      if (my_start < 256u && my_end > 256u)
      {
        SwitchVal = MyAktTime();		// V0.33: sofort schalten (vorher MyAktTime() + 1u: der exakte Vergleich wurde bei Zeitsprüngen übersprungen)
      }
//      neuStart = false;
    }
  }
  
  //---------------
  bool CheckLoop()
  //---------------
  	// CheckLoop prüft, ob die Bedingung zum Ausstieg erfüllt ist.
	// Ja, wenn istLED = 0 ist.
	// Ja, wenn der Zufall >= der Anzahl Objekte (ledCount) ist. Sonst besteht die Gefahr, dass
	//     die MyAktTime() != SwitchVal Bedingung erfüllt ist und Objekte nicht mehr geschaltet werden.
	// Nein, wenn die oberen Bedingungen nicht erfüllt wurden.
  {

      if (istLED == 0u) return true;
		  //if (zufall >= ledCount) return true;		// v0.32 entfernt
		  return false;
    }

    
  //------------------------------------------
  void Proc_Schedule(MobaLedLib_C& mobaLedLib)
  //------------------------------------------
  {
    // Non-blocking Pausentimer Check

    const uint8_t getInput = mobaLedLib.Get_Input(enableCh);
    if (!Inp_Is_On(getInput)) return;

    if (ToDoCnt == 0u)
    {
      ToDoCnt = ledCount;
      CalcSwitchVal(firstStateOn);
    }

    if (ToDoCnt == 0u) return;
    if (!TimeReached(SwitchVal) && (CheckLoop())) return;       // 0.27
    uint8_t xZufall = 0u;
    if (ledCount > 1u)
    {
      xZufall = (uint8_t)(zufall / ledCount);
      const uint16_t xDiff = (my_end > my_start) ? (my_end - my_start) : (my_start - my_end);
      if (xDiff <= (uint16_t)(zufall * 2u)) xZufall = 1u;
      if (xDiff <= ledCount) xZufall = 0u;
    }
 

    if (neuStart )      // 0.31 Beim Neustart mit großem Zufall gab es Probleme, dass die Schaltzeit nicht erreicht wurde.
    {                    // Wenn mehrere Objekte gschaltet. Daher wird jetzt ein sofortiger Schaltauftrag ausgelöst.    
      if (ToDoCnt > 1u)   // 0.31
      {
        sched_printf("Neustart - sofortiger Schaltauftrag\r\n"); // V0.31
        xZufall = 1u; 
      }
    }

//    uint8_t nRandom = random8(ToDoCnt);  // Entfällt mit V0.32

		const uint8_t yINP = firstStateOn ? INP_OFF : INP_ON;  
 		const uint8_t yTurned = firstStateOn ? INP_TURNED_OFF : INP_TURNED_ON; 
		// v0.32 Beginn: Nur LED's zaehlen, die im Zielzustand stehen (yINP/yTurned). Vorher wurden alle LED's gezaehlt
		//        (ToDoCnt = ledCount). Stand eine LED schon im Zielzustand, wurde ToDoCnt nie 0 und die Schaltung hing.
		uint8_t nSchaltbar = 0u;
		for (inch_t i = dstVar1; i <= dstVarN; i++)
		{
			const uint8_t st = mobaLedLib.Get_Input(i);
			if (st == yINP || st == yTurned) nSchaltbar++;
		}
		ToDoCnt = nSchaltbar;				// 0 = nichts mehr zu schalten, Proc_ScheduleDuo beendet die Phase
		if (nSchaltbar == 0u) { EndPhase(); return; }	// V0.35: Phase auch ohne Schaltvorgang beenden
		uint8_t nRandom = random8(nSchaltbar);                  // V0.32 Ende
    const uint8_t targetState = firstStateOn ? 1u : 0u;
   
    for (inch_t DstVar = dstVar1; DstVar <= dstVarN; DstVar++)
    {
      const uint8_t state = mobaLedLib.Get_Input(DstVar);
      if (state == yINP || state == yTurned)                // V0.32
      {
        if (nRandom-- == 0u)
        {
#ifdef _PeterDebug
          SchaltzeitInfo(DstVar, firstStateOn ? myLedOn : myLedOff, xZufall);
#endif

          mobaLedLib.Set_Input(DstVar, targetState);
          istLED++ ;    // 0.27
          ToDoCnt--; //
          if (ToDoCnt > 0u)
          {
            SwitchVal = (uint16_t)((SwitchVal + xZufall) & 0x01FFu);
            if (SwitchVal == 0u) SwitchVal = 1u;
          }
          break;
        }
      }
    }
    if (ToDoCnt == 0u) EndPhase();	// V0.35
  }

  //--------------------------------------
  void EndPhase()	// V0.35: Schaltphase beenden, als nächstes folgt die Gegenphase
  //--------------------------------------
  {
    istLED = 0u;
    neuStart = false;
    firstStateOn = !firstStateOn;
#ifdef _PeterDebug
    sched_printf("P-S- Schaltphase abegeschlossen. (LEDCount: %d)\r\n", (int)ledCount); // V0.30
#endif
  }

public:
  //----------------------------------
  void setup(MobaLedLib_C&) // Setup der Funktion
  //----------------------------------
  {
    Gestartet() = false;	// V0.35
#ifdef _PeterDebug
    flagMitternacht() = 0;
    sched_printf("P_S- P_Schedule Version " MyProg_MSG "\r\n"); // V0.30
	//sched_printf("D&T: %d", (int)DayAndNightTimer_Period);
    if (neuZufall != orgZufall)
    {
      sched_printf("P-S- Zufall-Wert für LED: %d", (int)dstVar1); // V0.30
      sched_printf(" verkürzt von %d auf %d Ticks\r\n", (int)orgZufall, (int)neuZufall); // V0.30
    }
#endif
  }

  //----------------------------------
  void loop(MobaLedLib_C& mobaLedLib) // Zyklischer Aufruf der Funktion  // V0.33: wieder loop (immer loop, nie loop2)
  //----------------------------------
  {
    if (mobaLedLib.Trigger20fps > 0)
    {
      Proc_ScheduleMyTime(mobaLedLib);
      Proc_Schedule(mobaLedLib);
    }
#ifdef _PeterDebug
    if (MyAktTime() == 1u)
    {
      if (flagMitternacht() == 0u)
      {
        sched_printf("Mitternacht!\r\n"); // V0.30
        flagMitternacht() = 1u;
      }
    }
    if (MyAktTime() > 1u)
    {
      flagMitternacht() = 0u;
    }
#endif
  }
};

#endif
