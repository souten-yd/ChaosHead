#include <cassert>
#include <cstdio>
#include "../runtime/Combat.h"
using namespace chaos;
Fighter*charon(Combat&c){for(auto&u:c.units)if(u.used&&u.catalogIndex==kCharonIndex)return &u;return nullptr;}
int main(){SaveData saved=defaultSave();saved.baseLevel=4;saved.fortressLevels[saved.fortress]=4;for(int i=0;i<10;i++)saved.armor[i]=saved.weaponLevel[i]=saved.frame[i]=3;sealSave(saved);Combat c;
 assert(c.start(saved,kStages[67],1));assert(!c.spawn(kCharonKey,true));assert(!charon(c));
 c.storyMode=true;assert(c.spawn(kCharonKey,true));auto*b=charon(c);assert(b);int slot=int(b-c.units);auto generation=b->generation;b->hp=5;c.energy=9999;assert(c.activate(BaseAbility::Artillery));assert(b->animation.state==AnimState::Retreat&&b->hp>0);assert(!c.resolve({int16_t(slot),generation}));assert(c.stats.bossKills==0);Event e;int exits=0;while(c.popEvent(e))if(e.type==EventType::Retreat)exits++;assert(exits==1);for(int i=0;i<9;i++)c.update(100);assert(b->used);c.update(100);assert(!b->used);assert(!c.claimReward(saved));
 assert(c.start(saved,kStages[84],2));c.storyMode=true;c.enemyHp=c.stage.baseHp*.4f;c.update(1);assert(charon(c));int bosses=0;for(auto&u:c.units)if(u.used&&u.boss)bosses++;assert(bosses==1);for(int i=0;i<200;i++)c.update(100);int special=0;for(auto&u:c.units)if(u.used&&u.catalogIndex==kCharonIndex)special++;assert(special==1);
 assert(c.start(saved,kStages[99],3));c.storyMode=true;c.enemyHp=c.stage.baseHp*.4f;c.update(1);b=charon(c);assert(b);c.enemyHp=0;c.update(1);assert(!c.done);b->hp=5;c.energy=9999;assert(c.activate(BaseAbility::Artillery));assert(b->animation.state==AnimState::Death);c.update(1);assert(c.done&&c.won);int credits=saved.credits;assert(c.claimReward(saved));assert(saved.credits>credits);credits=saved.credits;assert(!c.claimReward(saved)&&saved.credits==credits);assert(c.stats.bossKills==1);
 puts("CHARON tests passed: opt-in only, real damage/retreat, locked-target invalidation, delayed pool return, one replacement boss, final defeat and reward once");
}
