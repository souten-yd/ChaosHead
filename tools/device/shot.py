#!/usr/bin/env python3
"""現在のフレームバッファ（320x240 RGB565）を PNG で保存する。  shot.py --port /dev/ttyACM0 out.png"""
import argparse
from chaosdev import Dev, add_port_arg, take_shot, rgb565le_to_rgb888, png_rgb

ap = argparse.ArgumentParser()
add_port_arg(ap)
ap.add_argument("out")
a = ap.parse_args()
d = Dev(a.port)
try:
    w, h, data = take_shot(d)
finally:
    d.close()
open(a.out, "wb").write(png_rgb(w, h, rgb565le_to_rgb888(data)))
print("saved", a.out, w, h)
