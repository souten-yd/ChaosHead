# 機種の作り分けの設計（共通の素材・機種の口・画面の分け方）

2026-12-08 利用者「共通リソースと StopWatch、M5CoreS3 向けの固有ドライバや UI などを定義設計することで、リソース変更に柔軟に対応できないか」→ この設計で進めることになった（同日「よい」）。

目的: 素材の種類を足す・差し替える・機種を足すときに、触る場所を決まった所だけにする。決まり（戦闘・物語・進行）は今までどおり 1 つで、ホストで試験できるままにする。

## 1. 今の作り（2026-12-08）
- 決まりは `runtime/` で共通（CoreS3・StopWatch・ブラウザの WebAssembly）。素材の取り寄せは `AssetSource`（`runtime/AssetCache.h`）の口の下に SD と HTTP（`runtime/HttpAssets.h`）がある。ここは良い形なので広げる。
- 機種の違いは `ChaosHead/RuntimeApp.cpp`（889 行）に `#ifdef CHAOS_STOPWATCH` が 23 か所（輪の画面・振動・読み込みの画面・診断・シリアルの命令・入力・転送の方式）。音（`AudioBank.h`）・保存・画面（`Ui.h` と `RoundUi.h`／`RingHud.h`）も機種ごとの直書き。
- 素材の目録は種類ごとに別（`manifest.bin`・`assets/audio/v2/manifest.json`・物語の `scenes.json` など）。同じ素材の「機種ごとの型」を表す場所が無い。

## 2. 3 つの層

```
 ┌───────────── 決まり（runtime/・Arduino 非依存・ホストで試験）─────────────┐
 │ 戦闘 Combat / 物語 Dialogue・Story* / 進行 Progression / 声の決まり Voice │
 │ 画面の中身（ScreenModel: 何を出すか・押せる所の意味）                     │
 └──────────────▲───────────────────────────────▲─────────────┘
                │ 口（interface）                │ 論理の名前で素材を引く
 ┌──────────────┴──────────┐   ┌───────────────┴──────────────┐
 │ 機種の口（Platform）       │   │ 素材の目録（Resource catalog）   │
 │ Display・Input・AudioOut・ │   │ 名前 → 機種の型ごとの実体        │
 │ AssetSource・Store・Power・│   │ （1 つの元から作り分ける）       │
 │ Haptics・Imu + 性能表      │   └──────────────────────────────┘
 └──────────────▲──────────┘
                │ 実装は機種ごとのファイル（選ぶのは 1 か所）
   CoreS3（320x240・SD・スピーカー） / StopWatch（466 丸・SD なし・振動） / ブラウザ（JS 側）
```

### 2.1 素材の目録（共通）
- 素材は**論理の名前**で持つ: 種類（kind）＋名前。例 `voice:chapter06/53/before/0`・`bgm:<勢力>/<役割>`・`sfx:<key>`・`img:unit/<id>`。
- 元は 1 つ（例: 声は `voice-full/main` の ok の wav、効果音は v2 の選んだ方）。**機種の型（variant）**ごとに道具で作り分ける。

  | 型 | 使う機種 | 例 |
  |---|---|---|
  | `web` | ブラウザ | 声・効果音・BGM は Ogg（声は Opus モノラル） |
  | `pcm16k` | CoreS3・StopWatch | 16 kHz・モノラル・16 bit WAV（小さなスピーカー向けの加工） |
  | `rgb565` | CoreS3・StopWatch | 絵（今の `.chr`・RGB565） |

- 目録は「名前 → 型ごとの実体（置き場・大きさ・CRC）」。機器は自分の型の行だけを持つ（`manifest.bin` の記録に種類を足す形で広げる。新しい目録の形式は作らない）。
- 素材を差し替える・増やすときは、元を替えて道具を回すだけ。コードは変えない。種類を足すときだけ、決まり側に「その種類をどう使うか」を 1 つ足す。

### 2.2 機種の口（ドライバ）
`runtime/Platform.h`（Arduino 非依存）に小さな口を並べる。実装は `ChaosHead/platform/<機種>/` に置き、選ぶのは `ChaosHead/platform/Select.h` の 1 か所だけ（`CHAOS_STOPWATCH` を見るのはここと各実装の中だけ）。

| 口 | 役目 | CoreS3 | StopWatch |
|---|---|---|---|
| `Caps`（性能表） | 画面の大きさ・形、SD の有無、PSRAM、音・絵の予算、振動の有無、転送の方式 | 320x240・SD・8MB | 466 丸・SD なし・8MB・振動 |
| `AssetSource` | 素材の取り寄せ（今の口のまま） | SD | HTTP（cdenv） |
| `AudioOut` | 効果音・BGM・声の出口（声は流しながら・BGM を下げる） | SD から流す | HTTP から取って流す |
| `Input` | タッチ・ボタン・傾きを「意味のある操作」（次・戻る・出撃・回す…）に直す | タッチの帯・電源キー | 輪のなぞり・A/B・長押し |
| `Haptics` | 振動の型 | 無し（何もしない実装） | `ring::Haptics` |
| `Store` | 設定・セーブ（NVS の名前空間） | 同じ | 同じ |
| `Display` | 絵の元（canvas）を画面へ送る方式 | `Presenter`（差分・DMA） | Full 固定＋輪の小さな四角 |

- 予算（BGM を PSRAM に何曲置くか・先読みの量）は `Caps` を見て決め、機種名で分けない。
- 新しい機種は「`Caps`・口の実装・見た目（2.3）」の 3 つで足せることを目標にする。

### 2.3 画面: 中身と見た目を分ける
- **中身（ScreenModel）**は共通: 今の画面、出す文字・数字・絵の名前、押せる所の「意味」（例: 出撃・作戦を次へ）。決まりと同じくホストで試験する。
- **見た目（View）**は機種ごと: CoreS3 は四角の 320x240（`Ui.h` ほか）、StopWatch は丸と輪（`RoundUi.h`・`RingHud.h`）。View は中身を読んで描き、押された場所を「意味」に直して返すだけ。
- 戦場・要塞・会話の絵は、今どおり canvas（絵の元）に共通で描き、送り方だけ機種で変える。

## 3. 決まり（これから足すコードに当てる）
1. `RuntimeApp.cpp` に `#ifdef CHAOS_STOPWATCH` を**増やさない**。機種の違いは口の実装か `Caps` の値で表す。
2. 新しい素材の種類は、目録の種類＋型を足し、元から作り分ける道具を `tools/` に置く。機器ごとに別の素材の道を作らない（`AssetSource` を通す）。
3. 決まり・中身・目録の読み込みは `runtime/` に置いてホストで試験する。機種の実装は薄く保つ。
4. 機種の口を足す・変えるときは、両機種のビルド（`cores3-launcher`・`stopwatch-launcher`）とホストの試験を通す。像の大きさは面に収まること（CoreS3 は今の ota_3 が 1344K）。

## 4. 移し方（少しずつ・各段で両機種のビルドと試験を通す）
| 段 | 中身 | 移す `#ifdef` の例 |
|---|---|---|
| 0 | この文書。声の組み込み（ブランチ voice-device）を最初の例にする: 声の決まりは `runtime/`、出口は `AudioOut`、行→声は目録の `voice` 種類 | （新しく増やさない） |
| 1 | `runtime/Platform.h` と `Caps`・`Select.h` を作る。`Board.h` の IMU の向き・`Perf.h` の値を `Caps` へ | 転送の方式（797）・初期化（786） |
| 2 | 音: `AudioBank.h` を `AudioOut` の実装へ（SD 流し／HTTP 丸ごと）。BGM の予算を `Caps` から | （AudioBank 内） |
| 3 | 素材: `LauncherEnv.h`・`SdRemote.h`・`HttpAssets` の選び方を `Select.h` へ | 読み込みの画面（122・803） |
| 4 | 入力と振動: `Input`・`Haptics` の口。輪のなぞり・A/B・長押しを「意味」へ | 振動（221・813）・入力（819・822）・シリアル `haptic`（555） |
| 5 | 画面: 中身と見た目に分ける。輪と丸の画面を StopWatch の View へ | 輪の画面（61・278・301・341・567・836・870・884） |
| 6 | 診断: 機種の統計は口が自分で出す | 434・500 |

各段は 1 つの PR。段の終わりに `#ifdef CHAOS_STOPWATCH` の数（今 23）を数えて PR に書く。実機の確認は `docs/HARDWARE_TEST.md`・`docs/STOPWATCH.md` の手順で両機種。
