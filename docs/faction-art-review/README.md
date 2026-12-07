# Faction Rig アートレビュー

基準コミットは `8dedb53d06a1723264f0fb249f13a88ea1a918b9`。アビス3体とスウォーム2体の Phase 1 試作です。全12勢力の代表24体、全機体の品質審査、実機計測は未達です。試作版の目視では装甲、膜、発光器官の構造が読み取れるようになりました。実寸で暗部に埋もれる細節と、バティ・ヴェールの翼付け根の合わせ込みが残っています。

## 件数

| 区分 | 対象 | 試作反映 | 残数 |
|---|---:|---:|---:|
| 本編 Faction Rig | 182 | 5 | 177 |
| 試験場専用 | 101 | 0 | 101 |
| 本編の共通 Rig または Arc Index | 318 | 0 | 318体の品質監査が残る |
| Codex の作画と CHARON | 64 | 0 | 64件の既存素材を維持 |

本編500体の Original 素材を維持しています。Codex の63件は同じ機体スロットを置換し得る作画・拠点で、CHARON は専用の物語ボスです。[棚卸し CSV](inventory.csv)では本編と別区分に記載しています。描画の中で定義される一部の関節数は未計数です。

## 品質基準

| ID | ファイル | 観察点 |
|---|---|---|
| `ally-00` | `assets/chaoshead-sprites/sprites/ally/00.png` | 小寸法でも立脚と前腕が別の塊に見え、センサーが識別できる |
| `ally-99` | `assets/chaoshead-sprites/sprites/ally/99.png` | 装甲・駆動部・光源を異なる明度面に分けている |
| `enemy-00` | `assets/chaoshead-sprites/sprites/enemy/00.png` | 暗い機影でも脚の曲がりと前方センサーが分かる |
| `enemy-iron-00` | `assets/expansion/enemy-iron/sprites/00.png` | オレンジの面光と暗い重機フレームの質感差が明確 |
| `enemy-abyss-00` | `assets/expansion/enemy-abyss/sprites/00.png` | 発光器官と触手で種族と進行方向を識別できる |
| `wildlife-00` | `assets/expansion/wildlife/sprites/00.png` | 脚の長さ、顎、尾と、骨格・筋肉のつながりが読める |
| `abyss-skateguard` | `design/redesign/roster/sprites/abyss-skateguard.png` | 層状の外殻、鰭の薄さ、内部の機械密度を面で描き分ける |
| `ally-prism-00` | `design/redesign/roster/rigs/prism-arcindex/source.png` | 光学ユニットの分離と光の向き。動作中も主要パーツの配置を追える |

同じ背景と倍率で、シルエット、主光と接触影、装甲・内部構造・光源の重なり、素材と種族の違いを比較します。実寸で役割と向きが読め、動作中に関節の隙間、質感の飛びや攻撃起点のずれがないことを確認条件とします。[参照画像](references.png)

## アビスの試作

| 本編 ID | 試験場 ID | 作画 |
|---|---|---|
| `enemy-abyss-00` | `abyss-vent` | 六腕の紫色の装甲、取水口、黄緑色の内部光 |
| `enemy-abyss-01` | `abyss-siphon` | 低い積層外殻、圧力弁、尾の露出した配管 |
| `enemy-abyss-18` | `abyss-bathy` | マゼンタの殻、金色の発光器官、透けた膜の筋 |

完成デザインを画像生成し、母体と柔軟部のPNGに分けました。柔軟部の各断面を既存の背骨に追従させ、末端座標と攻撃モーションを維持しています。CoreS3は同じ描画をRGB565に変換して事前生成します。320×240の比較で暗部が沈んだため、アルファとパーツの形状を維持したまま中間調を持ち上げて再生成しました。共通Rigの `preview/poses.html` は元の素材を表示します。

[完成デザイン](abyss-concept.png) · [試験場 Before/After・分解](abyss-comparison.png) · [CoreS3 実寸 Before/After](abyss-cores3-comparison.png) · [Original・Codexとの横並び](abyss-reference-comparison.png) · [CoreS3 35ポーズ](abyss-cores3-poses.png) · [Original 500体のコンタクトシート](original/) · [種族別試験場283体のコンタクトシート](lab/)

[ブラウザ演習の戦闘画面](abyss-browser-training.png)は本編の作戦5で撮影しました。[320×240 比較画面](abyss-cores3-320x240.png)はSD背景と実際のRGB565データを画素等倍で合成したホスト画像です。

## スウォームの試作

| 本編 ID | 試験場 ID | 作画 |
|---|---|---|
| `enemy-swarm-01` | `swarm-stitch` | 細い補修機、補強材、回転軸と工具接続口 |
| `enemy-swarm-20` | `swarm-lantern` | 幅広い外殻、誘導灯、シリンダー付きの支持部 |

各機の位置と回転には既存の編隊運動を使い、左右のパーツを既存の回転中心で動かします。CoreS3では全35ポーズが72×56内に収まるように両編隊を事前生成し、外周画素を確認しています。ランタンは編隊全体を収めると1機あたりの画素が少なく、支持部の判別は引き続き目視確認の対象です。

[完成デザイン](swarm-concept.png) · [試験場 Before/After・分解](swarm-comparison.png) · [CoreS3実寸 Before/After](swarm-cores3-comparison.png) · [CoreS3 35ポーズ](swarm-cores3-poses.png)

[本編ステージ6のステッチ](swarm-browser-stitch.png)と[本編ステージ34のキャリア・ランタン](swarm-browser-lantern.png)は、ホストのブラウザで演習モードから撮影しました。同じ2編隊を100画面描いて画素を読み戻した試験では、5回の中央値は変更前199.7 ms、変更後214.5 msでした。ファームウェアのコンパイルと並行した計測で、各回にばらつきがあります。[計測値](swarm-browser-bench.json)

## Phase 1 の代表候補

| 勢力 | 試験場 ID | 動作の比較点 |
|---|---|---|
| オービット | `orbit-keel` / `orbit-switchyard` | 浮遊 / 四脚 |
| アビス | `abyss-siphon` / `abyss-bathy` | 屈曲遊泳 / 膜推進 |
| クリスタル | `crystal-palimpsest` / `crystal-moirage` | 結晶脚・交互歩行 / 分離式浮遊 |
| アイアン | `iron-gauge` / `iron-reclaimer` | 左右独立履帯 / 四脚・油圧伸縮 |
| スウォーム | `swarm-stitch` / `swarm-lantern` | 三機編隊・狭所飛行 / 着地と浮遊の交替 |
| ヌル | `null-offset` / `null-sluice` | 座標跳躍 / 隔壁式スライド |
| ヴァーダント | `verdant-samara` / `verdant-stolon` | 種翼滑空 / 匍匐・伸縮 |
| プリズム | `prism-heliograph` / `prism-collimator` | 反射翼飛行 / 旋回鏡筒・単輪 |
| ハイブリッド | `hybrid-tendon` / `hybrid-plume` | 弾性跳躍 / 膜翼滑空 |
| 原生生物 | `wildlife-flintback` / `wildlife-driftbell` | 六脚・甲殻巻き / 気嚢浮遊・噴気 |
| 人類連合 | `ally-mule` / `ally-courier` | 車輪・伸縮脚 / 傾転ローター・空中停止 |
| 敵対人類軍 | `army-checkpoint` / `army-shunt` | 二足・前面遮蔽 / 単軌条・砲架旋回 |

ヴェント・カテドラルを六腕・反動浮上の追加試作として扱います。代表候補のうちアビスとスウォームの各2体が試作済みです。

## 再生成

```sh
python tools/build_faction_parts.py
python tools/build_browser_game.py
python tools/build_combat_preview.py
node tools/build_faction_cores3.cjs --only-art
node tools/verify_faction_parts.cjs
python tools/make_assets.py .runtime/sd
python tools/build_playable_packs.py
python -m unittest discover -s tests -p test_dist.py
```

既存のFactionArtは全体で182件です。試作累計は5件です。今回、スウォーム2件の画像を更新しました。1体282,240 bytes、最大9体の画素データは2,540,160 bytesです。35ポーズ、72×56、透過キー `0xf81f`、既存のCRC検証とステージ事前読み込みを使います。これらは資料と生成ファイルからの確認値です。既存のHTTP用楽曲上限は1,843,200 bytes、音声出力3バッファは24,576 bytes、物語アート枠は1,572,864 bytesです。各上限を足した値は実使用量を表しません。[RGB565比較値](atlas-metrics.json)のラン数は同色連続区間の数です。この経路は非圧縮RGB565を使用します。CoreS3実機でのFPS、PSRAM実測、BGM・SFX・物語との同時使用、戦闘中のSD読み込み回数の計測は未実施です。


ホストのheadless Chromiumで、3体の描画を100画面繰り返して画素を読み戻した場合、5回の中央値は変更前506.8 ms、変更後693.4 msでした。ファームウェアのコンパイルと並行した計測です。ブラウザのFPSとCoreS3のFPSはこの計測の対象外です。[ホスト計測値](browser-bench.json)
