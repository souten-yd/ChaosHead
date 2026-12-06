"""Convert the original expansion atlases into checked campaign-style portrait assets."""
import hashlib
import json
import struct
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
SIDE = 160


def build():
    characters = json.loads((ROOT / 'characters.json').read_text())
    records = []
    canonical = json.loads((ROOT.parent / 'characters.json').read_text())
    identities = {character['id'] for character in canonical}
    factions = {entry['id']: entry['key'] for entry in
                json.loads((ROOT.parents[1] / 'runtime/factions.json').read_text())}
    cells = set()
    portrait_hashes = set()
    originals = {}
    for character in characters:
        identity = character['id']
        if identity in identities:
            raise ValueError(f'Duplicate expansion identity: {identity}')
        identities.add(identity)
        faction = character['factionKey']
        cell = character['portraitCell']
        if factions.get(character['faction']) != faction or not 0 <= cell < 10:
            raise ValueError(f'Invalid faction or cell for {identity}')
        if (faction, cell) in cells:
            raise ValueError(f'Duplicate source cell: {faction}/{cell}')
        cells.add((faction, cell))
        source = Path('source') / f'{faction}.png'
        if not (ROOT / source).is_file():
            continue
        columns, rows = (5, 2) if faction == 'human-ally' else (3, 2)
        if cell >= columns * rows:
            raise ValueError(f'Cell {cell} outside {faction} atlas')
        if faction not in originals:
            originals[faction] = Image.open(ROOT / source).convert('RGBA')
        atlas = originals[faction]
        x, y = cell % columns, cell // columns
        bounds = (round(x * atlas.width / columns), round(y * atlas.height / rows),
                  round((x + 1) * atlas.width / columns), round((y + 1) * atlas.height / rows))
        crop = atlas.crop(bounds)
        alpha = crop.getchannel('A').point(lambda a: 0 if a < 24 else a)
        crop.putalpha(alpha)
        if not alpha.getbbox() or alpha.getextrema()[0] != 0:
            raise ValueError(f'{identity} needs a nonempty transparent crop')
        fitted = ImageOps.contain(crop.crop(alpha.getbbox()), (SIDE, SIDE), Image.Resampling.LANCZOS)
        portrait = Image.new('RGBA', (SIDE, SIDE))
        portrait.alpha_composite(fitted, ((SIDE - fitted.width) // 2, SIDE - fitted.height))
        digest = hashlib.sha256(portrait.tobytes()).hexdigest()
        if digest in portrait_hashes:
            raise ValueError(f'Duplicate portrait: {identity}')
        portrait_hashes.add(digest)
        path = Path('portraits') / identity / 'front.png'
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        portrait.save(ROOT / path)
        rgb_path = path.with_suffix('.rgb')
        rgb = bytearray()
        for r, g, b, a in portrait.getdata():
            value = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
            rgb.extend(struct.pack('<H', 0xf81f if a < 128 else 0xf81e if value == 0xf81f else value))
        (ROOT / rgb_path).write_bytes(rgb)
        for target, file_format in ((path, 'rgba-png'), (rgb_path, 'rgb565le')):
            raw = (ROOT / target).read_bytes()
            records.append(dict(id=identity, path=target.as_posix(), format=file_format,
                                width=SIDE, height=SIDE, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                                crc32=zlib.crc32(raw), source=source.as_posix(), sourceRect=bounds))
    registered = {record['id'] for record in records}
    counts = {faction: sum(c['id'] in registered and c['factionKey'] == faction for c in characters)
              for faction in factions.values()}
    manifest = dict(version=1, targetNewCharacters=len(canonical), actualBasePortraits=len(portrait_hashes),
                    actualByFaction=counts, records=records)
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    preview = [record for record in records if record['format'] == 'rgba-png']
    if preview:
        contact = Image.new('RGB', (SIDE * 5, 179 * ((len(preview) + 4) // 5)), '#18212b')
        labels = ImageDraw.Draw(contact)
        for index, record in enumerate(preview):
            with Image.open(ROOT / record['path']) as tile:
                x, y = index % 5 * SIDE, index // 5 * 179
                contact.paste(tile, (x, y), tile)
            labels.text((x + 4, y + SIDE + 2), record['id'], fill='white')
        contact.save(ROOT / 'contact.png')
    print(f'{len(portrait_hashes)} expansion portraits converted to PNG and RGB565')


if __name__ == '__main__':
    build()
