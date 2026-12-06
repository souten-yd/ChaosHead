#pragma once
#include <stdint.h>
#include <stddef.h>
#include "Animation.h"
namespace chaos {
constexpr uint16_t kNoKey=0xffff;
constexpr size_t kDeckSize=10,kUnitCapacity=64,kParticleCapacity=96,kProjectileCapacity=24,kStageCount=100;
enum class Attack : uint8_t { Beam, Machinegun, Sword, Ram, Special, Strongest, Finisher };
enum class Locomotion : uint8_t { Biped, Quadruped, Fly, Hover, Tracks, Serpent };
struct UnitDef { uint16_t key; uint8_t faction,id,side,attack,locomotion,organic,family; int8_t weaponX,weaponY; uint16_t cost,hp,damage,range; uint8_t speed; };
#pragma pack(push,1)
struct StageConfig {
 uint16_t id; uint8_t enemyCount,fortress,fortressLevel,background,faction,bossPercent;
 uint16_t enemyKeys[8],bossKey;
 uint16_t income; uint32_t spawnEveryMs; int32_t baseHp,reward;
};
struct SaveData {
 char magic[4]; uint16_t version,unlocked; int32_t credits;
 uint16_t deck[kDeckSize]; uint8_t weapon[kDeckSize],armor[kDeckSize],frame[kDeckSize],weaponLevel[kDeckSize];
 uint8_t fortress,baseLevel,fortressLevels[10],technology[3],activeTech; int32_t legacyUpgrades[4]; uint32_t crc;
};
#pragma pack(pop)
inline float absolute(float x){return x<0?-x:x;}
inline float maximum(float a,float b){return a>b?a:b;}
inline float clampf(float v,float a,float b){return v<a?a:v>b?b:v;}
inline int clampi(int v,int a,int b){return v<a?a:v>b?b:v;}
inline uint32_t crc32(const void*data,size_t n){const auto p=static_cast<const uint8_t*>(data);uint32_t c=~0u;for(size_t i=0;i<n;i++){c^=p[i];for(int j=0;j<8;j++)c=(c>>1)^(0xedb88320u&uint32_t(-int32_t(c&1)));}return ~c;}
inline void sealSave(SaveData&s){s.magic[0]='C';s.magic[1]='H';s.magic[2]='S';s.magic[3]='2';s.version=2;s.crc=crc32(&s,offsetof(SaveData,crc));}
inline bool saveEnvelopeValid(const SaveData&s){return s.magic[0]=='C'&&s.magic[1]=='H'&&s.magic[2]=='S'&&s.magic[3]=='2'&&s.version==2&&s.unlocked>=1&&s.unlocked<=kStageCount&&s.credits>=0&&s.fortress<10&&s.baseLevel<5&&s.crc==crc32(&s,offsetof(SaveData,crc));}
}
