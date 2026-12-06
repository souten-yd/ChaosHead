"""要塞 10 種（車体と改造の部品）と背景 4 種の仕上げ直し。形は元のまま、色を要塞ごとの配色表
（材質ごとに 5 段の陰影）へ寄せ、画素ごとのばらつきを均し、車体の縁を線の色でそろえる。
元の素材（assets/fortresses・assets/modular）は読むだけ。寸法・軸・取り付け位置は変えない。
"""
from pathlib import Path
from collections import Counter
from PIL import Image, ImageDraw
import hashlib, json, struct
from .px import Pal, q565

ROOT = Path(__file__).resolve().parents[2]

# 主装甲 A・勢力色 B・骨格 F・金属 M・発光 G（・固有 X）。彩度は機体の配色表と同じ帯に抑える。
PALETTES = {
    'bastion': Pal('#101822', A='#c4ced3', B='#3f6694', F='#2f3a4a', M='#77848f', G='#88e6ff'),
    'dune': Pal('#1c140e', A='#b98f52', B='#8a5a2c', F='#3a2c22', M='#8c8478', G='#e8c588'),
    'boreal': Pal('#101a24', A='#cdd6dc', B='#3f78b0', F='#2e3d4e', M='#8593a0', G='#b1e5f8'),
    'caldera': Pal('#160e10', A='#5c5658', B='#a8433a', F='#2a2224', M='#9aa0a6', G='#fb947d'),
    'prism-ark': Pal('#121a26', A='#d4dadf', B='#5fb9c9', F='#3a4658', M='#8a96a3', G='#b1f5ff'),
    'orbit-ring': Pal('#1a130c', A='#b08a4a', B='#7a5a30', F='#33291f', M='#8f8672', G='#ffd18d'),
    'verdant-root': Pal('#141a12', A='#cfc9b0', B='#4f8a5c', F='#2c3328', M='#8c9084', G='#a6efb8', X='#a8643c'),
    'tidal': Pal('#0e181a', A='#3f8f8a', B='#2c6468', F='#1f3236', M='#8a9aa0', G='#a1dfda'),
    'iron-rail': Pal('#121318', A='#7c8088', B='#c97a34', F='#2c2e36', M='#a0a4ac', G='#ffc18b'),
    'null-crescent': Pal('#14101c', A='#d0cfd8', B='#7a4fa6', F='#2c2838', M='#8a889a', G='#f5a6ee'),
}


def colors_of(pal):
    out = []
    for ramp in pal.ramps.values():
        for c in ramp:
            c = q565(c)
            if c not in out: out.append(c)
    return out


def flatten(image, reach=34, rounds=2):
    """似た色の隣だけで平均する（面のざらつきを均し、線と境目は残す）。"""
    w, h = image.size; px = {(x, y): c[:3] for y in range(h) for x in range(w) for c in [image.getpixel((x, y))] if c[3] >= 128}
    near = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    for _ in range(rounds):
        new = {}
        for (x, y), c in px.items():
            n = 0; t = [0, 0, 0]
            for dx, dy in near:
                q = px.get((x + dx, y + dy))
                if q and abs(q[0] - c[0]) * 0.30 + abs(q[1] - c[1]) * 0.59 + abs(q[2] - c[2]) * 0.11 <= reach:
                    n += 1; t[0] += q[0]; t[1] += q[1]; t[2] += q[2]
            new[x, y] = (t[0] // n, t[1] // n, t[2] // n)
        px = new
    return px


def snap(image, pal, edge=False, reach=34, rounds=2):
    """配色表へ寄せる。edge: 縁の画素を線の色にそろえる（寸法は変えない）。"""
    colors = colors_of(pal); cache = {}; idx = {}
    for p, (r, g, b) in flatten(image, reach, rounds).items():
        k = (r >> 2, g >> 2, b >> 2)
        if k not in cache:
            cache[k] = min(range(len(colors)), key=lambda i: (colors[i][0] - r) ** 2 * 0.30 + (colors[i][1] - g) ** 2 * 0.59 + (colors[i][2] - b) ** 2 * 0.11)
        idx[p] = cache[k]
    near = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
    lone = {}
    for (x, y), c in idx.items():           # 1 画素だけ浮いた色は周りにそろえる
        around = [idx[x + dx, y + dy] for dx, dy in near if (x + dx, y + dy) in idx]
        if len(around) >= 6 and c not in around: lone[x, y] = Counter(around).most_common(1)[0][0]
    idx.update(lone)
    out = Image.new('RGBA', image.size, (0, 0, 0, 0)); op = out.load(); line = q565(pal.line) + (255,)
    for (x, y), c in idx.items():
        rim = edge and any((x + dx, y + dy) not in idx for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        op[x, y] = line if rim else colors[c] + (255,)
    return out


# 改造の部品（砲塔・装甲板など）は小さく、もともと平らな塗り。陣営の印の色を残して配色表へ寄せる。
SIDE = {'ally': Pal('#101822', S='#5f93b8', N='#8a96a3', D='#2f3a4a'), 'enemy': Pal('#1a0c10', S='#b0504a', N='#8f8088', D='#3a2a30')}


class Joined:
    def __init__(self, *pals):
        self.line = pals[0].line; self.ramps = {f'{i}{k}': v for i, p in enumerate(pals) for k, v in p.ramps.items()}


def to_rgb(image):
    out = bytearray()
    for r, g, b, a in image.getdata():
        v = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3) if a >= 128 else 0xf81f
        if a >= 128 and v == 0xf81f: v = 0xf81e
        out += struct.pack('<H', v)
    return bytes(out)


def from_rgb(raw, w, h):
    out = Image.new('RGBA', (w, h)); values = struct.unpack('<' + 'H' * (len(raw) // 2), raw)
    out.putdata([((v >> 11) * 255 // 31, ((v >> 5) & 63) * 255 // 63, (v & 31) * 255 // 31, 0 if v == 0xf81f else 255) for v in values]); return out


# 背景 4 種（640×132）。形は従来の生成（遠景・近景・地面）と同じ、色を 5 段の帯にそろえて彩度を落とす。
SCENES = [   # 空, 遠景, 近景, 地面, 灯り
    ('#17273a', '#213447', '#2c4758', '#4a5a64', '#6f93a6'),
    ('#28242e', '#44363a', '#655143', '#8a7658', '#b49a77'),
    ('#16263a', '#2a4058', '#476074', '#9db2bf', '#d2e2ea'),
    ('#20141d', '#371f28', '#522e38', '#6b4b45', '#d9703a'),
]


def background(kind):
    from .px import ramp
    sky, far, near, soil, light = [[q565(c) for c in ramp(v)] for v in SCENES[kind]]
    im = Image.new('RGB', (640, 132), sky[1]); d = ImageDraw.Draw(im)
    for i, y in enumerate((0, 44, 88)): d.rectangle((0, y, 639, y + 43), fill=sky[1 + i] if i < 2 else sky[2])          # 地平へ向けて少し明るく
    d.rectangle((0, 110, 639, 131), fill=sky[3])
    for i, x in enumerate(range(-30, 650, 65)):
        if kind == 0:
            top = 20 + i % 3 * 12; d.rectangle((x, top, x + 48, 131), fill=far[2]); d.rectangle((x, top, x + 48, top), fill=far[3]); d.rectangle((x, top, x + 1, 131), fill=far[3])
            for j in range(3): d.rectangle((x + 9 + j * 13, 53 + (i + j) % 2 * 9, x + 11 + j * 13, 58 + (i + j) % 2 * 9), fill=near[2])
        else:
            peak = 32 + i % 3 * 10; d.polygon([(x - 60, 132), (x + 30, peak), (x + 115, 132)], fill=far[2]); d.polygon([(x - 60, 132), (x + 30, peak), (x + 30, 132)], fill=far[3])
    for i, x in enumerate(range(-10, 670, 100)):
        if kind == 0:
            top = 76 + i % 2 * 16; d.rectangle((x, top, x + 38, 131), fill=near[2]); d.rectangle((x, top, x + 38, top), fill=near[3]); d.rectangle((x + 30, top + 1, x + 38, 131), fill=near[1])
            d.rectangle((x + 6, top + 8, x + 7, top + 12), fill=light[1])
        else:
            peak = 83 + i % 2 * 12; d.polygon([(x - 20, 132), (x + 45, peak), (x + 110, 132)], fill=near[2]); d.polygon([(x + 45, peak), (x + 110, 132), (x + 45, 132)], fill=near[1])
    d.rectangle((0, 126, 639, 131), fill=soil[2]); d.rectangle((0, 126, 639, 126), fill=soil[3]); d.rectangle((0, 130, 639, 131), fill=soil[1])
    if kind == 2:
        for i in range(45): d.point(((i * 79) % 640, (i * 37) % 126), fill=light[2])
    if kind == 3:
        for x in range(0, 640, 55): d.line((x, 129, x + 25, 129), fill=light[2], width=2)
    return im.convert('RGBA')


def build(out):
    """assets/redesign/ に車体（fortresses/）・改造の部品（modular/rgb/bases/）・背景（backgrounds/）を書く。"""
    types = [t['key'] for t in json.loads((ROOT / 'assets/fortresses/catalog.json').read_text())]; hulls = []
    for key in types:
        image = snap(Image.open(ROOT / 'assets/fortresses' / key / 'hull.png').convert('RGBA'), PALETTES[key], True); assert image.size == (144, 80)
        folder = out / 'fortresses' / key; folder.mkdir(parents=True, exist_ok=True); raw = to_rgb(image)
        image.save(folder / 'hull.png'); (folder / 'hull.rgb').write_bytes(raw); hulls.append(dict(key=key, sheet=f'fortresses/{key}/hull.png', rgb=f'fortresses/{key}/hull.rgb', sha256=hashlib.sha256(raw).hexdigest()))
    parts = []
    for e in json.loads((ROOT / 'assets/modular/bases-parts.json').read_text())['entries']:
        key, side, name = e['key'].split('/'); source = from_rgb((ROOT / 'assets/modular/rgb/bases' / (e['key'] + '.rgb')).read_bytes(), e['width'], e['height'])
        image = snap(source, PALETTES[key], True) if name == 'hull' else snap(source, Joined(SIDE[side], PALETTES[key]), False, 0, 0)
        path = out / 'modular/rgb/bases' / (e['key'] + '.rgb'); path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(to_rgb(image)); parts.append(e['key'])
    scenes = []
    for kind in range(4):
        image = background(kind); folder = out / 'backgrounds'; folder.mkdir(parents=True, exist_ok=True)
        image.save(folder / f'{kind}.png'); (folder / f'{kind}.rgb').write_bytes(to_rgb(image)); scenes.append(f'backgrounds/{kind}.rgb')
    return dict(hulls=hulls, baseParts=len(parts), backgrounds=scenes)
