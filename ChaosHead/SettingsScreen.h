#pragma once
// 設定の画面（CoreS3）の描画・当たり判定・保存。並ぶ項目と値の変わり方は runtime/Settings.h（ブラウザと共通）。
// 操作の型は SplashBox の設定と同じ: 1 項目ずつ選ぶ。下の帯の「▲前・変える・▼次」、画面の上・中・下を触っても同じ
// （中の段は左半分で下げる・右半分で上げる）。閉じたときに NVS へ保存する。
// 色は Ui.h のものだけを使う。絵は使わない（文字と図形だけ）。同じ中身なら描き直さない（draw が false を返したら転送もしない）。
#include <Preferences.h>
#include "Ui.h"
#include "../runtime/Settings.h"
namespace device {
// 設定の保存。NVS の専用の名前空間 "chaoscfg" の鍵 "cfg"（runtime/Settings.h の encode の形・先頭が版）。
// セーブ（chaoshead）・物語（chaosstory）・旧い傾き（chaostilt）・無音（chaosaud）の名前空間には書かない。
struct SettingsStore {
 static constexpr const char* kSpace = "chaoscfg";
 static constexpr const char* kKey = "cfg";
 // 保存があって読めたら true。無ければ out は初期値のまま false（呼ぶ側が旧い置き場から写す）
 static bool load(chaos::settings::Data& out) {
  out = chaos::settings::Data{};
  Preferences p; if (!p.begin(kSpace, true)) return false;
  uint8_t raw[64]; size_t n = p.getBytesLength(kKey);
  if (!n || n > sizeof raw || p.getBytes(kKey, raw, n) != n) { p.end(); return false; }
  p.end(); return chaos::settings::decode(raw, n, out);
 }
 // 同じ中身なら書かない（フラッシュを減らさない）
 static bool save(const chaos::settings::Data& d) {
  uint8_t raw[chaos::settings::kBytes], old[chaos::settings::kBytes]; chaos::settings::encode(d, raw);
  Preferences p; if (!p.begin(kSpace, false)) return false;
  bool same = p.getBytesLength(kKey) == sizeof old && p.getBytes(kKey, old, sizeof old) == sizeof old && !memcmp(raw, old, sizeof raw);
  bool ok = same || p.putBytes(kKey, raw, sizeof raw) == sizeof raw;
  p.end(); return ok;
 }
};
class SettingsScreen {
 static constexpr int kBandY = 196, kCardY = 68, kCardH = 80;
 uint32_t drawn_ = 0; char note_[48] = "";
 static int jpWidth(M5Canvas& c, const char* s) { c.setFont(&fonts::lgfxJapanGothic_12); c.setTextSize(1); int w = c.textWidth(s); c.setFont(nullptr); return w; }
 static const char* label(chaos::settings::Item it) {
  using chaos::settings::Item;
  switch (it) {
   case Item::Bgm: return "BGM の音量"; case Item::Sfx: return "効果音の音量"; case Item::Voice: return "台詞の声の音量"; case Item::Brightness: return "明るさ";
   case Item::Story: return "物語"; case Item::TextSpeed: return "文字送りの速さ"; case Item::AutoAdvance: return "自動送り";
   case Item::Tilt: return "傾き操作"; case Item::TiltSens: return "傾きの感度"; case Item::TiltCal: return "傾きを合わせる";
   case Item::ShowLoad: return "負荷の表示"; case Item::Diagnostics: return "診断の画面"; case Item::Reset: return "設定を初期値に";
   case Item::Launcher: return "ランチャーへ戻る"; case Item::Close: return "閉じる"; default: return "";
  }
 }
 static uint32_t hash(const char* s) { uint32_t h = 2166136261u; for (; *s; s++) h = (h ^ uint8_t(*s)) * 16777619u; return h; }
public:
 chaos::settings::Menu menu;
 enum class Zone : uint8_t { None, Prev, Next, Down, Up };
 // 触った場所の意味。下の帯: 左＝前・中＝変える（上げる）・右＝次。帯より上: 上の段＝前・下の段＝次・中の段は左半分で下げる／右半分で上げる
 static Zone hit(int x, int y) {
  if (x < 0 || x >= 320 || y < 0 || y >= 240) return Zone::None;
  if (y >= kBandY) return x < 107 ? Zone::Prev : x < 213 ? Zone::Up : Zone::Next;
  if (y < kCardY) return Zone::Prev;
  if (y >= kCardY + kCardH) return Zone::Next;
  return x < 160 ? Zone::Down : Zone::Up;
 }
 // 下の帯の左と右を同時に押している（SplashBox と同じ「閉じる」の操作）
 static bool closeCombo(int x0, int y0, int x1, int y1) { return y0 >= kBandY && y1 >= kBandY && ((x0 < 107 && x1 >= 213) || (x1 < 107 && x0 >= 213)); }
 void invalidate() { drawn_ = 0; }
 void note(const char* s) { snprintf(note_, sizeof note_, "%s", s); }
 // 描き直したら true。中身が前と同じなら何も描かず false（呼ぶ側は画面へ送らない）
 bool draw(M5Canvas& c, ui::Kit& kit, bool muted) {
  using namespace chaos::settings;
  const uint32_t sig = (menu.signature() ^ (hash(note_) * 31u) ^ (muted ? 0x9e3779b9u : 0u)) | 1u;
  if (sig == drawn_) return false;
  drawn_ = sig;
  char b[48]; const int n = menu.count ? menu.count : 1;
  c.fillScreen(ui::kBg);
  c.fillRect(0, 0, 320, 24, ui::kPanel); c.drawFastHLine(0, 24, 320, ui::kLine); c.fillRect(0, 0, 3, 24, ui::kSand);
  jpText(c, 12, 12, "設定", ui::kSand, middle_left);
  snprintf(b, sizeof b, "%u / %u", unsigned(menu.cursor + 1), unsigned(menu.count)); kit.right(312, 12, b, ui::kDim);
  // いま何番目か（小さな四角の列）
  for (int i = 0; i < n; i++) { int x = 160 - (n - 1) * 5 + i * 10; if (i == menu.cursor) c.fillRect(x - 3, 30, 6, 6, ui::kSand); else c.fillRect(x - 1, 32, 2, 2, ui::kLine); }
  if (!menu.count) return true;
  jpText(c, 160, 54, label(menu.items[(menu.cursor + n - 1) % n]), ui::kDim);
  jpText(c, 160, 162, label(menu.items[(menu.cursor + 1) % n]), ui::kDim);
  const Item it = menu.current();
  kit.plate(12, kCardY, 296, kCardH, ui::kPanel, ui::kSand);
  jpText(c, 160, kCardY + 26, label(it), ui::kInk, middle_center, 2);
  // 値: 段は目盛り、あり／なしはスイッチ、ほかは文字
  const int vy = kCardY + 60; int level = -1, levels = 0, toggle = -1; uint16_t color = ui::kSand; b[0] = 0;
  static const char* const kSpeed[kTextSpeeds] = {"ゆっくり", "やや遅い", "ふつう", "速い", "最速"};
  switch (it) {
   case Item::Bgm: level = menu.data.bgm; levels = kVolumeMax; if (muted) snprintf(b, sizeof b, "%d（消音中）", level); else snprintf(b, sizeof b, "%d", level); break;
   case Item::Sfx: level = menu.data.sfx; levels = kVolumeMax; if (muted) snprintf(b, sizeof b, "%d（消音中）", level); else snprintf(b, sizeof b, "%d", level); break;
   case Item::Voice: level = menu.data.voice; levels = kVolumeMax; if (level == 0) snprintf(b, sizeof b, "切"); else if (muted) snprintf(b, sizeof b, "%d（消音中）", level); else snprintf(b, sizeof b, "%d", level); break;
   case Item::Brightness: level = menu.data.brightness; levels = kBrightnessLevels; snprintf(b, sizeof b, "%d", level); break;
   case Item::TextSpeed: level = menu.data.textSpeed + 1; levels = kTextSpeeds; snprintf(b, sizeof b, "%s", kSpeed[menu.data.textSpeed % kTextSpeeds]); break;
   case Item::TiltSens: level = menu.data.tiltSens + 1; levels = kTiltLevels; snprintf(b, sizeof b, "%d", level); break;
   case Item::Story: toggle = menu.data.story; break;
   case Item::AutoAdvance: toggle = menu.data.autoAdvance; break;
   case Item::Tilt: toggle = menu.data.tilt; break;
   case Item::ShowLoad: toggle = menu.data.showLoad; break;
   case Item::TiltCal: snprintf(b, sizeof b, "今の持ち方を基準にする（%+.2f）", double(menu.data.tiltOffsetMilli) * .001); break;
   case Item::Diagnostics: snprintf(b, sizeof b, "開く"); break;
   case Item::Reset: snprintf(b, sizeof b, "%s", menu.resetArm ? "もう一度押すと戻します" : "戻す"); if (menu.resetArm) color = ui::kAmber; break;
   case Item::Launcher: snprintf(b, sizeof b, "保存して移る"); break;
   case Item::Close: snprintf(b, sizeof b, "保存して戻る"); break;
   default: break;
  }
  if (levels > 0) {
   const int sw = levels > 5 ? 12 : 20, gap = 3, bar = levels * sw + (levels - 1) * gap, tw = jpWidth(c, b), x0 = 160 - (bar + 10 + tw) / 2;
   for (int i = 0; i < levels; i++) { int x = x0 + i * (sw + gap); if (i < level) c.fillRect(x, vy - 4, sw, 8, ui::kSand); else c.drawRect(x, vy - 4, sw, 8, ui::kLine); }
   jpText(c, x0 + bar + 10, vy, b, ui::kInk, middle_left);
   // 下げる・上げるの目印
   c.fillTriangle(26, kCardY + 26, 34, kCardY + 20, 34, kCardY + 32, ui::kSteel); c.fillTriangle(294, kCardY + 26, 286, kCardY + 20, 286, kCardY + 32, ui::kSteel);
  } else if (toggle >= 0) {
   const char* s = toggle ? "あり" : "なし"; const int tw = jpWidth(c, s), x0 = 160 - (34 + 8 + tw) / 2;
   c.fillRect(x0, vy - 7, 34, 14, toggle ? ui::rgb(40, 52, 40) : ui::kPanelHi); c.drawRect(x0, vy - 7, 34, 14, toggle ? ui::kOlive : ui::kLine);
   c.fillRect(toggle ? x0 + 20 : x0 + 3, vy - 4, 11, 8, toggle ? ui::kOlive : ui::kDim);
   jpText(c, x0 + 42, vy, s, toggle ? ui::kOlive : ui::kDim, middle_left);
   c.fillTriangle(294, kCardY + 26, 286, kCardY + 20, 286, kCardY + 32, ui::kSteel);
  } else {
   jpText(c, 160, vy, b, color);
   c.fillTriangle(294, kCardY + 26, 286, kCardY + 20, 286, kCardY + 32, ui::kSteel);
  }
  if (note_[0]) jpText(c, 160, 182, note_, ui::kAmber);
  // 下の帯: ▲前・変える・▼次
  static const char* const kBand[3] = {"前", "変える", "次"};
  for (int i = 0; i < 3; i++) {
   const int x = 4 + i * 106, cx = x + 50, cy = kBandY + 22;
   kit.button(x, kBandY + 3, 100, 38, "", i == 1 ? ui::Tone::Primary : ui::Tone::Normal);
   if (i == 0) c.fillTriangle(cx - 22, cy + 5, cx - 10, cy + 5, cx - 16, cy - 5, ui::kInk);
   else if (i == 2) c.fillTriangle(cx - 22, cy - 5, cx - 10, cy - 5, cx - 16, cy + 5, ui::kInk);
   jpText(c, i == 1 ? cx : cx + 6, cy, kBand[i], i == 1 ? ui::kSand : ui::kInk);
  }
  return true;
 }
 // 開く・戻ってきたとき: 必ず描き直す。添え書きは消す
 void open() { note_[0] = 0; drawn_ = 0; }
 void clearNote() { note_[0] = 0; }
};
}
