# M5Stack StopWatch 版（SD なし・素材は HTTP で取り寄せ）

実機での確認は未実施（ホストでのビルドと試験だけ）。実測値はこの文書に書かない。

## 構成
- env `stopwatch-launcher`（`-DCHAOS_LAUNCHER=1 -DCHAOS_STOPWATCH=1`・ESP32-S3R8・`qio_opi`）。ランチャー入り専用で自分の OTA は持たない。書き込みは esptool で決まった位置へ（`pio run -t upload` は使わない）。
- 画面: 466x466 の丸い AMOLED の中央へ 320x240 を等倍で置く（`ChaosHead/Present.h` の origin。四隅は対角 400 < 直径 466 で円に収まる）。外側は黒。転送は Full 固定（画面は PSRAM の枠＋自動転送で、DMA 二重化・差分は効かない）。タッチ座標は原点を引き、320x240 の外は無視。
- 素材の取り寄せ先は**利用者が設定しない**。ランチャーが起動の直前に書く NVS `cdenv`（`v=1`・`board`・`sd`・`net`・`id`・`abase`）に従い、SD があれば SD → net なら HTTP(S) → 無ければ基本の絵（`NO SD / NO NETWORK / BASIC ART`）。cdenv を読む所は `ChaosHead/LauncherEnv.h` の `readLauncherEnv()` 1 つだけ（のち M5BootLoader の共通部品へ差し替える）。cdenv が無いとき（古いランチャー・単体）は、CoreS3 なら SD を試し、`cdwifi`（Wi-Fi）と `cdctl`（ControlDeck の URL・鍵）があれば HTTP を試す（従来どおり）。SD の信号線（GPIO35〜37）は StopWatch では PSRAM なので、SD の無い機種では SD に絶対に触らない。
- 取り寄せ先 URL: ① 開発用の上書き（NVS `chaoshead/asset_url`・シリアルの `asseturl <url>` / `asseturl clear`・鍵は送らない）→ ② `cdenv.abase`（機器の鍵を Bearer で送る）→ ③ `cdctl/url + /api/v1/companion/device/apps/<id|chaoshead>/data`。https は自己署名を許す（ランチャーと同じ）。Wi-Fi・鍵の値はログにも画面にも出さない。

## 取り寄せの仕組み
- `runtime/HttpAssets.h`（Arduino 非依存・試験は `tests/http_assets_test.cpp`）: `HttpAssetSource`（`AssetSource` の実装）。サイズは台帳と一致必須（Content-Length 違い＝失敗）、CRC32 は `AssetCache` が確かめる。一過性の失敗は 1 回だけ再試行。つながらない・時間切れが 2 件続くと 4 秒は通信せず即 false（読み込み画面で 1 件ごとに待たされない）。404・サイズ違いは「その素材だけ」の失敗。失敗は `AssetCache` が nullptr を返し、描画は基本の絵へ落ちる（ゲームは止まらない）。
- `ChaosHead/Net.h`: Wi-Fi（NVS の `cdwifi`）と HTTPClient（HEAD/GET・keep-alive）。
- 台帳 `manifest.bin` を最初に取る（`fetchManifest`）。取れなければ `status` に理由が残り、ハンガーへ戻るたびに（10 秒以上あけて）再試行。
- 画像・効果音は従来どおり `AssetCache`（`Storage::read`）経由。物語の絵・陣営の絵・Redesign は `fileRead()`（SD でも HTTP でも同じ口）。
- 効果音（約 1.9MB）は戦闘のたびに取り直さず保持（台帳が替わったときだけ捨てる）。BGM は SD ではファイルから少しずつ、HTTP では 1 曲ずつ丸ごと PSRAM（予算 1.8MB: 戦闘曲＋ボス曲＋物語の曲 1 つ）。ボス曲は戦闘前に取る。準備に入らなかった曲は選ばれた時に 1 回だけ取りにいく。
- 先読み: 出撃時の読み込み画面で、その戦の素材（ステージ・物語・ユニット・要塞・背景・陣営の絵・効果音・BGM）を全部取る。棒は台帳から数えた計画量に対する取得量。戦闘中は `images.lock(true)` で通信しない（従来どおり）。

## 入力（タッチは CoreS3 と同じ。ボタンを足した）
黄＝A（GPIO2）・青＝B（GPIO1）。電源キーの 1 クリック＝リセット＝ランチャーへ戻る。

| 画面 | A | B | A 長押し | B 長押し |
|---|---|---|---|---|
| タイトル | 1 番目の項目 | 2 番目の項目 | 3 番目の項目 | |
| タイトルの確認 | はい | いいえ | | |
| ハンガー | 出撃 | 次の作戦 | ランチャーへ | 前の作戦 |
| 戦闘 | 選んだ枠を出撃 | 次の枠（SLOT n を表示） | 基地の特技 | オート切替 |
| 戦闘の結果 | 閉じる | 閉じる | | |
| 物語 | 次へ | スキップ | オート | |
| 航行 | スキップ | 中止 | | |
| 編成・装備・診断 | 装備: 武器切替 | 戻る | | |

## PC 側に用意するサーバーの形
`GET {base}/ChaosHead/<パス>`（`manifest.bin`・`parts/…`・`units/…`・`rigs/…`・`audio/…`・`stages/…`・`redesign/…`・`hulls/…`・`backgrounds/…` と物語の絵）を、`dist/chaoshead-cores3-sd.zip` の `ChaosHead/` の中身そのままで返す（Content-Length 必須・chunked 不可・HEAD 対応）。約 106MB・1848 ファイル。`base` は ControlDeck 経由なら `<url>/api/v1/companion/device/apps/chaoshead/data`（機器の鍵を Bearer で検証）。試しは、zip を展開したフォルダ（直下に `ChaosHead/`）で `python3 -m http.server 8791` し、機器へ `asseturl http://<PC>:8791`（試し終えたら `asseturl clear`）。

## 実機で確かめる項目
1. 起動 → ランチャーの cdenv で HTTP が選ばれ `CONNECTING ASSETS...` の後にタイトルが出る（`assetsrc` の mode=http）。
2. 丸画面の中央に 320x240 が出る・色・タッチの位置ずれ・四隅。
3. 出撃の読み込み時間（棒の進み）と PSRAM（画像予算 4MB・効果音 2MB・BGM 1.8MB が 8MB に収まるか。足りなければ BGM か画像の予算を下げる）。
4. 音（BGM のループ・ボス曲への切り替え・効果音の重なり）が StopWatch のスピーカー（ES8311）で鳴るか。
5. サーバー停止・Wi-Fi 切断で基本の絵に落ち、戻ると再試行で復帰すること。
6. ボタンの割り当て（上表）。IMU の傾き操作は未対応のまま（CoreS3 の軸前提）。
