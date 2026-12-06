"""Reference images for v2 (read-only use of the existing art)."""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]


def style_reference(key):
    """The allied fortress hull of that key, scaled up (NEAREST) on a grey background."""
    hull = Image.open(ROOT / 'assets/fortresses' / key / 'hull.png').convert('RGBA')
    big = hull.resize((hull.width * 6, hull.height * 6), Image.NEAREST)
    canvas = Image.new('RGBA', big.size, (128, 128, 128, 255)); canvas.alpha_composite(big)
    return canvas.convert('RGB')


def sprite_sheet(faction, ids):
    """First frame of the faction's own units, 6x NEAREST, side by side on grey."""
    folder = ROOT / ('assets/chaoshead-sprites/sprites/enemy' if faction == 'enemy' else f'assets/expansion/{faction}/sprites')
    cells = [Image.open(folder / f'{i:02}.png').convert('RGBA').crop((0, 0, 48, 48)).resize((288, 288), Image.NEAREST) for i in ids]
    sheet = Image.new('RGBA', (288 * len(cells), 288), (128, 128, 128, 255))
    for k, c in enumerate(cells):
        sheet.alpha_composite(c, (k * 288, 0))
    return sheet.convert('RGB')
