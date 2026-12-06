"""0: 人類・連合機甲軍（味方 100 体）。箱と傾斜装甲、直立、角ばった肩、小さなバイザー。

1 行 10 体 = 量産 4（0〜3）・精鋭 4（4〜7）・指揮官 2（8〜9）。主武器は描かない
（ゲームが取り付け位置 weapon へ重ねる）。兵種の並びと歩き方は元のまま:
0 偵察・1 防衛・2 射撃・3 近接（二足）、4 戦車（履帯）、5 飛行（浮遊）、6 砲撃（四足）、
7 重装（二足）、8 多脚（四足）、9 指揮（二足）。
"""
from .px import GROUND
from .parts import leg, leg1, foot, antenna, rank, banner

G = GROUND


def tier_of(v):
    return 0 if v < 4 else (1 if v < 8 else 2)


# ---------- 頭・背・肩の部品帳 ----------
def head(cv, kind, x, y, big=0):
    """(x, y) は首の左下。上へ描く。"""
    b = big
    if kind == 0:      # 箱＋バイザー
        cv.rect(x, y - 5 - b, x + 5 + b, y - 1, 'A', 0); cv.rect(x + 3, y - 3 - b, x + 6 + b, y - 3 - b, 'G', 1); cv.px(x, y - 6 - b, 'F')
    elif kind == 1:    # 丸い単眼
        cv.ell(x + 3, y - 3 - b, 3 + b, 3, 'A', 0, v=True); cv.rect(x + 4, y - 4 - b, x + 5 + b, y - 3 - b, 'G', 1)
    elif kind == 2:    # 側面アンテナ
        cv.rect(x, y - 4 - b, x + 5 + b, y - 1, 'A', 0); cv.rect(x + 2, y - 3 - b, x + 6 + b, y - 2 - b, 'G', 0); cv.rect(x + 2, y - 3 - b, x + 6 + b, y - 3 - b, 'G', 1)
        antenna(cv, x, y - 4 - b, 5 + b)
    elif kind == 3:    # 幅広の兜＋二眼
        cv.poly([(x - 1, y - 1), (x, y - 5 - b), (x + 5 + b, y - 6 - b), (x + 7 + b, y - 3), (x + 6 + b, y - 1)], 'A', 0)
        cv.px(x + 3 + b, y - 3, 'G', 1); cv.px(x + 5 + b, y - 3, 'G', 1)
    elif kind == 4:    # センサー塔
        cv.rect(x + 1, y - 7 - b, x + 4, y - 1, 'A', 0); cv.rect(x + 2, y - 9 - b, x + 3, y - 8 - b, 'F', 0)
        cv.rect(x + 3, y - 6 - b, x + 5, y - 5 - b, 'G', 1); cv.rect(x + 3, y - 3, x + 5, y - 3, 'G', 0)
    elif kind == 5:    # 鶏冠のある指揮官の兜
        cv.rect(x, y - 5 - b, x + 5 + b, y - 1, 'A', 0); cv.rect(x + 3, y - 3 - b, x + 6 + b, y - 3 - b, 'G', 1)
        cv.poly([(x - 1, y - 5 - b), (x + 1, y - 9 - b), (x + 5 + b, y - 6 - b)], 'K', 0)
    elif kind == 6:    # 埋まった低い頭（重装）
        cv.rect(x, y - 3 - b, x + 6 + b, y - 1, 'F', 0); cv.rect(x + 2, y - 2 - b, x + 6 + b, y - 2 - b, 'G', 1)
    elif kind == 7:    # 面頬
        cv.poly([(x, y - 1), (x, y - 5 - b), (x + 4, y - 6 - b), (x + 7 + b, y - 2), (x + 5, y - 1)], 'A', 0)
        cv.line(x + 3, y - 4 - b, x + 6 + b, y - 2, 'G', 1)


def back(cv, kind, x, y0, y1):
    """(x, y0..y1) は背中の面。左へ描く。"""
    h = y1 - y0
    if kind == 0:      # 薄い背嚢
        cv.rect(x - 3, y0 + 1, x, y1 - 2, 'F', 0)
    elif kind == 1:    # 弾薬箱
        cv.rect(x - 5, y0 + 1, x, y1 - 1, 'M', 0); cv.rect(x - 4, y0 + 3, x - 1, y0 + 3, 'K', 0); cv.rect(x - 5, y0, x - 2, y0, 'F', 0)
    elif kind == 2:    # 双発の推進器
        cv.rect(x - 4, y0, x, y1 - 2, 'F', 0)
        for yy in (y0 + 1, y0 + 2 + h // 2):
            cv.rect(x - 7, yy, x - 4, yy + 2, 'M', 0); cv.px(x - 8, yy + 1, 'G', 0)
    elif kind == 3:    # 皿型レーダー
        cv.rect(x - 3, y0 + 2, x, y1 - 2, 'F', 0); cv.line(x - 2, y0 + 2, x - 3, y0 - 5, 'F', 0, 1)
        cv.poly([(x - 8, y0 - 8), (x - 4, y0 - 6), (x - 2, y0 - 2), (x - 5, y0 - 3)], 'A', 0); cv.px(x - 4, y0 - 5, 'G', 0)
    elif kind == 4:    # 斜めのミサイル架
        cv.rect(x - 3, y0 + 2, x, y1 - 2, 'F', 0)
        cv.poly([(x - 8, y0 + 1), (x - 3, y0 - 5), (x + 1, y0 - 3), (x - 4, y0 + 4)], 'M', 0)
        cv.px(x - 2, y0 - 5, 'K', 1); cv.px(x, y0 - 4, 'K', 1, False)
    elif kind == 5:    # 燃料の筒
        cv.rect(x - 3, y0, x - 1, y1 - 1, 'B', 0, v=True); cv.rect(x - 6, y0 + 2, x - 4, y1 - 2, 'B', -1, v=True); cv.rect(x - 3, y0 + h // 2, x - 1, y0 + h // 2, 'K', 0)
    elif kind == 6:    # 通信アンテナの束
        cv.rect(x - 4, y0 + 1, x, y1 - 2, 'F', 0); cv.rect(x - 5, y0 + 3, x - 4, y0 + 5, 'G', 0)
        antenna(cv, x - 1, y0, 9, lean=2); antenna(cv, x - 3, y0, 6, lean=3)
    elif kind == 7:    # 迫撃砲の筒
        cv.rect(x - 3, y0 + 2, x, y1 - 2, 'F', 0); cv.line(x - 2, y0 + 3, x - 7, y0 - 6, 'M', 0, 3); cv.px(x - 8, y0 - 7, 'F')
    elif kind == 8:    # 放熱板
        cv.rect(x - 3, y0 + 1, x, y1 - 2, 'F', 0)
        for i in range(3): cv.line(x - 3, y0 + 2 + i * 3, x - 8, y0 - 1 + i * 3, 'B', 0, 1)


def shoulder(cv, kind, x, y, tier):
    if kind == 0: cv.rect(x - 2, y - 1, x + 2, y + 1, 'A', -1)
    elif kind == 1: cv.ell(x, y, 4, 3, 'B', 0, v=True)
    elif kind == 2: cv.rect(x - 4, y - 3, x + 3, y + 2, 'B', 0, v=True)
    elif kind == 3: cv.poly([(x - 4, y + 2), (x - 3, y - 4), (x + 3, y - 3), (x + 4, y + 2)], 'B', 0)
    if kind: rank(cv, tier, x - 2, y - 1)


# ---------- 二足の骨組み ----------
def biped(cv, k=0, wide=0, heads=0, backs=0, sh=0, tier=0, lean=0, arm='fwd', legm=('B', 'A'), extra=None, chest=0):
    """k=体格（0〜6）, wide=肩幅の上乗せ, lean=前傾（画素）, arm=fwd/up/low/shield。"""
    LL = 11 + (k * 2) // 3; hy = G - LL; TH = 10 + k - k // 4 + wide // 2; top = hy - TH; TW = 9 + k + wide
    x0 = 21 - TW // 2; x1 = x0 + TW; w = 3 + (k >= 3) + (wide >= 3); kn = hy + LL // 2
    leg(cv, 0, 0, True, (x0 + 2, hy), (x0 + 1, kn), (x0 + 2, G - 2), w, legm[0], legm[0], 0, 5 + (w > 3))
    info = dict(hy=hy, top=top, x0=x0, x1=x1, TW=TW, TH=TH)
    L = lean
    back(cv, backs, x0 + L // 2, top + 1, hy - 1)
    cv.poly([(x0 + L // 2, top + 1), (x1 - 1 + L, top), (x1 + 1 + L, top + TH // 2), (x1 - 2 + L // 2, hy), (x0 + 1, hy)], 'A', 0, v=True)
    if chest == 0: cv.rect(x1 - 4 + L, top + 2, x1 - 1 + L, top + 4 + k // 3, 'B', 0); cv.px(x1 - 3 + L, top + 3, 'K', 1)
    elif chest == 1: cv.rect(x0 + 3 + L, top + 3, x1 - 2 + L, top + 4, 'B', 0); cv.rect(x1 - 3 + L, top + 6, x1 - 1 + L, top + 6, 'G', 0)
    else:
        cv.poly([(x0 + 3 + L, top + 2), (x1 - 1 + L, top + 2), (x1 + L, top + TH // 2), (x0 + 4 + L // 2, top + TH // 2)], 'B', 0); cv.px(x1 - 3 + L, top + 4, 'K', 1)
    cv.rect(x0 + 2, hy - 1, x1 - 3 + L // 2, hy + 1, 'F', 0)                 # 腰
    head(cv, heads, 21 - 2 + L + k // 3, top + 1, big=(k >= 4))
    if extra: extra(cv, info)
    leg(cv, 1, 3, False, (x1 - 3, hy), (x1 - 2, kn), (x1 - 3, G - 2), w, legm[1], legm[1], 0, 5 + (w > 3), plate=legm[0])
    sx, sy = x1 - 4 + L, top + 3
    shoulder(cv, sh, sx - 1, sy - 1, tier)
    with cv.part('arm', 'arm', (sx + 1, sy + 1), None, 1, False):
        if arm == 'fwd':
            ex, ey, hx, hyy = x1 + 1 + L, sy + 4, x1 + 5 + L + k // 3, sy + 4
        elif arm == 'up':
            ex, ey, hx, hyy = x1 + 2 + L, sy + 1, x1 + 5 + L, sy - 3
        else:
            ex, ey, hx, hyy = x1 + L, sy + 5, x1 + 4 + L, sy + 7
        cv.line(sx + 1, sy + 1, ex, ey, 'F', 0, 2 + (k >= 4)); cv.line(ex, ey, hx, hyy, 'A', 0, 2 + (k >= 4))
        cv.rect(hx, hyy - 1, hx + 1 + (k >= 4), hyy + 1, 'M', 0)             # 武器の取り付け部
        cv.socket('weapon', hx + 1, hyy)
    cv.socket('shoulder', sx - 1, sy - 1); cv.socket('rear', x0 + 1, top + TH // 2); cv.socket('core', 21 + L // 2, top + TH // 2 + 1)
    return info


# ---------- 0 偵察 ----------
def scout(cv, v):
    t = tier_of(v); k = (0, 1, 3)[t]
    hy = 30 - k
    with cv.part('leg0_upper', 'leg_upper', (20, hy), None, 0, True): cv.line(20, hy, 15, hy + 5, 'B', 0, 2 + (t > 0))
    with cv.part('leg0_lower', 'leg_lower', (15, hy + 5), 'leg0_upper', 0, True):
        cv.line(15, hy + 5, 19, G - 2, 'F', 0, 2); foot(cv, 18, 0, 4)
    # 前傾の莢
    cv.poly([(14 - k, hy - 5), (24, hy - 8 - k), (32 + k, hy - 6 - k // 2), (33 + k, hy - 2), (24, hy + 1), (16 - k, hy)], 'A', 0, v=True)
    cv.rect(18, hy - 4, 22 + k, hy - 3, 'B', 0); cv.px(20, hy - 4, 'K', 1)
    eye = v % 4
    if eye == 0: cv.rect(28 + k, hy - 5 - k // 2, 31 + k, hy - 3 - k // 2, 'F', 0); cv.rect(29 + k, hy - 5 - k // 2, 31 + k, hy - 4 - k // 2, 'G', 1)
    elif eye == 1: cv.ell(30 + k, hy - 4 - k // 2, 2, 2, 'G', 0, ball=True)
    elif eye == 2:
        for i in range(3): cv.px(27 + k + i * 2, hy - 5 - k // 2 + i, 'G', 1)
    else: cv.rect(27 + k, hy - 4 - k // 2, 32 + k, hy - 4 - k // 2, 'G', 1)
    tail = (v // 2) % 4
    if tail == 0: antenna(cv, 17 - k, hy - 6, 9, lean=5); antenna(cv, 19 - k, hy - 7, 6, lean=3)
    elif tail == 1:
        cv.line(14 - k, hy - 3, 7 - k, hy - 6, 'F', 0, 2); cv.rect(5 - k, hy - 9, 7 - k, hy - 5, 'B', 0)        # 尾の安定板
    elif tail == 2:
        cv.line(20, hy - 8 - k, 19, hy - 12 - k, 'F', 0, 1); cv.poly([(14, hy - 15 - k), (20, hy - 14 - k), (23, hy - 11 - k), (17, hy - 11 - k)], 'A', 0); cv.px(19, hy - 13 - k, 'G', 0)   # 皿
    else:
        antenna(cv, 16 - k, hy - 6, 11, lean=2); cv.rect(11 - k, hy - 4, 14 - k, hy - 1, 'M', 0); cv.px(10 - k, hy - 2, 'G', 0)     # 推進器
    if t >= 1:
        cv.poly([(17, hy - 7 - k), (22, hy - 11 - k), (26, hy - 8 - k)], 'B', 0)                                # 精鋭: 背の装甲
        rank(cv, t, 19, hy - 2, 3)
    if t == 2: banner(cv, 16 - k, hy - 6, 10, 2)
    with cv.part('arm', 'arm', (28 + k, hy), None, 1, False):
        cv.rect(27 + k, hy, 31 + k, hy + 1, 'M', 0); cv.rect(31 + k, hy - 1, 32 + k, hy + 2, 'F', 0)             # 顎の銃架
        cv.socket('weapon', 31 + k, hy)
    with cv.part('leg1_upper', 'leg_upper', (24, hy), None, 3, False): cv.line(24, hy, 19, hy + 6, 'A', 0, 2 + (t > 0))
    with cv.part('leg1_lower', 'leg_lower', (19, hy + 6), 'leg1_upper', 3, False):
        cv.line(19, hy + 6, 24, G - 2, 'F', 0, 2); cv.px(19, hy + 6, 'B'); foot(cv, 23, 0, 4)
    cv.socket('shoulder', 22, hy - 5); cv.socket('rear', 16, hy - 3); cv.socket('core', 24, hy - 3)


# ---------- 1 防衛 ----------
def defender(cv, v):
    t = tier_of(v); k = (1, 2, 4)[t]; st = v % 5

    i = biped(cv, k, 1, heads=(0, 3, 1, 7, 0, 3, 7, 1, 5, 5)[v], backs=(0, 1, 0, 5, 2, 8, 1, 6, 6, 2)[v], sh=(0, 0, 1, 1, 2, 2, 3, 3, 3, 2)[v], tier=t, arm='low')
    x = i['x1'] + 2; y0 = i['top'] + 2 - t; y1 = G
    with cv.part('arm', 'arm', (0, 0)):
        if st == 0: cv.rect(x, y0, x + 5, y1, 'B', 0, v=True); cv.rect(x + 1, y0 + 2, x + 4, y0 + 3, 'K', 0)
        elif st == 1:
            cv.poly([(x, y0 + 2), (x + 3, y0), (x + 6, y0 + 2), (x + 6, y1), (x, y1)], 'B', 0, v=True); cv.rect(x + 2, y0 + 5, x + 4, y0 + 7, 'G', 0)
        elif st == 2:
            cv.rect(x, y0, x + 6, y1, 'A', 0, v=True); cv.rect(x + 1, y0 + 1, x + 5, y1 - 1, 'B', 0); cv.line(x + 1, y0 + 6, x + 5, y0 + 2, 'K', 1)
        elif st == 3:
            cv.poly([(x, y0), (x + 6, y0 + 3), (x + 6, y1 - 3), (x, y1)], 'B', 0, v=True); cv.rect(x + 2, y0 + 6, x + 3, y1 - 6, 'A', 0)
        else:
            cv.rect(x, y0 + 1, x + 4, y1, 'M', 0, v=True); cv.rect(x + 5, y0, x + 6, y1, 'G', 0); cv.rect(x + 1, y0 + 4, x + 3, y0 + 5, 'K', 0)
        if t: cv.rect(x, (y0 + y1) // 2, x + 5, (y0 + y1) // 2, 'K', 0)
        if t == 2: cv.poly([(x + 1, y0), (x + 3, y0 - 4), (x + 5, y0)], 'K', 0)
        cv.rect(x - 2, i['top'] + 8, x, i['top'] + 9, 'F', 0)
        cv.socket('weapon', x + 4, y0 + 3 + t)


# ---------- 2 射撃 ----------
def shooter(cv, v):
    t = tier_of(v); k = (0, 2, 4)[t] + (v in (3, 7, 9))
    biped(cv, k, 0, heads=(0, 1, 2, 3, 0, 4, 1, 3, 5, 5)[v], backs=(0, 1, 5, 3, 2, 1, 4, 6, 6, 2)[v], sh=(0, 0, 0, 1, 1, 2, 2, 1, 3, 3)[v], tier=t, chest=(0, 0, 1, 0, 2, 0, 1, 2, 2, 0)[v],
          extra=(lambda cv, i: (antenna(cv, i['x0'] + 2, i['top'], 7), banner(cv, i['x0'] - 1, i['top'] + 2, 9, 2 if v == 8 else 0)) if t == 2 else None))


# ---------- 3 近接 ----------
def melee(cv, v):
    t = tier_of(v); k = (0, 2, 4)[t]

    def ex(cv, i):
        x0, top, hy = i['x0'], i['top'], i['hy']
        if v % 2: cv.poly([(x0 + 1, top + 1), (x0 - 4, top - 5 - t), (x0 + 4, top - 1)], 'B', 0)        # 背の安定翼
        if t >= 1: cv.poly([(i['x1'] - 3, hy + 3), (i['x1'] + 2, hy + 1), (i['x1'] - 1, hy + 6)], 'B', 0)   # 膝の刃
        if t == 2: cv.poly([(x0, top + 2), (x0 - 6, hy + 4), (x0 - 2, hy + 6), (x0 + 1, hy)], 'B', -1)     # 外套
    biped(cv, k, 0, heads=(7, 1, 7, 3, 7, 3, 1, 7, 5, 5)[v], backs=(0, 2, 0, 2, 2, 8, 2, 8, 2, 8)[v], sh=(1, 1, 2, 3, 2, 3, 3, 2, 3, 3)[v], tier=t, lean=2, arm='up', chest=(0, 2, 0, 2, 2, 0, 2, 0, 2, 2)[v], extra=ex)


# ---------- 4 戦車 ----------
def tank(cv, v):
    t = tier_of(v); L = (0, 2, 4)[t]; tt = v % 4
    xa, xb = 8 - L // 2, 38 + L // 2
    cv.rect(xa, 37, xb, G, 'F', 0); cv.rect(xa - 1, 38, xb + 1, G - 1, 'F', 0)                             # 履帯
    cv.rect(xa - 1, 37, xb + 1, 37, 'M', 0)
    for j, cx in enumerate((xa + 5, (xa + xb) // 2, xb - 5)):
        with cv.part(f'wheel{j}', 'wheel', (cx, 40), None, j, False):
            cv.ell(cx, 40, 2.2, 2.2, 'M', 0); cv.px(cx, 40, 'B', 0)
    cv.poly([(xa - 1, 36), (xa + 2, 30 - t), (xb - 4, 30 - t), (xb + 3, 36)], 'A', 0, v=True)             # 傾斜した車体
    cv.rect(xa + 4, 33, xa + 12, 35, 'B', 0)
    for i in range(t + 1):
        cv.px(xa + 5 + i * 3, 34, 'K', 1); cv.px(xa + 6 + i * 3, 33, 'K', 1, False); cv.px(xa + 7 + i * 3, 34, 'K', 1, False)
    if v in (2, 5, 6, 9): cv.rect(xa, 35, xb - 6, 37, 'A', -1); cv.rect(xa + 2, 36, xb - 8, 36, 'B', 0)   # 側面の増加装甲
    if v in (3, 7): cv.rect(xa - 2, 29 - t, xa + 2, 34, 'M', 0); cv.rect(xa - 2, 31 - t, xa + 2, 31 - t, 'K', 0)     # 後部の予備燃料
    base = 29 - t; tx0 = 14 - (t > 0); tx1 = 30 + t
    with cv.part('turret', 'turret', ((tx0 + tx1) // 2, base), None, 0, False):
        h = 7 + t
        if tt == 0: cv.poly([(tx0, base), (tx0 + 2, base - h), (tx1 - 3, base - h), (tx1 + 2, base - 3), (tx1 + 2, base)], 'A', 0, v=True)
        elif tt == 1: cv.rect(tx0, base - h, tx1, base, 'A', 0, v=True); cv.rect(tx0 - 3, base - h + 1, tx0 - 1, base - 1, 'M', 0)
        elif tt == 2: cv.ell((tx0 + tx1) // 2, base - h // 2, (tx1 - tx0) // 2 + 1, h // 2 + 1, 'A', 0, v=True); cv.rect(tx0, base - 1, tx1, base, 'A', -1)
        else: cv.poly([(tx0 - 2, base), (tx0, base - h + 2), (tx0 + 6, base - h), (tx1 + 3, base - 2), (tx1 + 3, base)], 'A', 0, v=True)
        cv.rect(tx0 + 3, base - h + 2, tx0 + 8, base - h + 4, 'B', 0)
        cv.rect(tx1 - 4, base - h + 2 + (tt == 3) * 2, tx1 - 1, base - h + 3 + (tt == 3) * 2, 'G', 1)
        top = base - h
        g = (v // 2) % 5
        if g == 0: cv.rect(tx0 + 5, top - 3, tx0 + 9, top - 1, 'F', 0); cv.rect(tx0 + 10, top - 2, tx0 + 13, top - 2, 'M', 0)      # 車長の機銃
        elif g == 1: cv.line(tx0 + 6, top - 1, tx0 + 6, top - 4, 'F', 0, 1); cv.poly([(tx0 + 2, top - 7), (tx0 + 8, top - 6), (tx0 + 10, top - 3), (tx0 + 4, top - 3)], 'A', 0)   # レーダー
        elif g == 2: cv.poly([(tx0 + 2, top - 1), (tx0 + 4, top - 6), (tx0 + 11, top - 6), (tx0 + 12, top - 1)], 'M', 0); cv.rect(tx0 + 5, top - 5, tx0 + 6, top - 4, 'K', 0); cv.rect(tx0 + 8, top - 5, tx0 + 9, top - 4, 'K', 0)   # 誘導弾の箱
        elif g == 3: cv.rect(tx0 + 3, top - 2, tx0 + 6, top - 1, 'F', 0); cv.rect(tx1 - 6, top - 3, tx1 - 3, top - 1, 'B', 0)     # 発煙筒と照準器
        else: cv.rect(tx0 + 4, top - 2, tx0 + 10, top - 1, 'B', 0); cv.rect(tx0 + 6, top - 4, tx0 + 8, top - 3, 'G', 0)
        antenna(cv, tx0 + 2, top, 8 + t * 2)
        if t == 2: cv.poly([(tx0 + 1, top - 10), (tx0 - 5, top - 9), (tx0 + 1, top - 7)], 'K', 0)
        cv.rect(tx1 + 1, base - 5, tx1 + 5, base - 2, 'M', 0); cv.rect(tx1 + 5, base - 6, tx1 + 6, base - 1, 'F', 0)        # 防盾（ここへ主砲が付く）
        cv.socket('weapon', tx1 + 5, base - 4)
    cv.socket('shoulder', tx0 + 6, base - 4); cv.socket('rear', xa + 3, 33); cv.socket('core', 22, 33)


# ---------- 5 飛行 ----------
def flyer(cv, v):
    t = tier_of(v); k = (0, 1, 3)[t]; ty = v % 3; y = 20
    if ty == 0:       # 回転翼の攻撃ヘリ
        with cv.part('tail', 'fin', (13, y - 2), None, 0, True):
            cv.line(5 - k, y - 5, 13, y - 1, 'A', -1, 2); cv.rect(3 - k, y - 9, 5 - k, y - 4, 'B', 0); cv.px(4 - k, y - 10, 'K')
        cv.poly([(11, y - 4), (27 + k, y - 6 - k // 2), (36 + k, y - 2), (37 + k, y + 2), (28, y + 5 + k // 2), (13, y + 3)], 'A', 0, v=True)
        cv.poly([(29 + k, y - 4), (35 + k, y - 2), (36 + k, y + 1), (30 + k, y)], 'G', 0)
        cv.rect(15, y - 1, 24, y, 'B', 0); cv.px(19, y - 1, 'K', 1)
        cv.rect(19, y - 9 - k // 2, 20, y - 6, 'F', 0)
        with cv.part('rotor', 'rotor', (20, y - 10 - k // 2), None, 0, False):
            cv.rect(6, y - 10 - k // 2, 34, y - 10 - k // 2, 'M', 0)
        with cv.part('pod0', 'pod', (20, y + 4), None, 0, True):
            cv.rect(15, y + 5 + k // 2, 23, y + 7 + k // 2, 'F', 0); cv.rect(24, y + 6 + k // 2, 25, y + 6 + k // 2, 'K', 0)
        if t: cv.rect(12, y + 1, 16, y + 2, 'B', 0); rank(cv, t, 21, y + 2, 3)
        sx, sy = 33 + k, y + 4
    elif ty == 1:     # 双発の VTOL
        cv.poly([(9, y - 2), (16, y - 5 - k), (31 + k, y - 4 - k), (38 + k, y), (30 + k, y + 4), (12, y + 3)], 'A', 0, v=True)
        cv.poly([(30 + k, y - 3 - k), (36 + k, y), (30 + k, y)], 'G', 0)
        cv.rect(14, y - 1, 26, y, 'B', 0); cv.px(18, y - 1, 'K', 1)
        with cv.part('tail', 'fin', (10, y - 2), None, 0, True):
            cv.poly([(4, y - 8 - k), (8, y - 8 - k), (12, y - 2), (8, y - 1)], 'B', 0)
        for j, cx in enumerate((14, 26 + k)):
            with cv.part(f'pod{j}', 'pod', (cx, y + 3), None, j, False):
                cv.rect(cx - 4, y + 3, cx + 4, y + 7 + k // 2, 'F', 0); cv.rect(cx - 3, y + 4, cx + 3, y + 5, 'M', 0); cv.rect(cx - 2, y + 8 + k // 2, cx + 2, y + 8 + k // 2, 'G', 0)
        if t: rank(cv, t, 20, y + 1, 3)
        if t == 2: antenna(cv, 18, y - 5 - k, 6)
        sx, sy = 35 + k, y + 3
    else:             # 翼のある無人機
        with cv.part('wing', 'wing', (20, y - 2), None, 0, True):
            cv.poly([(14, y - 2), (8 - k, y - 10 - k), (14 - k, y - 10 - k), (25, y - 2)], 'B', 0)
        cv.poly([(8, y), (14, y - 3), (30 + k, y - 3), (38 + k, y + 1), (30 + k, y + 4), (12, y + 3)], 'A', 0, v=True)
        cv.rect(31 + k, y - 1, 34 + k, y, 'G', 1)
        cv.rect(15, y, 22, y + 1, 'B', 0); cv.px(18, y, 'K', 1)
        with cv.part('tail', 'fin', (9, y), None, 0, True):
            cv.poly([(4, y - 5), (7, y - 5), (10, y), (7, y + 1)], 'A', -1)
        cv.rect(5, y + 1, 8, y + 2, 'M', 0); cv.px(4, y + 1, 'G', 0); cv.px(3, y + 2, 'G', -1, False)
        with cv.part('pod0', 'pod', (20, y + 4), None, 0, True):
            cv.poly([(16, y + 4), (26, y + 4), (22, y + 8 + k)], 'B', -1)
        if t: rank(cv, t, 24, y - 1, 3)
        sx, sy = 34 + k, y + 4
    if v in (3, 4, 7, 9): cv.rect(22, y - 6 - k, 26, y - 5 - k, 'F', 0); cv.px(27, y - 6 - k, 'G', 0)       # 背のセンサー
    with cv.part('arm', 'arm', (sx - 4, sy), None, 1, False):
        cv.rect(sx - 4, sy, sx, sy + 1, 'M', 0); cv.rect(sx, sy - 1, sx + 1, sy + 2, 'F', 0)
        cv.socket('weapon', sx, sy)
    cv.socket('shoulder', 22, y - 2); cv.socket('rear', 12, y); cv.socket('core', 22, y + 1)


# ---------- 6 砲撃（四足の砲台） ----------
def artillery(cv, v):
    t = tier_of(v); k = (0, 1, 3)[t]; by = 31 - k
    leg1(cv, 0, 0, True, (15, by + 2), (9 - k, by + 5), (7 - k, G), 2, 'B', 0)
    leg1(cv, 2, 2, True, (28, by + 2), (35 + k, by + 5), (37 + k, G), 2, 'B', 0)
    cv.poly([(11 - k, by + 4), (13, by - 3), (31 + k, by - 3), (34 + k, by + 2), (30, by + 5), (14, by + 5)], 'A', 0, v=True)   # 台座
    cv.rect(15, by, 24, by + 1, 'B', 0)
    for i in range(t + 1): cv.px(16 + i * 3, by, 'K', 1)
    cv.rect(27 + k, by - 1, 30 + k, by, 'G', 1)
    # 砲架（腕として反動で動く）
    with cv.part('arm', 'arm', (20, by - 3), None, 1, False):
        st = v % 4
        if st == 0: cv.poly([(15, by - 3), (17, by - 11 - k), (25, by - 12 - k), (27, by - 3)], 'M', 0, v=True)
        elif st == 1: cv.rect(15, by - 10 - k, 26, by - 3, 'M', 0, v=True); cv.rect(12, by - 9 - k, 14, by - 5, 'F', 0)
        elif st == 2: cv.ell(21, by - 8 - k // 2, 6, 5 + k // 2, 'M', 0, ball=True)
        else: cv.poly([(14, by - 3), (14, by - 9 - k), (22, by - 13 - k), (28, by - 8), (27, by - 3)], 'M', 0, v=True)
        cv.rect(18, by - 8 - k, 22, by - 6 - k, 'B', 0); cv.px(20, by - 7 - k, 'K', 1)
        cv.line(24, by - 8 - k, 31 + k, by - 13 - k, 'F', 0, 3)                                              # 斜め上を向く砲耳
        cv.rect(30 + k, by - 15 - k, 32 + k, by - 12 - k, 'M', 0)
        cv.socket('weapon', 31 + k, by - 13 - k)
    g = (v // 2) % 5
    if g == 1: cv.rect(9 - k, by - 6, 13, by - 1, 'F', 0); cv.rect(10 - k, by - 5, 12, by - 4, 'K', 0)           # 弾薬箱
    elif g == 2: antenna(cv, 13, by - 3, 12, lean=2); cv.rect(10, by - 5, 12, by - 3, 'G', 0)
    elif g == 3: cv.ell(11, by - 5, 3, 3, 'B', 0, ball=True)                                                     # 弾倉の筒
    elif g == 4: cv.line(12, by - 3, 11, by - 9, 'F', 0, 1); cv.poly([(6, by - 12), (12, by - 11), (14, by - 8), (8, by - 8)], 'A', 0)
    if t == 2: banner(cv, 13, by - 3, 13, 1)
    leg1(cv, 1, 1, False, (17, by + 4), (12 - k, by + 7), (11 - k, G), 3, 'A', 0)
    leg1(cv, 3, 3, False, (29, by + 4), (33 + k, by + 7), (35 + k, G), 3, 'A', 0)
    cv.socket('shoulder', 20, by - 6); cv.socket('rear', 13, by); cv.socket('core', 22, by + 1)


# ---------- 7 重装 ----------
def heavy(cv, v):
    t = tier_of(v); k = (3, 4, 5)[t]

    def ex(cv, i):
        x0, x1, top = i['x0'], i['x1'], i['top']
        g = v % 5
        if g == 0: cv.rect(x0 + 1, top - 5, x0 + 9, top, 'F', 0); [cv.rect(x0 + 2 + j * 3, top - 4, x0 + 3 + j * 3, top - 3, 'K', 0) for j in range(3)]     # ミサイル架
        elif g == 1: cv.line(x0 + 3, top, x0 - 1, top - 9, 'M', 0, 3); cv.px(x0 - 2, top - 10, 'F')                                                      # 肩の臼砲
        elif g == 2: cv.rect(x0, top - 3, x0 + 5, top, 'B', 0); cv.rect(x0 + 7, top - 2, x1 - 2, top, 'B', 0)                                             # 増加装甲の塊
        elif g == 3: cv.ell(x0 + 4, top - 2, 4, 3, 'M', 0, ball=True); cv.px(x0 + 5, top - 3, 'G', 0)                                                    # 弾倉の筒
        else: cv.rect(x0 + 1, top - 6, x0 + 3, top, 'F', 0); cv.rect(x0 + 5, top - 4, x0 + 7, top, 'F', 0); cv.px(x0 + 2, top - 7, 'G', 0)                # 排気塔
        if t == 2: banner(cv, x0, top + 7, 8, 1)
    biped(cv, k, 4 + (t == 1), heads=(6, 6, 0, 6, 3, 6, 6, 3, 5, 5)[v], backs=(1, 5, 2, 8, 2, 1, 5, 4, 6, 2)[v], sh=(2, 3, 2, 3, 2, 3, 3, 2, 3, 3)[v], tier=max(t, 0), chest=(0, 2, 1, 0, 2, 1, 2, 0, 2, 2)[v], legm=('B', 'A'), extra=ex)


# ---------- 8 多脚 ----------
def walker(cv, v):
    t = tier_of(v); k = (0, 1, 3)[t]; by = 29 - k
    leg1(cv, 0, 0, True, (16, by), (7 - k, by - 6), (3 - k, G), 2, 'B', 0)
    leg1(cv, 2, 2, True, (29, by), (38 + k, by - 6), (42 + k, G), 2, 'B', 0)
    st = v % 4
    if st == 0: cv.poly([(12, by + 1), (16, by - 6 - k), (30, by - 6 - k), (35, by + 1), (30, by + 5), (17, by + 5)], 'A', 0, v=True)
    elif st == 1: cv.ell(23, by - 1, 12, 6 + k // 2, 'A', 0, v=True)
    elif st == 2: cv.rect(13, by - 6 - k, 33, by + 4, 'A', 0, v=True); cv.rect(11, by - 3, 12, by + 2, 'F', 0)
    else: cv.poly([(11, by + 3), (14, by - 4), (24, by - 8 - k), (34, by - 3), (36, by + 3), (24, by + 6)], 'A', 0, v=True)
    cv.rect(16, by - 1, 25, by, 'B', 0)
    for i in range(t + 1): cv.px(17 + i * 3, by - 1, 'K', 1)
    cv.rect(28, by - 3, 31, by - 2, 'G', 1)
    g = (v // 2) % 5
    if g == 0: antenna(cv, 15, by - 6 - k, 8)
    elif g == 1: cv.rect(14, by - 10 - k, 20, by - 6 - k, 'F', 0); cv.rect(15, by - 9 - k, 16, by - 8 - k, 'K', 0); cv.rect(18, by - 9 - k, 19, by - 8 - k, 'K', 0)
    elif g == 2: cv.line(17, by - 6 - k, 16, by - 11 - k, 'F', 0, 1); cv.poly([(11, by - 14 - k), (17, by - 13 - k), (19, by - 10 - k), (13, by - 10 - k)], 'A', 0)
    elif g == 3: cv.ell(17, by - 8 - k, 3, 3, 'B', 0, ball=True); antenna(cv, 21, by - 6 - k, 6)
    else: cv.rect(13, by - 9 - k, 15, by - 5 - k, 'F', 0); cv.rect(17, by - 8 - k, 19, by - 5 - k, 'F', 0); cv.px(14, by - 10 - k, 'G', 0)
    if t == 2: banner(cv, 14, by - 5 - k, 12, 0)
    with cv.part('arm', 'arm', (27, by - 6 - k), None, 1, False):
        cv.ell(27, by - 7 - k, 4, 3, 'B', 0, v=True)                                                            # 上の小砲塔
        cv.rect(30, by - 8 - k, 34, by - 6 - k, 'M', 0); cv.rect(34, by - 9 - k, 35, by - 5 - k, 'F', 0)
        cv.socket('weapon', 34, by - 7 - k)
    leg1(cv, 1, 1, False, (18, by + 3), (11 - k, by - 1), (8 - k, G), 3, 'A', 0)
    leg1(cv, 3, 3, False, (28, by + 3), (35 + k, by - 1), (38 + k, G), 3, 'A', 0)
    cv.socket('shoulder', 22, by - 4); cv.socket('rear', 14, by); cv.socket('core', 23, by + 1)


# ---------- 9 指揮 ----------
def commander(cv, v):
    t = tier_of(v); k = (2, 3, 5)[t]

    def ex(cv, i):
        x0, top, hy = i['x0'], i['top'], i['hy']
        banner(cv, x0 - 1, top + 3, 10 + t + (v % 2), v % 4)
        if v % 3 == 0: antenna(cv, x0 + 2, top, 8, lean=1)
        if v % 3 == 1: cv.line(x0 + 1, top + 1, x0, top - 4, 'F', 0, 1); cv.poly([(x0 - 4, top - 7), (x0 + 2, top - 6), (x0 + 4, top - 3), (x0 - 2, top - 3)], 'A', 0)
        if t >= 1: cv.poly([(x0, top + 3), (x0 - 4 - t, hy + 5), (x0 - 1, hy + 7), (x0 + 2, hy + 1)], 'B', -1)   # 外套
    biped(cv, k, 1, heads=(5, 5, 3, 5, 5, 4, 5, 3, 5, 5)[v], backs=(6, 0, 6, 3, 6, 6, 2, 6, 6, 2)[v], sh=(2, 1, 3, 2, 3, 2, 3, 3, 3, 3)[v], tier=max(1, t), chest=(2, 0, 2, 1, 2, 2, 0, 2, 2, 2)[v], extra=ex)


FAMILIES = [scout, defender, shooter, melee, tank, flyer, artillery, heavy, walker, commander]
FAMILY_NAMES = ['偵察機', '防衛機', '射撃機', '近接機', '戦車', '飛行機', '砲撃機', '重装機', '多脚機', '指揮機']


def draw(cv, uid):
    FAMILIES[uid // 10](cv, uid % 10)
