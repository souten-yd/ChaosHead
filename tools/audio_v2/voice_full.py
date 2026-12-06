#!/usr/bin/env python3
"""新しい版の台本（story/rewrite）の全台詞の声を作る。生成物はリポジトリの外に置く。
使い方: python3 -I tools/audio_v2/voice_full.py <story/rewrite のある根> <出力フォルダ> [話者 id ...]
- 台詞: prologue・chapter01〜10・transit。key は <ファイル>/<作戦>/<場面>/<行>（transit は transit/<id>/<行>）。
- 読み: story/rewrite/tts_readings.json（長い語から当てる）と docs/STORY_TTS_READINGS.md の記号の決まり。
  …… は間・〈……〉は長い間・《》は読まない（無線の印。radio=true を記録し後の加工で無線の質感）・『』は読む・
  〈コッ……コッ〉などオトツノの打音は声にしない（打音だけの行は sfx として記録し飛ばす）。
- 配役: tools/audio_v2/voice_cast_all.json（expansion の人物は exp_<id> を先に引く）＋ cast_additions.json。
  試聴の見本で作った声（voices.json）はそのまま使う。新しく作る声は見本の文を短い「はい。わかりました。」にして混入を防ぐ。
- 関門: 書き起こしの長さの比 >1.12 か近さ <0.6 なら句読点を変えて最大 3 回。通らない行は rejected として残す（採らない）。
  近さ <0.8 は needsReview（読みを耳で確かめる）。
- GPU: 1 行ごとに card0 の空きが MIN_FREE_GIB 以上か確かめてから投げる（導入班の評価と分け合う）。radiance は起こさない。
- ログは 1 行 1 件の JSON（log.jsonl）に足していく。途中で止めても続きから再開できる。STOP ファイルで止まる。
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from voice_gen import BASE, post, wait, score  # noqa: E402

MIN_FREE_GIB = float(os.environ.get("MIN_FREE_GIB", "4"))
SAFE_SAMPLE = "はい。わかりました。"
KNOCK = re.compile(r"〈[コッ…ッ\s、。]*〉")


def vram_free_gib():
    try:
        out = subprocess.run(["rocm-smi", "--showmeminfo", "vram", "--json"], capture_output=True, text=True, timeout=30).stdout
        d = json.loads(out)["card0"]
        return (int(d["VRAM Total Memory (B)"]) - int(d["VRAM Total Used Memory (B)"])) / 2**30
    except Exception:
        return 99.0


def wait_free():
    t0 = time.time()
    while vram_free_gib() < MIN_FREE_GIB:
        if time.time() - t0 > 600 and int(time.time() - t0) % 600 < 16:
            print("waiting for VRAM", round(vram_free_gib(), 1), flush=True)
        time.sleep(15)


def collect(rw):
    lines = []
    for name in ["prologue"] + [f"chapter{i:02d}" for i in range(1, 11)]:
        d = json.loads((rw / f"{name}.json").read_text())
        if name == "prologue":
            for i, l in enumerate(d["lines"]):
                lines.append((f"prologue/{i}", l[0], l[1]))
            continue
        for st in d["stages"]:
            for scene, ls in st.get("scenes", {}).items():
                for i, l in enumerate(ls):
                    if isinstance(l, list) and len(l) >= 2:
                        lines.append((f"{name}/{st['stage']:02d}/{scene}/{i}", l[0], l[1]))
            # scenes 以外に台詞を持つ場合（分岐など）も拾う
            for k, v in st.items():
                if k == "scenes":
                    continue
                for path, sp, tx in walk(v, [f"{name}/{st['stage']:02d}/{k}"]):
                    lines.append((path, sp, tx))
    for t in json.loads((rw / "transit.json").read_text()):
        for i, l in enumerate(t["lines"]):
            lines.append((f"transit/{t['id']}/{i}", l["speaker"], l["text"]))
    return lines


def walk(o, path):
    if isinstance(o, list):
        if len(o) >= 2 and isinstance(o[0], str) and isinstance(o[1], str) and re.fullmatch(r"f\d+_\d+", o[0]):
            yield "/".join(path), o[0], o[1]; return
        for i, x in enumerate(o):
            yield from walk(x, path + [str(i)])
    elif isinstance(o, dict):
        if "speaker" in o and "text" in o:
            yield "/".join(path), o["speaker"], o["text"]; return
        for k, v in o.items():
            yield from walk(v, path + [k])


def tts_text(text, readings):
    radio = text.strip().startswith("《") and text.strip().endswith("》")  # 行ごと《》で包んだ行だけが無線。語の《》は名前の印
    t = KNOCK.sub("", text)
    t = t.replace("〈……〉", "。……。").replace("――", "…").replace("《", "").replace("》", "").replace("『", "").replace("』", "")
    for term, reading in readings:
        t = t.replace(term.replace("《", "").replace("》", ""), reading)
    t = re.sub(r"^[\s。、…]+", "", t).strip()
    return t, radio


def cast_for(sid, cast, adds):
    c = cast.get("exp_" + sid) or cast.get(sid)
    if c:
        return {"id": sid, "name": c["name"], "description": c["description"], "seed": c["seed"], "post": c.get("post", "none"), "cast_id": c["id"]}
    a = adds.get(sid)
    if a:
        return {"id": sid, "name": a["name"], "description": a["description"], "seed": zlib.crc32(sid.encode()) % 2147483647, "post": a["post"], "cast_id": sid}
    return None


ADD_DESC = {  # cast_additions.json に声の注文文が無いので、話し方の欄から起こした
    "f0_20": ("A 14-year-old Japanese girl. Bright, quick, chatty voice, slightly breathless; sings softly when scared.", "none"),
    "f3_10": ("A crystalline being speaking Japanese, with a clear, faintly chime-like timbre. Very old and very slow, long luminous pauses between phrases, gentle and grave.", "glass"),
    "f4_10": ("A 10-year-old Japanese child born in orbit. Curious, quick questions, precise with numbers, clear light voice.", "radio_band"),
    "f6_10": ("A 22-year-old Japanese young man, fused bio-prosthetic body. Small hesitant voice, soft and shy.", "none"),
    "f10_10": ("A swarm-mind insect speaking Japanese, with a thin, clicking, precise delivery. A lone individual, speaks in short separated syllables.", "none"),
    "f5_10": ("A plant-symbiont youth speaking Japanese, with a soft, breathy, gentle quality. Polite but slightly awkward phrasing, earnest.", "breath_chorus"),
}


def main():
    root, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    only = set(sys.argv[3:])
    rw = root / "story/rewrite"
    out.mkdir(parents=True, exist_ok=True)
    readings = sorted(((r["term"], r["reading"]) for r in json.loads((rw / "tts_readings.json").read_text())["readings"]), key=lambda x: -len(x[0]))
    cast = {c["id"]: c for c in json.loads((HERE / "voice_cast_all.json").read_text())["cast"]}
    adds = {}
    for a in json.loads((rw / "cast_additions.json").read_text())["characters"]:
        desc, postk = ADD_DESC.get(a["id"], ("A Japanese speaker, natural voice.", "none"))
        adds[a["id"]] = {**a, "description": desc, "post": postk}
    sample = {c["id"]: c for c in json.loads((HERE / "voices.json").read_text())["cast"]}
    lines = collect(rw)
    logp = out / "log.jsonl"
    done = set()
    if logp.exists():
        for l in logp.read_text().splitlines():
            r = json.loads(l)
            if r.get("status") in ("ok", "rejected", "sfx", "skipped"):
                done.add(r["key"])
    (out / "lines.json").write_text(json.dumps([{"key": k, "speaker": s, "text": t} for k, s, t in lines], ensure_ascii=False, indent=0))
    existing = {v.get("name"): v for v in post("/addon/v1/agent/voice/list", {}).get("voices", [])}
    vids = {}
    log = logp.open("a")
    n_ok = n_rej = 0
    t_start = time.time()
    for idx, (key, sid, text) in enumerate(lines):
        if key in done or (only and sid not in only):
            continue
        if (out / "STOP").exists():
            print("STOP file found", flush=True); return
        tt, radio = tts_text(text, readings)
        if not re.search(r"[ぁ-んァ-ヶ一-龠A-Za-z0-9]", tt):
            log.write(json.dumps({"key": key, "speaker": sid, "text": text, "status": "sfx", "note": "沈黙（〈……〉）か打音だけの行。声にしない"}, ensure_ascii=False) + "\n"); log.flush(); continue
        if sid not in vids:
            s = sample.get(sid)
            if s:  # 試聴の見本で作った声をそのまま使う
                vname = f"ChaosHead {s['id']} {s['name']}" + (f" r{s['rev']}" if s.get("rev") else "")
                c = {"id": sid, "name": s["name"], "post": s.get("post", "none"), "description": s["description"], "seed": s["seed"], "sample_text": s.get("sample_text")}
            else:
                c = cast_for(sid, cast, adds)
                if not c:
                    log.write(json.dumps({"key": key, "speaker": sid, "text": text, "status": "skipped", "note": "配役表に無い話者"}, ensure_ascii=False) + "\n"); log.flush(); continue
                c["sample_text"] = SAFE_SAMPLE
                vname = f"ChaosHead full {sid} {c['name']}"
            v = existing.get(vname)
            if not v:
                wait_free()
                v = wait(post("/addon/v1/agent/voice/create", {"name": vname, "method": "design", "languages": ["ja"], "description": c["description"],
                                                               "seed": c["seed"], "emotions": ["neutral", "anger"], "sample_text": c["sample_text"]}))
                v = v.get("result") if isinstance(v.get("result"), dict) and v["result"].get("voice_id") else v
                print(sid, c["name"], "voice", v.get("voice_id"), flush=True)
            if not v.get("voice_id"):
                log.write(json.dumps({"key": key, "speaker": sid, "text": text, "status": "error", "error": str(v)[:300]}, ensure_ascii=False) + "\n"); log.flush(); continue
            vids[sid] = (v["voice_id"], c)
        vid, c = vids[sid]
        best = None
        for attempt in range(3):
            t = [tt, "……" + tt, tt.replace("、", "。")][attempt]
            wait_free()
            t0 = time.time()
            res = wait(post("/addon/v1/agent/generate", {"task": "speech.tts.synthesize", "content_language": "ja", "quality": "quality",
                                                         "input": {"text": t, "voice_id": vid, "emotion": "neutral"}}))
            if not res.get("asset_id"):
                best = {"status": "error", "error": str(res.get("error"))[:300], "tts_text": t}
                break
            with urllib.request.urlopen(f"{BASE}/addon/v1/assets/{urllib.parse.quote(res['asset_id'], safe='')}/download", timeout=120) as r:
                data = r.read()
            asr = wait(post("/addon/v1/agent/transcribe", {"task": "speech.asr.transcribe", "content_language": "ja", "input": {"asset_id": res["asset_id"]}}))
            asr_t = (asr.get("result") or {}).get("text") or asr.get("text") or asr.get("result")
            sim, ratio = score(t, asr_t)
            rec = {"tts_text": t, "asr": asr_t, "asrSimilarity": sim, "asrLengthRatio": ratio, "attempt": attempt + 1, "elapsed": round(time.time() - t0, 1), "data": data}
            ok = ratio <= 1.12 and sim >= 0.6
            if best is None or (ok and best.get("status") != "ok") or (not ok and best.get("status") != "ok" and sim > best.get("asrSimilarity", 0)):
                best = {**rec, "status": "ok" if ok else "rejected"}
            if ok:
                break
        data = best.pop("data", None)
        rec = {"key": key, "speaker": sid, "name": c["name"], "voice_id": vid, "post": c.get("post"), "radio": radio, "text": text, **best}
        if best["status"] == "ok":
            p = out / "wav" / (key.replace("/", "__") + ".wav")
            p.parent.mkdir(exist_ok=True)
            p.write_bytes(data)
            rec["wav"] = str(p.relative_to(out))
            rec["needsReview"] = rec["asrSimilarity"] < 0.8
            n_ok += 1
        elif best["status"] == "rejected":
            rec["reason"] = "混入・暴走（書き起こしが元の文より長い）" if rec.get("asrLengthRatio", 0) > 1.12 else "書き起こしが元の文と離れている"
            n_rej += 1
        log.write(json.dumps(rec, ensure_ascii=False) + "\n"); log.flush()
        if (n_ok + n_rej) % 25 == 0:
            print(f"{time.strftime('%H:%M')} {idx + 1}/{len(lines)} ok {n_ok} rejected {n_rej} {round((time.time() - t_start) / max(1, n_ok + n_rej), 1)}s/行", flush=True)
    print("done ok", n_ok, "rejected", n_rej, flush=True)


if __name__ == "__main__":
    main()
