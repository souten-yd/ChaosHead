#pragma once
#include "Types.h"
#include "Galaxy.h"
namespace chaos { namespace nav {
enum class Phase:uint8_t {Idle,Ground,Launch,Dock,Depart,Cruise,Jump,Approach,Undock,Descent,Board,Arrival};
#pragma pack(push,1)
struct Save{char magic[4];uint16_t version,currentStage;uint8_t bases[8];uint32_t crc;};
#pragma pack(pop)
inline void seal(Save&s){s.magic[0]='C';s.magic[1]='H';s.magic[2]='V';s.magic[3]='1';s.version=1;s.crc=crc32(&s,offsetof(Save,crc));}
inline Save initial(uint16_t stage=1){Save s{};s.currentStage=clampi(stage,1,100);for(int i=0;i<8;i++)s.bases[i]=planets[i].base;seal(s);return s;}
inline bool valid(const Save&s){if(s.magic[0]!='C'||s.magic[1]!='H'||s.magic[2]!='V'||s.magic[3]!='1'||s.version!=1||s.currentStage<1||s.currentStage>100||s.crc!=crc32(&s,offsetof(Save,crc)))return false;for(int i=0;i<8;i++)if(!baseAllowed(i,s.bases[i]))return false;return true;}
struct Leg{Phase phase;uint16_t duration;};
// 航行の画面で動くものの位置（ブラウザの story/navigation/ui.js と CoreS3 の StoryFlow.h が同じ値で描く）。
// どれも旅の頭からの経過時間だけで決まり、段の切り替わりで巻き戻らない。同じ場面の中では一方向にだけ動く。
// ‰ は 0〜1000。緩急は smoothstep（行き過ぎない）。
struct Pose{
 uint16_t overall; // 旅全体の進み（‰）。下の進捗の帯
 uint16_t route;   // 星図の上の恒星間船: 出発の星→着く星（‰）。恒星間航行と跳躍を一続きで進む
 uint16_t craft;   // 小型艇: 今の段（上昇・乗船・離船・降下・搭乗）の中の進み（‰・緩急つき）
 uint16_t drive;   // 移動基地: 地上の走り（続く地上移動と到着をひとまとまりにした中の進み・‰）。搭乗の間は走り出す前の位置で待つ
 uint32_t stars;   // 背景の星の流れた量（0.1px）。離脱で加速・航行は一定・跳躍で速く・接近で減速。減らない
 uint32_t road;    // 地上の路面の目印の流れた量（0.1px）。基地の走りと一緒に動く。減らない
 uint32_t clock;   // 出発からの時間（ms）。コマ送り・揺れはこれで決める（段ごとに 0 へ戻さない）
 uint8_t ship;     // 恒星間船の絵のコマ（0〜7）。止まっている間は 0/6 をゆっくり、進む間は噴射の 1/2。泡の 3/4 は使わない（点滅に見える）
 uint16_t glow;    // 跳躍の光（‰）。跳躍に入る瞬間だけ強く出て消える。船の上に重ねる（CoreS3 は 500 以上の間だけ泡のコマ 3 で描く）
};
inline uint16_t ease(uint32_t x){if(x>=1000)return 1000;return uint16_t(uint64_t(x)*x*(3000-2*x)/1000000);}
class Journey{
 Leg legs_[12]{};uint8_t count_=0,index_=0;uint32_t age_=0,done_=0;uint16_t from_=1,to_=1;Save*save_=nullptr;bool active_=false,arrived_=false;
 void add(Phase phase,uint16_t ms){if(count_<12)legs_[count_++]={phase,ms};}
 void arrive(){active_=false;arrived_=true;save_->currentStage=to_;seal(*save_);}
public:
 bool begin(Save&save,uint16_t target,uint16_t unlocked){if(active_||!valid(save)||target<1||target>100||target>unlocked)return false;save_=&save;from_=save.currentStage;to_=target;count_=index_=0;age_=done_=0;active_=true;arrived_=false;
  if(planetOf(from_)==planetOf(to_)){add(Phase::Ground,2200);add(Phase::Arrival,500);}
  else{add(Phase::Ground,900);add(Phase::Launch,1000);add(Phase::Dock,900);add(Phase::Depart,700);add(Phase::Cruise,1800);if(planets[planetOf(from_)].star!=planets[planetOf(to_)].star)add(Phase::Jump,1600);add(Phase::Approach,900);add(Phase::Undock,900);add(Phase::Descent,1100);add(Phase::Board,1000);add(Phase::Ground,1400);add(Phase::Arrival,500);}return true;}
 void update(uint32_t dt){if(!active_)return;if(dt>1000)dt=1000;age_+=dt;while(active_&&age_>=legs_[index_].duration){age_-=legs_[index_].duration;done_+=legs_[index_].duration;if(++index_>=count_){age_=0;arrive();}}}
 void skip(){if(active_){done_=total();age_=0;index_=count_;arrive();}}
 void cancel(){active_=arrived_=false;age_=done_=0;}
 bool active()const{return active_;}bool arrived()const{return arrived_;}uint16_t from()const{return from_;}uint16_t target()const{return to_;}Phase phase()const{return active_?legs_[index_].phase:arrived_?Phase::Arrival:Phase::Idle;}
 uint32_t total()const{uint32_t t=0;for(uint8_t i=0;i<count_;i++)t+=legs_[i].duration;return t;}
 // 出発からの時間。到着の後は旅の長さで止まる
 uint32_t elapsed()const{return active_?done_+age_:arrived_?total():0;}
 Pose pose()const{Pose o{};if(!count_||(!active_&&!arrived_))return o;const uint32_t all=total(),now=elapsed();o.clock=now;o.overall=uint16_t(all?uint64_t(now)*1000/all:1000);
  const uint8_t cur=index_<count_?index_:uint8_t(count_-1);const uint32_t local=index_<count_?age_:legs_[cur].duration;
  auto part=[&](uint8_t i)->uint32_t{return i<cur?1000:i>cur?0:legs_[i].duration?uint32_t(uint64_t(local)*1000/legs_[i].duration):1000;};
  auto ground=[&](uint8_t i){return legs_[i].phase==Phase::Ground||legs_[i].phase==Phase::Arrival;};
  // 地上: 続く地上移動・到着をひとまとまりの走りにする（途中で基地が後ろへ戻らない）。路面は基地と一緒に流れる
  uint32_t road=0;for(uint8_t a=0;a<count_;){if(!ground(a)){a++;continue;}uint8_t b=a;uint32_t span=0;while(b<count_&&ground(b))span+=legs_[b++].duration;
   if(cur>=b){road+=900;a=b;continue;}if(cur<a)break;uint32_t pos=local;for(uint8_t i=a;i<cur;i++)pos+=legs_[i].duration;o.drive=ease(span?uint32_t(uint64_t(pos)*1000/span):1000);road+=900u*o.drive/1000;break;}
  o.road=road;if(!ground(cur)&&legs_[cur].phase!=Phase::Board)o.drive=1000;
  // 小型艇: 段の中で緩急
  const Phase ph=legs_[cur].phase;if(ph==Phase::Launch||ph==Phase::Dock||ph==Phase::Undock||ph==Phase::Descent||ph==Phase::Board)o.craft=ease(part(cur));
  // 恒星間船の絵: 意味のある時だけ噴射と光を出す
  {const bool moving=ph==Phase::Cruise||ph==Phase::Jump||(ph==Phase::Depart&&part(cur)>=500)||(ph==Phase::Approach&&part(cur)<500);o.ship=moving?uint8_t(1+((now/130)&1)):((now/400)&1)?6:0;
   if(ph==Phase::Jump)o.glow=uint16_t(local<120?local*1000/120:local<600?1000-(local-120)*1000/480:0);}
  // 星図の船と背景の星
  uint32_t cruise=0,jump=0,spanStart=0,span=0;for(uint8_t i=0;i<count_;i++){const Phase p=legs_[i].phase;if(p==Phase::Cruise)cruise=legs_[i].duration;if(p==Phase::Jump)jump=legs_[i].duration;if(p==Phase::Cruise||p==Phase::Jump)span+=legs_[i].duration;else if(!span)spanStart+=legs_[i].duration;}
  if(span)o.route=now<=spanStart?0:ease(uint32_t(uint64_t(now-spanStart)*1000/span));
  if(cruise){uint64_t star=0;const uint64_t vc=250,vj=1000;// 航行 25px・跳躍 100px（0.1px 単位）
   for(uint8_t i=0;i<count_&&i<=cur;i++){const uint64_t x=part(i),d=legs_[i].duration;switch(legs_[i].phase){
    case Phase::Depart:star+=vc*d/cruise/2*x*x/1000000;break; // 0 から航行の速さへ
    case Phase::Cruise:star+=vc*x/1000;break;
    case Phase::Jump:star+=vj*x/1000;break;
    case Phase::Approach:{const uint64_t full=(jump?vj*d/jump:vc*d/cruise)/2;star+=full*(2000*x-x*x)/1000000;break;} // 減速して止まる
    default:break;}}
   o.stars=uint32_t(star);}
  return o;}
 uint32_t age()const{return age_;}uint16_t progress()const{return active_?uint16_t(age_*1000/legs_[index_].duration):arrived_?1000:0;}uint8_t legIndex()const{return index_;}uint8_t legCount()const{return count_;}
};
}}
