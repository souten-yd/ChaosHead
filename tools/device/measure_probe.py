#!/usr/bin/env python3
"""RLE 描画の PSRAM 読みの割合を測る（無音）。`probe N`（1=4B/連を読むだけ 2=2B/連 3=展開の分岐だけ 5=2回読む）ごとに bench を回し draw_units を比べる。"""
import argparse, json, time
from chaosdev import Dev, add_port_arg
ap = argparse.ArgumentParser(); add_port_arg(ap)
ap.add_argument("--modes", default="0,1,2,3,5,0"); ap.add_argument("--sec", type=float, default=12); ap.add_argument("--json")
a = ap.parse_args(); d = Dev(a.port, timeout=10); res = {}
try:
    d.cmd("mute on"); d.cmd("rle off"); d.cmd("cap 0"); d.cmd("seed 1"); d.cmd("present dbufdiff")
    for m in a.modes.split(","):
        d.cmd("probe " + m); d.cmd("bench %g" % a.sec)
        end = time.time() + a.sec + 30
        while time.time() < end:
            ln = d.readline(timeout=2)
            if ln.startswith(b"BENCH "):
                j = json.loads(ln[6:]); s = j["sections_ms"]; g = lambda k: s.get(k, {}).get("avg", 0)
                res[m] = j; print("probe %s fps %5.1f draw %5.1f units %5.1f bg %4.1f fort %4.1f hud %4.1f push %4.1f u %d" % (m, j["fps"], g("draw"), g("draw_units"), g("draw_bg"), g("draw_fort"), g("draw_hud"), g("push"), j["units"]), flush=True); break
    d.cmd("probe 0")
finally:
    d.close()
if a.json: json.dump(res, open(a.json, "w"), indent=1)
