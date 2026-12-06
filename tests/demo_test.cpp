// 20 分デモの決まり（runtime/Demo.h・runtime/demo/*.h）の試験。CoreS3 とブラウザが同じものを使うので、ここで一度だけ確かめる。
// 目的: デモは止まらずに序章→全作戦→終幕まで進む。戦闘は決めた尺で大型機が出て勝ちで閉じる（通常の戦闘の処理のまま）。
//       抜粋の台詞は全部 CoreS3 の表にあり、話す人は全員立ち絵の表を持つ。デッキは味方 5 勢力。
// 組み方: g++ -std=c++17 -DCHAOS_DEMO tests/demo_test.cpp
#include <cassert>
#include <cstdio>
#include <cstring>
#include "../runtime/Demo.h"
#include "../runtime/generated/Stages.h"
#include "../runtime/Campaign.h"
#include "../runtime/demo/StoryData.h"
#include "../runtime/demo/StoryPortraits.h"
using namespace chaos;
int main(){
 // 流れ: はじめから＝タイトルコール→序章→作戦を順に→終幕→終わり。途中の作戦から始めると作戦から
 demo::Run run;assert(run.phase()==demo::Phase::Menu);
 run.begin(0);assert(run.phase()==demo::Phase::TitleCall);run.prologueDone();assert(run.phase()==demo::Phase::TitleCall);
 run.titleCallDone();assert(run.phase()==demo::Phase::Prologue);run.prologueDone();assert(run.phase()==demo::Phase::Sortie&&run.step()==0);
 for(int i=1;i<demo::kStepCount;i++){run.stepDone();assert(run.phase()==demo::Phase::Sortie&&run.step()==i);}
 run.stepDone();assert(run.phase()==demo::Phase::Finale);run.stepDone();assert(run.phase()==demo::Phase::Finale);run.finaleDone();assert(run.phase()==demo::Phase::End);
 run.begin(3);assert(run.phase()==demo::Phase::Sortie&&run.step()==3);run.begin(200);assert(run.phase()==demo::Phase::TitleCall&&run.step()==0);
 // 各作戦: 物語つき（公開）・章の最後（章の終わりが出る）・大型機のある作戦で、会話の場面が表にある
 SaveData saved=defaultSave();saved.baseLevel=4;saved.fortressLevels[saved.fortress]=4;for(int i=0;i<10;i++){saved.armor[i]=saved.weaponLevel[i]=saved.frame[i]=3;saved.deck[i]=demo::deck[i];saved.weapon[i]=255;}sealSave(saved);
 bool factions[12]{};for(int i=0;i<10;i++){int n=unitIndex(demo::deck[i]);assert(n>=0&&!kUnits[n].side);factions[kUnits[n].faction]=true;}
 for(int i=0;i<demo::kStepCount;i++){const auto&s=demo::steps[i];assert(story::released(s.stage)&&story::closesChapter(s.stage));assert(story::find((s.stage-1)*8+0)&&story::find((s.stage-1)*8+4));
  assert(s.bossAtMs<s.holdMs&&s.holdMs<=s.endAtMs);
  // 戦闘の尺: 会話の間は進まない経過時間で、bossAtMs の後に大型機が出て、endAtMs で勝ちで閉じる
  Combat c;assert(c.start(saved,kStages[s.stage-1],uint32_t(7+i)));c.autoMode=true;c.energy=9999;bool boss=false;uint32_t bossAt=0;
  while(!c.done&&c.elapsed<s.endAtMs+5000){demo::pace(c,s);c.update(33);Event e;while(c.popEvent(e))if(e.type==EventType::Boss&&!boss){boss=true;bossAt=c.elapsed;}}
  if(!(c.done&&c.won&&c.elapsed>=s.holdMs))fprintf(stderr,"FAIL step %d done %d won %d elapsed %u own %.0f enemy %.0f\n",i,c.done,c.won,unsigned(c.elapsed),c.ownHp,c.enemyHp);
  assert(c.done&&c.won&&c.elapsed>=s.holdMs);assert(!kStages[s.stage-1].bossPercent||(boss&&bossAt>=s.bossAtMs&&bossAt<=s.bossAtMs+1000));
  printf("step %d stage %u faction %u boss %d at %u ms, closed at %u ms\n",i,unsigned(s.stage),unsigned(kStages[s.stage-1].faction),boss,unsigned(bossAt),unsigned(c.elapsed));
  factions[kStages[s.stage-1].faction]=true;}
 int covered=0;for(bool f:factions)covered+=f;assert(covered==12);  // 味方 5（デッキ）＋敵 7（作戦）＝ 12 勢力
 // 台詞: 序章（800）と終幕（801）があり、話す人は全員、立ち絵の表に 160x160 の絵を持つ
 assert(story::find(800)&&story::find(801)&&story::find(801)->trigger==story::Trigger::Ending);
 size_t lines=0;for(const auto&sc:story::scenes){for(size_t i=0;i<sc.count;i++){const auto&l=sc.lines[i];assert(l.speaker<story::kCharacterCount);assert(story::portraitAsset(story::portraitKey(l.speaker,l.expression)).bytes==51200);lines++;}}
 // 声: 表にある声は全部、場面と行が存在する（無い行は文字だけで進む）
 for(const auto&v:demo::voices){if(!v.path)continue;const auto*sc=story::find(v.scene);assert(sc&&v.line<sc->count&&v.bytes>44&&v.ms>0&&!strncmp(v.path,"/ChaosHead/demo/voice/",22));}
 printf("DEMO tests passed: %u steps, %zu lines, 12 factions, every speaker has a portrait\n",unsigned(demo::kStepCount),lines);
}
