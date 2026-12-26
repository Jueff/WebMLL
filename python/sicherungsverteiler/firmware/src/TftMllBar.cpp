#include "TftMllBar.h"

#include <Adafruit_ST77xx.h>

// the sinus and cosinus offsets for x/y with a readius of 127
const int8_t TftMllBar::barOffsetX[12] PROGMEM = { 0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110 };   // v6.78
const int8_t TftMllBar::barOffsetY[12] PROGMEM = { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 };   // v6.78

TftMllBar::TftMllBar(Adafruit_ST77xx* pDisplay, uint16_t posX, uint16_t posY, uint8_t width, uint8_t circleSize, uint8_t steps)
: TftMll(pDisplay, posX, posY, width, circleSize, steps)
{
  pOffsetX = &barOffsetX[0];
  pOffsetY = &barOffsetY[0];
}

