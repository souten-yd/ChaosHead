"""Pack independent Arc Index parts with explicit local pivot coordinates."""
import base64
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
PARTS = (
    ('core', 64, 64, (32, 32)),
    ('crescent', 94, 128, (57, 64)),
    ('upper', 64, 52, (22, 33)),
    ('lower', 58, 64, (18, 25)),
)


def build():
    source = ROOT / 'source.png'
    atlas = Image.open(source).convert('RGBA')
    layout = json.loads((ROOT / 'layout.json').read_text())
    if list(atlas.size) != layout['size'] or len(layout['edges']) != len(PARTS) + 1:
        raise ValueError('Unexpected atlas layout')
    records = {}
    payload = {}
    for index, (name, width, height, pivot) in enumerate(PARTS):
        left, right = layout['edges'][index:index + 2]
        rectangle = (left, 0, right, atlas.height)
        part = atlas.crop(rectangle)
        alpha = part.getchannel('A').point(lambda value: 0 if value < 24 else value)
        if alpha.getextrema()[0] != 0 or not alpha.getbbox():
            raise ValueError(f'{name} is not a transparent cutout')
        part.putalpha(alpha)
        fitted = ImageOps.contain(part.crop(alpha.getbbox()), (width - 4, height - 4), Image.Resampling.LANCZOS)
        tile = Image.new('RGBA', (width, height))
        tile.alpha_composite(fitted, ((width - fitted.width) // 2, (height - fitted.height) // 2))
        path = ROOT / f'{name}.png'
        tile.save(path)
        raw = path.read_bytes()
        records[name] = dict(path=path.name, width=width, height=height, pivot=pivot,
                             sourceRect=rectangle, sha256=hashlib.sha256(raw).hexdigest())
        payload[name] = dict(records[name], src='data:image/png;base64,' + base64.b64encode(raw).decode())
    manifest = dict(unit='prism-arcindex', scope='browser-rig-preview',
                    source='source.png', sourceSha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    parts=records)
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (ROOT / 'parts.js').write_text('window.ArcIndexParts=' + json.dumps(payload) + ';\n')
    print('Four original Arc Index parts packed')


if __name__ == '__main__':
    build()
