"""案 A「塗り替え」と案 B「改修キット」: 今の 500 体の絵を元に作り直す 2 つの安い案。

A: 今の絵を勢力・兵科の配色表へ塗り直し、色数を絞って縁取りを付ける（形は変えない）。
B: A の上に、案 C の部品帳の部品（肩・背・旗・武器）を既存のソケット位置へ載せる。
元の絵は読むだけで、書き換えない。
"""
import colorsys, json, os
from PIL import Image
from px import Pal, Cv, q565, FRAMES, T, W, H
import kit

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
CATALOG = {u['key']: u for u in json.load(open(os.path.join(ROOT, 'runtime', 'catalog.json')))['units']}

# 兵科ごとの塗装（family → 主装甲の色）。勢力色 B・章 K・発光 G は勢力で固定。
BRANCH = {
    'ally': {'歩兵': '#c4ced3', '護衛': '#8ea3b8', '機甲': '#93a071', '航空': '#a9c0d6', '司令': '#e8e6dc'},
    'enemy': {'歩兵': '#806a72', '護衛': '#8c3a3e', '機甲': '#8f7652', '航空': '#6f748f', '司令': '#4a4048'},
}
FAMILY_BRANCH = ['歩兵', '護衛', '歩兵', '歩兵', '機甲', '航空', '機甲', '護衛', '機甲', '司令']
FAMILY_NAME = ['偵察', '防衛', '射撃', '近接', '戦車', '飛行', '砲撃', '重装', '多脚', '指揮']
SIDE = {
    'ally': dict(line='#0d1622', B='#3f6694', F='#2c3644', M='#66737f', G='#3fdcff', K='#ffc53d'),
    'enemy': dict(line='#1a0c10', B='#cf2d36', F='#2a2027', M='#7a6a70', G='#ff7a2e', K='#eadfca'),
}


def tier_of(variant):
    return 0 if variant < 4 else (1 if variant < 8 else 2)


def pal_for(side, family):
    s = dict(SIDE[side]); line = s.pop('line')
    return Pal(line, A=BRANCH[side][FAMILY_BRANCH[family]], **s)


def source_frame(key, frame=0):
    u = CATALOG[key]
    sheet = Image.open(os.path.normpath(os.path.join(ROOT, 'runtime', u['sheet']))).convert('RGBA')
    im = sheet.crop((48 * frame, 0, 48 * frame + 48, 48))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if u['side'] == 'enemy' else im  # 右向きにそろえる


def outline(im, color):
    px = im.load(); out = im.copy(); o = out.load()
    for y in range(H):
        for x in range(W):
            if px[x, y][3]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and px[xx, yy][3]:
                    o[x, y] = q565(color) + (255,); break
    return out


def repaint(key, frame=0, shift=(0, 0)):
    """今の絵 → 5 段の配色へ。発光は G、上の帯は段階に応じて勢力色 B。縁取りはまだ付けない。"""
    u = CATALOG[key]; side = u['side']; tier = tier_of(u['variant'])
    pal = pal_for(side, u['family'])
    src = source_frame(key, frame); sp = src.load()
    x0, y0, x1, y1 = u['bounds']
    lums = []
    cls = {}
    for y in range(H):
        for x in range(W):
            r, g, b, a = sp[x, y]
            if a < 110: continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if side == 'ally': glow = s > 0.42 and v > 0.5 and 0.45 < h < 0.62
            else: glow = s > 0.5 and v > 0.78 and (h < 0.11 or h > 0.96)
            red = side == 'enemy' and not glow and s > 0.45 and v > 0.3 and (h < 0.06 or h > 0.93)
            lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255
            cls[(x, y)] = (glow, lum, v, red)
            if not glow: lums.append(lum)
    lums.sort()
    lo = lums[int(len(lums) * 0.06)] if lums else 0; hi = lums[int(len(lums) * 0.94)] if lums else 1
    band = y0 + (y1 - y0) * (0.0, 0.36, 0.42)[tier]
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); op = out.load()
    for (x, y), (glow, lum, v, red) in cls.items():
        xx, yy = x + shift[0], y + shift[1]
        if not (0 <= xx < W and 0 <= yy < H): continue
        if glow:
            c = pal.color('G', 1 if v > 0.85 else 0)
        else:
            n = (lum - lo) / max(1e-3, hi - lo)
            sh = -2 if n < 0.18 else (-1 if n < 0.42 else (0 if n < 0.70 else (1 if n < 0.92 else 2)))
            m = 'A'
            if red: m = 'B'; sh = max(-1, min(1, sh))   # 元の赤い装甲は勢力色のまま
            elif sh <= -2: m = 'F'; sh = 0
            elif tier and y < band and sh >= 0: m = 'B'; sh -= 1
            c = pal.color(m, sh)
        op[xx, yy] = q565(c) + (255,)
    return out, pal, u


def gear(cv, u, t):
    """案 B: 既存のソケットへ載せる部品。段階（精鋭・指揮官）と兵種で決まる。"""
    tier = tier_of(u['variant']); fam = u['family']
    sx, sy = u['sockets']['shoulder']; rx, ry = u['sockets']['rear']; wx, wy = u['sockets']['weapon']
    x0, y0, x1, y1 = u['bounds']
    if tier >= 1:
        cv.rect(rx - 3, ry - 6, rx, ry + 1, 'F', 0); cv.rect(rx - 5, ry - 5, rx - 3, ry - 1, 'M', 0); cv.px(rx - 5, ry, 'G')
        cv.ell(sx - 1, sy - 2, 4, 3, 'B', 0, v=True)
        kit.rank(cv, tier, sx - 3, sy - 3)
    if tier == 2:
        kit.banner(cv, rx - 1, ry - 6, 10, t)
        kit.antenna(cv, rx + 3, y0 + 2, 6)
    with cv.off(-2 * t.rec, 0):
        if fam == 2:      # 射撃: 長い銃身
            L = wx + 7 + tier * 2
            cv.rect(wx - 6, wy - 1, L, wy, 'M', 0); cv.rect(L + 1, wy - 1, L + 2, wy - 1, 'F', 0); cv.rect(wx - 2, wy - 2, wx + 1, wy - 2, 'B', 0)
            kit.flash(cv, L + 3, wy - 1, t, tier == 2)
        elif fam == 1:    # 防衛: 塔の盾
            cv.rect(x1 - 5, y0 + 5, x1, y1 - 3, 'B', 0, v=True); cv.rect(x1 - 4, y0 + 7, x1 - 1, y0 + 8, 'K', 0); cv.rect(x1 - 3, (y0 + y1) // 2, x1 - 2, (y0 + y1) // 2 + 1, 'G', 1)
        elif fam == 4:    # 戦車: 砲口制退器と増加装甲
            cv.rect(x0 + 3, y1 - 9, x1 - 6, y1 - 7, 'B', 0); cv.rect(x1 - 2, wy, x1 + 3, wy + 1, 'M', 0); cv.rect(x1 + 3, wy - 1, x1 + 4, wy + 2, 'F', 0)
            kit.flash(cv, x1 + 5, wy, t, True)
        elif fam == 7:    # 重装: 肩のミサイル架
            cv.rect(sx - 4, y0 - 5, sx + 5, y0, 'F', 0)
            for i in range(3): cv.rect(sx - 3 + i * 3, y0 - 4, sx - 2 + i * 3, y0 - 3, 'K', 0)
            kit.flash(cv, wx + 4, wy, t, True)
        elif fam == 9:    # 指揮: 冠
            cv.rect(sx + 2, y0 - 2, sx + 7, y0 - 1, 'K', 0); cv.px(sx + 4, y0 - 4, 'K', 1); cv.px(sx + 5, y0 - 3, 'K', 1, False)
            kit.flash(cv, wx + 4, wy, t, True)
        else:
            kit.flash(cv, wx + 4, wy, t)


def render(key, plan, frame):
    """plan='A' か 'B'。frame は px.FRAMES の番号（待機2・攻撃2）。"""
    t = frame if isinstance(frame, T) else FRAMES[frame]
    body, pal, u = repaint(key, 0, (-t.rec, t.bob))
    if plan == 'B':
        cv = Cv(); gear(cv, u, t)
        body.alpha_composite(cv.render(pal, outline=False))
    else:
        if t.flash:
            wx, wy = u['sockets']['weapon']
            for i, s in enumerate((2, 2, 1, 0)):
                if wx + 5 + i < W: body.putpixel((wx + 5 + i, wy), q565(pal.color('G', s)) + (255,))
        tier = tier_of(u['variant'])
        sx, sy = u['sockets']['shoulder']
        for i in range(tier):   # A でも階級の帯だけは描く
            for dx in range(4):
                body.putpixel((sx - 3 + dx - t.rec, sy - 2 + i * 2), q565(pal.color('K', 1)) + (255,))
    im = outline(body, pal.line)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if u['side'] == 'enemy' else im


SAMPLES = ['ally-00', 'ally-12', 'ally-20', 'ally-25', 'ally-29', 'ally-44', 'ally-55', 'ally-79', 'ally-99',
           'enemy-20', 'enemy-25', 'enemy-29', 'enemy-14', 'enemy-44', 'enemy-79', 'enemy-99']


# ---------- 拡張 300 体向け: 形はそのまま、勢力の配色表へ色を寄せて縁取りを付ける ----------
EXP_SAMPLES = ['wildlife-00', 'ally-prism-06', 'ally-orbit-06', 'ally-verdant-06', 'hybrid-04', 'hybrid-22',
               'enemy-iron-05', 'enemy-iron-29', 'enemy-crystal-06', 'enemy-abyss-06', 'enemy-swarm-06', 'enemy-null-06']


def snap(key, frame=0):
    from factions import BY_KEY
    u = CATALOG[key]; f = BY_KEY[u['faction']]; pal = f['pal']
    pals = [pal] + ([BY_KEY[k]['pal'] for k in ('ally-prism', 'ally-orbit', 'ally-verdant')] if u['faction'] == 'hybrid' else [])   # 融合機は載せた異星部品の色も使う
    colors = [(q565(c), m) for p in pals for m, r in p.ramps.items() for c in r]
    src = source_frame(key, frame); sp = src.load()
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); op = out.load()
    cache = {}
    for y in range(H):
        for x in range(W):
            r, g, b, a = sp[x, y]
            if a < 110: continue
            k = (r >> 2, g >> 2, b >> 2)
            if k not in cache:
                cache[k] = min(colors, key=lambda c: (c[0][0] - r) ** 2 * 0.30 + (c[0][1] - g) ** 2 * 0.59 + (c[0][2] - b) ** 2 * 0.11)[0]
            op[x, y] = cache[k] + (255,)
    im = outline(out, pal.line)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if u['side'] == 'enemy' else im
