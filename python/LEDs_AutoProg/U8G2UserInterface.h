/*
 MobaLedLib: LED library for model railways
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

 Copyright (C) 2018 - 2020  Hardi Stengelin: MobaLedLib@gmx.de
 
 this file: Copyright (C) 2020 Jürgen Winkler: MobaLedLib@a1.net

 This library is free software; you can redistribute it and/or
 modify it under the terms of the GNU Lesser General Public
 License as published by the Free Software Foundation; either
 version 2.1 of the License, or (at your option) any later version.

 This library is distributed in the hope that it will be useful,
 but WITHOUT ANY WARRANTY; without even the implied warranty of
 MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
 Lesser General Public License for more details.

 You should have received a copy of the GNU Lesser General Public
 License along with this library; if not, write to the Free Software
 Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301 USA
 -------------------------------------------------------------------------------------------------------------
 
 
 this module implements the MLL Zentrale UserInterface on a SSD1306 display
 it uses U8g2lib.h
 
 see https://github.com/olikraus/u8g2/wiki/u8g2reference
 fonts: https://github.com/olikraus/u8g2/wiki/fntlistall
 
Revision History :
~~~~~~~~~~~~~~~~~
10.11.20:  Version 1.0 (Jürgen)
18.01.25:  Version 1.1 (Jürgen)
30.03.25:  Version 1.2 (Peter)
19.12.26:  Version 1.3 (Harold, Issue 238): Fortschritt eines OTA-Updates (Balken und Prozent, am Ende 'Fertig, Neustart...' oder Fehler).
           Waehrend des Updates ruht die normale Anzeige (otaActive); gezeichnet wird nur bei geaendertem Prozentwert, hoechstens alle 250 ms,
           und nur der Bereich von Balken und Prozentwert (updateDisplayArea). Kein delay(). Nach einem Fehler steht die Meldung 4 s, dann die normale Anzeige. Zeilen mit 'v1.3'
	 
*/
#ifdef ESP32

#include <U8g2lib.h>
#ifdef U8X8_HAVE_HW_I2C
#include <Wire.h>
#endif

#include "UserInterface.h"

class U8G2UserInterface : public UserInterface
{
	bool connected = false;
	bool update = false;
	String ipAddress;
	uint32_t lastUIUpdate = 0;
	int delayCount = -1;    // display of faults is turned off
	int reviveCount = 0;    
	int lastDelayCount = -1;
	int lastReviveCount = 0;    
	int lastDarkness = -1;    // Peter
  U8G2* dsp;
	bool otaActive = false;          // v1.3: OTA-Update laeuft oder Meldung steht noch: normale Anzeige ruht
	int otaLastPercent = -2;         // v1.3: zuletzt gezeichneter Prozentwert
	uint32_t otaLastDraw = 0;        // v1.3: Zeit der letzten Zeichnung (millis)
	uint32_t otaHoldUntil = 0;       // v1.3: bis dahin bleibt die Schlussmeldung stehen (0 = keine)

	void otaRedrawNormal()           // v1.3: normale Anzeige beim naechsten loop() vollstaendig neu zeichnen
	{
		otaActive = false;
		otaHoldUntil = 0;
		otaLastPercent = -2;
		update = true;
		lastUIUpdate = 0;
		lastDarkness = -1;
		lastDelayCount = -2;
	}

	void otaCenter(uint8_t y, const char *text)  // v1.3
	{
		const int x = (int(dsp->getDisplayWidth()) - int(dsp->getStrWidth(text))) / 2;
		dsp->drawStr(x > 0 ? x : 0, y, text);
	}
  
public:		
	U8G2UserInterface(U8G2* display)
  {
    dsp = display;
  }
	
	void setup() 
	{
		dsp->begin();

		dsp->clearBuffer();
		dsp->setFont(u8g2_font_logisoso18_tf);	// choose a suitable font
		dsp->setFontPosTop();
		dsp->drawStr(4, 16, "MobaLedLib");	// write something to the internal memory
		dsp->drawStr(34, 40, "ESP32");	// write something to the internal memory
		dsp->sendBuffer();					// transfer internal memory to the display
	}

	void setConnected(bool connected) 
	{
	  this->connected = connected;
		update = true;
	}

	void setIPAddress(String ipAddress)
	{
	  this->ipAddress = ipAddress;
		update = true;
	}

  void setCounters(int delayCount, int reviveCount)
  {
    this->delayCount = delayCount;
    this->reviveCount = reviveCount;
    update = true;
  }

	// v1.3: OTA-Fortschritt. percent 0..100: Balken und Prozentwert; percent < 0: nur der Text (Fehler)
	void otaProgress(int percent, const char *text)
	{
		const uint32_t now = millis();
		const bool start = !otaActive || otaHoldUntil != 0;
		const bool hasText = text && *text;                                         // Schlussmeldung immer zeichnen
		if (!start && !hasText)
		{
			if (percent == otaLastPercent) return;                                  // nur bei Aenderung zeichnen
			if (percent >= 0 && percent < 100 && now - otaLastDraw < 250) return;   // Display-Bus nicht dauernd belegen
		}
		if (percent > 100) percent = 100;
		otaActive = true;
		otaHoldUntil = 0;
		otaLastPercent = percent;
		otaLastDraw = now;
		const int w = dsp->getDisplayWidth();
		dsp->setFontPosTop();
		if (start)                                                                  // Rahmen und Ueberschrift nur einmal
		{
			dsp->clearBuffer();
			dsp->setFont(u8g2_font_7x13_tf);
			otaCenter(2, "OTA-Update");
			dsp->sendBuffer();
		}
		// Zeilen 3 bis 7 (y 24..63): Balken, Prozentwert bzw. Text
		dsp->setDrawColor(0);
		dsp->drawBox(0, 24, w, 40);
		dsp->setDrawColor(1);
		dsp->setFont(u8g2_font_7x13_tf);
		if (percent >= 0)
		{
			dsp->drawFrame(4, 26, w - 8, 12);
			const int fill = (int32_t(w - 12) * percent) / 100;
			if (fill > 0) dsp->drawBox(6, 28, fill, 8);
			char line[24];
			if (hasText)
				snprintf(line, sizeof(line), "%s", text);
			else
				snprintf(line, sizeof(line), "%d %%", percent);
			otaCenter(44, line);
		}
		else
		{
			otaCenter(30, text ? text : "");
		}
		dsp->updateDisplayArea(0, 3, dsp->getBufferTileWidth(), dsp->getBufferTileHeight() - 3);
	}

	// v1.3: OTA beendet. ok: Meldung bleibt bis zum Neustart; Fehler: Meldung 4 s, dann normale Anzeige
	void otaFinished(bool ok)
	{
		if (!otaActive) return;
		otaHoldUntil = ok ? 0 : (millis() + 4000) | 1;
		if (ok) otaRedrawNormal();                                                  // kommt kein Neustart, zeigt loop() wieder die normale Anzeige
	}
	void loop() 
	{
		if (otaActive)                                                              // v1.3: waehrend OTA und solange die Meldung steht
		{
			if (otaHoldUntil == 0 || int32_t(millis() - otaHoldUntil) < 0) return;  // v1.3
			otaRedrawNormal();                                                        // v1.3: normale Anzeige wiederherstellen
		}
// Peter Beginn
#if UI_MLLTime == 1 				// MLL-Uhrzeit anzeigen
    if (lastDarkness != Darkness) 
    {
      char timeStr[20];
      lastDarkness = Darkness;
      uint16_t Minutes = ((uint32_t)lastDarkness * 12*60) / 255;
      if (DayState <= SunSet)
      {
        Minutes =  12*60 + Minutes;
      } else {
        Minutes =  12*60 - Minutes;
      }
      sprintf(timeStr, "%2i:%02i", Minutes/60, Minutes%60);
      dsp->clearBuffer();
      dsp->setFont(u8g2_font_ncenB10_tr);	// choose a suitable font
      dsp->drawStr(10, 0, "MobaLedLib");
      dsp->drawStr(42, 20, "Zeit");
      dsp->drawStr(36, 40, timeStr);
      dsp->sendBuffer();	
    } 
#elif UI_MLLTime == 2					// LDR-Wert anzeigen
    if (lastDarkness != Darkness) 
    {
      char timeStr[20];
      lastDarkness = Darkness;
      dsp->clearBuffer();
      switch (DayState)
      {
        case Unknown: sprintf(timeStr, "LDR Unknown"); break;
        case SunRise: sprintf(timeStr, "LDR SunRise"); break;
        case SunSet:  sprintf(timeStr, "LDR SunSet"); break;
      }				
      dsp->setFont(u8g2_font_ncenB10_tr);	// choose a suitable font
      dsp->drawStr(10, 0, "MobaLedLib");
      dsp->drawStr(10, 20, timeStr);
      #ifdef READ_LDR
        sprintf(timeStr, "I: %3i   D: %3i",Get_Act_Darkness(),Darkness );
      #else
        sprintf(timeStr, "No Read_LDR"); 	// 30.03.35
      #endif
      dsp->drawStr(10, 40, timeStr); // 30.03.25
      dsp->sendBuffer();	
		}
#elif UI_MLLTime == 3					// LDR-Wert und Zeit anzeigen
    if (lastDarkness != Darkness) 
    {
      char timeStr[20];
      lastDarkness = Darkness;
      uint16_t Minutes = ((uint32_t)Darkness * 12*60) / 255;
      if (DayState <= SunSet)
      {
        Minutes =  12*60 + Minutes;
      } else {
        Minutes =  12*60 - Minutes;
      }
      dsp->clearBuffer();
      switch (DayState)
      {
        case Unknown: sprintf(timeStr, "?? %2i:%02i", Minutes/60, Minutes%60); break;
        case SunRise: sprintf(timeStr, "AM %2i:%02i", Minutes/60, Minutes%60); break;
        case SunSet:  sprintf(timeStr, "PM %2i:%02i", Minutes/60, Minutes%60); break;
      }				
      dsp->setFont(u8g2_font_ncenB10_tr);	// choose a suitable font
      dsp->drawStr(10, 0, "MobaLedLib");
      dsp->drawStr(10, 20, timeStr);
      #ifdef READ_LDR
        sprintf(timeStr, "I: %3i   D: %3i",Get_Act_Darkness(),Darkness );
      #else
        sprintf(timeStr, "No Read_LDR"); // 30.03.25
      #endif
      dsp->drawStr(10, 40, timeStr);	// 30.03.25
      dsp->sendBuffer();	
    }
#elif UI_MLLTime == 4 || UI_MLLTime == 5
    const uint32_t now = millis();
    if (update || lastUIUpdate == 0 || now - lastUIUpdate >= 500)
    {
      update = false;
      lastUIUpdate = now;
      #if UI_MLLTime == 4
      const uint16_t offset = uint32_t(Darkness) * 720 / 255;
      const unsigned minutes = (DayState <= SunSet ? 720 + offset : 720 - offset) % 1440;
      char line[32];
      #endif
      dsp->clearBuffer();
      dsp->setFont(u8g2_font_7x13_tf);
      dsp->setFontPosTop();
      const auto center = [this](uint8_t y, const char *text) {
        const int x = (int(dsp->getDisplayWidth()) - int(dsp->getStrWidth(text))) / 2;
        dsp->drawStr(x > 0 ? x : 0, y, text);
      };
#ifdef USE_WIFI
      center(3, connected ? "WLAN verbunden" : "WLAN getrennt");
      center(18, ipAddress.length() ? ipAddress.c_str() : "IP: -");
#else
      center(3, "WLAN deaktiviert");
      center(18, "IP: -");
#endif
#if UI_MLLTime == 4
#ifdef READ_LDR
      snprintf(line, sizeof(line), "LDR: %d  D: %d", int(Get_Act_Darkness()), int(Darkness));
#else
      snprintf(line, sizeof(line), "LDR: aus  D: %d", int(Darkness));
#endif
      center(33, line);
      if (DayState == Unknown)
        snprintf(line, sizeof(line), "MLL-Zeit: --:--");
      else
        snprintf(line, sizeof(line), "MLL-Zeit: %02u:%02u", minutes / 60, minutes % 60);
      center(48, line);
#else
      const char *hostname = "-";
#ifdef USE_WIFI
      extern String hostString;
      if (hostString.length()) hostname = hostString.c_str();
#endif
      const size_t hostLength = strlen(hostname);
      const size_t displayWidth = dsp->getDisplayWidth();
      // These fonts are fixed width. Keep the larger font if two lines suffice.
      const size_t largeLineLength = displayWidth / dsp->getMaxCharWidth();
      if (hostLength > 2 * largeLineLength)
        dsp->setFont(u8g2_font_4x6_tf);
      const size_t lineLength = displayWidth / dsp->getMaxCharWidth();
      char hostnameLine[64];
      for (uint8_t row = 0; row < 2 && row * lineLength < hostLength; ++row)
      {
        const size_t start = row * lineLength;
        const size_t remaining = hostLength - start;
        const size_t count = remaining < lineLength ? remaining : lineLength;
        const size_t copyLength = count < sizeof(hostnameLine) ? count : sizeof(hostnameLine) - 1;
        memcpy(hostnameLine, hostname + start, copyLength);
        hostnameLine[copyLength] = '\0';
        center(33 + 15 * row, hostnameLine);
      }
#endif
      dsp->sendBuffer();
    }
// Peter Ende
#else
    if (delayCount!=-1)     // display of fault count is on?
    {
      if (lastUIUpdate==0 || ((millis()-lastUIUpdate)>60*1000) || lastDelayCount!=delayCount || lastReviveCount!=reviveCount)
      {
        lastDelayCount=delayCount;
        lastReviveCount=reviveCount;
        
        char buffer[20];
        lastUIUpdate = millis();
        sprintf(&buffer[0], "%03d:%02d %d %d", lastUIUpdate/(60*60*1000), (lastUIUpdate/(60*1000)%60), reviveCount, delayCount);
        dsp->clearBuffer();
        dsp->setFont(u8g2_font_ncenB10_tr);	// choose a suitable font
        dsp->drawStr(4, 0, "Uptime/Fail");	
        dsp->drawStr(4,40, &buffer[0]);	
        dsp->sendBuffer();
      }
      return;
    }

		if (!update) return;
		
		update = false;
		dsp->clearBuffer();
		dsp->setFont(u8g2_font_ncenB10_tr);	// choose a suitable font
		dsp->drawStr(0, 0, connected ? "WIFI connected" : "network error");
		dsp->drawStr(0, 16, ipAddress.c_str());
		dsp->sendBuffer();
#endif    
  }
};

UserInterface* getUserInterface() 
{
#if OLED_TYP==1         // 1.3"  I2C - for ESP32 adapter board
  return new U8G2UserInterface(new U8G2_SSD1306_128X64_NONAME_F_SW_I2C(U8G2_R0, SCL, SDA));
#elif OLED_TYP==2        // 0.96" I2C - for ESP32 mainboard
  return new U8G2UserInterface(new U8G2_SH1106_128X64_NONAME_F_HW_I2C(U8G2_R0, SCL, SDA));
#else
   #error "OLED_TYP not supported yet ;-("
  return NULL;
#endif
}
#endif