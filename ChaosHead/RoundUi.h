#pragma once
// 丸い画面（M5Stack StopWatch・466x466）の「輪の内側」に描く画面。CHAOS_STOPWATCH の版だけが使う（CoreS3 では含めない）。
// CoreS3 の 320x240 を中央に置くのをやめ、画面ごとに丸へ合わせて組み直したもの:
//   タイトル・確認・設定・格納庫・デッキ・装備・物語・航行・戦闘の結果・章の扉・読み込み。
// 決まり:
//   ・文字は英数字が 12x16 以上（Font0 の 2 倍）、日本語は 20px のゴシック（lgfxJapanGothic_20）。6x8 は使わない。
//   ・押せる所は描くときに登録し（zone）、hit() が同じ四角で当たりを返す（描いた所と押せる所がずれない）。
//   ・同じ中身なら描かない（signature）。描くのは変わったときの 1 回だけなので、止まっている画面は 1 バイトも送らない。
//   ・絵（要塞・機体・会話の場面・航行）は canvas（320x240・内部 RAM）に描いたものを 1.25 倍して写す（blit54）。新しい絵は持たない。
// 座標は画面の中心からの相対。描く相手は lgfx::LovyanGFX（実機は M5.Display、host の見本は LGFX_Sprite）。
#include "Ui.h"
#include "GlyphPatch.h"
#include "../runtime/StoryTextLayout.h"
#include <string.h>
#include <stdio.h>
#include <math.h>
namespace device {
// canvas（幅 320・バイト順は表示器と同じ）の四角を 1.25 倍（4 画素 → 5 画素、4 行 → 5 行）して写す。円（中心 ccx,ccy・半径 R）の外は送らない。
// dx,dy = 写す先の左上。j0〜j1 = 写す先の行の範囲（部分だけ描き直すとき）。戻り値 = 送った画素数。
inline size_t blit54(lgfx::LovyanGFX* d, const uint16_t* fb, int sx, int sy, int sw, int sh, int dx, int dy, int ccx, int ccy, int R, int j0 = 0, int j1 = 32767) {
 static uint16_t line[400];
 if (!fb || sw > 320) return 0;
 const int dw = sw * 5 / 4, dh = sh * 5 / 4; int last = -1; size_t px = 0;
 if (j0 < 0) j0 = 0; if (j1 > dh) j1 = dh;
 for (int j = j0; j < j1; j++) {
  const int y = dy + j, ry = y - ccy; if (ry < -R || ry > R) continue;
  const int hw = int(sqrtf(float(R * R - ry * ry)));
  int x0 = dx > ccx - hw ? dx : ccx - hw, x1 = dx + dw < ccx + hw + 1 ? dx + dw : ccx + hw + 1; if (x1 <= x0) continue;
  const int srow = sy + j * 4 / 5;
  if (srow != last) { const uint16_t* s = fb + size_t(srow) * 320 + sx; uint16_t* o = line; for (int k = sw / 4; k > 0; k--) { o[0] = s[0]; o[1] = s[1]; o[2] = s[2]; o[3] = s[3]; o[4] = s[3]; o += 5; s += 4; } last = srow; }
  d->pushImage(x0, y, x1 - x0, 1, (const lgfx::swap565_t*)(line + (x0 - dx))); px += size_t(x1 - x0);
 }
 return px;
}

class RoundUi {
public:
 static constexpr int kR = 204;   // 輪の内側の半径（目盛りは 207 から外）
 struct Stats { uint32_t draws = 0, flushes = 0; uint64_t px = 0; void reset() { *this = Stats{}; } };
 Stats stats;
 // ---- 画面ごとの「押せる所」の番号 ----
 enum Title : int8_t { kTitleItem0 = 0, kTitleYes = 10, kTitleNo = 11 };
 enum Menu : int8_t { kMenuPrev = 0, kMenuNext, kMenuDown, kMenuUp, kMenuClose };
 enum Hangar : int8_t { kHgPrev = 0, kHgNext, kHgSortie, kHgFortPrev, kHgFortNext, kHgRefit, kHgDeck, kHgEquip, kHgSettings, kHgDrill, kHgContinue, kHgEnding };
 enum Deck : int8_t { kDkBack = 0, kDkSlotPrev, kDkSlotNext, kDkFilter, kDkCard0, kDkCard1, kDkCard2, kDkCard3, kDkPagePrev, kDkPageNext, kDkEquip };
 enum Equip : int8_t { kEqBack = 0, kEqSlotPrev, kEqSlotNext, kEqWeapon, kEqUp0, kEqUp1, kEqUp2, kEqTech0, kEqTech1, kEqTech2, kEqActive, kEqDeck };
 enum Story : int8_t { kStNext = 0, kStAuto, kStSkip, kStLog, kStLogPrev, kStLogNext, kStLogBack };
 enum Travel : int8_t { kTrStop = 0 };
 enum Result : int8_t { kRsContinue = 0 };

 // ---- 画面に出す中身（RuntimeApp.cpp が今の状態から組む）----
 struct TitleView { uint8_t cursor = 0; bool enabled[3] = {true, true, true}; bool confirming = false; const char* version = ""; };
 struct MenuView {
  int cursor = 0, count = 1; const char* label = ""; const char* prev = ""; const char* next = "";
  int level = -1, levels = 0, toggle = -1; const char* text = ""; bool warn = false, twoWay = false; const char* note = "";
 };
 struct HangarView {
  int stage = 1, unlocked = 1, credits = 0, reward = 0, fortress = 0, baseLevel = 0, refitPrice = 0, continueStage = 0; bool boss = false, canRefit = false, endingSeen = false;
  const char* title = nullptr; bool titleDim = false; const char* sub = ""; const char* banner = ""; const uint16_t* art = nullptr; uint32_t artKey = 0;
 };
 struct DeckView {
  struct Card { bool valid = false, chosen = false; int faction = 0, id = 0, cost = 0; const char* attack = ""; };
  int slot = 0, page = 0, pages = 1, count = 0, credits = 0; const char* filter = "ALL"; const char* banner = ""; char set[24] = ""; Card card[4]; const uint16_t* art = nullptr; uint32_t artKey = 0;
 };
 struct EquipView {
  struct Part { const char* name = ""; int level = 0, price = 0; bool off = false, active = false; };
  int slot = 0, credits = 0; const char* weapon = ""; Part up[3], tech[3]; const char* activeName = ""; const char* banner = "";
 };
 struct StoryView {
  const char* name = ""; const char* text = ""; size_t visible = 0; bool autoOn = false, log = false; uint32_t artSerial = 0; int mouth = 0, lampX = 0, lampY = 0, lampR = 0; bool lamp = false; const uint16_t* art = nullptr;
 };
 // loading: 航行のあとの戦闘の読み込み中（ボタンを出さず、進み具合 percent と添え書き note を出す。絵は読み込みの進み具合で進む）
 struct TravelView { const char* head = ""; const char* title = ""; const char* phase = ""; int progress = 0; bool loading = false; int percent = 0; const char* note = ""; };
 struct ResultView { bool won = false; const char* line1 = ""; const char* line2 = ""; };
 struct CardView { const char* head = ""; const char* big = ""; const char* name = ""; const char* line1 = ""; const char* line2 = ""; bool ending = false, warn = false; };
 // permille < 0: 進み具合を出さない（起動の接続中）
 struct LoadView { const char* phase = ""; unsigned files = 0; uint32_t bytes = 0; int permille = -1; bool http = false; };

private:
 lgfx::LovyanGFX* d = nullptr; int cx = 233, cy = 233;
 uint32_t sig_ = 0; uint8_t screen_ = 0;
 struct Zone { int16_t x, y, w, h; int8_t id; }; Zone z_[28]; int zn_ = 0;
 struct Tx { RoundUi& u; explicit Tx(RoundUi& r) : u(r) { u.d->startWrite(); } ~Tx() { u.d->endWrite(); u.stats.flushes++; } };
 struct Sig { uint32_t h = 2166136261u; Sig& i(long v) { h = (h ^ uint32_t(v)) * 16777619u; return *this; } Sig& s(const char* p) { if (p) for (; *p; p++) h = (h ^ uint8_t(*p)) * 16777619u; h = (h ^ 0xffu) * 16777619u; return *this; } uint32_t done(uint8_t screen) { return ((h ^ screen) * 16777619u) | 1u; } };
 // 同じ画面・同じ中身なら false（描かない）
 bool changed(uint8_t screen, uint32_t sig) { if (screen == screen_ && sig == sig_) return false; screen_ = screen; sig_ = sig; zn_ = 0; stats.draws++; return true; }
 static int half(int y) { int a = y < 0 ? -y : y; return a >= kR ? 0 : int(sqrtf(float(kR * kR - a * a))); }
 // 輪の内側を黒に戻す（y0 から下だけ）
 void clear(int y0 = -kR) { d->setClipRect(cx - kR, cy + y0, 2 * kR + 1, kR - y0 + 1); d->fillCircle(cx, cy, kR, 0); d->clearClipRect(); stats.px += uint64_t(2 * kR + 1) * uint64_t(kR - y0 + 1); }
 void rect(int x, int y, int w, int h, uint16_t c) { d->fillRect(cx + x, cy + y, w, h, c); }
 void frame(int x, int y, int w, int h, uint16_t c) { d->drawRect(cx + x, cy + y, w, h, c); }
 void en(int x, int y, const char* s, uint16_t color, int size = 2, lgfx::textdatum_t datum = lgfx::textdatum_t::middle_center) { d->setFont(&lgfx::fonts::Font0); d->setTextSize(size); d->setTextDatum(datum); d->setTextColor(color); d->drawString(s, cx + x, cy + y); }
 // 日本語（20px のゴシック。英数字も入る）。字形の無い漢字は GlyphPatch.h の字形で補う
 void patchGlyph(const GlyphPatch& g, int x, int y, uint16_t color, int size) { for (int r = 0; r < kGlyphPatchSize; r++) { uint32_t bits = g.rows[r]; for (int c = 0; bits && c < kGlyphPatchSize; c++) if (bits & (1u << (kGlyphPatchSize - 1 - c))) { if (size == 1) d->drawPixel(x + c, y + r, color); else d->fillRect(x + c * size, y + r * size, size, size, color); } } }
 static bool needsPatch(const char* s) { for (size_t o = 0; s[o];) { size_t e = chaos::story::utf8Next(s, o); if (glyphPatch(s + o, e - o)) return true; o = e; } return false; }
 int jpWidth(const char* s, int size = 1) {
  d->setFont(&lgfx::fonts::lgfxJapanGothic_20); d->setTextSize(size); int w = 0;
  if (!needsPatch(s)) w = d->textWidth(s); else for (size_t o = 0; s[o];) { size_t e = chaos::story::utf8Next(s, o), n = e - o; char g[5]{}; if (n > 4) break; memcpy(g, s + o, n); w += glyphPatch(g, n) ? kGlyphPatchSize * size : int(d->textWidth(g)); o = e; }
  d->setFont(&lgfx::fonts::Font0); d->setTextSize(1); return w; }
 void jp(int x, int y, const char* s, uint16_t color, lgfx::textdatum_t datum = lgfx::textdatum_t::middle_center, int size = 1) {
  if (needsPatch(s)) {   // 1 文字ずつ（補う字が混じる行だけ）
   int w = jpWidth(s, size), px = datum == lgfx::textdatum_t::middle_left ? x : datum == lgfx::textdatum_t::middle_right ? x - w : x - w / 2;
   d->setFont(&lgfx::fonts::lgfxJapanGothic_20); d->setTextSize(size); d->setTextDatum(lgfx::textdatum_t::middle_left); d->setTextColor(color);
   for (size_t o = 0; s[o];) { size_t e = chaos::story::utf8Next(s, o), n = e - o; char g[5]{}; if (n > 4) break; memcpy(g, s + o, n);
    if (const GlyphPatch* gp = glyphPatch(g, n)) { patchGlyph(*gp, cx + px, cy + y - kGlyphPatchSize * size / 2, color, size); px += kGlyphPatchSize * size; } else { d->drawString(g, cx + px, cy + y); px += int(d->textWidth(g)); } o = e; }
   d->setFont(&lgfx::fonts::Font0); d->setTextSize(1); return; }
  d->setFont(&lgfx::fonts::lgfxJapanGothic_20); d->setTextSize(size); d->setTextDatum(datum); d->setTextColor(color); d->drawString(s, cx + x, cy + y); d->setFont(&lgfx::fonts::Font0); d->setTextSize(1); }
 void zone(int8_t id, int x, int y, int w, int h) { if (zn_ < int(sizeof z_ / sizeof z_[0])) z_[zn_++] = Zone{int16_t(x), int16_t(y), int16_t(w), int16_t(h), id}; }
 static uint16_t toneFill(ui::Tone t) { using namespace ui; return t == Tone::Off ? kPanel : t == Tone::Primary ? rgb(52, 58, 50) : kPanelHi; }
 static uint16_t toneEdge(ui::Tone t) { using namespace ui; return t == Tone::Primary ? kSand : t == Tone::On ? kOlive : t == Tone::Warn ? kAmber : t == Tone::Off ? kOff : kLine; }
 static uint16_t toneInk(ui::Tone t) { using namespace ui; return t == Tone::Off ? kDim : t == Tone::Primary ? kSand : t == Tone::On ? kOlive : t == Tone::Warn ? kAmber : kInk; }
 void plate(int x, int y, int w, int h, uint16_t fill = ui::kPanel, uint16_t edge = ui::kLine) { rect(x, y, w, h, fill); frame(x, y, w, h, edge); d->drawFastHLine(cx + x, cy + y, w < 20 ? w : 20, ui::kSteel); }
 // 押せる板。label は日本語の字形（英数字も入る）。id < 0 なら押せない飾り
 void button(int8_t id, int x, int y, int w, int h, const char* label, ui::Tone tone = ui::Tone::Normal, bool ascii = false) {
  rect(x, y, w, h, toneFill(tone)); frame(x, y, w, h, toneEdge(tone)); if (tone == ui::Tone::Primary) frame(x + 1, y + 1, w - 2, h - 2, toneEdge(tone));
  if (ascii) en(x + w / 2, y + h / 2 + 1, label, toneInk(tone)); else jp(x + w / 2, y + h / 2, label, toneInk(tone));
  if (id >= 0) zone(id, x, y, w, h);
 }
 void arrow(int8_t id, int x, int y, int w, int h, int dir, ui::Tone tone = ui::Tone::Normal) {
  button(id, x, y, w, h, "", tone, true); int mx = cx + x + w / 2, my = cy + y + h / 2; uint16_t c = toneInk(tone);
  if (dir < 0) d->fillTriangle(mx - 8, my, mx + 6, my - 10, mx + 6, my + 10, c); else d->fillTriangle(mx + 8, my, mx - 6, my - 10, mx - 6, my + 10, c);
 }
 // 物理ボタンの目印（黄 A・青 B）。押す = 塗った丸、長押し = 二重の丸
 void badge(int x, int y, char key) { using namespace ui; bool a = key == 'A' || key == 'a', hold = key >= 'a'; uint16_t c = a ? rgb(232, 196, 60) : rgb(70, 130, 220);
  d->fillCircle(cx + x, cy + y, 11, kBg); if (hold) { d->drawCircle(cx + x, cy + y, 10, c); d->fillCircle(cx + x, cy + y, 7, c); } else d->fillCircle(cx + x, cy + y, 10, c);
  char k[2] = {a ? 'A' : 'B', 0}; en(x + 1, y + 1, k, kBg, hold ? 1 : 2); }
 void pips(int x, int y, int value, int max, uint16_t on = ui::kSand) { for (int i = 0; i < max; i++) { if (i < value) rect(x + i * 14, y, 10, 10, on); else frame(x + i * 14, y, 10, 10, ui::kLine); } }
 // 下の「A 何々 / B 何々」（日本語）。中央ぞろえ
 void hints(int y, const char* a, const char* b, const char* c = nullptr, char ckey = 'b') {
  const char* s[3] = {a, b, c}; const char k[3] = {'A', 'B', ckey}; int w = 0, n = 0; for (int i = 0; i < 3; i++) if (s[i]) { w += 26 + jpWidth(s[i]); n++; } w += (n - 1) * 14; int x = -w / 2;
  for (int i = 0; i < 3; i++) if (s[i]) { badge(x + 11, y, k[i]); jp(x + 26, y, s[i], ui::kDim, lgfx::textdatum_t::middle_left); x += 26 + jpWidth(s[i]) + 14; }
 }

 // ---- 物語の文字（丸に合わせて行ごとに幅が違う。行は中央ぞろえ）----
 static constexpr int kRows = 6, kRowY0 = 14, kPitch = 23, kMaxRows = 14;
 static int rowLimit(int r) { return 2 * (half(kRowY0 + r * kPitch + 11) - 8); }
 struct Row { uint16_t first, end; int16_t width; };
 Row rows_[kMaxRows]; int rowCount_ = 0, rowStart_ = 0; bool uniform_ = false; const char* textPtr_ = nullptr; size_t textDrawn_ = 0;
 int glyphWidth(const char* p, size_t bytes) { char g[5]{}; if (bytes > 4) return 0; if (glyphPatch(p, bytes)) return kGlyphPatchSize; memcpy(g, p, bytes); return int(d->textWidth(g)); }
 void layoutText(const char* text) {
  using namespace chaos::story; d->setFont(&lgfx::fonts::lgfxJapanGothic_20); d->setTextSize(1);
  auto measure = [&](const char* c, size_t bytes) { return glyphWidth(c, bytes); };
  for (int pass = 0; pass < 2; pass++) {
   uniform_ = pass == 1; rowCount_ = 0; size_t start = 0;
   while (text[start] && rowCount_ < kMaxRows) {
    const TextRow r = layoutRow(text, start, uniform_ ? rowLimit(kRows - 1) : rowLimit(rowCount_ < kRows ? rowCount_ : kRows - 1), measure);
    int w = 0; for (size_t o = r.first; o < r.end;) { size_t e = utf8Next(text, o); w += glyphWidth(text + o, e - o); o = e; }
    rows_[rowCount_++] = Row{uint16_t(r.first), uint16_t(r.end), int16_t(w)};
    if (r.next <= start) break; start = r.next;
   }
   if (rowCount_ <= kRows) break;   // 6 行に収まらない長い行だけ、いちばん狭い幅でそろえて送りながら見せる
  }
  d->setFont(&lgfx::fonts::Font0);
 }
 void clearText() { d->setClipRect(cx - kR, cy + kRowY0 - 12, 2 * kR + 1, kRows * kPitch + 2); d->fillCircle(cx, cy, kR, ui::rgb(16, 22, 27)); d->clearClipRect(); }
 void drawText(const char* text, size_t visible, bool all) {
  using namespace chaos::story;
  if (text != textPtr_ || all || visible < textDrawn_) { if (text != textPtr_) { layoutText(text); rowStart_ = 0; } textPtr_ = text; textDrawn_ = 0; clearText(); }
  int at = 0; for (int r = 0; r < rowCount_; r++) if (visible > rows_[r].first) at = r;
  int start = at >= kRows ? at - kRows + 1 : 0; if (start != rowStart_) { rowStart_ = start; textDrawn_ = 0; clearText(); }
  if (visible <= textDrawn_) return;
  d->setFont(&lgfx::fonts::lgfxJapanGothic_20); d->setTextSize(1); d->setTextDatum(lgfx::textdatum_t::middle_left); d->setTextColor(ui::kInk);
  for (int r = rowStart_; r < rowCount_ && r < rowStart_ + kRows; r++) {
   const Row& row = rows_[r]; if (row.first >= visible) break; int x = -row.width / 2, y = kRowY0 + (r - rowStart_) * kPitch;
   for (size_t o = row.first; o < row.end && o < visible;) { size_t e = utf8Next(text, o), bytes = e - o; if (bytes > 4 || e > visible) break; char g[5]{}; memcpy(g, text + o, bytes); const GlyphPatch* gp = glyphPatch(g, bytes); int w = gp ? kGlyphPatchSize : int(d->textWidth(g)); if (o >= textDrawn_) { if (gp) patchGlyph(*gp, cx + x, cy + y - kGlyphPatchSize / 2, ui::kInk, 1); else d->drawString(g, cx + x, cy + y); } x += w; o = e; }
  }
  d->setFont(&lgfx::fonts::Font0); textDrawn_ = visible;
 }
 uint32_t storyArt_ = 0; int storyMouth_ = -1; uint32_t storyChrome_ = 0;
 int travelProgress_ = -1; uint32_t travelLoad_ = 0;

public:
 void begin(lgfx::LovyanGFX* display, int centerX, int centerY) { d = display; cx = centerX; cy = centerY; reset(); }
 // 画面の種類が変わった・全面を消した後: 次の呼び出しで必ず描き直す
 void reset() { sig_ = 0; screen_ = 0; zn_ = 0; textPtr_ = nullptr; textDrawn_ = 0; storyArt_ = 0; storyMouth_ = -1; storyChrome_ = 0; travelProgress_ = -1; travelLoad_ = 0; }
 // 押した場所（中心からの相対）の番号。無ければ -1。後から描いた板が上
 int hit(int dx, int dy) const { for (int i = zn_ - 1; i >= 0; i--) { const Zone& z = z_[i]; if (dx >= z.x && dx < z.x + z.w && dy >= z.y && dy < z.y + z.h) return z.id; } return -1; }
 int zones() const { return zn_; }
 // 試験・見本用: この行が何行になるか（uniform = 6 行に収まらず、狭い幅でそろえて送りながら見せる行）
 int measureRows(const char* text, bool* uniform = nullptr) { layoutText(text); textPtr_ = nullptr; if (uniform) *uniform = uniform_; return rowCount_; }

 // ---- タイトル ----
 void title(const TitleView& v) {
  using namespace ui; Sig s; s.i(v.cursor).i(v.enabled[0]).i(v.enabled[1]).i(v.enabled[2]).i(v.confirming).s(v.version); if (!changed(1, s.done(1))) return;
  Tx t(*this); clear();
  // 地平線と、その上の動かない粒
  uint32_t seed = 0x2545F491u; for (int i = 0; i < 36; i++) { seed = seed * 1664525u + 1013904223u; int y = -190 + int((seed >> 8) % 150), hw = half(y) - 6; if (hw <= 0) continue; int x = int((seed >> 16) % uint32_t(2 * hw)) - hw; d->drawPixel(cx + x, cy + y, (i % 3) ? kLine : kSteel); }
  rect(-half(-34), -34, 2 * half(-34), 1, kLine); rect(-110, -34, 220, 1, kSteel);
  en(0, -132, "ASHEN HORIZON", kSand, 3); jp(0, -86, "灰燼の地平線", kInk, lgfx::textdatum_t::middle_center, 2); en(0, -50, "CHAOS HEAD", kDim, 2);
  if (v.confirming) {
   plate(-160, -22, 320, 78); jp(0, 2, "前の進行は保管されます。", kInk); jp(0, 30, "はじめから始めますか？", kInk);
   button(kTitleYes, -134, 68, 128, 54, "はい", Tone::Primary); button(kTitleNo, 6, 68, 128, 54, "いいえ"); badge(-22, 74, 'A'); badge(118, 74, 'B');
   return;
  }
  static const char* const names[3] = {"はじめから", "続きから", "設定"};
  for (int i = 0; i < 3; i++) { Tone tone = !v.enabled[i] ? Tone::Off : v.cursor == i ? Tone::Primary : Tone::Normal; button(v.enabled[i] ? int8_t(kTitleItem0 + i) : int8_t(-1), -128, -22 + i * 54, 256, 48, names[i], tone); if (v.cursor == i) badge(104, 2 + i * 54, 'A'); }
  hints(160, nullptr, "次の項目", nullptr); en(0, 186, v.version, kLine, 2);
 }

 // ---- 設定（1 項目ずつ。上 = 前・下 = 次・中の左右 = 下げる／上げる）----
 void menu(const MenuView& v) {
  using namespace ui; Sig s; s.i(v.cursor).i(v.count).s(v.label).s(v.prev).s(v.next).i(v.level).i(v.levels).i(v.toggle).s(v.text).i(v.warn).i(v.twoWay).s(v.note); if (!changed(2, s.done(2))) return;
  Tx t(*this); clear(); char b[24];
  jp(0, -182, "設定", kSand); snprintf(b, sizeof b, "%d / %d", v.cursor + 1, v.count); en(0, -158, b, kDim, 2);
  for (int i = 0; i < v.count; i++) { int x = -(v.count - 1) * 8 + i * 16; if (i == v.cursor) rect(x - 5, -144, 10, 10, kSand); else rect(x - 2, -141, 4, 4, kLine); }
  jp(0, -106, v.prev, kDim); d->fillTriangle(cx - 8, cy - 122, cx + 8, cy - 122, cx, cy - 130, kLine); zone(kMenuPrev, -150, -134, 300, 52);
  jp(0, 80, v.next, kDim); d->fillTriangle(cx - 8, cy + 96, cx + 8, cy + 96, cx, cy + 104, kLine); zone(kMenuNext, -150, 60, 300, 50);
  plate(-186, -78, 372, 134, kPanel, kSand);
  int lw = jpWidth(v.label, 2); jp(0, -38, v.label, kInk, lgfx::textdatum_t::middle_center, lw <= 340 ? 2 : 1);
  const int vy = 24;
  if (v.levels > 0) {
   const int sw = v.levels > 5 ? 20 : 30, gap = 4, bar = v.levels * sw + (v.levels - 1) * gap, tw = jpWidth(v.text), x0 = -(bar + 12 + tw) / 2;
   for (int i = 0; i < v.levels; i++) { int x = x0 + i * (sw + gap); if (i < v.level) rect(x, vy - 8, sw, 16, kSand); else frame(x, vy - 8, sw, 16, kLine); }
   jp(x0 + bar + 12, vy, v.text, kInk, lgfx::textdatum_t::middle_left);
  } else if (v.toggle >= 0) {
   const char* w = v.toggle ? "あり" : "なし"; const int tw = jpWidth(w), x0 = -(60 + 12 + tw) / 2;
   rect(x0, vy - 13, 60, 26, v.toggle ? rgb(40, 52, 40) : kPanelHi); frame(x0, vy - 13, 60, 26, v.toggle ? kOlive : kLine); rect(v.toggle ? x0 + 34 : x0 + 5, vy - 8, 21, 16, v.toggle ? kOlive : kDim);
   jp(x0 + 72, vy, w, v.toggle ? kOlive : kDim, lgfx::textdatum_t::middle_left);
  } else jp(0, vy, v.text, v.warn ? kAmber : kSand);
  if (v.twoWay) d->fillTriangle(cx - 174, cy + vy, cx - 162, cy + vy - 10, cx - 162, cy + vy + 10, kSteel);
  d->fillTriangle(cx + 174, cy + vy, cx + 162, cy + vy - 10, cx + 162, cy + vy + 10, kSteel);
  zone(kMenuDown, -186, -78, 186, 134); zone(kMenuUp, 0, -78, 186, 134);
  if (v.note[0]) { rect(-150, 62, 300, 46, 0); jp(0, 84, v.note, kAmber); }
  button(kMenuPrev, -126, 118, 80, 44, "前"); button(kMenuUp, -40, 118, 80, 44, "変える", Tone::Primary); button(kMenuNext, 46, 118, 80, 44, "次");
  badge(-122, 118, 'a'); badge(36, 118, 'A'); badge(122, 118, 'B');
  button(kMenuClose, -42, 168, 84, 32, "閉じる"); badge(46, 172, 'b');
 }

 // ---- 格納庫（上の作戦番号とまわりのダイヤルは RingHud が描く。ここは y = -122 から下）----
 void hangar(const HangarView& v) {
  using namespace ui; Sig s; s.i(v.stage).i(v.unlocked).i(v.credits).i(v.reward).i(v.fortress).i(v.baseLevel).i(v.refitPrice).i(v.continueStage).i(v.boss).i(v.canRefit).i(v.endingSeen).s(v.title).i(v.titleDim).s(v.sub).s(v.banner).i(long(v.artKey)); if (!changed(3, s.done(3))) return;
  Tx t(*this); clear(-122); char b[48];
  if (v.banner && v.banner[0]) en(0, -106, v.banner, kAmber, 2); else if (v.title) jp(0, -106, v.title, v.titleDim ? kDim : kSand);
  snprintf(b, sizeof b, "CR %d", v.credits); en(-8, -84, b, kSand, 2, lgfx::textdatum_t::middle_right); en(8, -84, v.sub, kDim, 2, lgfx::textdatum_t::middle_left);
  arrow(kHgPrev, -190, -70, 46, 48, -1, v.stage > 1 ? Tone::Normal : Tone::Off); arrow(kHgNext, 144, -70, 46, 48, 1, v.stage < v.unlocked ? Tone::Normal : Tone::Off);
  snprintf(b, sizeof b, "出撃  CR %d", v.reward); button(kHgSortie, -140, -70, 280, 48, b, Tone::Primary); badge(122, -46, 'A'); badge(184, -66, 'B'); badge(-184, -66, 'a');
  // 要塞（canvas に描いた絵を写す）と、要塞の切り替え
  blit54(d, v.art, 44, 78, 232, 72, cx - 145, cy - 16, cx, cy, kR); frame(-146, -17, 292, 92, kLine);
  snprintf(b, sizeof b, "F%02d", v.fortress + 1); en(-138, -4, b, kDim, 2, lgfx::textdatum_t::middle_left); pips(84, -10, v.baseLevel, 4);
  arrow(kHgFortPrev, -194, -8, 42, 70, -1); arrow(kHgFortNext, 152, -8, 42, 70, 1);
  if (v.refitPrice) snprintf(b, sizeof b, "改修 %d", v.refitPrice); else snprintf(b, sizeof b, "改修 MAX");
  button(kHgRefit, -162, 82, 104, 42, b, v.canRefit ? Tone::Normal : Tone::Off); button(kHgDeck, -52, 82, 104, 42, "デッキ"); button(kHgEquip, 58, 82, 104, 42, "装備");
  button(kHgSettings, -113, 130, 72, 38, "設定"); button(kHgDrill, -36, 130, 72, 38, "演習");
  // B 長押し = 物語の続き（続きが無いときは設定）。どちらへ効くかを青い二重丸の印で示す（2026-12-09 利用者「案内が無い」）
  if (v.continueStage) { snprintf(b, sizeof b, "続き%d", v.continueStage); button(kHgContinue, 41, 130, 72, 38, b, Tone::On); badge(126, 149, 'b'); } else { button(-1, 41, 130, 72, 38, "続き", Tone::Off); badge(-126, 149, 'b'); }
  if (v.endingSeen) button(kHgEnding, -38, 172, 76, 28, "回想");
 }

 // ---- デッキ ----
 void deck(const DeckView& v) {
  using namespace ui; Sig s; s.i(v.slot).i(v.page).i(v.pages).i(v.count).i(v.credits).s(v.filter).s(v.banner).s(v.set).i(long(v.artKey)); for (const auto& c : v.card) s.i(c.valid).i(c.chosen).i(c.faction).i(c.id).i(c.cost).s(c.attack); if (!changed(4, s.done(4))) return;
  Tx t(*this); clear(); char b[48];
  snprintf(b, sizeof b, "DECK  CR %d", v.credits); en(0, -180, b, kSand, 2);
  arrow(kDkSlotPrev, -135, -156, 44, 40, -1); snprintf(b, sizeof b, "SLOT %02d", v.slot + 1); en(-39, -135, b, kInk, 2); arrow(kDkSlotNext, 9, -156, 44, 40, 1); button(kDkFilter, 59, -156, 76, 40, v.filter, Tone::Normal, true);
  // 機体の絵（canvas の 4 枚ぶんを 1.25 倍で写す）。名前と費用は大きい字で上下に書く
  blit54(d, v.art, 8, 76, 312, 64, cx - 195, cy - 72, cx, cy, kR);
  for (int i = 0; i < 4; i++) { const auto& c = v.card[i]; int x = -195 + (i * 78) * 5 / 4, w = 88; if (!c.valid) continue;
   snprintf(b, sizeof b, "E%d", c.cost); en(x + w / 2, -92, b, c.chosen ? kSand : kDim, 2); en(x + w / 2, 22, c.attack, c.chosen ? kSand : kInk, strlen(c.attack) > 7 ? 1 : 2);
   frame(x, -73, w, 82, c.chosen ? kSand : kLine); if (c.chosen) frame(x + 1, -72, w - 2, 80, kSand); zone(int8_t(kDkCard0 + i), x, -104, w, 138); }
  if (v.banner && v.banner[0]) en(0, 46, v.banner, kAmber, 2); else en(0, 46, v.set, kDim, 2);
  arrow(kDkPagePrev, -170, 62, 50, 42, -1); snprintf(b, sizeof b, "PAGE %d/%d", v.page + 1, v.pages); en(0, 84, b, kInk, 2); arrow(kDkPageNext, 120, 62, 50, 42, 1); badge(166, 66, 'A');
  button(kDkBack, -130, 112, 124, 42, "戻る"); button(kDkEquip, 6, 112, 124, 42, "装備"); badge(-124, 116, 'B');
 }

 // ---- 装備 ----
 void equip(const EquipView& v) {
  using namespace ui; Sig s; s.i(v.slot).i(v.credits).s(v.weapon).s(v.activeName).s(v.banner); for (const auto& p : v.up) s.i(p.level).i(p.price).i(p.off); for (const auto& p : v.tech) s.i(p.level).i(p.price).i(p.off).i(p.active); if (!changed(5, s.done(5))) return;
  Tx t(*this); clear(); char b[48];
  if (v.banner && v.banner[0]) { rect(-half(-178) + 4, -188, 2 * half(-178) - 8, 20, 0); en(0, -178, v.banner, kAmber, strlen(v.banner) > 14 ? 1 : 2); } else { snprintf(b, sizeof b, "EQUIP CR %d", v.credits); en(0, -180, b, kSand, 2); }
  arrow(kEqSlotPrev, -96, -158, 44, 40, -1); snprintf(b, sizeof b, "SLOT %02d", v.slot + 1); en(0, -137, b, kInk, 2); arrow(kEqSlotNext, 52, -158, 44, 40, 1);
  snprintf(b, sizeof b, "WEAPON: %s", v.weapon); button(kEqWeapon, -168, -110, 336, 44, b, Tone::Primary, true); badge(162, -106, 'A');
  for (int row = 0; row < 2; row++) for (int i = 0; i < 3; i++) { const auto& p = row ? v.tech[i] : v.up[i]; int x = -180 + i * 122, y = row ? 14 : -58, w = 116, h = 64;
   rect(x, y, w, h, p.off ? kPanel : kPanelHi); frame(x, y, w, h, p.active ? kSand : p.off ? kOff : kLine); if (p.active) frame(x + 1, y + 1, w - 2, h - 2, kSand);
   en(x + w / 2, y + 14, p.name, p.active ? kSand : p.off ? kDim : kInk, 2); pips(x + w / 2 - 19, y + 27, p.level, 3, row ? kSteel : kSand);
   if (p.price) snprintf(b, sizeof b, "CR %d", p.price); else snprintf(b, sizeof b, "MAX"); en(x + w / 2, y + 51, b, p.off ? kDim : kSand, 2); zone(int8_t((row ? kEqTech0 : kEqUp0) + i), x, y, w, h); }
  snprintf(b, sizeof b, "ACTIVE: %s", v.activeName); button(kEqActive, -140, 86, 280, 42, b, Tone::Normal, true);
  button(kEqBack, -104, 136, 100, 38, "戻る"); button(kEqDeck, 4, 136, 100, 38, "デッキ"); badge(-100, 138, 'B');
 }

 // 物語の下の段の板: 左に物理ボタンの目印（badge）、右に英字の名前か上下の三角（dir -1 = ▲・1 = ▼）
 static constexpr int kStoryKeyY = 146, kStoryKeyH = 30;
 void keyButton(int8_t id, int x, int w, char key, const char* label, int dir = 0, ui::Tone tone = ui::Tone::Normal) {
  button(id, x, kStoryKeyY, w, kStoryKeyH, "", tone, true); badge(x + 13, kStoryKeyY + kStoryKeyH / 2, key); const int mx = x + 25 + (w - 27) / 2, my = kStoryKeyY + kStoryKeyH / 2;
  if (label) en(mx, my + 1, label, toneInk(tone)); else d->fillTriangle(cx + mx - 9, cy + my - dir * 6, cx + mx + 9, cy + my - dir * 6, cx + mx, cy + my + dir * 7, toneInk(tone));
 }
 // ---- 物語: 上に場面の絵（canvas の行 0〜127 を 1.25 倍）、下に大きい字の会話。どこを叩いても次へ ----
 void story(const StoryView& v) {
  using namespace ui; const bool first = changed(6, 6 | 1u);   // 中身は部品ごとに比べる
  if (first) { storyArt_ = 0; storyChrome_ = 0; storyMouth_ = -1; }
  const bool art = first || v.artSerial != storyArt_;
  if (art) { Tx t(*this); if (first) clear();
   blit54(d, v.art, 0, 0, 320, 128, cx - 200, cy - 162, cx, cy, kR); stats.px += 400 * 160; storyArt_ = v.artSerial; storyMouth_ = v.mouth; storyChrome_ = 0;
   rect(-half(-2), -2, 2 * half(-2), 1, kLine); }
  else if (v.lamp && v.mouth != storyMouth_) { Tx t(*this); int r = v.lampR + 2, x = v.lampX - r, y = v.lampY - r, w = 2 * r + 1;
   d->setClipRect(cx - 200 + x * 5 / 4, cy - 162 + y * 5 / 4, w * 5 / 4 + 2, w * 5 / 4 + 2); blit54(d, v.art, 0, 0, 320, 128, cx - 200, cy - 162, cx, cy, kR, y * 5 / 4 - 1, (y + w) * 5 / 4 + 2); d->clearClipRect(); storyMouth_ = v.mouth; }
  Sig s; s.s(v.name).i(v.autoOn).i(v.log); uint32_t chrome = s.done(6);
  if (chrome != storyChrome_) { Tx t(*this); storyChrome_ = chrome; zn_ = 0;
   // 名前は絵の上の端に重ねる（暗い板の上）
   int w = jpWidth(v.name) + 20; if (w < 60) w = 60; if (w > 140) w = 140; rect(-70, -192, 140, 28, 0); rect(-w / 2, -191, w, 26, kBg); jp(0, -178, v.name, kSand);
   d->setClipRect(cx - kR, cy + 143, 2 * kR + 1, kR - 143 + 1); d->fillCircle(cx, cy, kR, 0); d->clearClipRect();
   zone(kStNext, -kR, -kR, 2 * kR, 2 * kR);
   // 下の段（会話の 6 行のすぐ下・y 146〜176。右下の角は中心から 202 で輪の内側）。ボタンの左に、同じ働きの物理ボタンの目印を入れる:
   //   会話 = A 長押し: AUTO・B: SKIP（その下に「A 次へ」）。ログ = A 長押し: 前の行（▲）・A: 次の行（▼）・B: BACK
   if (v.log) { keyButton(kStLogPrev, -92, 52, 'a', nullptr, -1); keyButton(kStLogNext, -38, 52, 'A', nullptr, 1); keyButton(kStLogBack, 16, 76, 'B', "BACK", 0, Tone::Primary); }
   else { keyButton(kStAuto, -100, 76, 'a', "AUTO", 0, v.autoOn ? Tone::On : Tone::Normal); keyButton(kStSkip, -22, 76, 'B', "SKIP"); button(kStLog, 56, kStoryKeyY, 44, kStoryKeyH, "LOG", Tone::Normal, true); hints(190, "次へ", nullptr); } }
  if (art || v.text != textPtr_ || v.visible != textDrawn_) { Tx t(*this); drawText(v.text, v.visible, art); }
 }

 // ---- 航行: 絵（canvas の行 22〜182）は呼ぶ側が毎フレーム送る。ここは上下の文字とボタン ----
 void travel(const TravelView& v) {
  using namespace ui; Sig s; s.s(v.head).s(v.title).s(v.phase).i(v.loading);
  if (changed(7, s.done(7))) { Tx t(*this); clear(-kR); travelProgress_ = -1; travelLoad_ = 0;
   jp(0, -182, v.head, kSand); d->setClipRect(cx - half(-158) + 4, cy - 170, 2 * half(-158) - 8, 26); jp(0, -157, v.title, kInk); d->clearClipRect();
   jp(0, 84, v.phase, rgb(230, 216, 188));
   if (!v.loading) { button(kTrStop, -54, 116, 108, 44, "中止"); badge(-48, 120, 'B'); en(0, 176, "TAP / A: SKIP", kDim, 2); } }
  int p = v.progress * 280 / 1000; if (p != travelProgress_) { Tx t(*this); rect(-140, 102, 280, 6, rgb(83, 116, 134)); rect(-140, 102, p, 6, rgb(185, 233, 229)); travelProgress_ = p; }
  // 読み込み中: ボタンの場所に「LOADING nn%」と添え書き（変わったときだけ、その帯だけ描く）
  if (v.loading) { Sig l; l.i(v.percent).s(v.note); uint32_t key = l.done(7); if (key != travelLoad_) { Tx t(*this); travelLoad_ = key; rect(-120, 116, 240, 44, 0);
   char b[20]; snprintf(b, sizeof b, "LOADING %d%%", v.percent); en(0, 126, b, rgb(112, 134, 149), 2); if (v.note && *v.note) en(0, 148, v.note, kLine, 2); } }
 }

 // ---- 戦闘の結果（戦場の帯の上に重ねる）----
 void result(const ResultView& v) {
  using namespace ui; Sig s; s.i(v.won).s(v.line1).s(v.line2); if (!changed(8, s.done(8))) return;
  Tx t(*this); plate(-176, -84, 352, 168, kPanel, v.won ? kSand : kRust); frame(-175, -83, 350, 166, v.won ? kSand : kRust);
  en(0, -54, v.won ? "COMPLETE" : "FORTRESS LOST", v.won ? kSand : kRust, 3); en(0, -20, v.line1, kInk, 2); en(0, 6, v.line2, kDim, strlen(v.line2) > 27 ? 1 : 2);
  button(kRsContinue, -110, 28, 220, 44, "CONTINUE", Tone::Primary, true); badge(104, 32, 'A'); zone(kRsContinue, -kR, -kR, 2 * kR, 2 * kR);
 }

 // ---- 章の扉・章の終わり ----
 void card(const CardView& v) {
  using namespace ui; Sig s; s.s(v.head).s(v.big).s(v.name).s(v.line1).s(v.line2).i(v.ending).i(v.warn); if (!changed(9, s.done(9))) return;
  Tx t(*this); clear();
  rect(-150, -128, 300, 1, kLine); rect(-150, 112, 300, 1, kLine); rect(-150, -129, 36, 3, v.ending ? kSand : kSteel);
  en(0, -106, v.head, kDim, 2); jp(0, -62, v.big, kSand, lgfx::textdatum_t::middle_center, 2); jp(0, -14, v.name, kInk);
  jp(0, 32, v.line1, v.warn ? kAmber : kDim); jp(0, 60, v.line2, kDim); jp(0, 140, "タップで続ける", kLine);
  zone(0, -kR, -kR, 2 * kR, 2 * kR);
 }

 // ---- 読み込み ----
 void loading(const LoadView& v) {
  using namespace ui; int w = v.permille > 0 ? v.permille * 276 / 1000 : 0; if (w > 276) w = 276; Sig s; s.s(v.phase).i(v.files).i(w).i(long(v.bytes >> 17)).i(v.http).i(v.permille >= 0);
  const bool first = screen_ != 10; if (!changed(10, s.done(10))) return;
  Tx t(*this); if (first) { d->fillScreen(0); plate(-170, -70, 340, 140); en(0, -44, "LOADING", kSand, 3); }
  rect(-160, -24, 320, 86, kPanel); char b[48];
  en(0, -12, v.phase, kDim, 2); if (v.permille >= 0) { frame(-140, 4, 280, 16, kLine); rect(-138, 6, w, 12, kAmber); }
  if (v.http) { snprintf(b, sizeof b, "%u FILES  %u.%u MB", v.files, unsigned(v.bytes >> 20), unsigned(((v.bytes & 0xfffff) * 10) >> 20)); en(0, 40, b, kDim, 2); }
 }
};
}
