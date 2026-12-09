#pragma once
// 設定（遊び手が変えられる項目）の決まり。ブラウザ（WebAssembly）と CoreS3 が同じものを使う。
// ここは「どの項目が並ぶか・押したら値がどう変わるか・保存の形と版」だけを持ち、描画・音・保存先への読み書きは各端末が行う。
// 手本は SplashBox の設定（1 項目ずつ選び、変える。段の項目は端で一周する。初期値に戻すのは 2 回押し。閉じたときに保存）。
//
// 守ること:
//  - セーブ（進行）には触れない。設定は端末ごとの専用の置き場（CoreS3 は NVS の名前空間 chaoscfg、ブラウザは localStorage の専用の鍵）。
//  - 文字送りの速さ・自動送りは物語の保存（story::Save の textSpeed・autoMode）が正。会話の画面の「オート」でも変わるので、
//    設定の保存には入れず、端末が開くたびに mirrorStory() で写し、変えたら物語の保存へ書く（置き場を 2 つにしない）。
//  - 保存の形は先頭が版、後ろへ足すだけ（並びを変えない）。短い保存は足りない分を初期値で、長い保存は知っている分だけ読む。
#include <stdint.h>
#include <stddef.h>
namespace chaos { namespace settings {
constexpr uint8_t kVersion = 1;
constexpr size_t kBytes = 12;              // 版 1 の保存の大きさ（encode の並び。11 バイト目＝声の音量・12 バイト目＝傾きの向きは後から足した。短い保存は初期値）
constexpr uint8_t kVolumeMax = 10;         // 音量 0..10（6 が従来の固定の音量）
constexpr uint8_t kBrightnessLevels = 5;   // 明るさ 1..5（3 が従来の明るさ）
constexpr uint8_t kTextSpeeds = 5;         // 文字送り 0..4（1 文字あたりの ms。2 が従来の 35ms）
constexpr uint8_t kTextSpeedMs[kTextSpeeds] = {70, 50, 35, 22, 12};
constexpr uint8_t kTiltLevels = 5;         // 傾きの感度 0..4（device::Tilt::kGain と同じ段の数。2 が従来の固定値）
constexpr int16_t kTiltOffsetLimit = 1999; // 傾きの基準（1/1000 g）。device::Tilt の「-2 < offset < 2」と同じ範囲

struct Data {
  uint8_t version = kVersion;
  uint8_t bgm = 6, sfx = 6;        // 0..kVolumeMax
  uint8_t voice = 6;               // 台詞の声の音量 0..kVolumeMax（実機。0 は声を出さない）
  uint8_t brightness = 3;          // 1..kBrightnessLevels（CoreS3 だけ）
  uint8_t story = 1;               // 物語（会話・章の扉・航行）を出す
  uint8_t tilt = 1, tiltSens = 2;  // 傾き操作（CoreS3 だけ）
  uint8_t showLoad = 0;            // 負荷の表示（FPS など）
  int16_t tiltOffsetMilli = 0;     // 傾きの基準（合わせ直しで決まる）
  uint8_t tiltInvert = 0;          // 傾きの左右を入れ替える（2026-12-09 利用者）
  // ---- ここから下は保存しない（物語の保存の写し）----
  uint8_t textSpeed = 2;           // 0..kTextSpeeds-1
  uint8_t autoAdvance = 0;
};

inline uint8_t clampU8(int v, int lo, int hi) { return uint8_t(v < lo ? lo : v > hi ? hi : v); }
// 範囲の外の値を初期値か端へ寄せる（壊れた保存・将来の版の値で画面や音が壊れないように）
inline void sanitize(Data& d) {
  const Data def;
  d.version = kVersion;
  if (d.bgm > kVolumeMax) d.bgm = def.bgm;
  if (d.sfx > kVolumeMax) d.sfx = def.sfx;
  if (d.voice > kVolumeMax) d.voice = def.voice;
  if (d.brightness < 1 || d.brightness > kBrightnessLevels) d.brightness = def.brightness;
  d.story = d.story ? 1 : 0;
  d.tilt = d.tilt ? 1 : 0;
  if (d.tiltSens >= kTiltLevels) d.tiltSens = def.tiltSens;
  d.showLoad = d.showLoad ? 1 : 0;
  d.tiltInvert = d.tiltInvert ? 1 : 0;
  if (d.tiltOffsetMilli > kTiltOffsetLimit || d.tiltOffsetMilli < -kTiltOffsetLimit) d.tiltOffsetMilli = 0;
  if (d.textSpeed >= kTextSpeeds) d.textSpeed = def.textSpeed;
  d.autoAdvance = d.autoAdvance ? 1 : 0;
}
// 保存の形（kBytes バイト・リトルエンディアン）: 版, bgm, sfx, 明るさ, 物語, 傾き, 感度, 負荷の表示, 基準の下位, 基準の上位, 声の音量, 傾きの向き
inline void encode(const Data& d, uint8_t* out) {
  out[0] = kVersion; out[1] = d.bgm; out[2] = d.sfx; out[3] = d.brightness; out[4] = d.story; out[5] = d.tilt; out[6] = d.tiltSens; out[7] = d.showLoad;
  const uint16_t off = uint16_t(d.tiltOffsetMilli);
  out[8] = uint8_t(off & 255); out[9] = uint8_t(off >> 8); out[10] = d.voice; out[11] = d.tiltInvert;
}
// 読めたら true。読めない（空・版 0）ときは out は初期値のまま false（端末は古い置き場からの読み替えへ進む）。
// 版が違っても、先頭からの並びは同じ約束なので、ある分だけ読む。文字送り・自動送りは触らない（初期値のまま。端末が写す）。
inline bool decode(const uint8_t* p, size_t n, Data& out) {
  out = Data{};
  if (!p || n < 2 || p[0] == 0) return false;
  if (n > 1) out.bgm = p[1];
  if (n > 2) out.sfx = p[2];
  if (n > 3) out.brightness = p[3];
  if (n > 4) out.story = p[4];
  if (n > 5) out.tilt = p[5];
  if (n > 6) out.tiltSens = p[6];
  if (n > 7) out.showLoad = p[7];
  if (n > 9) out.tiltOffsetMilli = int16_t(uint16_t(p[8]) | uint16_t(p[9]) << 8);
  if (n > 10) out.voice = p[10];
  if (n > 11) out.tiltInvert = p[11];
  sanitize(out);
  return true;
}
// 文字送りの ms（story::Save::textSpeed、10..100）にいちばん近い段
inline uint8_t textSpeedLevel(int ms) {
  int best = 0, bestDiff = 1 << 30;
  for (int i = 0; i < kTextSpeeds; i++) { int diff = ms - int(kTextSpeedMs[i]); if (diff < 0) diff = -diff; if (diff < bestDiff) { bestDiff = diff; best = i; } }
  return uint8_t(best);
}
inline int16_t tiltOffsetToMilli(float offset) {
  if (!(offset > -2.f && offset < 2.f)) return 0;
  const float v = offset * 1000.f;
  const int r = int(v < 0 ? v - .5f : v + .5f);
  return int16_t(r > kTiltOffsetLimit ? kTiltOffsetLimit : r < -kTiltOffsetLimit ? -kTiltOffsetLimit : r);
}
// 設定の保存がまだ無いときの読み替え（一方向）。CoreS3 の旧い置き場（名前空間 chaostilt の on・sens・off）を写す。
// 旧い置き場は読むだけで、消さない・書かない。
inline Data adoptLegacyTilt(bool on, uint8_t sens, float offset) {
  Data d;
  d.tilt = on ? 1 : 0;
  d.tiltSens = sens;
  d.tiltOffsetMilli = tiltOffsetToMilli(offset);
  sanitize(d);
  return d;
}

// 設定に並べる項目（この順に並ぶ）。端末に無い機能・今は関係の無い項目は出さない（Menu::visible）。
enum class Item : uint8_t { Bgm = 0, Sfx, Brightness, Story, TextSpeed, AutoAdvance, Tilt, TiltSens, TiltCal, ShowLoad, Diagnostics, Reset, Launcher, Close, Voice, TiltInvert, Count };
// 並ぶ順（数値は保存・ブラウザの項目番号なので変えず、Voice・TiltInvert は後ろの番号のまま、効果音の次・感度の次に並べる）
constexpr Item kOrder[] = { Item::Bgm, Item::Sfx, Item::Voice, Item::Brightness, Item::Story, Item::TextSpeed, Item::AutoAdvance, Item::Tilt, Item::TiltSens, Item::TiltInvert, Item::TiltCal, Item::ShowLoad, Item::Diagnostics, Item::Reset, Item::Launcher, Item::Close };
// 端末が持つ機能
constexpr uint8_t kCapDevice = 1;    // CoreS3: 明るさ・傾き・診断の画面
constexpr uint8_t kCapLauncher = 2;  // ランチャー（M5BootLoader）から起動した
constexpr uint8_t kCapVoice = 4;     // 台詞の声がある端末（実機。ブラウザは自前で足すまで出さない）
// 押した結果。Changed＝値が変わった（端末はすぐ反映する）、Calibrate＝傾きを測って setTiltOffset() を呼ぶ、
// Diagnostics＝診断の画面へ、ResetArmed＝もう 1 回押すと初期値、ResetDone＝初期値に戻した、Launcher＝保存してランチャーへ、Close＝保存して閉じる。
enum class Action : uint8_t { None = 0, Changed, Calibrate, Diagnostics, ResetArmed, ResetDone, Launcher, Close };

struct Menu {
  Data data;
  uint8_t caps = 0;
  Item items[size_t(Item::Count)]{};
  uint8_t count = 0, cursor = 0, resetArm = 0;
  bool dirty = false;  // 保存していない変更がある

  bool visible(Item i) const {
    switch (i) {
      case Item::Brightness: case Item::Tilt: case Item::Diagnostics: return caps & kCapDevice;
      case Item::TiltSens: case Item::TiltInvert: case Item::TiltCal: return (caps & kCapDevice) && data.tilt;
      case Item::TextSpeed: case Item::AutoAdvance: return data.story;
      case Item::Launcher: return caps & kCapLauncher;
      case Item::Voice: return caps & kCapVoice;
      case Item::Count: return false;
      default: return true;
    }
  }
  // 並べ直す。選んでいた項目が残っていればそこに留まる
  void build() {
    const Item was = count ? items[cursor < count ? cursor : 0] : Item::Bgm;
    count = 0;
    for (const Item it : kOrder) if (visible(it)) items[count++] = it;
    cursor = 0;
    for (uint8_t i = 0; i < count; i++) if (items[i] == was) cursor = i;
  }
  void open(uint8_t capabilities) { caps = capabilities; resetArm = 0; sanitize(data); build(); }
  Item current() const { return items[cursor < count ? cursor : 0]; }
  void move(int dir) { if (!count) return; cursor = uint8_t((cursor + count + (dir < 0 ? -1 : 1)) % count); resetArm = 0; }
  // 物語の保存から文字送り・自動送りを写す（保存していない変更にはしない）
  void mirrorStory(int textSpeedMs, bool autoMode) { data.textSpeed = textSpeedLevel(textSpeedMs); data.autoAdvance = autoMode ? 1 : 0; }
  void setTiltOffset(float offset) { data.tiltOffsetMilli = tiltOffsetToMilli(offset); dirty = true; }
  // 項目の値（段・あり/なし）。値を持たない項目は -1
  int value(Item i) const {
    switch (i) {
      case Item::Bgm: return data.bgm; case Item::Sfx: return data.sfx; case Item::Voice: return data.voice; case Item::Brightness: return data.brightness;
      case Item::Story: return data.story; case Item::TextSpeed: return data.textSpeed; case Item::AutoAdvance: return data.autoAdvance;
      case Item::Tilt: return data.tilt; case Item::TiltSens: return data.tiltSens; case Item::TiltInvert: return data.tiltInvert; case Item::ShowLoad: return data.showLoad;
      default: return -1;
    }
  }
  // 値をじかに決める（ブラウザのつまみ）。範囲の外は端へ寄せる。変わったら true
  bool set(Item i, int v) {
    if (!visible(i)) return false;
    const int before = value(i);
    switch (i) {
      case Item::Bgm: data.bgm = clampU8(v, 0, kVolumeMax); break;
      case Item::Sfx: data.sfx = clampU8(v, 0, kVolumeMax); break;
      case Item::Voice: data.voice = clampU8(v, 0, kVolumeMax); break;
      case Item::Brightness: data.brightness = clampU8(v, 1, kBrightnessLevels); break;
      case Item::Story: data.story = v ? 1 : 0; break;
      case Item::TextSpeed: data.textSpeed = clampU8(v, 0, kTextSpeeds - 1); break;
      case Item::AutoAdvance: data.autoAdvance = v ? 1 : 0; break;
      case Item::Tilt: data.tilt = v ? 1 : 0; break;
      case Item::TiltSens: data.tiltSens = clampU8(v, 0, kTiltLevels - 1); break;
      case Item::ShowLoad: data.showLoad = v ? 1 : 0; break;
      case Item::TiltInvert: data.tiltInvert = v ? 1 : 0; break;
      default: return false;
    }
    if (value(i) == before) return false;
    resetArm = 0; dirty = true;
    if (i == Item::Story || i == Item::Tilt) build();  // 並ぶ項目が変わる
    return true;
  }
  // 項目を押す。dir は +1（上げる）か -1（下げる）。段の項目は端で一周する（+1 だけでも全部の値へ行ける）
  Action press(Item i, int dir) {
    if (!visible(i)) return Action::None;
    const int d = dir < 0 ? -1 : 1;
    auto cycle = [&](int lo, int hi) { const int n = hi - lo + 1; return lo + ((value(i) - lo + d) % n + n) % n; };
    switch (i) {
      case Item::Bgm: case Item::Sfx: case Item::Voice: set(i, cycle(0, kVolumeMax)); return Action::Changed;
      case Item::Brightness: set(i, cycle(1, kBrightnessLevels)); return Action::Changed;
      case Item::TextSpeed: set(i, cycle(0, kTextSpeeds - 1)); return Action::Changed;
      case Item::TiltSens: set(i, cycle(0, kTiltLevels - 1)); return Action::Changed;
      case Item::Story: case Item::AutoAdvance: case Item::Tilt: case Item::ShowLoad: case Item::TiltInvert: set(i, !value(i)); return Action::Changed;
      case Item::TiltCal: resetArm = 0; return Action::Calibrate;
      case Item::Diagnostics: resetArm = 0; return Action::Diagnostics;
      case Item::Reset:
        if (++resetArm < 2) return Action::ResetArmed;
        data = Data{}; resetArm = 0; dirty = true; build();
        for (uint8_t k = 0; k < count; k++) if (items[k] == Item::Reset) cursor = k;
        return Action::ResetDone;
      case Item::Launcher: resetArm = 0; return Action::Launcher;
      case Item::Close: resetArm = 0; return Action::Close;
      default: return Action::None;
    }
  }
  Action change(int dir) { return count ? press(current(), dir) : Action::None; }
  // 画面の中身の印（同じなら描き直さない）。0 は「まだ描いていない」に使う
  uint32_t signature() const {
    uint32_t h = 2166136261u;
    auto add = [&](uint32_t v) { h = (h ^ v) * 16777619u; };
    add(cursor); add(count); add(resetArm); add(caps);
    add(data.bgm); add(data.sfx); add(data.voice); add(data.brightness); add(data.story); add(data.tilt); add(data.tiltSens); add(data.showLoad);
    add(uint16_t(data.tiltOffsetMilli)); add(data.textSpeed); add(data.autoAdvance); add(data.tiltInvert);
    return h | 1u;
  }
};
}}
