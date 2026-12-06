"""Bake Arc Index combat poses from the same four parts used in the browser."""
import hashlib
import json
import math
import struct
import zlib
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[4]
WIDTH, HEIGHT = 80, 60
SCALE = 0.35
CLIPS = (('idle', 4), ('move', 8), ('attack', 8), ('hit', 3), ('death', 8), ('victory', 4))


def layer(canvas, image, pivot, x, y, angle):
    # Inverse of translation, rotation and uniform scale in the browser renderer.
    c, s = math.cos(angle) / SCALE, math.sin(angle) / SCALE
    px, py = pivot
    transform = (c, s, px - c * x - s * y, -s, c, py + s * x - c * y)
    pixels = image.transform((WIDTH, HEIGHT), Image.Transform.AFFINE, transform, Image.Resampling.BICUBIC)
    canvas.alpha_composite(pixels)


def build():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    parts = {}
    for name, record in manifest['parts'].items():
        path = ROOT / record['path']
        if hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
            raise ValueError(f'Invalid source part: {path}')
        parts[name] = (Image.open(path).convert('RGBA'), record['pivot'])
    raw = bytearray()
    frames = Image.new('RGBA', (WIDTH * 35, HEIGHT))
    frame = 0
    for state, count in CLIPS:
        for index in range(count):
            phase = index / (count - 1)
            swing = math.sin(math.pi * phase)
            dash = 0.55 + 0.35 * math.sin(2 * math.pi * phase) if state == 'move' else 0
            charge = swing if state == 'attack' else 0
            scatter = swing if state == 'hit' else phase if state == 'death' else 0
            x = WIDTH / 2
            y = HEIGHT / 2 + 2 * math.sin(2 * math.pi * phase) + 10 * phase * (state == 'death')
            canvas = Image.new('RGBA', (WIDTH, HEIGHT))
            layer(canvas, *parts['crescent'], x + SCALE * (-35 - 21 * scatter + 9 * charge), y,
                  -0.45 * dash - 0.32 * scatter)
            layer(canvas, *parts['core'], x, y, math.sin(2 * math.pi * phase) * 0.13)
            layer(canvas, *parts['upper'], x + SCALE * (15 + 29 * scatter),
                  y + SCALE * (-27 - 24 * scatter + 15 * charge), 0.45 * dash + 0.7 * scatter + 0.36 * charge)
            layer(canvas, *parts['lower'], x + SCALE * (11 + 34 * scatter),
                  y + SCALE * (27 + 25 * scatter - 15 * charge), -0.48 * dash - 0.62 * scatter - 0.4 * charge)
            if state == 'death':
                canvas.putalpha(canvas.getchannel('A').point(lambda a: round(a * (1 - phase))))
            bounds = canvas.getchannel('A').point(lambda a: 255 if a >= 128 else 0).getbbox()
            if bounds and (bounds[0] == 0 or bounds[1] == 0 or bounds[2] == WIDTH or bounds[3] == HEIGHT):
                raise ValueError(f'Arc Index pose {frame} hits the frame edge')
            frames.alpha_composite(canvas, (frame * WIDTH, 0))
            for r, g, b, a in canvas.getdata():
                pixel = (r >> 3) << 11 | (g >> 2) << 5 | (b >> 3)
                raw.extend(struct.pack('<H', 0xf81f if a < 128 else 0xf81e if pixel == 0xf81f else pixel))
            frame += 1
    crc = zlib.crc32(raw)
    record = dict(path='arc-index.rgb', format='rgb565le-frames', width=WIDTH, height=HEIGHT,
                  frames=frame, bytes=len(raw), crc32=crc, sha256=hashlib.sha256(raw).hexdigest())
    (ROOT / record['path']).write_bytes(raw)
    frames.save(ROOT / 'cores3-preview.png')
    (ROOT / 'cores3.json').write_text(json.dumps(record, indent=2) + '\n')
    (REPO / 'runtime/ArcIndexArt.h').write_text(f'''#pragma once
#include <stdint.h>
namespace chaos {{
inline constexpr uint16_t kArcIndexKey=0x0300;
inline constexpr uint8_t kArcIndexWidth={WIDTH},kArcIndexHeight={HEIGHT},kArcIndexFrames={frame};
inline constexpr uint32_t kArcIndexBytes={len(raw)}, kArcIndexCrc={crc}u;
inline constexpr const char* kArcIndexPath="/ChaosHead/story/variants/arc-index.rgb";
}}
''')
    print(f'Arc Index: {frame} CoreS3 poses, {len(raw)} bytes')


if __name__ == '__main__':
    build()
