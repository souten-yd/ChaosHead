// Play.h（連勝・評価・初登場・合図）のホスト試験。目的: ブラウザと CoreS3 が共有する決まりの境界を固定する。
#include <cassert>
#include <cstdio>
#include "../runtime/Play.h"
using namespace chaos;using namespace chaos::play;
int main(){
 // 初登場: 作戦 1 は常に初登場、同じ勢力の再登場は false、kStages と全件で一致。
 assert(firstAppearance(1));assert(!firstAppearance(0)&&!firstAppearance(101));
 int firsts=0;for(uint16_t s=1;s<=kStageCount;s++){bool seen=false;for(uint16_t i=0;i+1<s;i++)seen|=kStages[i].faction==kStages[s-1].faction;assert(firstAppearance(s)==!seen);firsts+=firstAppearance(s);}
 assert(firsts>=1&&firsts<=12);assert(!firstAppearance(100));
 // 初回突破
 assert(firstClear(5,5)&&!firstClear(4,5)&&!firstClear(100,100));
 // 連勝
 Streak st;st.record(true,false);st.record(true,false);assert(st.wins==2);st.record(true,true);assert(st.wins==2);st.record(false,true);assert(st.wins==2);
 st.abandon(true);assert(st.wins==2);st.abandon(false);assert(st.wins==0);st.record(true,false);st.record(false,false);assert(st.wins==0);
 // 評価の境界
 assert(grade(false,1000,1000,10,0)==0);
 assert(grade(true,700,1000,20,7)=='S');assert(grade(true,699,1000,20,7)=='A');assert(grade(true,700,1000,20,8)=='A');
 assert(grade(true,400,1000,20,12)=='A');assert(grade(true,399,1000,20,12)=='B');assert(grade(true,400,1000,20,13)=='B');
 assert(grade(true,1,1000,0,0)=='B');assert(grade(true,1000,1000,0,0)=='S');assert(grade(true,10,0,0,0)==0);
 // 改造可否
 SaveData s=defaultSave();s.credits=0;assert(!canUpgrade(s));s.credits=60;assert(canUpgrade(s));
 // 合図: ボス作戦（5）で順に立ち、一度だけ。
 Combat c;SaveData sv=defaultSave();assert(c.start(sv,kStages[4],1));BattleCues q;q.start();assert(q.poll(c)==0);
 float base=float(c.stage.baseHp),boss=c.stage.bossPercent;assert(boss>0);
 c.enemyHp=base*(boss+9)/100.f;assert(q.poll(c)==BossSoon);assert(q.poll(c)==0);
 c.enemyHp=base*(boss+11)/100.f;q.start();assert(q.poll(c)==0);
 c.enemyHp=base*boss/100.f;q.start();assert(q.poll(c)==0);  // 既に出現
 c.enemyHp=base*.2f;assert(q.poll(c)==Finish);assert(q.poll(c)==0);
 c.ownHp=c.ownMaxHp*.3f;assert(q.poll(c)==Danger);assert(q.poll(c)==0);
 // 通常作戦（1）は BossSoon が出ない。
 assert(c.start(sv,kStages[0],1));q.start();c.enemyHp=c.stage.baseHp*.7f;assert(q.poll(c)==0);c.enemyHp=c.stage.baseHp*.1f;c.ownHp=c.ownMaxHp*.34f;assert(q.poll(c)==(Finish|Danger));
 c.done=true;q.start();assert(q.poll(c)==0);
 assert(factionShort(7)[0]=='I');
 puts("play tests passed");return 0;}
