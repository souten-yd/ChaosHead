// CoreS3 の設定の画面（ChaosHead/SettingsScreen.h）を PC で動かす試験と、画面の書き出し。
// 目的: (1) 設定の保存と読み込み（NVS の名前空間 chaoscfg だけに書く・同じ中身なら書かない・壊れた保存は初期値）。
//       (2) 同じ中身なら描き直さない（draw が false を返す＝機器は画面へ何も送らない）。FPS を落とさない約束の根拠。
//       (3) 触った場所の意味（下の帯の ▲前・変える・▼次、画面の上・中・下）が SplashBox の型と同じ。
//       (4) 実機に書かずに見た目を確かめる: 実機と同じ M5GFX で描いた 320x240 を PPM で書き出す（引数に出力先のフォルダ）。
// 組み方・撮り方: python3 tools/shoot_settings_cores3.py（.pio/libdeps の M5GFX を PC 向けに組む。先に pio run が要る）。
// 根拠: 2026-12-07 の依頼（設定を SplashBox の型で作り直す・機器へは書き込まない・見た目の撮影を evidence/settings に置く）。
#include <cassert>
#include <cstdio>
#include <iostream>
#include <string>
#include "../ChaosHead/SettingsScreen.h"
using namespace chaos::settings;
using device::SettingsScreen;
using device::SettingsStore;
static void dump(M5Canvas& c, const std::string& dir, const char* name) {
  if (dir.empty()) return;
  const std::string path = dir + "/" + name + ".ppm";
  FILE* f = fopen(path.c_str(), "wb"); assert(f);
  fprintf(f, "P6\n320 240\n255\n");
  for (int y = 0; y < 240; y++) for (int x = 0; x < 320; x++) { uint16_t p = c.readPixel(x, y); uint8_t rgb[3] = {uint8_t((p >> 11) * 255 / 31), uint8_t(((p >> 5) & 63) * 255 / 63), uint8_t((p & 31) * 255 / 31)}; fwrite(rgb, 1, 3, f); }
  fclose(f);
}
static void seek(Menu& m, Item it) { for (int i = 0; i < 40 && m.current() != it; i++) m.move(1); assert(m.current() == it); }
int main(int argc, char** argv) {
  const std::string out = argc > 1 ? argv[1] : "";
  // (1) 保存と読み込み
  Data d; d.bgm = 1;
  assert(!SettingsStore::load(d) && d.bgm == Data{}.bgm);            // 保存が無い → 初期値・false（旧い置き場の読み替えへ）
  assert(Preferences::store().empty());                                // 読むだけでは名前空間を作らない
  Data a; a.bgm = 2; a.sfx = 9; a.brightness = 4; a.story = 0; a.tilt = 0; a.tiltSens = 0; a.showLoad = 1; a.tiltOffsetMilli = 321;
  assert(SettingsStore::save(a) && Preferences::writes() == 1);
  assert(Preferences::store().size() == 1 && Preferences::store().count("chaoscfg") && Preferences::store()["chaoscfg"]["cfg"].size() == kBytes && Preferences::store()["chaoscfg"]["cfg"][0] == kVersion);
  Data b; assert(SettingsStore::load(b) && b.bgm == 2 && b.sfx == 9 && b.brightness == 4 && b.story == 0 && b.tilt == 0 && b.tiltSens == 0 && b.showLoad == 1 && b.tiltOffsetMilli == 321);
  assert(SettingsStore::save(b) && Preferences::writes() == 1);        // 同じ中身は書かない
  b.bgm = 3; assert(SettingsStore::save(b) && Preferences::writes() == 2);
  Preferences::store()["chaoscfg"]["cfg"].assign(80, 1);               // 読めない大きさ → 初期値
  assert(!SettingsStore::load(d) && d.bgm == Data{}.bgm);
  Preferences::store()["chaoscfg"]["cfg"] = {kVersion, 7};             // 短い保存 → ある分だけ
  assert(SettingsStore::load(d) && d.bgm == 7 && d.sfx == Data{}.sfx);
  Preferences::store().clear();

  // (3) 触った場所
  using Zone = SettingsScreen::Zone;
  assert(SettingsScreen::hit(20, 220) == Zone::Prev && SettingsScreen::hit(160, 220) == Zone::Up && SettingsScreen::hit(300, 220) == Zone::Next);
  assert(SettingsScreen::hit(160, 40) == Zone::Prev && SettingsScreen::hit(160, 170) == Zone::Next);
  assert(SettingsScreen::hit(60, 110) == Zone::Down && SettingsScreen::hit(260, 110) == Zone::Up && SettingsScreen::hit(-1, 10) == Zone::None && SettingsScreen::hit(10, 240) == Zone::None);
  assert(SettingsScreen::closeCombo(20, 220, 300, 225) && SettingsScreen::closeCombo(300, 225, 20, 220) && !SettingsScreen::closeCombo(20, 220, 160, 220) && !SettingsScreen::closeCombo(20, 100, 300, 220));

  // (2) 同じ中身なら描き直さない
  M5Canvas c; c.setColorDepth(16); assert(c.createSprite(320, 240));
  ui::Kit kit{c};
  SettingsScreen s; s.menu.open(kCapDevice | kCapLauncher); s.open();
  assert(s.draw(c, kit, false)); dump(c, out, "cores3-01-bgm");
  assert(!s.draw(c, kit, false) && !s.draw(c, kit, false));
  assert(c.readPixel(1, 1) == ui::kSand && c.readPixel(160, 2) == ui::kPanel);   // 見出しの帯（色は Ui.h）
  s.menu.move(1); assert(s.draw(c, kit, false) && !s.draw(c, kit, false));
  s.menu.change(1); assert(s.draw(c, kit, false) && !s.draw(c, kit, false));
  assert(s.draw(c, kit, true) && !s.draw(c, kit, true)); dump(c, out, "cores3-02-sfx-muted");  // 無音の印が変わったら描く
  s.note("今の持ち方を基準にしました"); assert(s.draw(c, kit, false)); s.clearNote(); assert(s.draw(c, kit, false) && !s.draw(c, kit, false));
  s.invalidate(); assert(s.draw(c, kit, false));
  // 見た目の書き出し（項目の種類ごと）
  const struct { Item it; const char* name; } shots[] = {{Item::Brightness, "cores3-03-brightness"}, {Item::Story, "cores3-04-story"}, {Item::TextSpeed, "cores3-05-text-speed"}, {Item::AutoAdvance, "cores3-06-auto"},
    {Item::Tilt, "cores3-07-tilt"}, {Item::TiltSens, "cores3-08-tilt-sens"}, {Item::ShowLoad, "cores3-10-show-load"}, {Item::Diagnostics, "cores3-11-diagnostics"}, {Item::Launcher, "cores3-14-launcher"}, {Item::Close, "cores3-15-close"}};
  for (const auto& shot : shots) { seek(s.menu, shot.it); assert(s.draw(c, kit, false)); dump(c, out, shot.name); }
  seek(s.menu, Item::TiltCal); s.menu.setTiltOffset(-0.031f); s.note("今の持ち方を基準にしました"); assert(s.draw(c, kit, false)); dump(c, out, "cores3-09-tilt-cal"); s.clearNote();
  seek(s.menu, Item::Reset); assert(s.draw(c, kit, false)); dump(c, out, "cores3-12-reset");
  assert(s.menu.change(1) == Action::ResetArmed && s.draw(c, kit, false)); dump(c, out, "cores3-13-reset-armed");
  assert(s.menu.change(1) == Action::ResetDone && s.draw(c, kit, false) && !s.draw(c, kit, false));
  // 物語なし・傾きなし・ランチャーなし: 関係の無い項目が並ばない
  SettingsScreen t; t.menu.data.story = 0; t.menu.data.tilt = 0; t.menu.open(kCapDevice); t.open(); seek(t.menu, Item::Tilt);
  assert(t.menu.count == 9 && t.draw(c, kit, false)); dump(c, out, "cores3-16-short-list");
  std::cout << "settings screen (host): ok\n";
  return 0;
}
