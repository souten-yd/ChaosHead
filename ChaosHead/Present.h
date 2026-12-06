#pragma once
// 画面の転送方式。既定は全画面（Full）。Diff と Dma は実機で測って比べるための実験モード。
//   Full: canvas.pushSprite を 1 回（従来どおり）。
//   Diff: 前フレームの写しと 32x16 のタイルごとに比べ、変わった範囲だけをクリップ矩形で転送する（写し 150KB を PSRAM に持つ）。
//   Dma : startWrite() のまま pushSprite を発行して戻り、次フレームの描画の直前に waitDMA() する。
//         転送の間に戦闘計算を進められる（描画は転送が終わるまで canvas に触れない）。
#include <M5Unified.h>
#include <string.h>
#include "Perf.h"
namespace device {
enum class PresentMode : uint8_t { Full, Diff, Dma };
class Presenter {
 M5Canvas& canvas; PresentMode mode_ = PresentMode::Full; uint8_t* prev = nullptr; bool prevValid = false, dmaOpen = false;
 static constexpr int W = 320, H = 240, TW = 32, TH = 16, TX = W / TW, TY = H / TH, kStride = W * 2;
public:
 uint32_t frames = 0, dirtyTiles = 0, pushedBytes = 0, fullFallbacks = 0;
 explicit Presenter(M5Canvas& c) : canvas(c) {}
 PresentMode mode() const { return mode_; }
 static const char* name(PresentMode m) { return m == PresentMode::Diff ? "diff" : m == PresentMode::Dma ? "dma" : "full"; }
 // 転送中の DMA を終わらせる（canvas へ書く前・SD に触る前に必ず呼ぶ）。CardLease も同じ waitDMA+endWrite をする
 void settle() { if (dmaOpen) { M5.Display.waitDMA(); M5.Display.endWrite(); dmaOpen = false; } }
 bool setMode(PresentMode m) {
  settle();
  if (m == PresentMode::Diff && !prev) { prev = (uint8_t*)heap_caps_malloc(W * H * 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT); if (!prev) return false; }
  if (m != PresentMode::Diff && prev) { free(prev); prev = nullptr; }
  mode_ = m; prevValid = false; frames = dirtyTiles = pushedBytes = fullFallbacks = 0; return true;
 }
 void invalidate() { prevValid = false; }
 void push() {
  frames++;
  if (mode_ == PresentMode::Dma) { settle(); M5.Display.startWrite(); canvas.pushSprite(0, 0); dmaOpen = true; pushedBytes += W * H * 2; return; }
  if (mode_ == PresentMode::Diff && prev && prevValid) { if (pushDiff()) return; fullFallbacks++; }
  canvas.pushSprite(0, 0); pushedBytes += W * H * 2;
  if (prev) { memcpy(prev, canvas.getBuffer(), W * H * 2); prevValid = true; }
 }
private:
 bool pushDiff() {
  const uint8_t* cur = (const uint8_t*)canvas.getBuffer(); if (!cur) return false;
  int8_t first[TY], last[TY]; int dirty = 0;
  for (int ty = 0; ty < TY; ty++) {
   first[ty] = -1; last[ty] = -1;
   for (int tx = 0; tx < TX; tx++) {
    bool diff = false;
    for (int r = 0; r < TH && !diff; r++) { size_t o = size_t(ty * TH + r) * kStride + tx * TW * 2; diff = memcmp(cur + o, prev + o, TW * 2) != 0; }
    if (diff) { if (first[ty] < 0) first[ty] = tx; last[ty] = tx; dirty++; }
   }
  }
  dirtyTiles += dirty;
  if (dirty == 0) return true;
  if (dirty > TX * TY * 6 / 10) return false;  // 変化が多いときは 1 回の全画面のほうが速い
  int ty = 0;
  while (ty < TY) {
   if (first[ty] < 0) { ty++; continue; }
   int y1 = ty; while (y1 + 1 < TY && first[y1 + 1] == first[ty] && last[y1 + 1] == last[ty]) y1++;  // 同じ幅の連続した行は 1 つの矩形にまとめる
   int x = first[ty] * TW, w = (last[ty] - first[ty] + 1) * TW, y = ty * TH, h = (y1 - ty + 1) * TH;
   M5.Display.setClipRect(x, y, w, h); canvas.pushSprite(0, 0); M5.Display.clearClipRect(); pushedBytes += w * h * 2;
   for (int r = y; r < y + h; r++) memcpy(prev + size_t(r) * kStride + x * 2, cur + size_t(r) * kStride + x * 2, w * 2);
   ty = y1 + 1;
  }
  return true;
 }
};
}
