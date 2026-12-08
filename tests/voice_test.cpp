// 台詞の声（runtime/Voice.h）のホスト試験: 行→声の番号・目録の読み込み・声の有無・止める動き・取り込みの輪。
// 目的: 実機で声が違う行に鳴る・台本と違う声が鳴る・飛ばした後も鳴り続ける・目録が壊れていても会話が止まらない、を機械で防ぐ。
// 根拠: 声の番号と index.bin の形は tools/audio_v2/voice_keys.py と同じ（引数に Python が作った index.bin を渡すと突き合わせる）。
// 使い方: g++ -std=c++17 tests/voice_test.cpp -o /tmp/voice-tests && /tmp/voice-tests [index.bin]
#include <cassert>
#include <cstdio>
#include <string>
#include <vector>
#include "../runtime/Voice.h"
#include "../runtime/AssetFormat.h"
using namespace chaos::voice;

static void le16(std::vector<uint8_t>& v, uint32_t x) { v.push_back(x & 255); v.push_back((x >> 8) & 255); }
static void le32(std::vector<uint8_t>& v, uint32_t x) { le16(v, x & 0xFFFF); le16(v, x >> 16); }
static uint32_t textCrc(const char* t) { return chaos::crc32(t, strlen(t)); }
static std::vector<uint8_t> makeIndex(std::vector<Entry> e, uint16_t variant = kVariantWav16k) {
  std::vector<uint8_t> body;
  for (auto& x : e) { le16(body, x.vn); le16(body, x.ms); le32(body, x.bytes); le32(body, x.textCrc); }
  std::vector<uint8_t> v{'C', 'H', 'V', 'X'}; le16(v, 1); le16(v, uint32_t(e.size())); le32(v, chaos::crc32(body.data(), body.size())); le32(v, variant);
  v.insert(v.end(), body.begin(), body.end()); return v;
}
struct FakeOut : Out {
  bool isBusy = false, failBegin = false; int begins = 0, stops = 0, pumps = 0, wholes = 0; std::string path; uint8_t level = 0; std::vector<uint8_t> idx; bool idxOk = true;
  bool begin(const char* p, const Entry&, uint8_t l) override { begins++; if (failBegin) return false; path = p; level = l; isBusy = true; return true; }
  void pump() override { pumps++; }
  void stop() override { if (isBusy) stops++; isBusy = false; }
  void release() override { isBusy = false; }
  bool busy() const override { return isBusy; }
  void setLevel(uint8_t l) override { level = l; }
  bool whole(const char*, uint8_t*& buf, size_t& n) override {
    wholes++; if (!idxOk) return false; buf = (uint8_t*)malloc(idx.size()); memcpy(buf, idx.data(), idx.size()); n = idx.size(); return true;
  }
};

static void numbers() {
  assert(number(0, 0) == 0 && number(1, 0) == 64 && number(810, 63) == 810 * 64 + 63);
  assert(number(5, 64) == kNone && number(1024, 0) == kNone);   // 1 場面 63 行まで・u16 に収まる範囲
  char p[96]; assert(path(5 * 64 + 2, p, sizeof p) && !strcmp(p, "/ChaosHead/voice/00/00322.wav"));
  assert(path(810 * 64 + 63, p, sizeof p) && !strcmp(p, "/ChaosHead/voice/50/51903.wav"));
  assert(chaos::safePath(p) && !path(0x10000, p, sizeof p) && !path(5, p, 8));
}
static void index() {
  const uint32_t a = textCrc("あ"), b = textCrc("い");
  auto raw = makeIndex({{10, 1500, 48000, a}, {322, 200, 6400, b}, {51903, 65535, 2097152, a}});
  Index ix; assert(!ix.ready() && ix.load(raw.data(), raw.size()) && ix.ready() && ix.count() == 3);
  Entry e; assert(ix.find(322, e) && e.ms == 200 && e.bytes == 6400 && e.textCrc == b && e.vn == 322);
  assert(ix.find(10, e) && e.bytes == 48000 && ix.find(51903, e) && e.ms == 65535);
  assert(!ix.find(11, e) && !ix.find(0, e) && !ix.find(70000, e));
  auto empty = makeIndex({}); assert(ix.load(empty.data(), empty.size()) && ix.count() == 0 && !ix.find(1, e));
  auto bad = raw; bad[0] = 'X'; assert(!ix.load(bad.data(), bad.size()) && !ix.ready());                 // 見出しが違う
  bad = raw; bad[kHeaderBytes + 5] ^= 1; assert(!ix.load(bad.data(), bad.size()));                       // 中身の CRC が違う
  bad = raw; bad.pop_back(); assert(!ix.load(bad.data(), bad.size()));                                    // 途中で切れている
  assert(!ix.load(raw.data(), 10) && !ix.load(nullptr, 0));
  auto other = makeIndex({{10, 1, 1, 1}}, 2); assert(!ix.load(other.data(), other.size()));              // 別の型（opus など）の目録は読まない
  auto unsorted = makeIndex({{20, 1, 1, 1}, {10, 1, 1, 1}}); assert(!ix.load(unsorted.data(), unsorted.size()));
}
static void ring() {
  uint8_t mem[8]; Ring r; r.init(mem, 8); uint8_t in[8], out[8];
  assert(r.capacity() == 8 && r.used() == 0 && r.space() == 8);
  for (int i = 0; i < 8; i++) in[i] = uint8_t(i + 1);
  assert(r.write(in, 6) == 6 && r.write(in, 6) == 2 && r.space() == 0);
  assert(r.read(out, 3) == 3 && out[0] == 1 && out[2] == 3 && r.space() == 3);
  assert(r.write(in, 3) == 3 && r.read(out, 8) == 8 && out[0] == 4 && out[1] == 5 && out[2] == 6 && out[3] == 1 && out[4] == 2 && out[5] == 1);  // 巻き戻り
  assert(r.used() == 0 && r.read(out, 4) == 0);
  r.write(in, 4); r.reset(); assert(r.used() == 0);
}
static void controller() {
  FakeOut out; const char* t1 = "こんにちは。"; const char* t2 = "さようなら。";
  out.idx = makeIndex({{uint16_t(number(7, 0)), 900, 28800, textCrc(t1)}, {uint16_t(number(7, 1)), 800, 25600, textCrc(t2)}});
  Controller c; c.attach(&out); c.setLevel(6);
  c.follow(1000, 7, 0, t1);                                              // 台詞が出る → 声が始まる
  assert(out.begins == 1 && out.busy() && out.path == "/ChaosHead/voice/00/00448.wav" && c.last == Result::Playing && c.played == 1 && c.lastMs == 900 && c.indexReady() && out.wholes == 1);
  c.follow(1016, 7, 0, t1); c.follow(1032, 7, 0, t1);                    // 同じ行を毎フレーム渡しても 1 回だけ
  assert(out.begins == 1 && out.stops == 0);
  c.follow(2000, 7, 1, t2);                                              // 次の行へ → 止めて次を鳴らす
  assert(out.stops == 1 && out.begins == 2 && out.path == "/ChaosHead/voice/00/00449.wav" && c.stopped == 1);
  c.follow(2100, -1, -1, nullptr);                                       // 場面の外（スキップ・終わり）→ 止める
  assert(!out.busy() && out.stops == 2);
  c.follow(2200, 7, 1, t2);                                              // 同じ行へ戻れば鳴らし直す
  assert(out.begins == 3 && out.busy());
  c.stop(); assert(!out.busy()); c.follow(2300, 7, 1, t2); assert(out.begins == 4);   // audio.stop 後も同じ行を鳴らし直せる
  // 声が無い行・台本が違う行・音量 0 は黙って飛ばす
  c.follow(3000, 7, 2, "声の無い行"); assert(c.last == Result::NoVoice && !out.busy() && c.noVoice == 1 && out.begins == 4);
  c.follow(3100, 7, 0, "台本が書き換わった"); assert(c.last == Result::Stale && c.stale == 1 && !out.busy());
  c.follow(3200, 7, 63, "x"); assert(c.last == Result::NoVoice);
  c.follow(3250, 9999, 0, "x"); assert(c.last == Result::NoIndex);        // 番号が u16 を超える場面
  c.setLevel(0); c.follow(3300, 7, 0, t1); assert(c.last == Result::Off && !out.busy() && out.begins == 4);
  c.setLevel(10); assert(out.level == 10 && c.level() == 10); c.setLevel(200); assert(c.level() == 10);
  c.follow(3400, 7, 1, t2); assert(out.busy() && out.level == 10);
  // 開始に失敗しても会話は止まらない
  out.failBegin = true; c.follow(3500, 7, 0, t1); assert(c.last == Result::Failed && c.failed == 1 && !out.busy());
  // 目録が取れない・壊れている: 15 秒は試さない。声は飛ばす
  FakeOut o2; Controller d; d.attach(&o2); o2.idxOk = false;
  d.follow(100, 7, 0, t1); assert(d.last == Result::NoIndex && o2.wholes == 1 && !d.indexReady());
  d.follow(5000, 7, 1, t2); assert(o2.wholes == 1);                      // 15 秒以内は再試行しない
  o2.idxOk = true; o2.idx = makeIndex({{uint16_t(number(7, 0)), 900, 28800, textCrc(t1)}});
  d.follow(16000, 7, 0, t1); assert(o2.wholes == 2 && d.indexReady() && o2.busy() && d.last == Result::Playing);
  FakeOut o3; Controller e; e.attach(&o3); o3.idx = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17}; e.preload(0);
  assert(!e.indexReady()); e.follow(1, 7, 0, t1); assert(e.last == Result::NoIndex && !o3.busy());
  // 出口が無い・未接続
  Controller n; n.follow(0, 7, 0, t1); assert(n.last == Result::NoOutput && !n.busy());
  // resetIndex（SD/HTTP を差し替えたとき）
  d.resetIndex(); assert(!d.indexReady() && !o2.busy());
  // pump は出口へ
  int before = o2.pumps; d.pump(); assert(o2.pumps == before + 1);
}
int main(int argc, char** argv) {
  numbers(); index(); ring(); controller();
  if (argc > 1) {   // Python（voice_keys.pack_index）が作った目録を読む: 試験の既知の中身（tests/test_voice_device.py）
    FILE* f = fopen(argv[1], "rb"); assert(f); std::vector<uint8_t> d(1 << 16); size_t n = fread(d.data(), 1, d.size(), f); fclose(f);
    Index ix; assert(ix.load(d.data(), n) && ix.count() == 3);
    Entry e; assert(ix.find(number(7, 1), e) && e.ms == 800 && e.bytes == 25600 && e.textCrc == textCrc("さようなら。"));
    assert(ix.find(number(810, 2), e) && e.ms == 65535 && e.textCrc == textCrc("日本語の台詞"));
    assert(ix.find(number(0, 0), e) && e.bytes == 44);
    std::puts("cross-check ok");
  }
  std::puts("voice tests passed");
}
