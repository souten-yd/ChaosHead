"""拡張 260 体（原生生物と異星 8 勢力）の仕上げ直し: 形は元の絵のまま、色を勢力の配色表の
いちばん近い色へ寄せ、1 画素の縁取りを付ける。元の絵は読むだけ。関節は従来どおり輪郭から推定する。
"""
from pathlib import Path
from PIL import Image
import hashlib, json
from .px import q565, to_rgb565, W, H
from .factions import BY_KEY

ROOT = Path(__file__).resolve().parents[2]
FACTIONS = ['wildlife', 'ally-prism', 'ally-orbit', 'ally-verdant', 'enemy-iron', 'enemy-crystal', 'enemy-abyss', 'enemy-swarm', 'enemy-null']


# 外へ 1 画素の縁取りを足すと姿勢の検査（枠からはみ出す・浮く）に掛かる機体。縁の画素を線の色に置き換える。
INSET = {'enemy-crystal-23', 'enemy-abyss-22'}


def refinish(sheet, pal, inset=False):
    colors = [q565(c) for ramp in pal.ramps.values() for c in ramp]; line = q565(pal.line) + (255,)
    out = Image.new('RGBA', sheet.size, (0, 0, 0, 0)); sp = sheet.load(); op = out.load(); cache = {}
    for f in range(sheet.width // W):
        solid = set()
        for y in range(H):
            for x in range(W):
                r, g, b, a = sp[f * W + x, y]
                if a < 128: continue
                k = (r >> 2, g >> 2, b >> 2)
                if k not in cache:
                    cache[k] = min(colors, key=lambda c: (c[0] - r) ** 2 * 0.30 + (c[1] - g) ** 2 * 0.59 + (c[2] - b) ** 2 * 0.11) + (255,)
                op[f * W + x, y] = cache[k]; solid.add((x, y))
        floor = max((y for _, y in solid), default=0)      # 接地の行は元の絵のまま（下へは縁取りを足さない）
        for x, y in solid:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if inset:
                    if q not in solid and y < floor: op[f * W + x, y] = line
                    continue
                if q not in solid and 0 <= q[0] < W and 0 <= q[1] <= floor: op[f * W + q[0], q[1]] = line
    return out


def build(out):
    entries = []
    for e in json.loads((ROOT / 'assets/expansion/manifest.json').read_text()):
        if e['faction'] not in FACTIONS: continue
        image = refinish(Image.open(ROOT / 'assets/expansion' / e['sheet']).convert('RGBA'), BY_KEY[e['faction']]['pal'], e['key'] in INSET)
        raw = b''.join(to_rgb565(image.crop((i * W, 0, (i + 1) * W, H))) for i in range(8)); assert len(raw) == 36864
        rel = dict(sheet=f'sprites/{e["faction"]}/{e["id"]:02}.png', rgb=f'sd/ChaosHead/units/{e["faction"]}/{e["id"]:02}.rgb')
        for path in rel.values(): (out / path).parent.mkdir(parents=True, exist_ok=True)
        image.save(out / rel['sheet']); (out / rel['rgb']).write_bytes(raw)
        entries.append(dict(key=e['key'], faction=e['faction'], id=e['id'], source='refinish', width=48, height=48, frames=8, sha256=hashlib.sha256(raw).hexdigest(), rig=None, **rel))
    return entries
