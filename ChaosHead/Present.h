#pragma once
// 画面の転送方式。既定は全画面（Full）。Diff と Dma は実機で測って比べるための実験モード。
//   Full: canvas.pushSprite を 1 回（従来どおり）。
//   Diff: 前フレームの写しと 32x16 のタイルごとに比べ、変わった範囲だけをクリップ矩形で転送する（写し 150KB を PSRAM に持つ）。
//   Dbuf: 描画の終わった canvas（内部 RAM）を PSRAM の転送用の写しへ memcpy し、写しを DMA で送る。転送中に次フレームの描画を進められる
//         （内部 RAM に 2 枚目のフレームバッファを置く余裕が無いため、写しは PSRAM）。SD に触る（audio.update）のは転送の合間（settle の後）に寄せる。
//   Dma : startWrite() のまま pushSprite を発行して戻り、次フレームの描画の直前に waitDMA() する。
//         転送の間に戦闘計算を進められる（描画は転送が終わるまで canvas に触れない）。
#include <M5Unified.h>
#include <string.h>
#include "Perf.h"
#ifdef CHAOS_STOPWATCH
#include "RoundUi.h"
#endif
namespace device {
enum class PresentMode : uint8_t { Full, Diff, Dma, Dbuf, DbufDiff };
class Presenter {
 M5Canvas& canvas; PresentMode mode_ = PresentMode::Full; uint8_t* prev = nullptr; uint8_t* shadow = nullptr; M5Canvas shadowCanvas; bool prevValid = false, dmaOpen = false, shadowValid = false;
 static constexpr int W = 320, H = 240, TW = 32, TH = 16, TX = W / TW, TY = H / TH, kStride = W * 2;
public:
 int ox_ = 0, oy_ = 0; // 画面の中で 320x240 を置く位置（StopWatch の丸い画面は中央）
 int bandY_ = 0, bandH_ = 0; // 0 = 全面。StopWatch の戦闘は canvas の行 bandY_ から bandH_ 行（戦場の帯）だけを送る。Full の転送にだけ効く（他の方式は帯を使わない）
 public:
 // 読み込み画面などで、モードによらず今の canvas をそのまま全面送る
 void pushNow() { settle(); blit(); invalidate(); }
 void setOrigin(int x, int y) { ox_ = x; oy_ = y; prevValid = false; shadowValid = false; }
 void setBand(int y, int h) { bandY_ = y; bandH_ = h; prevValid = false; shadowValid = false; }
 // 丸い画面（StopWatch）: canvas を 1.25 倍して画面の中心へ、円の内側だけ送る（RoundUi.h の blit54）。帯があれば帯だけ
 bool roundZoom_ = true; // false = 等倍で送る（実機で速さを比べるためだけ）
 int roundR_ = 0, roundX_ = 0, roundY_ = 0, roundDy_ = 0; // roundDy_ = 写す先の中心を上下へずらす量
 void setRound(int cx, int cy, int r) { roundX_ = cx; roundY_ = cy; roundR_ = r; }
 size_t blit() {
#ifdef CHAOS_STOPWATCH
  if (roundR_ && !roundZoom_) { const int sy = bandH_ ? bandY_ : 0, sh = bandH_ ? bandH_ : H, oy = roundY_ + roundDy_ - sh / 2 - sy; M5.Display.setClipRect(roundX_ - 160, oy + sy, W, sh); canvas.pushSprite(roundX_ - 160, oy); M5.Display.clearClipRect(); return size_t(W) * sh * 2; }
  if (roundR_) { const int sy = bandH_ ? bandY_ : 0, sh = bandH_ ? bandH_ : H; M5.Display.startWrite(); size_t px = blit54(&M5.Display, (const uint16_t*)canvas.getBuffer(), 0, sy, W, sh, roundX_ - 200, roundY_ + roundDy_ - sh * 5 / 8, roundX_, roundY_, roundR_); M5.Display.endWrite(); return px * 2; }
#endif
  if (!bandH_) { canvas.pushSprite(ox_, oy_); return size_t(W) * H * 2; } M5.Display.setClipRect(ox_, oy_ + bandY_, W, bandH_); canvas.pushSprite(ox_, oy_); M5.Display.clearClipRect(); return size_t(W) * bandH_ * 2; }
 uint32_t frames = 0, dirtyTiles = 0, pushedBytes = 0, fullFallbacks = 0;
 explicit Presenter(M5Canvas& c) : canvas(c), shadowCanvas(&M5.Display) {}
 // 描画の前に転送を待たなくてよい方式（転送元が canvas ではない）
 bool overlaps() const { return mode_ == PresentMode::Dbuf || mode_ == PresentMode::DbufDiff; }
 PresentMode mode() const { return mode_; }
 static const char* name(PresentMode m) { return m == PresentMode::Diff ? "diff" : m == PresentMode::Dma ? "dma" : m == PresentMode::Dbuf ? "dbuf" : m == PresentMode::DbufDiff ? "dbufdiff" : "full"; }
 // 転送中の DMA を終わらせる（canvas へ書く前・SD に触る前に必ず呼ぶ）。CardLease も同じ waitDMA+endWrite をする
 void settle() { if (dmaOpen) { M5.Display.waitDMA(); M5.Display.endWrite(); dmaOpen = false; } }
 bool setMode(PresentMode m) {
  settle();
  if (m == PresentMode::Diff && !prev) { prev = (uint8_t*)heap_caps_malloc(W * H * 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT); if (!prev) return false; }
  if (m != PresentMode::Diff && prev) { free(prev); prev = nullptr; }
  if ((m == PresentMode::Dbuf || m == PresentMode::DbufDiff) && !shadow) {
   shadow = (uint8_t*)heap_caps_malloc(W * H * 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT); if (!shadow) return false;
   shadowCanvas.setColorDepth(16); shadowCanvas.setBuffer(shadow, W, H, 16);
  }
  if (m != PresentMode::Dbuf && m != PresentMode::DbufDiff && shadow) { shadowCanvas.deleteSprite(); free(shadow); shadow = nullptr; }
  mode_ = m; prevValid = false; shadowValid = false; frames = dirtyTiles = pushedBytes = fullFallbacks = 0; return true;
 }
 void invalidate() { prevValid = false; }
 void push() {
  frames++;
  if (mode_ == PresentMode::DbufDiff && shadow) {
   settle();
   if (shadowValid && pushDiffDbuf()) return;
   if (shadowValid) fullFallbacks++;
   memcpy(shadow, canvas.getBuffer(), W * H * 2); M5.Display.startWrite(); shadowCanvas.pushSprite(ox_, oy_); dmaOpen = true; pushedBytes += W * H * 2; shadowValid = true; return;
  }
  if (mode_ == PresentMode::Dbuf && shadow) { settle(); memcpy(shadow, canvas.getBuffer(), W * H * 2); M5.Display.startWrite(); shadowCanvas.pushSprite(ox_, oy_); dmaOpen = true; pushedBytes += W * H * 2; return; }
  if (mode_ == PresentMode::Dma) { settle(); M5.Display.startWrite(); canvas.pushSprite(ox_, oy_); dmaOpen = true; pushedBytes += W * H * 2; return; }
  if (mode_ == PresentMode::Diff && prev && prevValid) { if (pushDiff()) return; fullFallbacks++; }
  pushedBytes += blit();
  if (prev) { memcpy(prev, canvas.getBuffer(), W * H * 2); prevValid = true; }
 }
private:
 // DbufDiff: 描画済みの canvas を転送用の写し（= 画面に出ている内容）と比べ、変わったタイルだけ写しへコピーして DMA で送る
 bool pushDiffDbuf() {
  const uint8_t* cur = (const uint8_t*)canvas.getBuffer(); if (!cur) return false;
  int8_t first[TY], last[TY]; int dirty = 0;
  for (int ty = 0; ty < TY; ty++) {
   first[ty] = -1; last[ty] = -1;
   for (int tx = 0; tx < TX; tx++) {
    bool diff = false;
    for (int r = 0; r < TH && !diff; r++) { size_t o = size_t(ty * TH + r) * kStride + tx * TW * 2; diff = memcmp(cur + o, shadow + o, TW * 2) != 0; }
    if (diff) { if (first[ty] < 0) first[ty] = tx; last[ty] = tx; dirty++; }
   }
  }
  dirtyTiles += dirty;
  if (dirty == 0) return true;
  if (dirty > TX * TY * 8 / 10) return false;
  int rects[TY][4], nr = 0, ty = 0;
  while (ty < TY) {
   if (first[ty] < 0) { ty++; continue; }
   int y1 = ty; while (y1 + 1 < TY && first[y1 + 1] == first[ty] && last[y1 + 1] == last[ty]) y1++;
   rects[nr][0] = first[ty] * TW; rects[nr][1] = ty * TH; rects[nr][2] = (last[ty] - first[ty] + 1) * TW; rects[nr][3] = (y1 - ty + 1) * TH; nr++; ty = y1 + 1;
  }
  for (int i = 0; i < nr; i++) for (int r = rects[i][1]; r < rects[i][1] + rects[i][3]; r++) memcpy(shadow + size_t(r) * kStride + rects[i][0] * 2, cur + size_t(r) * kStride + rects[i][0] * 2, rects[i][2] * 2);
  M5.Display.startWrite();
  for (int i = 0; i < nr; i++) { M5.Display.setClipRect(rects[i][0] + ox_, rects[i][1] + oy_, rects[i][2], rects[i][3]); shadowCanvas.pushSprite(ox_, oy_); pushedBytes += rects[i][2] * rects[i][3] * 2; }
  M5.Display.clearClipRect(); dmaOpen = true; return true;
 }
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
   M5.Display.setClipRect(x + ox_, y + oy_, w, h); canvas.pushSprite(ox_, oy_); M5.Display.clearClipRect(); pushedBytes += w * h * 2;
   for (int r = y; r < y + h; r++) memcpy(prev + size_t(r) * kStride + x * 2, cur + size_t(r) * kStride + x * 2, w * 2);
   ty = y1 + 1;
  }
  return true;
 }
};
}
