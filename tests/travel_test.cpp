#include <cassert>
#include <cstdio>
#include <cstdlib>
#include "../runtime/Travel.h"
#include "../runtime/Landing.h"
using namespace chaos::nav;
static bool groundScene(Phase p){return p==Phase::Ground||p==Phase::Arrival||p==Phase::Board;}
// 動きの単調さ: 航行の画面で動くものが、どんなフレーム間隔でも戻らない・揺れない・飛ばない（利用者の指摘「進んだり戻ったり」）
static void motion(uint16_t from,uint16_t to,uint32_t seed,int mode){Save s=initial(from);s.currentStage=from;seal(s);Journey j;assert(j.begin(s,to,100));
 Pose last=j.pose();Phase lastPhase=j.phase();int flashes=0;uint32_t lastElapsed=0,rnd=seed;int steps=0;
 assert(last.overall==0&&last.clock==0&&last.drive==0&&last.route==0&&last.stars==0&&last.road==0);
 while(j.active()&&steps<100000){rnd=rnd*1103515245u+12345u;uint32_t dt=mode==0?16:mode==1?33:mode==2?1+(rnd>>16)%120:(steps%50==49?5000:16);j.update(dt);steps++;
  const Pose p=j.pose();const Phase ph=j.phase();const uint32_t step=j.elapsed()-lastElapsed;lastElapsed=j.elapsed();
  assert(step<=1000); // 長い停止（タブの裏）でも 1 回に 1 秒より先へ飛ばない
  assert(p.overall>=last.overall&&p.clock>=last.clock&&p.stars>=last.stars&&p.road>=last.road&&p.route>=last.route);
  // 1 回の更新で動く量は進んだ時間に見合う（緩急の最大の傾きは 1.5 倍）
  assert(int(p.route)-last.route<=step*1500/1800+2);assert(p.stars-last.stars<=step*1000/1600+2);assert(p.road-last.road<=step*1500/1000+2);
  if(groundScene(ph)&&groundScene(lastPhase))assert(p.drive>=last.drive); // 地上の場面の中で基地は後ろへ戻らない
  if(ph==lastPhase&&ph!=Phase::Ground&&ph!=Phase::Arrival)assert(p.craft>=last.craft);
  assert(p.ship!=3&&p.ship!=4&&p.ship<8);assert(ph==Phase::Jump||p.glow==0); // 船を泡の絵へ入れ替えない・光は跳躍の間だけ
  if(p.glow&&!last.glow)flashes++;
  last=p;lastPhase=ph;}
 assert(flashes<=1); // 光は跳躍の瞬間に 1 回だけ
 assert(j.arrived()&&s.currentStage==to);const Pose end=j.pose();assert(end.overall==1000&&end.drive==1000&&end.clock==j.total());
 if(planets[planetOf(from)].star!=planets[planetOf(to)].star||planetOf(from)!=planetOf(to))assert(end.route==1000&&end.stars>0);}
// フレーム間隔によらず、同じ経過時間なら同じ絵（描画とカーネルの時計がずれない）
static void sameAtSameTime(uint16_t from,uint16_t to){Save a=initial(from),b=initial(from);a.currentStage=b.currentStage=from;seal(a);seal(b);Journey x,y;assert(x.begin(a,to,100)&&y.begin(b,to,100));
 uint32_t t=0,rnd=7;while(x.active()){rnd=rnd*1103515245u+12345u;uint32_t dt=1+(rnd>>16)%90;x.update(dt);for(uint32_t k=0;k<dt;k++)y.update(1);t+=dt;
  if(!x.active())break;
  const Pose p=x.pose(),q=y.pose();assert(x.elapsed()==t&&y.elapsed()==t&&p.overall==q.overall&&p.route==q.route&&p.craft==q.craft&&p.drive==q.drive&&p.stars==q.stars&&p.road==q.road&&p.clock==q.clock);}}
// タップで飛ばす決まり: 読み込み中は無視（終わるまで待つ）・着地の前なら着地の始まりまで・着いていれば何もしない
static void tapRules(){using chaos::nav::TapAction;using chaos::nav::tapAction;
 assert(tapAction(false,false,false)==TapAction::None);assert(tapAction(true,true,true)==TapAction::Wait&&tapAction(true,true,false)==TapAction::Wait);
 assert(tapAction(true,false,true)==TapAction::None&&tapAction(true,false,false)==TapAction::Skip);
 Save s=initial(1);Journey j;assert(j.begin(s,41,100));const Landing l=landingOf(j);assert(l.valid()&&j.elapsed()<l.start);
 bool open=true,loading=false,ready=false;int tapSkips=0;
 for(int i=0;i<3;i++)if(tapAction(open,loading,ready)==TapAction::Skip){skipToLanding(j,l);ready=true;tapSkips++;} // 連打しても飛ばすのは 1 回
 assert(tapSkips==1&&j.elapsed()>=l.start&&j.active());
 loading=true;const uint32_t at=j.elapsed();assert(tapAction(open,loading,ready)==TapAction::Wait&&j.elapsed()==at); // 読み込み中のタップは何も動かさない
 loading=false;j.skip();assert(j.arrived());} // 読み込みが終われば到着
int main(){tapRules();Save s=initial();assert(valid(s));Journey j;assert(!j.begin(s,101,100)&&!j.begin(s,2,1));assert(j.begin(s,2,100));assert(j.phase()==Phase::Ground);assert(!j.begin(s,3,100));j.cancel();assert(s.currentStage==1&&!j.arrived());assert(j.begin(s,21,100));bool dock=false,jump=false,board=false;for(int i=0;i<300&&j.active();i++){dock|=j.phase()==Phase::Dock;jump|=j.phase()==Phase::Jump;board|=j.phase()==Phase::Board;j.update(100);}assert(j.arrived()&&s.currentStage==21&&valid(s));assert(dock&&jump&&board);assert(j.begin(s,31,100));j.skip();assert(s.currentStage==31&&j.pose().overall==1000&&j.pose().route==1000);assert(j.begin(s,41,100));jump=false;for(int i=0;i<200&&j.active();i++){jump|=j.phase()==Phase::Jump;j.update(100);}assert(!jump&&s.currentStage==41);s.bases[0]=8;seal(s);assert(!valid(s));auto corrupt=initial();corrupt.currentStage=99;assert(!valid(corrupt));for(int stage=1;stage<=100;stage++)assert(planetOf(stage)<8);
 assert(ease(0)==0&&ease(500)==500&&ease(1000)==1000&&ease(2000)==1000);for(uint32_t x=1;x<=1000;x++)assert(ease(x)>=ease(x-1)&&ease(x)<=1000); // 緩急は単調・行き過ぎない
 assert(ease(50)<20&&ease(950)>980); // 動き出しと止まりぎわは緩やか
 const uint16_t routes[][2]={{1,1},{1,2},{40,41},{20,21},{55,71},{71,1}};
 for(auto&r:routes)for(int mode=0;mode<4;mode++){motion(r[0],r[1],uint32_t(mode*31+r[1]),mode);}
 for(auto&r:routes)sameAtSameTime(r[0],r[1]);
 puts("Travel tests passed: locked stages, cancel, docking, interstellar jump, local cruise, arrival persistence, CRC, local bases, monotonic motion at any frame interval");}
