// RingLogic.h（StopWatch の輪の操作盤の決まり）のホスト試験。
// 目的: 角度の向き・出撃の枠の並びと当たり・出撃の予約・計器の刻み・針・ダイヤル・振動の型の境界を固定する（実機が無くても操作の決まりが崩れないように）。
// 根拠: docs/STOPWATCH.md「丸い画面の操作盤」。特技の写し（費用・解放・ため時間）は Combat::activate と一致すること。
#include <cassert>
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <initializer_list>
#include "../runtime/Combat.h"
#include "../runtime/RingLogic.h"
#include "../ChaosHead/Board.h"
using namespace chaos;using namespace chaos::ring;
static bool near(float a,float b,float e=.01f){return std::fabs(a-b)<e;}
int main(){
 // 時計の角度: 12 時 0・3 時 90・6 時 180・9 時 270
 assert(near(polar(0,-10).a,0));assert(near(polar(10,0).a,90));assert(near(polar(0,10).a,180));assert(near(polar(-10,0).a,270));assert(near(polar(3,4).r,5));
 float x,y;point(90,100,x,y);assert(near(x,100)&&near(y,0,.01f));point(180,50,x,y);assert(near(x,0,.01f)&&near(y,50));
 assert(near(angDiff(10,350),20));assert(near(angDiff(350,10),-20));assert(near(angDiff(181,179),2));
 // 刻み: 0 は 0、少しでも残れば 1 刻み、満ちたら全部
 assert(quant(0,40)==0&&quant(-1,40)==0&&quant(.001f,40)==1&&quant(.5f,40)==20&&quant(1,40)==40&&quant(2,40)==40);
 // ---- 出撃の枠（全 10 枠を常に見せる・1 回叩けば出撃）----
 // 目的: 「見えない枠がある・最低 2 回の操作」をなくした配置が、丸い画面の空きに収まり、叩いた枠がそのまま返ることを固定する。
 // 根拠: docs/STOPWATCH.md「戦闘」の表。利用者の指定「全枠を常に見せて 1 回叩けば出撃」「枠が小さすぎる。最下部のゲージを消して円を拡大」（実機を見て・目安は直径 56 以上）。
 {int rows[2]={0,0};assert(2*kPadR>=56);
  for(int i=0;i<kSlots;i++){Pad p=pad(i);assert(p.slot==i);rows[p.row]++;const float pr=std::sqrt(float(p.x*p.x+p.y*p.y));
   // 画面の縁（半径 233）から欠けない。下の弧の枠は縁の近くまで使う
   assert(pr+kPadR<=kScreenR-1);if(p.row)assert(std::fabs(pr-kPadArcR)<1.f);
   // 戦場の帯・帯の下の 1 行・上のボタンと重ならない（上のボタンは帯より上にしか無い）
   assert(p.y-kPadR>=kInfoY0+kInfoH);assert(kInfoY0>=kBandY1);
   for(int ey=-kPadR;ey<=kPadR;ey+=3)for(int ex=-kPadR;ex<=kPadR;ex+=3)assert(hitTop(p.x+ex,p.y+ey)==Top::None);
   // 中心・丸の縁のどこを叩いてもその枠。縁の外（画面の端へはみ出た指）も、下の弧の枠が拾う
   assert(hitPad(float(p.x),float(p.y))==i);
   for(int a=0;a<360;a+=10){float ex,ey;point(float(a),float(kPadR),ex,ey);if(p.y+ey<kInfoY0+kInfoH)continue;assert(hitPad(p.x+ex,p.y+ey)==i);}
   if(p.row){float ex,ey;point(polar(float(p.x),float(p.y)).a,float(kScreenR),ex,ey);assert(hitPad(ex,ey)==i);}
   // どの 2 枠も重ならない（丸どうしの間は 1px 以上）
   for(int j=0;j<i;j++){Pad o=pad(j);float dx=float(p.x-o.x),dy=float(p.y-o.y);assert(std::sqrt(dx*dx+dy*dy)>=2*kPadR+1);}
   // 輪の計器と重ならない: 出している目盛り（kTickR0〜kTickR1）・両要塞の耐久の弧・エネルギーの弧（kGaugeR0〜kGaugeR1）
   for(int t=0;t<kTicks;t++){if(tickHidden(t))continue;for(float a=t*6.f-2.6f;a<=t*6.f+2.6f;a+=1.3f)for(int r=kTickR0;r<=kTickR1;r+=2){float x,y;point(a,float(r),x,y);assert(std::sqrt((x-p.x)*(x-p.x)+(y-p.y)*(y-p.y))>kPadR+1);}}
   const float arcs[3][2]={{kOwnA0,kOwnA0+kOwnSpan},{kEnemyA0+kEnemySpan,kEnemyA0},{kEnergyA0,kEnergyA0+kEnergySpan}};
   for(auto&g:arcs)for(float a=g[0];a<=g[1];a+=1.f)for(int r=kGaugeR0;r<=kGaugeR1;r+=3){float x,y;point(a,float(r),x,y);assert(std::sqrt((x-p.x)*(x-p.x)+(y-p.y)*(y-p.y))>kPadR+1);}}
  assert(rows[0]==kPadTop&&rows[1]==kSlots-kPadTop);
  // 隠す目盛りは、枠に掛かるものだけ（隠す範囲のすぐ外は出したまま・範囲の端は実際に枠に掛かる）
  assert(!tickHidden(kTickHide0-1)&&!tickHidden(kTickHide1+1)&&tickHidden(30));
  for(int t:{kTickHide0,kTickHide1}){float x,y;point(t*6.f,float(kTickR0),x,y);bool touch=false;for(int i=0;i<kSlots;i++){Pad p=pad(i);if(std::sqrt((x-p.x)*(x-p.x)+(y-p.y)*(y-p.y))<=kPadR)touch=true;}assert(touch);}
  // 並び = 見た目の読む順: 上の 5 つ（弧の左端・上の段 3 つ・弧の右端）が枠 1〜5、残りの弧の 5 つが枠 6〜10。どちらも左から右。左右対称で、枠 8 は 6 時
  for(int i=1;i<kSlots;i++)if(i!=5)assert(pad(i).x>pad(i-1).x+kPadR);
  for(int i=0;i<5;i++){assert(pad(i).x==-pad(4-i).x&&pad(i).y==pad(4-i).y&&pad(5+i).x==-pad(9-i).x&&pad(5+i).y==pad(9-i).y);for(int j=5;j<kSlots;j++)assert(pad(i).y<pad(j).y);}
  assert(pad(0).row==1&&pad(1).row==0&&pad(2).row==0&&pad(3).row==0&&pad(4).row==1&&pad(2).x==0&&pad(7).x==0&&pad(7).y==kPadArcR&&std::abs(pad(0).y-pad(1).y)<=4);
  // これより大きい丸は入らない: 半径 29 では、下の弧の 7 枠（間 1px）が帯の下の 1 行に掛からない範囲に収まらない
  {auto fits=[](int r){float rc=float(kPadEdge-r),step=2*std::asin((2*r+1)/2.f/rc),limit=std::acos(float(kInfoY0+kInfoH+r)/rc);return 3*step<=limit;};assert(fits(kPadR)&&!fits(kPadR+1));
   assert(kPadArcStep*kPi/180.f>=2*std::asin((2*kPadR+1)/2.f/kPadArcR));}
  // 枠の外: 帯・帯の下の 1 行・上のボタン・画面の左右は、どの枠でもない
  assert(hitPad(0,0)==-1&&hitPad(0,float(kBandY1-1))==-1&&hitPad(0,float(kInfoY0+kInfoH/2))==-1&&hitPad(float(pad(2).x),float(kInfoY0+kInfoH-1))==-1&&hitPad(0,-150)==-1&&hitPad(-200,110)==-1&&hitPad(200,110)==-1);
  // 2 つの枠の間を叩いたら近い方
  {Pad a=pad(1),b=pad(2);assert(hitPad(float(a.x+b.x)/2-2,float(a.y))==1&&hitPad(float(a.x+b.x)/2+2,float(a.y))==2);}
  // 帯の当たり（RuntimeApp.cpp の swTouch と同じ定数）が、今の帯（中心 -8・高さ 175）と合っている
  assert(kBandY0==-8-88&&kBandY1==kBandY0+176);}
 // ---- 出撃の予約（出せない枠を叩く → 出せるようになったら自動で出撃）----
 // 根拠: 利用者の指定「出せない枠を叩いたら予約して出せるようになったら自動で出撃」。予約は 1 枠だけ・もう一度で取り消し・戦闘終了で消える。
 {Reserve r;uint8_t st[kSlots];for(auto&v:st)v=kSlotWait;st[9]=kSlotEmpty;
  assert(r.slot==-1&&r.due(st)==-1&&!r.has(0)&&!r.has(-1));
  // 出せる枠: 予約せずにすぐ出撃
  assert(r.tap(2,kSlotReady)==PadTap::Deploy&&r.slot==-1);
  // 待ち時間の枠: 予約 → まだ出ない → 出せるようになったフレームで番号が返る → 呼ぶ側が出して clear
  assert(r.tap(3,kSlotWait)==PadTap::Reserved&&r.has(3)&&!r.has(2));assert(r.due(st)==-1&&r.has(3));
  st[3]=kSlotPoor;assert(r.due(st)==-1&&r.has(3));       // 待ちが明けてもエネルギーが足りない間は待つ
  st[3]=kSlotBlocked;assert(r.due(st)==-1&&r.has(3));    // 上限の間も待つ（予約は残る）
  st[3]=kSlotReady;assert(r.due(st)==3&&r.has(3));assert(r.due(st)==3);r.clear();assert(r.slot==-1&&r.due(st)==-1);   // 出撃に失敗したら次のフレームも返る（消すのは呼ぶ側）
  // エネルギー不足の枠も予約できる。別の枠を予約すると移る（1 枠だけ）
  assert(r.tap(4,kSlotPoor)==PadTap::Reserved&&r.has(4));assert(r.tap(5,kSlotWait)==PadTap::Reserved&&r.has(5)&&!r.has(4));
  // ほかの出せる枠を出撃しても予約は残る
  assert(r.tap(1,kSlotReady)==PadTap::Deploy&&r.has(5));
  // 同じ枠をもう一度: 取り消し（そのとき上限になっていても取り消せる）
  assert(r.tap(5,kSlotWait)==PadTap::Cancelled&&r.slot==-1);assert(r.tap(5,kSlotWait)==PadTap::Reserved);assert(r.tap(5,kSlotBlocked)==PadTap::Cancelled&&r.slot==-1);
  // 予約した枠が先に出せるようになって、自動より前に自分で叩いた: 出撃して予約は消える
  assert(r.tap(6,kSlotPoor)==PadTap::Reserved);assert(r.tap(6,kSlotReady)==PadTap::Deploy&&r.slot==-1);
  // 予約できない: 上限・戦闘終了（どちらも kSlotBlocked）・空の枠・範囲の外。予約は変わらない
  assert(r.tap(7,kSlotWait)==PadTap::Reserved);
  assert(r.tap(0,kSlotBlocked)==PadTap::Denied&&r.tap(9,kSlotEmpty)==PadTap::Denied&&r.tap(-1,kSlotWait)==PadTap::Denied&&r.tap(kSlots,kSlotWait)==PadTap::Denied&&r.has(7));
  // 戦闘終了で消える（呼ぶ側が clear）。空になった枠の予約は自分で消える
  r.clear();assert(r.slot==-1);r.slot=9;assert(r.due(st)==-1&&r.slot==-1);}
 // 予約が本物の Combat とかみ合う: 出撃の直後（待ち時間）に同じ枠を予約 → 時間を進めると 1 回だけ出撃する
 {SaveData s=defaultSave();sealSave(s);Combat c;assert(c.start(s,kStages[0],1));int slot=-1;for(size_t i=0;i<kDeckSize;i++){int n=unitIndex(c.settings.deck[i]);if(n>=0&&!kUnits[n].side){slot=int(i);break;}}assert(slot>=0);
  const int n=unitIndex(c.settings.deck[slot]);auto state=[&](){return c.done?uint8_t(kSlotBlocked):c.deckCooldown[slot]?uint8_t(kSlotWait):c.energy<int(kUnits[n].cost)?uint8_t(kSlotPoor):c.sideUnits(0)>=kSideLimit?uint8_t(kSlotBlocked):uint8_t(kSlotReady);};
  c.energy=10000;Reserve r;assert(r.tap(slot,state())==PadTap::Deploy&&c.deploy(size_t(slot)));const uint32_t sent=c.stats.deployed;
  assert(state()==kSlotWait&&r.tap(slot,state())==PadTap::Reserved);
  int fired=0;for(int t=0;t<200&&!c.done;t++){c.update(33);c.energy=10000;Event e;while(c.popEvent(e)){}uint8_t st[kSlots]{};st[slot]=state();int due=r.due(st);if(due>=0){assert(due==slot&&c.deploy(size_t(due)));r.clear();fired++;}}
  assert(fired==1&&c.stats.deployed==sent+1&&r.slot==-1);}
 // B ボタン: 選ぶ枠を次へ。空の枠は飛ばし、端で一周する。全部が空なら動かない
 {bool valid[kSlots];for(auto&v:valid)v=true;assert(nextSlot(0,valid)==1&&nextSlot(9,valid)==0);valid[1]=valid[2]=false;assert(nextSlot(0,valid)==3);valid[0]=false;assert(nextSlot(9,valid)==3);for(auto&v:valid)v=false;assert(nextSlot(4,valid)==4);}
 // 知らせの 1 行: 入る長さならそのまま。入らない 2 つ組は前半と後半を 1.25 秒ごとに替える。長すぎる 1 つは切る（画面の端を越えない）
 {char o[32];noticeLine("TAP AGAIN TO RETREAT",0,o,sizeof o);assert(!strcmp(o,"TAP AGAIN TO RETREAT"));
  noticeLine("WEAPON NOT READY / LOW ENERGY",0,o,sizeof o);assert(!strcmp(o,"WEAPON NOT READY / LOW ENERGY")&&int(strlen(o))<=kInfoChars);
  noticeLine("CHARON RETREAT / TRACK RECORDED",0,o,sizeof o);assert(!strcmp(o,"CHARON RETREAT"));noticeLine("CHARON RETREAT / TRACK RECORDED",1250,o,sizeof o);assert(!strcmp(o,"TRACK RECORDED"));noticeLine("CHARON RETREAT / TRACK RECORDED",2500,o,sizeof o);assert(!strcmp(o,"CHARON RETREAT"));
  noticeLine("0123456789012345678901234567890123456789",0,o,sizeof o);assert(int(strlen(o))==kInfoChars);char tiny[8];noticeLine("TAP AGAIN TO RETREAT",0,tiny,sizeof tiny);assert(strlen(tiny)==7);
  assert(kInfoChars*12<=2*int(std::sqrt(float(kOuter*kOuter-(kInfoY0+kInfoH)*(kInfoY0+kInfoH)))));}
 // 上の操作の当たり: 特技・切り替え・AUTO・収入強化・帰還・診断（エネルギーの数字）。帯の中と枠の段はどれでもない
 assert(hitTop(0,-155)==Top::Fire&&hitTop(70,-155)==Top::Cycle&&hitTop(-100,-115)==Top::Auto&&hitTop(0,-115)==Top::Boost&&hitTop(80,-115)==Top::Retreat&&hitTop(0,-190)==Top::Diag);
 assert(hitTop(0,0)==Top::None&&hitTop(0,kBandY0)==Top::None&&hitTop(0,pad(0).y)==Top::None);
 // エネルギーの満量・体力の段
 assert(energyFull(0)==300&&energyFull(120)==300&&energyFull(260)==400&&energyFull(600)==900);
 assert(hpTier(1)==0&&hpTier(.5f)==1&&hpTier(.26f)==1&&hpTier(.25f)==2&&hpTier(0)==2);
 // 針: 撃った直後は 12 時（0）、進むほど時計回り、満ちたら 60
 assert(handTick(8000,8000)==0&&handTick(4000,8000)==30&&handTick(1,8000)==59&&handTick(0,8000)==60&&handTick(9000,8000)==0);
 // 特技の写しが Combat と一致（費用ちょうどで撃てる・1 足りないと撃てない・ため時間・解放の段）
 for(uint8_t a=0;a<5;a++)for(uint8_t level=0;level<=4;level++){SaveData s=defaultSave();s.baseLevel=level;s.fortressLevels[s.fortress]=level;sealSave(s);Combat c;assert(c.start(s,kStages[0],1));
  c.energy=abilityCost(a)-1;assert(!c.activate(BaseAbility(a)));c.energy=abilityCost(a);bool ok=c.activate(BaseAbility(a));assert(ok==(c.settings.baseLevel>=abilityLevel(a)));if(ok){assert(c.energy==0);assert(c.abilityCooldown==abilityTotal(a));}}
 // ダイヤル: 12 度で 1 つ。行き過ぎの端数は残る
 Dial d;assert(d.feed(11,12)==0&&d.feed(2,12)==1&&near(d.acc,1));assert(d.feed(-26,12)==-2);d.reset();assert(d.acc==0);
 // 振動: 型どおりに on/off、弱い順位は割り込めない、要塞の被弾は 450ms に 1 回、切れば鳴らない
 Haptics h;assert(h.update(0)==-1);assert(h.play(Buzz::Tick,1000));assert(h.update(1000)==120);assert(h.update(1005)==-1);assert(h.update(1014)==0&&!h.busy());
 assert(h.play(Buzz::Boss,2000));assert(h.update(2000)==200);assert(!h.play(Buzz::Tick,2010));assert(h.update(2090)==0);assert(h.update(2160)==200);assert(h.update(2250)==0);assert(h.update(2320)==200);assert(h.update(2480)==0&&!h.busy());
 assert(h.play(Buzz::BaseHit,3000));assert(!h.play(Buzz::BaseHit,3200));assert(h.play(Buzz::BaseHit,3450));assert(h.play(Buzz::Win,3460));assert(h.update(3460)==180);
 h.enabled=false;assert(h.update(3461)==0);assert(!h.play(Buzz::Lose,5000));h.stop();assert(h.update(5001)==-1);
 // 長い間が空いても止まる（フレームが飛んでも鳴りっぱなしにならない）
 h.enabled=true;assert(h.play(Buzz::Boss,10000));assert(h.update(10000)==200);assert(h.update(20000)==0&&!h.busy());
 // IMU の向き（Board.h）: 0 = そのまま（CoreS3）。+1 = 画面の x は IMU の +y、-1（= 3）は逆。4 回で元に戻り、重力の大きさは変わらない
 {float x,y,z;device::imuToScreen(.1f,.9f,.3f,x,y,z,0);assert(near(x,.1f)&&near(y,.9f)&&near(z,.3f));
  device::imuToScreen(.1f,.9f,.3f,x,y,z,1);assert(near(x,.9f)&&near(y,-.1f)&&near(z,.3f));
  device::imuToScreen(.1f,.9f,.3f,x,y,z,-1);assert(near(x,-.9f)&&near(y,.1f));
  device::imuToScreen(.1f,.9f,.3f,x,y,z,2);assert(near(x,-.1f)&&near(y,-.9f));
  float ax=.1f,ay=.9f,az=.3f;for(int i=0;i<4;i++){device::imuToScreen(ax,ay,az,x,y,z,1);ax=x;ay=y;az=z;}assert(near(ax,.1f)&&near(ay,.9f));
  assert(device::kImuQuarterTurns==0);}   // この試験は CHAOS_STOPWATCH なし = CoreS3 と同じ
 std::puts("ring logic tests passed");
}
