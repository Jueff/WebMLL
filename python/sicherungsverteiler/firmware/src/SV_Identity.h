// SV_Identity.h - Sicherungsverteiler PRO: Erkennung in der Geraeteauswahl von webMobaLedLib (Studio-Protokoll wie ZZA_Identity.h und MLLAdminCommunication.h)
// Version 1.02 (2026-12-25, Jürgen Winkler): LED-Ausgabe über svLedsShow (SV_Boot.h) statt FastLED.show, spart Speicher. Zeilen mit '// v1.02'
// Version 1.01 (2026-12-21, Juergen Winkler): '#?' antwortet wie ~MLLINFO (Abfrage der Geraeteauswahl fuer Nanos). Zeilen mit '// v1.01'. Entfallen: nichts
//
// Serielles Protokoll (alle Zeilen beginnen mit '~', Abschluss mit Zeilenende):
//   ~MLLINFO       -> ~MLLINFO type=SICHERUNGSVERTEILER platform=SVP ver=<Version>
//   ~MLLIDENTITY   -> ~MLLIDENTITY type=SICHERUNGSVERTEILER platform=SVP ver=<Version>
//   ~MLLIDENT 1    Blinken starten bzw. verlaengern (der PC schickt die Zeile jede Sekunde)   (keine Antwort)
//   ~MLLIDENT 0    Blinken beenden                                                            (keine Antwort)
//   ~MLLIDENTITY 1 / ~MLLIDENTITY 0  wie ~MLLIDENT 1 / 0
//   #?             -> ~MLLINFO type=SICHERUNGSVERTEILER platform=SVP ver=<Version>   (wie ~MLLINFO; Abfrage der Geraeteauswahl fuer Nanos)  // v1.01
//   anderes        -> ~MLLERR COMMAND
// Kommt SV_IDENT_TIMEOUT ms lang keine Zeile mehr (Dialog geschlossen, Kabel abgezogen), endet das Blinken von selbst.
//
// Blinkmuster wie die Mainboard LEDs der LichtMaschine Pro/Pico (LEDs_AutoProg: MLLIdentify.h): 1 Hz, 500 ms je Halbperiode, Timeout 3000 ms. Die LEDs tragen der Reihe nach die Farben
// der drei Mainboard LEDs (gelb, weiss, blau); die mittlere (weisse) LED blinkt gegenphasig. Bei 16 LEDs blinkt die zweite Reihe wie die erste.
// Waehrend des Blinkens zeigt das Display nichts Neues an. Danach sind die LEDs aus, der Normalbetrieb setzt die Ampelfarben beim naechsten Durchlauf.
#ifndef __SV_IDENTITY_H__
#define __SV_IDENTITY_H__

#include <Arduino.h>
#include <FastLED.h>
#include <string.h>
#include "SV_Boot.h"

#define SV_FW_VERSION "1.00"
#define SV_IDENT_TIMEOUT 3000    // ms ohne '~MLLIDENT 1' bis das Blinken endet (wie MLL_IDENT_TIMEOUT)
#define SV_IDENT_PERIOD  500     // ms je Halbperiode (1 Hz, wie MLL_IDENT_PERIOD)

static bool     svIdentActive = false;
static uint32_t svIdentUntil = 0;
static char     svLine[24];
static uint8_t  svLen = 0;
static bool     svInLine = false, svOver = false;
static char     svPrefix = '~';                                          // v1.01: '~' (Studio-Protokoll) oder '#' (Abfrage '#?')

static void svInfo(const __FlashStringHelper *prefix)
{
  Serial.print(prefix);
  Serial.println(F(" type=SICHERUNGSVERTEILER platform=SVP ver=" SV_FW_VERSION));
}

static void svCommand(const char *line)    // line ohne '~' und ohne Zeilenende
{
  if      (svPrefix == '#')                                                { if (!strcmp(line, "?")) svInfo(F("~MLLINFO")); }  // v1.01: '#?' wie ~MLLINFO, andere '#'-Zeilen werden ueberlesen
  else if (!strcmp(line, "MLLINFO"))                                       svInfo(F("~MLLINFO"));
  else if (!strcmp(line, "MLLIDENTITY"))                                   svInfo(F("~MLLIDENTITY"));
  else if (!strcmp(line, "MLLIDENT 1") || !strcmp(line, "MLLIDENTITY 1")) { svIdentActive = true; svIdentUntil = millis() + SV_IDENT_TIMEOUT; }
  else if (!strcmp(line, "MLLIDENT 0") || !strcmp(line, "MLLIDENTITY 0"))   svIdentActive = false;
  else                                                                     Serial.println(F("~MLLERR COMMAND"));
}

static void svPoll()                       // oft aufrufen (mindestens alle paar 100 ms): liest die '~'-Zeilen, alles andere wird ueberlesen
{
  while (Serial.available())
    {
    char c = Serial.read();
    if (!svInLine) { if (c == '~' || c == '#') { svInLine = true; svLen = 0; svOver = false; svPrefix = c; } continue; }  // v1.01: auch '#' beginnt eine Zeile
    if (c == '\r' || c == '\n')
       {
       svInLine = false;
       if (svOver) { if (svPrefix == '~') Serial.println(F("~MLLERR line")); }  // v1.01: bei '#' keine Fehlerzeile
       else { svLine[svLen] = 0; svCommand(svLine); }
       continue;
       }
    if (svLen < sizeof(svLine) - 1) svLine[svLen++] = c; else svOver = true;
    }
  if (svIdentActive && (int32_t)(millis() - svIdentUntil) >= 0) svIdentActive = false;
}

static void svIdentFrame(CRGB *leds, uint8_t numLeds)   // ein Bild des Blinkmusters (nur die Kanaele F1 bis F8 und ihre Kopie in der zweiten Reihe)
{
  bool phase = (millis() / SV_IDENT_PERIOD) & 1;
  for (uint8_t ch = 0; ch < 8; ch++)
    {
    uint8_t  n  = ch % 3;                                  // 0 = gelb, 1 = weiss (gegenphasig), 2 = blau: wie LED1 bis LED3 der Mainboard-Anzeige
    bool     on = phase ^ (n == 1);
    CRGB     c  = !on ? CRGB::Black : n == 0 ? CRGB(255, 160, 0) : n == 1 ? CRGB(90, 90, 90) : CRGB(0, 0, 180);
    if (ch < numLeds) leds[ch] = c;
    }
}

static void svIdentRun(CRGB *leds, uint8_t numLeds)     // blockiert, solange die Identifikation laeuft; danach sind die LEDs aus (der Normalbetrieb setzt sie neu)
{
  svBootStop();                                         // ein noch laufender Regenbogen (SV_Boot.h) endet
  while (svIdentActive)
    {
    svPoll();
    svIdentFrame(leds, numLeds);
    svLedsShow();                                       // v1.02
    delay(15);
    }
  fill_solid(leds, numLeds, CRGB::Black);
  svLedsShow();                                         // v1.02
}

#endif // __SV_IDENTITY_H__
