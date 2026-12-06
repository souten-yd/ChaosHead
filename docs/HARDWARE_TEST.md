# CoreS3 実機の受け入れ試験の手順

実測の結果はこの文書に書かない（実測は別の記録へ）。ここは手順と合否の基準だけ。ホスト道具は `tools/device/`（`~/.platformio/penv/bin/python` で実行。pyserial 入り）。
以降 `P` は `--port /dev/ttyACMx`（書く・開く前に MAC と `fuser -v` で機器と使用者を確かめる。M5BootLoader の docs/rules.md）。`C` は `python tools/device/console.py P -c`。

## 0. 守ること
- `pio run -t upload` は使わない。書き込みは esptool で ota_3（0x820000・3MB）へ firmware.bin だけ（区画表・nvs・otadata は触らない）。書く前に面を `read_flash` で控え、`firmware.bin` ≤ 0x300000 を確かめる。
- ビルド: `pio run -e cores3-launcher`。`grep -ac CDLAUNCHER-SHIM:1 .pio/build/cores3-launcher/firmware.bin` が 1 以上。
- 試験用コマンドは戦闘の結果を保存しない（練習の装備・報酬なし）。実セーブは `battle N real` と通常の操作だけが変える。

## 1. 初回書き込み・起動
手順: 面へ書く → ランチャーから起動（または otadata を向ける）→ `C ping`。
合格: `OK pong 0.2.0`。起動のログ `ChaosHead 0.2.0 ... PSRAM <値>` の PSRAM が 0 でない（QSPI 設定が効いている。約 8MB）。ランチャーの `slots` の `ver=` が 0.2.0 に変わる。電源キーのリセットでランチャーへ戻る。30 秒後に戻れる印が確定する。ハンガー左上の LAUNCHER でランチャーへ戻る。

## 2. SD 素材のロード
手順: `C sdinfo`、`python tools/device/sdsync.py P --src <.runtime/sd>`（差分のみ。`--verify` で全件照合）、`C sdinit`。
合格: `mounted:1, manifest:1`、status が `SD ASSETS READY`。再実行で「送る 0」。ステージを開始して `stats` の `blocked_image_reads` が増えない。

## 3. タッチと IMU
手順: 実機を指で操作。`C "tap 160 55"`（BATTLE）等でも同じ。`C imu` を静止・傾けて 2 回。DIAG 画面の TILT CAL / SENS / ON-OFF。戦闘中に左右へドラッグしてカメラが動く。
合格: タップで画面遷移、`imu` の accel が傾きで変わる、CAL 後の静止で `camera_delta`=0、SENS が 5 段で効き、OFF で傾きが効かない。再起動後も設定が残る（`C "tilt status"`）。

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
`ping` `help` `tap x y` `hold x y ms`（押下のみ）`swipe x1 y1 x2 y2`（戦闘中はカメラ）`screen hangar|deck|equip|battle|diag` `stage N` `battle N [real]` `auto on|off` `stats` `perfreset` `shot` `bench [秒]` `soak 分|stop` `imu` `present full|diff|dma` `rle on [KiB]|off` `cap ms`（0=無制限）`tilt cal|sens 1-5|on|off|reset|status` `sdinfo` `sdls [dir] [-r]` `sdput path size crc32hex` `sdget path` `sdsha path` `sdrm path` `sdinit`。
返事は `OK ...` / `ERR ...` / JSON 1 行。`shot` は `SHOT 320 240 rgb565le N` + 生バイト + `SHOTEND crc32`。

## 付録: 2 回目以降の更新（ランチャーの SD 導入）
版は `ChaosHead/Version.h` の `CHAOS_VERSION` が唯一の定義（この文書の版はそれに合わせる）。`pio run -e cores3-launcher` のあと `python tools/device/publish_app.py P` で SD の `/apps/chaoshead/app.bin`・`app.json` を書き、sha256 を読み戻して照合する。その後 LAUNCHER でランチャーへ戻り、一覧から導入する。

## 保存済み実測の厳密な 30 FPS 判定

`python3 tools/device/check_fps.py capture.json --output report.json` は機器を開かず、保存済み `bench.py` JSON（比較行列を含む）または bridge ログの統計を検査する。既定は **30 秒以上・最大同時 60 体以上・音声有効**で、平均 30 FPS 以上に加え、interval の p95・p99 と work の p99 が 33.333 ms 以下であることを要求する。画像 SD 読み込み・拒否・音声エラー・音声バッファ不足は 0、RAM の観測値は正でなければならない。未記録の必須項目、NaN、統計なし、短時間やミュートの測定は合格にしない。失敗時の終了コードは 1。

これは厳しい検証用の基準であり、利用者がフレーム落ちの許容を決めたという意味ではない。`--target`・`--seconds`・`--units` を変更した場合は、その値がレポートにも残る。入力の SHA256 も保存する。テスト用に値を緩めた結果を 30 FPS 達成の根拠にしてはならない。

合格は保存されたシナリオにのみ適用する。ファームウェアの照合、実機の識別、描画の正しさ、耳での音質確認、長時間連続動作、全ステージを検証したことにはならない。p95・p99 はファームウェアの直近履歴であり、長時間全体の分位数とは限らない。カウンターは測定前にリセットし、結果にはファームウェア・モード・ステージ・音声設定を併記する。

`evidence/device/fps-gate-baseline.json` は以前の `bench-matrix.json` に対する不合格の記録であり、最新ファームウェアの評価ではない。
