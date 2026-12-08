# CoreS3 実機の受け入れ試験の手順

実測の結果はこの文書に書かない（実測は別の記録へ）。ここは手順と合否の基準だけ。ホスト道具は `tools/device/`（`~/.platformio/penv/bin/python` で実行。pyserial 入り）。
以降 `P` は `--port /dev/ttyACMx`（書く・開く前に MAC と `fuser -v` で機器と使用者を確かめる。M5BootLoader の docs/rules.md）。`C` は `python tools/device/console.py P -c`。

## 0. 守ること
- `pio run -t upload` は使わない。書き込みは esptool で ota_3（0x820000・3MB）へ firmware.bin だけ（区画表・nvs・otadata は触らない）。書く前に面を `read_flash` で控え、`firmware.bin` ≤ 0x300000 を確かめる。
- ビルド: `pio run -e cores3-launcher`。`grep -ac CDLAUNCHER-SHIM:1 .pio/build/cores3-launcher/firmware.bin` が 1 以上。
- 試験用コマンドは戦闘の結果を保存しない（練習の装備・報酬なし）。実セーブは `battle N real` と通常の操作だけが変える。

## 1. 初回書き込み・起動
手順: 面へ書く → ランチャーから起動（または otadata を向ける）→ `C ping`。
合格: `OK pong 0.4.2`。起動のログ `ChaosHead 0.4.2 ... PSRAM <値>` の PSRAM が 0 でない（QSPI 設定が効いている。約 8MB）。ランチャーの `slots` の `ver=` が 0.4.2 に変わる。電源キーのリセットでランチャーへ戻る。30 秒後に戻れる印が確定する。ハンガー左上の LAUNCHER でランチャーへ戻る。

## 2. SD 素材のロード
手順: `C sdinfo`、`python tools/device/sdsync.py P --src <.runtime/sd>`（差分のみ。`--verify` で全件照合）、`C sdinit`。
合格: `mounted:1, manifest:1`、status が `SD ASSETS READY`。再実行で「送る 0」。ステージを開始して `stats` の `blocked_image_reads` が増えない。

## 2b. 読み込みの間の航行の画面
物語ありで出撃すると、航行は「着地の始まり」（最後の地上の走りの頭。同じ惑星の中の移動は旅の半分）まで時間で進み、そこから先は戦闘の読み込みの進み具合で要塞が進む（右下に `LOADING nn%`・STOP と SKIP は出ない）。読み込みが終わると着いて戦闘に入る。SKIP は着地の始まりまで飛ぶ。訓練・`battle N`・物語なしは従来の LOADING の板（下の細い帯が進み具合）。
確かめ方: 戦闘に入ってから `stats` の `load_ms`（読み込み全体）・`load_paint_ms`（そのうち描き直しに使った時間）・`load_frames`（描き直した枚数）を見る（診断の画面の `load / paint` も同じ）。`load_ms − load_paint_ms` が描き直しの無い読み込みの時間。
合格: `load_paint_ms` が `load_ms − load_paint_ms` の 1 割以内（越えるのは 1 枚ぶんまで）。要塞が戻らない・戦闘の 1 コマ目に航行の絵が残らない・`story` の `nav_art_failures` が増えない・戦闘中の FPS と `battle_image_sd_reads`（0）が従来どおり。PC での見た目と置き場の試験は `python3 tools/shoot_voyage_loading.py`（`evidence/voyage-loading/`）。

## 3. タッチと IMU
手順: 実機を指で操作。`C "tap 160 55"`（BATTLE）等でも同じ。`C imu` を静止・傾けて 2 回。設定（ハンガーの SETUP・タイトルの「設定」・電源キー 1 回）の「傾き操作・傾きの感度・傾きを合わせる」、または診断の画面（設定 ›「診断の画面」）の TILT CAL / SENS / ON-OFF。戦闘中に左右へドラッグしてカメラが動く。
合格: タップで画面遷移、`imu` の accel が傾きで変わる、CAL 後の静止で `camera_delta`=0、SENS が 5 段で効き、OFF で傾きが効かない。再起動後も設定が残る（`C "tilt status"`・`C settings`）。

## 3b. 設定の画面
手順: ハンガーの SETUP（`C "tap 160 208"`）か `C "screen settings"` で開く。下の帯の ▲前（`tap 50 220`）・変える（`tap 160 220`）・▼次（`tap 270 220`）、画面の上（前）・下（次）・中の左半分（下げる）／右半分（上げる）。電源キー 1 回、または帯の左と右の同時押しで閉じる。`C settings` で値、`C shot` で画面。
合格: 項目が 1 つずつ動く。BGM・効果音の音量と明るさがその場で変わる。「設定を初期値に」は 2 回押すまで戻らない。閉じて再起動しても値が残る（NVS の名前空間 chaoscfg）。開いたままの間は画面を送らない（`C stats` の present_stats の frames が増えない）。「診断の画面」の BACK で設定へ戻る。ランチャー入りでは「ランチャーへ戻る」でランチャーへ戻る。セーブ（クレジット・解放・デッキ）は変わらない。旧い傾きの設定（chaostilt）を持つ機器は、最初の起動で同じ値が出る。

## 3c. 台詞の声（実機・コード上の組み込みの確認。実測は書かない）
前提: 声の素材を SD の `/ChaosHead/voice/` へ（`python3 tools/audio_v2/voice_device.py --log <log.jsonl> --out .runtime/sd/ChaosHead/voice` の出力をカードリーダーで。`story/install_sd.py` が SD の `scenes.json` の各行に `voice`＝声の番号を付ける）。StopWatch は同じ `ChaosHead/voice/` をサーバーが返すこと。
手順:
1. 設定（3b）に「台詞の声の音量」（BGM・効果音の次）が出る。0〜10・初期値 6・0 は「切」。値が再起動後も残る。
2. `C "battle 1 real"` で戦闘に入り（`real` を付けない `battle N` は演習で、物語も声の目録も読まない。`voice` が `index.stage`=`none`・`follow.lines`=0 のままなのはこのため）、開幕の会話（物語を有効にしておく）で台詞が出るたびに声が鳴る。`C voice` が `{"result":"playing","file":"/ChaosHead/voice/..","playing":1}` を返す（`index.ready`=1、`index.count` が目録の件数、`index.stage`=`ok`）。
   鳴らないときは `voice` の段で切り分ける（0.4.1〜）: `index.stage`（`none` 未試行・`size` 大きさが取れない・`too_big`・`memory`・`read` 中身が取れない・`load` 形が違う・`ok`）と `index.tries`・`index.bytes`、`follow`（会話の画面から最後に受け取った `scene`・`line` と、受け取った行の数 `lines`）、`why`（声を始められなかった・途中で止まった理由: `speaker_off`・`memory`・`no_wifi`・`offline`・`task`・`http_connect`・`http_404`・`http_size`・`http_stalled`・`stalled`・`wav`・`sd_open` など）、`http`（取り込みタスクの有無 `task`・stack を PSRAM に置けたか `psram_stack`・作れなかった回数 `task_fail`・取り切った声の数 `fetched`・本文を読み切らずに閉じた接続の数 `dropped`。次の行へ進んで声を打ち切るたびに増えるのが正しい。声の接続は使い回さない）。
3. 次の行へ進む・スキップ・オート送りで、鳴っていた声が止まり次の行の声になる（前の声が残らない）。`voice` の `stopped` が増える。
4. 声の間、BGM が下がる。声が終わると戻る。BGM の音が途切れない（`stats` の `audio_gaps` が増え続けない・`audio_errors`=0）。
5. 声が無い行（鳴き声・沈黙・不採用の行）では `result`=`no_voice` で黙って進み、会話は止まらない。台本を直して声が古い行は `stale_text`（鳴らない）。
6. SD から `/ChaosHead/voice/` を抜く・`index.bin` を壊す: 声なしで会話が進む（`index.ready`=0・クラッシュなし）。
7. `C "mute on"` で声も無音（`voice` の `muted`=1）。`mute off` で戻る。設定で声の音量を 0 にすると声を読み込まない（`result`=`off`）。
8. FPS・メモリ: 会話中の `stats` の `fps`・`psram.free`・`int_min` を、声あり／音量 0 で比べる。声の開始時に PSRAM が 24KB（バッファ）だけ減り、`audio.stop`（ハンガーへ戻る）で戻る。SD の読みは BGM と合わせて 1 フレームの `sections_ms.sd` を見る。
9. StopWatch: 同じ手順（2〜7）。`voice` の `source`=`http`・`http.task`=1・`http.psram_stack`=1（読み込み画面で目録を取ったときにタスクを作る）・声が鳴るたびに `http.fetched` が増え、`stack.loop_free_min`（loopTask の stack 8KB の残りの最小。`stats` の `loop_stack_free_min` も同じ）が 1500 を切らない（0.4.1 の最初の版はシリアルの `battle 1 real` の読み込みで loopTask の stack があふれて panic した。`stack.voice_free_min` は声のタスク・`internal` は内部 RAM の空き・最大の塊・起動からの最小）、サーバーのログに `/ChaosHead/voice/<..>/<番号>.wav` の GET が出る。サーバーを止める・Wi-Fi を切る: 声が鳴らず会話が進む。戻すと次の行から鳴る（目録は取れなかったときだけ、会話の途中は 15 秒あけて再取得。読み込み画面ではそのたびに取り直す）。
合格の基準: 上の 1〜9 を満たす。会話の描画の FPS が声なしと変わらない（差は測って別の記録へ）。再生中に `voice` の `errors` が増えない。ヒープ・PSRAM が会話を繰り返しても下がり続けない。

## 4. 64 体戦闘と最大負荷
手順: `python tools/device/bench.py P --sec 30 --json bench.json`（上限なし `--cap 0` が既定）。比較は `--matrix`（full/diff/dma × RLE）。
合格の見方: `units` が 60 前後（陣営ごと 30 の上限）に達する、`interval_ms` の p95・p99・max、区間（update/draw/push/sd/audio）、`battle_image_sd_reads` が 0、`blocked_image_reads` が 0。30 FPS 相当は `cap 33` で avg 33 ms・p99 が許容内か（許容は別途決める）。`present_stats` で転送量、`rle` で hit 率。

## 5. BGM と効果音の同時再生
手順: `C "battle 1"` のあと `C "auto on"`、60 秒。`C stats`。
合格: `audio_gaps` が増え続けない、`audio_errors`=0、BGM が途切れず効果音が重なる（耳で確認）。boss 面（ボスが出る面）でも同じ。

## 5b. 音 v2（0.4.2〜。機器の BGM・効果音・cue は `assets/audio/v2` から作る）
前提: 0.4.2 の SD の包み（`ChaosHead/audio/bgm/` が勢力ごとのフォルダではなく `battle_*.wav`・`boss_*.wav`・`large_unit.wav`・`victory.wav` の 20 本、`sfx/` 44 本、`cues/` 5 本）。目録の CRC が変わったので、0.4.2 のファームには 0.4.2 の SD（StopWatch はサーバーの中身）が要る（古い SD は `INVALID MANIFEST`）。
手順（CoreS3）: `sdsync.py` で SD を入れ替え → `C sdinit` → `C "battle 1 real"`（物語あり）→ 60 秒 → `C stats`。ボスの出る面でも同じ。
合格: `sd` が `SD ASSETS READY`、`sfx_kib` が 1827 前後（v1 は 1832）、`audio_errors`=0、`audio_gaps` が増え続けない。耳で: 戦闘曲が v2 の曲（ブラウザ版の同じ勢力の戦闘曲の一部を約 17〜19 秒のループにしたもの）で、継ぎ目で拍が飛ばない・ぷつっと鳴らない。ボスの登場でボス曲へ変わる。効果音が割れない・BGM に埋もれない。音量は設定の 6 で v1 と同じくらい。
手順（StopWatch・HTTP）: サーバーの中身を 0.4.2 の SD と同じにしてから、同じ手順。読み込みの棒の分母（効果音 1.87MB＋戦闘曲・ボス曲 各 0.54〜0.60MB）は v1 とほぼ同じ。
合格: 上と同じ。加えて `load_ms` が v1 より伸びない、`stack.loop_free_min` が 1500 を切らない、`internal` の最大の塊が 0.4.1 と変わらない（音の形式・大きさ・置き場は変えていない）。サーバーのログに `/ChaosHead/audio/bgm/battle_<勢力>.wav` と `boss_<種類>.wav` の GET が出る。

## 6. 30 分以上の連続戦闘
手順: `python tools/device/soak.py P --minutes 30 --csv soak.csv`。
合格: 再起動・クラッシュなし（`REBOOT` 行なし）、`battle_img_reads`=0、`psram_min`・`psram_largest_min` が下がり続けない（断片化なし）、`int_min` が極端に小さくならない、`audio_errors`=0。

## 7. 連続ステージ切り替え
手順: soak は 1..100 を順に切り替える（勝敗か 180 秒で次）。手動は `C "battle N"` を N を変えて 30 回以上連打。
合格: すべて戦闘が始まる、`stats` の `psram.free` が戻る（ロード・解放で漏れない）、`sd` が `SD ASSETS READY` のまま。

## 8. セーブ・再起動・電源断復旧
手順: 実戦（`battle N real`）で勝利→クレジット確認→`stats`→電源を落として入れる。戦闘中・セーブ書き込みの直後に電源断を数回。
合格: クレジット・解放・デッキが保持される。ハンガーに `SAVE BACKUP RECOVERED` が出ても進行が壊れない。旧キー（stage/credits/up）と傾き設定（名前空間 chaostilt）は別。

## 9. SD 未挿入・素材破損
手順: (a) SD を抜いて起動 → status `NO SD / BASIC ART`、戦闘が基本の絵で始まる。(b) `C "sdrm /ChaosHead/stages/001.bin"` 等でファイルを消す／`sdput` で内容違いのファイルを書く（CRC は通るが manifest と合わない）→ `sdinit` なしで戦闘 → フォールバック（`STAGE FALLBACK`）。`C "sdrm /ChaosHead/manifest.bin"` → `sdinit` → `INVALID MANIFEST`。(c) 復旧は `sdsync.py` で元に戻す。
合格: いずれもクラッシュ・再起動せず、基本の絵で遊べ、`sdsync` で復旧できる。

## 付録: コマンド一覧
`ping` `help` `voice`（台詞の声の状態）`tap x y` `hold x y ms`（押下のみ）`swipe x1 y1 x2 y2`（戦闘中はカメラ）`screen hangar|title|deck|equip|battle|diag|settings` `settings` `stage N` `battle N [real]` `auto on|off` `stats` `perfreset` `shot` `bench [秒]` `soak 分|stop` `imu` `present full|diff|dma` `rle on [KiB]|off` `cap ms`（0=無制限）`tilt cal|sens 1-5|on|off|reset|status` `sdinfo` `sdls [dir] [-r]` `sdput path size crc32hex` `sdget path` `sdsha path` `sdrm path` `sdinit`。
返事は `OK ...` / `ERR ...` / JSON 1 行。`shot` は `SHOT 320 240 rgb565le N` + 生バイト + `SHOTEND crc32`。

## 付録: 2 回目以降の更新（ランチャーの SD 導入）
版は `ChaosHead/Version.h` の `CHAOS_VERSION` が唯一の定義（この文書の版はそれに合わせる）。`pio run -e cores3-launcher` のあと `python tools/device/publish_app.py P` で SD の `/apps/chaoshead/app.bin`・`app.json` を書き、sha256 を読み戻して照合する。その後 LAUNCHER でランチャーへ戻り、一覧から導入する。
