#!/usr/bin/env python3
"""声の生成の速さの試験（同じ行を A〜E の方式で作る）の表を出す。
使い方: python3 -I tools/audio_v2/speed_report.py <speed フォルダ>（numpy・scipy の入った Python）
- 行/時間は、導入班の 9147 で job が動いていた 30 秒の区切りを、時間と行の両方から外して出す（job9147.log）。
- 声の崩れ: 同時に投げた方式（D・E）の wav を、逐次（A）の同じ行と比べる。基本周波数の中央値と、
  スペクトルの重心が大きくずれた物（±15%・±20%）を「別人の疑い」として数える。混入は長さの比の関門で別に落ちる。"""
import json
import pathlib
import statistics
import sys
import wave

import numpy as np

NAMES = {"A": "A 今まで（逐次・打ち切りなし）", "B": "B 打ち切り", "C": "C 打ち切り＋書き起こしの重ね", "D": "D C を 2 本同時", "E": "E C を 3 本同時"}


def read(p):
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(1)
        return x, w.getframerate()


def voice_stats(p):
    x, sr = read(p)
    f0s, cents = [], []
    n = int(sr * 0.04)
    for i in range(0, len(x) - n, n):
        f = x[i:i + n]
        if np.sqrt(np.mean(f ** 2)) < 0.02:
            continue
        ac = np.correlate(f, f, "full")[n - 1:]
        lo, hi = int(sr / 400), int(sr / 70)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.3 * ac[0]:
            f0s.append(sr / k)
        sp = np.abs(np.fft.rfft(f * np.hanning(n)))
        fr = np.fft.rfftfreq(n, 1 / sr)
        cents.append(float((sp * fr).sum() / (sp.sum() + 1e-9)))
    return (statistics.median(f0s) if f0s else None), (statistics.median(cents) if cents else None)


def main():
    P = pathlib.Path(sys.argv[1])
    busy = []
    if (P / "job9147.log").exists():
        for l in (P / "job9147.log").read_text().splitlines():
            r = json.loads(l)
            if r.get("active9147"):
                busy.append((r["t"] - 15, r["t"] + 15))

    def in_busy(t):
        return any(a <= t <= b for a, b in busy)

    base = {}
    print("| 方式 | 行 | 行/時間 | 9147 と重なって外した時間 | 打ち切り | 作り直し | 誤り率の平均（採用） | 不採用 | 別人の疑い |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name in "ABCDE":
        d = P / name
        if not (d / "runs.jsonl").exists():
            continue
        run = json.loads((d / "runs.jsonl").read_text().splitlines()[-1])
        rows = [json.loads(l) for l in (d / "log.jsonl").read_text().splitlines()]
        rows = [r for r in rows if r.get("status") in ("ok", "rejected")]
        t0, t1 = run["start"], run["end"]
        busy_sec = sum(max(0, min(b, t1) - max(a, t0)) for a, b in busy)
        n_free = sum(1 for r in rows if not in_busy(r.get("doneAt", 0)))
        rate = 3600 * n_free / max(1, (t1 - t0) - busy_sec)
        ok = [r for r in rows if r["status"] == "ok"]
        er = statistics.mean(r["kanaErrorRate"] for r in ok) if ok else float("nan")
        odd = 0
        for r in ok:
            st = voice_stats(d / r["wav"])
            if name == "A":
                base[r["key"]] = st
            elif r["key"] in base and base[r["key"]][0] and st[0]:
                f0a, ca = base[r["key"]]
                if abs(st[0] / f0a - 1) > 0.15 or (ca and st[1] and abs(st[1] / ca - 1) > 0.2):
                    odd += 1
        print(f"| {NAMES[name]} | {len(rows)} | {rate:.1f} | {round(busy_sec)} 秒 | {run['timeouts']} | {run['generations'] - len(rows)} | {er:.3f} | {run['rejected']} | {odd if name != 'A' else '（基準）'} |")


if __name__ == "__main__":
    main()
