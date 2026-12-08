# 絵の組（art set）

機体・要塞・背景・武器の絵を「名前の付いた組」として置き、**コードを変えずに**差し替えるための場所です。
既定は `original`（`assets/chaoshead-sprites`・`assets/expansion` ほか、元の絵）です。元の絵は一切書き換えません。

## 組の選び方

`CHAOSHEAD_ART=<名前>` を付けて作り直します。

| 名前 | 読む場所 |
|---|---|
| `original`（未指定も同じ） | 元の絵。今までと同じ出力 |
| `redesign` | `assets/redesign/manifest.json`（互換のための従来の置き場。`assets/art-sets/redesign/` があればそちらを優先） |
| その他 `<名前>` | `assets/art-sets/<名前>/manifest.json` |

- 名前に使える文字は英数字と `.` `_` `-`（先頭は英数字）。
- 知らない名前（manifest が無い）は**エラーで止まります**。黙って `original` に戻ることはありません。

## 新しい組の置き方

`assets/art-sets/<名前>/` に次を置きます。パスはすべて **この組のフォルダ（`manifest.json` のあるフォルダ）が基準**です。

```
assets/art-sets/<名前>/
  manifest.json
  sprites/<faction>/NN.png            384x48・8コマ（元と同じ）
  sd/ChaosHead/units/<faction>/NN.rgb 48x48x8・RGB565 LE・透過は 0xf81f（36864 バイト）
  rigs/<faction>/NN.json              関節の部品（任意。下記）
  fortresses/<key>/hull.png|hull.rgb  scenery を使うとき
  backgrounds/<0-3>.rgb               640x132 の背景（scenery）
  modular/rgb/bases/<part>.rgb        要塞の部品（scenery）
  modular/weapons-parts.json, modular/rgb/weapons/<key>.rgb   武器（weapons を使うとき）
```

### manifest.json のキー

- `units`: 配列。この組が差し替える機体だけを書く（書かない機体は元の絵のまま）。各要素:
  - `key`（例 `ally-00`・`enemy-12`・`hybrid-03`）, `faction`, `id`, `width`/`height`/`frames`（48/48/8）
  - `sheet`: PNG（`sprites/...`）、`rgb`: SD 用 RGB565（`sd/...`）、`sha256`: `rgb` の SHA-256（`verify_runtime_assets.py` が照合する）
  - `rig`（任意）: 関節の部品と接続点の JSON。**書けばその機体はこの rig で動く**。書かなければ元の輪郭から求める rig を使う（部品なし）。
- `scenery`: あれば要塞の船体 10 種（`hulls`・各 `key`/`sheet`/`rgb`/`sha256`）、部品 `baseParts`、背景 4 枚 `backgrounds` をこの組から読む。無ければ元の絵。**全部そろえて置く**（一部だけの差し替えは不可）。
- `weapons`: 真偽（truthy）なら武器の部品の絵と `modular/weapons-parts.json` をこの組から読む。
- `version`・`format`: 説明用。

形は `assets/redesign/manifest.json` と同じです。迷ったらそれを手本にしてください（`tools/build_redesign.py` が書き出します）。

## 作り直しの手順

```sh
CHAOSHEAD_ART=<名前> sh tools/rebuild_art.sh                  # 目録・rig・SD・wasm・ブラウザ版を作り直し、各検証を走らせる
CHAOSHEAD_ART=<名前> python3 tools/build_playable_packs.py    # 配布の包みを作る（同じ名前で）
python3 tests/test_dist.py   # 包みの試験（art-set.json が組の名前と一致すること）
python3 tests/test_art_sets.py
```

`rebuild_art.sh` は `original`・`redesign` のときだけ `build_redesign.py`（絵を描き直す）を走らせます。名前付きの組は「置いてあるもの」をそのまま使います。

## どの組で作ったかの記録

`tools/rebuild_art.sh` が `.runtime/art-set.json` を書き、`tools/build_playable_packs.py` がそれをブラウザ版 ZIP の `art-set.json` と SD ZIP の `ChaosHead/art-set.json` に入れます。

```json
{"name": "<名前>", "manifest": "assets/art-sets/<名前>/manifest.json", "sha256": "<manifest の SHA-256>"}
```

`original` は `manifest` と `sha256` が `null` です。SD を別の組で作ったまま包もうとすると包みの段で止まります。
