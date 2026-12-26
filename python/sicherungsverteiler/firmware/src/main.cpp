/*
  Sicherungsverteiler PRO - Firmware fuer den ATMEGA (Arduino Nano) im Reiter "Sicherungsverteiler PRO" von webMobaLedLib.
  Quelle: Beispiel ACS712-Display V2.0 (MobaLedLib_Docu, Michael Todtenbier, Dominik; Wiki sicherungsverteiler_pro_221de).
  Aenderungen fuer webMobaLedLib:
  - Namen, Farben, Grenzen, Displaytyp und Idle-Animation kommen aus den erzeugten Dateien Name.h, Colors.h und Settings.h.
  - Ohne Namen des Netzteils (SV_IDLE_ANIMATION): unten links MobaLedLib, darunter laeuft die Farbleiste (TftMllBar aus dem Beispiel).
  - Kurzschluss (Fuse) zaehlt nicht in die Summe; Anzeige FUSE (V2.0 des Beispiels).
  - Acht LEDs, eine je Kanal (die Displayplatine mit 16 LEDs aus V1.2 entfaellt).
  - Startanimation (SV_Boot.h) laeuft nicht blockierend neben der Initialisierung.
  - ~MLLINFO und ~MLLIDENT (SV_Identity.h) fuer die Geraeteauswahl; serielle Schnittstelle 115200 Baud.
  - Wirkungslose Zeilen "read_zeroCurrentValue[0];" entfallen.
  - Farbe unter Grenze 1: gruen (5 V) bei Nullwert ueber 505 wie in der seriellen Meldung und V1.2; V2.0 hatte den Vergleich umgekehrt (blau und gruen vertauscht).
  - Waehlbar (Settings.h): SV_ROTATE_KEYS dreht das Display mit den Tasten hoch/runter um 180 Grad (im EEPROM gemerkt), SV_SCREENSAVER loescht es nach einer Minute;
    Taste, Kurzschluss oder roter Bereich schalten es wieder ein (nach einer Anpassung von Theo).
  - Aufbau mit 2 Pixel Rand ringsum (im Gehaeuse sonst schlecht lesbar): Zeilenabstand 25 statt 27 Pixel.
  - Nach dem Identifizieren (~MLLIDENT) setzt der Normalbetrieb alle LEDs wieder, auch bei unverändertem Strom (// v6.78, 2026-12-25, Jürgen Winkler).
*/
#include <Arduino.h>
#include <FastLED.h>
#include <SPI.h>
#include <EEPROM.h>
#include <Adafruit_GFX.h>     // Core graphics library
#include <Adafruit_ST7735.h>  // Hardware-specific library for ST7735
#include "Settings.h"         // SV_DISPLAY_TYPE, current_a, current_b, currentfuse (erzeugt)
#include "SV_Identity.h"      // ~MLLINFO, ~MLLIDENT (Geraeteauswahl in webMobaLedLib); enthaelt SV_Boot.h
#if SV_IDLE_ANIMATION
#include "TftMllBar.h"        // Farbleiste der Idle-Animation (Beispiel V2.0)
#endif

// more fonts in libraries\Adafruit_GFX_Library\Fonts
// or convert your own font here: https://rop.nl/truetype2gfx/
#include "Helvetica_Bold6pt7b.h"
#include "Inconsolata_SemiCondensed_Bold16pt7b_trimmed.h"   // nur die Zeichen 0x20 bis 0x5F (Ziffern, Punkt, Minus, FUSE); kleiner als die volle Schrift

/// Subclass of ST7735 for TFT Drivers having a two pixel offset
class Adafruit_ST7735_2 : public Adafruit_ST7735 {
public:
  Adafruit_ST7735_2(int8_t cs, int8_t dc, int8_t rst) ;
};

Adafruit_ST7735_2::Adafruit_ST7735_2(int8_t cs, int8_t dc, int8_t rst)
    : Adafruit_ST7735(cs, dc, rst)
    {
      setColRowStart(2,1);
    }

#define TASTER_1_PIN 2
#define TASTER_2_PIN 3
#define TASTER_3_PIN 4
#define DATA_PIN 6 // Pin fuer WS2812 LEDs
const byte NUM_CHANNELS = 8; // Anzahl der Kanaele
const byte NUM_LEDS = NUM_CHANNELS; // eine WS2812-LED je Kanal
CRGB leds[NUM_LEDS];
#if SV_IDLE_ANIMATION
TftMll* pMllLogo;
#endif

#if SV_DISPLAY_TYPE==1
  Adafruit_ST7735 display(/*cs=*/ 10, /*cd=*/ 9,  /*reset=*/ 8);
#elif SV_DISPLAY_TYPE==2
  Adafruit_ST7735_2 display(/*cs=*/ 10, /*cd=*/ 9,  /*reset=*/ 8);
#else
  #error "SV_DISPLAY_TYPE is unsupported"
#endif

const int ACS712_Pin0 = A0;
const int ACS712_Pin1 = A1;
const int ACS712_Pin2 = A2;
const int ACS712_Pin3 = A3;
const int ACS712_Pin4 = A4;
const int ACS712_Pin5 = A5;
const int ACS712_Pin6 = A6;
const int ACS712_Pin7 = A7;

// Hier stehen die Standard-Werte der acht ACS712-Sensoren.
// Zum Kalibrieren werden die Tasten "Hoch" & "Runter" bei eingeschalteter Versorgungsspannung fuer ca. eine Sekunde lang gleichzeitig gedrueckt.
// Dabei misst der Arduino die Abweichung ggue. Null und schreibt die gemessenen Werte dauerhaft ins EEPROM.
float zeroCurrentValue[] =
             {
              512,   // Fuse1
              512,   // Fuse2
              512,   // Fuse3
              512,   // Fuse4
              512,   // Fuse5
              512,   // Fuse6
              512,   // Fuse7
              512,   // Fuse8
             };

#include "Name.h"    // In dieser Datei wird der im Display angezeigte Name definiert (erzeugt).
#include "Colors.h"  // In dieser Datei werden die verwendeten Farben fuer die LEDs und die Schrift definiert (erzeugt).

char checkname[]="ACS712-Display";
float lastCurrent[NUM_CHANNELS+1];   // letzte Werte, damit nur Geaenderte neu gezeichnet werden; +1 fuer die Summe
unsigned long nextLogoUpdate = 0;

#if SV_SCREENSAVER
const unsigned long SCREEN_TIMEOUT = 60000;   // Display nach einer Minute ohne Taste und ohne Fehler dunkel
bool screenOn = true;
unsigned long lastActivity = 0;
#else
const bool screenOn = true;
#endif

#if SV_ROTATE_KEYS
// hinter Name und Nullwerten; dieselbe Ablage (int, 90 oder 270) wie in der verbreiteten Anpassung von V1.2, eine dort gespeicherte Drehung gilt weiter
const int ROTATION_ADDRESS = sizeof(checkname) - 1 + sizeof(zeroCurrentValue);
bool flipped = false;
#endif

uint8_t displayRotation()
{
#if SV_ROTATE_KEYS
  return flipped ? 1 : 3;
#else
  return 3;
#endif
}

void drawLayout()   // alle festen Teile des Displays; die Messwerte werden danach neu gezeichnet
{
  display.fillScreen(ST77XX_BLACK);
  for (int i=0;i<4;i++)
  {
    display.drawFastHLine(2, 25+25*i, 156, ST77XX_WHITE);
  }
  display.drawFastVLine(80, 2, 99, ST77XX_WHITE);

  display.setFont(&Helvetica_Bold6pt7b);
  display.setTextColor(ST77XX_WHITE);
#if SV_IDLE_ANIMATION
  display.setCursor(4, 110);
  display.print(strlen(supply1) ? supply1 : "MobaLedLib");   // Idle-Animation (Zeile 2 leer): Zeile 1 unten links, sonst MobaLedLib
#else
  display.setCursor(2, 110);
  display.print(supply1);
  display.setCursor(2, 122);
  display.print(supply2);
#endif
  display.setCursor(148, 122);
  display.print("A");

  for(int channel = 0; channel < NUM_CHANNELS; channel++)
  {
    int spalte = channel / 4; // 0..1
    int zeile  = channel % 4; // 0..3  "%" = Rest der Division: Beispiel channel = 5 => 1
    display.setCursor(spalte*81+67, zeile*25+22);
    display.print("A");
    display.setCursor(spalte*81+2, zeile*25+10);
    display.print(channel+1);
    lastCurrent[channel]=-999;
  }
  lastCurrent[NUM_CHANNELS]=-999;   // reset the total current
}

#if SV_SCREENSAVER
void wakeScreen()
{
  lastActivity = millis();
  if (!screenOn) { screenOn = true; drawLayout(); }
}
#endif

#if SV_ROTATE_KEYS || SV_SCREENSAVER
uint8_t keysSeen = 0;   // seit dem letzten Loslassen gedrueckte Tasten (Bit 0 = hoch, 1 = Mitte, 2 = runter)

void pollKeys()         // ausgewertet wird beim Loslassen: hoch und runter zusammen (Kalibrieren) dreht nichts
{
  uint8_t now = (digitalRead(TASTER_1_PIN)==LOW ? 1 : 0) | (digitalRead(TASTER_2_PIN)==LOW ? 2 : 0) | (digitalRead(TASTER_3_PIN)==LOW ? 4 : 0);
  if (now)
  {
    keysSeen |= now;
#if SV_SCREENSAVER
    wakeScreen();
#endif
    return;
  }
#if SV_ROTATE_KEYS
  if ((keysSeen == 1 && !flipped) || (keysSeen == 4 && flipped))
  {
    flipped = !flipped;
    EEPROM.put(ROTATION_ADDRESS, flipped ? 270 : 90);
    display.setRotation(displayRotation());
    drawLayout();
  }
#endif
  keysSeen = 0;
}
#endif


void set_EEPROM_OK()
//Schreibt ins EEPROM den Namen in der Variable checkname
//Dieser Name wird verwendet von der Funktion is_EEPROM_OK
{
  unsigned int i;
  for(i=0; i<sizeof(checkname)-1; i++)
    {
      Serial.println((int)checkname[i]);
      EEPROM.update(i, checkname[i]);
    }
}

bool is_EEPROM_OK()  // Prueft, ob der richtige Name am Anfang des EEPROMs steht.
{
  unsigned int i;
  for(i=0; i<sizeof(checkname)-1; i++)
    {
      if(EEPROM.read(i)!= checkname[i])
        {
          return false;
        }
    }
  return true;
}

void calc_zeroCurrentValue()
{
  for(int channel = 0; channel < NUM_CHANNELS; channel++)
      {
      int Oversampling=1000;
      long rawValue = 0;
      for(int i=0; i<Oversampling; i++)
        { // 10-12ms bei 100 Messungen
        rawValue += analogRead(ACS712_Pin0 + channel);
        }
      zeroCurrentValue[channel] = (float)rawValue/Oversampling;
      lastCurrent[channel] = -999;    // reset the last value
      Serial.print("zeroCurrentValue[");
      Serial.print(channel);
      Serial.print("]=");
      Serial.println(zeroCurrentValue[channel]);
      }
}

void write_zeroCurrentValue()                     // Schreibt zeroCurrentValue ins EEPROM
{
  unsigned int i;
  int adress=sizeof(checkname)-1;
  // zeroCurrentValue hat 8 Elemente und jedes Element ist ein Float, ein Float ist 4 Byte
  for(i=0; i<sizeof(zeroCurrentValue)/sizeof(zeroCurrentValue[0]); i++)
    {
      EEPROM.put(adress, zeroCurrentValue[i]);
      adress=adress+sizeof(zeroCurrentValue[0]);  // Adresse an die naechste Speicherstelle setzen.
    }
}

void read_zeroCurrentValue()
//liest zeroCurrentValue aus dem EEPROM
{
  unsigned int i;
  int adress=sizeof(checkname)-1;
  for(i=0; i<sizeof(zeroCurrentValue)/sizeof(zeroCurrentValue[0]); i++)
    {
      EEPROM.get(adress, zeroCurrentValue[i]);
      adress=adress+sizeof(zeroCurrentValue[0]);  // Adresse an die naechste Speicherstelle setzen.
      Serial.println(zeroCurrentValue[i]);
    }
}

void setup() {
  Serial.begin(115200);
  pinMode(TASTER_1_PIN,INPUT_PULLUP);
  pinMode(TASTER_2_PIN,INPUT_PULLUP);
  pinMode(TASTER_3_PIN,INPUT_PULLUP);
  // FastLED zuerst, dann die Startanimation vollstaendig (rund 1 s, SV_Boot.h), erst danach Display und Messung starten
  FastLED.addLeds<WS2811, DATA_PIN, GRB>(leds, NUM_LEDS);
  svBootWait(leds, NUM_LEDS);

//set_EEPROM_OK();
//calc_zeroCurrentValue();
//write_zeroCurrentValue();
  if (is_EEPROM_OK())
    read_zeroCurrentValue();
  else Serial.println("Nullwerte nicht kalibriert");
  {
      if (zeroCurrentValue[0]>505)
        {
        Serial.println("5V Netzteil angeschlossen");
        }
       else
        {
        Serial.println("12V  Netzteil angeschlossen");
        }
   }

  // Display initialisieren (dauert einige 10 ms, die Animation laeuft dabei weiter)
  display.initR(INITR_BLACKTAB);      // Init ST7735S chip, black tab
#if SV_ROTATE_KEYS
  int stored;
  EEPROM.get(ROTATION_ADDRESS, stored);
  flipped = (stored == 270);
#endif
  display.setRotation(displayRotation());
#if SV_IDLE_ANIMATION
  pMllLogo = new TftMllBar(&display, 4, 120, 64, 2, 6);
#endif
  drawLayout();
#if SV_SCREENSAVER
  lastActivity = millis();
#endif
}

uint16_t Cnt = 0;
float Sum;
float Avg;

void drawValue(uint16_t xPos, uint16_t yPos, uint8_t width, uint16_t fontColor, uint16_t backgroundColor, const char* txt)
{
  GFXcanvas1 canvas(width, 19);                // genau die Ziffernhoehe, damit die Trennlinien stehen bleiben; yPos ist die Grundlinie
  canvas.setTextColor(ST77XX_WHITE);
  canvas.setFont(&Inconsolata_SemiCondensed_Bold16pt7b);
  canvas.setCursor(0, 18);
  canvas.print(txt);
  display.drawBitmap(xPos, yPos-18, canvas.getBuffer(), canvas.width(), canvas.height(), fontColor, backgroundColor);
}

void loop()
{
  svPoll();                                         // ~MLLINFO und ~MLLIDENT
  if (svIdentActive)                                // Blinkmuster, solange der PC die Identifikation anfordert
  {
    svIdentRun(leds, NUM_LEDS);
    for (int channel = 0; channel < NUM_CHANNELS; channel++) lastCurrent[channel] = -999;   // v6.78: die LEDs sind jetzt aus, alle Kanäle neu setzen
    return;
  }
  if (svBootRunning) svBootStep(leds, NUM_LEDS);    // Startanimation, falls sie noch laeuft

  if(digitalRead(TASTER_1_PIN)==0 && digitalRead(TASTER_3_PIN)==0)
  {
    calc_zeroCurrentValue();
    write_zeroCurrentValue();
    set_EEPROM_OK();
#if SV_ROTATE_KEYS || SV_SCREENSAVER
    keysSeen = 5;
#endif
  }
  float totalCurrent = 0;

  for(int channel = 0; channel < NUM_CHANNELS; channel++) {
      svPoll();                                     // die Antwort auf ~MLLINFO darf nicht ein ganzes Messen dauern
#if SV_ROTATE_KEYS || SV_SCREENSAVER
      pollKeys();                                   // je Kanal, damit auch ein kurzer Tastendruck ankommt
#endif
      #define Oversampling 400
      long rawValue = 0;
      for(int i=0; i<Oversampling; i++) { // 10-12ms bei 100 Messungen
        rawValue += analogRead(ACS712_Pin0 + channel);
      }
      float rawVoltage = (float)rawValue/Oversampling;
      float current = (rawVoltage - zeroCurrentValue[channel])*5.0/1.024/0.185/1000; // fuer Module mit 185 mV/A
      bool fuse = current < currentfuse;
      if (fuse)
      {
        current=9999;
      }
      else
      {
        if (current < 0) current = 0;
        totalCurrent = totalCurrent + current;
      }
#if SV_SCREENSAVER
      if (fuse || current >= current_b) wakeScreen();   // Kurzschluss oder roter Bereich: Display an, solange der Fehler besteht
#endif

      if (((int)(current*100)) != ((int)(lastCurrent[channel]*100)))  // did value change?
      {
          uint16_t color;
          lastCurrent[channel] = current;
          // value changed, redraw text
          if       (fuse)                                               {leds[channel] = color4; color = typo4; }// Kurzschluss rot
          else if  ((current < current_a) && (zeroCurrentValue[0]>505)) {leds[channel] = color1; color = typo1; }//       800mA@5V  gruen
          else if  (current < current_a)                                {leds[channel] = color0; color = typo0; }//       800mA@12V blau
          else if  (current < current_b)                                {leds[channel] = color2; color = typo2; }//      1200mA gelb
          else                                                          {leds[channel] = color3; color = typo3; }//    >=1200mA rot

          int spalte = channel / 4; // 0..1
          int zeile  = channel % 4; // 0..3
          int xPos = spalte*81+10;
          int yPos = zeile*25+22;
          char txt[10];
          dtostrf(current, 4, 2, txt);
          if (screenOn) drawValue(xPos, yPos, 56, color, ST77XX_BLACK, fuse ? "FUSE" : txt);
      }
  }

#if SV_SCREENSAVER
  if (screenOn && millis() - lastActivity >= SCREEN_TIMEOUT)
  {
    screenOn = false;
    display.fillScreen(ST77XX_BLACK);
  }
#endif

  if (screenOn && totalCurrent != lastCurrent[NUM_CHANNELS]) {
    lastCurrent[NUM_CHANNELS] = totalCurrent;
    char txt[10];
    dtostrf(totalCurrent, 5, 2, txt);
    drawValue(78, 122, 70, ST77XX_WHITE, ST77XX_BLACK, txt);
  }

  if (!svBootRunning) FastLED.show();           // solange die Startanimation laeuft, gehoeren die LEDs ihr

#if SV_IDLE_ANIMATION
  if (screenOn && millis()>=nextLogoUpdate)
  {
    pMllLogo->draw();
    nextLogoUpdate = millis()+50;
  }
#endif
}
