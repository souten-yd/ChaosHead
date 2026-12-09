#pragma once
// 丸い画面（M5Stack StopWatch・466x466）のまわりの輪に描く操作盤と計器。CHAOS_STOPWATCH の版だけが使う（CoreS3 では含めない）。
//   戦闘: 上にエネルギーの弧・左右に両要塞の耐久の弧・一周 60 本の目盛りを要塞の特技のため時間の針が回る・下に出撃の枠（編成 10 枠を 2 段で全部・1 回叩けば出撃）。
//   ハンガー: 輪が作戦 100 個のダイヤル。物語: 声の強さの目盛り。輪の内側（タイトル・設定・格納庫・物語など）は RoundUi.h。
// 速さの決まり（docs/STOPWATCH.md）: 画面は PSRAM の枠で、1 回の startWrite〜endWrite で「触った範囲を囲む四角」だけがパネルへ送られる。
//   ・輪は変わった部品だけを描く（描いた状態を覚えて比べる）。部品 1 つ = 転送 1 回 = 小さな四角。
//   ・弧は fillArc を使わず、刻みごとの小さな四角形（三角 2 枚）で描く（fillArc は半径ぶんの行を毎回なめる）。
//   ・目盛り・ダイヤルの塗り直しは 1 フレームあたりの本数に上限を置く（一周ぶんの転送を 1 フレームに集めない）。
// 決まり（角度・出撃の枠の並びと予約・振動）は runtime/RingLogic.h。描く相手は lgfx::LovyanGFX（実機は M5.Display、host の見本は LGFX_Sprite）。
#include "Ui.h"
#include "../runtime/Combat.h"
#include "../runtime/RingLogic.h"
#include <string.h>
#include <stdio.h>
namespace device {
class RingHud {
public:
 enum class Mode:uint8_t{None,Plain,Hangar,Story,Battle};
 using Tap=chaos::ring::Top;
  // 戦闘の、Combat に無い分（画面側の状態）
 struct BattleExtras{const char*abilityName="";uint8_t ability=0;bool practice=false,retreatArmed=false;const char*notice="";};   // notice = 知らせ（" / " で 2 行に分ける）。空なら選んだ枠の説明
 struct Deck{uint16_t cost[chaos::ring::kSlots]{};uint16_t coolTotal[chaos::ring::kSlots]{};const char*name[chaos::ring::kSlots]{};bool valid[chaos::ring::kSlots]{};int maxCost=0;};
 struct Stats{uint32_t frames=0,flushes=0,fullClears=0;uint64_t px=0;void reset(){*this=Stats{};}};
 static constexpr int kThumb=48;
 Stats stats;Deck deck;
 int sel=0;                    // 選んだ枠（A で出撃・B で次へ。叩いた枠もここへ移る）
 chaos::ring::Reserve reserve; // 出撃の予約（1 枠だけ）
private:
 using R=chaos::ring::Pad;
 lgfx::LovyanGFX*d=nullptr;int cx=233,cy=233;Mode mode_=Mode::None;
 // 送る範囲（触った範囲を囲む四角）を数える。実機ではパネルが同じ四角を送る
 int bx0=0,by0=0,bx1=0,by1=0;bool open_=false;
 void begin_(){d->startWrite();open_=true;bx0=by0=32767;bx1=by1=-32768;}
 void mark(int x,int y,int w,int h){if(x<bx0)bx0=x;if(y<by0)by0=y;if(x+w>bx1)bx1=x+w;if(y+h>by1)by1=y+h;}
 void end_(){d->endWrite();open_=false;if(bx1>bx0&&by1>by0){stats.flushes++;stats.px+=uint64_t(bx1-bx0)*uint64_t(by1-by0);}}
 struct Tx{RingHud&h;explicit Tx(RingHud&r):h(r){h.begin_();}~Tx(){h.end_();}};
 // 輪の一部（半径 r0〜r1・時計の角度 a0〜a1）を四角形で塗る。4 度より広い弧は割る
 void quad(int r0,int r1,float a0,float a1,uint16_t color){
  if(a1<a0){float t=a0;a0=a1;a1=t;}int n=int((a1-a0)/4.f)+1;float step=(a1-a0)/n;
  for(int i=0;i<n;i++){float s=a0+step*i,e=s+step,x[4],y[4];chaos::ring::point(s,float(r0),x[0],y[0]);chaos::ring::point(s,float(r1),x[1],y[1]);chaos::ring::point(e,float(r1),x[2],y[2]);chaos::ring::point(e,float(r0),x[3],y[3]);
   int px[4],py[4],minx=32767,miny=32767,maxx=-32768,maxy=-32768;for(int k=0;k<4;k++){px[k]=cx+int(lroundf(x[k]));py[k]=cy+int(lroundf(y[k]));if(px[k]<minx)minx=px[k];if(px[k]>maxx)maxx=px[k];if(py[k]<miny)miny=py[k];if(py[k]>maxy)maxy=py[k];}
   d->fillTriangle(px[0],py[0],px[1],py[1],px[2],py[2],color);d->fillTriangle(px[0],py[0],px[2],py[2],px[3],py[3],color);mark(minx,miny,maxx-minx+1,maxy-miny+1);}
 }
 void rect(int x,int y,int w,int h,uint16_t color){d->fillRect(cx+x,cy+y,w,h,color);mark(cx+x,cy+y,w,h);}
 void text(int x,int y,const char*s,uint16_t color,int size=1,lgfx::textdatum_t datum=lgfx::textdatum_t::middle_center){d->setFont(&lgfx::fonts::Font0);d->setTextSize(size);d->setTextDatum(datum);d->setTextColor(color);d->drawString(s,cx+x,cy+y);}
 void chip(int x,int y,int w,int h,const char*s,ui::Tone tone,int size=2){using namespace ui;
  uint16_t fill=tone==Tone::Off?kPanel:tone==Tone::Primary?rgb(52,58,50):kPanelHi,edge=tone==Tone::Primary?kSand:tone==Tone::On?kOlive:tone==Tone::Warn?kAmber:tone==Tone::Off?kOff:kLine;
  d->fillRect(cx+x,cy+y,w,h,fill);d->drawRect(cx+x,cy+y,w,h,edge);text(x+w/2,y+h/2,s,tone==Tone::Off?kDim:tone==Tone::Primary?kSand:tone==Tone::On?kOlive:tone==Tone::Warn?kAmber:kInk,size);mark(cx+x,cy+y,w,h);}

 // ---- 描いた状態（今と違う所だけ描く）----
 static constexpr uint8_t kUnknown=255;
 uint8_t tick_[chaos::ring::kTicks];             // 0 消灯・1 点灯・2 満ちた・3 針
 int energySeg_=-1,notch_=-1,ownSeg_=-1,ownTier_=-1,enemySeg_=-1,enemyTier_=-1,selPip_=-1,energyNum_=-1,ownPct_=-1,enemyPct_=-1;
 uint8_t pip_[chaos::ring::kSlots];
 char pill_[20],chipText_[3][16],info1_[32],info2_[32],notice_[32],noticeRaw_[64];uint8_t pillTone_=kUnknown,chipTone_[3];uint16_t info2Color_=0;uint32_t noticeAt_=0;
 struct PadDrawn{uint8_t state,cool;bool drawn,sel,flash,res;};PadDrawn ch_[chaos::ring::kSlots];
 uint32_t flashUntil_=0;int flashSlot_=-1;
 uint8_t dial_[100];int dialSel_=-1,dialNum_=-1,dialUnlocked_=-1;
 int commSide_=-1;
 const uint16_t*thumbs_=nullptr;uint16_t row_[2*chaos::ring::kOuter/3]{};

 void forget(){memset(tick_,kUnknown,sizeof tick_);memset(pip_,kUnknown,sizeof pip_);memset(dial_,kUnknown,sizeof dial_);memset(chipTone_,kUnknown,sizeof chipTone_);
  energySeg_=notch_=ownSeg_=ownTier_=enemySeg_=enemyTier_=selPip_=energyNum_=ownPct_=enemyPct_=dialSel_=dialNum_=dialUnlocked_=commSide_=-1;
  pill_[0]=info1_[0]=info2_[0]=notice_[0]=char(1);noticeRaw_[0]=0;for(auto&c:chipText_)c[0]=char(1);pillTone_=kUnknown;info2Color_=0;for(auto&c:ch_)c=PadDrawn{};}

 // ---- 目盛り（60 本）: 1 フレームに budget 本まで ----
 void drawTick(int i,uint8_t state){using namespace chaos::ring;float a=i*6.f;quad(kTickR0,kTickR1,a-2.6f,a+2.6f,0);
  if(state==3)quad(kTickR0,kTickR1,a-2.3f,a+2.3f,ui::kInk);else{bool major=i%5==0;float w=state?1.0f:major?.9f:.5f;quad(kTickR0,kTickR1,a-w,a+w,state==2?ui::kAmber:state==1?ui::kSteel:major?ui::kLine:ui::kOff);}}
 void ticks(const uint8_t*want,int budget){int i=0;while(i<chaos::ring::kTicks&&budget>0){if(tick_[i]==want[i]){i++;continue;}Tx t(*this);
   // 続いている本はまとめて 1 回で送る（四角が小さいまま）
   int run=0;while(i<chaos::ring::kTicks&&tick_[i]!=want[i]&&budget>0&&run<8){drawTick(i,want[i]);tick_[i]=want[i];i++;run++;budget--;}}}
 void idleTicks(int budget=15){uint8_t want[chaos::ring::kTicks];memset(want,0,sizeof want);ticks(want,budget);}

 // ---- 計器の弧（刻み）----
 void gauge(int&drawn,int now,int segs,float a0,float span,uint16_t on,bool repaint){using namespace chaos::ring;
  if(drawn==now&&!repaint)return;Tx t(*this);float step=span/segs,gap=step*.14f;int from=repaint||drawn<0?0:drawn<now?drawn:now,to=repaint||drawn<0?segs:drawn<now?now:drawn;
  for(int i=from;i<to;i++)quad(kGaugeR0,kGaugeR1,a0+step*i+gap,a0+step*(i+1)-gap,i<now?on:ui::kOff);drawn=now;}

 // ---- 出撃の枠（10 枠を 2 段で全部。並びは runtime/RingLogic.h の pad）----
 // 1 枠 = 丸（機体の絵。出せない枠は 1 行おきに暗くする）＋縁（状態の色・待ち時間は残りが弧で減る）＋下の端のコストの札。
 // 選んだ枠は外側に白い輪、予約した枠は縁と札が琥珀。描き直すのは変わった枠だけ（1 枠 = 43x43 の四角 1 回。待ち時間の弧だけなら縁だけ）。
 void rim(const R&c,uint8_t state,uint8_t cool,bool sel,bool flash,bool res){using namespace ui;using namespace chaos::ring;int x=cx+c.x,y=cy+c.y;
  uint16_t base=flash?kInk:res?rgb(120,92,44):state==kSlotReady?kSand:state==kSlotPoor?rgb(110,60,48):state==kSlotBlocked?rgb(120,92,44):kOff;
  const int r1=sel?kPadR-2:kPadR,r0=sel?r1-2:r1-1;   // 選んだ枠は外の 2px を白い輪にして、状態の縁（3px）を内へ寄せる。丸の外（半径 kPadR より外）へは描かない
  if(sel)d->fillArc(x,y,kPadR,kPadR-1,0.f,360.f,kInk);
  d->fillArc(x,y,r1,r0,0.f,360.f,base);
  if(state==kSlotWait&&cool&&!flash)d->fillArc(x,y,r1,r0,-90.f,-90.f+360.f*cool/16.f,res?kAmber:kSteel);   // 待ち: 残りが縁の弧で減っていく
  else if(res&&!flash)d->fillArc(x,y,r1,r0,0.f,360.f,kAmber);
  mark(x-kPadR,y-kPadR,2*kPadR+1,2*kPadR+1);}
 void tag(const R&c,uint8_t state,bool sel,bool res){using namespace ui;using namespace chaos::ring;if(state==kSlotEmpty)return;char t[8];unsigned cost=deck.cost[c.slot];snprintf(t,sizeof t,"%u",cost>999?999u:cost);
  uint16_t fill=res?kAmber:state==kSlotReady?kPanelHi:kPanel,ink=res?kBg:state==kSlotReady?kSand:state==kSlotPoor?kRust:state==kSlotWait?kSteel:kDim;
  d->fillRect(cx+c.x-kPadTagHalf,cy+c.y+kPadTagY0,2*kPadTagHalf+1,kPadTagY1-kPadTagY0,fill);if(sel)d->drawRect(cx+c.x-kPadTagHalf,cy+c.y+kPadTagY0,2*kPadTagHalf+1,kPadTagY1-kPadTagY0,kInk);
  text(c.x+1,c.y+kPadTagY0+8,t,ink,2);}
 void drawPad(const R&c,uint8_t state,uint8_t cool,bool sel,bool flash,bool res){using namespace ui;using namespace chaos::ring;
  d->fillCircle(cx+c.x,cy+c.y,kPadR,0);
  // 機体の絵は 48 → 36 に縮め、足もとをコストの札の上の端に合わせる
  static constexpr int T=36,ri=kPadR-2,top=kPadTagY0+2-T;uint16_t bg=state==kSlotReady?kPanelHi:kPanel;const uint16_t*src=thumbs_&&state?thumbs_+size_t(c.slot)*kThumb*kThumb:nullptr;
  for(int dy=-ri;dy<=ri;dy++){int hw=int(sqrtf(float(ri*ri-dy*dy)));int w=2*hw+1;bool dim=state!=kSlotReady&&(dy&1);
   for(int k=0;k<w;k++){int px=k-hw;uint16_t v=bg;if(dim)v=kBg;else if(src){int tx=px+T/2,ty=dy-top;if(tx>=0&&tx<T&&ty>=0&&ty<T){uint16_t s=src[(ty*kThumb/T)*kThumb+tx*kThumb/T];if(s!=0xf81f)v=s;}}row_[k]=v;}
   d->pushImage(cx+c.x-hw,cy+c.y+dy,w,1,(const lgfx::rgb565_t*)row_);}
  rim(c,state,cool,sel,flash,res);tag(c,state,sel,res);
  auto&m=ch_[c.slot];m.state=state;m.cool=cool;m.sel=sel;m.flash=flash;m.res=res;m.drawn=true;}
 void pads(const chaos::Combat&b,uint32_t now){using namespace chaos::ring;
  bool flashOn=flashSlot_>=0&&int32_t(now-flashUntil_)<0;if(!flashOn)flashSlot_=-1;
  for(int i=0;i<kSlots;i++){R c=pad(i);uint8_t st=slotState(b,deck,i),cool=st==kSlotWait&&deck.coolTotal[i]?uint8_t(quant(float(b.deckCooldown[i])/deck.coolTotal[i],16)):0;
   bool s=i==sel,fl=flashOn&&i==flashSlot_,res=reserve.has(i);auto&m=ch_[i];
   if(!m.drawn||m.state!=st||m.sel!=s||m.flash!=fl||m.res!=res){Tx t(*this);drawPad(c,st,cool,s,fl,res);}
   else if(m.cool!=cool){Tx t(*this);rim(c,st,cool,s,fl,res);tag(c,st,s,res);m.cool=cool;}}
 }

public:
 void begin(lgfx::LovyanGFX*display,int centerX,int centerY){d=display;cx=centerX;cy=centerY;forget();}
 void setThumbs(const uint16_t*p){thumbs_=p;for(auto&c:ch_)c.drawn=false;}   // 10 枠 × 48x48 の RGB565（0xf81f が透過）
 Mode mode()const{return mode_;}
 // 画面の種類が変わった: 全面を黒にして、輪を作り直す（次のフレームから少しずつ描く）
 void setMode(Mode m){if(m==mode_||!d)return;mode_=m;{Tx t(*this);d->fillScreen(0);mark(0,0,d->width(),d->height());}stats.fullClears++;forget();}
 // 全面を消して作り直す（輪の内側を別の画面が塗り替えた後など）
 void reset(Mode m){mode_=Mode::None;setMode(m);if(m==Mode::None&&d){Tx t(*this);d->fillScreen(0);mark(0,0,d->width(),d->height());forget();}}
 void flash(int slot,uint32_t now){flashSlot_=slot;flashUntil_=now+140;}

 // ---- 戦闘 ----
 // 上の操作の当たり判定（中心からの相対）
 static Tap hitBattle(int dx,int dy){return chaos::ring::hitTop(dx,dy);}
 // 枠の状態（chaos::ring::Slot）。予約・出撃の判定（RuntimeApp.cpp）も同じ値を使う
 static uint8_t slotState(const chaos::Combat&b,const Deck&dk,int i){using namespace chaos::ring;if(!dk.valid[i])return kSlotEmpty;if(b.done)return kSlotBlocked;if(b.deckCooldown[i])return kSlotWait;if(b.energy<int(dk.cost[i]))return kSlotPoor;if(b.sideUnits(0)>=chaos::kSideLimit)return kSlotBlocked;return kSlotReady;}
 void battle(const chaos::Combat&b,const BattleExtras&x,uint32_t now){using namespace chaos::ring;using namespace ui;if(mode_!=Mode::Battle)return;stats.frames++;char t[32];
  // 目盛りと針: ため時間の間は針が一周する。満ちたら全部が琥珀に光り、12 時の針が瞬く
  {uint8_t want[kTicks];uint32_t total=abilityTotal(x.ability);bool usable=!b.done&&!b.abilityCooldown&&!b.abilityActive&&b.settings.baseLevel>=abilityLevel(x.ability)&&b.energy>=abilityCost(x.ability);
   if(b.abilityCooldown){int h=handTick(b.abilityCooldown,total);for(int i=0;i<kTicks;i++)want[i]=i<h?1:i==h?3:0;}
   else{memset(want,usable?2:1,sizeof want);want[0]=usable&&((now/350)&1)?2:3;}
   ticks(want,15);}
  // エネルギー（上）と、選んだ枠のコストの目印
  int full=energyFull(deck.maxCost);gauge(energySeg_,quant(float(b.energy)/full,kEnergySegs),kEnergySegs,kEnergyA0,kEnergySpan,kSand,false);
  {int cost=deck.valid[sel]?deck.cost[sel]:0;int n=cost*kEnergySegs*10/full;if(n!=notch_){Tx tx(*this);if(notch_>=0){float a=kEnergyA0+kEnergySpan*notch_/(kEnergySegs*10.f);quad(kNotchR0,kNotchR1,a-1.6f,a+1.6f,0);}if(cost){float a=kEnergyA0+kEnergySpan*n/(kEnergySegs*10.f);quad(kNotchR0,kNotchR1,a-1.2f,a+1.2f,kInk);}notch_=n;}}
  if(b.energy!=energyNum_){Tx tx(*this);rect(-38,-202,76,25,0);snprintf(t,sizeof t,"%d",b.energy);text(0,-190,t,kSand,3);energyNum_=b.energy;}
  // 両要塞の耐久（左が自軍・右が敵）。減ると弧が縮み、色が変わる
  {float r=b.ownMaxHp>0?b.ownHp/b.ownMaxHp:0;int tier=hpTier(r);gauge(ownSeg_,quant(r,kHpSegs),kHpSegs,kOwnA0,kOwnSpan,tier==2?kRust:tier==1?kAmber:kOlive,tier!=ownTier_);ownTier_=tier;
   int pct=int(r*100+.5f);if(pct>99)pct=99;if(pct!=ownPct_){Tx tx(*this);rect(-162,-124,24,18,0);snprintf(t,sizeof t,"%d",pct);text(-150,-115,t,tier==2?kRust:tier==1?kAmber:kOlive,2);ownPct_=pct;}}
  {float r=b.stage.baseHp>0?b.enemyHp/float(b.stage.baseHp):0;int tier=hpTier(r);gauge(enemySeg_,quant(r,kHpSegs),kHpSegs,kEnemyA0,kEnemySpan,tier==2?kSand:kRust,tier!=enemyTier_);enemyTier_=tier;
   int pct=int(r*100+.5f);if(pct>99)pct=99;if(pct!=enemyPct_){Tx tx(*this);rect(138,-124,24,18,0);snprintf(t,sizeof t,"%d",pct);text(150,-115,t,tier==2?kSand:kRust,2);enemyPct_=pct;}}
  // 特技のボタン（押す = 撃つ。A の長押しと同じ）と切り替え
  {Tone tone;if(b.abilityActive){snprintf(t,sizeof t,"%s ...",x.abilityName);tone=Tone::Warn;}else if(b.abilityCooldown){snprintf(t,sizeof t,"%s %us",x.abilityName,unsigned(b.abilityCooldown/1000+1));tone=Tone::Off;}
   else if(b.settings.baseLevel<abilityLevel(x.ability)){snprintf(t,sizeof t,"%s LOCK",x.abilityName);tone=Tone::Off;}else if(b.energy<abilityCost(x.ability)){snprintf(t,sizeof t,"%s E%d",x.abilityName,abilityCost(x.ability));tone=Tone::Off;}else{snprintf(t,sizeof t,"%s READY",x.abilityName);tone=Tone::Primary;}
   if(strcmp(t,pill_)||uint8_t(tone)!=pillTone_){Tx tx(*this);chip(-100,-172,144,34,t,tone);snprintf(pill_,sizeof pill_,"%s",t);if(pillTone_==kUnknown)chip(50,-172,36,34,">",Tone::Normal);pillTone_=uint8_t(tone);}}
  // AUTO・収入強化・帰還
  {const char*s[3];Tone tone[3];char inc[16];int cost=100+b.incomeLevel*60;tone[0]=b.autoMode?Tone::On:Tone::Normal;
   s[0]="AUTO";if(b.incomeLevel>=8)snprintf(inc,sizeof inc,"INC MAX");else snprintf(inc,sizeof inc,"INC+%d",cost);s[1]=inc;tone[1]=b.incomeLevel>=8||b.energy<cost?Tone::Off:Tone::Normal;s[2]=x.retreatArmed?"SURE?":"RETREAT";tone[2]=x.retreatArmed?Tone::Warn:Tone::Normal;
   static constexpr int X[3]={-134,-64,38},W[3]={64,96,96};for(int i=0;i<3;i++)if(strcmp(s[i],chipText_[i])||uint8_t(tone[i])!=chipTone_[i]){Tx tx(*this);chip(X[i],-132,W[i],34,s[i],tone[i]);snprintf(chipText_[i],sizeof chipText_[i],"%s",s[i]);chipTone_[i]=uint8_t(tone[i]);}}
  // 10 枠の点（下の輪）と、選んだ枠の目印
  for(int i=0;i<kSlots;i++){uint8_t s=slotState(b,deck,i);if(s==pip_[i])continue;Tx tx(*this);float a=kPipA0+kPipStep*i;quad(kGaugeR0,kGaugeR1,a-kPipWidth/2,a+kPipWidth/2,s==1?kSand:s==2?kSteel:s==0?kPanel:kOff);pip_[i]=s;}
  if(selPip_!=sel){Tx tx(*this);if(selPip_>=0){float a=kPipA0+kPipStep*selPip_;quad(kNotchR0,kNotchR1,a-kPipWidth/2,a+kPipWidth/2,0);}float a=kPipA0+kPipStep*sel;quad(kNotchR0,kNotchR1,a-kPipWidth/2,a+kPipWidth/2,kInk);selPip_=sel;}
  // 出撃の枠と、帯のすぐ下の 1 行（左 = 選んだ枠の武器名とコスト・右 = 状態。知らせが出ている間は 1 行ぜんぶが知らせ）
  pads(b,now);
  {int i=sel;uint8_t s=slotState(b,deck,i);char a[32],c[32];uint16_t color=kSand;const bool res=reserve.has(i);const int y=kInfoY0+kInfoH/2;
   if(x.notice&&x.notice[0]){if(strncmp(x.notice,noticeRaw_,sizeof noticeRaw_-1)){snprintf(noticeRaw_,sizeof noticeRaw_,"%s",x.notice);noticeAt_=now;}
    noticeLine(x.notice,now-noticeAt_,a,sizeof a);if(strcmp(a,notice_)){Tx tx(*this);rect(-178,kInfoY0,356,kInfoH,0);text(0,y,a,kAmber,2);snprintf(notice_,sizeof notice_,"%s",a);info1_[0]=info2_[0]=char(1);}}
   else{if(notice_[0]!=char(1)){Tx tx(*this);rect(-178,kInfoY0,356,kInfoH,0);notice_[0]=char(1);noticeRaw_[0]=0;}
    if(!deck.valid[i]){snprintf(a,sizeof a,"SLOT %d",i+1);snprintf(c,sizeof c,"EMPTY");color=kDim;}
    else{snprintf(a,sizeof a,"%.8s E%u",deck.name[i]?deck.name[i]:"",unsigned(deck.cost[i]));const char*r=res?"RSV ":"";
     if(s==kSlotWait){snprintf(c,sizeof c,"%s%u.%us",r,unsigned(b.deckCooldown[i]/1000),unsigned(b.deckCooldown[i]%1000/100));color=kSteel;}else if(s==kSlotPoor){snprintf(c,sizeof c,"%sE-%d",r,int(deck.cost[i])-b.energy);color=kRust;}
     else if(s==kSlotBlocked){if(b.done)snprintf(c,sizeof c,"END");else snprintf(c,sizeof c,"%sFULL %u/%u",r,unsigned(b.sideUnits(0)),unsigned(chaos::kSideLimit));color=kAmber;}else snprintf(c,sizeof c,"READY U%u/%u",unsigned(b.sideUnits(0)),unsigned(chaos::kSideLimit));
     if(res)color=kAmber;}
    // 左右を別々に覚える（待ち時間の数字が動いても、描き直すのは右の半分だけ）
    if(strcmp(a,info1_)){Tx tx(*this);rect(-178,kInfoY0,170,kInfoH,0);text(-8,y,a,kInk,2,lgfx::textdatum_t::middle_right);snprintf(info1_,sizeof info1_,"%s",a);}
    if(strcmp(c,info2_)||color!=info2Color_){Tx tx(*this);rect(8,kInfoY0,170,kInfoH,0);text(8,y,c,color,2,lgfx::textdatum_t::middle_left);snprintf(info2_,sizeof info2_,"%s",c);info2Color_=color;}}}
 }

 // ---- ハンガー: 輪が作戦のダイヤル（12 時が作戦 1。解放済みが点き、選んだ作戦に印）----
 void hangar(int stage,int unlocked){using namespace chaos::ring;using namespace ui;if(mode_!=Mode::Hangar)return;stats.frames++;idleTicks();
  int budget=25,i=0;while(i<100&&budget>0){uint8_t want=i+1==stage?2:i<unlocked?(chaos::kStages[i].bossPercent?3:1):0;if(dial_[i]==want){i++;continue;}Tx t(*this);int run=0;
   while(i<100&&budget>0&&run<10){uint8_t w=i+1==stage?2:i<unlocked?(chaos::kStages[i].bossPercent?3:1):0;if(dial_[i]==w)break;float a=i*3.6f;quad(kGaugeR0,kGaugeR1,a-1.7f,a+1.7f,0);quad(kGaugeR0,kGaugeR1,a-1.25f,a+1.25f,w==2?kSand:w==3?rgb(150,108,44):w==1?kSteel:kOff);dial_[i]=w;i++;run++;budget--;}}
  if(dialSel_!=stage){Tx t(*this);if(dialSel_>0){float a=(dialSel_-1)*3.6f;quad(kNotchR0,kNotchR1,a-3.f,a+3.f,0);}float a=(stage-1)*3.6f;quad(kNotchR0,kNotchR1,a-2.4f,a+2.4f,kInk);dialSel_=stage;}
  if(dialNum_!=stage||dialUnlocked_!=unlocked){char b[24];Tx t(*this);rect(-78,-176,156,52,0);snprintf(b,sizeof b,"%03d",stage);text(0,-161,b,kSand,3);snprintf(b,sizeof b,chaos::kStages[stage-1].bossPercent?"/%03d BOSS":"/%03d",unlocked);text(0,-135,b,chaos::kStages[stage-1].bossPercent?kAmber:kDim,2);dialNum_=stage;dialUnlocked_=unlocked;}
 }

 // ---- 物語: 喋っている人の側の輪を光らせる（side: 0 = 喋り手が画面に居ない・1 = 左・2 = 右）。絵と文字は RoundUi.h ----
 // 点滅はさせない。喋り手が替わったときだけ描く（9 時と 3 時の弧。喋っている側が琥珀・もう片方は消灯）
 void story(int side){using namespace chaos::ring;using namespace ui;if(mode_!=Mode::Story)return;stats.frames++;idleTicks();
  if(side!=commSide_){Tx t(*this);for(int i=0;i<3;i++){float a=64+i*14.f;quad(kGaugeR0,kGaugeR1,a,a+11.f,side==2?kAmber:kOff);quad(kGaugeR0,kGaugeR1,-a-11.f,-a,side==1?kAmber:kOff);}commSide_=side;}
 }

 // ---- そのほかの画面: 目盛りだけ ----
 void plain(){if(mode_!=Mode::Plain)return;stats.frames++;idleTicks();}
};
}
