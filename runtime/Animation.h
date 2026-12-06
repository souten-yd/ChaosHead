#pragma once
#include <stdint.h>
namespace chaos {
// Defeat (6): survivors of the losing side brace and freeze on the last Hit pose.
enum class AnimState : uint8_t { Idle, Move, Attack, Hit, Death, Victory, Defeat, Retreat };
struct Clip { uint8_t first,count,fps; bool loop; };
static constexpr Clip kClips[]={{0,4,4,true},{4,8,12,true},{12,8,16,false},{20,3,15,false},{23,8,12,false},{31,4,8,true},{20,3,4,false},{23,8,8,false}};
static constexpr uint8_t kPoseCount=35;
struct Animation {
 AnimState state=AnimState::Idle; uint32_t elapsed=0;
 void enter(AnimState next){if(state!=next){state=next;elapsed=0;}}
 void restart(AnimState next){state=next;elapsed=0;}
 void tick(uint32_t ms){elapsed+=ms;}
 bool finished()const{const auto &c=kClips[(uint8_t)state];return !c.loop&&elapsed>=uint32_t(c.count)*1000/c.fps;}
 uint8_t localFrame()const{const auto &c=kClips[(uint8_t)state];uint32_t f=elapsed*c.fps/1000;return c.loop?f%c.count:(f<c.count?f:c.count-1);}
 uint8_t pose()const{return kClips[(uint8_t)state].first+localFrame();}
};
}
