#pragma once

// Datei-Version: Überlauf 1.00 (2026-12-27, Jürgen Winkler): Pause nach einem Paket überlaufsicher (Issue 373). Zeilen mit '// v6.88'. Entfallen: waitUntil.
class SoundPlayer 
{
  protected:
  uint32_t waitStart = 0;   // millis() beim letzten Paket                                            // v6.88
  uint16_t waitTime  = 0;   // Pause danach in ms                                                    // v6.88
  uint8_t type = 0;

public:
  virtual void process(const uint8_t command, const uint8_t* arguments) = 0;
virtual void loop() {};
  bool available() 
  {
#if (DEBUG_SOUND_CHANNEL&0x01)==0x01
        { char s[80]; sprintf(s, "available wait %ums, %lums since packet", waitTime, (unsigned long)(millis()-waitStart)); Serial.println(s); Serial.flush();} // Debug
#endif        
    
    return (uint32_t)(millis() - waitStart) >= waitTime;   // Differenz: gilt auch über den Überlauf    // v6.88
  }
  SOFTWARE_SERIAL_TYPE* serialLine;

  uint8_t GetType() 
  { 
    return type; 
  }
    
  protected:
  void setWait(uint16_t Time)   // nach dem Senden eines Pakets                                       // v6.88
  {                                                                                                  // v6.88
    waitStart = millis();                                                                            // v6.88
    waitTime  = Time;                                                                                // v6.88
  }                                                                                                  // v6.88
  
#if (DEBUG_SOUND_CHANNEL&0x08)==0x08
  void dump(const uint8_t *buffer, size_t size)
  {
    while(size--)
    {
      uint8_t by = *(buffer++);
      if (by<16) 
        Serial.print(" 0");
      else
        Serial.print(" ");
        
      Serial.print(by,HEX);
    } 
  }
#endif  
};
