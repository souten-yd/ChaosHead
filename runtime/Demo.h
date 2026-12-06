#pragma once
// 20 分デモの流れ（CoreS3 とブラウザの WebAssembly が同じものを使う。CHAOS_DEMO のビルドだけが読む）。
// 中身（どの作戦・どの行・どの曲）は story/demo/build_demo.py が runtime/demo/DemoData.h に生成する。ここには書かない。
// 保存は一切しない（デモは本編のセーブを読むだけ・書かない）。
#include "Combat.h"
#include "demo/DemoData.h"
namespace chaos { namespace demo {
// Menu（デモの扉）→ TitleCall → Prologue（序章の会話）→ Sortie（作戦を順に: 章の扉→航行→会話と戦闘→章の終わり）→ Finale（終幕の会話）→ End
enum class Phase:uint8_t {Menu,TitleCall,Prologue,Sortie,Finale,End};
class Run {
 Phase phase_=Phase::Menu;uint8_t step_=0;
public:
 Phase phase()const{return phase_;}
 uint8_t step()const{return step_;}
 const Step&current()const{return steps[step_<kStepCount?step_:kStepCount-1];}
 // from=0 ははじめから（タイトルコールから）。1 以上は その作戦から（章を選んで始める）
 void begin(uint8_t from=0){if(from>=kStepCount)from=0;step_=from;phase_=from?Phase::Sortie:Phase::TitleCall;}
 void titleCallDone(){if(phase_==Phase::TitleCall)phase_=Phase::Prologue;}
 void prologueDone(){if(phase_==Phase::Prologue){phase_=Phase::Sortie;step_=0;}}
 // 作戦が終わった（勝ち負けによらず次へ。デモは止まらない）
 void stepDone(){if(phase_!=Phase::Sortie)return;if(step_+1>=kStepCount)phase_=Phase::Finale;else step_++;}
 void finaleDone(){if(phase_==Phase::Finale)phase_=Phase::End;}
 void menu(){phase_=Phase::Menu;}
};
// 戦闘の尺: 大型機は bossAtMs（戦闘の経過、会話の間は進まない）までに出し、endAtMs で作戦を勝ちで閉じる。
// 敵の基地の耐久を下げるだけ（大型機の出現と勝ちの判定は Combat の通常の処理）。
inline void pace(Combat&b,const Step&s){
 if(b.done)return;
 if(b.stage.bossPercent&&b.elapsed>=s.bossAtMs){float threshold=float(b.stage.baseHp)*b.stage.bossPercent/100.f;if(b.enemyHp>threshold)b.enemyHp=threshold;}
 if(b.elapsed>=s.endAtMs)b.enemyHp=0;
}
// 台詞の声（無ければ nullptr。声の無い行は今までどおり文字だけ）
inline const Voice*voice(uint16_t scene,uint16_t line){return voiceFor(scene,line);}
}}
