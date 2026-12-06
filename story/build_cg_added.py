"""Build the event CG that Claude added (kept apart from the authored ones).

    python3 story/build_cg_added.py

Reads  story/art/added/recipes.json   (what to make, from which picture, and why)
Writes story/cg/added/NNN.png|.rgb     (320x240 RGB PNG and little-endian RGB565, like build_cg.py)
       story/cg_added.json             (records with "author": "claude-added", method and source)
       story/evidence/added-cg-contact.png (added picture next to the authored one it replaces)

Never writes story/art/cg/, story/cg/NNN.* or story/cg_manifest.json (those belong to the authored set).
Methods:
  recrop   another framing of an authored atlas: "source" atlas, "rect" in atlas pixels (cropped, then fitted)
  painted  a new picture in story/art/added/: "source" path, fitted to 320x240
The "enabled" flag already in cg_added.json is kept (see story/cg_catalog.py for the switch).
"""
import hashlib
import json
import struct
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
from cg_catalog import ADDED_FIRST_ID, ADDED_LAST_ID  # noqa: E402


def rgb565(image):
    raw = bytearray()
    for r, g, b in image.getdata():
        raw.extend(struct.pack('<H', (r >> 3) << 11 | (g >> 2) << 5 | b >> 3))
    return bytes(raw)


def main():
    recipes = json.loads((ROOT / 'art/added/recipes.json').read_text())
    previous = ROOT / 'cg_added.json'
    enabled = json.loads(previous.read_text()).get('enabled', True) if previous.exists() else True
    records, seen = [], set()
    out_dir = ROOT / 'cg/added'
    out_dir.mkdir(parents=True, exist_ok=True)
    for pic in recipes['pictures']:
        pid = pic['id']
        if not ADDED_FIRST_ID <= pid <= ADDED_LAST_ID or pid in seen:
            raise ValueError(f'added CG id {pid} must be unique and within {ADDED_FIRST_ID}-{ADDED_LAST_ID}')
        seen.add(pid)
        source = (ROOT / pic['source']).resolve()
        if not source.is_relative_to(ROOT) or not source.is_file():
            raise ValueError(f'missing source {pic["source"]}')
        image = Image.open(source).convert('RGB')
        if pic['method'] == 'recrop':
            image = image.crop(tuple(pic['rect']))
        elif pic['method'] != 'painted':
            raise ValueError(f'unknown method {pic["method"]}')
        image = ImageOps.fit(image, (320, 240), Image.Resampling.LANCZOS)
        png = out_dir / f'{pid:03}.png'
        image.save(png)
        png.with_suffix('.rgb').write_bytes(rgb565(image))
        for path, fmt in [(png, 'rgb-png'), (png.with_suffix('.rgb'), 'rgb565le')]:
            raw = path.read_bytes()
            records.append(dict(id=pid, path=str(path.relative_to(ROOT)), format=fmt, width=320, height=240,
                                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), crc32=zlib.crc32(raw),
                                author='claude-added', method=pic['method'], source=pic['source'],
                                sourceRect=pic.get('rect'), sourceCell=pic.get('sourceCell'), scene=pic.get('scene'),
                                why=pic.get('why', '')))
    manifest = dict(version=1, author='claude-added', enabled=enabled,
                    note='Claude が足した CG。authored の cg_manifest.json とは別。切り替えは story/cg_catalog.py を参照。',
                    records=records)
    previous.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')

    pngs = [r for r in records if r['format'] == 'rgb-png']
    sheet = Image.new('RGB', (660, max(1, len(pngs)) * 262), (16, 22, 29))
    draw = ImageDraw.Draw(sheet)
    for row, rec in enumerate(pngs):
        y = row * 262
        cell = rec.get('sourceCell')
        if cell is not None and (ROOT / f'cg/{cell:03}.png').exists():
            sheet.paste(Image.open(ROOT / f'cg/{cell:03}.png'), (0, y))
            draw.text((4, y + 244), f'authored cg/{cell:03}', fill='white')
        sheet.paste(Image.open(ROOT / rec['path']), (340, y))
        draw.text((344, y + 244), f'claude-added {rec["path"]}  ({rec["scene"]})', fill=(255, 210, 120))
    (ROOT / 'evidence').mkdir(exist_ok=True)
    sheet.save(ROOT / 'evidence/added-cg-contact.png')
    print(f'{len(pngs)} added CG built (author claude-added, enabled={enabled})')


if __name__ == '__main__':
    main()
