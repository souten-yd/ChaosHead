#pragma once
// 戦闘の前の読み込み（CoreS3 の startBattle）の進み具合と、その表示の間引き。
//   Plan  : 段ごとに読む量の見積り（バイト）。読み込みの順番と中身は変えない。見積りは割合の配分にだけ使う。
//   Meter : 実際に読めたバイトを足して ‰ にする。段の頭で見積りの位置へ合わせるので、見積りと実際がずれても戻らず、段の分を越えない。
//           finish() までは 999‰ で止め、finish() で必ず 1000‰（＝着地）。
//   Pacer : 描き直しの間引き。80ms 以上あけ、2% 以上進んだときだけ。さらに描き直しに使った時間が
//           読み込みそのものの時間の 1 割を越えないときだけ描く（描き直しでロードを 1 割より遅くしない約束を作りで守る）。
// どれも機器に依らない計算だけ（tests/load_progress_test.cpp が PC で確かめる）。
#include "Types.h"
#include "generated/Catalog.h"
#include "StoryAssets.h"
#include "StoryBoss.h"
#include "FactionArt.h"
#include "ArcIndexArt.h"
namespace chaos { namespace load {
// startBattle が読む順
enum class Step:uint8_t{Story,Images,ArcIndex,FactionArt,Audio,Count};
constexpr size_t kSteps=size_t(Step::Count);
// 見積りの単価（SD の台帳 manifest.json の平均。2026-12-07 の .runtime/sd: Rig 57,424・Weapon 41,668・Fortress 2,311・Background 168,960・Sfx 44 個で 1,876,392）
constexpr uint32_t kUnitBytes=57424+41668,kFortressPartBytes=2311,kBackgroundBytes=168960,kSfxBytes=1876392;
struct Plan{uint32_t bytes[kSteps]{};uint32_t total()const{uint32_t t=0;for(auto b:bytes)t+=b;return t;}};
inline uint32_t fortressParts(uint8_t level){static constexpr uint8_t minLevel[]={0,1,0,2,3,3,2,2,4,4};uint32_t n=0;for(auto m:minLevel)if(level>=m)n++;return n;}
// 物語の絵: StoryUI::prepare と同じ数え方（顔は別々の 16 枚まで・CG は 3 枚まで・カロンは決まった作戦だけ）
inline uint32_t storyBytes(uint16_t stage,bool opening){
 uint16_t faces[story::kPortraitSlots];uint8_t cgs[story::kSceneCGSlots];size_t faceCount=0,cgCount=0;
 story::visitBattleStoryAssets(stage,opening,[&](const story::Line&line){
  if(line.speaker<sizeof(story::portraits)/sizeof(story::portraits[0])&&faceCount<story::kPortraitSlots){const uint16_t key=story::portraitKey(line.speaker,line.expression);bool have=false;for(size_t i=0;i<faceCount;i++)have|=faces[i]==key;
   const auto&asset=story::portraitAsset(key);if(!have&&asset.path&&asset.bytes==story::kPortraitBytes)faces[faceCount++]=key;}
  if(line.cg<sizeof(story::cgAssets)/sizeof(story::cgAssets[0])&&cgCount<story::kSceneCGSlots){bool have=false;for(size_t i=0;i<cgCount;i++)have|=cgs[i]==line.cg;
   const auto&asset=story::cgAssets[line.cg];if(!have&&asset.path&&asset.bytes==story::kSceneCGBytes)cgs[cgCount++]=line.cg;}});
 return uint32_t(faceCount*story::kPortraitBytes+cgCount*story::kSceneCGBytes+(charonEncounter(stage)?story::kCharonBytes:0));}
// 敵の勢力の絵: FactionArtUI::preload と同じ数え方（ボス + ボス以外の敵 8 枠まで・絵のある機体だけ・同じ機体は 1 回）
inline uint32_t factionArtCount(const StageConfig&c){
 uint16_t keys[9];size_t n=0;auto add=[&](uint16_t key){if(n>=9)return;for(size_t i=0;i<n;i++)if(keys[i]==key)return;for(const auto&e:kFactionArt)if(e.key==key){keys[n++]=key;return;}};
 add(c.bossKey);for(size_t i=0;i<c.enemyCount&&i<8;i++)if(c.enemyKeys[i]!=c.bossKey)add(c.enemyKeys[i]);return uint32_t(n);}
inline bool arcIndexNeeded(const SaveData&s){for(size_t i=0;i<kDeckSize;i++)if(s.deck[i]==kArcIndexKey&&(s.weapon[i]==255||s.weapon[i]==0))return true;return false;}
// story: 物語を読むか。opening: プロローグも読むか。card: SD が使えるか。manifest: 台帳が読めているか（絵と音は台帳が要る）
inline Plan plan(const SaveData&s,const StageConfig&c,bool story,bool opening,bool card,bool manifest){
 Plan p;if(card&&story)p.bytes[size_t(Step::Story)]=storyBytes(c.id,opening);
 if(manifest){uint32_t units=0;for(size_t i=0;i<kDeckSize;i++)if(unitIndex(s.deck[i])>=0)units++;for(size_t i=0;i<c.enemyCount&&i<8;i++)if(unitIndex(c.enemyKeys[i])>=0)units++;if(c.bossPercent&&unitIndex(c.bossKey)>=0)units++;
  p.bytes[size_t(Step::Images)]=units*kUnitBytes+(fortressParts(s.baseLevel)+fortressParts(c.fortressLevel))*kFortressPartBytes+kBackgroundBytes;
  p.bytes[size_t(Step::Audio)]=kSfxBytes;}
 if(card){if(arcIndexNeeded(s))p.bytes[size_t(Step::ArcIndex)]=kArcIndexBytes;p.bytes[size_t(Step::FactionArt)]=factionArtCount(c)*kFactionPoseBytes;}
 return p;}
class Meter{
 uint32_t end_[kSteps]{},total_=0,pos_=0,limit_=0;bool done_=false;
public:
 void begin(const Plan&p){total_=pos_=limit_=0;done_=false;for(size_t i=0;i<kSteps;i++){total_+=p.bytes[i];end_[i]=total_;}}
 // 段の頭: 前の段までの見積りの位置へ合わせる（前の段が見積りより少なく読んで終わっていても、ここで追い付く。戻らない）
 void enter(Step s){const size_t i=size_t(s);if(i>=kSteps)return;const uint32_t start=i?end_[i-1]:0;if(pos_<start)pos_=start;limit_=end_[i];}
 // 読めた分を足す。今の段の見積りを越えた分は数えない（次の段の分を先に食わない）
 void add(uint32_t bytes){const uint32_t room=limit_>pos_?limit_-pos_:0;pos_+=bytes<room?bytes:room;}
 void finish(){done_=true;}
 bool finished()const{return done_;}
 uint16_t permille()const{if(done_)return 1000;if(!total_)return 0;const uint32_t p=uint32_t(uint64_t(pos_)*1000/total_);return uint16_t(p>999?999:p);}
};
struct Pacer{
 static constexpr uint32_t kMinIntervalUs=80000; // 80ms に 1 回まで
 static constexpr uint16_t kMinStep=20;          // 2% 以上進んだときだけ
 static constexpr uint32_t kBudgetDivisor=10;    // 描き直しの合計 ≤ 読み込みそのものの時間の 1/10
 static constexpr uint32_t kFirstCostUs=30000;   // まだ測っていない 1 枚目の見積り（描画 + 差分の転送）
 uint32_t startUs=0,lastUs=0,paintUs=0,costUs=kFirstCostUs,frames=0;uint16_t shown=0;
 void begin(uint32_t now){startUs=lastUs=now;paintUs=frames=0;costUs=kFirstCostUs;shown=0;}
 // 次の 1 枚を描いても 1 割に収まるか（次の 1 枚は、これまでで一番かかった 1 枚と同じだけかかると見る）
 bool affordable(uint32_t now)const{const uint32_t elapsed=now-startUs,work=elapsed>paintUs?elapsed-paintUs:0;return uint64_t(paintUs+costUs)*kBudgetDivisor<=work;}
 // last: 読み込みが終わった後の最後の 1 枚（着地の絵）。間隔と刻みは問わないが、1 割の枠は守る
 bool due(uint32_t now,uint16_t permille,bool last=false)const{
  if(permille<=shown||!affordable(now))return false;if(last)return true;
  return now-lastUs>=kMinIntervalUs&&permille>=shown+kMinStep;}
 void painted(uint32_t now,uint32_t cost,uint16_t permille){paintUs+=cost;if(cost>costUs||!frames)costUs=cost;lastUs=now;shown=permille;frames++;}
};
}}
