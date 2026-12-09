// 設定の決まり（runtime/Settings.h）の試験。ブラウザと CoreS3 が同じ判定・同じ保存の形を使うので、ここで一度だけ確かめる。
// 目的: (1) 保存して読み込むと同じ値に戻る。(2) 初期値は従来の固定値（音量 6・明るさ 3・文字送り 35ms・感度 2）と同じで、
//       入れただけでは遊びが変わらない。(3) 初期値に戻すのは 2 回押し（1 回の押し間違いで消えない）。
//       (4) 版の読み替え: 保存が無ければ旧い傾きの設定を写し、短い保存・長い保存・壊れた値でも画面と音を壊さない。
//       (5) 端末に無い機能・関係の無い項目は並ばない。同じ中身なら画面の印（signature）が同じ＝描き直さない。
// 根拠: 2026-12-07 の依頼「設定を SplashBox の型で作り直す。閉じたら保存。版の番号を持ち、既存の chaostilt・chaosaud・セーブを壊さない」。
#include <cassert>
#include <cstring>
#include <iostream>
#include "../runtime/Settings.h"
#include "../runtime/Dialogue.h"
using namespace chaos::settings;
static bool has(const Menu& m, Item it) { for (uint8_t i = 0; i < m.count; i++) if (m.items[i] == it) return true; return false; }
static void seek(Menu& m, Item it) { for (int i = 0; i < 40 && m.current() != it; i++) m.move(1); assert(m.current() == it); }
int main() {
  // (2) 初期値は従来の固定値。文字送りの段 2 は物語の保存の初期値と同じ ms
  const Data def;
  assert(def.version == kVersion && def.bgm == 6 && def.sfx == 6 && def.brightness == 3 && def.story == 1 && def.tilt == 1 && def.tiltSens == 2 && def.showLoad == 0 && def.tiltOffsetMilli == 0);
  assert(kTextSpeedMs[def.textSpeed] == chaos::story::initialSave().textSpeed && def.autoAdvance == chaos::story::initialSave().autoMode);
  for (int i = 0; i < kTextSpeeds; i++) {  // どの段も物語の保存が受け付ける範囲（10..100ms）で、段 → ms → 段 が元に戻る
    assert(kTextSpeedMs[i] >= 10 && kTextSpeedMs[i] <= 100 && textSpeedLevel(kTextSpeedMs[i]) == i);
    if (i) assert(kTextSpeedMs[i] < kTextSpeedMs[i - 1]);
  }
  assert(textSpeedLevel(100) == 0 && textSpeedLevel(10) == kTextSpeeds - 1 && textSpeedLevel(36) == 2);

  // (1) 保存 → 読み込み
  Data a; a.bgm = 0; a.sfx = 10; a.brightness = 5; a.story = 0; a.tilt = 0; a.tiltSens = 4; a.showLoad = 1; a.tiltOffsetMilli = -1234;
  uint8_t raw[kBytes]; encode(a, raw);
  assert(raw[0] == kVersion);
  Data b; assert(decode(raw, sizeof raw, b));
  assert(b.bgm == 0 && b.sfx == 10 && b.brightness == 5 && b.story == 0 && b.tilt == 0 && b.tiltSens == 4 && b.showLoad == 1 && b.tiltOffsetMilli == -1234);
  uint8_t again[kBytes]; encode(b, again); assert(!memcmp(raw, again, kBytes));
  // 文字送り・自動送りは設定の保存に入らない（物語の保存が正）
  Data c = a; c.textSpeed = 4; c.autoAdvance = 1; uint8_t raw2[kBytes]; encode(c, raw2); assert(!memcmp(raw, raw2, kBytes));
  Data back; decode(raw2, sizeof raw2, back); assert(back.textSpeed == def.textSpeed && back.autoAdvance == def.autoAdvance);

  // (4) 版の読み替え
  Data d; d.bgm = 3;
  assert(!decode(nullptr, 0, d) && d.bgm == def.bgm);                       // 保存が無い → 初期値・false（旧い置き場の読み替えへ）
  uint8_t zero[kBytes]{}; assert(!decode(zero, sizeof zero, d));             // 版 0 は保存として扱わない
  assert(!decode(raw, 1, d));
  assert(decode(raw, 4, d) && d.bgm == 0 && d.sfx == 10 && d.brightness == 5 && d.story == def.story && d.tiltSens == def.tiltSens && d.tiltOffsetMilli == 0);  // 短い保存: 足りない分は初期値
  assert(decode(raw, 9, d) && d.showLoad == 1 && d.tiltOffsetMilli == 0);    // 基準は 2 バイト揃ったときだけ
  uint8_t longer[kBytes + 6]; memcpy(longer, raw, kBytes); memset(longer + kBytes, 0xee, 6); longer[0] = kVersion + 1;
  assert(decode(longer, sizeof longer, d) && d.version == kVersion && d.sfx == 10 && d.tiltOffsetMilli == -1234);  // 新しい版の長い保存: 知っている分だけ
  uint8_t bad[kBytes] = {kVersion, 200, 11, 0, 7, 9, 5, 3, 0xff, 0x7f};
  assert(decode(bad, sizeof bad, d) && d.bgm == def.bgm && d.sfx == def.sfx && d.brightness == def.brightness && d.story == 1 && d.tilt == 1 && d.tiltSens == def.tiltSens && d.showLoad == 1 && d.tiltOffsetMilli == 0);
  // 旧い傾きの設定（chaostilt）を写す。範囲の外は初期値。
  Data t = adoptLegacyTilt(false, 4, 0.125f);
  assert(t.tilt == 0 && t.tiltSens == 4 && t.tiltOffsetMilli == 125 && t.bgm == def.bgm && t.brightness == def.brightness);
  t = adoptLegacyTilt(true, 9, 5.f); assert(t.tilt == 1 && t.tiltSens == def.tiltSens && t.tiltOffsetMilli == 0);
  assert(tiltOffsetToMilli(-0.0306f) == -31 && tiltOffsetToMilli(1.9999f) == kTiltOffsetLimit && tiltOffsetToMilli(0.f / 1.f) == 0);
  float nan = 0.f; nan = nan / nan; assert(tiltOffsetToMilli(nan) == 0);

  // (5) 並ぶ項目
  Menu web; web.open(0);
  assert(!has(web, Item::Brightness) && !has(web, Item::Tilt) && !has(web, Item::TiltSens) && !has(web, Item::TiltCal) && !has(web, Item::Diagnostics) && !has(web, Item::Launcher));
  assert(has(web, Item::Bgm) && has(web, Item::Sfx) && has(web, Item::Story) && has(web, Item::TextSpeed) && has(web, Item::AutoAdvance) && has(web, Item::ShowLoad) && has(web, Item::Reset) && has(web, Item::Close));
  Menu dev; dev.open(kCapDevice);
  assert(dev.count == 14 && !has(dev, Item::Launcher) && dev.items[0] == Item::Bgm && dev.items[dev.count - 1] == Item::Close);
  Menu m; m.open(kCapDevice | kCapLauncher);
  assert(m.count == 15 && has(m, Item::Launcher) && !m.dirty);
  // 上下の移動は一周する
  m.move(-1); assert(m.current() == Item::Close); m.move(1); assert(m.current() == Item::Bgm);
  // 段の項目は端で一周する（+1 だけで全部の値へ行ける。SplashBox の「音を下げれない」と同じ穴を作らない）
  uint32_t sig = m.signature();
  for (int i = 0; i < 4; i++) assert(m.change(1) == Action::Changed);
  assert(m.data.bgm == 10 && m.dirty && m.signature() != sig);
  m.change(1); assert(m.data.bgm == 0); m.change(-1); assert(m.data.bgm == 10);
  seek(m, Item::Brightness); m.data.brightness = 5; m.change(1); assert(m.data.brightness == 1); m.change(-1); assert(m.data.brightness == 5);
  // 物語を切ると文字送り・自動送りが並ばない。選んでいた項目に留まる
  seek(m, Item::Story); assert(m.change(1) == Action::Changed && m.data.story == 0 && m.current() == Item::Story && !has(m, Item::TextSpeed) && !has(m, Item::AutoAdvance) && m.count == 13);
  assert(m.press(Item::TextSpeed, 1) == Action::None && !m.set(Item::AutoAdvance, 1));
  m.change(-1); assert(m.data.story == 1 && m.count == 15);
  seek(m, Item::TextSpeed); m.change(1); assert(m.data.textSpeed == 3); m.change(-1); m.change(-1); m.change(-1); m.change(-1); assert(m.data.textSpeed == 4);
  seek(m, Item::Tilt); m.change(1); assert(!m.data.tilt && !has(m, Item::TiltSens) && !has(m, Item::TiltCal) && m.current() == Item::Tilt); m.change(1);
  // 値を持たない項目は端末へ頼むだけ
  seek(m, Item::TiltCal); assert(m.change(1) == Action::Calibrate); m.setTiltOffset(-0.25f); assert(m.data.tiltOffsetMilli == -250);
  seek(m, Item::Diagnostics); assert(m.change(-1) == Action::Diagnostics);
  seek(m, Item::Launcher); assert(m.change(1) == Action::Launcher);
  seek(m, Item::Close); assert(m.change(1) == Action::Close);
  // つまみ（ブラウザ）: 範囲の外は端へ、同じ値なら変更なし
  assert(m.set(Item::Sfx, 99) && m.data.sfx == 10 && !m.set(Item::Sfx, 10) && m.set(Item::Sfx, -3) && m.data.sfx == 0);
  // 物語の保存からの写しは「保存していない変更」にしない
  Menu mirror; mirror.open(0); mirror.mirrorStory(22, true); assert(mirror.data.textSpeed == 3 && mirror.data.autoAdvance == 1 && !mirror.dirty);

  // (3) 初期値に戻す: 1 回目は構えるだけ。他の項目へ動くと構えが解ける。2 回続けて押すと戻る（文字送り・自動送り・傾きの基準も）
  m.data.autoAdvance = 1; m.data.showLoad = 1;
  seek(m, Item::Reset);
  Data before = m.data;
  assert(m.change(1) == Action::ResetArmed && m.resetArm == 1 && m.data.bgm == before.bgm && m.data.sfx == before.sfx);
  m.move(1); assert(m.resetArm == 0); m.move(-1);
  assert(m.change(1) == Action::ResetArmed);
  assert(m.change(1) == Action::ResetDone && m.resetArm == 0 && m.current() == Item::Reset && m.dirty);
  uint8_t r1[kBytes], r2[kBytes]; encode(m.data, r1); encode(Data{}, r2);
  assert(!memcmp(r1, r2, kBytes) && m.data.textSpeed == def.textSpeed && m.data.autoAdvance == 0 && m.data.tiltOffsetMilli == 0);

  // 同じ中身なら印は同じ、選ぶ項目・値・構えのどれが変わっても印が変わる
  Menu s1, s2; s1.open(kCapDevice); s2.open(kCapDevice);
  assert(s1.signature() == s2.signature() && s1.signature() != 0);
  s2.move(1); assert(s1.signature() != s2.signature()); s2.move(-1); assert(s1.signature() == s2.signature());
  seek(s2, Item::Reset); seek(s1, Item::Reset); s2.change(1); assert(s1.signature() != s2.signature());

  // (6) 台詞の声の音量（実機だけ。ブラウザは kCapVoice を足すまで出さない）。項目の番号は変えない（ブラウザが番号で呼ぶ）
  assert(def.voice == 6 && kBytes == 12 && uint8_t(Item::Bgm) == 0 && uint8_t(Item::Sfx) == 1 && uint8_t(Item::Story) == 3 && uint8_t(Item::ShowLoad) == 9 && uint8_t(Item::Reset) == 11);
  assert(!has(web, Item::Voice) && !has(dev, Item::Voice) && has(m, Item::Launcher));
  Menu vm; vm.open(kCapDevice | kCapVoice);
  assert(has(vm, Item::Voice) && vm.count == dev.count + 1 && vm.items[0] == Item::Bgm && vm.items[1] == Item::Sfx && vm.items[2] == Item::Voice && vm.items[3] == Item::Brightness);
  seek(vm, Item::Voice); assert(vm.value(Item::Voice) == 6 && vm.change(1) == Action::Changed && vm.data.voice == 7 && vm.dirty);
  assert(vm.set(Item::Voice, 99) && vm.data.voice == 10 && !vm.set(Item::Voice, 10) && vm.set(Item::Voice, -3) && vm.data.voice == 0);
  assert(vm.change(-1) == Action::Changed && vm.data.voice == 10);   // 端で一周
  Data vd; vd.voice = 3; uint8_t vr[kBytes]; encode(vd, vr); assert(vr[10] == 3 && decode(vr, sizeof vr, d) && d.voice == 3);
  assert(decode(raw, 10, d) && d.voice == def.voice);                // 声の音量を足す前の 10 バイトの保存: 初期値
  vr[10] = 77; assert(decode(vr, sizeof vr, d) && d.voice == def.voice);
  Menu v1, v2; v1.open(kCapDevice | kCapVoice); v2.open(kCapDevice | kCapVoice); seek(v1, Item::Voice); seek(v2, Item::Voice);
  v2.change(1); assert(v1.signature() != v2.signature());
  v1.change(1); v1.change(1); v1.set(Item::Voice, 7); assert(v1.signature() == v2.signature());
  Menu rs; rs.open(kCapDevice | kCapVoice); seek(rs, Item::Reset); rs.data.voice = 2; rs.change(1); assert(rs.change(1) == Action::ResetDone && rs.data.voice == 6);
  // (7) 傾きの左右の入れ替え（2026-12-09 利用者）。実機だけ・傾きが入のときだけ並ぶ・感度の次。12 バイト目に保存、11 バイトの保存は初期値（入れ替えない）
  assert(uint8_t(Item::TiltInvert) == 15 && uint8_t(Item::Voice) == 14);
  assert(!has(web, Item::TiltInvert));
  Menu ti; ti.open(kCapDevice | kCapVoice); assert(has(ti, Item::TiltInvert));
  { int a = -1, b = -1; for (int k = 0; k < ti.count; k++) { if (ti.items[k] == Item::TiltSens) a = k; if (ti.items[k] == Item::TiltInvert) b = k; } assert(b == a + 1); }
  seek(ti, Item::TiltInvert); assert(ti.value(Item::TiltInvert) == 0 && ti.change(1) == Action::Changed && ti.data.tiltInvert == 1 && ti.dirty);
  { Menu t2 = ti; seek(t2, Item::Tilt); t2.change(1); assert(!has(t2, Item::TiltInvert)); }
  Data id; id.tiltInvert = 1; uint8_t ir[kBytes]; encode(id, ir); assert(ir[11] == 1 && decode(ir, sizeof ir, d) && d.tiltInvert == 1);
  assert(decode(ir, 11, d) && d.tiltInvert == 0);
  ir[11] = 9; assert(decode(ir, sizeof ir, d) && d.tiltInvert == 1);   // 0 でなければ入
  { Menu s1, s2; s1.open(kCapDevice); s2.open(kCapDevice); s2.set(Item::TiltInvert, 1); assert(s1.signature() != s2.signature()); }
  std::cout << "settings: ok\n";
  return 0;
}
