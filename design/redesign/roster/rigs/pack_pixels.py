"""Pack layers from reviewed masks without altering the source pixels."""
import base64
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

def pack(output, unit, source_path, cuts, order, variable, base_name='chassis'):
    source = Image.open(source_path).convert('RGBA')
    alpha = source.getchannel('A')
    remaining = Image.new('L', source.size, 255)
    layers = {}
    for name, pivot, polygon in cuts:
        mask = Image.new('L', source.size)
        ImageDraw.Draw(mask).polygon(polygon, fill=255)
        layers[name] = (pivot, ImageChops.multiply(mask, remaining))
        remaining = ImageChops.subtract(remaining, mask)
    layers[base_name] = ((128, 154), remaining)

    records = {}
    payload = {}
    rest = Image.new('RGBA', source.size)
    for name in order:
        pivot, mask = layers[name]
        layer = source.copy()
        layer.putalpha(ImageChops.multiply(alpha, mask))
        box = layer.getchannel('A').getbbox()
        if box is None:
            raise ValueError(f'Empty part: {name}')
        left, top, _, _ = box
        tile = layer.crop(box)
        rest.alpha_composite(tile, (left, top))
        target = output / f'{name}.png'
        tile.save(target)
        raw = target.read_bytes()
        records[name] = dict(path=target.name, origin=[left, top],
                             pivot=[pivot[0]-left, pivot[1]-top],
                             size=list(tile.size), sha256=hashlib.sha256(raw).hexdigest())
        payload[name] = dict(records[name], src='data:image/png;base64,' + base64.b64encode(raw).decode())
    for a, b in zip(source.getdata(), rest.getdata()):
        if (a[3] or b[3]) and a != b:
            raise ValueError('Rest pose differs from original pixels')
    manifest = dict(unit=unit, source=f"../../sprites/{source_path.name}",
                    sourceSha256=hashlib.sha256(source_path.read_bytes()).hexdigest(),
                    drawOrder=list(records), parts=records)
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (output / 'parts.js').write_text(f'const {variable}=' + json.dumps(payload) + ';\n')
    print(f'{unit}: {len(records)} transparent parts, pixel-identical rest pose')
