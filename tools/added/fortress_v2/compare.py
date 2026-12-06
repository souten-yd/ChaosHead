"""Side-by-side board: allied hull (target finish) | v1 | v2 | five of the faction's own units, at 3x.

    python3 tools/added/fortress_v2/compare.py [--codex <story checkout>/design/redesign/roster]
        -> preview/enemy-fortress/evidence/v2-compare.png
With --codex, Codex's fortress prototype of the same fortress (sprites/<codex_id>.png) is shown too,
read only, so the three takes (Codex / v1 / v2) can be compared.  Nothing of Codex's is copied.
"""
import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'assets/added/enemy-fortresses'
CFG = json.loads(Path(__file__).with_name('prompts.json').read_text())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--codex', type=Path); args = ap.parse_args()
    rows = [f for f in CFG['factions'] if (BASE / 'v2' / f / 'hull.png').exists()]
    Z = 3; cw = 144 * Z + 12; sw = 48 * Z
    board = Image.new('RGBA', (cw * 4 + sw * 5 + 20, max(1, len(rows)) * (80 * Z + 26) + 4), (34, 38, 46, 255))
    d = ImageDraw.Draw(board)
    for r, faction in enumerate(rows):
        y = r * (80 * Z + 26) + 20
        ally = CFG['factions'][faction]['style_ref_cell']
        cid = CFG['factions'][faction].get('codex_id')
        codex = args.codex / 'sprites' / f'{cid}.png' if args.codex and cid else None
        cells = [(f'ally {ally}', ROOT / 'assets/fortresses' / ally / 'hull.png', True), ('v1 (claude-added)', BASE / faction / 'hull.png', False), ('v2 (claude-added)', BASE / 'v2' / faction / 'hull.png', False),
                 (f'Codex {cid}' if codex and codex.exists() else 'Codex: none for this faction', codex if codex and codex.exists() else None, True)]
        for c, (label, path, mirror) in enumerate(cells):
            d.text((c * cw + 4, y - 16), f'{faction} {label}', fill=(230, 230, 230))
            if path is None:
                continue
            im = Image.open(path).convert('RGBA')
            if im.size != (144, 80):  # Codex sprites are 256x160: fit into the same 144x80 box, faced left
                im.thumbnail((144, 80), Image.LANCZOS); pad = Image.new('RGBA', (144, 80)); pad.alpha_composite(im, ((144 - im.width) // 2, 80 - im.height)); im = pad
            im = im.transpose(Image.FLIP_LEFT_RIGHT) if mirror else im
            board.alpha_composite(im.resize((144 * Z, 80 * Z), Image.NEAREST), (c * cw, y))
        folder = ROOT / ('assets/chaoshead-sprites/sprites/enemy' if faction == 'enemy' else f'assets/expansion/{faction}/sprites')
        for k, i in enumerate(CFG['factions'][faction]['sprite_ids']):
            u = Image.open(folder / f'{i:02}.png').convert('RGBA').crop((0, 0, 48, 48)).resize((sw, sw), Image.NEAREST)
            board.alpha_composite(u, (cw * 4 + k * sw, y + 80 * Z - sw))
    out = ROOT / 'preview/enemy-fortress/evidence/v2-compare.png'; board.save(out); print('wrote', out)


if __name__ == '__main__':
    main()
