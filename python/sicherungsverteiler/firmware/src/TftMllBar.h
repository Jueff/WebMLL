#pragma once

#include "TftMll.h"

class TftMllBar : public TftMll
{
  
public:
  TftMllBar(Adafruit_ST77xx* pDisplay, uint16_t posX, uint16_t posY, uint8_t radius, uint8_t circleSize, uint8_t steps);

protected:
  static const int8_t barOffsetX[12];   // im Flash (PROGMEM)  // v6.78
  static const int8_t barOffsetY[12];
};