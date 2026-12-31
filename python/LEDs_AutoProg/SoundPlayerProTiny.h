#pragma once

/*
 MobaLedLib: LED library for model railways
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

 Copyright (C) 2018 - 2025  Hardi Stengelin: MobaLedLib@gmx.de
 
 this file: Copyright (C) 2025 Jürgen Winkler: MobaLedLib@a1.net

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
15.03.25:  Versions 1.0 (Jürgen)
25.12.25:  Versions 1.1 (Jürgen) one command per FastLED.show(), sequence counter, configuration frame while idle. Lines marked with '// v1.1'
                                 Removed: 10 ms timer (loop()), LED access in the constructor

*/

#include "SoundProcessor.h"
#include "SoundChannelMacros.h"

#ifndef ENABLE_SOUND_PRO                                                                                      // v1.1
  #error SOUND_PRO_DEFINITON is only supported on ESP32 and Raspberry Pi Pico                                 // v1.1
#endif                                                                                                        // v1.1

/*                                                                                                            // v1.1
 Protocol: one WS281x LED (3 bytes) controls one sound module Pro with up to 3 sound players

   red    bit 0..3  command, 0 = command without argument, the command id is sent in green
          bit 4..5  sequence counter, changes with each command => the same command can be sent twice in succession
          bit 6..7  0 = message for the module, 1..3 = number of the sound player
   green  bit 0..7  argument 1
   blue   bit 0..4  argument 2
          bit 5..7  checksum

 If there is no command to send the LED contains the configuration of the module (red = 1), so a module
 which is started or connected later gets the types of the sound players, too.

 The receiver may miss single frames, therefore each command is shown for at least _SOUND_PRO_MIN_FRAMES
 FastLED.show() calls and _SOUND_PRO_MIN_FRAME_MS. The receiver ignores repeated frames.

 AddToBuffer() (called by MobaLedLib.Update()) and beforeShow() must be called by the same thread => no mutex.
*/

extern MobaLedLib_C* pMobaLedLib;
#ifndef _SOUND_PROBUFFER_SIZE
#define _SOUND_PROBUFFER_SIZE 15*3    // 5 commands for 3 modules
#endif
#ifndef _SOUND_PRO_MIN_FRAMES
#define _SOUND_PRO_MIN_FRAMES 3       // each command is sent with this number of FastLED.show() calls            v1.1
#endif
#ifndef _SOUND_PRO_MIN_FRAME_MS
#define _SOUND_PRO_MIN_FRAME_MS 20    // minimum time a command is shown [ms]                                     v1.1
#endif
#ifndef _SOUND_PRO_STARTUP_MS
#define _SOUND_PRO_STARTUP_MS 1000    // send only the configuration after power on, the module has to boot [ms]  v1.1
#endif

#define USE_SOUND_PRO                 // enables the call of SoundModulePro::beforeShow() in the main loop        v1.1

class SoundModulePro
{
  protected:
    static SoundModulePro* first;     // linked list of all modules                                               v1.1
    SoundModulePro* next;                                                                                     // v1.1
    ledNr_t ledOffset;
    uint8_t ledBuffer[_SOUND_PROBUFFER_SIZE];
    uint8_t count = 0;
    uint16_t moduleConfiguration = 0;
    uint8_t frame[3];                 // currently shown command or configuration                                 v1.1
    uint8_t sequence = 0;                                                                                     // v1.1
    uint8_t frameCount = 0;           // number of FastLED.show() calls with the current frame                    v1.1
    uint16_t frameTime = _SOUND_PRO_STARTUP_MS;                                                               // v1.1
    unsigned long frameStart = 0;                                                                             // v1.1
  
  public:
    // moduleConfiguration contains 3 3 bit value specifying the hardware types of the sound module
    // in bits 0..8
    // bits 9..16 are reserved
     
    SoundModulePro(ledNr_t ledOffset, uint16_t moduleConfiguration)
    {
      this->ledOffset = ledOffset;  
      this->moduleConfiguration = moduleConfiguration;      
      SetConfigurationFrame();                                                                                // v1.1
      next = first;                                                                                           // v1.1
      first = this;                                                                                           // v1.1
    }

    // must be called once before each FastLED.show()                                                            v1.1
    static void beforeShow()                                                                                  // v1.1
    {                                                                                                         // v1.1
      if (pMobaLedLib==NULL) return;                                                                          // v1.1
      for (SoundModulePro* module = first; module != NULL; module = module->next)                             // v1.1
      {                                                                                                       // v1.1
        module->NextFrame(millis());                                                                          // v1.1
        module->SetLeds();                                                                                    // v1.1
      }                                                                                                       // v1.1
    }                                                                                                         // v1.1
  
    // index has range 0..3   2 bit
    // cmd has range 0..15    4 bit
    // arg1 has range 0..255  8 bit
    // arg2 has range 0..31   5 bit
    
    void AddToBuffer(uint8_t index, uint8_t cmd, uint8_t arg1, uint8_t arg2)
    {
      if ((count+3)>_SOUND_PROBUFFER_SIZE)                                                                    // v1.1
      {                                                                                                       // v1.1
        // buffer is full, the new command is lost                                                               v1.1
#if (DEBUG_SOUND_CHANNEL&0x01)==0x01                                                                          // v1.1
        { char s[80]; sprintf(s, "ledBuffer[%d] is full, command %d is lost.", (int)ledOffset, cmd); Serial.println(s); Serial.flush();} // Debug  v1.1
#endif                                                                                                        // v1.1
        return;                                                                                               // v1.1
      }                                                                                                       // v1.1
      ledBuffer[count++] = (cmd & 0x0F) | (index << 6);       // the sequence counter is added in NextFrame()    v1.1
      ledBuffer[count++] = arg1;
      ledBuffer[count++] = arg2 & 0x1f;
    }
    
  protected:
    void SetConfigurationFrame()                                                                              // v1.1
    {                                                                                                         // v1.1
      frame[0] = 1;                                                                                           // v1.1
      frame[1] = moduleConfiguration & 0xFF;                                                                  // v1.1
      frame[2] = (moduleConfiguration >> 8) & 0x1F;                                                           // v1.1
    }                                                                                                         // v1.1

    // select the data for the next FastLED.show()                                                               v1.1
    void NextFrame(unsigned long now)                                                                         // v1.1
    {                                                                                                         // v1.1
      if (frameCount==0) frameStart = now;                    // first call after power on                       v1.1
      if (frameCount<_SOUND_PRO_MIN_FRAMES || (now-frameStart)<frameTime)                                     // v1.1
      {                                                                                                       // v1.1
        if (frameCount<255) frameCount++;                                                                     // v1.1
        return;                                                                                               // v1.1
      }                                                                                                       // v1.1
      if (count<3)                                                                                            // v1.1
      {                                                                                                       // v1.1
        SetConfigurationFrame();                                                                              // v1.1
        return;                                               // may be replaced by a command at any time        v1.1
      }                                                                                                       // v1.1
      sequence = (sequence + 1) & 0x03;                                                                       // v1.1
      frame[0] = ledBuffer[0] | (sequence << 4);                                                              // v1.1
      frame[1] = ledBuffer[1];                                                                                // v1.1
      frame[2] = ledBuffer[2];                                                                                // v1.1
      count -= 3;
      memmove(ledBuffer, ledBuffer+3, count);
      frameCount = 1;                                                                                         // v1.1
      frameStart = now;                                                                                       // v1.1
      frameTime = _SOUND_PRO_MIN_FRAME_MS;                                                                    // v1.1
#if (DEBUG_SOUND_CHANNEL&0x08)==0x08
      { char s[80]; sprintf(s, "ledBuffer[%d] count = %d val = %d %d %d.", (int)ledOffset, count, frame[0], frame[1], frame[2]); Serial.println(s); Serial.flush();} // Debug  v1.1
#endif
    }                                                                                                         // v1.1

    void SetLeds()                                                                                            // v1.1
    {
      uint8_t sum = (uint8_t)(frame[0] + frame[1] + frame[2]);                                                // v1.1
      uint8_t checksum = (sum ^ (frame[0] ^ 0x55) ^ (frame[1] ^ 0x07) ^ (frame[2] ^ 0x33)) & 0x07;            // v1.1
    
      pMobaLedLib->leds[ledOffset].red   = frame[0];                                                          // v1.1
      pMobaLedLib->leds[ledOffset].green = frame[1];                                                          // v1.1
      pMobaLedLib->leds[ledOffset].blue  = frame[2] | (checksum << 5);                                        // v1.1
    }
};

SoundModulePro* SoundModulePro::first = NULL;                                                                 // v1.1

class SoundPlayerPro : public SoundPlayer
{
  protected:
    uint8_t playerIndex;
    SoundModulePro* soundModulePro;
  
  public:
    // moduleIndex is the index of the sound hardware attached to the SoundPlayerModule
    SoundPlayerPro(SoundModulePro* module, uint8_t playerIndex)
    {
      this->playerIndex = playerIndex;  
      this->soundModulePro = module;
      this->type = 1;
    }
 
    void process(uint8_t command, const uint8_t* arguments) override
    {
        uint8_t arg0 = *arguments;
        uint8_t arg1 = *(arguments+1);
#if (DEBUG_SOUND_CHANNEL&0x08)==0x08
        { char s[80]; sprintf(s, "add to ledBuffer(%d) command = %d arg0=%d arg1=%d.", playerIndex, command, arg0, arg1); Serial.println(s); Serial.flush();} // Debug
#endif
      if (SoundProcessor::GetSoundCommandLength(command) == 2)
      {
        // one byte commands are sent as command 0, subcommand in arg1
        soundModulePro->AddToBuffer(playerIndex+1, 0, command, 0);
      }
      else
      {
        soundModulePro->AddToBuffer(playerIndex+1, command, arg0, arg1);
      }
    }
};
