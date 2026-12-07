#pragma once
// 丸い画面（M5Stack StopWatch）の輪の操作盤の決まり。Arduino にも M5GFX にも依らない（試験は tests/ring_logic_test.cpp）。
// 描画は ChaosHead/RingHud.h。戦闘の中身（Combat）は読むだけで、ここでは変えない。
// 角度は「時計の角度」: 12 時が 0 度・時計回りに増える（3 時 = 90・6 時 = 180・9 時 = 270）。座標は画面の中心からの相対（x 右・y 下）。
#include <cmath>
#include <cstddef>
#include <cstdint>
namespace chaos { namespace ring {
constexpr float kPi=3.14159265f;
constexpr int kSlots=10;            // 編成の枠
constexpr float kStep=20.f;         // 弾倉の 1 枠ぶんの角度
constexpr int kOuter=205;           // 弾倉・文字が使える外側の半径（その外は目盛りと計器の輪）
constexpr int kTickR0=207,kTickR1=211;   // ストップウォッチの目盛り（60 本）
constexpr int kNotchR0=212,kNotchR1=215; // エネルギーの目印・選んだ枠の目印
constexpr int kGaugeR0=217,kGaugeR1=232; // 計器の輪
constexpr int kTicks=60;
// 計器の刻み（描くのは変わった刻みだけ）
constexpr int kEnergySegs=40,kHpSegs=28;
constexpr float kEnergyA0=300,kEnergySpan=120;   // 上: 10 時 → 2 時へ時計回りに満ちる
constexpr float kOwnA0=240,kOwnSpan=56;          // 左: 8 時 → 10 時へ（下から上へ）
constexpr float kEnemyA0=120,kEnemySpan=-56;     // 右: 4 時 → 2 時へ（下から上へ）
constexpr float kPipA0=232,kPipStep=-11.6f,kPipWidth=8; // 下: 10 枠の状態の点（左が枠 1）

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

// 回す弾倉。選んだ枠 sel が 6 時（180 度）。枠 sel+k は 180-k*20 度（右へ並ぶ）。offset は指に付いて動く回転の途中（度）。
struct Wheel{
 int sel=0;float offset=0;
 static int mod(int v){v%=kSlots;return v<0?v+kSlots:v;}
 // 指が d 度（時計回りが正＝下の弧では右から左）動いた。選んだ枠が変わった数（正 = 次の枠へ）を返す
 int drag(float d){offset+=d;int moved=0;while(offset>=kStep/2){offset-=kStep;sel=mod(sel+1);moved++;}while(offset<-kStep/2){offset+=kStep;sel=mod(sel-1);moved--;}return moved;}
 // 枠を k 個送る（B ボタン・札を叩いた）。見た目は今の位置から滑って収まる
 void step(int k){sel=mod(sel+k);offset-=k*kStep;if(offset>60)offset=60;if(offset<-60)offset=-60;}
 // 指を離した後・送った後に 0 へ収める。動いている間は true
 bool settle(uint32_t dtMs){if(offset==0)return false;float k=float(dtMs)/60.f;if(k>1)k=1;offset-=offset*k;if(std::fabs(offset)<1.f)offset=0;return true;}
 bool moving()const{return offset!=0;}
 // 枠 slot の今の角度（sel からの最短の向きで数える）と、見えるか
 float angleOf(int slot)const{int k=mod(slot-sel);if(k>kSlots/2)k-=kSlots;return 180.f-k*kStep+offset;}
};
// 弾倉の 1 枠の置き方。6 時に近いほど大きい。外側の縁を kOuter にそろえる
struct Chamber{int slot;int x,y,r,thumb;bool visible;};
inline int chamberRadius(float fromBottom){float t=std::fabs(fromBottom);
 if(t<=20)return int(28.f-(28.f-19.f)*t/20.f+.5f);if(t<=40)return 19;if(t<=60)return int(19.f-(19.f-14.f)*(t-40)/20.f+.5f);return 14;}
inline Chamber chamber(const Wheel&w,int slot){
 float a=w.angleOf(slot),from=angDiff(a,180.f);Chamber c{};c.slot=slot;c.visible=std::fabs(from)<=64.f;c.r=chamberRadius(from);c.thumb=c.r*12/7;
 float dx,dy;point(a,float(kOuter-c.r),dx,dy);c.x=int(std::lround(dx));c.y=int(std::lround(dy));return c;}
// 点がどの枠の上か（-1 = どれでもない）。少し広めに取る
inline int hitChamber(const Wheel&w,float dx,float dy){int best=-1;float bestD=1e9f;
 for(int i=0;i<kSlots;i++){Chamber c=chamber(w,i);if(!c.visible)continue;float ex=dx-c.x,ey=dy-c.y,d=std::sqrt(ex*ex+ey*ey);if(d<=c.r+7&&d<bestD){bestD=d;best=i;}}return best;}
// 下の弧（弾倉をなぞる所）か
inline bool inMagazineZone(float dx,float dy){Polar p=polar(dx,dy);return p.r>=140&&p.a>=110&&p.a<=250;}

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
