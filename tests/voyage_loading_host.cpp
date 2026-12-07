// CoreS3 の「読み込みの間も航行の画面を見せる」を PC で動かす試験と、画面の書き出し。
// 実機と同じ描画のコード（ChaosHead/StoryFlow.h の Voyage・Renderer.h・Ui.h）を、実機と同じ M5GFX と SD の中身（.runtime/sd）で動かす。
// 目的:
//  (1) 流れ: 時間で進むのは着地の始まりまで → 読み込みの進み具合で要塞が進む → 読み込みの終わりで到着（航行の保存はそのとき）。
//  (2) メモリ: 読み込みの間に残すのは自軍の要塞の絵だけ。読み込みの後の絵の置き場の使う量・個数は、全部捨ててから読む従来と同じ
//      （＝航行の画面のために余分に持たない）。残した絵は読み直さない（SD の読み込みはその分だけ減る）。読む順番は変えない。
//  (3) 見た目: 320x240 を PPM で書き出す（引数 2 に出力先。道具は tools/shoot_voyage_loading.py → evidence/voyage-loading/）。
// PC に無い物: 物語の絵・敵の勢力の絵・乗り物の絵（SD の story/ 以下）と音の再生。物語と勢力の絵の段は見積りのバイトを同じ通知で流す。
//             乗り物の絵は地上の場面では使わない（読み込みの間は解放済み）。
// 根拠: 2026-12-07 の依頼（ロードの間も移動画面・割合で要塞が移動・PSRAM を余分に持たない・機器へは書き込まない）。
// 重複の確認: 配分・間引き・着地の時刻の計算は tests/load_progress_test.cpp。ここは描画と置き場（実物の SD の絵）だけ。
#include <cassert>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>
#include "../runtime/Progression.h"
#include "../runtime/LoadProgress.h"
#include "../ChaosHead/StoryFlow.h"
using namespace chaos;
static void dump(M5Canvas& c, const std::string& dir, const std::string& name) {
  if (dir.empty()) return;
  const std::string path = dir + "/" + name + ".ppm";
  FILE* f = fopen(path.c_str(), "wb"); assert(f);
  fprintf(f, "P6\n320 240\n255\n");
  for (int y = 0; y < 240; y++) for (int x = 0; x < 320; x++) { uint16_t p = c.readPixel(x, y); uint8_t rgb[3] = {uint8_t((p >> 11) * 255 / 31), uint8_t(((p >> 5) & 63) * 255 / 63), uint8_t((p & 31) * 255 / 31)}; fwrite(rgb, 1, 3, f); }
  fclose(f);
}
// 地上の帯（要塞と路面）の中で、路面より上にある要塞の絵の左端。要塞が進んだことを絵から確かめる
static int fortressLeft(M5Canvas& c) { const uint16_t sky = ui::rgb(8, 15, 29); for (int x = 0; x < 320; x++) { int n = 0; for (int y = 96; y < 146; y++) if (c.readPixel(x, y) != sky) n++; if (n > 12) return x; } return -1; }
struct Run {
  device::Storage& storage; device::Renderer& renderer; M5Canvas& canvas; device::Voyage& voyage; SaveData& save; load::Meter meter; std::string out, tag; int nextShot = 0, shots = 0; std::vector<int> lefts;
  static Run*& self() { static Run* r = nullptr; return r; }
  void frame(const char* label) { voyage.land(meter.permille()); voyage.draw(canvas, renderer, save); lefts.push_back(fortressLeft(canvas)); char name[64]; snprintf(name, sizeof name, "%s-%02d-%s-%03u", tag.c_str(), ++shots + 1, label, unsigned(voyage.loadPermille() / 10)); dump(canvas, out, name); }
  // 実機の loadedBytes と同じ場所（1 個読み終わった後）。PC は読み込みが一瞬なので、時間の間引きの代わりに 20% ごとに 1 枚書き出す
  static void bytes(size_t n) { Run& r = *self(); r.meter.add(uint32_t(n)); assert(r.storage.images.get(AssetKind::Fortress, uint16_t(r.save.fortress * 20))); if (r.meter.permille() >= r.nextShot) { r.frame("loading"); r.nextShot = r.meter.permille() / 200 * 200 + 200; } }
};
static void journey(device::Storage& storage, device::Renderer& renderer, M5Canvas& c, const std::string& out, const char* tag, uint16_t from, uint16_t target) {
  Preferences::store().clear();
  SaveData save = defaultSave(); save.unlocked = target; sealSave(save);
  device::Voyage voyage; voyage.begin(from, save.fortress); assert(voyage.current() == from);
  // beginTravel と同じ: 出発と到着の要塞の絵を読む
  assert(voyage.start(target, target, save.fortress) && voyage.active());
  storage.images.clear(); renderer.flushRle();
  const uint8_t fromBase = voyage.baseAt(nav::planetOf(from)), toBase = voyage.baseAt(nav::planetOf(target));
  storage.prepareFortress(fromBase, save.fortressLevels[fromBase], 0); if (toBase != fromBase) storage.prepareFortress(toBase, save.fortressLevels[toBase], 0);
  // 時間で進む（33ms のコマ）。着地の始まりで止まり、到着はしない
  int frames = 0; while (!voyage.landingReady()) { voyage.update(33); assert(++frames < 2000); }
  for (int i = 0; i < 30; i++) voyage.update(33);
  assert(voyage.active() && voyage.landingReady() && voyage.current() == from);
  const nav::Phase held = voyage.journey().phase(); assert(held == nav::Phase::Ground);
  voyage.draw(c, renderer, save); const int heldLeft = fortressLeft(c); dump(c, out, std::string(tag) + "-01-before-loading");
  // arrive と同じ: 着いた惑星の現地基地に乗り換える
  if (toBase != save.fortress) assert(setFortress(save, toBase));
  // 比べる元: 全部捨ててから読む従来の読み込み
  SaveData session = save; storage.images.clear(); const StageConfig stage = storage.stage(target);
  const uint32_t reads0 = storage.images.readCount; storage.prepare(session, stage); const size_t usedBefore = storage.images.used(), countBefore = storage.images.count(); const uint32_t readsBefore = storage.images.readCount - reads0;
  // 航行の画面へ戻す（上と同じ絵を読み直す）
  storage.images.clear(); storage.prepareFortress(fromBase, save.fortressLevels[fromBase], 0); if (toBase != fromBase) storage.prepareFortress(toBase, save.fortressLevels[toBase], 0);
  // startBattle(landing) と同じ: 自軍の要塞の絵だけ残す → 読み込みの段を順に
  storage.images.retain(AssetKind::Fortress, uint16_t(save.fortress * 20), uint16_t(save.fortress * 20 + 9)); renderer.flushRle();
  const size_t kept = storage.images.count(); assert(kept == load::fortressParts(save.fortressLevels[save.fortress]) && kept > 0);
  for (uint16_t id = 0; id < 200; id++) if (id / 20 != save.fortress || id % 20 >= 10) assert(!storage.images.get(AssetKind::Fortress, id)); // 出発の要塞・敵側の絵は残さない
  assert(storage.images.get(AssetKind::Fortress, uint16_t(save.fortress * 20)));
  voyage.beginLoading(); assert(voyage.loading() && !voyage.landingReady());
  Run run{storage, renderer, c, voyage, save}; run.out = out; run.tag = tag; Run::self() = &run;
  const load::Plan plan = load::plan(session, stage, true, false, true, storage.manifestReady); run.meter.begin(plan);
  run.frame("loading"); assert(run.lefts[0] == heldLeft); run.nextShot = 200;                // 読み込みの頭の絵は、止まった所から続く（飛ばない）
  (void)storage.stage(target); const uint32_t reads1 = storage.images.readCount;
  device::loadWatch.fn = Run::bytes;
  using load::Step;
  run.meter.enter(Step::Story); for (uint32_t left = plan.bytes[size_t(Step::Story)]; left;) { uint32_t n = left < story::kPortraitBytes ? left : uint32_t(story::kPortraitBytes); Run::bytes(n); left -= n; }
  run.meter.enter(Step::Images); storage.prepare(session, stage);
  run.meter.enter(Step::ArcIndex);
  run.meter.enter(Step::FactionArt); for (uint32_t i = 0; i < load::factionArtCount(stage); i++) Run::bytes(kFactionPoseBytes);
  run.meter.enter(Step::Audio); { AssetCache sounds(storage, 2 * 1024 * 1024); sounds.records(storage.records(), storage.count()); for (size_t i = 0; i < sizeof(kSoundNames) / sizeof(kSoundNames[0]); i++) assert(sounds.load(AssetKind::Sfx, uint16_t(i))); }
  device::loadWatch.fn = nullptr; assert(run.meter.permille() >= 990 && run.meter.permille() <= 999);
  run.meter.finish(); run.frame("landed"); assert(voyage.loadPermille() == 1000);
  // (2) 置き場: 従来と同じ量・同じ個数。残した要塞は読み直していない
  assert(storage.images.used() == usedBefore && storage.images.count() == countBefore && storage.images.used() <= storage.images.budget());
  assert(storage.images.readCount - reads1 == readsBefore - kept);
  // (1) 要塞は戻らずに進み、終わりで終点
  for (size_t i = 1; i < run.lefts.size(); i++) assert(run.lefts[i] >= run.lefts[i - 1]);
  assert(run.lefts.back() > run.lefts.front() + 20 && run.shots >= 5);
  // 到着: 読み込みの終わりで航行を閉じ、到着の作戦を保存する
  assert(voyage.current() == from && voyage.active());
  assert(voyage.finishLoading() && !voyage.active() && !voyage.loading() && voyage.arrivedAt() == target && voyage.current() == target);
  { nav::Save stored{}; auto& raw = Preferences::store()["chaosnav"]["data"]; assert(raw.size() == sizeof stored); memcpy(&stored, raw.data(), sizeof stored); assert(nav::valid(stored) && stored.currentStage == target); }
  storage.images.lock(true); assert(!storage.images.load(AssetKind::Background, 3) || storage.images.get(AssetKind::Background, 3)); storage.images.clear();
  std::printf("%s: stage %u -> %u, %d shots, fortress left edge %d -> %d px, art cache %zu KiB / %zu items (same as a clean load), %u reads (clean load %u)\n", tag, unsigned(from), unsigned(target), run.shots + 1, run.lefts.front(), run.lefts.back(), usedBefore / 1024, countBefore, unsigned(readsBefore - kept), unsigned(readsBefore));
}
int main(int argc, char** argv) {
  if (argc < 2) { std::cerr << "usage: voyage-loading-host <sd root> [out dir]\n"; return 2; }
  host::sdRoot() = argv[1]; const std::string out = argc > 2 ? argv[2] : "";
  static device::Storage storage; assert(storage.begin() && storage.manifestReady);
  M5Canvas c; c.setColorDepth(16); assert(c.createSprite(320, 240));
  static device::Renderer renderer(storage, c);
  journey(storage, renderer, c, out, "a-planet", 20, 21);   // 別の惑星へ: 着地は最後の地上移動の頭から
  journey(storage, renderer, c, out, "b-ground", 1, 2);     // 同じ惑星の中: 旅の後半が着地
  // SKIP: 着地の始まりまで飛ぶ（到着はしない）。STOP: 航行を閉じる
  { Preferences::store().clear(); SaveData save = defaultSave(); device::Voyage v; v.begin(20, save.fortress); assert(v.start(21, 21, save.fortress)); v.update(33); assert(!v.landingReady()); v.skip(); assert(v.landingReady() && v.active() && v.current() == 20);
    v.cancel(); assert(!v.active() && !v.landingReady() && v.current() == 20 && Preferences::store()["chaosnav"].count("data") == 0); }
  // 航行を経ない道の板（帯は実機では伸びた分だけ画面へ直接塗る。ここでは同じ寸法を canvas に塗って見た目を確かめる）
  for (uint16_t p : {uint16_t(0), uint16_t(450), uint16_t(1000)}) { ui::loadingPlate(c); c.fillRect(ui::kLoadBarX, ui::kLoadBarY, ui::loadBarWidth(p), ui::kLoadBarH, ui::kSand); assert(ui::loadBarWidth(p) == 200 * p / 1000); char name[40]; snprintf(name, sizeof name, "c-plate-%03u", unsigned(p / 10)); dump(c, out, name); }
  std::cout << "voyage loading (host): ok\n";
  return 0;
}
