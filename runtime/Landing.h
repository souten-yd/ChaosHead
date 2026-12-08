#pragma once
// 航行の着地の区間: 旅の終わりの地上の走りを、時間ではなく「戦闘の読み込みの進み具合」で進めるための計算。
// CoreS3 だけが使う（読み込みの間も航行の画面を見せる）。ブラウザは航行の後に待ちが無いので使わない。
// Travel.h（ブラウザの WebAssembly と共通）は変えない。Journey の公開の関数だけで組む:
//   - 位置は旅の頭からの時間だけで決まる（Travel.h の Pose）。だから「着地の始まり + 残り × 進み具合」の時刻の絵を描けばよい。
//   - 着地の始まりは、旅の終わりに続く地上の段（地上移動・到着）の頭。ただし旅の半分より前にはしない
//     （同じ惑星の中の移動は旅の全部が地上なので、前半は時間で走り、後半を読み込みで走る）。
#include "Travel.h"
namespace chaos { namespace nav {
struct Landing{uint32_t start=0,total=0;bool valid()const{return total>0&&start<total;}};
// 旅程を写しでたどって段の境目を拾う（本物の保存には触らない）。出発のときに 1 回だけ呼ぶ
inline Landing landingOf(const Journey&j){
 Landing o;if(!j.active())return o;Save scratch=initial(j.from());Journey t;if(!t.begin(scratch,j.target(),100))return o;o.total=t.total();
 auto ground=[](Phase p){return p==Phase::Ground||p==Phase::Arrival;};
 constexpr uint32_t kNone=0xffffffffu;uint32_t now=0,from=ground(t.phase())?0:kNone;uint8_t leg=0;
 // 段はどれも 50ms より長いので、50ms 刻みなら 1 回に越える境目は 1 つ。境目の時刻は「今 − 新しい段に入ってからの時間」
 while(t.active()){t.update(50);now+=50;if(!t.active()||t.legIndex()==leg)continue;leg=t.legIndex();if(!ground(t.phase()))from=kNone;else if(from==kNone)from=now-t.age();}
 o.start=from==kNone?o.total:from;if(o.start<o.total/2)o.start=o.total/2;if(o.start>=o.total)o.start=o.total?o.total-1:0;return o;}
// 読み込みの進み具合（‰）→ 旅の頭からの時刻。0 で着地の始まり、1000 で到着の直前（到着そのものは呼ぶ側が journey を終わらせる）
inline uint32_t landingTime(const Landing&l,uint16_t permille){if(!l.valid())return 0;if(permille>1000)permille=1000;return l.start+uint32_t(uint64_t(l.total-1-l.start)*permille/1000);}
// 着地の始まりで止めた旅程（held）から、進み具合に見合う時刻の旅程の写しを作る（描くためだけ。到着させない＝保存に触らない）
inline Journey landed(const Journey&held,const Landing&l,uint16_t permille){
 Journey j=held;if(!j.active()||!l.valid())return j;const uint32_t at=landingTime(l,permille);uint32_t now=j.elapsed();
 while(now<at){uint32_t d=at-now;if(d>1000)d=1000;j.update(d);now+=d;}return j;}
// 時間で進める側: 着地の始まりを越えないように進める。着地の始まりに着いたら true（以後は読み込みが進める）
inline bool advanceToLanding(Journey&j,const Landing&l,uint32_t dt){
 if(!j.active())return false;if(!l.valid())return true;if(dt>1000)dt=1000;const uint32_t now=j.elapsed();if(now>=l.start)return true;
 if(now+dt>=l.start){j.update(l.start-now);return true;}j.update(dt);return false;}
// SKIP: 着地の始まりまで飛ばす（読み込みは飛ばせないので、着地は読み込みと一緒に見せる）
inline void skipToLanding(Journey&j,const Landing&l){for(int i=0;i<64&&j.active()&&l.valid()&&j.elapsed()<l.start;i++)advanceToLanding(j,l,1000);}
// 画面のタップ（StopWatch は A ボタンも）の決まり。open = 航行中・loading = 着地の読み込み中・ready = 着地の始まりに着いた
// 読み込み中は飛ばせない（読み込みが終わるまで待つ）ので無視。まだ着地の前なら着地の始まりまで飛ばす。着いていれば何もしない（害なし）
enum class TapAction:uint8_t{None,Skip,Wait};
inline TapAction tapAction(bool open,bool loading,bool ready){return !open?TapAction::None:loading?TapAction::Wait:ready?TapAction::None:TapAction::Skip;}
}}
