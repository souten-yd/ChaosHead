#pragma once
// 丸い画面（M5Stack StopWatch・466x466）のまわりの輪に描く操作盤と計器。CHAOS_STOPWATCH の版だけが使う（CoreS3 では含めない）。
//   戦闘: 上にエネルギーの弧・左右に両要塞の耐久の弧・一周 60 本の目盛りを要塞の特技のため時間の針が回る・下に回す弾倉（編成 10 枠）。
//   ハンガー: 輪が作戦 100 個のダイヤル。物語: 上に話者の丸い通信窓。どの画面でも下に黄 A・青 B の割り当て。
// 速さの決まり（docs/STOPWATCH.md）: 画面は PSRAM の枠で、1 回の startWrite〜endWrite で「触った範囲を囲む四角」だけがパネルへ送られる。
//   ・輪は変わった部品だけを描く（描いた状態を覚えて比べる）。部品 1 つ = 転送 1 回 = 小さな四角。
//   ・弧は fillArc を使わず、刻みごとの小さな四角形（三角 2 枚）で描く（fillArc は半径ぶんの行を毎回なめる）。
//   ・目盛り・ダイヤルの塗り直しは 1 フレームあたりの本数に上限を置く（一周ぶんの転送を 1 フレームに集めない）。
// 決まり（角度・弾倉・振動）は runtime/RingLogic.h。描く相手は lgfx::LovyanGFX（実機は M5.Display、host の見本は LGFX_Sprite）。
#include "Ui.h"
#include "../runtime/Combat.h"
#include "../runtime/RingLogic.h"
#include <string.h>
#include <stdio.h>
namespace device {
class RingHud {
public:
 enum class Mode:uint8_t{None,Plain,Hangar,Story,Battle};
 enum class Tap:uint8_t{None,Fire,Cycle,Auto,Boost,Retreat,Diag,Vib};
 struct Hint{char key;const char*label;};   // key: 'A'・'B' = 押す、'a'・'b' = 長押し
 // 戦闘の、Combat に無い分（画面側の状態）
 struct BattleExtras{const char*abilityName="";uint8_t ability=0;bool practice=false,retreatArmed=false;};
 struct Deck{uint16_t cost[chaos::ring::kSlots]{};uint16_t coolTotal[chaos::ring::kSlots]{};const char*name[chaos::ring::kSlots]{};bool valid[chaos::ring::kSlots]{};int maxCost=0;};
 struct Stats{uint32_t frames=0,flushes=0,fullClears=0;uint64_t px=0;void reset(){*this=Stats{};}};
 static constexpr int kThumb=48;
 Stats stats;chaos::ring::Wheel wheel;Deck deck;
private:
 using R=chaos::ring::Chamber;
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
 char line2_[28],pill_[20],chipText_[3][16],info1_[32],info2_[16];uint8_t pillTone_=kUnknown,chipTone_[3];uint16_t info2Color_=0;
 struct ChamberDrawn{int16_t x,y;uint8_t r,state,cool;bool drawn,sel,flash;};ChamberDrawn ch_[chaos::ring::kSlots];
 uint32_t flashUntil_=0;int flashSlot_=-1;
 uint8_t dial_[100];int dialSel_=-1,dialNum_=-1,dialUnlocked_=-1;
 const void*comm_=nullptr;int commSpeaker_=-2,commLevel_=-1;
 const Hint*hints_=nullptr;size_t hintCount_=0;char hintKey_[64];
 int vib_=-1;
 const uint16_t*thumbs_=nullptr;uint16_t row_[2*chaos::ring::kOuter/3]{};

 void forget(){memset(tick_,kUnknown,sizeof tick_);memset(pip_,kUnknown,sizeof pip_);memset(dial_,kUnknown,sizeof dial_);memset(chipTone_,kUnknown,sizeof chipTone_);
  energySeg_=notch_=ownSeg_=ownTier_=enemySeg_=enemyTier_=selPip_=energyNum_=ownPct_=enemyPct_=dialSel_=dialNum_=dialUnlocked_=commLevel_=vib_=-1;commSpeaker_=-2;comm_=nullptr;
  line2_[0]=pill_[0]=info1_[0]=info2_[0]=char(1);for(auto&c:chipText_)c[0]=char(1);pillTone_=kUnknown;info2Color_=0;for(auto&c:ch_)c=ChamberDrawn{};hintKey_[0]=char(1);}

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

 // ---- 弾倉 ----
 static uint8_t slotState(const chaos::Combat&b,const Deck&dk,int i){if(!dk.valid[i])return 0;if(b.done)return 4;if(b.deckCooldown[i])return 2;if(b.energy<int(dk.cost[i]))return 3;if(b.sideUnits(0)>=chaos::kSideLimit)return 4;return 1;} // 0 空・1 出せる・2 待ち・3 不足・4 上限/終了
 void eraseChamber(ChamberDrawn&c){if(!c.drawn)return;d->fillCircle(cx+c.x,cy+c.y,c.r+1,0);mark(cx+c.x-c.r-1,cy+c.y-c.r-1,2*c.r+3,2*c.r+3);c.drawn=false;}
 void rim(const R&c,uint8_t state,uint8_t cool,bool sel,bool flash){using namespace ui;int x=cx+c.x,y=cy+c.y,w=sel?3:2;
  uint16_t base=flash?kInk:state==1?kSand:state==2?kOff:state==3?rgb(110,60,48):state==4?rgb(120,92,44):kOff;
  d->fillArc(x,y,c.r,c.r-w+1,0.f,360.f,base);
  if(state==2&&cool)d->fillArc(x,y,c.r,c.r-w+1,-90.f,-90.f+360.f*cool/16.f,kSteel);   // 待ち: 残りが縁の弧で減っていく
  mark(x-c.r,y-c.r,2*c.r+1,2*c.r+1);}
 void drawChamber(const R&c,uint8_t state,uint8_t cool,bool sel,bool flash){using namespace ui;
  int ri=c.r-(sel?3:2),T=c.thumb,half=T/2;uint16_t bg=state==1?kPanelHi:kPanel;const uint16_t*src=thumbs_&&state?thumbs_+size_t(c.slot)*kThumb*kThumb:nullptr;
  for(int dy=-ri;dy<=ri;dy++){int hw=int(sqrtf(float(ri*ri-dy*dy)));int w=2*hw+1;bool dim=state!=1&&(dy&1);
   for(int k=0;k<w;k++){int px=k-hw;uint16_t v=bg;if(dim)v=kBg;else if(src){int tx=px+half,ty=dy+half+(sel?0:1);if(tx>=0&&tx<T&&ty>=0&&ty<T){uint16_t s=src[(ty*kThumb/T)*kThumb+tx*kThumb/T];if(s!=0xf81f)v=s;}}row_[k]=v;}
   d->pushImage(cx+c.x-hw,cy+c.y+dy,w,1,(const lgfx::rgb565_t*)row_);}
  rim(c,state,cool,sel,flash);
  auto&m=ch_[c.slot];m.x=int16_t(c.x);m.y=int16_t(c.y);m.r=uint8_t(c.r);m.state=state;m.cool=cool;m.sel=sel;m.flash=flash;m.drawn=true;}
 void magazine(const chaos::Combat&b,uint32_t now){using namespace chaos::ring;
  R lay[kSlots];uint8_t st[kSlots],cool[kSlots];bool moved=false;bool flashOn=flashSlot_>=0&&int32_t(now-flashUntil_)<0;if(!flashOn)flashSlot_=-1;
  for(int i=0;i<kSlots;i++){lay[i]=chamber(wheel,i);st[i]=slotState(b,deck,i);cool[i]=st[i]==2&&deck.coolTotal[i]?uint8_t(quant(float(b.deckCooldown[i])/deck.coolTotal[i],16)):0;
   auto&m=ch_[i];if(m.drawn!=lay[i].visible||(m.drawn&&(m.x!=lay[i].x||m.y!=lay[i].y||m.r!=lay[i].r)))moved=true;}
  if(moved){Tx t(*this);for(auto&m:ch_)eraseChamber(m);
   // 小さい枠から描く（6 時の大きい枠がいちばん上）
   for(int pass=0;pass<2;pass++)for(int i=0;i<kSlots;i++){if(!lay[i].visible)continue;bool sel=i==wheel.sel;if((pass==1)!=sel)continue;drawChamber(lay[i],st[i],cool[i],sel&&!wheel.moving(),flashOn&&i==flashSlot_);}
   return;}
  for(int i=0;i<kSlots;i++){if(!lay[i].visible)continue;auto&m=ch_[i];bool sel=i==wheel.sel,fl=flashOn&&i==flashSlot_;
   if(m.state!=st[i]||m.sel!=sel||m.flash!=fl){Tx t(*this);eraseChamber(m);drawChamber(lay[i],st[i],cool[i],sel,fl);}
   else if(m.cool!=cool[i]){Tx t(*this);rim(lay[i],st[i],cool[i],sel,fl);m.cool=cool[i];}}
 }

 // ---- 下の A・B の割り当て ----
 void drawHints(){using namespace ui;Tx t(*this);rect(-150,130,300,21,0);rect(-111,153,222,21,0);
  for(int rowNo=0;rowNo<2;rowNo++){int total=0,n=0;for(size_t i=0;i<hintCount_;i++){bool hold=hints_[i].key>='a';if(int(hold)!=rowNo)continue;total+=24+int(strlen(hints_[i].label))*12;n++;}if(!n)continue;total+=(n-1)*16;int x=-total/2,y=rowNo?163:140;
   for(size_t i=0;i<hintCount_;i++){bool hold=hints_[i].key>='a';if(int(hold)!=rowNo)continue;bool a=hints_[i].key=='A'||hints_[i].key=='a';uint16_t c=a?rgb(232,196,60):rgb(70,130,220);
    // 押す = 塗った丸、長押し = 二重の丸
    if(hold){d->drawCircle(cx+x+9,cy+y,9,c);d->fillCircle(cx+x+9,cy+y,6,c);}else d->fillCircle(cx+x+9,cy+y,9,c);
    char k[2]={a?'A':'B',0};text(x+10,y+1,k,kBg,hold?1:2);text(x+24,y+1,hints_[i].label,hold?kDim:kInk,2,lgfx::textdatum_t::middle_left);x+=24+int(strlen(hints_[i].label))*12+16;}}}
public:
 void begin(lgfx::LovyanGFX*display,int centerX,int centerY){d=display;cx=centerX;cy=centerY;forget();}
 void setThumbs(const uint16_t*p){thumbs_=p;for(auto&c:ch_)c.state=kUnknown;}   // 10 枠 × 48x48 の RGB565（0xf81f が透過）
 Mode mode()const{return mode_;}
 // 画面の種類が変わった: 全面を黒にして、輪を作り直す（次のフレームから少しずつ描く）
 void setMode(Mode m){if(m==mode_||!d)return;mode_=m;{Tx t(*this);d->fillScreen(0);mark(0,0,d->width(),d->height());}stats.fullClears++;forget();hints_=nullptr;hintCount_=0;}
 void flash(int slot,uint32_t now){flashSlot_=slot;flashUntil_=now+140;}
 void setHints(const Hint*h,size_t n){if(mode_==Mode::Battle||mode_==Mode::None)return;char key[64];size_t o=0;for(size_t i=0;i<n&&o+2<sizeof key;i++){key[o++]=h[i].key;for(const char*p=h[i].label;*p&&o+2<sizeof key;p++)key[o++]=*p;}key[o]=0;
  if(!strcmp(key,hintKey_))return;memcpy(hintKey_,key,o+1);hints_=h;hintCount_=n;drawHints();}

 // ---- 戦闘 ----
 // 上の操作の当たり判定（中心からの相対）
 static Tap hitBattle(int dx,int dy){
  if(dy>=-170&&dy<-132){if(dx>=-102&&dx<46)return Tap::Fire;if(dx>=48&&dx<92)return Tap::Cycle;}
  if(dy>=-130&&dy<-92){if(dx>=-136&&dx<-68)return Tap::Auto;if(dx>=-66&&dx<34)return Tap::Boost;if(dx>=36&&dx<136)return Tap::Retreat;}
  if(dy>=-205&&dy<-174&&dx>=-44&&dx<44)return Tap::Diag;return Tap::None;}
 void battle(const chaos::Combat&b,const BattleExtras&x,uint32_t now){using namespace chaos::ring;using namespace ui;if(mode_!=Mode::Battle)return;stats.frames++;char t[32];
  // 目盛りと針: ため時間の間は針が一周する。満ちたら全部が琥珀に光り、12 時の針が瞬く
  {uint8_t want[kTicks];uint32_t total=abilityTotal(x.ability);bool usable=!b.done&&!b.abilityCooldown&&!b.abilityActive&&b.settings.baseLevel>=abilityLevel(x.ability)&&b.energy>=abilityCost(x.ability);
   if(b.abilityCooldown){int h=handTick(b.abilityCooldown,total);for(int i=0;i<kTicks;i++)want[i]=i<h?1:i==h?3:0;}
   else{memset(want,usable?2:1,sizeof want);want[0]=usable&&((now/350)&1)?2:3;}
   ticks(want,15);}
  // エネルギー（上）と、選んだ枠のコストの目印
  int full=energyFull(deck.maxCost);gauge(energySeg_,quant(float(b.energy)/full,kEnergySegs),kEnergySegs,kEnergyA0,kEnergySpan,kSand,false);
  {int cost=deck.valid[wheel.sel]?deck.cost[wheel.sel]:0;int n=cost*kEnergySegs*10/full;if(n!=notch_){Tx tx(*this);if(notch_>=0){float a=kEnergyA0+kEnergySpan*notch_/(kEnergySegs*10.f);quad(kNotchR0,kNotchR1,a-1.6f,a+1.6f,0);}if(cost){float a=kEnergyA0+kEnergySpan*n/(kEnergySegs*10.f);quad(kNotchR0,kNotchR1,a-1.2f,a+1.2f,kInk);}notch_=n;}}
  if(b.energy!=energyNum_){Tx tx(*this);rect(-38,-202,76,25,0);snprintf(t,sizeof t,"%d",b.energy);text(0,-190,t,kSand,3);energyNum_=b.energy;}
  // 両要塞の耐久（左が自軍・右が敵）。減ると弧が縮み、色が変わる
  {float r=b.ownMaxHp>0?b.ownHp/b.ownMaxHp:0;int tier=hpTier(r);gauge(ownSeg_,quant(r,kHpSegs),kHpSegs,kOwnA0,kOwnSpan,tier==2?kRust:tier==1?kAmber:kOlive,tier!=ownTier_);ownTier_=tier;
   int pct=int(r*100+.5f);if(pct!=ownPct_){Tx tx(*this);rect(-203,-14,40,28,0);text(-183,-8,"BASE",kDim);snprintf(t,sizeof t,"%d",pct);text(-183,5,t,tier==2?kRust:tier==1?kAmber:kOlive,2);ownPct_=pct;}}
  {float r=b.stage.baseHp>0?b.enemyHp/float(b.stage.baseHp):0;int tier=hpTier(r);gauge(enemySeg_,quant(r,kHpSegs),kHpSegs,kEnemyA0,kEnemySpan,tier==2?kSand:kRust,tier!=enemyTier_);enemyTier_=tier;
   int pct=int(r*100+.5f);if(pct!=enemyPct_){Tx tx(*this);rect(164,-14,40,28,0);text(184,-8,"FOE",kDim);snprintf(t,sizeof t,"%d",pct);text(184,5,t,tier==2?kSand:kRust,2);enemyPct_=pct;}}
  // 作戦番号と出撃数
  snprintf(t,sizeof t,"%s %03d   U %u/%u",x.practice?"DRILL":"OP",int(b.stage.id),unsigned(b.sideUnits(0)),unsigned(chaos::kSideLimit));
  if(strcmp(t,line2_)){Tx tx(*this);rect(-70,-89,140,13,0);text(0,-82,t,b.sideUnits(0)>=chaos::kSideLimit?kAmber:kDim);snprintf(line2_,sizeof line2_,"%s",t);}
  // 特技のボタン（押す = 撃つ。A の長押しと同じ）と切り替え
  {Tone tone;if(b.abilityActive){snprintf(t,sizeof t,"%s ...",x.abilityName);tone=Tone::Warn;}else if(b.abilityCooldown){snprintf(t,sizeof t,"%s %us",x.abilityName,unsigned(b.abilityCooldown/1000+1));tone=Tone::Off;}
   else if(b.settings.baseLevel<abilityLevel(x.ability)){snprintf(t,sizeof t,"%s LOCK",x.abilityName);tone=Tone::Off;}else if(b.energy<abilityCost(x.ability)){snprintf(t,sizeof t,"%s E%d",x.abilityName,abilityCost(x.ability));tone=Tone::Off;}else{snprintf(t,sizeof t,"%s READY",x.abilityName);tone=Tone::Primary;}
   if(strcmp(t,pill_)||uint8_t(tone)!=pillTone_){Tx tx(*this);chip(-100,-168,144,34,t,tone);snprintf(pill_,sizeof pill_,"%s",t);if(pillTone_==kUnknown)chip(50,-168,36,34,">",Tone::Normal);pillTone_=uint8_t(tone);}}
  // AUTO・収入強化・帰還
  {const char*s[3];Tone tone[3];char inc[16];int cost=100+b.incomeLevel*60;tone[0]=b.autoMode?Tone::On:Tone::Normal;
   s[0]="AUTO";if(b.incomeLevel>=8)snprintf(inc,sizeof inc,"INC MAX");else snprintf(inc,sizeof inc,"INC+%d",cost);s[1]=inc;tone[1]=b.incomeLevel>=8||b.energy<cost?Tone::Off:Tone::Normal;s[2]=x.retreatArmed?"SURE?":"RETREAT";tone[2]=x.retreatArmed?Tone::Warn:Tone::Normal;
   static constexpr int X[3]={-134,-64,38},W[3]={64,96,96};for(int i=0;i<3;i++)if(strcmp(s[i],chipText_[i])||uint8_t(tone[i])!=chipTone_[i]){Tx tx(*this);chip(X[i],-128,W[i],34,s[i],tone[i]);snprintf(chipText_[i],sizeof chipText_[i],"%s",s[i]);chipTone_[i]=uint8_t(tone[i]);}}
  // 10 枠の点（下の輪）と、選んだ枠の目印
  for(int i=0;i<kSlots;i++){uint8_t s=slotState(b,deck,i);if(s==pip_[i])continue;Tx tx(*this);float a=kPipA0+kPipStep*i;quad(kGaugeR0,kGaugeR1,a-kPipWidth/2,a+kPipWidth/2,s==1?kSand:s==2?kSteel:s==0?kPanel:kOff);pip_[i]=s;}
  if(selPip_!=wheel.sel){Tx tx(*this);if(selPip_>=0){float a=kPipA0+kPipStep*selPip_;quad(kNotchR0,kNotchR1,a-kPipWidth/2,a+kPipWidth/2,0);}float a=kPipA0+kPipStep*wheel.sel;quad(kNotchR0,kNotchR1,a-kPipWidth/2,a+kPipWidth/2,kInk);selPip_=wheel.sel;}
  // 弾倉と、選んだ枠の説明
  magazine(b,now);
  {int i=wheel.sel;uint8_t s=slotState(b,deck,i);char a[32],c[16];uint16_t color=kSand;
   if(!deck.valid[i]){snprintf(a,sizeof a,"SLOT %d",i+1);snprintf(c,sizeof c,"EMPTY");color=kDim;}
   else{snprintf(a,sizeof a,"%s E%u",deck.name[i]?deck.name[i]:"",unsigned(deck.cost[i]));
    if(s==2){snprintf(c,sizeof c,"%u.%u",unsigned(b.deckCooldown[i]/1000),unsigned(b.deckCooldown[i]%1000/100));color=kSteel;}else if(s==3){snprintf(c,sizeof c,"E-%d",int(deck.cost[i])-b.energy);color=kRust;}else if(s==4){snprintf(c,sizeof c,b.done?"END":"FULL");color=kAmber;}else snprintf(c,sizeof c,"READY");}
   if(strcmp(a,info1_)){Tx tx(*this);rect(-84,76,168,18,0);text(0,85,a,kInk,2);snprintf(info1_,sizeof info1_,"%s",a);}
   if(strcmp(c,info2_)||color!=info2Color_){Tx tx(*this);rect(-48,96,96,18,0);text(0,105,c,color,2);snprintf(info2_,sizeof info2_,"%s",c);info2Color_=color;}}
 }

 // ---- ハンガー: 輪が作戦のダイヤル（12 時が作戦 1。解放済みが点き、選んだ作戦に印）----
 void hangar(int stage,int unlocked){using namespace chaos::ring;using namespace ui;if(mode_!=Mode::Hangar)return;stats.frames++;idleTicks();
  int budget=25,i=0;while(i<100&&budget>0){uint8_t want=i+1==stage?2:i<unlocked?(chaos::kStages[i].bossPercent?3:1):0;if(dial_[i]==want){i++;continue;}Tx t(*this);int run=0;
   while(i<100&&budget>0&&run<10){uint8_t w=i+1==stage?2:i<unlocked?(chaos::kStages[i].bossPercent?3:1):0;if(dial_[i]==w)break;float a=i*3.6f;quad(kGaugeR0,kGaugeR1,a-1.7f,a+1.7f,0);quad(kGaugeR0,kGaugeR1,a-1.25f,a+1.25f,w==2?kSand:w==3?rgb(150,108,44):w==1?kSteel:kOff);dial_[i]=w;i++;run++;budget--;}}
  if(dialSel_!=stage){Tx t(*this);if(dialSel_>0){float a=(dialSel_-1)*3.6f;quad(kNotchR0,kNotchR1,a-3.f,a+3.f,0);}float a=(stage-1)*3.6f;quad(kNotchR0,kNotchR1,a-2.4f,a+2.4f,kInk);dialSel_=stage;}
  if(dialNum_!=stage||dialUnlocked_!=unlocked){char b[24];Tx t(*this);rect(-78,-176,156,52,0);snprintf(b,sizeof b,"%03d",stage);text(0,-161,b,kSand,3);snprintf(b,sizeof b,chaos::kStages[stage-1].bossPercent?"/%03d BOSS":"/%03d",unlocked);text(0,-135,b,chaos::kStages[stage-1].bossPercent?kAmber:kDim,2);dialNum_=stage;dialUnlocked_=unlocked;}
 }

 // ---- 物語: 上に話者の丸い通信窓（立ち絵の顔のあたりを縮めて写す）と、声の強さの目盛り ----
 void story(const uint16_t*portrait,int speaker,int mouth){using namespace chaos::ring;using namespace ui;if(mode_!=Mode::Story)return;stats.frames++;idleTicks();
  const int wy=-163,wr=41;
  if(portrait!=comm_||speaker!=commSpeaker_){Tx t(*this);int ri=wr-3;
   for(int dy=-ri;dy<=ri;dy++){int hw=int(sqrtf(float(ri*ri-dy*dy))),w=2*hw+1;for(int k=0;k<w;k++){int px=k-hw;uint16_t v=(dy&3)==3?rgb(22,30,36):rgb(14,20,25);if(portrait){int sx=30+(px+40)*100/80,sy=(dy+40)*100/80;if(sx>=0&&sx<160&&sy>=0&&sy<160){uint16_t s=portrait[sy*160+sx];if(s!=0xf81f)v=s;}}row_[k]=v;}
    d->pushImage(cx-hw,cy+wy+dy,w,1,(const lgfx::rgb565_t*)row_);}
   d->fillArc(cx,cy+wy,wr,wr-2,0.f,360.f,portrait?kAmber:kLine);if(!portrait)text(0,wy,speaker<0?"STANDBY":"SOUND ONLY",kDim);mark(cx-wr,cy+wy-wr,2*wr+1,2*wr+1);
   comm_=portrait;commSpeaker_=speaker;}
  int level=mouth<=0?0:mouth>=5?3:mouth>=3?2:1;if(level!=commLevel_){Tx t(*this);for(int i=0;i<3;i++){uint16_t c=i<level?kAmber:kOff;float a=14+i*5.f;quad(kGaugeR0,kGaugeR1,a,a+3.4f,c);quad(kGaugeR0,kGaugeR1,-a-3.4f,-a,c);}commLevel_=level;}
 }

 // ---- そのほかの画面: 目盛りだけ。設定の画面では振動の切り替え ----
 static Tap hitPlain(int dx,int dy){return dy>=-180&&dy<-136&&dx>=-62&&dx<62?Tap::Vib:Tap::None;}
 void plain(bool showVib,bool vibOn){if(mode_!=Mode::Plain)return;stats.frames++;idleTicks();int v=showVib?(vibOn?2:1):0;if(v!=vib_){Tx t(*this);rect(-58,-176,116,36,0);if(showVib)chip(-56,-175,112,34,vibOn?"VIB ON":"VIB OFF",vibOn?ui::Tone::On:ui::Tone::Off);vib_=v;}}
};
}
