#pragma once
// 物語の流れの決まり（ブラウザの WebAssembly と CoreS3 が同じものを使う）。
// どの章を物語つきで遊ぶかは story/release.py が決め、runtime/StoryRelease.h に生成する。ここに章の数や中身は書かない。
#ifdef CHAOS_DEMO
#include "demo/StoryRelease.h"  // 20 分デモの版（story/demo/build_demo.py）
#else
#include "StoryRelease.h"
#endif
namespace chaos { namespace story {
constexpr int kStagesPerChapter=10;
inline bool released(int stage){return stage>=1&&stage<=kReleasedThrough;}
inline const Chapter*chapterOf(int stage){int n=(stage-1)/kStagesPerChapter;return stage>=1&&n<kChapterCount?&chapters[n]:nullptr;}
// 章の扉は公開中の章の最初の作戦へ出撃するとき、章の終わりは公開中の章の最後の作戦に勝ったとき。
inline bool opensChapter(int stage){return released(stage)&&(stage-1)%kStagesPerChapter==0;}
inline bool closesChapter(int stage){return released(stage)&&stage%kStagesPerChapter==0;}
// 章の終わりの後: 次の章も公開中なら 1、制作中（物語なしの戦闘）なら 0。
inline bool nextChapterReleased(int stage){return released(stage+1);}
// 「続きから」の作戦（解放済みの最新）。公開範囲の外なら 0（物語なしの戦闘は普通の出撃で遊ぶ）。
inline int continueStage(int unlocked){int t=unlocked<1?1:unlocked>100?100:unlocked;return released(t)?t:0;}
inline const char*stageTitle(int stage){return released(stage)?releasedTitles[stage-1]:"";}
}}
