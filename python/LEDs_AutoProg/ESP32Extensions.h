/*
 MobaLedLib: LED library for model railways
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

 Copyright (C) 2018 - 2020  Hardi Stengelin: MobaLedLib@gmx.de
 this file: Copyright (C) 2020 Jürgen Winkler: MobaLedLib@gmx.at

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

 Revision History :
 ~~~~~~~~~~~~~~~~~
 currently no release deployed, still under construction
 v1.01 (2026-11-24): gesamte Datei nur fuer ESP32 (#if defined(ESP32)); der Pico-Build bindet sie nicht ein. Zeilen mit 'v1.01'
 v1.02 (2026-12-19): Issue 238: OTA-Fortschritt am LichtMaschine-Display (nur mit USE_UI): Balken mit Prozent ab onStart, am Ende 'Fertig, Neustart' oder die Fehlermeldung;
                     Prozent ohne Division durch null (kleine Dateien). Ohne Display laeuft das Update unveraendert. Zeilen mit 'v1.02'
 v1.03 (2026-12-21): otaRestartPending ist std::atomic<bool> (wird von MLLMainLoop() auf dem anderen Kern gelesen); die WLAN-Verbindung (Port 2323) antwortet zwischen OTA-Ende und Neustart nicht mehr.
                     Zeilen mit 'v1.03'. Entfallen: static bool
 v1.05 (2026-12-27): Issue 324: vor dem Neustart nach dem OTA-Update werden vorgemerkte Zustände geschrieben (persistence.h). Zeile mit 'v1.05'
 v1.04 (2026-12-23): ArduinoOTA.setTimeout(3000): bei schwachem WLAN brach der Upload mittendrin ab (Vorgabe 1 s je Block). Zeile mit 'v1.04'

*/

#ifndef ESP32EXTENSIONS_H
#define ESP32EXTENSIONS_H
#define ESP32WIFI_H
#if defined(ESP32)  // v1.01: ganze Datei nur auf dem ESP32; der Pico-Build bindet sie nicht ein
#include "UserInterface.h"

//#define USE_WIFI
//#define USE_OTA
//#define USE_UI

#ifdef USE_OTA
  #ifndef USE_WIFI
  #define USE_WIFI
  #endif
  #include <ArduinoOTA.h>
#endif
#ifdef USE_WIFI
  #ifndef WIFI_DNS_NAME 
    #define WIFI_DNS_NAME "MobaLedLib"
    #undef Sec
#endif
#include <atomic>
#include <WiFi.h>
#include <WiFiClient.h>
#ifndef MLL_OTA_SAVED_WIFI
#include <WiFiManager.h> // https://github.com/tzapu/WiFiManager
#endif
#include <WiFiUdp.h>
#include <ESPmDNS.h>
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA)
#include "ESP32DeviceConnection.h"
#endif
//#include "RASCIIInterface.h"
//RASCIIInterface interface;

#endif

#define DEBUG Serial

#ifdef USE_UI
#ifndef OLED_TYP
  #define OLED_TYP 2
#endif
#ifndef UI_MLLTime					// Peter
  #define UI_MLLTime 0				// Peter   0 = keine Anzeige, 1 = MLL-Zeit, 2 = LDR-Wert, 3 = Zeit und LDR-Wert, 4 = WLAN, IP, LDR und Zeit, 5 = WLAN, IP und Hostname
#endif								// Peter
#include "U8G2UserInterface.h"
UserInterface ui(getUserInterface);
#endif

#ifdef USE_WIFI
bool isConnected = false;
std::atomic<bool> isInOTA{false};
#ifdef USE_OTA
// static bool otaRestartPending = false;  // v1.03 (entfallen)
static std::atomic<bool> otaRestartPending{false};  // v1.03: atomic, wird von MLLMainLoop() (anderer Kern) gelesen
#endif
#ifndef MLL_OTA_SAVED_WIFI
WiFiManager wm; // global wm instance
#endif
String hostString;

String toStringIp(IPAddress ip) {
  String res = "";
  for (int i = 0; i < 3; i++) {
    res += String((ip >> (8 * i)) & 0xFF) + ".";
  }
  res += String(((ip >> 8 * 3)) & 0xFF);
  return res;
}

void setConnected(bool connected)
{
	if (connected==isConnected) return;		// connection state didn't change

	isConnected=connected;
	if (isConnected)
	{
		Serial.print("ESP32 WLAN-IP: ");
		Serial.println(WiFi.localIP());
#ifdef USE_OTA
		Serial.println("starting Arduino OTA");

		ArduinoOTA.onStart([]() {
			String type;
                        isInOTA = true;
			if (ArduinoOTA.getCommand() == U_FLASH)
			type = "sketch";
			else // U_SPIFFS
			type = "filesystem";

			// NOTE: if updating SPIFFS this would be the place to unmount SPIFFS using SPIFFS.end()
			Serial.println("Start updating " + type);
#ifdef USE_UI
			ui.otaProgress(0, NULL);                                                // v1.02: Balken bei 0 %
#endif


		})
		.onEnd([]() {
			Serial.println("\nOTA abgeschlossen, Neustart folgt.");
#ifdef USE_UI
			ui.otaProgress(100, "Fertig, Neustart");                                // v1.02
			ui.otaFinished(true);                                                   // v1.02
#endif
                        otaRestartPending = true;
                        isInOTA = false;
		})
		.onProgress([](unsigned int progress, unsigned int total) {
			//Serial.printf("Progress: %u%%\r", (progress / (total / 100)));
#ifdef USE_UI
			if (total) ui.otaProgress(int((uint64_t)progress * 100 / total), NULL); // v1.02: zeichnet nur bei geaendertem Prozentwert, blockiert nicht
#endif
		})
		.onError([](ota_error_t error) {
			Serial.printf("Error[%u]: ", error);
			if (error == OTA_AUTH_ERROR) Serial.println("Auth Failed");
			else if (error == OTA_BEGIN_ERROR) Serial.println("Begin Failed");
			else if (error == OTA_CONNECT_ERROR) Serial.println("Connect Failed");
			else if (error == OTA_RECEIVE_ERROR) Serial.println("Receive Failed");
			else if (error == OTA_END_ERROR) Serial.println("End Failed");
#ifdef USE_UI
			{                                                                       // v1.02: Fehler am Display, nach 4 s wieder die normale Anzeige
				const char *msg = "Fehler";
				if (error == OTA_AUTH_ERROR) msg = "Fehler: Passwort";
				else if (error == OTA_BEGIN_ERROR) msg = "Fehler: Start";
				else if (error == OTA_CONNECT_ERROR) msg = "Fehler: Verbindung";
				else if (error == OTA_RECEIVE_ERROR) msg = "Fehler: Empfang";
				else if (error == OTA_END_ERROR) msg = "Fehler: Abschluss";
				ui.otaProgress(-1, msg);
				ui.otaFinished(false);
			}
#endif
                        isInOTA = false;

		});

#ifdef MLL_OTA_PASSWORD
		ArduinoOTA.setPassword(MLL_OTA_PASSWORD);
#endif
		ArduinoOTA.setRebootOnSuccess(false);
		ArduinoOTA.setTimeout(3000);                                              // v1.04: je Block 3 s statt 1 s warten (3 Wiederholungen); bei schwachem WLAN brach der Upload ab
		ArduinoOTA.begin();
#else

    if(!MDNS.begin(WIFI_DNS_NAME)) {
       Serial.println("Error starting mDNS");
    }
#endif
   
	}

#ifdef USE_UI
	if (isConnected)
	{
		ui.setIPAddress(toStringIp(WiFi.localIP()));
	}
	else
	{
		ui.setIPAddress(toStringIp(WiFi.softAPIP()));
	}
	ui.setConnected(isConnected);
#endif
}
#endif

/**********************************************************************************/
void setupESP32Extensions() {
#ifdef USE_UI
	ui.setup();
#endif
	
#ifdef USE_WIFI

    #ifndef MLL_OTA_SAVED_WIFI
    //reset settings - wipe credentials for testing
    //wm.resetSettings();

    wm.setConfigPortalBlocking(false);
    wm.setTitle(String(WIFI_DNS_NAME).c_str());

    //automatically connect using saved credentials if they exist
    //If connection fails it starts an access point with the specified name
    #endif
    //generate the accespoint name

	hostString = String(static_cast<uint32_t>(ESP.getEfuseMac()), HEX);
	hostString.toUpperCase();
	hostString = "MLL_" + hostString;
#ifdef MLL_WIFI_HOSTNAME
    hostString = MLL_WIFI_HOSTNAME;
#endif
    // New cores apply the DHCP hostname when the station starts.
    const bool hostnameSet = WiFi.setHostname(hostString.c_str());
    WiFi.mode(WIFI_STA);
    // The legacy Arduino ESP32 core needs a running station interface.
    if (!hostnameSet) WiFi.setHostname(hostString.c_str());
#ifndef MLL_OTA_SAVED_WIFI
	wm.setHostname(hostString.c_str());
#endif
#ifdef USE_OTA
	ArduinoOTA.setHostname(hostString.c_str());
#endif

#ifdef MLL_OTA_SAVED_WIFI
#ifdef MLL_WIFI_STATIC_IP   // v4.79: feste IP-Adresse statt DHCP (Defines kommen von der Oberflaeche, Reiter OTA)
    {
      IPAddress staticIp, staticGateway, staticMask, staticDns1, staticDns2;
      if (staticIp.fromString(MLL_WIFI_IP) && staticGateway.fromString(MLL_WIFI_GATEWAY) && staticMask.fromString(MLL_WIFI_MASK) &&
          staticDns1.fromString(MLL_WIFI_DNS1) && staticDns2.fromString(MLL_WIFI_DNS2))
        WiFi.config(staticIp, staticGateway, staticMask, staticDns1, staticDns2); // muss vor WiFi.begin() stehen
    }
#endif
    WiFi.setAutoReconnect(true);
    WiFi.begin();
#else
	bool connected = false;

	for (int i=0;i<2&& !connected;i++)
	{
    connected = wm.autoConnect(hostString.c_str());
	}
	setConnected(connected);

#if defined(DEBUG)
	if (connected)
	{
		Serial.println("connected");
	}
	else
	{
		Serial.println("local AP started");
	}
#endif
#endif
#endif
}


void loopESP32Extensions() {
#ifdef USE_WIFI
#ifndef MLL_OTA_SAVED_WIFI
	wm.process();
#endif
	setConnected(WiFi.status() == WL_CONNECTED);
	#ifdef USE_OTA
	if (isConnected) 
  {
    // handle and OTA upload and block other operations while OTA running
    do
    {
       ArduinoOTA.handle();
       if (otaRestartPending)
       {
         // Let ArduinoOTA finish sending the successful upload response.
         delay(250);
         persistence_flush();                                                      // v1.05
         ESP.restart();
       }   
       if (isInOTA) 
       {
         esp_task_wdt_reset();                                                                                    // 05.03.21: Juergen -  reset watchdog timer, because we are in an endless loop
         vTaskDelay(10);
         yield();
       }
    } 
    while(isInOTA);
  }
	#endif
#endif	

#ifdef USE_UI
  #ifdef DISPLAY_FASTLED_FAULTS
    ui.setCounters(delayCount, reviveCount);
  #endif
	ui.loop();
#endif	
}
void loopESP32Extensions2() {
#ifdef USE_WIFI
#ifdef USE_OTA
   // block other operations while OTA upload
   while (isInOTA) 
   {
     esp_task_wdt_reset();                                                                                    // 05.03.21: Juergen -  reset watchdog timer, because we are in an endless loop
     vTaskDelay(10);
     yield();
   }
#endif
#endif
}
#endif  // v1.01 ESP32
#endif //ESP32EXTENSIONS_H