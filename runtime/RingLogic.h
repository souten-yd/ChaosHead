#pragma once
// 丸い画面（M5Stack StopWatch）の輪の操作盤の決まり（角度・出撃の枠の並びと予約・計器の刻み・振動の型）。Arduino にも M5GFX にも依らない（試験は tests/ring_logic_test.cpp）。
// 描画は ChaosHead/RingHud.h。戦闘の中身（Combat）は読むだけで、ここでは変えない。
// 角度は「時計の角度」: 12 時が 0 度・時計回りに増える（3 時 = 90・6 時 = 180・9 時 = 270）。座標は画面の中心からの相対（x 右・y 下）。
#include <cmath>
#include <cstddef>
#include <cstdint>
namespace chaos { namespace ring {
constexpr float kPi=3.14159265f;
constexpr int kSlots=10;            // 編成の枠
constexpr int kOuter=205;           // 文字が使える外側の半径（その外は目盛りと計器の輪。戦闘の下の弧だけは出撃の枠が kPadEdge まで使う）
constexpr int kScreenR=233;         // 見える画面の縁の半径
constexpr int kTickR0=207,kTickR1=211;   // ストップウォッチの目盛り（60 本）
constexpr int kNotchR0=212,kNotchR1=215; // エネルギーの目印・選んだ枠の目印
constexpr int kGaugeR0=217,kGaugeR1=232; // 計器の輪
constexpr int kTicks=60;
// 計器の刻み（描くのは変わった刻みだけ）
constexpr int kEnergySegs=40,kHpSegs=28;
constexpr float kEnergyA0=300,kEnergySpan=120;   // 上: 10 時 → 2 時へ時計回りに満ちる
constexpr float kOwnA0=240,kOwnSpan=56;          // 左: 8 時 → 10 時へ（下から上へ）
constexpr float kEnemyA0=120,kEnemySpan=-56;     // 右: 4 時 → 2 時へ（下から上へ）

struct Polar{float r,a;};
inline float wrap360(float a){a=std::fmod(a,360.f);return a<0?a+360.f:a;}
// 画面の点（中心からの相対）→ 半径と時計の角度
inline Polar polar(float dx,float dy){float a=std::atan2(dx,-dy)*180.f/kPi;return {std::sqrt(dx*dx+dy*dy),wrap360(a)};}
// 時計の角度と半径 → 点
inline void point(float a,float r,float&dx,float&dy){float t=a*kPi/180.f;dx=std::sin(t)*r;dy=-std::cos(t)*r;}
// b から a への最短の差（-180〜180）。指が時計回りに動いたら正
inline float angDiff(float a,float b){float d=wrap360(a-b);return d>180.f?d-360.f:d;}
inline int clampInt(int v,int lo,int hi){return v<lo?lo:v>hi?hi:v;}
inline int quant(float ratio,int steps){if(!(ratio>0))return 0;if(ratio>=1)return steps;int n=int(ratio*steps+.5f);return n<1?1:n>steps?steps:n;} // 0 でない値は 1 刻み以上（残りわずかでも弧が見える）

// ---- 戦闘の画面の区切り（中心からの相対）。上 = 特技・AUTO などのボタン、中 = 戦場の帯、下 = 知らせの 1 行と出撃の枠 ----
constexpr int kBandY0=-96,kBandY1=80;       // 戦場の帯（kBandY0 <= dy < kBandY1。canvas の行 25〜165 を 1.25 倍・中心は 8 上）
constexpr int kInfoY0=82,kInfoH=18;         // 帯のすぐ下の 1 行（選んだ枠の武器名・コスト・状態／知らせ）
constexpr int kInfoChars=29;                // その 1 行に入る字数（12px の字。y=100 の弦は半分で 177）
// 上の操作の当たり判定。描く側（RingHud.h の battle）と同じ四角
enum class Top:uint8_t{None,Fire,Cycle,Auto,Boost,Retreat,Diag};
inline Top hitTop(int dx,int dy){
 if(dy>=-174&&dy<-136){if(dx>=-102&&dx<46)return Top::Fire;if(dx>=48&&dx<92)return Top::Cycle;}
 if(dy>=-134&&dy<-97){if(dx>=-136&&dx<-68)return Top::Auto;if(dx>=-66&&dx<34)return Top::Boost;if(dx>=36&&dx<136)return Top::Retreat;}
 if(dy>=-205&&dy<-175&&dx>=-44&&dx<44)return Top::Diag;return Top::None;}

// ---- 出撃の枠（編成 10 枠を常に全部見せる。どの枠も 1 回叩けば出撃）----
// 帯の下の弓形を、画面の縁の近く（半径 kPadEdge）まで使う（下の弧の目盛りと、以前あった 10 枠の状態の点は出さない）。
//   上の段: 3 枠を横に（中心 dy 130・dx -58 / 0 / 58）
//   下の弧: 7 枠を縁に沿って（中心は半径 203・6 時から ±16.4 度ずつ・両端は ±49.2 度）
// 番号は見た目の読む順: 弧の両端は上の段とほぼ同じ高さなので、上の 5 つ（弧の左端・上の段 3 つ・弧の右端）が枠 1〜5、
// 残りの弧の 5 つが左から枠 6〜10。
// 1 枠 = 半径 28（直径 57）の丸。コストは丸の中の下の帯に入れる（丸の外へは何も描かない）。
// 半径 28 は、下の弧に 7 枠を置いて両端の枠が帯の下の 1 行に掛からない、いちばん大きい値（29 では 7 枠が入らない。試験が確かめる）。
constexpr int kPadR=28,kPadTop=3,kPadTopY=130,kPadTopPitch=58,kPadArcR=203,kPadEdge=kPadArcR+kPadR;
constexpr float kPadArcStep=16.4f;
constexpr int kPadTagY0=1;                 // コストの帯: 丸の中の、中心から +1 より下
constexpr float kPadHitR=36;               // 指の当たり: 中心からこの距離まで（重なる所は近い方の枠。縁の外へはみ出た指も拾う）
// 下の弧で出さない目盛り（60 本のうち。枠と重なる 126〜234 度）
constexpr int kTickHide0=21,kTickHide1=39;
inline bool tickHidden(int i){return i>=kTickHide0&&i<=kTickHide1;}
struct Pad{int slot,row,x,y;};   // row: 0 = 上の段・1 = 下の弧
inline Pad pad(int slot){Pad p{};p.slot=slot;p.row=slot>=1&&slot<=kPadTop?0:1;
 if(!p.row){p.x=(slot-1-(kPadTop-1)/2)*kPadTopPitch;p.y=kPadTopY;return p;}
 const int n=kSlots-kPadTop,k=slot==0?0:slot==kPadTop+1?n-1:slot-kPadTop-1;   // 弧の上で左から何番目か（枠 1 = 左端・枠 5 = 右端・枠 6〜10 = その間）
 float dx,dy;point(180.f-(float(k)-(n-1)/2.f)*kPadArcStep,float(kPadArcR),dx,dy);p.x=int(std::lround(dx));p.y=int(std::lround(dy));return p;}
// 点がどの枠の上か（-1 = どれでもない）。帯の下の 1 行より上は拾わない
inline int hitPad(float dx,float dy){if(dy<float(kInfoY0+kInfoH))return -1;int best=-1;float bestD=kPadHitR*kPadHitR;
 for(int i=0;i<kSlots;i++){Pad p=pad(i);float ex=dx-p.x,ey=dy-p.y,d=ex*ex+ey*ey;if(d<=bestD){bestD=d;best=i;}}return best;}

// 枠の状態（RingHud::slotState が Combat から作る）
enum Slot:uint8_t{kSlotEmpty=0,kSlotReady=1,kSlotWait=2,kSlotPoor=3,kSlotBlocked=4};   // 空・出せる・待ち時間・エネルギー不足・上限か戦闘終了
// 出撃の予約。出せない枠（待ち時間・エネルギー不足）を叩くと予約し、出せるようになったフレームで自動で出す。
// 予約は 1 枠だけ（別の枠を予約すると移る）。同じ枠をもう一度叩くと取り消し。戦闘が終わったら clear()。
enum class PadTap:uint8_t{Deploy,Reserved,Cancelled,Denied};
struct Reserve{
 int slot=-1;
 void clear(){slot=-1;}
 bool has(int i)const{return slot==i&&i>=0;}
 // 枠 i を叩いた（A ボタンで選んだ枠を押したのも同じ）。state は今のその枠の状態
 PadTap tap(int i,uint8_t state){
  if(i<0||i>=kSlots)return PadTap::Denied;
  if(state==kSlotReady){if(slot==i)slot=-1;return PadTap::Deploy;}      // 出せる: すぐ出す（ほかの枠の予約は残す）
  if(slot==i){slot=-1;return PadTap::Cancelled;}                         // 予約中の枠をもう一度: 取り消し
  if(state==kSlotWait||state==kSlotPoor){slot=i;return PadTap::Reserved;}
  return PadTap::Denied;}                                                 // 空の枠・上限・戦闘終了は予約できない
 // 毎フレーム: 予約した枠が出せるようになっていたらその番号（呼ぶ側が出撃させ、出せたら clear()）。空になった枠の予約は消す
 int due(const uint8_t*state){if(slot<0)return -1;if(state[slot]==kSlotReady)return slot;if(state[slot]==kSlotEmpty)slot=-1;return -1;}
};
// B ボタン: 選ぶ枠を次へ（空の枠は飛ばす。全部が空なら動かない）
inline int nextSlot(int sel,const bool*valid){for(int k=1;k<=kSlots;k++){int i=(sel+k)%kSlots;if(valid[i])return i;}return sel;}
// 知らせ（" / " で 2 つに分かれる）を 1 行に出す: 入るならそのまま、入らなければ前半と後半を 1.25 秒ごとに替える
inline void noticeLine(const char*notice,uint32_t sinceMs,char*out,size_t size){
 size_t n=0;while(notice[n])n++;const char*cut=nullptr;for(size_t i=0;i+2<n;i++)if(notice[i]==' '&&notice[i+1]=='/'&&notice[i+2]==' '){cut=notice+i;break;}
 const char*from=notice;size_t len=n;if(int(n)>kInfoChars&&cut){if((sinceMs/1250)&1){from=cut+3;len=n-size_t(cut+3-notice);}else len=size_t(cut-notice);}
 if(int(len)>kInfoChars)len=size_t(kInfoChars);if(len>=size)len=size-1;for(size_t i=0;i<len;i++)out[i]=from[i];out[len]=0;}

// エネルギーの弧の満量: いちばん高い枠の 1.5 倍を 100 単位に切り上げ（最低 300）
inline int energyFull(int maxCost){int v=maxCost*3/2;v=(v+99)/100*100;return v<300?300:v;}
// 体力の色の段（0 = 余裕・1 = 半分以下・2 = 4 分の 1 以下）
inline int hpTier(float ratio){return ratio<=.25f?2:ratio<=.5f?1:0;}
// ストップウォッチの針: ため時間が total から 0 へ減る間に 0 → 60 へ一周する。60 = 満ちた
inline int handTick(uint32_t cooldown,uint32_t total){if(!cooldown||!total)return kTicks;if(cooldown>=total)return 0;int t=int(uint64_t(total-cooldown)*kTicks/total);return t>=kTicks?kTicks-1:t;}

// 要塞の特技の決まり（Combat::activate と同じ値。Combat は変えないので、ここに写しを置き、試験で一致を確かめる）。0 砲撃・1 盾・2 以降は大技
inline int abilityCost(uint8_t a){return a==0?80:a==1?120:260;}
inline int abilityLevel(uint8_t a){return a==0?0:a==1?2:4;}
inline uint32_t abilityTotal(uint8_t a){return a==0?8000u:20000u;}

// 輪をなぞって 1 つずつ送るダイヤル（ハンガーの作戦の選択）。stepDeg ごとに ±1
struct Dial{float acc=0;int feed(float d,float stepDeg){acc+=d;int n=0;while(acc>=stepDeg){acc-=stepDeg;n++;}while(acc<=-stepDeg){acc+=stepDeg;n--;}return n;}void reset(){acc=0;}};

// 振動。短い型を順に鳴らす（on/off の ms の列）。update は「いま出す強さ」が変わったときだけ 0〜255 を返す（変わらなければ -1）。
enum class Buzz:uint8_t{Tick,Deploy,Deny,BaseHit,Fire,Impact,Boss,Win,Lose,Count};
struct Haptics{
 bool enabled=true;
 struct Step{uint16_t on,off;};
 static const Step*pattern(Buzz b,size_t&n,uint8_t&level,uint8_t&rank){
  static const Step tick[]={{14,0}},deploy[]={{22,0}},deny[]={{18,40},{18,0}},hit[]={{40,0}},fire[]={{70,0}},impact[]={{130,0}},boss[]={{90,70},{90,70},{160,0}},win[]={{45,60},{45,60},{140,0}},lose[]={{380,0}};
  switch(b){
   case Buzz::Tick:n=1;level=120;rank=0;return tick;
   case Buzz::Deploy:n=1;level=150;rank=1;return deploy;
   case Buzz::Deny:n=2;level=130;rank=1;return deny;
   case Buzz::BaseHit:n=1;level=170;rank=2;return hit;
   case Buzz::Fire:n=1;level=180;rank=3;return fire;
   case Buzz::Impact:n=1;level=220;rank=3;return impact;
   case Buzz::Boss:n=3;level=200;rank=4;return boss;
   case Buzz::Win:n=3;level=180;rank=5;return win;
   default:n=1;level=200;rank=5;return lose;}
 }
 const Step*steps_=nullptr;size_t count_=0,index_=0;uint8_t level_=0,rank_=0,out_=0;bool on_=false;uint32_t until_=0,lastBaseHit_=0;bool started_=false;
 bool busy()const{return steps_!=nullptr;}
 // 鳴らす。今の型より弱い順位のものは捨てる。要塞の被弾は 450ms に 1 回まで
 bool play(Buzz b,uint32_t now){
  if(!enabled)return false;size_t n;uint8_t level,rank;const Step*s=pattern(b,n,level,rank);
  if(b==Buzz::BaseHit){if(started_&&now-lastBaseHit_<450)return false;lastBaseHit_=now;started_=true;}
  if(steps_&&rank<rank_)return false;
  steps_=s;count_=n;index_=0;level_=level;rank_=rank;on_=true;until_=now+s[0].on;return true;}
 void stop(){steps_=nullptr;on_=false;}
 int update(uint32_t now){
  uint8_t want=0;
  if(steps_){
   while(steps_&&int32_t(now-until_)>=0){
    if(on_){if(steps_[index_].off){on_=false;until_+=steps_[index_].off;}else if(++index_<count_){until_+=steps_[index_].on;}else steps_=nullptr;}
    else{on_=true;if(++index_<count_)until_+=steps_[index_].on;else steps_=nullptr;}
   }
   want=steps_&&on_?level_:0;
  }
  if(!enabled)want=0;
  if(want==out_)return -1;out_=want;return want;}
};
}}
