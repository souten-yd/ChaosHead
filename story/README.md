# ASHEN HORIZON / 灰燼の地平線

**制作途中。PR #2はdraft。自動マージしない。**

2186年。レオン・ヴァルクは廃棄移動要塞《灰梟》を奪還する。技術の回収を手助けする外交官リヒターの善意の裏で、死者の返事を同意に変える計画が動いている。軍事SFの責任と自由意思、読みやすい仲間の掛け合い、伏線回収と共闘の高揚を軸にする。[作者用構成・黒幕・専用機](docs/NARRATIVE.md)にはネタバレがある。

- 65人の人物設定、12勢力の原画、正面PNG65点＋RGB565 65点が実在。
- 全10章100ステージを個別執筆。オープニング、最終戦の勝利イベント、エピローグを収録。
- 48場面のCGとPNG/RGB565を制作し、会話へ接続。リヒターのみ追加5表情。全員の方向・口・目・ポーズ差分とカロンはストーリー限定の実戦出現・撤退/最終撃破を接続。専用戦闘の最終バランス検証は未完了。
- 共通C++の文字送り・母音口状態・瞬き状態・オート・スキップ・閲覧セーブをブラウザ/WASMとCoreS3が使用。**状態計算だけを画像アニメーション完成とは扱わない。**

`story/index.html` を直接開くとオフラインStory Lab。JSONを手動で選ぶ必要はない。65人の一覧・勢力フィルター・状態の未制作表示・登場面・全100面の会話選択・ログと回想。`game/index.html` ではストーリーONで出撃。制作途中の表示を残している。

再生成:

```sh
python3 story/build_portraits.py
python3 story/build_story.py
python3 tools/build_wasm.py --compiler /path/to/clang++ --linker /path/to/wasm-ld
python3 story/build_story.py
python3 tools/build_browser_game.py
python3 story/verify.py --allow-incomplete
```

完成判定は `python3 story/verify.py`（未完成なので失敗するのが正しい）。[実装記録](PROGRESS.md)、[イベントと保存形式](docs/EVENTS.md)、[CoreS3導入と実機未検証項目](docs/DEVICE.md)、[実ファイル検証JSON](evidence/verification.json)、[ブラウザ検証JSON](evidence/browser.json)。

原画はAI生成のオリジナル素材で、既存小説・ゲームの絵や音声を取得していない。高解像度PNGと生成後の変換スクリプトを保持する。原画の視覚品質、口・目の連続性、非対称要素の方向差分は制作と目視レビューが残っている。
