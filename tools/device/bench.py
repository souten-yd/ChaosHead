#!/usr/bin/env python3
"""固定シナリオ（64 体＋最大負荷の粒子・要塞装備）の統計を取る。
  bench.py --port P --sec 30 [--present full|diff|dma] [--rle on|off] [--cap 0] [--json out.json]
  bench.py --port P --sec 20 --matrix        full/diff/dma × RLE off/on を総当たりして表にする
fps の上限（--cap 0 = 制限なし）は既定で 0。実機の最大能力を見る。30 FPS の達成かどうかは interval_ms の p95・p99 で判断する。
"""
import argparse, json, time
from chaosdev import Dev, add_port_arg


def run(d, sec, present, rle, cap):
    for c in ("present " + present, "rle on 512" if rle else "rle off", "cap %d" % cap):
        r = d.cmd(c)
        if not r.startswith("OK"):
            raise SystemExit("%s -> %s" % (c, r))
    r = d.cmd("bench %g" % sec)
    if not r.startswith("OK"):
        raise SystemExit("bench -> " + r)
    end = time.time() + sec + 30
    while time.time() < end:
        ln = d.readline(timeout=2.0)
        if ln.startswith(b"BENCH "):
            return json.loads(ln[6:])
        if ln.startswith(b"ERR"):
            raise SystemExit(ln.decode())
    raise SystemExit("bench の結果が来ない")


def row(tag, j):
    i, w, s = j["interval_ms"], j["work_ms"], j["sections_ms"]
    return "%-14s fps %5.1f  interval avg %5.1f p95 %5.1f p99 %5.1f max %6.1f | work avg %5.1f | upd %4.1f drw %4.1f push %4.1f sd %4.1f aud %4.1f | units %2d imgSD %d psram_min %dK big %dK" % (
        tag, j["fps"], i["avg"], i["p95"], i["p99"], i["max"], w["avg"], s["update"]["avg"], s["draw"]["avg"], s["push"]["avg"], s["sd"]["avg"], s["audio"]["avg"],
        j["units"], j["battle_image_sd_reads"], j["psram"]["min_since_reset"] // 1024, j["psram"]["largest_min_since_reset"] // 1024)


ap = argparse.ArgumentParser()
add_port_arg(ap)
ap.add_argument("--sec", type=float, default=30)
ap.add_argument("--present", default="full", choices=["full", "diff", "dma"])
ap.add_argument("--rle", default="off", choices=["on", "off"])
ap.add_argument("--cap", type=int, default=0)
ap.add_argument("--matrix", action="store_true")
ap.add_argument("--json")
a = ap.parse_args()
d = Dev(a.port)
results = {}
try:
    combos = [(p, r) for p in ("full", "diff", "dma") for r in ("off", "on")] if a.matrix else [(a.present, a.rle)]
    for p, r in combos:
        j = run(d, a.sec, p, r == "on", a.cap)
        results["%s/rle-%s" % (p, r)] = j
        print(row("%s rle-%s" % (p, r), j), flush=True)
finally:
    d.close()
if a.json:
    json.dump(results, open(a.json, "w"), indent=1)
