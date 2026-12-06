#!/usr/bin/env python3
"""音のファイルを測る（聞かずに数で確かめる）。

- 音量: ffmpeg の ebur128（積分 LUFS・真のピーク dBTP）。3 秒未満の音は積分値が不安定なので、最大の瞬時ラウドネス（400 ms）も出す。
- 重さ: 帯域ごとのエネルギーの比（<120 Hz・120–2k・>2k）。
- ループ: 継ぎ目の前後 0.5 秒の RMS と全体の RMS の比（ループの穴は包絡で見る。端のサンプル差では分からない）。
- 頭と尻の無音の長さ。

使い方: python measure.py <file|dir> ... [--json out.json]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np


def decode(path, sr=48000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).T, sr


def loudness(path):
    err = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", str(path), "-filter_complex", "ebur128=peak=true:framelog=verbose", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = [float(x) for x in re.findall(r" M:\s*(-?[\d.]+)", err)]
    summ = err[err.rfind("Summary:"):]
    i = re.search(r"I:\s*(-?[\d.]+) LUFS", summ)
    tp = re.search(r"Peak:\s*(-?[\d.inf]+) dBFS", summ)
    return {"lufs": float(i.group(1)) if i else None, "truePeak": float(tp.group(1)) if tp and tp.group(1) != "-inf" else None,
            "maxMomentary": max(m) if m else None}


def measure(path):
    x, sr = decode(path)
    mono = x.mean(0)
    n = len(mono)
    out = {"file": str(path), "duration": round(n / sr, 3), **loudness(path)}
    spec = np.abs(np.fft.rfft(mono * np.hanning(n))) ** 2 if n > 1 else np.zeros(1)
    f = np.fft.rfftfreq(n, 1 / sr)
    tot = spec.sum() or 1
    out["low"] = round(float(spec[f < 120].sum() / tot), 3)
    out["mid"] = round(float(spec[(f >= 120) & (f < 2000)].sum() / tot), 3)
    out["high"] = round(float(spec[f >= 2000].sum() / tot), 3)
    peak = np.abs(mono).max() or 1
    above = np.where(np.abs(mono) > peak * 0.01)[0]
    out["headSilence"] = round(above[0] / sr, 3) if len(above) else None
    out["tailSilence"] = round((n - above[-1]) / sr, 3) if len(above) else None
    rms = np.sqrt(np.mean(mono ** 2)) or 1e-9
    w = int(0.5 * sr)
    if n > 4 * w:
        out["seamEndRms"] = round(float(np.sqrt(np.mean(mono[-w:] ** 2)) / rms), 3)
        out["seamHeadRms"] = round(float(np.sqrt(np.mean(mono[:w] ** 2)) / rms), 3)
        # 継ぎ目をまたいだ 1 秒の中の最小の 50 ms RMS（穴があれば 0 に近い）
        seam = np.concatenate([mono[-w:], mono[:w]])
        blk = int(0.05 * sr)
        mins = [np.sqrt(np.mean(seam[i:i + blk] ** 2)) for i in range(0, len(seam) - blk, blk)]
        out["seamMinRms"] = round(float(min(mins) / rms), 3)
    blk = int(0.1 * sr)
    if n >= blk:
        c = np.cumsum(np.concatenate([[0], mono.astype(np.float64) ** 2]))
        out["peak100ms"] = round(float(10 * np.log10(max(1e-12, ((c[blk:] - c[:-blk]) / blk).max()))), 2)
    out["clipped"] = int(np.sum(np.abs(x) >= 0.999))
    return out


def main():
    args = sys.argv[1:]
    js = None
    if "--json" in args:
        i = args.index("--json"); js = args[i + 1]; del args[i:i + 2]
    files = []
    for a in args:
        p = Path(a)
        files += sorted(p.glob("*.wav")) + sorted(p.glob("*.ogg")) if p.is_dir() else [p]
    res = [measure(p) for p in files]
    for r in res:
        print(f"{Path(r['file']).name:34s} {r['duration']:7.2f}s LUFS {r['lufs']!s:>6} P100 {r.get('peak100ms')!s:>6} TP {r['truePeak']!s:>6} "
              f"low {r['low']:.2f} mid {r['mid']:.2f} high {r['high']:.2f} seamMin {r.get('seamMinRms', '-')}")
    if js:
        Path(js).write_text(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
