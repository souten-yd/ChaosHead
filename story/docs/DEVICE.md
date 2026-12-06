# CoreS3ストーリー導入・実機検証（未検証）

Arduino-ESP323.3.13、QSPI PSRAM、320×240RGB565。通常の `pio run -e cores3` でコンパイル。M5BootLoader入り機器へ、この単独向けビルドを `pio upload` で上書きしない。mainにはランチャー対応の別セッションの作業が入っていないため、本PRの実機導入前には最新ランチャーアプリ契約との統合が必要。今回の作業では機器の書き込み・リセット・操作は行っていない。

1. `python3 story/build_portraits.py` → `python3 story/build_story.py`。
2. `python3 tools/make_assets.py /path/to/sd-root`（戦闘と物語の両素材）、または既存SDに `python3 story/install_sd.py /path/to/sd-root`。
3. 同じ生成ヘッダーでCoreS3をビルド。SDには `/ChaosHead/story/portraits/<id>/front.rgb` を配置。
4. 対象機器・NVS・パーティション・ランチャー契約を確認してからアプリ区画のみを導入する。factoryイメージでNVSを消さない。
5. 通常出撃は初回opening→before→start。演習は会話なし。ハンガー上端右側をタップするとstory ON/OFF（暫定UI）。会話下端：次へ／AUTO／SKIP／LOG。LOGではPREV/NEXT/BACK。会話中のタッチは戦闘へ送らない。
6. important、boss、victory/defeat、afterを確認。スキップ・回想で報酬が増えないこと、再起動でも戦闘セーブが保持されることを確認。
7. 会話終了時のSerial `STORY {...}` にframe時間平均・最大・p95/p99、LCD転送平均、audio平均、事前ロード時間、人物確保量、PSRAM最小残量・最大連続確保の最小値、audio gaps/errorsを記録。p95/p99は直近256フレーム、平均と最大は起動以降の会話フレーム。場面別の性能を比較するときは同条件で再起動・ウォームアップする。
8. 30分以上のscene切り替えと戦闘、SDなし、人物1点欠損・CRC破損、最大10人のロードを試験。描画品質・文字の読めるサイズ・口パク素材未実装の表示・音質も人が確認する。

会話FPS、SPI共有、音声の持続再生、物理タッチ/IMU、リーク、NVS電源断、実機30FPSは全て未検証。コンパイル結果やブラウザの数字で代用しない。
