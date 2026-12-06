#!/usr/bin/env python3
"""bench（60 体）と通常戦闘の統計を、転送方式ごとに測って 1 つの表（と JSON）にする。
  measure.py --port socket://127.0.0.1:7781 --label 前 --presents full,diff,dma,dbuf --sec 20 --json out.json
通常戦闘は `battle N`（練習の装備・報酬なし）+ auto on を --sec 秒回した stats。bench は固定シナリオ。cap は 0（無制限）。
"""
import argparse, json, time
from chaosdev import Dev, add_port_arg

ap = argparse.ArgumentParser()
add_port_arg(ap)
ap.add_argument("--label", default="")
ap.add_argument("--presents", default="full,diff,dma")
ap.add_argument("--sec", type=float, default=20)
ap.add_argument("--stage", type=int, default=20)
ap.add_argument("--json")
a = ap.parse_args()
d = Dev(a.port, timeout=10)
out = {}


def row(tag, j):
    i, s = j["interval_ms"], j["sections_ms"]
    g = lambda k: s.get(k, {}).get("avg", 0)
    return "%-18s fps %5.1f int avg %5.1f p95 %5.1f p99 %5.1f | upd %4.1f draw %5.1f (bg %4.1f fort %4.1f units %5.1f fx %4.1f hud %4.1f) push %4.1f sd %3.1f aud %4.1f | u %2d gaps %d imgSD %d" % (
        tag, j["fps"], i["avg"], i["p95"], i["p99"], g("update"), g("draw"), g("draw_bg"), g("draw_fort"), g("draw_units"), g("draw_fx"), g("draw_hud"), g("push"), g("sd"), g("audio"),
        j["units"], j["audio_gaps"], j["battle_image_sd_reads"])


try:
    d.cmd("rle off"); d.cmd("cap 0")
    for p in a.presents.split(","):
        r = d.cmd("present " + p)
        if not r.startswith("OK"):
            print(p, r); continue
        # 通常戦闘
        d.cmd("battle %d" % a.stage, timeout=30); d.cmd("auto on"); time.sleep(a.sec)
        j = d.stats(); out["%s/normal" % p] = j; print(row("%s normal" % p, j) + "  [%s]" % a.label, flush=True)
        # bench
        r = d.cmd("bench %g" % a.sec)
        end = time.time() + a.sec + 30; got = None
        while time.time() < end:
            ln = d.readline(timeout=2)
            if ln.startswith(b"BENCH "):
                got = json.loads(ln[6:]); break
        if got:
            out["%s/bench" % p] = got; print(row("%s bench" % p, got) + "  [%s]" % a.label, flush=True)
    d.cmd("present full"); d.cmd("cap 33")
finally:
    d.close()
if a.json:
    json.dump(out, open(a.json, "w"), indent=1)
