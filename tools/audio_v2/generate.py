#!/usr/bin/env python3
"""SonicForge（ControlDeck の手元の音の生成）で v2 の音を作る。plan.json の項目を 1 つずつ作り、生の WAV と結果の記録を残す。
使い方: python3 generate.py <plan.json> <raw_dir> [id ...]
SonicForge は 127.0.0.1:9140（手元の常駐）。生成物は外へ出さない。"""
import json, sys, time, urllib.request, urllib.parse, pathlib
import os
BASE = os.environ.get("SONICFORGE_BASE", "http://127.0.0.1:9140")  # 0.8.0 の開発用は 9147
def post(path, body, timeout=1800):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {"state": "http_error", "error": e.read().decode()[:500]}
def get(path, timeout=60):
    with urllib.request.urlopen(BASE + path, timeout=timeout) as r: return r.read()
def free_vram_gb():
    import subprocess, re
    out = subprocess.run(["rocm-smi", "--showmeminfo", "vram"], capture_output=True, text=True).stdout
    tot = re.search(r"GPU\[0\].*Total Memory \(B\):\s*(\d+)", out); used = re.search(r"GPU\[0\].*Total Used Memory \(B\):\s*(\d+)", out)
    return (int(tot.group(1)) - int(used.group(1))) / 1e9 if tot and used else 99.0


def wait_for_vram(need_gb=22.0, tag=""):
    """音楽は全部載る（約 20 GiB）ときだけ投げる。足りないと SonicForge は int8 の道へ落ち、optimum 欠けで必ず失敗する（ISSUES に記録済み）。"""
    t0 = time.time(); said = False
    while free_vram_gb() < need_gb:
        if not said: print(tag, f"waiting for {need_gb} GB free VRAM (now {free_vram_gb():.1f})", flush=True); said = True
        time.sleep(20)
    if said: print(tag, f"VRAM free after {time.time() - t0:.0f}s", flush=True)


plan, raw = json.load(open(sys.argv[1])), pathlib.Path(sys.argv[2]); raw.mkdir(parents=True, exist_ok=True)
only = set(sys.argv[3:])
for it in plan["items"]:
    if only and it["id"] not in only: continue
    if (raw / "STOP").exists(): print("STOP file found; stopping before", it["id"], flush=True); break  # 区切りで止める（GPU を空ける）
    out = raw / f"{it['id']}.wav"; rec = raw / f"{it['id']}.json"
    if out.exists(): continue
    if it["kind"] == "bgm":
        body = {"task": "music.generate", "quality": "quality", "input": {"prompt": it["prompt"], "duration_sec": it["duration_sec"], "bpm": it["bpm"], "instrumental": True, "loop": it.get("loop", False)}}
    else:
        body = {"task": it["task"], **it["body"]}
    t0 = time.time()
    for attempt in range(8):  # HIP OOM など（他の班と GPU を分け合うとき）は、その曲だけ待ってやり直す
        if body["task"] == "music.generate":
            wait_for_vram(22.0, it["id"])
        res = post("/addon/v1/agent/generate", body)
        while res.get("state") in ("queued", "running", "pending"):
            time.sleep(5); res = json.loads(get(f"/addon/v1/jobs/{urllib.parse.quote(res['job_id'], safe='')}"))
        if res.get("asset_id") or res.get("state") in ("canceled", "http_error") or (raw / "STOP").exists():  # 頼み方の誤り（4xx）はやり直しても同じ
            break
        err = res.get("error") or res.get("detail") or ""
        print(it["id"], "retry after", str(err.get("message", err) if isinstance(err, dict) else err)[:200], flush=True)
        time.sleep(60)
    res["_elapsed_sec"] = round(time.time() - t0, 1); res["_request"] = body
    rec.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    if res.get("asset_id"):
        aid = res["asset_id"]
        out.write_bytes(get(f"/addon/v1/assets/{urllib.parse.quote(aid, safe='')}/download", 300))
    print(it["id"], res.get("state"), res.get("_elapsed_sec"), str((res.get("error") or {}).get("message", "") if isinstance(res.get("error"), dict) else res.get("error") or "")[:200], flush=True)
