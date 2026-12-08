"""Codex's roster sprites (design/redesign/roster, static paintings) for the browser battle.

story/roster_placement.json says which stage shows which sprite in which role (boss / enemy base /
the look of one enemy unit type). This module crops each placed sprite to its opaque pixels, scales it
to the role's size (two device pixels per world pixel, the PC zoom; WebP to keep the 95 MB browser ZIP in budget)
and returns the table the game reads as DATA.codexRoster. Only the look changes: the kernel's unit keeps
its stats, so CoreS3 (which draws the original art) plays the same battle.
"""
from pathlib import Path
import base64, io, json

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / 'design/redesign/roster'
PLACEMENT = ROOT / 'story/roster_placement.json'
PIXELS_PER_WORLD = 2
ALPHA_EDGE = 24  # the paintings fade out; below this the pixel is background haze


def load(root=ROOT):
    placement = json.loads((root / 'story/roster_placement.json').read_text())
    manifest = {r['id']: r for r in json.loads((root / 'design/redesign/roster/manifest.json').read_text())['records']}
    catalog = json.loads((root / 'runtime/catalog.json').read_text())
    return placement, manifest, catalog


def role_of(sprite_id, use, manifest):
    """use: 'boss' | 'base' | 'skin'. A midboss painting used as an ordinary unit is drawn 'large'."""
    category = manifest[sprite_id]['category']
    if use == 'base':
        return 'base'
    if use == 'boss':
        return 'boss' if category == 'boss' else 'midboss'
    return 'large' if category in ('midboss', 'boss') else 'unit'


def check(root=ROOT):
    """Placement errors (empty list = fine). Used by build and by tests/test_codex_roster.py."""
    placement, manifest, catalog = load(root)
    units = {u['key']: u for u in catalog['units'] + catalog.get('additions', [])}
    stages = {row[0]: row for row in catalog['stages']}
    errors = []
    for stage, row in placement['stages'].items():
        n = int(stage)
        if n not in stages:
            errors.append(f'{stage}: no such stage')
            continue
        st = stages[n]
        if 'boss' in row:
            if not st[6]:
                errors.append(f'{stage}: boss sprite on a stage without a large unit (bossPercent 0)')
            if manifest.get(row['boss'], {}).get('category') not in ('boss', 'midboss'):
                errors.append(f'{stage}: {row["boss"]} is not a boss or midboss painting')
        if 'base' in row and manifest.get(row['base'], {}).get('category') not in ('fortress', 'boss', 'midboss'):
            errors.append(f'{stage}: {row["base"]} is not a fortress (or guardian) painting')
        enemy_ids = set(st[7])
        for key, sprite in row.get('skins', {}).items():
            unit = units.get(key)
            if not unit or unit['side'] != 'enemy':
                errors.append(f'{stage}: {key} is not an enemy unit')
                continue
            if unit['runtimeKey'] not in enemy_ids:
                errors.append(f'{stage}: {key} is not in this stage\'s enemy list')
        for sprite in [row.get('boss'), row.get('base'), *row.get('skins', {}).values()]:
            if sprite and sprite not in manifest:
                errors.append(f'{stage}: {sprite} is not in design/redesign/roster/manifest.json')
            elif sprite and not (root / 'design/redesign/roster' / manifest[sprite]['path']).is_file():
                errors.append(f'{stage}: {sprite} picture is missing')
            elif sprite and sprite not in placement['sprites']:
                errors.append(f'{stage}: {sprite} has no entry in "sprites" (label, facing)')
    return errors


def build(root=ROOT):
    from PIL import Image
    errors = check(root)
    if errors:
        raise SystemExit('story/roster_placement.json: ' + '; '.join(errors))
    placement, manifest, catalog = load(root)
    index = {u['key']: i for i, u in enumerate(catalog['units'] + catalog.get('additions', []))}
    sizes = placement['sizes']
    uses = {}
    stages = {}
    for stage, row in placement['stages'].items():
        out = {}
        if 'boss' in row:
            out['boss'] = row['boss']; uses.setdefault(row['boss'], set()).add(role_of(row['boss'], 'boss', manifest))
        if 'base' in row:
            out['base'] = row['base']; uses.setdefault(row['base'], set()).add('base')
        if row.get('skins'):
            out['skins'] = {}
            for key, sprite in row['skins'].items():
                out['skins'][str(index[key])] = sprite
                uses.setdefault(sprite, set()).add(role_of(sprite, 'skin', manifest))
        stages[stage] = out
    sprites = {}
    for sprite, roles in sorted(uses.items()):
        record = manifest[sprite]
        image = Image.open(root / 'design/redesign/roster' / record['path']).convert('RGBA')
        box = image.getchannel('A').point(lambda a: 255 if a > ALPHA_EDGE else 0).getbbox()
        image = image.crop(box)
        options = placement['sprites'][sprite]
        for role in sorted(roles):
            limit = sizes[role]
            scale = min(limit['height'] / image.height, limit['width'] / image.width)
            world = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
            pixels = image.resize((world[0] * PIXELS_PER_WORLD, world[1] * PIXELS_PER_WORLD), Image.LANCZOS)
            data = io.BytesIO(); pixels.save(data, 'WEBP', quality=80, method=6)
            sprites[sprite + '/' + role] = dict(
                src='data:image/webp;base64,' + base64.b64encode(data.getvalue()).decode(),
                w=world[0], h=world[1], role=role, name=record['name'], label=options.get('label', sprite.upper()),
                facing=options.get('facing', 'right'), air=bool(options.get('air')), lift=options.get('lift', 0))
    return dict(sprites=sprites, stages=stages,
                roles={sprite: sorted(roles) for sprite, roles in uses.items()})


if __name__ == '__main__':
    errors = check()
    print('\n'.join(errors) if errors else f"story/roster_placement.json: {len(json.loads(PLACEMENT.read_text())['stages'])} stages placed, 0 errors")
    raise SystemExit(1 if errors else 0)
