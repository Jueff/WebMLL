// SV_Boot.h - Sicherungsverteiler PRO: Startanimation (Version 2.02, 2026-12-25, Jürgen Winkler)
//
// 2.02 (// v2.02): Speicher sparen: die LEDs werden direkt über den FastLED-Treiber des Pins ausgegeben (svLedsBegin, svLedsShow) statt über FastLED.addLeds und
// FastLED.show. Entfallen: die Aufrufe von FastLED.show.
// Regenbogen: beim Einschalten laufen die Farben einmal ueber die acht Kanaele (versetzte Farben, ein Regenbogen), die Helligkeit blendet ein und
// wieder aus. Die Animation dauert SV_BOOT_MS (1 s). Das Beispiel ACS712-Display V2.0 hat keine Startanimation; sie ist eine Eigenentwicklung fuer webMobaLedLib.
// Entfallen in 2.01 (// v2.01): die acht festen Farben des Beispiels (svBootColor) und das Nacheinander-Aufleuchten der Kanaele (SV_BOOT_STEP_MS).
// svBootWait() laeuft die Animation vollstaendig ab, bevor setup() das Display startet (wie das Beispiel mit delay(1000)). v2.01: Die verteilten Aufrufe
// in setup() haetten die Animation verpasst, weil das Display-Start rund eine Sekunde blockiert.
#ifndef __SV_BOOT_H__
#define __SV_BOOT_H__

#include <Arduino.h>
#include <FastLED.h>

#define SV_BOOT_MS          1000     // hoechste Dauer der Animation (2 s sind erlaubt)
#define SV_BOOT_FADE_IN_MS  200      // v2.01: Einblenden der Helligkeit
#define SV_BOOT_FADE_OUT_MS 300      // v2.01: Ausblenden der Helligkeit
#define SV_BOOT_CH          8        // Anzahl der Kanaele

#define DATA_PIN            6        // Pin für die WS2812 LEDs (bisher in main.cpp)  // v2.02

static WS2811<DATA_PIN, GRB> svLedStrip;                      // v2.02

static void svLedsBegin(CRGB *leds, uint8_t numLeds)          // v2.02
{
  static_cast<CLEDController&>(svLedStrip).init();
  svLedStrip.setLeds(leds, numLeds);
  svLedStrip.setDither(DISABLE_DITHER);                       // wie FastLED.show bei weniger als 100 Bildern je Sekunde
}

static void svLedsShow() { svLedStrip.showLeds(255); }        // volle Helligkeit, wie FastLED.show ohne setBrightness  // v2.02

static bool     svBootRunning = false;
static uint32_t svBootStart = 0, svBootLast = 0;

static void svBootBegin() { svBootStart = millis(); svBootLast = 0; svBootRunning = true; }
static void svBootStop()  { svBootRunning = false; }          // zum Beispiel, wenn die Identifikation anfangen soll

// Bild zu einem Zeitpunkt t (ms seit dem Start, t < SV_BOOT_MS): die Farbe laeuft einmal durch den Kreis, Kanal n ist um n Farbschritte versetzt
static void svBootFrame(CRGB *leds, uint8_t numLeds, uint32_t t)   // v2.01
{
  uint8_t hue  = (uint8_t)((t * 256UL) / SV_BOOT_MS);                                       // eine Farbrunde je Animation  // v2.01
  uint8_t fade = (uint8_t)min(min(t * 255UL / SV_BOOT_FADE_IN_MS, (SV_BOOT_MS - t) * 255UL / SV_BOOT_FADE_OUT_MS), 255UL);  // v2.01
  for (uint8_t ch = 0; ch < SV_BOOT_CH; ch++)
    {
    if (ch < numLeds) leds[ch] = CHSV(hue + ch * (256 / SV_BOOT_CH), 255, fade);           // v2.01: Regenbogen ueber die Kanaele
    }
}

static bool svBootStep(CRGB *leds, uint8_t numLeds)           // true, solange die Animation laeuft; das Bild steht dann in leds und ist angezeigt
{
  if (!svBootRunning) return false;
  uint32_t t = millis() - svBootStart;
  if (t >= SV_BOOT_MS)
    {
    svBootRunning = false;
    fill_solid(leds, numLeds, CRGB::Black);                   // der Normalbetrieb setzt die Ampelfarben beim naechsten Durchlauf
    svLedsShow();                                             // v2.02
    return false;
    }
  if (millis() - svBootLast < 10) return true;                // hoechstens alle 10 ms ein Bild
  svBootLast = millis();
  svBootFrame(leds, numLeds, t);
  svLedsShow();                                               // v2.02
  return true;
}

static void svBootWait(CRGB *leds, uint8_t numLeds)   // v2.01: blockiert, bis die Animation abgelaufen ist (hoechstens SV_BOOT_MS)
{
  svBootBegin();
  while (svBootStep(leds, numLeds)) { }
}

#endif // __SV_BOOT_H__
