#include <algorithm>
#include <cassert>
#include <cstdio>
#include <set>
#include "../runtime/StoryAssets.h"
#include "../runtime/StoryBoss.h"

using namespace chaos::story;

struct Usage {
 std::set<uint16_t> portraits;
 std::set<uint8_t> backgrounds;
 size_t pending=0;
 void add(const Line& line){
  assert(line.speaker<sizeof(names)/sizeof(*names));
  auto key=portraitKey(line.speaker,line.expression);
  const auto& portrait=portraitAsset(key);
  // A character added by the rewrite script (after the 65 original ones) may still wait for its portrait;
  // the device then shows the name only. Every original character must have its picture.
  if(!portrait.path){assert(line.speaker>=65);pending++;return;}
  assert(portrait.bytes==kPortraitBytes);
  portraits.insert(key);
  if(line.cg!=255){
   assert(line.cg<sizeof(cgAssets)/sizeof(*cgAssets));
   assert(cgAssets[line.cg].path&&cgAssets[line.cg].bytes==kSceneCGBytes);
   backgrounds.insert(line.cg);
  }
 }
 size_t check(bool charon=false)const{
  assert(portraits.size()<=kPortraitSlots);
  // StoryUI keeps at most kSceneCGSlots event CGs and reads the rest when a line shows them (showCG),
  // so a stage may use more CGs than slots; the cache itself never grows past the slots.
  size_t bytes=portraits.size()*kPortraitBytes+std::min(backgrounds.size(),kSceneCGSlots)*kSceneCGBytes;
  if(charon)bytes+=kCharonBytes;
  assert(bytes<=kStoryCacheLimit);
  return bytes;
 }
};

int main(){
 size_t peak=0;
 unsigned peakStage=0;
 for(uint16_t stage=1;stage<=100;stage++){
  for(bool opening:{false,true}){
   Usage usage;
   visitBattleStoryAssets(stage,opening,[&](const Line& line){usage.add(line);});
   assert(!usage.portraits.empty());
   auto bytes=usage.check(chaos::charonEncounter(stage));
   if(bytes>peak){peak=bytes;peakStage=stage;}
  }
 }
 for(uint16_t stage=21;stage<=91;stage+=10){
  const Scene* transit=transitForStage(stage);
  assert(transit&&transit->stage==stage&&transit->count>0);
  Usage usage;
  visitSceneAssets(*transit,[&](const Line& line){usage.add(line);});
  usage.check();
 }
 Usage ending;
 for(uint16_t id:{796,798}){
  const auto* scene=find(id);
  assert(scene&&scene->count>0);
  visitSceneAssets(*scene,[&](const Line& line){ending.add(line);});
 }
 auto replayBytes=ending.check();
 std::printf("100 stages (CG over the slots streamed per line) with and without opening, 8 transit scenes, and ending replay fit cache. "
             "Peak stage %u: %zu bytes; ending replay: %zu bytes.\n",peakStage,peak,replayBytes);
}
