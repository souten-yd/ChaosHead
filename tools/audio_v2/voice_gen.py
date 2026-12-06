#!/usr/bin/env python3
"""人物の声を作り（VoiceDesign・seed 固定）、見本の台詞を読ませ、書き起こして読みを確かめる。

使い方: python voice_gen.py <voices.json> <raw_dir> [人物 id ...]
- 声は SonicForge の sonic.voice.create（method=design）。description・既定の sample_text・seed の 3 つで決まるので再現できる。
- 読みの確認: 作った台詞を speech.asr.transcribe（手元の Whisper）で書き起こし、元の文と仮名に寄せて比べる。
  漢字の読み違い・固有名詞の誤りを拾うのが目的。一致率が低い台詞は readings の辞書で仮名に直して作り直す。
生成物は外へ出さない（SonicForge は手元の常駐）。
"""
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:9140"


def post(path, body, timeout=1800):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"state": "http_error", "error": {"message": e.read().decode()[:600]}}


def wait(res):
    while res.get("state") in ("queued", "running", "pending"):
        time.sleep(3)
        with urllib.request.urlopen(f"{BASE}/addon/v1/jobs/{urllib.parse.quote(res['job_id'], safe='')}", timeout=60) as r:
            res = json.load(r)
    return res


def tts_text(text, readings):
    for k, v in readings.items():
        text = text.replace(k, v["tts"])
    return text


def main():
    plan = json.load(open(sys.argv[1]))
    raw = pathlib.Path(sys.argv[2]); raw.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[3:])
    existing = {v.get("name"): v for v in post("/addon/v1/agent/voice/list", {}).get("voices", [])}
    log = []
    for c in plan["cast"]:
        if only and c["id"] not in only:
            continue
        vname = f"ChaosHead {c['id']} {c['name']}"
        v = existing.get(vname)
        if not v:
            t0 = time.time()
            v = wait(post("/addon/v1/agent/voice/create", {"name": vname, "method": "design", "languages": ["ja"],
                                                         "description": c["description"], "seed": c["seed"], "emotions": c["emotions"]}))
            print(c["id"], "voice", v.get("state"), v.get("voice_id") or (v.get("result") or {}).get("voice_id"), round(time.time() - t0, 1), (v.get("error") or {}).get("message", "")[:300], flush=True)
            v = v.get("result") if isinstance(v.get("result"), dict) and v["result"].get("voice_id") else v
        vid = v.get("voice_id")
        if not vid:
            log.append({"id": c["id"], "error": v}); continue
        for i, line in enumerate(c["lines"]):
            key = f"{c['id']}_{i:02d}"
            out = raw / f"{key}.wav"
            if out.exists():
                continue
            if (raw / "STOP").exists() or (raw.parent / "STOP").exists():
                print("STOP file found", flush=True); return
            text = tts_text(line["text"], plan["readings"])
            t0 = time.time()
            res = wait(post("/addon/v1/agent/generate", {"task": "speech.tts.synthesize", "content_language": "ja", "quality": "quality",
                                                         "input": {"text": text, "voice_id": vid, "emotion": line["emotion"]}}))
            el = round(time.time() - t0, 1)
            rec = {"key": key, "character": c["id"], "voice_id": vid, "text": line["text"], "tts_text": text, "emotion": line["emotion"],
                   "state": res.get("state"), "elapsed": el, "error": res.get("error")}
            if res.get("asset_id"):
                with urllib.request.urlopen(f"{BASE}/addon/v1/assets/{urllib.parse.quote(res['asset_id'], safe='')}/download", timeout=120) as r:
                    out.write_bytes(r.read())
                asr = wait(post("/addon/v1/agent/transcribe", {"task": "speech.asr.transcribe", "content_language": "ja", "input": {"asset_id": res["asset_id"]}}))
                rec["asr"] = (asr.get("result") or {}).get("text") or asr.get("text") or asr.get("result")
            log.append(rec)
            print(key, rec["state"], el, str(rec.get("asr"))[:80], flush=True)
    (raw / "voice_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
