#include "TftMll.h"

#include <Adafruit_ST77xx.h>

const uint32_t TftMll::rgbColor[12] PROGMEM =   // v6.78
  { 
    0x8EFBFC, 
    0x517CF3,
    0x3516F3, 
    0x7A27F1,
    0xE43AF6,
    0xDE3D7D,
    0xDF3C2B,
    0xE88A3D,
    0xFBFF60,
    0xA9FD58,
    0x73DA49,
    0x8AFA92
  };

TftMll::TftMll(Adafruit_ST77xx* pDisplay, uint16_t posX, uint16_t posY, uint8_t size, uint8_t circleSize, uint8_t steps)
{
  targetIndex = 1;
  step = steps+1;
  this->pDisplay = pDisplay;
  this->posX = posX;
  this->posY = posY;
  this->size = size;
  this->circleSize = circleSize;  
  this->steps = steps;
}

uint16_t TftMll::makeColor565(uint32_t rgbColor)
{
  
  uint8_t r = ((rgbColor>>16)&0xff);
  uint8_t g = ((rgbColor>>8)&0xff);
  uint8_t b = ((rgbColor>>0)&0xff);
  return ((r / 8) << 11) | ((g / 4) << 5) | (b / 8);
}

void TftMll::draw()
{
  step++;
  if (step>=steps)
  {
    step = 0;
    for (int i=0; i<12; i++)
    {
      uint8_t currentTarget = (targetIndex + i)%12;
      colors[i] = pgm_read_dword(&rgbColor[currentTarget]);   // v6.78
    }
    if (targetIndex==0)
    {
      targetIndex = 11;
    }
    else
    {
      targetIndex--;
    }
  }
  
  for (int i=0; i<12; i++)
  {
    uint8_t currentTarget = (targetIndex + i)%12;
    uint32_t target = pgm_read_dword(&rgbColor[currentTarget]);   // v6.78
    uint32_t color = 0;
    for (int8_t shift=16; shift>=0; shift-=8)   // v6.78: Rot, Grün und Blau, jeweils 0 bis 255
    {
      int16_t current = (uint8_t)(colors[i]>>shift);
      int16_t diff = (uint8_t)(target>>shift) - current;
      color = (color<<8) | (uint8_t)(current + diff*step/steps);
    }

    int16_t offsetX = (int8_t)pgm_read_byte(pOffsetX+i)*size/100;   // v6.78
    int16_t offsetY = (int8_t)pgm_read_byte(pOffsetY+i)*size/100;   // v6.78
    
    pDisplay->fillCircle(posX+offsetX,posY+offsetY,circleSize,makeColor565(color));
  }
}
