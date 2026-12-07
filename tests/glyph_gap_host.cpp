// CoreS3 の日本語の字形の穴（「□」）を、実機と同じ M5GFX の lgfxJapanGothic_12 で確かめる試験と、見本の書き出し。
// 目的: (1) 画面・台本に出る全部の文字（引数 1 のファイル。tools/check_glyph_gap.py がソースの文字列から集める）を 12px のゴシックで描き、
//       字形が無くて「□」になる字が ChaosHead/GlyphPatch.h の 12x12 の字形で補われていること（補い漏れ = 不合格）。
//       (2) 補う字が実際に描かれ（「□」でなく、字の画素がある）、jpText の幅・位置が普通の字と同じ並びになること。
//       (3) 補う字が混じる行でも、混じらない行の描き方（drawString 1 回）を変えないこと。
//       (4) 引数 2 のフォルダへ 320x240 の見本（PPM）を書く。題「灰燼の地平線」・台本の行・設定の項目。
// 根拠: 2026-12-08 の不具合「CoreS3 の 12px で題の「灰燼の地平線」や台本の 6 字（燼・剥・廠・梟・筐・錨）が「□」になる」。
// 組み方: python3 tools/check_glyph_gap.py（.pio/libdeps/cores3 の M5GFX を PC 向けに組む。先に pio run -e cores3 が要る）。
#include <cassert>
#include <cstdio>
#include <fstream>
#include <set>
#include <sstream>
#include <string>
#include "../ChaosHead/Ui.h"
#include "../ChaosHead/StoryText.h"
using namespace device;
static std::string cell(M5Canvas& c, int x0, int y0, int n, int h = 0) { std::string r; for (int y = y0; y < y0 + (h ? h : n); y++) for (int x = x0; x < x0 + n; x++) r += c.readPixel(x, y) ? '#' : '.'; return r; }
// 12px のゴシックで 1 文字を描いた 14x14 の絵（字形が無い字は「□」の同じ絵になる）
static std::string plain(M5Canvas& c, const char* s) {
  c.fillScreen(0); c.setFont(&lgfx::fonts::lgfxJapanGothic_12); c.setTextSize(1); c.setTextDatum(top_left); c.setTextColor(0xffff); c.drawString(s, 0, 0); c.setFont(nullptr);
  return cell(c, 0, 0, 14);
}
static void dump(M5Canvas& c, const std::string& dir, const char* name) {
  if (dir.empty()) return;
  FILE* f = fopen((dir + "/" + name + ".ppm").c_str(), "wb"); assert(f);
  fprintf(f, "P6\n320 240\n255\n");
  for (int y = 0; y < 240; y++) for (int x = 0; x < 320; x++) { uint16_t p = c.readPixel(x, y); uint8_t rgb[3] = {uint8_t((p >> 11) * 255 / 31), uint8_t(((p >> 5) & 63) * 255 / 63), uint8_t((p & 31) * 255 / 31)}; fwrite(rgb, 1, 3, f); }
  fclose(f);
}
int main(int argc, char** argv) {
  assert(argc > 1);
  const std::string out = argc > 2 ? argv[2] : "";
  M5Canvas c; c.setColorDepth(16); c.createSprite(320, 240);
  const std::string tofu = plain(c, "\xe7\x87\xbc");   // 燼（字形が無い字）。M5GFX が返す「□」の絵
  assert(tofu == plain(c, "\xe5\x89\xa5"));             // 剥も同じ「□」
  assert(tofu != plain(c, "\xe7\x81\xb0"));             // 灰（字形がある）は違う
  assert(tofu != plain(c, "A") && tofu != plain(c, "\xe3\x81\x82"));

  // (1) 全部の文字を描き、「□」になる字が補われているか
  std::ifstream f(argv[1]); assert(f);
  std::stringstream ss; ss << f.rdbuf(); const std::string text = ss.str();
  std::set<std::string> seen, missing, used;
  for (size_t i = 0; i < text.size();) {
    const size_t n = jpCharBytes(text.c_str() + i); const std::string ch = text.substr(i, n); i += n;
    if (ch == "\n" || ch == " " || !seen.insert(ch).second) continue;
    if (plain(c, ch.c_str()) != tofu) continue;
    if (glyphPatch12(ch.data(), ch.size())) used.insert(ch); else missing.insert(ch);
  }
  for (const auto& ch : missing) std::printf("字形が無く補ってもいない字: %s\n", ch.c_str());
  std::printf("文字 %zu 種を調べた。「□」になる字のうち補った字 %zu・補っていない字 %zu\n", seen.size(), used.size(), missing.size());
  assert(missing.empty());
  for (const auto& g : kGlyphPatches12) {   // 補う表に古い字（もう字形がある字）が残っていないか
    char b[4] = {char(0xe0 | (g.code >> 12)), char(0x80 | ((g.code >> 6) & 0x3f)), char(0x80 | (g.code & 0x3f)), 0};
    if (plain(c, b) != tofu) std::printf("注意: %s は M5GFX に字形がある（補う表から外せる）\n", b);
  }

  // (2) 補う字が描かれる。幅は全角の升（12）で、普通の全角と同じ
  assert(kGlyphPatch12Size == 12 && jpWidth(c, "\xe7\x87\xbc") == 12 && jpWidth(c, "\xe7\x81\xb0\xe7\x87\xbc") == 24);
  assert(jpWidth(c, "\xe7\x87\xbc", 2) == 24 && jpWidth(c, "\xe7\x81\xb0\xe3\x81\xae") == 24);
  for (const auto& g : kGlyphPatches12) {
    char b[4] = {char(0xe0 | (g.code >> 12)), char(0x80 | ((g.code >> 6) & 0x3f)), char(0x80 | (g.code & 0x3f)), 0};
    c.fillScreen(0); jpText(c, 20, 20, b, 0xffff, middle_left);
    const std::string got = cell(c, 20, 20 - 6, 12); int ink = 0; for (char ch : got) ink += ch == '#';
    assert(ink >= 20 && ink <= 100);                    // 白紙でも塗りつぶしでもない
    assert(cell(c, 20, 14, 14) != tofu);               // 「□」ではない
    c.fillScreen(0); jpText(c, 20, 20, b, 0xffff, middle_left, 2);
    int ink2 = 0; for (int y = 0; y < 40; y++) for (int x = 0; x < 40; x++) ink2 += c.readPixel(20 + x, 8 + y) != 0;
    assert(ink2 >= ink * 3 && ink2 <= ink * 5);       // 2 倍は約 4 倍の面積
  }
  // 補う字が混じる行の「灰」は、混じらない行の「灰」と同じ位置・同じ絵（縦の揃えが同じ）。datum ごとに確かめる
  const textdatum_t datums[] = {middle_left, top_left, bottom_left, middle_center, middle_right};
  for (textdatum_t d : datums) {
    const int w = 24, w1 = 12, hz = int(d) & 3;
    const int px = hz == 0 ? 100 : hz == 1 ? 100 - w / 2 : 100 - w, p1 = hz == 0 ? 100 : hz == 1 ? 100 - w1 / 2 : 100 - w1;
    c.fillScreen(0); jpText(c, 100, 60, "\xe7\x81\xb0", 0xffff, d); const std::string a = cell(c, p1, 40, 12, 40);
    c.fillScreen(0); jpText(c, 100, 60, "\xe7\x81\xb0\xe7\x87\xbc", 0xffff, d);   // 灰燼。灰は幅 24 の中の左の升
    const std::string b = cell(c, px, 40, 12, 40);
    assert(a == b);
  }
  // 補う字が無い行は従来と同じ（drawString 1 回）
  c.fillScreen(0); jpText(c, 160, 100, "\xe7\x81\xb0\xe3\x81\xae\xe5\x9c\xb0", 0xffff, middle_center, 2); const std::string one = cell(c, 100, 80, 120);
  assert(one.find('#') != std::string::npos);

  // (3) 台本の描き方（StoryUI::lineText）が補う字を描く。幅の測りと描く位置が同じ
  {
    c.fillScreen(0); c.setFont(&lgfx::fonts::lgfxJapanGothic_12); c.setTextSize(1); c.setTextDatum(top_left); c.setTextColor(0xffff);
    storyLineText(c, "\xe7\x81\xb0\xe7\x87\xbc\xe3\x81\xae\xe5\x9c\xb0", 99);
    c.setFont(nullptr);
    int ink = 0; for (int y = 158; y < 172; y++) for (int x = 8; x < 8 + 48; x++) ink += c.readPixel(x, y) != 0;
    assert(ink > 60);
    assert(cell(c, 8 + 12, 158, 12) != cell(c, 8, 158, 12));   // 2 文字目（燼）は 1 文字目（灰）と違い、「□」でもない
  }

  // (4) 見本
  c.fillScreen(ui::kBg);
  jpText(c, 160, 40, "\xe7\x81\xb0\xe7\x87\xbc\xe3\x81\xae\xe5\x9c\xb0\xe5\xb9\xb3\xe7\xb7\x9a", ui::kInk, middle_center, 2);
  jpText(c, 160, 70, "\xe7\x87\xbc \xe5\x89\xa5 \xe5\xbb\xa0 \xe6\xa2\x9f \xe7\xad\x90 \xe9\x8c\xa8", ui::kSand);
  c.fillRect(0, 134, 320, 80, 0x1082);
  c.setFont(&lgfx::fonts::lgfxJapanGothic_12); c.setTextSize(1); c.setTextDatum(top_left); c.setTextColor(0xffd2); c.drawString("\xe3\x83\xac\xe3\x82\xa4", 8, 139); c.setTextColor(0xffff);
  { storyLineText(c, "\xe5\xbb\xa0\xe3\x81\xae\xe9\x8c\xa8\xe3\x81\xaf\xe5\x89\xa5\xe3\x81\x8c\xe3\x82\x8c\xe3\x80\x81\xe6\xa2\x9f\xe3\x81\xae\xe7\xad\x90\xe3\x81\xaf\xe7\x87\xbc\xe3\x81\x91\xe3\x81\x9f\xe3\x80\x82", 99); }
  c.setFont(nullptr);
  dump(c, out, "cores3-glyph-patch");
  std::puts("CoreS3 の日本語の字形の穴の試験: 合格");
}
