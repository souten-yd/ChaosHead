# 次の版（HTML）— 何が入って何が待ちか

LAN の `http://<この機械>:8802/game/` で配っている「次の版」の中身の表です。ブランチ `next-build` を、配信用の worktree（`ChaosHead-wt/next-serve`、その時点のコミットに固定）から `systemd-run --user --unit=chaoshead-next` で配っています。

**本線（8796・main）の既定は変えていません。** 下の「次の版での既定」は、このブランチだけの設定です。

## 入っているもの

| 部品 | 元 | 次の版での既定 | 切り替え・備考 |
|---|---|---|---|
| Codex の追加（第6〜10章・終幕・船内会話・追加の立ち絵 65 人・Arc Index・絵の試作） | integrate-codex（Codex `78e9a98` まで） | 有効 | main への PR は #11・#12 の取り込み後に出す |
| タイトル画面 | main #10 | 有効 | |
| 台本の新しい版（タイトルコール〜作戦100・終幕・船内会話 8 場面） | story-rewrite `8649bb4`（PR #9） | **新しい版** | `story/default_script.txt` が `rewrite`。Codex 版で組むときは `python3 story/build_all.py --script codex` |
| 人物表に expansion の 65 人 | `story/release.py` の `expansion_cast`（新しい版のときだけ） | 有効 | 人物表は 136 人（元の 65・expansion 65・立ち絵待ち 6） |
| 音 v2 | audio-v2 `8fd4f0d` | **v2** | `?audio=v1` で旧に戻る（ブラウザに記憶される）。画面の「音: 新／旧」でも切り替え |
| 敵の移動要塞 v2 | art-enemy-fortress `a5bc3fa`（PR #7） | **v2** | その作戦の敵勢力の絵で描く（7 勢力）。絵の無い勢力（生体融合など）は従来の描き方。ブラウザだけ（CoreS3 は従来のまま） |
| 公開範囲 | `story/release.py` | **全 100 作戦** | 本線の `maxChapter` は朝の判断待ち |

## 待ち

| 部品 | 状態 |
|---|---|
| main #12（難度の曲線） | CI 中。入ったら取り込む |
| main #11（遊びの手触り） | #12 の後。入ったら取り込む |
| 新しい版の新人物 6 人の立ち絵（リナ・オリエル・ミオ・ヴェスタ・ヒトリ・ネム） | 絵の班の作成待ち。今は影と名前で表示 |
| 新しい版の CG 依頼（`docs/STORY_CG_REQUESTS.md`） | 絵の班の作成待ち |
| CoreS3 に要塞 v2・音 v2 | 未着手（次の版はブラウザだけ） |

## 組み直すたびにやること

1. `python3 story/build_all.py`（`default_script.txt` で新しい版になる）→ `pio run -e cores3 -e cores3-launcher` → `python3 tools/make_assets.py .runtime/sd` → `python3 tools/build_playable_packs.py`
2. 試験: `python3 -m unittest discover -s tests`、`story/check_release.py`、`story/verify.py`、`story/expansion/verify.py`、C++ の試験 4 本、`tools/verify_*.cjs`
3. 実画面: PC と 390px で、タイトル・会話・航行（船内会話）・戦闘（要塞 v2）を撮って確かめる
4. 配信用の worktree を新しいコミットに進める（`git -C ChaosHead-wt/next-serve checkout --detach <commit>`）
5. この表を更新する

## 組んだ記録

| 日時 | コミット | 入れた物 | 試験 |
|---|---|---|---|
| 2026-12-07 | （下で更新） | integrate-codex（Codex＋#10）・新しい版の台本・音 v2・要塞 v2 | 下で更新 |
