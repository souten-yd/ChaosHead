"""Crop the original industrial machine atlas into individual prototype sprites."""
import hashlib
from html import escape
import json
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent


def build():
    source = ROOT / 'source/machines.png'
    atlas = Image.open(source).convert('RGBA')
    designs = json.loads((ROOT / 'machines.json').read_text())
    output = ROOT / 'sprites'
    output.mkdir(exist_ok=True)
    records = []
    hashes = set()
    if atlas.size != (2172, 724):
        raise ValueError("Unexpected source dimensions; review crop boundaries")
    edges = (0, 760, 1475, 2172)
    for i, design in enumerate(designs):
        left, right = edges[i:i + 2]
        tile = atlas.crop((left, 0, right, atlas.height))
        alpha = tile.getchannel('A').point(lambda a: 0 if a < 24 else a)
        tile.putalpha(alpha)
        bounds = alpha.getbbox()
        if not bounds or alpha.getextrema()[0] != 0:
            raise ValueError(f"{design['id']} has no usable transparent sprite")
        sprite = ImageOps.contain(tile.crop(bounds), (240, 152), Image.Resampling.LANCZOS)
        canvas = Image.new('RGBA', (256, 160))
        canvas.alpha_composite(sprite, ((256 - sprite.width) // 2, 155 - sprite.height))
        path = output / f"{design['id']}.png"
        canvas.save(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in hashes:
            raise ValueError(f"Duplicate sprite: {design['id']}")
        hashes.add(digest)
        records.append(dict(design, path=path.relative_to(ROOT).as_posix(), width=256, height=160,
                            sha256=digest, sourceRect=[left, 0, right, atlas.height], status='static-prototype'))
    (ROOT / 'manifest.json').write_text(json.dumps(
        {'version': 1, 'records': records}, ensure_ascii=False, indent=2) + '\n')
    cards = []
    for record in records:
        cards.append(
            f'<article><img src="{escape(record["path"])}" width="256" height="160" alt="{escape(record["name"])}">'
            f'<h2>{escape(record["name"])}</h2><p>{escape(record["role"])}</p>'
            f'<p>{escape(record["silhouette"])}</p><p>予定動作：{escape(record["motionPlan"])}</p></article>'
        )
    (ROOT / 'index.html').write_text(
        '<!doctype html><html lang="ja"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>ChaosHead 機体試作</title>'
        '<style>body{margin:0;background:#121a23;color:#e2e8eb;font:16px system-ui}'
        'main{padding:24px;max-width:1000px;margin:auto}a{color:#97d9e5}'
        'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(256px,1fr));gap:12px}'
        'article{background:#20303c;padding:14px}img{display:block;max-width:100%;object-fit:contain;background:#131d26}'
        'h2{font-size:19px}</style><main><a href="../index.html">再設計プレビュー</a>'
        '<h1>機体試作</h1><p>側面の静止素材。予定動作は未実装です。</p><section>'
        + ''.join(cards) + '</section></main></html>\n', encoding='utf-8')
    print(f'{len(records)} separate static machine sprites verified')


if __name__ == '__main__':
    build()
