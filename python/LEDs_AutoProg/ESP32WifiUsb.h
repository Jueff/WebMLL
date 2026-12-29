// ESP32WifiUsb.h - WLAN-Einrichtung ueber die USB-Schnittstelle (Zeilen mit '!' Praefix, nur ESP32 mit MLL_OTA_SAVED_WIFI)
// Version 1.05 (2026-12-29, Harold Linke): Neu: !MLLWIFI INFO -> !MLLWIFI SAVED <gespeicherter WLAN-Name in Hex, - ohne> <IP-Adresse, 0.0.0.0 ohne Verbindung> (Issue 479).
//                            Das Passwort wird nie ausgegeben. Zeilen mit '// v1.05'.
// Version 1.04 (2026-12-27, Jürgen Winkler): Hat der Scan die Verbindung getrennt (v1.03), verbindet sich der ESP32 danach mit WiFi.reconnect() wieder mit den gespeicherten Zugangsdaten.
//                            Vorher blieb er nach dem Scan getrennt, in der minimalen Firmware bis zum Neustart. Zeilen mit '// v1.04'.
// Version 1.03 (2026-12-21, Jürgen Winkler): Der WLAN-Scan scheiterte ('!MLLWIFI ERROR Scan'), solange der ESP32 mit den gespeicherten Zugangsdaten verbunden war oder sich verband.
//                            Jetzt wird vor dem Scan der STA-Modus gesetzt und bei einem Fehler die Verbindung beendet (WiFi.disconnect(), die Zugangsdaten bleiben gespeichert) und noch einmal gescannt. Zeilen mit '// v1.03'.
// Version 1.02 (2026-12-18, Harold Linke): #include "MLLAdminCommunication.h" (MllReplyLine): die minimale ESP32-Firmware (Reiter OTA) hat weder MLL_DYNAMIC_CONFIG noch MLL_IDENTIFY,
//                            dort fehlte MllReplyLine. Zeilen mit '// v1.02'.
// Version 1.01 (2026-12-15, Jürgen Winkler): #include <WiFi.h> eingefuegt (die Datei braucht WiFi nicht mehr vom OTA-Prefix). Die Antworten (!MLLWIFI ...) gehen ueber MllReplyLine (MLLAdminCommunication.h): jede Zeile ein einziges write mit flush.
//                            Vorher wurden die Zeilen in Teilen per print/println gesendet (entfallen: die Einzelausgaben und der Hex-printf je Byte). Zeilen mit '// v1.01'.
//                            Kopf neu eingefuegt; der Stand davor hatte keinen Kopf.
#pragma once

#include <WiFi.h>  // v1.01
extern "C" esp_err_t esp_wifi_get_config(wifi_interface_t interface, wifi_config_t *conf);  // v1.05: statt esp_wifi.h, dort heissen Parameter sec wie das Makro in MobaLedLib.h
#include "MLLAdminCommunication.h"  // v1.02: MllReplyLine (auch ohne MLL_DYNAMIC_CONFIG und MLL_IDENTIFY)

// USB-only provisioning. Hex encoding keeps SSIDs and passwords out of the line framing.
static char wifiUsbLine[210];
static size_t wifiUsbLength = 0;
static bool wifiUsbReading = false;
static bool wifiUsbOverflow = false;
static unsigned long wifiUsbDeadline = 0;

static bool WifiUsbDecode(const char *src, char *dst, size_t capacity)
{
    size_t size = strlen(src);
    if (size % 2 || size / 2 >= capacity) return false;
    for (size_t i = 0; i < size; i += 2)
    {
        char hex[3] = {src[i], src[i + 1], 0};
        if (strspn(hex, "0123456789abcdefABCDEF") != 2) return false;
        dst[i / 2] = static_cast<char>(strtoul(hex, nullptr, 16));
        if (!dst[i / 2]) return false;
    }
    dst[size / 2] = 0;
    return true;
}

static bool WifiUsbReceive(char ch)
{
    if (!wifiUsbReading)
    {
        if (ch != '!') return false;
        wifiUsbLength = 0;
        wifiUsbOverflow = false;
        wifiUsbReading = true;
        return true;
    }
    if (ch == '\r') return true;
    if (ch != '\n')
    {
        if (wifiUsbLength < sizeof(wifiUsbLine) - 1) wifiUsbLine[wifiUsbLength++] = ch;
        else wifiUsbOverflow = true;
        return true;
    }
    wifiUsbReading = false;
    wifiUsbLine[wifiUsbLength] = 0;
    if (!wifiUsbOverflow && !strcmp(wifiUsbLine, "MLLWIFI SCAN") && !wifiUsbDeadline)
    {
        if (!(WiFi.getMode() & WIFI_MODE_STA)) WiFi.mode(WIFI_STA);  // v1.03
        int count = WiFi.scanNetworks(false, false);
        bool disconnected = false;  // v1.04
        if (count < 0)  // v1.03: bestehende Verbindung bzw. Verbindungsaufbau beenden (blockiert den Scan), dann zweiter Versuch
        {
            WiFi.disconnect();  // v1.03: loescht die gespeicherten Zugangsdaten nicht
            disconnected = true;  // v1.04
            delay(300);  // v1.03
            count = WiFi.scanNetworks(false, false);  // v1.03
        }
        for (int i = 0; i < count; ++i)
        {
            String ssid = WiFi.SSID(i);
            if (!ssid.length()) continue;
            char Hex[65];  // v1.01: SSID als Hex, hoechstens 32 Bytes
            size_t j = 0;  // v1.01
            for (; j < ssid.length() && j < 32; ++j)  // v1.01
                snprintf(Hex + 2 * j, 3, "%02x", static_cast<unsigned char>(ssid[j]));  // v1.01
            Hex[2 * j] = 0;  // v1.01
            MllReplyLine(Serial, "!MLLWIFI NET %d %s", WiFi.RSSI(i), Hex);  // v1.01
        }
        WiFi.scanDelete();
        if (disconnected) WiFi.reconnect();  // v1.04: wieder mit den gespeicherten Zugangsdaten verbinden (auch in der minimalen Firmware ohne Wiederverbindung in der Schleife)
        MllReplyLine(Serial, "%s", count < 0 ? "!MLLWIFI ERROR Scan" : "!MLLWIFI DONE");  // v1.01
    }
    else if (!wifiUsbOverflow && !strcmp(wifiUsbLine, "MLLWIFI INFO") && !wifiUsbDeadline)  // v1.05
    {
        wifi_config_t saved;
        memset(&saved, 0, sizeof(saved));
        char Hex[2 * sizeof(saved.sta.ssid) + 1] = "-";
        if (esp_wifi_get_config(WIFI_IF_STA, &saved) == ESP_OK)
            for (size_t j = 0; j < sizeof(saved.sta.ssid) && saved.sta.ssid[j]; ++j)
                snprintf(Hex + 2 * j, 3, "%02x", saved.sta.ssid[j]);
        memset(&saved, 0, sizeof(saved));                                            // enthaelt auch das Passwort
        IPAddress ip = WiFi.status() == WL_CONNECTED ? WiFi.localIP() : IPAddress(0, 0, 0, 0);
        MllReplyLine(Serial, "!MLLWIFI SAVED %s %s", Hex, ip.toString().c_str());
    }
    else if (!wifiUsbOverflow && !strncmp(wifiUsbLine, "MLLWIFI JOIN ", 13) && !wifiUsbDeadline)
    {
        char ssid[33], password[65];
        char *separator = strchr(wifiUsbLine + 13, ' ');
        if (separator)
        {
            *separator = 0;
            if (WifiUsbDecode(wifiUsbLine + 13, ssid, sizeof(ssid)) && *ssid &&
                WifiUsbDecode(separator + 1, password, sizeof(password)))
            {
                WiFi.disconnect();
                WiFi.persistent(true);
                WiFi.begin(ssid, password);
                wifiUsbDeadline = millis() + 25000;
                memset(password, 0, sizeof(password));
            }
        }
        if (!wifiUsbDeadline) MllReplyLine(Serial, "!MLLWIFI ERROR Eingabe");  // v1.01
    }
    memset(wifiUsbLine, 0, sizeof(wifiUsbLine));
    return true;
}

static void WifiUsbPoll()
{
    if (!wifiUsbDeadline) return;
    if (WiFi.status() == WL_CONNECTED && WiFi.localIP() != IPAddress(0, 0, 0, 0))
    {
        MllReplyLine(Serial, "!MLLWIFI IP %s", WiFi.localIP().toString().c_str());  // v1.01
    }
    else if (static_cast<int32_t>(millis() - wifiUsbDeadline) >= 0)
        MllReplyLine(Serial, "!MLLWIFI ERROR Keine WLAN-Verbindung");  // v1.01
    else return;
    wifiUsbDeadline = 0;
}
