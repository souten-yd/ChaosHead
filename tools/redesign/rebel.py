"""1: 人類・赤黒の叛軍（敵 100 体）。前傾の猫背、片肩だけ大きい非対称、単眼、排気管と棘。

右向きで描き、書き出すときに左右反転する。並び・段階・武器の扱いは連合と同じ。
"""
from .px import GROUND
from .parts import leg, leg1, foot, antenna, banner
from .union import tier_of

G = GROUND


def slashes(cv, tier, x, y):
    """階級: 骨色の斜線。精鋭 1 本、指揮官 2 本。"""
    for i in range(tier):
        cv.line(x + i * 3, y + 2, x + 2 + i * 3, y, 'K', 1, 1)


def head(cv, kind, x, y, b=0):
    """(x, y) は頭の左上。前へ低く突き出す。"""
    if kind == 0:      # 単眼の箱
        cv.poly([(x, y), (x + 6 + b, y + 1), (x + 6 + b, y + 5), (x, y + 5)], 'F', 0); cv.rect(x + 3 + b, y + 2, x + 4 + b, y + 3, 'G', 1)
    elif kind == 1:    # 細い目の楔
        cv.poly([(x, y), (x + 8 + b, y + 3), (x + 6 + b, y + 5), (x, y + 5)], 'A', 0); cv.rect(x + 3, y + 3, x + 6 + b, y + 3, 'G', 1)
    elif kind == 2:    # 髑髏の面
        cv.rect(x, y, x + 5 + b, y + 4, 'K', -1); cv.px(x + 2 + b, y + 2, 'G', 1); cv.px(x + 4 + b, y + 2, 'G', 1); cv.rect(x + 1, y + 5, x + 4 + b, y + 5, 'F', 0)
    elif kind == 3:    # 顎の張った鼻面
        cv.poly([(x, y + 1), (x + 5, y), (x + 8 + b, y + 4), (x + 5, y + 6), (x, y + 5)], 'F', 0); cv.px(x + 4, y + 2, 'G', 1); cv.rect(x + 5, y + 5, x + 7 + b, y + 5, 'K', 0)
    elif kind == 4:    # 三つ目
        cv.rect(x, y, x + 6 + b, y + 5, 'F', 0)
        for i in range(3): cv.px(x + 2 + i * 2, y + 1 + i, 'G', 1)
    elif kind == 5:    # 角のある指揮官
        cv.poly([(x, y), (x + 6 + b, y + 1), (x + 6 + b, y + 5), (x, y + 5)], 'F', 0); cv.rect(x + 3 + b, y + 2, x + 5 + b, y + 3, 'G', 1)
        cv.line(x + 1, y, x - 2, y - 6 - b, 'K', 0, 2); cv.line(x + 5, y, x + 6, y - 4 - b, 'K', 0, 1)


def back(cv, kind, x, y0, y1, k=0):
    if kind == 0:      # 排気管 2 本
        cv.line(x, y0 + 2, x - 2, y0 - 4 - k, 'F', 0, 2); cv.line(x + 3, y0, x + 2, y0 - 5 - k, 'F', 0, 2)
        cv.px(x - 2, y0 - 5 - k, 'G', 0); cv.px(x + 2, y0 - 6 - k, 'G', 0)
    elif kind == 1:    # 弾倉の太鼓
        cv.ell(x - 1, y0 + 4, 4, 4, 'M', 0, ball=True); cv.px(x - 1, y0 + 4, 'B', 0); cv.line(x + 2, y0, x + 1, y0 - 4, 'F', 0, 2)
    elif kind == 2:    # 棘の束
        for i in range(3): cv.poly([(x - 1 + i * 2, y0 + 3), (x - 5 + i * 2, y0 - 5 - k + i), (x + 2 + i * 2, y0 + 1)], 'B', -1 if i == 0 else 0)
    elif kind == 3:    # 煙を吐く炉
        cv.rect(x - 4, y0 + 1, x, y1 - 2, 'M', 0); cv.rect(x - 3, y0 + 3, x - 1, y0 + 5, 'G', 0); cv.rect(x - 3, y0 - 4 - k, x - 1, y0, 'F', 0)
    elif kind == 4:    # 噴射器
        cv.poly([(x, y0 + 1), (x - 6, y0 + 3), (x - 7, y0 + 7), (x, y1 - 2)], 'M', 0); cv.rect(x - 8, y0 + 4, x - 7, y0 + 6, 'G', 0)
    elif kind == 5:    # 奪った機体の板（骨色）
        cv.rect(x - 3, y0, x - 1, y1 - 1, 'K', -1); cv.rect(x - 3, y0 + 3, x - 1, y0 + 3, 'B', 0); cv.line(x + 1, y0, x, y0 - 5 - k, 'F', 0, 2)
    elif kind == 6:    # 通信の骨組み
        cv.line(x, y0 + 2, x - 3, y0 - 8 - k, 'F', 0, 1); cv.line(x - 5, y0 - 5 - k, x, y0 - 6 - k, 'F', 0, 1); cv.px(x - 3, y0 - 9 - k, 'G', 1); cv.line(x + 3, y0, x + 2, y0 - 4, 'F', 0, 2)


def pauldron(cv, kind, x, y, tier, k=0):
    """片肩だけ大きい装甲と棘。"""
    r = 4 + (k >= 2) + (k >= 4)
    k = min(k, 3)
    cv.ell(x, y, r + 1, r - 1, 'B', 0, v=True)
    if kind == 0: cv.poly([(x - 3, y - r + 1), (x - 4, y - r - 5 - k), (x + 1, y - r + 1)], 'B', 1)
    elif kind == 1:
        cv.poly([(x - 4, y - r + 2), (x - 5, y - r - 4 - k), (x - 1, y - r + 1)], 'B', 1); cv.poly([(x, y - r + 1), (x + 2, y - r - 5 - k), (x + 4, y - r + 2)], 'B', 1)
    elif kind == 2:
        for i in range(3): cv.poly([(x - 5 + i * 3, y - r + 2), (x - 4 + i * 3, y - r - 3 - k // 2 - (i == 1) * 2), (x - 2 + i * 3, y - r + 2)], 'B', 1)
    elif kind == 3: cv.rect(x - r, y - r - 2, x + r, y - r, 'F', 0); cv.rect(x - r + 1, y - r - 4, x - r + 2, y - r - 2, 'K', 0); cv.rect(x + r - 2, y - r - 4, x + r - 1, y - r - 2, 'K', 0)   # 鋲の板
    slashes(cv, tier, x - 3, y - 1)


def biped(cv, k=0, wide=0, heads=0, backs=0, sh=0, tier=0, arm='low', extra=None, lean=0):
    LL = 11 + (k * 2) // 3; hy = G - LL; TH = 9 + k - k // 4 + wide // 2; top = hy - TH; TW = 10 + k + wide
    x0 = 19 - TW // 2; x1 = x0 + TW; w = 3 + (k >= 3) + (wide >= 3); kn = hy + LL // 2 - 1
    info = dict(hy=hy, top=top, x0=x0, x1=x1, TW=TW, TH=TH)
    # 逆関節の脚（奥）
    with cv.part('leg0_upper', 'leg_upper', (x0 + 3, hy), None, 0, True): cv.line(x0 + 3, hy, x0, kn, 'F', 0, w)
    with cv.part('leg0_lower', 'leg_lower', (x0, kn), 'leg0_upper', 0, True):
        cv.line(x0, kn, x0 + 3, G - 2, 'A', -1, w - 1); foot(cv, x0 + 2, -1, 5 + (w > 3))
    if extra: extra(cv, info, 0)
    back(cv, backs, x0 + 1, top + 2, hy - 1, k // 2)
    L = lean
    cv.poly([(x0 - 1, top + 3), (x0 + TW // 2, top - 1), (x1 + 3 + L, top + 2), (x1 + 3 + L, top + 6 + k // 2), (x1 - 2, hy), (x0 + 2, hy)], 'A', 0, v=True)   # 前傾の胴
    cv.rect(x1 - 3 + L, top + 4, x1 + 1 + L, top + 4 + k // 3, 'B', 0)
    cv.rect(x0 + 3, hy - 2, x1 - 3, hy + 1, 'F', 0)
    head(cv, heads, x1 + 1 + L, top + 2 + k // 3, b=(k >= 4))
    if extra: extra(cv, info, 1)
    with cv.part('leg1_upper', 'leg_upper', (x1 - 3, hy), None, 3, False):
        cv.line(x1 - 3, hy, x1 - 6, kn + 1, 'A', 0, w); cv.rect(x1 - 5, hy + 1, x1 - 3, hy + 2, 'B', 0)
    with cv.part('leg1_lower', 'leg_lower', (x1 - 6, kn + 1), 'leg1_upper', 3, False):
        cv.line(x1 - 6, kn + 1, x1 - 2, G - 2, 'A', 0, w - 1); cv.px(x1 - 6, kn + 1, 'F'); foot(cv, x1 - 3, 0, 5 + (w > 3))
    sx, sy = x0 + TW // 2 - 1, top + 1
    pauldron(cv, sh, sx, sy, tier, k)
    ax, ay = x1 - 1 + L, top + 6 + k // 3
    with cv.part('arm', 'arm', (ax, ay), None, 1, False):
        if arm == 'low': ex, ey, hx, hyy = ax + 2, ay + 3, ax + 6 + k // 3, ay + 4
        elif arm == 'up': ex, ey, hx, hyy = ax + 3, ay - 1, ax + 6, ay - 6
        else: ex, ey, hx, hyy = ax + 1, ay + 4, ax + 4, ay + 6
        cv.line(ax, ay, ex, ey, 'F', 0, 2 + (k >= 4)); cv.line(ex, ey, hx, hyy, 'M', 0, 2 + (k >= 4))
        cv.rect(hx, hyy - 1, hx + 1 + (k >= 4), hyy + 1, 'B', 0)
        cv.socket('weapon', hx + 1, hyy)
    cv.socket('shoulder', sx, sy); cv.socket('rear', x0 + 2, top + TH // 2 + 1); cv.socket('core', x0 + TW // 2 + 1, top + TH // 2 + 1)
    return info


def cape(cv, i, n=0):
    x0, top, hy = i['x0'], i['top'], i['hy']
    cv.poly([(x0, top + 3), (x0 - 6 - n, hy + 5), (x0 - 3, hy + 7), (x0 - 1, hy + 4), (x0 + 1, hy + 7), (x0 + 4, hy)], 'B', -1)   # 破れた外套


# ---------- 0 偵察（猟犬） ----------
def scout(cv, v):
    t = tier_of(v); k = (0, 1, 3)[t]; hy = 31 - k
    with cv.part('leg0_upper', 'leg_upper', (17, hy), None, 0, True): cv.line(17, hy, 12, hy + 4, 'F', 0, 2 + (t > 0))
    with cv.part('leg0_lower', 'leg_lower', (12, hy + 4), 'leg0_upper', 0, True):
        cv.line(12, hy + 4, 16, G - 2, 'A', -1, 2); foot(cv, 15, -1, 4)
    cv.poly([(10 - k, hy - 3), (18, hy - 8 - k), (30 + k, hy - 5), (36 + k, hy - 1), (28, hy + 2), (13, hy + 1)], 'A', 0, v=True)   # 低く長い胴
    cv.ell(18, hy - 6 - k, 5 + (t > 0), 3, 'B', 0, v=True)
    sp = v % 4
    if sp == 0: cv.poly([(15, hy - 8 - k), (14, hy - 14 - k), (19, hy - 8 - k)], 'B', 1)
    elif sp == 1: cv.poly([(14, hy - 8 - k), (12, hy - 13 - k), (17, hy - 9 - k)], 'B', 1); cv.poly([(18, hy - 9 - k), (20, hy - 14 - k), (22, hy - 8 - k)], 'B', 1)
    elif sp == 2: cv.line(15, hy - 8 - k, 13, hy - 13 - k, 'F', 0, 2); cv.px(13, hy - 14 - k, 'G', 0)
    else: cv.rect(13, hy - 10 - k, 21, hy - 9 - k, 'F', 0); cv.rect(14, hy - 12 - k, 15, hy - 11 - k, 'K', 0); cv.rect(19, hy - 12 - k, 20, hy - 11 - k, 'K', 0)
    slashes(cv, t, 15, hy - 7 - k)
    cv.poly([(30 + k, hy - 5), (38 + k, hy - 2), (37 + k, hy + 1), (30 + k, hy + 1)], 'F', 0)                 # 鼻面
    if (v // 2) % 2: cv.rect(33 + k, hy - 3, 36 + k, hy - 3, 'G', 1)
    else: cv.rect(34 + k, hy - 3, 35 + k, hy - 2, 'G', 1)
    tl = (v // 2) % 3
    if tl == 0: antenna(cv, 11 - k, hy - 3, 8, lean=4)
    elif tl == 1: cv.line(10 - k, hy - 2, 4 - k, hy - 7, 'F', 0, 2); cv.px(3 - k, hy - 8, 'G', 0)
    else: cv.poly([(11 - k, hy - 3), (5 - k, hy - 1), (11 - k, hy + 1)], 'B', -1)
    if t == 2: cv.line(31 + k, hy - 5, 29 + k, hy - 11, 'K', 0, 2); banner(cv, 12 - k, hy - 3, 10, 2)
    with cv.part('arm', 'arm', (28 + k, hy + 1), None, 1, False):
        cv.rect(27 + k, hy + 1, 32 + k, hy + 2, 'M', 0); cv.rect(32 + k, hy, 33 + k, hy + 3, 'B', 0)
        cv.socket('weapon', 32 + k, hy + 1)
    with cv.part('leg1_upper', 'leg_upper', (24, hy), None, 3, False): cv.line(24, hy, 19, hy + 5, 'A', 0, 2 + (t > 0))
    with cv.part('leg1_lower', 'leg_lower', (19, hy + 5), 'leg1_upper', 3, False):
        cv.line(19, hy + 5, 24, G - 2, 'A', 0, 2); cv.px(19, hy + 5, 'B'); foot(cv, 23, 0, 4)
    cv.socket('shoulder', 18, hy - 6 - k); cv.socket('rear', 13, hy - 2); cv.socket('core', 23, hy - 2)


# ---------- 1 防衛 ----------
def defender(cv, v):
    t = tier_of(v); k = (1, 2, 4)[t]; st = v % 5
    i = biped(cv, k, 1, heads=(0, 2, 1, 4, 0, 3, 2, 4, 5, 5)[v], backs=(0, 3, 1, 5, 0, 2, 3, 1, 6, 2)[v], sh=(0, 0, 3, 1, 1, 3, 2, 2, 2, 1)[v], tier=t, arm='guard',
              extra=(lambda cv, i, s: cape(cv, i) if (t == 2 and s == 0) else None))
    x = i['x1'] + 5; y0 = i['top'] + 3 - t; y1 = G
    with cv.part('arm', 'arm', (0, 0)):
        if st == 0: cv.rect(x, y0, x + 5, y1, 'B', 0, v=True); [cv.px(x + 2 + (j % 2) * 2, y0 + 2 + j * 4, 'K') for j in range(4)]
        elif st == 1: cv.poly([(x, y0 + 1), (x + 6, y0 + 4), (x + 5, y1), (x, y1)], 'M', 0, v=True); cv.rect(x + 1, y0 + 5, x + 4, y0 + 6, 'B', 0)
        elif st == 2:
            cv.rect(x, y0 + 1, x + 4, y1, 'M', 0, v=True)
            for j in range(4): cv.poly([(x + 5, y0 + 2 + j * 5), (x + 8, y0 + 4 + j * 5), (x + 5, y0 + 5 + j * 5)], 'B', 0)        # 棘の柵
        elif st == 3: cv.rect(x, y0, x + 6, y1, 'A', 0, v=True); cv.line(x + 1, y0 + 3, x + 5, y0 + 8, 'K', 1); cv.line(x + 1, y0 + 8, x + 5, y0 + 13, 'K', 1); cv.rect(x, y1 - 2, x + 6, y1, 'F', 0)
        else: cv.poly([(x + 1, y0), (x + 6, y0 + 2), (x + 6, y1), (x, y1), (x, y0 + 3)], 'B', 0, v=True); cv.rect(x + 2, y0 + 6, x + 4, y0 + 8, 'G', 0)
        if t: cv.rect(x, y0 + 11, x + 5, y0 + 11, 'K', 0)
        if t == 2: cv.poly([(x, y0), (x + 1, y0 - 5), (x + 3, y0)], 'K', 0); cv.poly([(x + 3, y0), (x + 5, y0 - 4), (x + 6, y0)], 'K', 0)
        cv.rect(x - 3, i['top'] + 11 + k // 3, x, i['top'] + 12 + k // 3, 'F', 0)
        cv.socket('weapon', x + 4, y0 + 4 + t)


# ---------- 2 射撃 ----------
def shooter(cv, v):
    t = tier_of(v); k = (0, 2, 4)[t] + (v in (3, 7, 9))
    biped(cv, k, 0, heads=(0, 1, 2, 3, 0, 4, 1, 2, 5, 5)[v], backs=(0, 1, 5, 2, 3, 0, 4, 6, 6, 2)[v], sh=(0, 0, 3, 1, 1, 2, 3, 2, 1, 2)[v], tier=t,
          extra=(lambda cv, i, s: cape(cv, i, v - 8) if (t == 2 and s == 0) else None))


# ---------- 3 近接 ----------
def melee(cv, v):
    t = tier_of(v); k = (0, 2, 4)[t]

    def ex(cv, i, s):
        if s == 0 and t == 2: cape(cv, i, 1)
        if s == 1 and t >= 1: cv.poly([(i['x1'] - 6, i['hy'] + 4), (i['x1'] - 10, i['hy'] + 2), (i['x1'] - 7, i['hy'] + 7)], 'B', 0)      # 膝の鉤
    biped(cv, k, 0, heads=(1, 3, 1, 2, 3, 1, 4, 2, 5, 5)[v], backs=(4, 2, 0, 4, 4, 2, 4, 0, 4, 2)[v], sh=(1, 2, 0, 2, 2, 1, 2, 1, 2, 2)[v], tier=t, arm='up', extra=ex, lean=2)


# ---------- 4 戦車 ----------
def tank(cv, v):
    t = tier_of(v); L = (0, 2, 4)[t]; tt = v % 4
    xa, xb = 7 - L // 2, 37 + L // 2
    cv.poly([(xa - 1, 37), (xb + 2, 37), (xb + 4, 40), (xb + 1, G), (xa, G), (xa - 2, 40)], 'F', 0)             # 履帯
    for j, cx in enumerate((xa + 4, (xa + xb) // 2, xb - 3)):
        with cv.part(f'wheel{j}', 'wheel', (cx, 40), None, j, False):
            cv.ell(cx, 40, 2.2, 2.2, 'M', -1); cv.px(cx, 40, 'B', 0)
    cv.poly([(xa - 1, 36), (xa + 1, 31 - t), (xb - 8, 31 - t), (xb + 2, 34), (xb + 6, 37), (xa - 1, 37)], 'A', 0, v=True)   # 楔の車体
    cv.poly([(xb - 2, 33), (xb + 8, 38), (xb + 2, 39)], 'B', 0)                                                 # 前の衝角
    cv.rect(xa + 3, 33, xa + 11, 35, 'F', 0)
    for i in range(t + 1): cv.line(xa + 4 + i * 3, 35, xa + 6 + i * 3, 33, 'K', 1, 1)
    if v in (1, 5, 6, 9):
        for j in range(4): cv.poly([(xa + 6 + j * 7, 36), (xa + 8 + j * 7, 33), (xa + 10 + j * 7, 36)], 'B', 0)    # 側面の棘
    ex = (v // 2) % 3                                                                                        # 後部の排気
    if ex == 0: cv.rect(xa, 24 - t, xa + 2, 31, 'F', 0); cv.px(xa + 1, 23 - t, 'G', 0)
    elif ex == 1: cv.rect(xa - 1, 26 - t, xa + 1, 31, 'F', 0); cv.rect(xa + 3, 23 - t, xa + 5, 31, 'F', 0); cv.px(xa + 4, 22 - t, 'G', 0)
    else: cv.ell(xa + 3, 28 - t, 3, 3, 'M', 0, ball=True)
    base = 30 - t; tx0 = 13; tx1 = 27 + t
    with cv.part('turret', 'turret', ((tx0 + tx1) // 2, base), None, 0, False):
        h = 6 + t
        if tt == 0: cv.poly([(tx0 - 1, base), (tx0 + 1, base - h), (tx1 - 2, base - h - 1), (tx1 + 3, base - 2), (tx1 + 3, base)], 'A', 0, v=True)
        elif tt == 1: cv.ell((tx0 + tx1) // 2, base - h // 2, (tx1 - tx0) // 2 + 2, h // 2 + 1, 'B', 0, v=True); cv.rect(tx0, base - 1, tx1, base, 'F', 0)
        elif tt == 2: cv.rect(tx0, base - h, tx1 + 1, base, 'A', 0, v=True); cv.rect(tx0 + 1, base - h - 2, tx0 + 5, base - h - 1, 'F', 0)
        else: cv.poly([(tx0, base), (tx0 - 2, base - h + 1), (tx0 + 5, base - h - 2), (tx1 + 2, base - 3), (tx1 + 2, base)], 'A', 0, v=True)
        cv.ell(tx0 + 5, base - h + 2, 4, 2, 'B', 0, v=True)                                                     # 片側だけの装甲
        cv.poly([(tx0 + 2, base - h), (tx0 + 1, base - h - 5 - t), (tx0 + 5, base - h)], 'B', 1)
        if t >= 1: cv.poly([(tx0 + 6, base - h), (tx0 + 8, base - h - 4 - t), (tx0 + 10, base - h)], 'B', 1)
        cv.rect(tx1 - 3, base - h + 2, tx1 - 2, base - h + 3, 'G', 1)
        if t == 2: cv.line(tx1 - 1, base - h, tx1 - 3, base - h - 7, 'K', 0, 2)
        cv.rect(tx1 + 1, base - 5, tx1 + 5, base - 2, 'M', 0); cv.rect(tx1 + 5, base - 6, tx1 + 6, base - 1, 'B', 0)
        cv.socket('weapon', tx1 + 5, base - 4)
    cv.socket('shoulder', tx0 + 5, base - 4); cv.socket('rear', xa + 3, 33); cv.socket('core', 21, 34)


# ---------- 5 飛行 ----------
def flyer(cv, v):
    t = tier_of(v); k = (0, 1, 3)[t]; ty = v % 3; y = 20
    if ty == 0:       # 禿鷹: 下へ垂れた翼
        with cv.part('wing', 'wing', (18, y - 2), None, 0, True):
            cv.poly([(12, y - 2), (5 - k, y - 9 - k), (9 - k, y - 1), (4 - k, y + 2), (14, y + 2), (24, y - 2)], 'B', -1)
        cv.poly([(9, y - 1), (17, y - 6 - k), (30 + k, y - 4), (38 + k, y + 1), (30 + k, y + 4), (13, y + 4)], 'A', 0, v=True)
        cv.ell(19, y - 4 - k, 6, 3, 'B', 0, v=True); cv.poly([(16, y - 6 - k), (15, y - 12 - k), (20, y - 6 - k)], 'B', 1)
        cv.poly([(31 + k, y - 3), (39 + k, y + 1), (33 + k, y + 3)], 'F', 0); cv.rect(34 + k, y - 1, 35 + k, y, 'G', 1)
        with cv.part('pod0', 'pod', (20, y + 4), None, 0, True):
            cv.rect(15, y + 5, 22, y + 7 + k // 2, 'F', 0); cv.px(23, y + 6, 'G', 0)
        sx, sy = 33 + k, y + 5
    elif ty == 1:     # 双胴の攻撃機
        for j, yy in enumerate((y - 6 - k, y + 3)):
            with cv.part(f'fin{j}', 'fin', (14, yy + 1), None, j, True):
                cv.rect(3 - k, yy, 14, yy + 2, 'F', 0); cv.rect(2 - k, yy - 3 + j * 4, 4 - k, yy + 2, 'B', 0); cv.px(1 - k, yy + 1, 'G', 0)
        cv.poly([(12, y - 7 - k), (26 + k, y - 5 - k), (37 + k, y - 1), (36 + k, y + 3), (26, y + 6), (12, y + 6)], 'A', 0, v=True)
        cv.rect(15, y - 2, 25, y, 'B', 0); cv.rect(30 + k, y - 2, 34 + k, y - 1, 'G', 1)
        cv.poly([(18, y - 7 - k), (20, y - 12 - k), (23, y - 6 - k)], 'B', 1)
        sx, sy = 33 + k, y + 5
    else:             # 蜂のような無人機
        with cv.part('rotor', 'rotor', (20, y - 8 - k), None, 0, False):
            cv.rect(8, y - 8 - k, 32, y - 8 - k, 'M', 0)
        cv.rect(19, y - 7 - k, 20, y - 5, 'F', 0)
        cv.ell(20, y, 9 + k, 5, 'A', 0, v=True)
        cv.poly([(27 + k, y - 3), (36 + k, y), (28 + k, y + 3)], 'F', 0); cv.rect(31 + k, y - 1, 32 + k, y, 'G', 1)
        cv.ell(15, y - 3, 4, 3, 'B', 0, v=True)
        with cv.part('tail', 'fin', (11, y), None, 0, True):
            cv.poly([(11 - k, y - 2), (3 - k, y - 5), (5 - k, y + 1), (11 - k, y + 2)], 'B', -1)
        with cv.part('pod0', 'pod', (20, y + 5), None, 0, True):
            cv.poly([(16, y + 5), (25, y + 5), (21, y + 9 + k)], 'F', 0)
        sx, sy = 31 + k, y + 5
    slashes(cv, t, 17, y + 1)
    if t == 2: cv.line(27, y - 5 - k, 25, y - 12 - k, 'K', 0, 2)
    if v in (2, 4, 7, 9): cv.line(11, y - 2, 8, y - 9 - k, 'F', 0, 2); cv.px(8, y - 10 - k, 'G', 0)
    with cv.part('arm', 'arm', (sx - 4, sy), None, 1, False):
        cv.rect(sx - 4, sy - 1, sx, sy, 'M', 0); cv.rect(sx, sy - 2, sx + 1, sy + 1, 'B', 0)
        cv.socket('weapon', sx, sy - 1)
    cv.socket('shoulder', 20, y - 2); cv.socket('rear', 12, y + 1); cv.socket('core', 22, y + 1)


# ---------- 6 砲撃 ----------
def artillery(cv, v):
    t = tier_of(v); k = (0, 1, 3)[t]; by = 32 - k
    leg1(cv, 0, 0, True, (15, by + 1), (8 - k, by - 2), (5 - k, G), 2, 'A', -1)
    leg1(cv, 2, 2, True, (31 + k, by + 1), (38 + k, by - 3), (41 + k, G), 2, 'A', -1)
    cv.poly([(10 - k, by + 2), (12, by - 4), (22, by - 6 - k), (33 + k, by - 2), (35 + k, by + 3), (22, by + 6)], 'A', 0, v=True)       # 蟹の甲
    cv.poly([(30 + k, by - 2), (38 + k, by + 1), (32 + k, by + 3)], 'F', 0); cv.rect(33 + k, by, 34 + k, by + 1, 'G', 1)
    for i in range(t + 1): cv.line(14 + i * 3, by + 2, 16 + i * 3, by, 'K', 1, 1)
    g = (v // 2) % 5
    if g == 0: cv.line(12, by - 3, 10, by - 9 - k, 'F', 0, 2); cv.px(10, by - 10 - k, 'G', 0)
    elif g == 1: cv.ell(11, by - 5, 4, 4, 'M', 0, ball=True); cv.px(11, by - 5, 'B')
    elif g == 2: cv.poly([(10, by - 3), (7, by - 10 - k), (13, by - 5)], 'B', 0); cv.poly([(13, by - 5), (12, by - 11 - k), (16, by - 6)], 'B', 0)
    elif g == 3: cv.rect(8, by - 8, 13, by - 3, 'F', 0); cv.rect(9, by - 7, 12, by - 6, 'G', 0)
    else: cv.line(11, by - 3, 9, by - 8, 'F', 0, 2); cv.line(14, by - 5, 13, by - 11 - k, 'F', 0, 2); cv.px(13, by - 12 - k, 'G', 0)
    with cv.part('arm', 'arm', (21, by - 5 - k), None, 1, False):
        st = v % 4
        if st == 0: cv.poly([(15, by - 5), (16, by - 12 - k), (25, by - 14 - k), (28, by - 6)], 'M', 0, v=True)
        elif st == 1: cv.ell(21, by - 10 - k, 7, 5, 'B', 0, v=True)
        elif st == 2: cv.rect(15, by - 13 - k, 26, by - 5, 'M', 0, v=True); cv.rect(17, by - 15 - k, 19, by - 14 - k, 'F', 0)
        else: cv.poly([(14, by - 5), (18, by - 14 - k), (27, by - 11 - k), (28, by - 5)], 'B', 0, v=True)
        cv.poly([(18, by - 12 - k), (17, by - 17 - k), (21, by - 13 - k)], 'B', 1)
        cv.line(24, by - 10 - k, 31 + k, by - 15 - k, 'F', 0, 3); cv.rect(30 + k, by - 17 - k, 32 + k, by - 14 - k, 'B', 0)
        cv.socket('weapon', 31 + k, by - 15 - k)
    if t == 2: cv.line(26, by - 12 - k, 25, by - 19 - k, 'K', 0, 2)
    leg1(cv, 1, 1, False, (17, by + 4), (11 - k, by + 1), (9 - k, G), 3, 'A', 0)
    leg1(cv, 3, 3, False, (28, by + 4), (33 + k, by + 1), (36 + k, G), 3, 'A', 0)
    cv.socket('shoulder', 20, by - 8); cv.socket('rear', 13, by); cv.socket('core', 22, by + 1)


# ---------- 7 重装 ----------
def heavy(cv, v):
    t = tier_of(v); k = (3, 4, 4)[t]

    def ex(cv, i, s):
        x0, top = i['x0'], i['top']
        if s == 0:
            if t == 2: cape(cv, i, -3)
            g = v % 4
            if g == 0:
                for j, hh in enumerate((6, 9, 5)): cv.rect(x0 + j * 3, top - hh, x0 + 1 + j * 3, top + 2, 'F', 0); cv.px(x0 + j * 3, top - hh - 1, 'G', 0)      # 煙突
            elif g == 1: cv.ell(x0 + 2, top - 1, 5, 4, 'M', 0, ball=True)
            elif g == 2: cv.rect(x0 - 2, top - 5, x0 + 6, top, 'F', 0); [cv.rect(x0 - 1 + j * 3, top - 4, x0 + j * 3, top - 3, 'G', 0) for j in range(3)]
            else: cv.poly([(x0, top + 2), (x0 - 4, top - 7), (x0 + 4, top)], 'B', 0); cv.poly([(x0 + 4, top), (x0 + 3, top - 8), (x0 + 8, top - 1)], 'B', 0)
    biped(cv, k, (4, 5, 6)[t], heads=(0, 4, 2, 0, 3, 4, 0, 2, 5, 5)[v], backs=(3, 1, 0, 2, 3, 0, 1, 2, 3, 0)[v], sh=(1, 2, 3, 2, 2, 1, 3, 2, 2, 1)[v], tier=t, extra=ex)


# ---------- 8 多脚 ----------
def walker(cv, v):
    t = tier_of(v); k = (0, 1, 3)[t]; by = 30 - k
    leg1(cv, 0, 0, True, (16, by), (8 - k, by - 6), (4 - k, G), 2, 'A', -1)
    leg1(cv, 2, 2, True, (28, by), (37 + k, by - 6), (41 + k, G), 2, 'A', -1)
    st = v % 4
    if st == 0: cv.poly([(12, by + 1), (16, by - 5), (29, by - 5), (35, by + 1), (30, by + 5), (17, by + 5)], 'A', 0, v=True)
    elif st == 1: cv.poly([(11, by + 2), (20, by - 6 - k), (34, by - 1), (36, by + 3), (22, by + 6)], 'A', 0, v=True)
    elif st == 2: cv.ell(23, by, 12, 5 + k // 2, 'A', 0, v=True)
    else: cv.poly([(12, by - 3), (30, by - 5), (36, by + 2), (28, by + 6), (14, by + 4)], 'A', 0, v=True)
    cv.ell(21, by - 4, 6 + (t > 0), 4, 'B', 0, v=True)
    sp = (v // 2) % 4
    if sp == 0: cv.poly([(16, by - 6), (14, by - 13 - k), (20, by - 7)], 'B', 1)
    elif sp == 1: cv.poly([(15, by - 6), (13, by - 11 - k), (18, by - 7)], 'B', 1); cv.poly([(20, by - 8), (22, by - 13 - k), (24, by - 7)], 'B', 1)
    elif sp == 2: cv.line(17, by - 7, 16, by - 13 - k, 'F', 0, 2); cv.px(16, by - 14 - k, 'G', 0); cv.line(21, by - 8, 21, by - 12, 'F', 0, 2)
    else: cv.rect(15, by - 10 - k, 22, by - 8, 'F', 0); cv.rect(16, by - 9 - k, 17, by - 9 - k, 'G', 0); cv.rect(20, by - 9 - k, 21, by - 9 - k, 'G', 0)
    for i in range(t + 1): cv.line(16 + i * 3, by + 3, 18 + i * 3, by + 1, 'K', 1, 1)
    cv.rect(29, by - 2, 31, by - 1, 'G', 1)
    if t == 2: cv.line(26, by - 6, 24, by - 14, 'K', 0, 2); cv.line(29, by - 5, 30, by - 10, 'K', 0, 1)
    leg1(cv, 1, 1, False, (18, by + 3), (12 - k, by - 1), (9 - k, G), 3, 'A', 0)
    leg1(cv, 3, 3, False, (27, by + 3), (34 + k, by - 1), (37 + k, G), 3, 'A', 0)
    with cv.part('arm', 'arm', (27, by + 6), None, 1, False):                                                  # 腹の下の銃架
        cv.rect(26, by + 5, 31, by + 7, 'M', 0); cv.rect(31, by + 4, 32, by + 8, 'B', 0)
        cv.socket('weapon', 31, by + 6)
    cv.socket('shoulder', 21, by - 4); cv.socket('rear', 14, by); cv.socket('core', 23, by + 1)


# ---------- 9 指揮 ----------
def commander(cv, v):
    t = tier_of(v); k = (2, 3, 5)[t]

    def ex(cv, i, s):
        x0, top = i['x0'], i['top']
        if s == 0:
            cape(cv, i, t)
            banner(cv, x0, top + 4, 10 + t + (v % 2), (3, 1, 2, 0)[v % 4])
    biped(cv, k, 1, heads=5, backs=(0, 6, 2, 0, 6, 3, 0, 6, 2, 6)[v], sh=(1, 2, 0, 3, 2, 1, 2, 3, 2, 2)[v], tier=max(1, t), arm=('low', 'up')[v % 2], extra=ex)


FAMILIES = [scout, defender, shooter, melee, tank, flyer, artillery, heavy, walker, commander]


def draw(cv, uid):
    FAMILIES[uid // 10](cv, uid % 10)
