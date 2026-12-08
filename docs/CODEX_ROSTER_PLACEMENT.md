# Codex の絵の戦場への配置（codex-mechanics）

Codex が描いた機体・生物・要塞・ボスの絵（`design/redesign/roster/`、static-prototype）を、どの作戦のどの役で出すかの表。正本は `story/roster_placement.json`、読み込みは `tools/codex_roster.py`（`tools/build_browser_game.py` が `DATA.codexRoster` に入れる）、描画は `game/app.js` の `drawCodexUnit`・`drawCodexBase`。

- **見た目だけ**を替える。強さ・動き・当たり・出す順は元の機体のまま（C++ の核は同じ）。CoreS3 は出撃前に該当ステージのRGB565素材を読み込み、素材が利用できない場合は既存の絵で描画する。
- 役: **大ボス**＝その作戦の大型機（bossPercent のある作戦）、**拠点**＝敵の基地、**雑魚**＝敵の編成の 1 種類。中ボスの絵を雑魚に使うときは一回り大きく描く（`large`）。
- 絵は縁の透明を切り落とし、役の大きさ（`sizes`）に合わせて縮め、PC の 2 倍の画素で WebP にして index.html に入れる（約 0.6 MB。ブラウザ版 ZIP の 95 MB の上限のため）。
- 物語での紹介（初登場の名・正体・弱点）は `story/rewrite/chapterNN.json` の同じ作戦に足した。足した台詞の key は `docs/VOICE_REGEN_codex-mechanics.json`。
- 画面の確かめ: `node tools/verify_codex_roster.cjs [作戦…]` が各作戦を AUTO で進めて撮る（`story/evidence/codex-roster/`）。

| 作戦 | 章・題 | 敵 | 地形 | 役 | Codex の絵 | 元の機体 |
|---|---|---|---|---|---|---|
| 5 | 1 章「沈んだ街の上で」 | enemy-abyss | 街 | 大ボス | スケート・ガード（`abyss-skateguard`） | 作戦の大型機 |
| 8 | 1 章「善意の配給表」 | human-enemy | 火山 | 拠点 | マイルゲート（`human-milegate`） | 敵の基地 |
| 8 | 1 章「善意の配給表」 | human-enemy | 火山 | 雑魚 | リード・ランナー（`human-reedrunner`） | `enemy-24` |
| 9 | 1 章「地図にない水脈」 | wildlife | 街 | 雑魚 | アシバネ（`wildlife-reedstrider`） | `wildlife-08` |
| 13 | 2 章「城門の外」 | enemy-swarm | 街 | 拠点 | ネスト・キャラバン（`swarm-nestcaravan`） | 敵の基地 |
| 13 | 2 章「城門の外」 | enemy-swarm | 街 | 雑魚 | リフト・メイソン（`swarm-liftmason`） | `enemy-swarm-07` |
| 15 | 2 章「将軍の冬」 | human-enemy | 雪 | 大ボス | ホイール・ベイリフ（`human-wheelbailiff`） | 作戦の大型機 |
| 16 | 2 章「獣道の停戦」 | wildlife | 火山 | 雑魚 | イワスキ（`wildlife-stoneshovel`） | `wildlife-17` |
| 17 | 2 章「鋳造市」 | enemy-iron | 街 | 拠点 | シザー・スパン（`iron-scissorspan`） | 敵の基地 |
| 17 | 2 章「鋳造市」 | enemy-iron | 街 | 雑魚 | ヒンジ・ブルワーク（`iron-hingebulwark`） | `enemy-iron-10` |
| 20 | 2 章「鉄と血の停戦」 | enemy-swarm | 火山 | 大ボス | スカーレット・アービター（`swarm-scarletarbiter`） | 作戦の大型機 |
| 20 | 2 章「鉄と血の停戦」 | enemy-swarm | 火山 | 雑魚 | ジャイロ・マンティス（`swarm-gyromantis`） | `enemy-swarm-08` |
| 23 | 3 章「警報は歌に似ていた」 | wildlife | 雪 | 雑魚 | クリフパッド（`wildlife-cliffpad`） | `wildlife-26` |
| 23 | 3 章「警報は歌に似ていた」 | wildlife | 雪 | 雑魚 | キャノピー・ヒンジ（`verdant-canopyhinge`） | `wildlife-27` |
| 25 | 3 章「根の分かれ道」 | enemy-crystal | 街 | 大ボス | クレセント・キーパー（`crystal-crescentkeeper`） | 作戦の大型機 |
| 30 | 3 章「森は侵略していなかった」 | wildlife | 砂漠 | 大ボス | クランプ・シケット（`verdant-clampthicket`） | 作戦の大型機 |
| 31 | 4 章「光の国境」 | enemy-iron | 雪 | 拠点 | グラス・ハーバー（`prism-glassharbor`） | 敵の基地 |
| 31 | 4 章「光の国境」 | enemy-iron | 雪 | 雑魚 | フォーク・センチネル（`prism-forksentinel`） | `enemy-iron-21` |
| 35 | 4 章「十九秒後の「はい」」 | enemy-null | 雪 | 大ボス | シャード・レジャー（`null-shardledger`） | 作戦の大型機 |
| 37 | 4 章「光る獣の群れ」 | wildlife | 街 | 雑魚 | エコーウィーバー（`wildlife-echoweaver`） | `wildlife-22` |
| 40 | 4 章「帰還命令は誰のために」 | enemy-abyss | 火山 | 拠点 | ジャイロ・バスティオン（`abyss-gyrobastion`） | 敵の基地 |
| 40 | 4 章「帰還命令は誰のために」 | enemy-abyss | 火山 | 雑魚 | タイド・マントル（`abyss-tidemantle`） | `enemy-abyss-14` |
| 42 | 5 章「光は遅れて届く」 | enemy-null | 砂漠 | 拠点 | サイレント・ブリッジ（`null-silentbridge`） | 敵の基地 |
| 42 | 5 章「光は遅れて届く」 | enemy-null | 砂漠 | 雑魚 | パララックス（`null-parallax`） | `enemy-null-18` |
| 44 | 5 章「空気を育てる床」 | wildlife | 火山 | 雑魚 | リードパウチ（`wildlife-reedpouch`） | `wildlife-28` |
| 44 | 5 章「空気を育てる床」 | wildlife | 火山 | 雑魚 | マーシュ・スティルト（`wildlife-marshstilt`） | `wildlife-32` |
| 45 | 5 章「同じ席で異議を」 | enemy-iron | 街 | 大ボス | アンヴィル・ウォーデン（`iron-anvilwarden`） | 作戦の大型機 |
| 45 | 5 章「同じ席で異議を」 | enemy-iron | 街 | 拠点 | ファウンドリー・アーク（`iron-foundryark`） | 敵の基地 |
| 45 | 5 章「同じ席で異議を」 | enemy-iron | 街 | 雑魚 | タルス・リガー（`iron-talusrigger`） | `enemy-iron-15` |
| 46 | 5 章「三つの時計」 | enemy-crystal | 砂漠 | 雑魚 | プラム・トライアド（`crystal-plumbtriad`） | `enemy-crystal-14` |
| 50 | 5 章「灯を返す港」 | human-enemy | 砂漠 | 大ボス | メリディアン・リング（`human-meridianring`） | 作戦の大型機 |
| 50 | 5 章「灯を返す港」 | human-enemy | 砂漠 | 雑魚 | リング・コードン（`orbit-ringcordon`） | `enemy-59` |
| 50 | 5 章「灯を返す港」 | human-enemy | 砂漠 | 雑魚 | マンタ・スカウト（`orbit-mantascout`） | `enemy-66` |
| 51 | 6 章「眠れない船の灯」 | wildlife | 雪 | 雑魚 | アーチ・ポーター（`hybrid-archesporter`） | `wildlife-29` |
| 51 | 6 章「眠れない船の灯」 | wildlife | 雪 | 雑魚 | シルト・ピストン（`hybrid-siltpiston`） | `wildlife-32` |
| 51 | 6 章「眠れない船の灯」 | wildlife | 雪 | 雑魚 | バロウ・テンダー（`hybrid-burrowtender`） | `wildlife-23` |
| 55 | 6 章「兄弟の呼出音」 | enemy-swarm | 雪 | 大ボス | ウィング・クワイア（`swarm-wingchoir`） | 作戦の大型機 |
| 57 | 6 章「白い棟」 | human-enemy | 街 | 拠点 | ボーン・ケージ（`hybrid-bonecage`） | 敵の基地 |
| 58 | 6 章「借りた拍子」 | wildlife | 砂漠 | 雑魚 | シーム・サーペント（`hybrid-seamserpent`） | `wildlife-24` |
| 58 | 6 章「借りた拍子」 | wildlife | 砂漠 | 雑魚 | スパン・ストーカー（`hybrid-spanstalker`） | `wildlife-38` |
| 58 | 6 章「借りた拍子」 | wildlife | 砂漠 | 雑魚 | スパイン・クーリエ（`hybrid-spinecourier`） | `wildlife-33` |
| 60 | 6 章「選び直せる記録」 | enemy-crystal | 火山 | 大ボス | トライピラー（`crystal-tripillar`） | 作戦の大型機 |
| 61 | 7 章「海が天井になる」 | enemy-abyss | 街 | 雑魚 | コイル・ウィスプ（`abyss-coilwisp`） | `enemy-abyss-17` |
| 61 | 7 章「海が天井になる」 | enemy-abyss | 街 | 雑魚 | アンバー・ネトル（`abyss-ambernettle`） | `enemy-abyss-19` |
| 61 | 7 章「海が天井になる」 | enemy-abyss | 街 | 雑魚 | テール・シャント（`abyss-tailshunt`） | `enemy-abyss-27` |
| 64 | 7 章「値札の裏の名」 | human-enemy | 火山 | 拠点 | デューン・フェリー（`human-duneferry`） | 敵の基地 |
| 64 | 7 章「値札の裏の名」 | human-enemy | 火山 | 雑魚 | リード・ランナー（`human-reedrunner`） | `enemy-47` |
| 65 | 7 章「沈んだ窓口」 | wildlife | 街 | 大ボス | プレッシャー・ベル（`abyss-pressurebell`） | 作戦の大型機 |
| 70 | 7 章「中央のない一呼吸」 | enemy-null | 砂漠 | 大ボス | デッドレター（`null-deadletter`） | 作戦の大型機 |
| 72 | 8 章「冷たいところを歩く」 | wildlife | 火山 | 雑魚 | アカヒラ（`wildlife-ribbonray`） | `wildlife-37` |
| 74 | 8 章「ヒトリ」 | enemy-crystal | 砂漠 | 拠点 | ヴェイル・カテドラル（`crystal-veilcathedral`） | 敵の基地 |
| 80 | 8 章「余った席の行き先」 | enemy-iron | 火山 | 大ボス | キルン・コロッサス（`iron-kilncolossus`） | 作戦の大型機 |
| 81 | 9 章「着陸許可のない惑星」 | enemy-crystal | 街 | 拠点 | リブ・キャリア（`crystal-ribcarrier`） | 敵の基地 |
| 86 | 9 章「返事をしない庭」 | wildlife | 砂漠 | 雑魚 | デューンキール（`wildlife-dunekeel`） | `wildlife-46` |
| 86 | 9 章「返事をしない庭」 | wildlife | 砂漠 | 雑魚 | ホイールコイル（`wildlife-wheelcoil`） | `wildlife-47` |
| 86 | 9 章「返事をしない庭」 | wildlife | 砂漠 | 雑魚 | デューン・プラウ（`wildlife-duneplow`） | `wildlife-48` |

## 戦場に出していない絵

| 絵 | 理由 |
|---|---|
| アーク・インデックス（`prism-arcindex`） | 既に物語の機体（arc-index）として使われている |
| ルートグリップ（`verdant-rootgrip`） | 味方（ヴェルダの苗床点検機）。23 の台詞で紹介だけ |
| スイッチスパン（`human-switchspan`） | 味方側の機械。敵の役に合わない |
| ホイスト・カイト（`orbit-hoistkite`） | 味方側の機械。敵の役に合わない |
| ライフライン（`orbit-lifeline`） | 味方（オルビスの退避輸送）。50 の台詞で紹介だけ |
| シードヴォルト（`verdant-seedvault`） | 味方（ヴェルダの移動苗床）。30 の台詞で紹介だけ |
| スノー・リレー（`human-snowrelay`） | 味方側の機械。敵の役に合わない |
| ニードル・エスコート（`orbit-needleescort`） | 味方側の機械。敵の役に合わない |
