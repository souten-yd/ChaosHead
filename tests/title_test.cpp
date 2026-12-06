// タイトル画面の決まり（runtime/Title.h）の試験。ブラウザと CoreS3 が同じ判定を使うので、ここで一度だけ確かめる。
// 目的: 新しい遊び手は「はじめから」に、続きのある遊び手は「続きから」に立つ。進行のあるセーブは確認なしに上書きされない。
#include <cassert>
#include <iostream>
#include "../runtime/Title.h"
#include "../runtime/Progression.h"
using namespace chaos;
int main() {
  SaveData fresh = defaultSave();
  assert(!title::hasProgress(fresh));
  title::Menu m;
  m.open(fresh);
  assert(m.cursor == uint8_t(title::Item::NewGame) && !m.enabled(title::Item::Continue, fresh));
  // 進行の無いセーブ: 「続きから」は選べず、上下の移動でも飛ばされる。「はじめから」は確認なしで始まる。
  m.move(1, fresh); assert(m.cursor == uint8_t(title::Item::Settings));
  m.move(1, fresh); assert(m.cursor == uint8_t(title::Item::NewGame));
  m.move(-1, fresh); assert(m.cursor == uint8_t(title::Item::Settings));
  assert(m.select(title::Item::Continue, fresh) == title::Action::None);
  assert(m.select(title::Item::NewGame, fresh) == title::Action::StartNew && !m.confirming);
  assert(m.select(title::Item::Settings, fresh) == title::Action::Settings);
  // どの一つの変化も「進行あり」になる（作戦の解放・CR・要塞・改造・デッキ・兵装・技術）。
  auto changed = [&](auto edit) { SaveData s = defaultSave(); edit(s); sealSave(s); return title::hasProgress(s); };
  assert(changed([](SaveData& s) { s.unlocked = 2; }));
  assert(changed([](SaveData& s) { s.credits = 1; }));
  assert(changed([](SaveData& s) { s.fortress = 3; }));
  assert(changed([](SaveData& s) { s.fortressLevels[5] = 1; }));
  assert(changed([](SaveData& s) { s.armor[9] = 1; }));
  assert(changed([](SaveData& s) { s.deck[0] = 1; }));
  assert(changed([](SaveData& s) { s.weapon[4] = 2; }));
  assert(changed([](SaveData& s) { s.technology[2] = 1; }));
  // 進行のあるセーブ: 初期の項目は「続きから」。「はじめから」はまず確認を出し、いいえなら何も起きない。
  SaveData played = defaultSave(); played.credits = 500; played.unlocked = 12; sealSave(played);
  m.open(played);
  assert(m.cursor == uint8_t(title::Item::Continue));
  assert(m.choose(played) == title::Action::Continue);
  assert(title::continueStage(played) == 12);
  assert(m.select(title::Item::NewGame, played) == title::Action::Confirm && m.confirming);
  assert(m.select(title::Item::Settings, played) == title::Action::None);  // 確認中は他を選べない
  m.move(1, played); assert(m.cursor == uint8_t(title::Item::NewGame));     // 確認中は動かない
  assert(m.answer(false) == title::Action::Cancel && !m.confirming);
  assert(m.answer(true) == title::Action::None);                            // 確認を出していなければ答えは無視
  assert(m.select(title::Item::NewGame, played) == title::Action::Confirm);
  assert(m.answer(true) == title::Action::StartNew && !m.confirming);
  // 最後まで進んだセーブの「続きから」は作戦 100。
  SaveData done = defaultSave(); done.unlocked = 100; sealSave(done);
  assert(title::continueStage(done) == 100);
  std::cout << "Title tests passed: new/continue/settings, overwrite confirmation, progress detection\n";
}
