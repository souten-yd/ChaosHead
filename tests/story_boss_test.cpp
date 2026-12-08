#include <cassert>
#include <cstdio>
#include <initializer_list>
#include "../runtime/Combat.h"
using namespace chaos;
Fighter*charon(Combat&c){for(auto&u:c.units)if(u.used&&u.catalogIndex==kCharonIndex)return &u;return nullptr;}
int main(){SaveData saved=defaultSave();saved.baseLevel=4;saved.fortressLevels[saved.fortress]=4;for(int i=0;i<10;i++)saved.armor[i]=saved.weaponLevel[i]=saved.frame[i]=3;sealSave(saved);Combat c;
 assert(c.start(saved,kStages[67],1));assert(!c.spawn(kCharonKey,true));assert(!charon(c));
 c.storyMode=true;assert(c.spawn(kCharonKey,true));auto*b=charon(c);assert(b);int slot=int(b-c.units);auto generation=b->generation;b->hp=5;c.energy=9999;assert(c.activate(BaseAbility::Artillery));assert(b->animation.state==AnimState::Retreat&&b->hp>0);assert(!c.resolve({int16_t(slot),generation}));assert(c.stats.bossKills==0);Event e;int exits=0;while(c.popEvent(e))if(e.type==EventType::Retreat)exits++;assert(exits==1);for(int i=0;i<9;i++)c.update(100);assert(b->used);c.update(100);assert(!b->used);assert(!c.claimReward(saved));
 assert(c.start(saved,kStages[84],2));c.storyMode=true;c.enemyHp=c.stage.baseHp*.4f;c.update(1);assert(charon(c));int bosses=0;for(auto&u:c.units)if(u.used&&u.boss)bosses++;assert(bosses==1);for(int i=0;i<200;i++)c.update(100);int special=0;for(auto&u:c.units)if(u.used&&u.catalogIndex==kCharonIndex)special++;assert(special==1);
 assert(c.start(saved,kStages[99],3));c.storyMode=true;c.enemyHp=c.stage.baseHp*.4f;c.update(1);b=charon(c);assert(b);c.enemyHp=0;c.update(1);assert(!c.done);b->hp=5;c.energy=9999;assert(c.activate(BaseAbility::Artillery));assert(b->animation.state==AnimState::Death);c.update(1);assert(c.done&&c.won);int credits=saved.credits;assert(c.claimReward(saved));assert(saved.credits>credits);credits=saved.credits;assert(!c.claimReward(saved)&&saved.credits==credits);assert(c.stats.bossKills==1);
 // The practice rotation fires through the existing combat handlers, and a fresh
 // campaign battle with the same stage and ID resets to its original attack.
 for(uint16_t stageId:{10,20,25,30,35,40,45,75,85,90,95,100}){
  const auto&stage=kStages[stageId-1];
  const auto layout=drillFormation(stage);
  const auto*drill=bossDrill(stageId,layout.bossKey);
  assert(drill&&drillStage(stageId)==stageId);
  assert(c.start(saved,layout,4,true));
  c.enemyHp=layout.baseHp*.4f;
  c.update(1);
  assert(c.units[0].used&&c.units[0].boss&&combatUnit(c.units[0].catalogIndex).key==layout.bossKey);
  assert(c.spawn(saved.deck[0]));
  auto&boss=c.units[0];
  auto&target=c.units[1];
  assert(boss.attack==uint8_t(drill->sequence[0]));
  boss.x=220;
  target.x=202;
  target.hp=target.maxHp=1000000;
  target.cooldown=60000;
  uint8_t observed[3]{};
  size_t count=0;
  for(int step=0;step<100&&count<3;step++){
   c.update(50);
   while(c.popEvent(e))if(e.type==EventType::Attack&&e.key==layout.bossKey&&count<3)observed[count++]=e.attack;
  }
  assert(count==3&&target.hp<target.maxHp);
  for(size_t i=0;i<3;i++)assert(observed[i]==uint8_t(drill->sequence[i]));
  assert(c.start(saved,stage,4));
  assert(c.spawn(stage.bossKey,true));
  assert(c.units[0].attack==uint8_t(Attack::Finisher));
 }
 assert(drillStage(0)==5&&drillStage(1)==5&&drillStage(101)==5);
 puts("CHARON tests passed: opt-in only, real damage/retreat, locked-target invalidation, delayed pool return, one replacement boss, final defeat and reward once");
}
