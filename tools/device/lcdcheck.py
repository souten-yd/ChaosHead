#!/usr/bin/env python3
"""canvas（描画した絵）と LCD の GRAM（readRectRGB で読み戻し）を、画面×転送方式ごとに比べて PNG と差の数を残す。
  lcdcheck.py --port socket://127.0.0.1:7781 --out evidence/device
"""
import argparse, os, time
from chaosdev import Dev, add_port_arg, take_shot, rgb565le_to_rgb888, png_rgb

ap = argparse.ArgumentParser()
add_port_arg(ap)
ap.add_argument("--out", default="evidence/device")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
d = Dev(a.port, timeout=10)
try:
    for scr in ("hangar", "battle"):
        for pm in ("full", "diff", "dma", "dbuf"):
            d.cmd("present " + pm)
            d.cmd("screen hangar")
            if scr == "battle":
                d.cmd("battle 20", timeout=30)
            time.sleep(3)
            if scr == "battle":
                d.cmd("auto off")
            d.ser.reset_input_buffer(); d.send("lcdcmp")
            lines = []
            end = time.time() + 20
            while time.time() < end:
                ln = d.readline(timeout=2).decode(errors="replace")
                if ln:
                    lines.append(ln)
                if ln.startswith("OK") or ln.startswith("ERR"):
                    break
            print("[%s/%s]" % (scr, pm)); print("\n".join(lines), flush=True)
            for tag, lcd in (("canvas", False), ("lcd", True)):
                w, h, data = take_shot(d, lcd=lcd)
                open(os.path.join(a.out, "lcd-%s-%s-%s.png" % (scr, pm, tag)), "wb").write(png_rgb(w, h, rgb565le_to_rgb888(data)))
    d.cmd("present full"); d.cmd("screen hangar")
finally:
    d.close()
