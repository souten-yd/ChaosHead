#pragma once
// 計測の部品。固定長の履歴からフレーム時間の平均・最大・p95・p99 を出し、区間ごとの時間と PSRAM / 内部 RAM の空きを持つ。
// ヒープ確保・SD・描画のどこからでも device::perf() で参照できる（単一のインスタンス）。
#include <Arduino.h>
#include <esp_heap_caps.h>
#include <algorithm>
#include <stdint.h>
namespace device {
// PsBg 以降は draw の内訳（戦闘画面のみ。draw の時間に含まれる）
#ifdef CHAOS_STOPWATCH
// StopWatch: PsRing = まわりの輪（RingHud）の描画と転送。draw・push には含まれない（別に足される）
enum PerfSection : uint8_t { PsUpdate, PsDraw, PsPush, PsSd, PsAudio, PsBg, PsFort, PsUnits, PsFx, PsHud, PsRing, PsCount };
inline const char* const kPerfSectionName[PsCount] = {"update", "draw", "push", "sd", "audio", "draw_bg", "draw_fort", "draw_units", "draw_fx", "draw_hud", "ring"};
#else
enum PerfSection : uint8_t { PsUpdate, PsDraw, PsPush, PsSd, PsAudio, PsBg, PsFort, PsUnits, PsFx, PsHud, PsCount };
inline const char* const kPerfSectionName[PsCount] = {"update", "draw", "push", "sd", "audio", "draw_bg", "draw_fort", "draw_units", "draw_fx", "draw_hud"};
#endif
struct Series {
 static constexpr size_t N = 256;  // 直近 256 フレームの履歴（p95・p99 はここから出す）
 uint32_t v[N]{};
 uint32_t n = 0, max = 0;
 uint64_t sum = 0;
 void reset() { n = max = 0; sum = 0; }
 void add(uint32_t x) { v[n % N] = x; n++; sum += x; if (x > max) max = x; }
 float avg() const { return n ? float(double(sum) / n) : 0.f; }
 uint32_t pct(float p) const {
  size_t m = n < N ? n : N; if (!m) return 0;
  uint32_t t[N]; for (size_t i = 0; i < m; i++) t[i] = v[i]; std::sort(t, t + m);
  size_t i = size_t(p * float(m - 1) + 0.5f); return t[i < m ? i : m - 1];
 }
};
struct HeapNow { size_t free, minEver, largest; };
inline HeapNow heapNow(uint32_t caps) { return {heap_caps_get_free_size(caps), heap_caps_get_minimum_free_size(caps), heap_caps_get_largest_free_block(caps)}; }
class Perf {
public:
 Series interval, work;                       // 単位 us。interval = 描画したフレームの開始から次の開始まで、work = 1 フレームの処理時間
 uint64_t secSum[PsCount]{}; uint32_t secMax[PsCount]{}, secCalls[PsCount]{};
 uint32_t sinceMs = 0;
 // reset 後に観測した最小値（IDF の minimum_free_size は起動からの最小で、リセットできない）
 size_t psramFreeMin = SIZE_MAX, psramLargestMin = SIZE_MAX, intFreeMin = SIZE_MAX, intLargestMin = SIZE_MAX;
 uint32_t lastHeapMs = 0;
 Perf() { reset(); }
 void reset() {
  interval.reset(); work.reset();
  for (int i = 0; i < PsCount; i++) { secSum[i] = 0; secMax[i] = secCalls[i] = 0; }
  sinceMs = millis(); psramFreeMin = psramLargestMin = intFreeMin = intLargestMin = SIZE_MAX; lastHeapMs = 0; sampleHeap(true);
 }
 void add(PerfSection s, uint32_t us) { secSum[s] += us; secCalls[s]++; if (us > secMax[s]) secMax[s] = us; }
 void frame(uint32_t intervalUs, uint32_t workUs) { interval.add(intervalUs); work.add(workUs); sampleHeap(false); }
 // 空きは毎フレーム、最大連続領域（ヒープを走査する）は 1 秒ごと
 void sampleHeap(bool force) {
  uint32_t now = millis(); bool big = force || now - lastHeapMs >= 1000; if (big) lastHeapMs = now;
  size_t pf = heap_caps_get_free_size(MALLOC_CAP_SPIRAM), nf = heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  if (pf < psramFreeMin) psramFreeMin = pf; if (nf < intFreeMin) intFreeMin = nf;
  if (big) { size_t pl = heap_caps_get_largest_free_block(MALLOC_CAP_SPIRAM), nl = heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT); if (pl < psramLargestMin) psramLargestMin = pl; if (nl < intLargestMin) intLargestMin = nl; }
 }
 float fps() const { uint32_t t = millis() - sinceMs; return t && interval.n ? 1000.f * interval.n / t : 0.f; }
};
inline Perf perfInstance;
inline Perf& perf() { return perfInstance; }
struct Timed { PerfSection s; uint32_t t0; explicit Timed(PerfSection s_) : s(s_), t0(micros()) {} ~Timed() { perf().add(s, micros() - t0); } };
}
