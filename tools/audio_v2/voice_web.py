#!/usr/bin/env python3
"""台詞の声をブラウザ版の「声の包み」用に符号化する（Ogg Opus・モノラル）。生成物はリポジトリの外（.runtime/）。

使い方: python3 -I tools/audio_v2/voice_web.py <voice-full の main フォルダ> <出力フォルダ> [--bitrate 32] [--application voip|audio]
                                              [--jobs 6] [--limit N] [--allow-incomplete] [--keys key,key]
- 入力: <main>/log.jsonl（同じ key は最後の記録を採る）。status=="ok" の行だけ。wav は <main>/<wav>。
- 仕上げは master.py の声の扱いをそのまま使う: 頭尻の無音を削る（trim_silence）→ 種族の加工（voice_post。無線の行は radio_band）
  → 台詞同士の音量を VOICE_LUFS（-18）にそろえる（norm_lufs。上限は limit の -1.2 dBFS）→ モノラル。再発明しない。
- 出力: <out>/<key の / を __ に>.opus ・ index.json（key → file・sec）・ index.js（file:// でも読める。window.ChaosVoiceIndex）。
- 何度でも作り直せる: 出力が wav より新しく、符号化の設定（stamp）が同じなら飛ばす。log から消えた・ok でなくなった key の opus は消す。
- 生成が終わる前（<main>/ALLDONE が無い）は止まる。途中の確認だけなら --allow-incomplete。
"""
import argparse
import json
import os
import subprocess
import sys
import time
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import master as M  # noqa: E402
import measure  # noqa: E402
from voice_keys import file_name  # noqa: E402

SR = M.SR
FORMAT = 1


def last_records(main):
    last = {}
    for line in (main / "log.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            last[r["key"]] = r
    return last


def _lufs_of(st):
    """master.lufs_of は一時ファイル名に id(st) を使うので、並列の子どうしで衝突する。pid 付きに替える"""
    tmp = Path("/dev/shm") / f"chaos_voiceweb_{os.getpid()}.wav"
    write_wav(tmp, st)
    try:
        return measure.loudness(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def write_wav(path, st):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(st.shape[0]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1).T * 32767).astype("<i2").tobytes())


def process(wav, post, radio):
    """wav → 仕上げた 2ch 配列（48 kHz）と LUFS"""
    st = M.read(wav)
    st = M.trim_silence(st, 0.03)
    st = M.voice_post(st, post)
    if radio and post != "radio_band":
        st = M.voice_post(st, "radio_band")
    M.lufs_of = _lufs_of
    st, r = M.norm_lufs(st, M.VOICE_LUFS)
    return st, r


def encode(st, out, bitrate, application):
    tmp = Path("/dev/shm") / f"chaos_voiceweb_{os.getpid()}_enc.wav"
    write_wav(tmp, st.mean(0, keepdims=True))
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_name(out.name + ".part")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:a", "libopus", "-b:a", f"{bitrate}k", "-application", application,
                        "-vbr", "on", "-ac", "1", "-map_metadata", "-1", "-f", "ogg", str(part)], check=True)
        part.replace(out)
    finally:
        tmp.unlink(missing_ok=True)


def job(args):
    key, wav, post, radio, out, bitrate, application = args
    st, r = process(Path(wav), post, radio)
    encode(st, Path(out), bitrate, application)
    return key, round(st.shape[1] / SR, 2), r["lufs"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("main"); ap.add_argument("out")
    ap.add_argument("--bitrate", type=int, default=32)
    ap.add_argument("--application", default="voip", choices=["voip", "audio"])
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--keys", default="")
    ap.add_argument("--allow-incomplete", action="store_true")
    a = ap.parse_args()
    main_dir, out = Path(a.main), Path(a.out)
    if not (main_dir / "ALLDONE").exists() and not a.allow_incomplete:
        sys.exit("ALLDONE がありません（声の生成が終わっていません）。途中の確認だけなら --allow-incomplete")
    ok = {k: r for k, r in last_records(main_dir).items() if r["status"] == "ok"}
    if a.keys:
        ok = {k: ok[k] for k in a.keys.split(",") if k in ok}
    keys = sorted(ok)[: a.limit or None]
    out.mkdir(parents=True, exist_ok=True)
    stamp = f"v{FORMAT} opus {a.bitrate}k {a.application} lufs{M.VOICE_LUFS} mono"
    prev = {}
    if (out / "index.json").exists():
        prev = json.loads((out / "index.json").read_text())
    same = prev.get("stamp") == stamp
    todo, voices = [], {}
    for k in keys:
        r = ok[k]
        wav = main_dir / r["wav"]
        dst = out / (file_name(k) + ".opus")
        if same and dst.exists() and k in prev.get("voices", {}) and dst.stat().st_mtime >= wav.stat().st_mtime:
            voices[k] = prev["voices"][k]
        else:
            todo.append((k, str(wav), r.get("post"), bool(r.get("radio")), str(dst), a.bitrate, a.application))
    t0 = time.time()
    with ProcessPoolExecutor(a.jobs) as ex:
        for i, (k, sec, lufs) in enumerate(ex.map(job, todo, chunksize=4), 1):
            voices[k] = {"file": file_name(k) + ".opus", "sec": sec}
            if i % 200 == 0:
                print(f"{i}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    if not a.limit and not a.keys:
        keep = {v["file"] for v in voices.values()}
        for p in out.glob("*.opus"):
            if p.name not in keep:
                p.unlink()
    for p in out.glob("*.part"):
        p.unlink()
    index = {"format": FORMAT, "stamp": stamp, "codec": "ogg/opus", "count": len(voices), "voices": dict(sorted(voices.items()))}
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n")
    (out / "index.js").write_text("window.ChaosVoiceIndex=" + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n")
    total = sum(p.stat().st_size for p in out.glob("*.opus"))
    print(f"{len(voices)} voices ({len(todo)} encoded), {total / 1e6:.1f} MB, {time.time() - t0:.0f}s, {stamp}")


if __name__ == "__main__":
    main()
