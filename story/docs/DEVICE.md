# CoreS3 の物語（導入・遊び方・実機の測定）

Arduino-ESP32 3.3.13、QSPI PSRAM、320×240 RGB565。ブラウザと同じ遊び方です。公開中の章（`story/release.py`、今は第 1〜5 章・作戦 1〜50）は物語つき、それより後（作戦 51〜）は物語なしの戦闘です。章を足すときは台本を置いて `python3 story/build_all.py` を流し、ファームを作り直すだけです。CoreS3 のコードは触りません。

## 仕組み（ブラウザと共通のところ）

- 公開範囲: `story/release.py` → `runtime/StoryRelease.h`（`story/build_story.py` が生成）。
- 判定: `runtime/Campaign.h`。公開中か（`released`）、章の扉（`opensChapter`）、章の終わり（`closesChapter`）、続きから（`continueStage`）を決めます。ブラウザは同じコードを WebAssembly で呼びます。
- 会話: `runtime/Dialogue.h`・`runtime/StoryData.h`。航行の段取りと到着の保存: `runtime/Travel.h`。
- CoreS3 の画面: `ChaosHead/StoryFlow.h`（章の扉と終わり、航行の絵）と `ChaosHead/StoryUI.h`（会話）。航行の絵の組み立ては `story/navigation/ui.js` と同じです。

## 遊び方（CoreS3）

- ハンガー上の「続きから NN」: 解放済みの最新の作戦へ出撃します。その作戦が公開中の章にあるときだけ出ます。
- SORTIE（出撃）の流れは、章の最初の作戦なら章の扉（3.5 秒かタップ）→ 航行 → 出撃前・開始の会話 → 戦闘 → 戦況（12 秒）・大型機の会話 → 勝利・帰投の会話。章の最後の作戦に勝つと章の終わり（6 秒かタップ）が出ます。次の章が制作中のときは「第六章は制作中です。作戦 51 以降は戦闘のみで遊べます。」と出ます。
- 恒星間の巡航に入ると、着く作戦に船内の会話（`story/navigation/transit.json`、場面 803〜810、各章の最初の作戦 21・31…91）があれば 1 度だけ挟みます（ブラウザと同じ）。会話の間は航行を止めます。航行は `StoryFlow.h` の `Voyage` 1 つだけです（Codex の `NavigationUI.h` は統合で `Voyage` に寄せました）。
- Prisma の Arc Index（主兵装のとき）は SD の `/ChaosHead/story/variants/arc-index.rgb`（80×60・35 姿勢・336000 バイト、CRC 検査）を戦闘の間だけ PSRAM に読み、関節つきの姿勢で描きます（`ChaosHead/ArcIndexUI.h`・`runtime/ArcIndexArt.h`）。絵が無ければ従来の描き方です。
- 航行の下の STOP で中止（ハンガーへ戻る。保存は変わらない）、STOP の外をタップすると着地の始まりまで省略（SKIP ボタンは無い・読み込み中は飛ばさず待つ）。到着した惑星の現地基地に乗り換えます（ブラウザと同じ。乗り換えると戦闘の帯に `LOCAL BASE: FORTRESS NN` が出る）。
- 公開範囲の外の作戦: 航行・会話・扉はありません。ハンガーの要塞の欄に「第六章は制作中・戦闘のみ」と出ます。
- 物語の ON/OFF: ハンガーの見出しの右端をタップします（暫定）。OFF なら従来どおり戦闘だけです。
- 会話の操作（従来どおり）: 下端の 次へ／AUTO／SKIP／LOG。

## 保存

- 戦闘のセーブ（`chaoshead/save2`）の形は変えていません。
- 物語の既読（`chaosstory/data`）も従来の形のままです。
- 航行の位置と各惑星の基地は新しいキー `chaosnav/data` に置きます（`nav::Save`、CRC 付き）。無ければ解放済みの作戦と今の要塞から始めます。壊れていれば `raw<crc>` へ写してから初期値で始めます（元のデータは捨てません）。

## 導入

1. `python3 story/build_all.py`（WebAssembly を作るには clang++ と wasm-ld）→ `pio run -e cores3 -e cores3-launcher`。
2. SD: `python3 tools/make_assets.py <sd-root>`。戦闘の素材に加えて、物語（立ち絵・CG・カロン）と航行の乗り物（`/ChaosHead/story/navigation/sprites/*.rgb`）を入れます。実機へは `tools/device/sdsync.py`（ハンガーにいるとき）で差分だけ送ります。
3. ファーム: ランチャー入りの機器へは `pio run -t upload` を使いません。ランチャーの「SD から入れる」を使います（`sdctl.py push-app chaoshead <firmware.bin> --install`。決まりは M5BootLoader の docs/rules.md）。このファーム（約 1.07MB）は以前の面（0xE0000）に入りません。2026-12-07 の導入では、ランチャーが区画表を作り直して ChaosHead の面を `0x900000`（0x150000）へ移しました。`tools/device/flash_ota3.sh` の固定の位置（0x820000）は今の区画表と合わないので使いません。書く前に区画表を読みます。

## 試験用のシリアル命令

- `story`: 画面・扉・航行の段・会話の場面と行・公開範囲・続きからを JSON で返します。
- `rehearse on [解放の上限]` / `rehearse off`: 保存を一切書かずに物語の流れを試します（演習の装備・エネルギー 9999・報酬なし）。`off` で NVS から読み直します。利用者のセーブを動かさずに作戦 50→51 を確かめるためのものです。
- 試験は `mute on` で無音にし、終わったら `mute off` に戻します。

## 実機の測定（2026-12-07、ChaosHead 0.3.0-dev.1、フレーム上限 33ms・DbufDiff）

利用者のセーブは解放 1 です。流れの試験は `rehearse` で行い、終わってからセーブ（解放 1・要塞 6）が変わっていないことを確かめました。画面は `story/evidence/cores3/`（LCD の読み戻し）にあります。

| 場面 | フレーム間隔 平均 / p95 / p99 | 中身 |
|---|---|---|
| 会話（作戦 1・50 の全場面、計 3946 フレーム） | 34.6 / 33.8〜37.5 / 約 41 ms（約 28.9fps） | 処理 平均 14ms、LCD 転送 9.1ms、音声 0.1ms |
| 航行（地球→ヴェルダ、9 秒） | 33.4 / 34.0 / 35.3 ms（29.9fps） | 描画 6.0ms、転送 14.9ms |
| 戦闘 作戦 1（演習の装備・AUTO） | 36.8 / 37.2 / 42.0 ms（27.2fps） | 戦闘中の画像の SD 読み 0 |
| 戦闘 作戦 50（大型機） | 36.3 / 36.3 / 43.1 ms（27.6fps） | 最大 35 体 |
| 戦闘 作戦 51（物語なし） | 39.8 / 49.9 / 54.9 ms（25.1fps） | 最大 35 体 |

- 会話の事前ロード: 作戦 1 と冒頭で 0.69 秒（立ち絵 600KB）、作戦 50 と冒頭で 1.18 秒（1000KB）。読むのは話す人の立ち絵と場面の CG だけです。
- PSRAM: 会話中の最小の空きは 3.32MB、最大の連続は 3.28MB。航行の乗り物の絵は 52KB で、航行の間だけ持ちます。
- 音: `audio_errors` は 0、`audio_gaps` は起動からの通算で 4（約 25 分・5 戦）。途切れを耳では確かめていません（無音で試験したため）。
- 会話と航行は上限の 33ms に張り付いた値で、30fps を超えてはいません。戦闘は 25〜28fps です。

## 未検証

- 実際のセーブ（rehearse ではない）で物語の戦闘に勝ち、NVS に既読・航行の位置・解放が書かれることと、再起動後の「続きから」（コードはセーブの解放を読むだけで、試験は rehearse の中だけ）。
- 現地基地への乗り換えが実際のセーブに書かれること（rehearse では書かない）。
- 敗北の会話、カロンの撤退の会話（作戦 68/85/100 は公開範囲の外）、30 分以上の連続、SD なし・立ち絵の欠損・CRC の破損、電源断。
- 音の途切れの聞き取り、文字の読みやすさ、口パクの素材（未実装の表示のまま）は人が確かめます。

## エンディングの回想（Codex の追加を取り込み）

最終作戦の後日談を読み終えると、格納庫の左下に「ENDING REPLAY」が表示されます。最終勝利の会話、後日談の順に回想し、そのまま格納庫に戻ります。回想開始時に二場面分だけの素材をロードし、再生終了時に解放します。

## 会話の音と発声の灯（Codex の追加を取り込み）

- 場面ごとの BGM・効果音は台本ごとの表（Codex: `story/audio_cues.json`、rewrite: `story/rewrite/audio_cues.json`）から `runtime/StoryAudio.h` に生成し、CoreS3 は SD の曲を流します。
- 義体やヌルの話し手は `story/emission_anchors.json` の位置に発声の灯を点けます（`runtime/StoryEmission.h`）。
- 会話の改行は `runtime/StoryTextLayout.h` が日本語の禁則で折り返します。
