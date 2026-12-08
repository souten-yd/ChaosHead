#!/usr/bin/env python3
"""実機（CoreS3・StopWatch）の物語の台詞の声を作る。何度でも作り直せる（変わった物だけ作る・要らなくなった物は消す）。

使い方: python3 tools/audio_v2/voice_device.py --log <voice-full の log.jsonl> --wav-root <その wav の根> [--scenes story/scenes.json] [--out .runtime/sd/ChaosHead/voice]
素材（log.jsonl と wav）はリポジトリの外。同じ key の行は最後を採る。status=="ok" だけ声あり（sfx・rejected・無いものは黙って飛ばす）。
出力: <out>/<vn/1024 2 桁>/<vn 5 桁>.wav ・ <out>/index.bin（実機が読む。形は voice_keys.py）・ <out>/catalog.json（key → ファイル・長さ・大きさ。人が読む目録）。

加工（ffmpeg だけ・numpy 不要）: 16 kHz・モノラル・16 bit PCM（runtime/AssetFormat.h の WAV の決まり）。
- 120 Hz 未満を切る（device_audio.py と同じ。小さなスピーカーは出ない）。ただし声なので低域の倍音の足しはしない。
- 軽い圧縮（声の大小をそろえる）→ 頭と尻の無音を詰める（頭 50 ms・尻 120 ms を残す）→ 全体を -16 LUFS にそろえる → 真のピークは -1 dBFS で止める。
- 台詞の文字が story/scenes.json と違う声（台本を直したのに声が古い）は採らない（stale）。
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import voice_keys as K  # noqa: E402

SR = 16000
TARGET_LUFS = -16.0
MAX_GAIN_DB = 18.0
# 加工を変えたら上げる（変わった物だけ作り直す判定に入る）
RECIPE = "v1"
CHAIN = ("aresample=16000,highpass=f=120:poles=2,"
         "acompressor=threshold=0.063:ratio=3:attack=5:release=80:makeup=1,"
         "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05:detection=peak,"
         "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12:detection=peak,"
         "afade=t=in:d=0.03,areverse,afade=t=in:d=0.004")


def ffmpeg(args):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "info", *args], capture_output=True, text=True)


def measure_lufs(src):
    r = ffmpeg(["-i", str(src), "-af", CHAIN + ",ebur128=peak=true", "-f", "null", "-"])
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    m = re.search(r"I:\s*(-?[\d.]+) LUFS", tail)
    return float(m.group(1)) if m else None


def process(src, dst):
    lufs = measure_lufs(src)
    gain = 0.0 if lufs is None or lufs < -70 else max(-MAX_GAIN_DB, min(MAX_GAIN_DB, TARGET_LUFS - lufs))
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(".tmp.wav")
    r = ffmpeg(["-y", "-i", str(src), "-af", f"{CHAIN},volume={gain:.2f}dB,alimiter=limit=0.891:level=0:attack=2:release=40",
                "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-f", "wav", str(tmp)])
    if r.returncode != 0:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(r.stderr[-300:])
    check_wav(tmp)
    tmp.replace(dst)
    return round(gain, 2)


def check_wav(path):
    """実機の parseWav（runtime/AssetFormat.h）と同じ条件: PCM・モノラル・16 kHz・16 bit・データが偶数バイトで 0 でない"""
    with wave.open(str(path), "rb") as w:
        if (w.getnchannels(), w.getframerate(), w.getsampwidth(), w.getcomptype()) != (1, SR, 2, "NONE") or w.getnframes() == 0:
            raise ValueError(f"{path}: not 16k mono 16bit PCM")
        return w.getnframes() * 1000 // SR
    # 先頭 256 バイトの中に data が来る（実機は先頭 256 バイトだけで見出しを読む）


def header_ok(path):
    head = path.read_bytes()[:256]
    return head[:4] == b"RIFF" and head[8:12] == b"WAVE" and b"data" in head


def load_log(path):
    last = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = json.loads(line)
            last[d["key"]] = d
    return last


def build(log, wav_root, scenes, out, jobs=4, prune=True, quiet=False):
    out = Path(out)
    prev = {}
    if (out / "catalog.json").exists():
        prev = json.loads((out / "catalog.json").read_text()).get("entries", {})
    work, skipped, entries = [], {}, {}
    for key, vn, text, sc, i in K.iter_lines(scenes):
        rec = log.get(key)
        if rec is None:
            skipped[key] = "no_log"; continue
        if rec.get("status") != "ok":
            skipped[key] = rec.get("status", "no_status"); continue
        if rec.get("text") != text:
            skipped[key] = "stale_text"; continue
        src = Path(wav_root) / rec["wav"]
        if not src.is_file():
            skipped[key] = "no_wav"; continue
        dst = out / K.voice_path(vn)[len("/ChaosHead/voice/"):]
        sig = hashlib.sha1(f"{RECIPE}|{src.stat().st_size}|{int(src.stat().st_mtime)}".encode()).hexdigest()[:12]
        p = prev.get(key)
        if p and p.get("sig") == sig and p.get("vn") == vn and dst.is_file() and dst.stat().st_size == p["bytes"]:
            entries[key] = p
        else:
            work.append((key, vn, text, src, dst, sig, rec))
    errors = {}

    def one(w):
        key, vn, text, src, dst, sig, rec = w
        gain = process(src, dst)
        if not header_ok(dst):
            raise ValueError("header beyond 256 bytes")
        ms = check_wav(dst)
        return key, {"vn": vn, "file": K.voice_path(vn), "bytes": dst.stat().st_size, "ms": ms, "textCrc": K.text_crc(text),
                     "speaker": rec.get("speaker"), "gainDb": gain, "sig": sig}

    with cf.ThreadPoolExecutor(jobs) as ex:
        for w, fut in [(w, ex.submit(one, w)) for w in work]:
            try:
                k, e = fut.result(); entries[k] = e
            except Exception as ex_:  # 1 本の失敗で全体を止めない（その行は声なしで続く）
                errors[w[0]] = str(ex_)[:200]; skipped[w[0]] = "process_error"
    if prune:
        keep = {out / e["file"][len("/ChaosHead/voice/"):] for e in entries.values()}
        for f in out.rglob("*.wav"):
            if f not in keep:
                f.unlink()
        for d in sorted((p for p in out.rglob("*") if p.is_dir()), reverse=True):
            if not any(d.iterdir()):
                d.rmdir()
    out.mkdir(parents=True, exist_ok=True)
    index = K.pack_index([(e["vn"], e["ms"], e["bytes"], e["textCrc"]) for e in entries.values()])
    (out / "index.bin").write_bytes(index)
    total = sum(e["bytes"] for e in entries.values())
    cat = {"version": K.VERSION, "variant": "wav16k", "targets": ["cores3", "stopwatch"], "recipe": RECIPE, "count": len(entries), "totalBytes": total + len(index), "lines": sum(len(s["lines"]) for s in scenes),
           "built": len(work) - len(errors), "reused": len(entries) - (len(work) - len(errors)), "errors": errors,
           "skippedByReason": {}, "entries": dict(sorted(entries.items())), "skipped": dict(sorted(skipped.items()))}
    for r in skipped.values():
        cat["skippedByReason"][r] = cat["skippedByReason"].get(r, 0) + 1
    (out / "catalog.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1))
    if not quiet:
        print(json.dumps({k: cat[k] for k in ("count", "lines", "built", "reused", "totalBytes", "skippedByReason")}, ensure_ascii=False))
    return cat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True, help="voice-full の log.jsonl")
    ap.add_argument("--wav-root", help="log の wav の相対パスの根（既定は log のあるフォルダ）")
    ap.add_argument("--scenes", default=str(HERE.parents[1] / "story/scenes.json"))
    ap.add_argument("--out", default=str(HERE.parents[1] / ".runtime/sd/ChaosHead/voice"))
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--no-prune", action="store_true")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg が要ります")
    build(load_log(a.log), a.wav_root or Path(a.log).parent, K.load_scenes(a.scenes), a.out, a.jobs, not a.no_prune)


if __name__ == "__main__":
    main()
