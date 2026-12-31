// ESP32DeviceConnection.h - Anmeldung ueber WLAN (TCP-Port 2323, nur ESP32 mit MLL_OTA_SAVED_WIFI und USE_OTA)
// Version 1.04 (2026-12-31, Jürgen Winkler): Eine neue Anmeldung verwirft eine angefangene '~'-Zeile der vorigen Verbindung (Issue 535, 6.2). Zeilen mit '// v1.04'. Entfallen: nichts.
// Version 1.03 (2026-12-30, Harold Linke): TCP-Keepalive (Issue 535, 6.3): Antwortet der PC nicht mehr (Ruhezustand, WLAN weg), trennt der ESP32 nach etwa 30 s
//                            und nimmt wieder eine Verbindung an. Eine Verbindung ohne Datenverkehr bleibt bestehen. Zeilen mit '// v1.03'. Entfallen: nichts.
// Version 1.02 (2026-12-18, Harold Linke): #include "MLLAdminCommunication.h" (MllReplyLine), wie ESP32WifiUsb.h 1.02 (minimale ESP32-Firmware ohne MLL_IDENTIFY). Zeilen mit '// v1.02'.
// Version 1.01 (2026-12-15, Jürgen Winkler): Nonce und OK gehen ueber MllReplyLine (ein write mit flush) statt println.
//                            Entfallen: die println-Aufrufe. Zeilen mit '// v1.01'. Kopf neu eingefuegt; der Stand davor hatte keinen Kopf.
#pragma once

#include <mbedtls/md.h>
#include <esp_system.h>
#include <lwip/sockets.h>  // v1.03
#include "MLLAdminCommunication.h"  // v1.02: MllReplyLine (auch ohne MLL_DYNAMIC_CONFIG und MLL_IDENTIFY)

WiFiServer mllDeviceServer(2323);
WiFiClient mllDeviceClient;
bool mllDeviceAuthenticated = false;
bool mllDeviceNewSession = false;
unsigned long mllDeviceDeadline;
char mllDeviceNonce[33];
char mllDeviceResponse[65];
size_t mllDeviceResponseSize;

// Der ESP32 fragt nach 15 s ohne Daten alle 5 s beim PC nach, nach drei Fragen ohne Antwort gilt die Verbindung als getrennt  // v1.03
void MllDeviceKeepAlive(int fd)                                       // v1.03
{                                                                     // v1.03
    if (fd < 0) return;                                               // v1.03
    int on = 1, idle = 15, interval = 5, count = 3;                   // v1.03
    setsockopt(fd, SOL_SOCKET, SO_KEEPALIVE, &on, sizeof(on));        // v1.03
    setsockopt(fd, IPPROTO_TCP, TCP_KEEPIDLE, &idle, sizeof(idle));   // v1.03
    setsockopt(fd, IPPROTO_TCP, TCP_KEEPINTVL, &interval, sizeof(interval));  // v1.03
    setsockopt(fd, IPPROTO_TCP, TCP_KEEPCNT, &count, sizeof(count));  // v1.03
}                                                                     // v1.03

void MllDevicePoll()
{
    static bool listening = false;
    if (WiFi.status() != WL_CONNECTED)
    {
        if (listening)
        {
            mllDeviceClient.stop();
            mllDeviceServer.end();
            mllDeviceAuthenticated = false;
            listening = false;
        }
        return;
    }
    if (!listening)
    {
        mllDeviceServer.begin();
        listening = true;
    }
    if (!mllDeviceClient.connected())
    {
        mllDeviceAuthenticated = false;
        if (!mllDeviceServer.hasClient()) return;
        mllDeviceClient = mllDeviceServer.available();
        MllDeviceKeepAlive(mllDeviceClient.fd());  // v1.03
        for (size_t i = 0; i < 32; i += 8)
            snprintf(mllDeviceNonce + i, 9, "%08lx", static_cast<unsigned long>(esp_random()));
        MllReplyLine(mllDeviceClient, "%s", mllDeviceNonce);  // v1.01
        mllDeviceDeadline = millis() + 5000;
        mllDeviceResponseSize = 0;
    }
    if (mllDeviceAuthenticated) return;
    if (static_cast<int32_t>(millis() - mllDeviceDeadline) >= 0)
    {
        mllDeviceClient.stop();
        return;
    }
    while (mllDeviceClient.available())
    {
        int ch = mllDeviceClient.read();
        if (ch == '\n' && mllDeviceResponseSize == 64)
        {
            const char *key = MLL_OTA_PASSWORD;
            uint8_t digest[32];
            const auto *algorithm = mbedtls_md_info_from_type(MBEDTLS_MD_SHA256);
            if (mbedtls_md_hmac(algorithm, reinterpret_cast<const uint8_t *>(key), strlen(key),
                                reinterpret_cast<const uint8_t *>(mllDeviceNonce), 32, digest) == 0)
            {
                const char hex[] = "0123456789abcdef";
                uint8_t diff = 0;
                for (size_t i = 0; i < sizeof(digest); ++i)
                {
                    diff |= mllDeviceResponse[i * 2] ^ hex[digest[i] >> 4];
                    diff |= mllDeviceResponse[i * 2 + 1] ^ hex[digest[i] & 15];
                }
                if (!diff)
                {
                    mllDeviceAuthenticated = true;
                    mllDeviceNewSession = true;
                    mllNetLine.Active = false;  // v1.04
                    MllReplyLine(mllDeviceClient, "OK");  // v1.01
                    return;
                }
            }
        }
        else if (ch != '\n' && mllDeviceResponseSize < 64)
        {
            mllDeviceResponse[mllDeviceResponseSize++] = static_cast<char>(ch);
            continue;
        }
        mllDeviceClient.stop();
        return;
    }
}
