# 次の版（HTML）— 何が入って何が待ちか

LAN の `http://<この機械>:8802/game/` で配っている「次の版」の中身の表です。ブランチ `next-build` を、配信用の worktree（`ChaosHead-wt/next-serve`、その時点のコミットに固定）から `systemd-run --user --unit=chaoshead-next` で配っています。

**本線（8796・main）の既定は変えていません。** 下の「次の版での既定」は、このブランチだけの設定です。

## 朝の確かめ方（開く URL と順）

1. **http://<この機械の LAN のアドレス>:8802/game/** を開く（PC でもスマホでもよい）。タイトル「ASHEN HORIZON / 灰燼の地平線」が出る。
2. 「はじめから」→ タイトルコール（2186 — 重力の網が切れた冬）→ 序章（新しい版の台本）→ 第一章の扉 → 航行 → 作戦 01。
   - 同じブラウザで前に遊んだ進行は、上書きせずに「設定」の「保管した進行」へ残る。
   - 音は v2（画面の「音: 新」）。最初のタップでタイトル曲が鳴る。旧の音と比べるときは「音: 新」を押して「旧」へ。
3. 格納庫で作戦を選ぶと、敵の要塞が v2 の絵になる（作戦 31 は鉄骸、作戦 62 は群針がわかりやすい）。全 100 作戦が物語つき。
4. 航行中の船内会話は作戦 21・31・41…91（各章の最初）へ向かうときに出る。
5. 本線との比べ: 本線は http://<この機械の LAN のアドレス>:8796/game/（Codex 版の台本・音 v1・従来の要塞）。
- 自動の試験はタイトルを飛ばす（ヘッドレスは既定で飛ばす。`?title=0` で常に飛ばし、`?title=1` で常に出す）。

## 入っているもの

| 部品 | 元 | 次の版での既定 | 切り替え・備考 |
|---|---|---|---|
| Codex の追加（第6〜10章・終幕・船内会話・追加の立ち絵 65 人・Arc Index・絵の試作） | integrate-codex（Codex `78e9a98` まで） | 有効 | main への PR #13（integrate-codex） |
| タイトル画面 | main #10 | 有効 | はじめから → タイトルコール → 序章 → 第一章の扉 |
| 難度の曲線 | main #12（42209db） | 有効 | |
| 遊びの手触り（格納庫が先頭・戦場拡大・結果の評価・警報・初登場の勢力） | main #11（3377824） | 有効 | 音の新旧の切り替えは見出しの右（戦闘の操作は格納庫では隠れるため） |
| 台本の新しい版（タイトルコール〜作戦100・終幕・船内会話 8 場面） | story-rewrite `8649bb4`（PR #9） | **新しい版** | `story/default_script.txt` が `rewrite`。Codex 版で組むときは `python3 story/build_all.py --script codex` |
| 人物表に expansion の 65 人 | `story/release.py` の `expansion_cast`（新しい版のときだけ） | 有効 | 人物表は 136 人（元の 65・expansion 65・立ち絵待ち 6） |
| 音 v2 | audio-v2 `8fd4f0d` | **v2** | `?audio=v1` で旧に戻る（ブラウザに記憶される）。画面の「音: 新／旧」でも切り替え |
| 敵の移動要塞 v2 | art-enemy-fortress `a5bc3fa`（PR #7） | **v2** | その作戦の敵勢力の絵で描く（7 勢力）。絵の無い勢力（生体融合など）は従来の描き方。ブラウザだけ（CoreS3 は従来のまま） |
| 公開範囲 | `story/release.py` | **全 100 作戦** | 本線（PR #13）は `story/release.json` で第5章まで。次の版ではこのファイルを消している。外すかは朝の判断 |

## 待ち

| 部品 | 状態 |
|---|---|
| 新しい版の新人物 6 人の立ち絵（リナ・オリエル・ミオ・ヴェスタ・ヒトリ・ネム） | 絵の班の作成待ち。今は影と名前で表示 |
| 新しい版の CG 依頼（`docs/STORY_CG_REQUESTS.md`） | 絵の班の作成待ち |
| CoreS3 に要塞 v2・音 v2 | 未着手（次の版はブラウザだけ） |

## 次の版で通らない試験

- `tools/verify_title.cjs` は「はじめから」の後にタイトルコールが開いていることも出撃の流れとして数える（次の版だけの直し）。
- `tools/verify_story.cjs` は Codex 版の流れ（作戦 1 からすぐ航行）を前提にしている。新しい版は最初にタイトルコールとプロローグが出るため、航行の「中止」が押せず止まる。新しい版の通しは `tools/verify_story_campaign.cjs`（100 作戦）で確かめている。

## 組み直すたびにやること

1. `python3 story/build_all.py`（`default_script.txt` で新しい版になる）→ `pio run -e cores3 -e cores3-launcher` → `python3 tools/make_assets.py .runtime/sd` → `python3 tools/build_playable_packs.py`
2. 試験: `python3 -m unittest discover -s tests`、`story/check_release.py`、`story/verify.py`、`story/expansion/verify.py`、C++ の試験 4 本、`tools/verify_*.cjs`
3. 実画面: PC と 390px で、タイトル・会話・航行（船内会話）・戦闘（要塞 v2）を撮って確かめる
4. 配信用の worktree を新しいコミットに進める（`git -C ChaosHead-wt/next-serve checkout --detach <commit>`）
5. この表を更新する

## 組んだ記録

| 日時 | コミット | 入れた物 | 試験 |
|---|---|---|---|
| 2026-12-07 | 702f3b4 | integrate-codex db408be（#11・#12 入り）。本線の上限ファイルは次の版では消す | unittest（1 件は次の版で省略）・check_release（rewrite 0 エラー）・C++ 4 本・pio 2 本・verify_title / audio_v2 / browser_game / story_boss / story_campaign / motion / combat_preview / sound_lab 合格（verify_story は上の理由で次の版では通らない）。実画面: タイトル → はじめから → タイトルコール → 序章（PC と 390px）、要塞 v2（作戦 8・31・62）、エラー 0 |
| 2026-12-07 | 936783a | integrate-codex（Codex＋#10）・新しい版の台本（8649bb4）・音 v2（8fd4f0d）・要塞 v2（a5bc3fa） | unittest 30（1 件は次の版で省略）・check_release（rewrite 0 エラー、警告 87 は立ち絵待ち）・verify / expansion verify・C++ 4 本・pio 2 本・verify_story_boss / story_campaign（100 作戦）/ motion / browser_game / combat_preview / sound_lab / title / audio_v2 合格。実画面: PC と 390px で会話（expansion の人物）・船内会話・要塞 v2（鉄骸・群針）を目で確認、エラー 0 |
