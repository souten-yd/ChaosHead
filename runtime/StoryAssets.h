#pragma once
#include "StoryData.h"
#include "StoryPortraits.h"
#include "StoryCG.h"
#include "StoryBossArt.h"

namespace chaos { namespace story {
inline constexpr size_t kPortraitSlots=16;
inline constexpr size_t kSceneCGSlots=3;
inline constexpr size_t kPortraitBytes=160*160*2;
inline constexpr size_t kSceneCGBytes=320*240*2;
inline constexpr size_t kStoryCacheLimit=1536*1024;

static_assert(kPortraitSlots*kPortraitBytes+kSceneCGSlots*kSceneCGBytes+kCharonBytes<=kStoryCacheLimit,
              "Story image caches exceed the PSRAM reservation");

template<class Visitor>
void visitSceneAssets(const Scene& scene,Visitor visitor){
 for(size_t i=0;i<scene.count;i++)visitor(scene.lines[i]);
}

template<class Visitor>
void visitBattleStoryAssets(uint16_t stage,bool includeOpening,Visitor visitor){
 for(const auto& scene:scenes){
  if((scene.stage==stage&&scene.trigger!=Trigger::Transit)||(includeOpening&&scene.id==800))
   visitSceneAssets(scene,visitor);
 }
}

inline const Scene* transitForStage(uint16_t stage){
 for(const auto& scene:scenes)
  if(scene.stage==stage&&scene.trigger==Trigger::Transit)return &scene;
 return nullptr;
}
}}
