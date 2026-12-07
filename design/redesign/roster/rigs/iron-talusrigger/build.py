"""Cut the illustrated Talus Rigger into a chassis and a three-joint arm."""
import base64
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / '../../sprites/iron-talusrigger.png'
# Cut the moving assembly around the shoulder, elbow and wrist housings.
CUTS = (
    ('claw', (215, 78), [(188, 78), (210, 73), (225, 69), (255, 71), (255, 125), (188, 125)]),
    ('forearm', (178, 43), [(177, 24), (240, 24), (240, 75), (210, 78), (184, 59), (174, 51)]),
    ('boom', (126, 67), [(106, 53), (134, 39), (176, 25), (184, 49), (147, 67), (136, 74), (108, 74)]),
)


def build():
    source = Image.open(SOURCE).convert('RGBA')
    alpha = source.getchannel('A')
    remaining = Image.new('L', source.size, 255)
    layers = {}
    for name, pivot, polygon in CUTS:
        mask = Image.new('L', source.size)
        ImageDraw.Draw(mask).polygon(polygon, fill=255)
        layers[name] = (pivot, ImageChops.multiply(mask, remaining))
        remaining = ImageChops.subtract(remaining, mask)
    layers['chassis'] = ((128, 154), remaining)

    records = {}
    payload = {}
    rest = Image.new('RGBA', source.size)
    for name in ('chassis', 'boom', 'forearm', 'claw'):
        pivot, mask = layers[name]
        layer = source.copy()
        layer.putalpha(ImageChops.multiply(alpha, mask))
        box = layer.getchannel('A').getbbox()
        if box is None:
            raise ValueError(f'Empty part: {name}')
        left, top, _, _ = box
        tile = layer.crop(box)
        rest.alpha_composite(tile, (left, top))
        target = ROOT / f'{name}.png'
        tile.save(target)
        raw = target.read_bytes()
        records[name] = dict(path=target.name, origin=[left, top],
                             pivot=[pivot[0]-left, pivot[1]-top],
                             size=list(tile.size), sha256=hashlib.sha256(raw).hexdigest())
        payload[name] = dict(records[name], src='data:image/png;base64,' + base64.b64encode(raw).decode())
    for a, b in zip(source.getdata(), rest.getdata()):
        if (a[3] or b[3]) and a != b:
            raise ValueError('Rest pose differs from original pixels')
    manifest = dict(unit='iron-talusrigger', source='../../sprites/iron-talusrigger.png',
                    sourceSha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                    drawOrder=list(records), parts=records)
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (ROOT / 'parts.js').write_text('const talusParts=' + json.dumps(payload) + ';\n')
    print('Four transparent parts, pixel-identical rest pose')


if __name__ == '__main__':
    build()
