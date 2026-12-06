"""描き直した機体に合わせた武器の部品（12 配色 × 7 系統 × 4 段階 = 336 種）。

元の部品（assets/modular/weapons-parts）は 30×12 前後あり、量産型（胴の幅 10〜14）では武器が主役に
見えた。こちらは握りを基準に 6 割ほどの寸法で描き直し、段階が上がるごとに少しずつ長く・太くする。
鍵（配色/系統/段階）と軸（握り）の意味は元と同じ。元の部品は読まない・消さない。
"""
from PIL import Image
import json
from .px import Cv, to_rgb565
from .factions import BY_KEY

PALETTE_KEYS = ['ally', 'enemy', 'wildlife', 'ally-prism', 'ally-orbit', 'ally-verdant', 'hybrid', 'enemy-iron', 'enemy-crystal', 'enemy-abyss', 'enemy-swarm', 'enemy-null']
ATTACKS = ['machinegun', 'beam', 'sword', 'ram', 'special', 'strongest', 'finisher']
GX, GY = 10, 24      # 握り（軸）


def faction_of(key):
    return {'ally': 'human-ally', 'enemy': 'human-enemy'}.get(key, key)


def machine(cv, attack, lv):
    x, y = GX, GY; n = lv // 2; m = (lv + 1) // 2
    if attack == 'machinegun':
        cv.rect(x - 2, y - 2, x + 4 + n, y + 1, 'F', 0); cv.rect(x + 5 + n, y - 1, x + 11 + lv, y - 1, 'M', 1); cv.rect(x + 5 + n, y + 1, x + 10 + lv, y + 1, 'M', -1)
        cv.rect(x + 11 + lv, y - 2, x + 12 + lv, y + 1, 'B', 0); cv.rect(x, y + 2, x + 1, y + 3 + n, 'M', -1)
        if lv >= 2: cv.rect(x + 1, y - 3, x + 4, y - 3, 'M', 1)
        if lv >= 3: cv.px(x + 3, y - 1, 'G', 1)
    elif attack == 'beam':
        cv.rect(x - 2, y - 2, x + 5, y + 1, 'A', 0); cv.rect(x + 6, y - 1, x + 12 + lv, y, 'F', 0); cv.rect(x + 7, y - 1, x + 10 + lv, y - 1, 'G', 0)
        cv.rect(x + 12 + lv, y - 2, x + 13 + lv, y + 1, 'M', 0); cv.px(x + 14 + lv, y - 1 + (lv % 2 == 0), 'G', 1)
        if lv >= 2: cv.rect(x + 2, y - 3, x + 6, y - 3, 'B', 0)
        if lv >= 3: cv.rect(x + 2, y + 2, x + 5, y + 2, 'G', 0)
    elif attack == 'sword':
        cv.rect(x - 2, y - 1, x + 1, y, 'F', 0); cv.rect(x + 2, y - 3 - n, x + 3, y + 2 + n, 'B', 0)
        cv.poly([(x + 4, y - 2), (x + 14 + lv * 2, y - 1), (x + 16 + lv * 2, y), (x + 4, y + 1)], 'M', 1); cv.rect(x + 5, y, x + 13 + lv * 2, y, 'G' if lv >= 2 else 'M', 2 if lv < 2 else 0)
    elif attack == 'ram':
        cv.rect(x - 2, y - 2, x + 3, y + 2, 'F', 0); cv.poly([(x + 4, y - 3 - n), (x + 10 + lv, y - 2), (x + 14 + lv, y), (x + 10 + lv, y + 2), (x + 4, y + 3 + n)], 'M', 0, v=True)
        cv.rect(x + 4, y - 3 - n, x + 5, y + 3 + n, 'B', 0); cv.rect(x + 7, y, x + 12 + lv, y, 'M', 2)
        if lv >= 3: cv.px(x + 1, y, 'G', 1)
    elif attack == 'special':
        cv.rect(x - 1, y - 3 - n, x + 8 + m, y + 3 + n, 'A', 0, v=True); cv.rect(x - 1, y - 3 - n, x + 8 + m, y - 3 - n, 'B', 0)
        for j in range(2 + n): cv.rect(x + 6 + m, y - 2 - n + j * 3, x + 8 + m, y - 1 - n + j * 3, 'F', -1); cv.px(x + 9 + m, y - 2 - n + j * 3, 'G', 0)
    else:       # strongest・finisher: 大口径の砲
        big = attack == 'finisher'
        cv.rect(x - 2, y - 3, x + 6 + n, y + 2, 'A', 0, v=True); cv.rect(x + 7 + n, y - 2, x + 15 + lv + big, y + 1, 'F', 0); cv.rect(x + 8 + n, y - 2, x + 14 + lv + big, y - 2, 'M', 1)
        cv.rect(x + 15 + lv + big, y - 3, x + 17 + lv + big, y + 2, 'B', 0); cv.px(x + 18 + lv + big, y - 1, 'G', 1); cv.px(x + 18 + lv + big, y, 'G', 1)
        cv.rect(x + 1, y - 1, x + 3, y, 'G', 0)
        if big: cv.rect(x, y - 5, x + 9 + lv, y - 5, 'M', 0); cv.rect(x + 2, y - 4, x + 2, y - 4, 'F', 0); cv.rect(x + 7, y - 4, x + 7, y - 4, 'F', 0)
        if lv >= 2: cv.rect(x, y + 3, x + 8 + lv, y + 3, 'M', -1)


def organic(cv, attack, lv):
    """原生生物: 骨の刃・棘・腺。"""
    x, y = GX, GY; n = lv // 2
    if attack in ('sword', 'ram'):
        cv.poly([(x - 2, y - 2), (x + 3, y - 2 - n), (x + 13 + lv * 2, y - 1), (x + 15 + lv * 2, y + 1), (x + 5, y + 2), (x, y + 3 + n)], 'B', 0, v=True); cv.rect(x + 3, y, x + 11 + lv * 2, y, 'B', 2)
    else:
        big = attack in ('strongest', 'finisher')
        cv.ell(x + 2, y, 4 + big + n, 3 + big, 'A', 0, v=True); cv.poly([(x + 4, y - 2), (x + 10 + lv + big * 2, y - 1), (x + 12 + lv + big * 2, y), (x + 10 + lv + big * 2, y + 1), (x + 4, y + 2)], 'F', 0)
        cv.px(x + 2, y - 1, 'G', 1)
        for j in range(1 + n + big): cv.line(x - 1 + j * 3, y - 3 - big, x - 2 + j * 3, y - 5 - big, 'B', 0, 1)
        if attack in ('beam', 'finisher'): cv.px(x + 13 + lv + big * 2, y, 'G', 1)


def part(palette, attack, lv):
    cv = Cv(); (organic if palette == 'wildlife' else machine)(cv, attack, lv)
    image = cv.render(BY_KEY[faction_of(palette)]['pal']); box = image.getbbox()
    return image.crop(box), [GX - box[0], GY - box[1]]


def build(out):
    """assets/redesign/modular/ に 336 部品（.rgb）・一覧（weapons-parts.json）・確認用の並べた絵を書く。"""
    root = out / 'modular'; entries = []; atlas = Image.new('RGBA', (28 * 28, 16 * 12), (0, 0, 0, 0))
    for pi, palette in enumerate(PALETTE_KEYS):
        for ai, attack in enumerate(ATTACKS):
            for lv in range(4):
                image, pivot = part(palette, attack, lv); key = f'{palette}/{attack}/{lv}'; x, y = (ai * 4 + lv) * 28 + 1, pi * 16 + 1
                assert image.width <= 27 and image.height <= 14, (key, image.size)
                atlas.alpha_composite(image, (x, y)); path = root / 'rgb/weapons' / (key + '.rgb'); path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(to_rgb565(image)); entries.append(dict(key=key, x=x, y=y, width=image.width, height=image.height, pivot=pivot))
    atlas.save(root / 'weapons-parts.png')
    (root / 'weapons-parts.json').write_text(json.dumps(dict(cellFormat='tight', transparent='0xf81f', entries=entries), ensure_ascii=False, indent=1) + '\n')
    return len(entries)
