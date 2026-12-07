# AGENTS.md（ChaosHead）

このリポジトリで作業する人と AI の担い手は、最初にこのファイルを読みます。

## 機種ごとの開発（2026-12-07 利用者の決定）
- ChaosHead は **CoreS3 と StopWatch の両方に、機種ごとに最適化して作る**。画面・操作・演出は機種に合わせてよく、見た目をそろえる必要はない（CoreS3 は 320×240 のタッチ、StopWatch は 466×466 の丸い画面・2 つのボタン・振動）。
- 戦闘・会話・規則の中身（`runtime/`）は両機種とブラウザで共通のまま。機種ごとの違いは機種の層（`ChaosHead/` の `CHAOS_STOPWATCH` など）に閉じる。
- **リリースは順次**: 機種ごとに仕上がった所から出す。片方を待たない。出すときは、もう片方の機種のビルドと試験が通ることを確かめる。
- ランチャー（souten-yd/M5BootLoader）で動かす。アプリの作り方と決まり（shim・素材の 3 つの道・入れ方）は M5BootLoader の `docs/app-guide.md`。素材の取り寄せ先は、ランチャーが渡す環境（cdenv）で自動に決まる（利用者は設定しない）。
- StopWatch 版の詳細は `docs/STOPWATCH.md`。
- 機種の作り分け（共通の素材の目録・機種の口・画面の中身と見た目）は `docs/DEVICE_ARCHITECTURE.md`。`RuntimeApp.cpp` に `#ifdef CHAOS_STOPWATCH` を増やさない。

## 画面のデザイン
- 画面のデザインは Fable の担い手が作り、Claude（Opus）が司令塔として実機で確かめてから取り込む。FPS を落とさない（変更の前後で測る）。

## 報告
- 結論・報告・PR 本文・Release ノートは日本語で書く。
