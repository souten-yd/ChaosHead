# CoreS3 実機の受け入れ試験の手順

実測の結果はこの文書に書かない（実測は別の記録へ）。ここは手順と合否の基準だけ。ホスト道具は `tools/device/`（`~/.platformio/penv/bin/python` で実行。pyserial 入り）。
以降 `P` は `--port /dev/ttyACMx`（書く・開く前に MAC と `fuser -v` で機器と使用者を確かめる。M5BootLoader の docs/rules.md）。`C` は `python tools/device/console.py P -c`。

## 0. 守ること
- `pio run -t upload` は使わない。書き込みは esptool で ota_3（0x820000・3MB）へ firmware.bin だけ（区画表・nvs・otadata は触らない）。書く前に面を `read_flash` で控え、`firmware.bin` ≤ 0x300000 を確かめる。
- ビルド: `pio run -e cores3-launcher`。`grep -ac CDLAUNCHER-SHIM:1 .pio/build/cores3-launcher/firmware.bin` が 1 以上。
- 試験用コマンドは戦闘の結果を保存しない（練習の装備・報酬なし）。実セーブは `battle N real` と通常の操作だけが変える。

## 1. 初回書き込み・起動
手順: 面へ書く → ランチャーから起動（または otadata を向ける）→ `C ping`。
合格: `OK pong 0.3.0-dev.1`。起動のログ `ChaosHead 0.3.0-dev.1 ... PSRAM <値>` の PSRAM が 0 でない（QSPI 設定が効いている。約 8MB）。ランチャーの `slots` の `ver=` が 0.3.0-dev.1 に変わる。電源キーのリセットでランチャーへ戻る。30 秒後に戻れる印が確定する。ハンガー左上の LAUNCHER でランチャーへ戻る。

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

## 4. 64 体戦闘と最大負荷
手順: `python tools/device/bench.py P --sec 30 --json bench.json`（上限なし `--cap 0` が既定）。比較は `--matrix`（full/diff/dma × RLE）。
合格の見方: `units` が 60 前後（陣営ごと 30 の上限）に達する、`interval_ms` の p95・p99・max、区間（update/draw/push/sd/audio）、`battle_image_sd_reads` が 0、`blocked_image_reads` が 0。30 FPS 相当は `cap 33` で avg 33 ms・p99 が許容内か（許容は別途決める）。`present_stats` で転送量、`rle` で hit 率。

## 5. BGM と効果音の同時再生
手順: `C "battle 1"` のあと `C "auto on"`、60 秒。`C stats`。
合格: `audio_gaps` が増え続けない、`audio_errors`=0、BGM が途切れず効果音が重なる（耳で確認）。boss 面（ボスが出る面）でも同じ。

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
`ping` `help` `tap x y` `hold x y ms`（押下のみ）`swipe x1 y1 x2 y2`（戦闘中はカメラ）`screen hangar|title|deck|equip|battle|diag|settings` `settings` `stage N` `battle N [real]` `auto on|off` `stats` `perfreset` `shot` `bench [秒]` `soak 分|stop` `imu` `present full|diff|dma` `rle on [KiB]|off` `cap ms`（0=無制限）`tilt cal|sens 1-5|on|off|reset|status` `sdinfo` `sdls [dir] [-r]` `sdput path size crc32hex` `sdget path` `sdsha path` `sdrm path` `sdinit`。
返事は `OK ...` / `ERR ...` / JSON 1 行。`shot` は `SHOT 320 240 rgb565le N` + 生バイト + `SHOTEND crc32`。

## 付録: 2 回目以降の更新（ランチャーの SD 導入）
版は `ChaosHead/Version.h` の `CHAOS_VERSION` が唯一の定義（この文書の版はそれに合わせる）。`pio run -e cores3-launcher` のあと `python tools/device/publish_app.py P` で SD の `/apps/chaoshead/app.bin`・`app.json` を書き、sha256 を読み戻して照合する。その後 LAUNCHER でランチャーへ戻り、一覧から導入する。
