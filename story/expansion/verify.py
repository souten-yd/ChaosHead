"""Verify the added portraits from the actual exported files."""
import hashlib
import json
import struct
import zlib
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent


def verify():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    characters = {c['id']: c for c in json.loads((ROOT / 'characters.json').read_text())}
    exports = {}
    digests = set()
    for record in manifest['records']:
        path = (ROOT / record['path']).resolve()
        source = (ROOT / record['source']).resolve()
        if not path.is_relative_to(ROOT / 'portraits') or not source.is_relative_to(ROOT / 'source'):
            raise ValueError(f'Invalid portrait or source path: {path}')
        if not source.is_file():
            raise ValueError(f'Missing portrait source: {source}')
        payload = path.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        if (digest != record['sha256'] or len(payload) != record['bytes']
                or zlib.crc32(payload) != record['crc32']):
            raise ValueError(f'Invalid portrait integrity: {path}')
        if record['id'] not in characters or digest in digests:
            raise ValueError(f'Unknown identity or duplicate portrait content: {path}')
        digests.add(digest)
        variants = exports.setdefault(record['id'], {})
        if record['format'] in variants:
            raise ValueError(f'Duplicate portrait format: {path}')
        variants[record['format']] = (path, payload)
    for identity, export in exports.items():
        png, _ = export['rgba-png']
        rgb, payload = export['rgb565le']
        with Image.open(png) as image:
            if image.mode != 'RGBA' or image.size != (160, 160):
                raise ValueError(f'Invalid image dimensions or format: {png}')
            if image.getchannel('A').getextrema() != (0, 255):
                raise ValueError(f'Missing transparent or opaque pixels: {png}')
            expected = bytearray()
            for r, g, b, a in image.getdata():
                value = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
                expected.extend(struct.pack('<H', 0xf81f if a < 128 else 0xf81e if value == 0xf81f else value))
            if expected != payload:
                raise ValueError(f'RGB565 differs from PNG: {rgb}')
    counts = Counter(characters[identity]['factionKey'] for identity in exports)
    if any(counts[faction] != n for faction, n in manifest['actualByFaction'].items()):
        raise ValueError('Incorrect faction totals in manifest')
    if manifest['actualBasePortraits'] != len(exports):
        raise ValueError('Incorrect portrait total in manifest')
    canonical = json.loads((ROOT.parent / 'characters.json').read_text())
    # The rewrite script (story/release.py) adds the expansion cast and its own new people to characters.json; count the original 65 only.
    canonical = [c for c in canonical if c.get('profileStatus') != 'expansion' and c.get('portraitStatus') != 'pending']
    target = Counter(character['factionKey'] for character in canonical)
    if manifest['targetNewCharacters'] != len(canonical) or any(counts[faction] > count for faction, count in target.items()):
        raise ValueError('Expansion exceeds the original faction allocation')
    if len(exports) == len(canonical) and counts != target:
        raise ValueError('Completed expansion does not match the original faction allocation')
    print(f'{len(exports)} expansion portraits passed file integrity, alpha and RGB565 verification')


if __name__ == '__main__':
    verify()
