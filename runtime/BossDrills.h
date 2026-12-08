#pragma once
#include "Types.h"

namespace chaos {
struct BossDrill {
 uint16_t stage;
 uint16_t key;
 Attack sequence[3];
 uint16_t recovery[3];

 uint8_t index(uint8_t attack) const {
  for(uint8_t i=0;i<3;i++)if(uint8_t(sequence[i])==attack)return i;
  return 0;
 }
};

inline constexpr BossDrill kAdditionalBossDrills[]={
 {0,kNoKey,{},{}},
 #include "generated/BossDrillEntries.inc"
};

inline uint16_t drillBossKey(uint16_t stage){
 for(const auto&drill:kAdditionalBossDrills)if(drill.stage==stage)return drill.key;
 return kNoKey;
}

inline bool isAdditionalDrillBoss(uint16_t key){
 for(const auto&drill:kAdditionalBossDrills)if(drill.key==key)return true;
 return false;
}

inline const BossDrill* bossDrill(uint16_t stage,uint16_t key){
 static constexpr BossDrill drills[]={
  {10,0x0704,{Attack::Ram,Attack::Special,Attack::Finisher},{520,810,1200}},
  {75,0x091a,{Attack::Machinegun,Attack::Special,Attack::Finisher},{420,720,1050}},
  {85,0x0163,{Attack::Beam,Attack::Special,Attack::Finisher},{630,470,1260}},
  {90,0x0a1d,{Attack::Special,Attack::Strongest,Attack::Finisher},{360,540,900}},
  {95,0x081d,{Attack::Strongest,Attack::Special,Attack::Finisher},{760,500,1140}},
  {100,0x022c,{Attack::Special,Attack::Machinegun,Attack::Finisher},{390,590,1020}},
 };
 for(const auto&drill:kAdditionalBossDrills)if(drill.stage==stage&&drill.key==key)return &drill;
 for(const auto&drill:drills)if(drill.stage==stage&&drill.key==key)return &drill;
 return nullptr;
}
}
