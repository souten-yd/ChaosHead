#pragma once
#include "Types.h"
#include "Galaxy.h"
namespace chaos { namespace nav {
enum class Phase:uint8_t {Idle,Ground,Launch,Dock,Depart,Cruise,Jump,Approach,Undock,Descent,Board,Arrival};
#pragma pack(push,1)
struct Save{char magic[4];uint16_t version,currentStage;uint8_t bases[8];uint32_t crc;};
#pragma pack(pop)
inline void seal(Save&s){s.magic[0]='C';s.magic[1]='H';s.magic[2]='V';s.magic[3]='1';s.version=1;s.crc=crc32(&s,offsetof(Save,crc));}
inline Save initial(uint16_t stage=1){Save s{};s.currentStage=clampi(stage,1,100);for(int i=0;i<8;i++)s.bases[i]=planets[i].base;seal(s);return s;}
inline bool valid(const Save&s){if(s.magic[0]!='C'||s.magic[1]!='H'||s.magic[2]!='V'||s.magic[3]!='1'||s.version!=1||s.currentStage<1||s.currentStage>100||s.crc!=crc32(&s,offsetof(Save,crc)))return false;for(int i=0;i<8;i++)if(!baseAllowed(i,s.bases[i]))return false;return true;}
struct Leg{Phase phase;uint16_t duration;};
class Journey{
 Leg legs_[12]{};uint8_t count_=0,index_=0;uint32_t age_=0;uint16_t from_=1,to_=1;Save*save_=nullptr;bool active_=false,arrived_=false;
 void add(Phase phase,uint16_t ms){if(count_<12)legs_[count_++]={phase,ms};}
 void arrive(){active_=false;arrived_=true;save_->currentStage=to_;seal(*save_);}
public:
 bool begin(Save&save,uint16_t target,uint16_t unlocked){if(active_||!valid(save)||target<1||target>100||target>unlocked)return false;save_=&save;from_=save.currentStage;to_=target;count_=index_=0;age_=0;active_=true;arrived_=false;
  if(planetOf(from_)==planetOf(to_)){add(Phase::Ground,2200);add(Phase::Arrival,500);}
  else{add(Phase::Ground,900);add(Phase::Launch,1000);add(Phase::Dock,900);add(Phase::Depart,700);add(Phase::Cruise,1800);if(planets[planetOf(from_)].star!=planets[planetOf(to_)].star)add(Phase::Jump,1600);add(Phase::Approach,900);add(Phase::Undock,900);add(Phase::Descent,1100);add(Phase::Board,1000);add(Phase::Ground,1400);add(Phase::Arrival,500);}return true;}
 void update(uint32_t dt){if(!active_)return;if(dt>1000)dt=1000;age_+=dt;while(active_&&age_>=legs_[index_].duration){age_-=legs_[index_].duration;if(++index_>=count_)arrive();}}
 void skip(){if(active_)arrive();}
 void cancel(){active_=arrived_=false;age_=0;}
 bool active()const{return active_;}bool arrived()const{return arrived_;}uint16_t from()const{return from_;}uint16_t target()const{return to_;}Phase phase()const{return active_?legs_[index_].phase:arrived_?Phase::Arrival:Phase::Idle;}
 uint32_t age()const{return age_;}uint16_t progress()const{return active_?uint16_t(age_*1000/legs_[index_].duration):arrived_?1000:0;}uint8_t legIndex()const{return index_;}uint8_t legCount()const{return count_;}
};
}}
