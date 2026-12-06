#pragma once
// 遊びの手触りの共通の決まり（ブラウザの WebAssembly と CoreS3 が同じものを使う）。
// セーブの形は変えない。連勝・合図の状態は保存しない（電源・再読み込みで初期化）。Combat の論理は読むだけ。
#include "Combat.h"
#include "Progression.h"
namespace chaos { namespace play {
// 合図の閾値（%）。ここ 1 か所だけで決める。
constexpr int kBossSoonMargin=10,kDangerOwnPercent=35,kFinishEnemyPercent=25;
// その作戦の敵勢力が、それより前の作戦に一度も出ていなければ true（kStages から決まる）。
inline bool firstAppearance(uint16_t stage){
 if(stage<1||stage>kStageCount)return false;
 uint8_t f=kStages[stage-1].faction;
 for(uint16_t i=0;i+1<stage;i++)if(kStages[i].faction==f)return false;
 return true;}
// 初回突破: 解放済みの最前線の作戦（まだ勝ったことがない）に勝った。unlockedBefore は出撃した時点の save.unlocked。
inline bool firstClear(uint16_t stage,uint16_t unlockedBefore){return stage==unlockedBefore&&stage<kStageCount;}
// 連勝。勝ち→+1、負け・撤退→0。演習は数えない。
struct Streak{
 uint16_t wins=0;
 void record(bool won,bool practice){if(practice)return;if(won){if(wins<9999)wins++;}else wins=0;}
 void abandon(bool practice){if(!practice)wins=0;}
};
// 評価（勝った戦いのみ）。0=なし、'S'・'A'・'B'。
// 自軍要塞の残り HP 比率と、出撃した機のうち失った割合で決める。
constexpr int kGradeSHp=70,kGradeSLoss=35,kGradeAHp=40,kGradeALoss=60;  // %
inline uint8_t grade(bool won,float ownHp,float ownMaxHp,uint32_t deployed,uint32_t lost){
 if(!won||ownMaxHp<=0)return 0;
 int hp=int(ownHp*100.f/ownMaxHp),loss=deployed?int(uint64_t(lost)*100/deployed):0;
 if(hp>=kGradeSHp&&loss<=kGradeSLoss)return 'S';
 if(hp>=kGradeAHp&&loss<=kGradeALoss)return 'A';
 return 'B';}
// クレジットで買える改造が 1 つでもあるか（要塞・外観技術・10 枠の武器/装甲/フレーム）。
inline bool canUpgrade(const SaveData&s){
 int p=upgradePrice(s,0);if(p&&s.credits>=p)return true;
 for(int c=4;c<7;c++){p=upgradePrice(s,c);if(p&&s.credits>=p)return true;}
 for(int c=1;c<=3;c++)for(size_t i=0;i<kDeckSize;i++){p=upgradePrice(s,c,i);if(p&&s.credits>=p)return true;}
 return false;}
// 戦闘中に一度だけ出す合図。start で初期化、毎 tick 後に poll して新しく立った合図（ビット）を返す。
enum Cue:uint8_t{BossSoon=1,Danger=2,Finish=4};
struct BattleCues{
 uint8_t fired=0;
 void start(){fired=0;}
 uint8_t poll(const Combat&c){
  uint8_t now=0;if(c.done)return 0;
  const StageConfig&st=c.stage;
  // 敵拠点 HP は整数の %（比の掛け算）で比べ、Combat のボス出現判定（enemyHp*100<=baseHp*bossPercent）と同じ向きにする。
  float e100=c.enemyHp*100.f,base=float(st.baseHp);
  if(st.bossPercent&&e100>base*st.bossPercent&&e100<=base*(st.bossPercent+kBossSoonMargin))now|=BossSoon;
  if(c.ownHp>0&&c.ownHp*100.f<c.ownMaxHp*kDangerOwnPercent)now|=Danger;
  if(c.enemyHp>0&&e100<base*kFinishEnemyPercent)now|=Finish;
  uint8_t fresh=now&uint8_t(~fired);fired|=now;return fresh;}
};
// CoreS3 の banner 用（ASCII のみ）。勢力 0..11 の短い名前。
inline const char*factionShort(uint8_t f){static const char*n[]={"HUMAN ALLY","HUMAN FOE","WILDLIFE","PRISM","ORBIT","VERDANT","HYBRID","IRON","CRYSTAL","ABYSS","SWARM","NULL"};return f<12?n[f]:"UNKNOWN";}
}}
