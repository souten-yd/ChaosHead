// 戦闘の前の読み込みの進み具合（runtime/LoadProgress.h）と、航行の着地の区間（runtime/Landing.h）の試験。
// 目的:
//  (1) 配分: 段ごとの見積り（Plan）が 100 作戦すべてで妥当（合計 > 0・台帳が無ければ絵と音は 0・SD が無ければ全部 0）。
//  (2) 進み具合: Meter は戻らない・段の分を越えない・見積りより少なくても多くても finish() までは 999‰ 以下・finish() で必ず 1000‰。
//  (3) 間引き: Pacer は 80ms 未満・2% 未満では描かない。描き直しの合計は読み込みそのものの時間の 1 割以内
//      （1 枚の時間が途中で伸びても、越えるのはその 1 枚の伸びた分まで）。
//  (4) 着地: 着地の始まりは旅の終わりの地上の走りの頭（同じ惑星の中は旅の半分）。時間で進める側は着地の始まりを越えない。
//      進み具合 0→1000 で要塞（drive）は戻らずに終点へ進み、その間は到着しない（航行の保存に触らない）。
//      読み込みが終わったら（1000‰）着地の絵になり、旅程を終わらせると到着が保存される。
// 根拠: 2026-12-07 の依頼「ロードの表示が出ている間も移動画面を表示し、ロードの割合に応じて要塞が移動する」
//      「描き直しは間引く・ロード時間が増えるなら 1 割以内」「読み込みの順番や中身は変えない」。
// 重複の確認: tests/travel_test.cpp は時間で進む航行（Travel.h）だけを見る。読み込みで進める区間と配分はここだけ。
#include <cassert>
#include <cstdio>
#include <initializer_list>
#include "../runtime/Progression.h"
#include "../runtime/generated/Stages.h"
#include "../runtime/LoadProgress.h"
#include "../runtime/Landing.h"
using namespace chaos;
using load::Step;
static uint32_t rnd=12345;static uint32_t next(){rnd=rnd*1103515245u+12345u;return rnd>>16;}
static void plans(){
 SaveData s=defaultSave();uint32_t sum[load::kSteps]{},all=0;
 for(uint16_t id=1;id<=100;id++){const StageConfig&c=kStages[id-1];assert(c.id==id);
  for(bool opening:{false,true}){const load::Plan p=load::plan(s,c,true,opening,true,true);assert(p.total()>0);
   assert(p.bytes[size_t(Step::Story)]<=story::kStoryCacheLimit);                       // 物語の絵は置き場の上限まで（story_assets_budget_test と同じ枠）
   assert(p.bytes[size_t(Step::Images)]>=load::kBackgroundBytes&&p.bytes[size_t(Step::Images)]<=4u*1024*1024); // 絵の置き場（Storage の 4MiB）に収まる見積り
   assert(p.bytes[size_t(Step::FactionArt)]<=9*kFactionPoseBytes&&p.bytes[size_t(Step::Audio)]==load::kSfxBytes);
   if(!opening){for(size_t i=0;i<load::kSteps;i++)sum[i]+=p.bytes[i];all+=p.total();}}
  const load::Plan off=load::plan(s,c,false,false,true,true);assert(off.bytes[size_t(Step::Story)]==0&&off.total()>0);   // 物語なし
  const load::Plan bare=load::plan(s,c,true,false,true,false);assert(bare.bytes[size_t(Step::Images)]==0&&bare.bytes[size_t(Step::Audio)]==0); // 台帳なし
  assert(load::plan(s,c,true,true,false,false).total()==0);}                                                              // SD なし
 SaveData arc=s;arc.deck[0]=kArcIndexKey;arc.weapon[0]=255;assert(load::arcIndexNeeded(arc)&&load::plan(arc,kStages[0],false,false,true,true).bytes[size_t(Step::ArcIndex)]==kArcIndexBytes);
 arc.weapon[0]=2;assert(!load::arcIndexNeeded(arc));
 assert(load::fortressParts(0)==2&&load::fortressParts(4)==10);
 std::printf("share of the load by step, 100 stages, story on (permille): story %u / images %u / arc %u / faction art %u / audio %u\n",
  unsigned(uint64_t(sum[0])*1000/all),unsigned(uint64_t(sum[1])*1000/all),unsigned(uint64_t(sum[2])*1000/all),unsigned(uint64_t(sum[3])*1000/all),unsigned(uint64_t(sum[4])*1000/all));}
static void meter(){
 load::Plan p;p.bytes[0]=1000;p.bytes[1]=3000;p.bytes[2]=0;p.bytes[3]=2000;p.bytes[4]=4000;load::Meter m;m.begin(p);assert(m.permille()==0);
 m.enter(Step::Story);m.add(500);assert(m.permille()==50);m.add(5000);assert(m.permille()==100);   // 見積りより多く読んでも段の分まで
 m.enter(Step::Images);m.add(300);assert(m.permille()==130);                                        // 見積りより少なく終わる
 m.enter(Step::ArcIndex);assert(m.permille()==400);m.add(999);assert(m.permille()==400);            // 段の頭で追い付く・0 の段は足しても進まない
 m.enter(Step::FactionArt);m.add(2000);assert(m.permille()==600);
 m.enter(Step::Audio);m.add(4000);assert(m.permille()==999&&!m.finished());                          // 全部読んでも finish までは 999
 m.finish();assert(m.permille()==1000&&m.finished());
 m.begin(load::Plan{});m.enter(Step::Story);m.add(10);assert(m.permille()==0);m.finish();assert(m.permille()==1000); // 読む物が無くても終われば 100%
 for(int round=0;round<200;round++){load::Plan q;for(auto&b:q.bytes)b=next()%3?next()*37%2000000:0;m.begin(q);uint16_t last=0;
  for(size_t i=0;i<load::kSteps;i++){m.enter(Step(i));assert(m.permille()>=last);last=m.permille();for(int k=int(next()%30);k>0;k--){m.add(next()*5);assert(m.permille()>=last&&m.permille()<=999);last=m.permille();}}
  m.finish();assert(m.permille()==1000);}}
// 読み込みを真似る: 1 個読む（readUs）たびに進み具合を知らせ、描いたら paintCost だけ時計が進む
static void pace(uint32_t files,uint32_t readUs,uint32_t paintCost,uint32_t slowFrame){
 load::Pacer p;uint32_t now=4000000000u;/* micros の折り返しをまたぐ */p.begin(now);uint32_t work=0,paint=0,lastPaintAt=now,frames=0;uint16_t lastShown=0;
 for(uint32_t i=1;i<=files;i++){now+=readUs;work+=readUs;const uint16_t pm=uint16_t(uint64_t(i)*999/files);
  if(p.due(now,pm)){assert(now-lastPaintAt>=load::Pacer::kMinIntervalUs&&pm>=lastShown+load::Pacer::kMinStep);
   const uint32_t cost=frames==slowFrame?paintCost*3:paintCost;now+=cost;paint+=cost;p.painted(now,cost,pm);lastPaintAt=now;lastShown=pm;frames++;}}
 if(p.due(now,1000,true)){now+=paintCost;paint+=paintCost;p.painted(now,paintCost,1000);frames++;}
 assert(p.paintUs==paint&&p.frames==frames);
 // 1 割の約束。越えてよいのは、見積りより伸びた 1 枚の伸びた分（1 枚目の見積り 30ms との差・遅い 1 枚の差）だけ
 const uint32_t slack=(paintCost>load::Pacer::kFirstCostUs?paintCost-load::Pacer::kFirstCostUs:0)+(slowFrame<frames?paintCost*2:0);
 assert(uint64_t(paint)*10<=uint64_t(work)+uint64_t(slack)*10);
 if(uint64_t(work)>=uint64_t(paintCost)*40&&paintCost<=load::Pacer::kFirstCostUs)assert(frames>=2); // 十分に長い読み込みなら動いて見える
 std::printf("pace: %u files x %u us, paint %u us -> %u frames, paint %.1f%% of load work\n",unsigned(files),unsigned(readUs),unsigned(paintCost),unsigned(frames),work?100.0*paint/work:0.0);}
static void landing(uint16_t from,uint16_t to){
 nav::Save s=nav::initial(from);nav::Journey j;assert(j.begin(s,to,100));const nav::Landing l=nav::landingOf(j);const uint32_t total=j.total();
 assert(l.valid()&&l.total==total&&j.elapsed()==0&&s.currentStage==from);                 // 境目を拾っても旅程と保存は動かない
 const bool samePlanet=nav::planetOf(from)==nav::planetOf(to);
 assert(l.start==(samePlanet?total/2:total-1900));                                        // 同じ惑星: 旅の半分。別の惑星: 最後の地上移動 1400 + 到着 500 の頭
 // 時間で進める側は、どんなフレーム間隔でも着地の始まりで止まる
 uint32_t steps=0;while(!nav::advanceToLanding(j,l,1+next()%400)){assert(j.elapsed()<l.start&&++steps<100000);}
 assert(j.active()&&!j.arrived()&&j.elapsed()==l.start);assert(nav::advanceToLanding(j,l,5000)&&j.elapsed()==l.start);
 // 進み具合で進める: 戻らない・地上の場面のまま・到着しない
 nav::Pose last=nav::landed(j,l,0).pose();assert(nav::landed(j,l,0).elapsed()==l.start);
 for(int pm=0;pm<=1000;pm++){const nav::Journey shown=nav::landed(j,l,uint16_t(pm));const nav::Pose p=shown.pose();
  assert(shown.active()&&!shown.arrived()&&shown.elapsed()==nav::landingTime(l,uint16_t(pm))&&shown.elapsed()<total);
  assert(shown.phase()==nav::Phase::Ground||shown.phase()==nav::Phase::Arrival);
  assert(p.drive>=last.drive&&p.overall>=last.overall&&p.road>=last.road&&p.clock>=last.clock);
  assert(int(p.drive)-int(last.drive)<=12);                                               // 1‰ の進みで要塞が飛ばない（緩急の最大の傾き 1.5 倍）
  last=p;}
 assert(last.drive>=998&&last.overall>=999);                                               // 100% で終点（着地の絵）
 assert(j.elapsed()==l.start&&s.currentStage==from);                                       // 描くための写しは元の旅程と保存を動かさない
 // 読み込みが終わったら着く
 load::Meter m;m.begin(load::Plan{});m.finish();assert(nav::landed(j,l,m.permille()).elapsed()==total-1);
 j.skip();assert(j.arrived()&&s.currentStage==to&&j.pose().drive==1000);}
static void skipping(uint16_t from,uint16_t to,uint32_t before){
 nav::Save s=nav::initial(from);nav::Journey j;assert(j.begin(s,to,100));const nav::Landing l=nav::landingOf(j);
 for(uint32_t t=0;t<before&&j.elapsed()+16<l.start;t+=16)j.update(16);
 nav::skipToLanding(j,l);assert(j.active()&&!j.arrived()&&j.elapsed()==l.start&&s.currentStage==from);} // SKIP は着地の始まりまで（読み込みは飛ばせない）
int main(){
 plans();meter();
 pace(60,50000,20000,9999);pace(60,50000,20000,3);pace(120,30000,45000,9999);pace(20,8000,20000,9999);pace(400,12000,15000,9999);pace(1,300000,20000,9999);
 for(uint16_t from:{1,5,10,11,20,35,70,95,100})for(uint16_t to:{1,2,10,11,21,40,68,91,100})landing(from,to);
 skipping(1,2,0);skipping(1,2,800);skipping(1,21,0);skipping(1,21,3000);skipping(40,100,9000);
 nav::Journey idle;assert(!nav::landingOf(idle).valid()&&nav::landingTime(nav::Landing{},500)==0); // 旅程が無ければ何もしない
 std::printf("load progress and landing: ok\n");return 0;}
