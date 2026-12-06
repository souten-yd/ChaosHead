# 会話データと再生契約（v1、制作途中）

`campaign.json` の100面は既存の敵 faction・enemyKeys をそのまま参照する。`scriptStatus` が `authored-unreviewed` の面だけが個別執筆済み。編集レビュー済みという意味ではない。`templated-draft` は執筆途中。

`scenes` は `before`（戦闘前）、`start`（開始）、`important`（現在は12秒で一度）、`boss`（実戦のBossイベント）、`victory`、`defeat`、`after` を持つ。生成IDは `(stage-1)*8 + triggerIndex`。空きの7番は予約、800はオープニング。IDは閲覧履歴に使うため再割り当てしない。将来の分岐には新しいIDと遷移条件の検証を足す。

各セリフは speaker、text、reading（任意）、direction、expression、pose、position、duration（読み終わってからの待ちms）、skippableを持てる。日本語のかなとカタカナから母音を計算し、読みに含まれない漢字は自然な開閉状態へフォールバックする。C++ `runtime/Dialogue.h` が文字送り・瞬き状態・口状態・オート・スキップ・閲覧を管理し、ブラウザは同じコードのWASMを使う。`portrait_runtime.js` の単体検査用母音関数も濁音を扱う。

**口・目の状態が計算できることと、アニメーション画像が制作済みであることは別。現在は正面原画だけであり、描画層の口パク・方向・表情・ポーズは未完成。** CGの実画像をシーンへ接続済み。登退場・フェード・振動の指示、ボイス同期、任意の条件付き分岐はまだ接続していない。未対応の必須機能を完成扱いにしない。

ブラウザでは before → start → 戦闘 → victory/defeat → after → 結果の順に進む。会話はモーダルで戦闘時間を止め、ボタンとキーの伝播を遮断する。重要イベントとボス会話は同じキューを使う。演習ではストーリーを再生しない。回想は戦闘エンジンの報酬処理を呼ばない。

## アセットとSD

原画は `art/source/`、ゲーム画像は `portraits/<id>/front.png` と `front.rgb`。元のアトラスから、アスペクト比を保って160×160透明キャンバスに配置する。`portrait_manifest.json` は実ファイルのSHA256・CRC32・サイズ・状態・元の矩形を持ち、RGB565の透明キーは0xf81f。65人分の正面は存在するが、3,900状態は存在しない。空の状態をmanifestへ登録しない。

`python3 story/install_sd.py /path/to/sd-root` が `/ChaosHead/story/` を作る。既存の戦闘素材やSDの別ファイルは削除しない。CoreS3はコンパイル済みCRCとファイル長を検証し、scene開始前のステージ準備で登場人物だけを確保する。上限16人・人物819,200バイト。CGは最大3枚・460,800バイト、合計1,280,000バイト（1.5MiB未満）。描画は最大2人。上限、欠損、CRC不良、SDなし、確保失敗時は「立ち絵未ロード」の文字を表示する。戦闘中のplay/update/drawは画像をSDから読まない。全65人一括ロードはしない。

会話本文は現段階ではコンパイル済みFlashテーブル。外部JSONは編集・配布用であり、SD JSONを書き換えるだけでファームウェア脚本が更新される仕様ではない。更新後は `build_story.py` とファームウェアを再ビルドする。

## セーブ

CHS2の既存108バイトと旧NVSキーには変更を加えない。ストーリーは独立CHD1 v1、CRC32、816個の閲覧bit、文字速度、オート設定。CoreS3は別NVS名前空間 `chaosstory`、ブラウザは `chaoshead.story.v1`。未知・破損データは元を保管し、保管失敗時にはCoreS3側で上書きを停止する。CoreS3には直前の有効データのbackupも持つ。回想は閲覧bitを更新せず、報酬には触れない。

## 検証

`python3 story/verify.py` は未完成なら失敗する。開発CIは `--allow-incomplete` でデータ・実ファイルの整合だけを検査し、`productionComplete:false` と未完了一覧をJSONへ残す。CI成功は全脚本・全差分の完成を意味しない。

`tests/story_player_test.cpp` は全登録sceneの終端・UTF-8境界・口の終了・自動・スキップ不可・破損CRC・回想を検査。`tools/verify_story.cjs` は実画像65点のブラウザdecode、全会話カーソル再生、UI、セーブ不変、入力遮断を検査する。単なるカーソルの完走は文章品質・全100面の実戦攻略の証明ではない。

CGはcg_manifest.jsonに実PNG/RGB565と原画矩形を登録し、cg_refs.jsonで場面に割り当てる。stage開始前にそのstageの会話と初回opening分のみを事前ロードする。CG不足/破損も単色背景へ安全にフォールバックする。
