#!/usr/bin/env python3
"""書き下しの効果の表と、読み違いの語の候補を出す。
使い方: python3 tools/audio_v2/reading_report.py <exp フォルダ（raw・dict・kana の log.jsonl）>
誤り率は「元の文（辞書を当てた正しい読み）と Haas-ja の書き起こしを両方かなにした編集距離 / 元のかなの長さ」。
同じ 50 行・同じ声で、読ませる文だけを変えて比べる。"""
import collections
import json
import pathlib
import statistics
import sys


def load(p):
    rows = {}
    if p.exists():
        for l in p.read_text().splitlines():
            r = json.loads(l)
            if r.get("status") in ("ok", "rejected"):
                rows[r["key"]] = r
    return rows


def main():
    exp = pathlib.Path(sys.argv[1])
    modes = {m: load(exp / m / "log.jsonl") for m in ("raw", "dict", "kana")}
    common = set.intersection(*(set(v) for v in modes.values())) if all(modes.values()) else set()
    names = {"raw": "(a) 原文のまま", "dict": "(b) 変換辞書だけ", "kana": "(c) 漢字をかなに書き下す"}
    print(f"共通の行: {len(common)}\n")
    print("| 読ませ方 | 行 | 誤り率の平均 | 中央値 | 誤りなしの行 | 誤り率 >5% の行 | 不採用（関門） |")
    print("|---|---|---|---|---|---|---|")
    summary = {}
    for m, rows in modes.items():
        rs = [rows[k] for k in sorted(common)]
        if not rs:
            continue
        er = [r["kanaErrorRate"] for r in rs]
        summary[m] = statistics.mean(er)
        print(f"| {names[m]} | {len(rs)} | {statistics.mean(er):.3f} | {statistics.median(er):.3f} | {sum(e == 0 for e in er)} | {sum(e > 0.05 for e in er)} | {sum(r['status'] == 'rejected' for r in rs)} |")
    if summary:
        print("\n良い方:", names[min(summary, key=summary.get)])
    # 読み違いの語（原文と辞書で、同じ語が何度も違って聞こえる物を候補に）
    words = collections.defaultdict(list)
    for m in ("raw", "dict"):
        for r in modes[m].values():
            for w in r.get("misread") or []:
                if len(w["expected"]) >= 2:
                    words[w["surface"]].append((m, r["key"], w["expected"], w["heard"], r.get("asr")))
    print("\n## 読み違いの候補（2 回以上）\n")
    for s, ws in sorted(words.items(), key=lambda x: -len(x[1])):
        if len(ws) < 2:
            continue
        print(f"- {s}（{ws[0][2]}）×{len(ws)}: " + " / ".join(f"{k}→{h}" for _, k, _, h, _ in ws[:3]))


if __name__ == "__main__":
    main()
