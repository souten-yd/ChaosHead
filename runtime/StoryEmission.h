#pragma once
#include <stdint.h>
namespace chaos { namespace story {
struct SpeechEmission {uint8_t speaker,x,y,radius;uint16_t color;};
inline constexpr SpeechEmission speechEmissions[]={
{9,64,91,3,28283},
{60,71,75,4,46844},
{61,79,68,4,64941},
{62,77,73,4,40730},
{64,104,71,5,62925},
};
inline const SpeechEmission* speechEmission(uint8_t id){
 for(const auto& anchor:speechEmissions)if(anchor.speaker==id)return &anchor;
 return nullptr;
}
}}
