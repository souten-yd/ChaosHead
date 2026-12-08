#pragma once
// 物語の台詞の声（実機）の決まり。Arduino に依存しない（試験は tests/voice_test.cpp）。
// 役割の分け方（機種ごとの #ifdef を RuntimeApp に散らさない）:
//   runtime/Voice.h（ここ）   行→声の番号・目録（index.bin）の読み込み・再生の状態・止める/飛ばす決まり
//   Source                   素材の取り寄せの口。SD から読む実装（ChaosHead/VoiceSd.h）と HTTP から少しずつ取る実装（VoiceHttp.h）
//   Out                      音の出口。ChaosHead/VoiceSpeaker.h が Source から WAV を読んでスピーカーの 1 チャンネルへ流す
//   Controller               「台詞が出た/進んだ」(follow) を受けて、Out を開始・停止する
// 声の番号・置き場・index.bin の形は tools/audio_v2/voice_keys.py と同じ（試験 tests/test_voice_device.py が突き合わせる）。
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <atomic>
#include "Types.h"
namespace chaos { namespace voice {
constexpr uint16_t kLinesPerScene = 64;
constexpr uint16_t kVariantWav16k = 1;   // CoreS3・StopWatch の WAV（16 kHz・モノラル・16 bit）。ブラウザの opus などは別の型（別の担い手）
constexpr size_t kHeaderBytes = 16, kEntryBytes = 12;
constexpr uint32_t kNone = 0xFFFFFFFFu;

// 場面 id と行の位置から声の番号（無ければ kNone）。式は voice_keys.voice_no と同じ
inline uint32_t number(uint32_t scene, uint32_t index) {
  if (index >= kLinesPerScene) return kNone;
  const uint32_t vn = scene * kLinesPerScene + index;
  return vn > 0xFFFF ? kNone : vn;
}
// "/ChaosHead/voice/<vn/1024 2 桁>/<vn 5 桁>.wav"（safePath を満たす）
inline bool path(uint32_t vn, char* out, size_t cap) {
  if (vn > 0xFFFF) return false;
  const int n = snprintf(out, cap, "/ChaosHead/voice/%02u/%05u.wav", unsigned(vn >> 10), unsigned(vn));
  return n > 0 && size_t(n) < cap;
}
constexpr const char* kIndexPath = "/ChaosHead/voice/index.bin";

struct Entry { uint16_t vn, ms; uint32_t bytes, textCrc; };

// 目録（index.bin）を取ったときの段ごとの結果（シリアルの voice の index.stage）。どこで落ちたかを機器の外から見分けるため
//   size: 大きさが取れない（HEAD の失敗・SD に無い） / too_big: 0 か 256KB 超 / memory: 置き場が取れない / read: 中身が取れない（GET の失敗）
//   load: 取れたが形が違う（見出し・型・大きさ・CRC・並び） / no_output: 出口が無い / ok: 使える
enum class Fetch : uint8_t { None, NoOutput, Size, TooBig, Memory, Read, Load, Ok };
inline const char* name(Fetch f) {
  switch (f) { case Fetch::NoOutput: return "no_output"; case Fetch::Size: return "size"; case Fetch::TooBig: return "too_big"; case Fetch::Memory: return "memory";
    case Fetch::Read: return "read"; case Fetch::Load: return "load"; case Fetch::Ok: return "ok"; default: return "none"; }
}
constexpr size_t kWholeMax = 256 * 1024;
// 小さい物を丸ごと取る共通の手順（HTTP の機種: 大きさ → 置き場 → 中身）。assets は fileSize(path,total) と readFile(path,buf,n) を持つ物
// （runtime/HttpAssets.h の HttpAssetSource）。fileSize の戻り値の型は Ok を持つ列挙（FetchStatus）。buf は呼び側が free
template <class Assets>
Fetch fetchWhole(Assets& assets, const char* path, void* (*alloc)(size_t), void (*release)(void*), uint8_t*& buf, size_t& n) {
  buf = nullptr; n = 0; size_t total = 0;
  using Status = decltype(assets.fileSize(path, total));
  if (assets.fileSize(path, total) != Status::Ok) return Fetch::Size;
  if (!total || total > kWholeMax) return Fetch::TooBig;
  uint8_t* b = static_cast<uint8_t*>(alloc(total)); if (!b) return Fetch::Memory;
  if (!assets.readFile(path, b, total)) { release(b); return Fetch::Read; }
  buf = b; n = total; return Fetch::Ok;
}

// index.bin の読み取り専用の見え方（バイト列は呼び側が持つ）。声の有無・長さ・大きさ・台詞の CRC を引く
class Index {
  const uint8_t* p_ = nullptr; uint16_t count_ = 0;
  static uint16_t r16(const uint8_t* q) { return uint16_t(q[0] | q[1] << 8); }
  static uint32_t r32(const uint8_t* q) { return uint32_t(q[0]) | uint32_t(q[1]) << 8 | uint32_t(q[2]) << 16 | uint32_t(q[3]) << 24; }
 public:
  bool load(const uint8_t* data, size_t n) {
    p_ = nullptr; count_ = 0;
    if (!data || n < kHeaderBytes || memcmp(data, "CHVX", 4)) return false;
    const uint16_t ver = r16(data + 4), cnt = r16(data + 6), variant = uint16_t(r32(data + 12));
    if (ver != 1 || variant != kVariantWav16k || n != kHeaderBytes + size_t(cnt) * kEntryBytes) return false;
    if (crc32(data + kHeaderBytes, size_t(cnt) * kEntryBytes) != r32(data + 8)) return false;
    uint32_t prev = 0;  // 昇順・重複なし（二分探索の前提）
    for (uint16_t i = 0; i < cnt; i++) { const uint32_t v = r16(data + kHeaderBytes + i * kEntryBytes); if (i && v <= prev) return false; prev = v; }
    p_ = data; count_ = cnt; return true;
  }
  bool ready() const { return p_ != nullptr; }
  uint16_t count() const { return count_; }
  bool find(uint32_t vn, Entry& e) const {
    if (!p_ || vn > 0xFFFF) return false;
    int lo = 0, hi = int(count_) - 1;
    while (lo <= hi) {
      const int mid = (lo + hi) / 2; const uint8_t* q = p_ + kHeaderBytes + size_t(mid) * kEntryBytes; const uint16_t v = r16(q);
      if (v == vn) { e = {v, r16(q + 2), r32(q + 4), r32(q + 8)}; return true; }
      if (v < vn) lo = mid + 1; else hi = mid - 1;
    }
    return false;
  }
};

// 素材の取り寄せの口（AssetSource の考え方: 失敗しても止めない。取れなければ声なしで続く）
struct Source {
  virtual bool open(const char* path, uint32_t bytes) = 0;   // 取り始める（非同期でもよい）。始められなければ false
  virtual int read(uint8_t* dst, size_t n) = 0;              // >0: 読めた / 0: まだ来ていない / <0: 失敗
  virtual void close() = 0;
  virtual Fetch whole(const char* path, uint8_t*& buf, size_t& n) = 0;  // 小さい物（index.bin）を丸ごと取る。Ok のとき buf は呼び側が free
  virtual const char* why() const { return ""; }                       // 最後に始められなかった・途中で落ちた理由（診断用の短い語）
  virtual ~Source() = default;
};
// 音の出口。begin は非同期（pump で流す）。busy は流している間 true
struct Out {
  virtual bool begin(const char* path, const Entry& e, uint8_t level) = 0;
  virtual void pump() = 0;
  virtual void stop() = 0;
  virtual void release() = 0;                  // スピーカーを止めた後に、バッファを返す
  virtual bool busy() const = 0;
  virtual void setLevel(uint8_t level) = 0;
  virtual void released(const void*) {}        // スピーカーが 1 枚使い終えた通知（再生タスクから呼ばれる）
  virtual uint32_t errors() const { return 0; }  // 流している途中の失敗（途中で止まった・時間切れ）の数
  virtual Fetch whole(const char* path, uint8_t*& buf, size_t& n) = 0;
  virtual const char* why() const { return ""; }  // 最後に begin が失敗した・途中で止まった理由（診断用）
  virtual ~Out() = default;
};
// 単一の書き手・単一の読み手のバイト列の輪（HTTP の取り込みタスク → 再生）。容量は 2 のべき乗
class Ring {
  uint8_t* buf_ = nullptr; uint32_t mask_ = 0; std::atomic<uint32_t> head_{0}, tail_{0};
 public:
  void init(uint8_t* b, uint32_t capacityPow2) { buf_ = b; mask_ = capacityPow2 - 1; head_ = tail_ = 0; }
  void reset() { head_ = tail_ = 0; }
  uint32_t capacity() const { return buf_ ? mask_ + 1 : 0; }
  uint32_t used() const { return head_.load(std::memory_order_acquire) - tail_.load(std::memory_order_acquire); }
  uint32_t space() const { return capacity() - used(); }
  uint32_t write(const uint8_t* src, uint32_t n) {
    if (n > space()) n = space();
    const uint32_t h = head_.load(std::memory_order_relaxed);
    for (uint32_t i = 0; i < n; i++) buf_[(h + i) & mask_] = src[i];
    head_.store(h + n, std::memory_order_release); return n;
  }
  uint32_t read(uint8_t* dst, uint32_t n) {
    if (n > used()) n = used();
    const uint32_t t = tail_.load(std::memory_order_relaxed);
    for (uint32_t i = 0; i < n; i++) dst[i] = buf_[(t + i) & mask_];
    tail_.store(t + n, std::memory_order_release); return n;
  }
};

enum class Result : uint8_t { None, Playing, NoVoice, Stale, Off, NoIndex, NoOutput, Failed };
inline const char* name(Result r) {
  switch (r) { case Result::Playing: return "playing"; case Result::NoVoice: return "no_voice"; case Result::Stale: return "stale_text"; case Result::Off: return "off";
    case Result::NoIndex: return "no_index"; case Result::NoOutput: return "no_output"; case Result::Failed: return "failed"; default: return "none"; }
}

// 台詞の表示に追従する。follow は毎フレーム呼んでよい（行が変わったときだけ動く）。
// 行が変わる（次へ・スキップ・場面の終わり）と、鳴っている声は止める。声が無い・文字が合わない・音量 0・出口が無いときは黙って飛ばす。
class Controller {
  Out* out_ = nullptr; Index index_; uint8_t* indexBuf_ = nullptr; bool indexTried_ = false; uint32_t indexTryAt_ = 0;
  uint32_t scene_ = kNone, line_ = kNone; uint8_t level_ = 6;
 public:
  uint32_t played = 0, noVoice = 0, stale = 0, failed = 0, stopped = 0;
  uint32_t lastVn = kNone; char lastFile[48] = ""; Result last = Result::None; uint16_t lastMs = 0;
  // 診断（シリアルの voice）: 目録を取った段の結果・試した回数・大きさ、follow が最後に受け取った台詞の位置（場面の外は -1 のまま上書きしない）と、受け取った行の数
  Fetch indexStage = Fetch::None; uint32_t indexTries = 0, indexBytes = 0;
  int followScene = -1, followLine = -1; uint32_t followLines = 0;
  ~Controller() { free(indexBuf_); }
  void attach(Out* o) { out_ = o; }
  void setLevel(uint8_t l) { level_ = l > 10 ? 10 : l; if (out_) out_->setLevel(level_); }
  uint8_t level() const { return level_; }
  bool busy() const { return out_ && out_->busy(); }
  uint32_t scene() const { return scene_; }
  uint32_t line() const { return line_; }
  bool indexReady() const { return index_.ready(); }
  uint16_t indexCount() const { return index_.count(); }
  uint32_t errors() const { return out_ ? out_->errors() : 0; }
  // 読み込み画面で目録を取る（会話の途中で通信しない）。読み込み画面は待ってよいので、15 秒の間隔を待たずに取り直す
  void preload(uint32_t nowMs) { ensureIndex(nowMs, true); }
  const char* why() const { return out_ ? out_->why() : "no_output"; }
  void pump() { if (out_) out_->pump(); }
  void released(const void* d) { if (out_) out_->released(d); }
  // 台詞を出している間は scene>=0。出していない（場面なし）は scene<0
  void follow(uint32_t nowMs, int scene, int line, const char* text) {
    if (scene < 0 || line < 0) { if (scene_ != kNone) { halt(); scene_ = line_ = kNone; } return; }
    if (uint32_t(scene) == scene_ && uint32_t(line) == line_) return;
    followScene = scene; followLine = line; followLines++;
    halt(); scene_ = uint32_t(scene); line_ = uint32_t(line); start(nowMs, text);
  }
  void stop() { halt(); scene_ = line_ = kNone; }           // 場面の外へ出る・音を止める。次の follow で同じ行でも鳴らし直す
  void release() { halt(); scene_ = line_ = kNone; if (out_) out_->release(); }
  // index.bin を読み直す（SD/HTTP を差し替えたとき）
  void resetIndex() { halt(); free(indexBuf_); indexBuf_ = nullptr; index_ = Index{}; indexTried_ = false; scene_ = line_ = kNone; }
 private:
  void halt() { if (out_ && out_->busy()) { out_->stop(); stopped++; } else if (out_) out_->stop(); }
  void note(Result r) { last = r; }
  bool ensureIndex(uint32_t nowMs, bool force = false) {
    if (index_.ready()) return true;
    if (!out_) { indexStage = Fetch::NoOutput; return false; }
    if (!force && indexTried_ && nowMs - indexTryAt_ < 15000) return false;   // 会話の途中は、取れなかったら 15 秒は試さない（取るのは描画と同じ流れで待つため）
    indexTried_ = true; indexTryAt_ = nowMs; indexTries++;
    uint8_t* b = nullptr; size_t n = 0;
    indexStage = out_->whole(kIndexPath, b, n);
    if (indexStage != Fetch::Ok) { free(b); return false; }
    indexBytes = uint32_t(n);
    if (!index_.load(b, n)) { free(b); indexStage = Fetch::Load; return false; }
    indexBuf_ = b; return true;
  }
  void start(uint32_t nowMs, const char* text) {
    const uint32_t vn = number(scene_, line_); lastVn = vn; lastFile[0] = 0; lastMs = 0;
    if (level_ == 0) { note(Result::Off); return; }
    if (!out_) { note(Result::NoOutput); return; }
    if (vn == kNone || !ensureIndex(nowMs)) { note(Result::NoIndex); noVoice++; return; }
    Entry e;
    if (!index_.find(vn, e)) { note(Result::NoVoice); noVoice++; return; }
    if (!text || crc32(text, strlen(text)) != e.textCrc) { note(Result::Stale); stale++; return; }
    char p[48]; if (!path(vn, p, sizeof p)) { note(Result::Failed); failed++; return; }
    snprintf(lastFile, sizeof lastFile, "%s", p); lastMs = e.ms;
    if (out_->begin(p, e, level_)) { played++; note(Result::Playing); } else { failed++; note(Result::Failed); }
  }
};
}}
