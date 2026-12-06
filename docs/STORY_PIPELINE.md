# ストーリーの章を足す手順（ASHEN HORIZON）

新しい章は **台本と絵を置いて、決まったビルドを 1 回流すだけ** でゲームに入ります。コードの変更は要りません。

## 1. 置くもの

| もの | 場所 | 中身 |
|---|---|---|
| 台本 | `story/chapterNN.json` | その章の 10 ステージ分。`NN` は章の番号（第6章は `chapter06.json`、作戦 51〜60） |
| 立ち絵（新しい人物・表情） | `story/portraits/<id>/` と `story/portrait_manifest.json` | `story/build_portraits.py` / `story/import_portraits.py` で作る |
| イベント CG | `story/cg/NNN.png`（＋ `.rgb`）と `story/cg_manifest.json`、割り当ては `story/cg_refs.json` | `story/build_cg.py` / `story/attach_cg.py` で作る。場面ごとの選び方と追加の絵は下の「イベント CG の割り当てと追加の絵」 |
| CG の依頼 | `story/cg_requests.json` | 絵の欲しい場面を書く。絵の班が `cg_assign.json` に割り当てて `done` にする |
| 章の惑星 | `story/navigation/galaxy.json` の `chapterPlanets` | 章ごとの惑星。惑星の `cg` は会話の背景にも使う |

台本の 1 ステージの形:

```json
{"stage": 51, "title": "題", "objective": "作戦目標", "incident": "事件", "foreshadow": "伏線",
 "scenes": {
   "before":   [["f0_0", "台詞"], ["f5_1", "台詞", {"expression": "smile"}]],
   "start": [...], "important": [...], "boss": [...],
   "victory": [...], "defeat": [...], "after": [...]
 }}
```

- 場面（moment）: `before`（出撃前）・`start`（作戦開始）・`important`（戦闘 12 秒後）・`boss`（大型機の出現。ボスのいるステージだけ）・`victory`・`defeat`・`after`（帰投）・`retreat`（カロン撤退。68/85/100 面）。
- 行の 3 つ目（任意）に使えるもの: `expression`（neutral/anger/sad/smile/shock/hurt）・`pose`・`direction`・`position`（left/right）・`cg`（登録済みの `cg/NNN.png`）・`duration`・`skippable`・`reading`・`sfx`・`bgm`。
- 話者は `story/characters.json` の `id`。

### イベント CG の割り当てと追加の絵

- **場面ごとの表** `story/cg_assign.json`: 「作戦:場面」→ 絵 と理由（`why`）。`attach_cg.py` の古い規則（章ごとの順送り）より優先する。いまは第4〜5章（作戦31〜50）の出撃前の 20 場面。
- **追加の絵（Claude が作った物）** は authored の絵と別に置く。
  - 作り方の表 `story/art/added/recipes.json` → `python3 story/build_cg_added.py` → `story/cg/added/NNN.png|.rgb`（id 200〜254）と `story/cg_added.json`（各行に `"author": "claude-added"`・作り方 `method`・元の絵 `source`・理由）。見比べの板は `story/evidence/added-cg-contact.png`。
  - `story/art/cg/`・`story/cg/NNN.*`・`story/cg_manifest.json`（authored）は書き換えない。
  - `cg_assign.json` で追加の絵を使う行には、必ず authored の `fallback` を書く。
- **追加の絵を切る**: リポジトリごと切るなら `story/cg_added.json` の `"enabled"` を `false` にして、`python3 story/attach_cg.py && python3 story/build_all.py`。1 回だけ試すなら両方に `CHAOSHEAD_CG_ADDED=0` を付ける。どちらも `fallback` の authored の絵に戻る。
- **作り直させるとき**: `recipes.json` の行を消し（または新しい絵に替え）、`cg_assign.json` の `cg` を替えて同じ手順を流す。
- **依頼の受け皿** `story/cg_requests.json`: `{"key": "61:before", "want": "写っていてほしいもの", "status": "open", "by": "story"}` を足す。`python3 story/cg_requests.py` で未着手の一覧と、`done` なのに `cg_assign.json` と合わない行を検査する。

## 2. ビルド（1 コマンド）

```sh
python3 story/build_all.py
```

中でやること（順番に意味があります。WebAssembly が `runtime/StoryData.h` を取り込み、Story Lab の bundle がその WebAssembly を埋め込むため）:

1. `story/check_release.py --sources` — 台本の形と参照を先に調べる（何も書き換える前に止める）
2. `story/apply_chapters.py` — `chapterNN.json` → `campaign.json` / `characters.json`
3. `story/build_story.py` — `scenes.json`・`runtime/StoryData.h`・`runtime/StoryRelease.h`（公開範囲の表）ほか・`story/bundle.js`
4. `tools/build_wasm.py` — 共通 C++ カーネル（戦闘・会話・航行）→ `game/core.wasm`（clang++ と wasm-ld が要る。`--compiler` / `--linker` で指定可）
5. `story/build_story.py` — 新しい WebAssembly で bundle を作り直す
6. `tools/build_browser_game.py` — `game/index.html`（どの章を遊べるかの表 `window.ChaosStoryRelease` を埋め込む）
7. `story/verify.py --allow-incomplete` と `story/check_release.py` — 絵の実ファイルの検査と、公開する章の検査

CoreS3 版は同じ `runtime/StoryData.h`・`runtime/StoryRelease.h` を使うので、ファームを作るときは 4 の後に `pio run -e cores3 -e cores3-launcher`。SD には `python3 tools/make_assets.py <sd-root>`（戦闘と物語の素材、航行の乗り物の絵を含む）。

## 3. どの章が遊べるか（公開の決まり）

`story/release.py` がデータだけから決めます。

- 章の **10 ステージがすべて** `chapterNN.json` にあり、かつ **前の章がすべて公開済み** なら公開（released）。
- 書きかけの章（例: 51〜55 だけ）は「制作中（writing）」。ゲームではその作戦は **ストーリーなしの戦闘** として遊べ、格納庫に「第六章は制作中です」と出ます。
- 書き終えたが見直し中の章を止めたいときは `story/release.json` に `{"maxChapter": 5}` のように書く（無ければ上限なし）。

`python3 story/release.py` で章ごとの状態を一覧できます。

判定は 1 か所です。`release.py` の結果を `story/build_story.py` が `runtime/StoryRelease.h` に書き出し、物語の流れの決まり（公開中か・章の扉／終わりを出すか・「続きから」の作戦）は `runtime/Campaign.h` にあります。ブラウザは WebAssembly の `storyReleased`・`storyOpensChapter`・`storyClosesChapter`・`storyContinueStage` を通して、CoreS3 は同じヘッダーを直接使います。`window.ChaosStoryRelease` は章の名前・惑星の表示のためだけに残しています。`check_release.py` は `StoryRelease.h` が古いと止め、`tests/test_story_release.py` はネイティブの C++ と `game/core.wasm` が同じ答えを返すことを確かめます。

## 4. 検査が落とすもの（`story/check_release.py`）

公開する章では次を **エラー** にしてビルドを止めます。書きかけの章は参照の誤りだけを調べ、ビルドを止めません。

- 話者が `characters.json` に無い・**立ち絵（正面の実画像）が無い**
- 台詞が空、行の形が違う、知らない場面名・オプション・表情の値
- `cg` や `cg_refs.json` が登録されていない画像を指す
- ステージが章の範囲外・重複、10 ステージに満たない
- `before/start/important/victory/defeat/after` のどれかが無い
- ボスのいるステージに `boss` 場面が無い／ボスのいないステージに `boss` 場面がある
- **生成物が古い**（`campaign.json`・`scenes.json`・`StoryData.h`・`core.wasm`・`game/index.html` が台本と合わない＝ビルドし忘れ）

警告（止めない）: 指定した表情の絵が無い（正面の絵で代わりに表示）、120 文字を超える長い台詞、章の惑星に背景絵が無い。

試験: `python3 -m unittest tests.test_story_release`（壊れた台本を作って落ちることも確かめる）。

## 5. 通しの試験（ブラウザ・無音）

```sh
NODE_PATH=<playwright の node_modules> node tools/verify_story_campaign.cjs
```

公開中の全ステージを実際のゲーム画面で通します: 格納庫の「続きから」→ 章の扉 → 航行 → 出撃前・開始の会話 → 戦闘（AUTO・早送り）中の戦況／大型機の会話 → 勝利・帰投の会話 → 章の終わり → 結果 → 次の作戦。各台詞で話者の立ち絵が出ていること、見出しが台本と合うこと、途中で再読み込みしてセーブから続きが遊べること、敗北の会話、公開範囲の次の作戦がストーリーなしで遊べることも確かめます。結果は `story/evidence/campaign.json`、画面は `story/evidence/campaign/`（一部だけをリポジトリに入れる）。

戦闘は試験用にクレジットを（正しく封をしたセーブで）与え、ゲームの購入処理で全改造してから AUTO で進めます。それでも勝てないステージは戦闘の釣り合いの問題として記録し、勝利・帰投の会話を再生してセーブで次を解放します（`forcedUnlock`）。

## 6. ストーリーの担い手と並行して作業するとき

- `game/index.html`・`game/core.wasm`・`story/bundle.js`・`story/scenes.json`・`runtime/StoryData.h`・`story/campaign.json` は **生成物**。マージで衝突したら台本側を正として `python3 story/build_all.py` で作り直せば解けます。
- 会話の表示は `story/dialogue_ui.js`（ゲームと Story Lab で共通、制作メモは Story Lab だけに表示）。物語の流れの判定は `runtime/Campaign.h`（ブラウザと CoreS3 で共通）、その画面はブラウザが `game/app.js`、CoreS3 が `ChaosHead/StoryFlow.h`（章の扉と終わり・航行）です。どれも章の数や内容を持たないので、章を足しても触る必要はありません。
- `runtime/StoryRelease.h` も生成物です（衝突したら作り直す）。
