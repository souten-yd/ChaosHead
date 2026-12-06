#!/usr/bin/env python3
"""高速化の手法を 1 つずつ入/切して、同じステージ・同じ乱数の種で bench と通常戦闘を測る（無音）。
  measure_opts.py --port P --present dbufdiff --sec 15 --stage 40 --configs base,cull,bgcache,hud2,hot,lod,substep,base --json out.json
configs の名前: base（全部切）/ 単独の手法名 / "a+b"（組み合わせ）。各設定のあと戦闘中に `drawcmp opt`（手法を全部切った描画との画素差）も記録する。
"""
import argparse, json, re, time
from chaosdev import Dev, add_port_arg

ap = argparse.ArgumentParser()
add_port_arg(ap)
ap.add_argument("--present", default="dbufdiff")
ap.add_argument("--sec", type=float, default=15)
ap.add_argument("--stage", type=int, default=40)
ap.add_argument("--configs", required=True)
ap.add_argument("--json")
a = ap.parse_args()
d = Dev(a.port, timeout=10)
ALL = ["cull", "bgcache", "hud2", "hot", "lod", "substep"]
res = {}


def row(tag, j, diff):
    i, s = j["interval_ms"], j["sections_ms"]
    g = lambda k: s.get(k, {}).get("avg", 0)
    return "%-22s fps %5.1f int avg %5.1f p95 %5.1f p99 %5.1f max %6.1f | upd %4.1f draw %5.1f (bg %4.1f fort %4.1f units %5.1f fx %4.1f hud %4.1f) push %4.1f aud %4.1f | u %2d gaps %d int_min %dK %s" % (
        tag, j["fps"], i["avg"], i["p95"], i["p99"], i["max"], g("update"), g("draw"), g("draw_bg"), g("draw_fort"), g("draw_units"), g("draw_fx"), g("draw_hud"), g("push"), g("audio"),
        j["units"], j["audio_gaps"], j["internal"]["min_since_reset"] // 1024, diff)


try:
    d.cmd("mute on"); d.cmd("rle off"); d.cmd("cap 0"); d.cmd("seed 1"); d.cmd("present " + a.present)
    for cfg in a.configs.split(","):
        for o in ALL:
            d.cmd("opt %s off" % o)
        if cfg != "base":
            for o in cfg.split("+"):
                r = d.cmd("opt %s on" % o)
                if r.startswith("ERR"):
                    print(cfg, r)
        d.cmd("battle %d" % a.stage, timeout=30); d.cmd("auto on"); time.sleep(a.sec)
        j = d.stats()
        r = d.cmd("drawcmp opt", timeout=20)
        m = re.search(r"differing_pixels=(\d+)", r)
        diff = "drawcmp_opt=%s" % (m.group(1) if m else r)
        res[cfg + "/normal"] = j; print(row(cfg + " normal", j, diff), flush=True)
        d.cmd("bench %g" % a.sec)
        end = time.time() + a.sec + 30
        while time.time() < end:
            ln = d.readline(timeout=2)
            if ln.startswith(b"BENCH "):
                jb = json.loads(ln[6:]); res[cfg + "/bench"] = jb; print(row(cfg + " bench", jb, ""), flush=True); break
    for o in ALL:
        d.cmd("opt %s off" % o)
    d.cmd("present full"); d.cmd("cap 33"); d.cmd("seed 0")
finally:
    d.close()
if a.json:
    json.dump(res, open(a.json, "w"), indent=1)
