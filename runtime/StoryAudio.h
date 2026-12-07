#pragma once
#include <stdint.h>
namespace chaos { namespace story {
struct AudioCue {uint16_t scene; int16_t track; const char* effect;};
inline constexpr AudioCue audioCues[]={
{18,7,nullptr},
{162,10,nullptr},
{235,28,nullptr},
{316,19,nullptr},
{432,32,nullptr},
{539,47,nullptr},
{675,58,nullptr},
{796,4,nullptr},
{798,0,nullptr},
{800,0,"base_engine"},
{803,25,"base_engine"},
{804,15,"base_engine"},
{805,20,"base_engine"},
{806,30,"base_engine"},
{807,45,"base_engine"},
{808,50,"base_engine"},
{809,55,"base_engine"},
{810,0,"base_engine"},
};
inline const AudioCue* audioCue(uint16_t id){
 for(const auto& cue:audioCues)if(cue.scene==id)return &cue;
 return nullptr;
}
}}
