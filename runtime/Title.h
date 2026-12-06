#pragma once
// タイトル画面（ゲームの入口）の決まり。ブラウザ（WebAssembly）と CoreS3 が同じものを使う。
// ここは「どの項目が選べるか・選んだら何をするか」だけを持ち、描画・音・セーブの書き込みは各端末が行う。
// 守ること: 「はじめから」でも以前のセーブを捨てない（端末は前の進行を別の場所へ写してから新しいセーブを書く）。
#include "generated/Catalog.h"
namespace chaos { namespace title {
enum class Item : uint8_t { NewGame = 0, Continue = 1, Settings = 2 };
constexpr uint8_t kItems = 3;
// 選んだ結果。StartNew＝新しい進行を書いてプロローグへ、Confirm＝「上書きしてよいか」を出す、Continue＝格納庫へ、Settings＝設定へ。
enum class Action : uint8_t { None = 0, StartNew = 1, Confirm = 2, Continue = 3, Settings = 4, Cancel = 5 };

// 進行がある＝「はじめから」で上書きすると失うものがある。defaultSave()（作戦 1・CR 0・改造なし・初期デッキ）と同じ中身だけが「進行なし」。
inline bool hasProgress(const SaveData& s) {
  const SaveData d = defaultSave();
  if (s.unlocked != d.unlocked || s.credits != d.credits || s.fortress != d.fortress || s.baseLevel != d.baseLevel || s.activeTech != d.activeTech) return true;
  for (size_t i = 0; i < kDeckSize; i++)
    if (s.deck[i] != d.deck[i] || s.weapon[i] != d.weapon[i] || s.weaponLevel[i] != d.weaponLevel[i] || s.armor[i] != d.armor[i] || s.frame[i] != d.frame[i]) return true;
  for (size_t i = 0; i < 10; i++) if (s.fortressLevels[i] != d.fortressLevels[i]) return true;
  for (size_t i = 0; i < 3; i++) if (s.technology[i] != d.technology[i]) return true;
  for (size_t i = 0; i < 4; i++) if (s.legacyUpgrades[i] != d.legacyUpgrades[i]) return true;
  return false;
}
// 「続きから」で格納庫に選んでおく作戦（解放済みの最新）。
inline uint16_t continueStage(const SaveData& s) { return s.unlocked < 1 ? 1 : s.unlocked > kStageCount ? uint16_t(kStageCount) : s.unlocked; }

struct Menu {
  uint8_t cursor = 0;
  bool confirming = false;  // 「はじめから」の確認を出している間
  bool enabled(Item i, const SaveData& s) const { return i != Item::Continue || hasProgress(s); }
  // 開いたときの初期の項目: 進行があれば「続きから」、無ければ「はじめから」。
  void open(const SaveData& s) { confirming = false; cursor = uint8_t(hasProgress(s) ? Item::Continue : Item::NewGame); }
  // 上下の移動（選べない項目は飛ばす）。確認中は動かない。
  void move(int dir, const SaveData& s) {
    if (confirming) return;
    for (uint8_t n = 0; n < kItems; n++) { cursor = uint8_t((cursor + kItems + (dir < 0 ? -1 : 1)) % kItems); if (enabled(Item(cursor), s)) return; }
  }
  // 項目を選ぶ（クリック・タップは select、決定キーは choose）。
  Action select(Item i, const SaveData& s) {
    if (confirming || uint8_t(i) >= kItems || !enabled(i, s)) return Action::None;
    cursor = uint8_t(i);
    if (i == Item::NewGame) { if (hasProgress(s)) { confirming = true; return Action::Confirm; } return Action::StartNew; }
    return i == Item::Continue ? Action::Continue : Action::Settings;
  }
  Action choose(const SaveData& s) { return select(Item(cursor), s); }
  // 確認への答え。はい＝StartNew（端末は前の進行を写してから新しいセーブを書く）、いいえ＝元のメニューへ。
  Action answer(bool yes) {
    if (!confirming) return Action::None;
    confirming = false;
    return yes ? Action::StartNew : Action::Cancel;
  }
};
}}
