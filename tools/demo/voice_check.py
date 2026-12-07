#!/usr/bin/env python3
"""デモの声を書き起こして台詞と照らす（SonicForge の speech.asr.transcribe）。
Qwen3-TTS の声の複製は、声を作ったときの見本の文（「…ゆっくり休んでください」）を台詞の頭に読むことがある（混入）。尻切れもある。
合格: 似 0.8 以上 かつ 長さの比 0.85〜1.15（書き起こしの文字数 / 台詞の文字数。記号は除く）。
使い方: python3 tools/demo/voice_check.py [wav か フォルダ ...] [--out 結果.json]
  既定は SD に置く物（.runtime/demo-sd/ChaosHead/demo/voice/*.wav、ADPCM）を PCM に戻して確かめる"""
import argparse, difflib, json, re, subprocess, sys, tempfile, urllib.request, uuid
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BASE = "http://127.0.0.1:9140"
SIM_MIN, LEN_MIN, LEN_MAX = 0.8, 0.85, 1.15


def lines():
    s = json.loads((ROOT / "story/demo/script.json").read_text())
    out = {}
    def walk(o):
        if isinstance(o, dict):
            if "text" in o and "key" in o:
                out[o["key"]] = o["text"]
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(s)
    return out


def score(text, asr):
    norm = lambda x: re.sub(r"[\s、。！？!?…・《》〈〉「」『』,.ー―—]", "", x or "")
    a, b = norm(text), norm(asr)
    return round(difflib.SequenceMatcher(None, a, b).ratio(), 2), round(len(b) / max(1, len(a)), 2)


def upload(path):
    data, bnd = Path(path).read_bytes(), uuid.uuid4().hex
    body = (f"--{bnd}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{Path(path).name}\"\r\nContent-Type: audio/wav\r\n\r\n").encode() + data + f"\r\n--{bnd}--\r\n".encode()
    req = urllib.request.Request(BASE + "/addon/v1/uploads", body, {"content-type": f"multipart/form-data; boundary={bnd}"})
    return json.load(urllib.request.urlopen(req, timeout=120))["upload_id"]


def transcribe(path):
    """wav（ADPCM も可）を PCM の wav に戻して上げ、書き起こす。(文, 区切り[{text,start,end}])"""
    with tempfile.TemporaryDirectory() as d:
        pcm = Path(d) / (Path(path).stem + ".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-c:a", "pcm_s16le", str(pcm)], check=True)
        uid = upload(pcm)
    req = urllib.request.Request(BASE + "/addon/v1/agent/transcribe", json.dumps({"task": "speech.asr.transcribe", "content_language": "ja", "input": {"upload_id": uid}}).encode(), {"content-type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=900))
    res = r.get("result") or {}
    return res.get("text") or "", res.get("segments") or []


ACCEPT = {k: v for k, v in json.loads((ROOT / "story/demo/voice_accept.json").read_text()).items() if k != "_"}


def check(path, text, key=None):
    asr, seg = transcribe(path)
    sim, ln = score(text, asr)
    ok = sim >= SIM_MIN and LEN_MIN <= ln <= LEN_MAX
    if not ok and key in ACCEPT and (ACCEPT[key].startswith("!") or (sim >= 0.7 and LEN_MIN <= ln <= LEN_MAX)):
        ok = "例外"  # story/demo/voice_accept.json（固有名詞の聞き違いだけと確かめた行）
    return {"asr": asr, "sim": sim, "len": ln, "ok": ok, "segments": seg}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--out")
    a = ap.parse_args()
    paths = []
    for p in a.paths or [ROOT / ".runtime/demo-sd/ChaosHead/demo/voice"]:
        p = Path(p)
        paths += sorted(p.glob("*.wav")) if p.is_dir() else [p]
    text = lines()
    out = {}
    for p in paths:
        r = check(p, text[p.stem], p.stem)
        out[p.stem] = r
        print(p.stem, "例外で合格" if r["ok"] == "例外" else "合格" if r["ok"] else "不合格", r["sim"], r["len"], r["asr"][:50], flush=True)
    if a.out:
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1))
    bad = [k for k, v in out.items() if not v["ok"]]
    print(f"{len(out)} 行のうち 不合格 {len(bad)}: {' '.join(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
