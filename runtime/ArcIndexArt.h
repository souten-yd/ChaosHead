#pragma once
#include <stdint.h>
namespace chaos {
inline constexpr uint16_t kArcIndexKey=0x0300;
inline constexpr uint8_t kArcIndexWidth=80,kArcIndexHeight=60,kArcIndexFrames=35;
inline constexpr uint32_t kArcIndexBytes=336000, kArcIndexCrc=429930273u;
inline constexpr const char* kArcIndexPath="/ChaosHead/story/variants/arc-index.rgb";
}
