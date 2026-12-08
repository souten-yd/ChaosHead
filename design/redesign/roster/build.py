"""Crop the original industrial machine atlas into individual prototype sprites."""
import hashlib
from collections import Counter
from html import escape
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageOps
from painted_batches import load_batches, write_parts

ROOT = Path(__file__).resolve().parent


def build():
    categories = {'machines': '機械', 'wildlife': '生物', 'hybrid': '機械生物',
                  'fortress': '陸上要塞', 'midboss': '中ボス', 'boss': '大ボス'}
    factions = {row['key'] for row in json.loads(
        (ROOT.parents[2] / 'runtime/factions.json').read_text())}
    sources = json.loads((ROOT / 'atlases.json').read_text())
    output = ROOT / 'sprites'
    output.mkdir(exist_ok=True)
    records = []
    hashes = set()
    identities = set()
    batches = [
        (atlas_id, config, json.loads((ROOT / f'{atlas_id}.json').read_text()), ROOT / 'source' / f'{atlas_id}.png')
        for atlas_id, config in sources.items()
    ]
    production = {row['design']['id']: row for row in load_batches(ROOT)}
    originals = json.loads((ROOT / 'originals.json').read_text())
    for design in originals + [row['design'] for row in production.values()]:
        source = ROOT / 'source' / f"{design['id']}.png"
        with Image.open(source) as original:
            if 'A' not in original.getbands():
                raise ValueError(f'{source.name} must have an alpha channel')
            width, height = original.size
        config = {'size': [width, height], 'edges': [0, width], 'category': design['category']}
        batches.append((design['id'], config, [design], source))
    for atlas_id, config, designs, source in batches:
        category = config.get('category', atlas_id)
        if category not in categories:
            raise ValueError(f'Unknown category: {category}')
        atlas = Image.open(source).convert('RGBA')
        edges = config.get('edges')
        polygons = config.get('polygons')
        if list(atlas.size) != config['size']:
            raise ValueError(f'{atlas_id}: unexpected atlas dimensions')
        if polygons is not None:
            if len(polygons) != len(designs):
                raise ValueError(f'{atlas_id}: incorrect polygon count')
        elif (len(edges) != len(designs) + 1 or edges[0] != 0 or
              edges[-1] != atlas.width or edges != sorted(set(edges))):
            raise ValueError(f'{atlas_id}: invalid crop boundaries')
        for i, design in enumerate(designs):
            if design['id'] in identities or design['faction'] not in factions:
                raise ValueError(f"Invalid identity or faction: {design['id']}")
            identities.add(design['id'])
            role_category = design.get('category', category)
            if role_category not in categories:
                raise ValueError(f'Unknown design category: {role_category}')
            if polygons is not None:
                mask = Image.new('L', atlas.size)
                ImageDraw.Draw(mask).polygon([tuple(point) for point in polygons[i]], fill=255)
                rect = mask.getbbox()
                tile = atlas.crop(rect)
                alpha = ImageChops.multiply(tile.getchannel('A'), mask.crop(rect))
            else:
                left, right = edges[i:i + 2]
                inset = config.get('cellInset', 0)
                rect = (left + inset, inset, right - inset, atlas.height - inset)
                tile = atlas.crop(rect)
                alpha = tile.getchannel('A')
            alpha = alpha.point(lambda a: 0 if a < 24 else a)
            tile.putalpha(alpha)
            bounds = alpha.getbbox()
            if not bounds or alpha.getextrema()[0] != 0:
                raise ValueError(f"{design['id']} has no usable transparent sprite")
            sprite = ImageOps.contain(tile.crop(bounds), (240, 152), Image.Resampling.LANCZOS)
            canvas = Image.new('RGBA', (256, 160))
            canvas.alpha_composite(sprite, ((256 - sprite.width) // 2, 155 - sprite.height))
            path = output / f"{design['id']}.png"
            digest = hashlib.sha256(canvas.tobytes()).hexdigest()
            if digest in hashes:
                raise ValueError(f"Duplicate sprite: {design['id']}")
            hashes.add(digest)
            canvas.save(path)
            if design['id'] in production:
                write_parts(ROOT, production[design['id']], path)
            records.append(dict(design, category=role_category, path=path.relative_to(ROOT).as_posix(),
                                width=256, height=160, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                source=source.relative_to(ROOT).as_posix(), sourceRect=rect,
                                status='static-prototype'))
    counts = Counter(record['category'] for record in records)
    (ROOT / 'manifest.json').write_text(json.dumps(
        {'version': 2, 'targetPerCategory': 50, 'actualByCategory': dict(counts), 'records': records}, ensure_ascii=False, indent=2) + '\n')
    cards = {category: [] for category in categories}
    for record in records:
        rig_page = Path('rigs') / record['id'] / 'index.html'
        rig_link = f'<p><a href="{escape(rig_page.as_posix())}">可動試作を開く</a></p>' if (ROOT / rig_page).is_file() else ''
        cards[record['category']].append(
            f'<article><img src="{escape(record["path"])}" width="256" height="160" alt="{escape(record["name"])}">'
            f'<h2>{escape(record["name"])}</h2><p>{escape(record["role"])}</p>'
            f'<p>{escape(record["silhouette"])}</p><p>予定動作：{escape(record["motionPlan"])}</p>{rig_link}</article>'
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
        '<h1>勢力別スプライト試作</h1><p>側面の静止素材。予定動作は未実装です。</p>'
        + ''.join(f'<h2>{label}（{counts[category]} / 約50）</h2><section>'
                  + ''.join(cards[category]) + '</section>'
                  for category, label in categories.items()) + '</main></html>\n', encoding='utf-8')
    print(f'{len(records)} separate static roster sprites verified')


if __name__ == '__main__':
    build()
