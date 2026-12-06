"""案 C「部品帳」: 勢力ごとの部品を組んで機体を描く。全機 右向きで描き、敵は最後に左右反転する。"""
from px import Cv, T, GROUND

G = GROUND


# ---------- 共通の小部品 ----------
def flash(cv, x, y, t, big=False):
    if not t.flash: return
    for dx, dy, s in ((0, 0, 2), (1, 0, 2), (2, 0, 1), (3, 0, 0), (1, -1, 1), (1, 1, 1)) + (((2, -2, 0), (2, 2, 0), (4, 0, 0), (0, -1, 1), (0, 1, 1)) if big else ()):
        cv.glowfx(x + dx, y + dy, 'G', s)


def antenna(cv, x, y, h, tip='G', lean=0):
    cv.line(x, y, x - lean, y - h, 'F', 1)
    cv.px(x - lean, y - h, tip, 1)


def foot(cv, x, s=0, n=5, m='F'):
    cv.rect(x, G - 1, x + n - 1, G, m, s)


def leg(cv, hip, knee, ank, w=3, mt='A', ms='A', s=0, toe=5):
    cv.line(hip[0], hip[1], knee[0], knee[1], mt, s, w)
    cv.line(knee[0], knee[1], ank[0], ank[1], ms, s, w)
    cv.px(knee[0], knee[1], 'F', s)
    foot(cv, ank[0] - 1, s, toe)


def rank(cv, tier, x, y):
    """階級: 精鋭=肩に帯 1 本、指揮官=帯 2 本。色は勢力の部隊章の色 K。"""
    for i in range(tier):
        cv.rect(x, y + i * 2, x + 3, y + i * 2, 'K', 1)


def banner(cv, x, y, h=9, t=None):
    cv.line(x, y, x, y - h, 'F', 0, 1)
    sway = 1 if (t and t.bob) else 0
    cv.poly([(x - 1, y - h), (x - 7, y - h + 1 + sway), (x - 5, y - h + 3), (x - 7, y - h + 5 + sway), (x - 1, y - h + 4)], 'K', 0)
    cv.px(x - 3, y - h + 2, 'B', 0)


# ---------- 0: 人類・連合機甲軍 ----------
def ua_trooper(cv, t, tier=0, weapon='rifle'):
    k = (0, 2, 5)[tier]; h = k // 2
    hy = 31 - h
    top = hy - 11 - h
    leg(cv, (20, hy), (18, hy + 5 + h // 2), (19, G - 2), 3, 'B', 'B', 0)
    with cv.off(-t.rec, t.bob):
        cv.rect(13 - (tier > 0), top + 1, 17, hy - 3, 'F', 0)              # 背嚢
        if tier >= 1:
            cv.rect(11, top + 2, 13, hy - 5, 'M', 0)                        # 精鋭: 推進器
            cv.px(11, hy - 4, 'G', 0)
        if tier == 2:
            banner(cv, 15, top + 1, 9, t)
            antenna(cv, 18, top, 6)
        cv.poly([(17, top), (27 + h, top - 1), (29 + h, top + 5), (26, hy), (18, hy)], 'A', 0, v=True)   # 胸
        cv.rect(23, top + 2, 27 + h, top + 4, 'B', 0)                       # 勢力色の胸板
        cv.px(25, top + 3, 'K', 1)
        cv.rect(19, hy - 1, 25, hy, 'F', 0)
        hx = 21 + h // 2; hty = top - 5 - (tier == 2)
        cv.rect(hx, hty, hx + 5, top - 1, 'A', 0)                           # 頭
        cv.rect(hx + 3, hty + 2, hx + 6, hty + 2, 'G', 1)                   # バイザー
        if tier == 2:
            cv.rect(hx + 1, hty - 2, hx + 2, hty - 1, 'K', 0)               # 指揮官の徽章
        elif tier == 0:
            cv.px(hx, hty - 1, 'F')
    leg(cv, (24, hy), (26, hy + 5 + h // 2), (25, G - 2), 3, 'A', 'A', 0)
    cv.rect(24, hy + 2, 27, hy + 3 + h // 2, 'B', 0)                       # 腿の勢力色
    with cv.off(-2 * t.rec, t.bob):
        gy = top + 6
        if tier: cv.ell(19, top + 2, 4, 3 + (tier == 2), 'B', 0, v=True)     # 肩（精鋭から勢力色の大きな肩）
        else: cv.rect(17, top + 1, 20, top + 3, 'A', -1)
        rank(cv, tier, 17, top + 1)
        cv.line(20, top + 4, 25, gy + 1, 'F', 0, 2)                         # 腕
        if weapon == 'rifle':
            L = 34 + k * 2
            cv.rect(22, gy, L, gy + 1, 'M', 0)
            cv.rect(24, gy + 2, 26, gy + 3, 'M', -1)
            cv.rect(L + 1, gy, L + 3, gy, 'F', 0)
            if tier: cv.rect(28, gy - 1, 31, gy - 1, 'B', 0)
            flash(cv, L + 4, gy, t, tier == 2)


def ua_scout(cv, t):
    leg(cv, (20, 30), (15, 35), (19, G - 2), 2, 'B', 'F', -1, 4)
    with cv.off(-t.rec, t.bob):
        cv.poly([(15, 25), (24, 22), (32, 24), (33, 28), (24, 31), (17, 30)], 'A', 0, v=True)   # 前傾の莢
        cv.rect(28, 25, 31, 27, 'F', 0)
        cv.rect(29, 25, 31, 26, 'G', 1)                                     # 大きな単眼センサー
        cv.rect(18, 26, 22, 27, 'B', 0)
        cv.px(20, 26, 'K', 1)
        antenna(cv, 17, 24, 9, lean=5)
        antenna(cv, 19, 23, 6, lean=3)
        cv.rect(27, 30, 35, 30, 'M', 0)                                     # 顎の機銃
        flash(cv, 36, 30, t)
    leg(cv, (23, 30), (19, 36), (24, G - 2), 2, 'A', 'F', 0, 4)


def ua_tank(cv, t):
    cv.rect(7, 37, 40, G, 'F', 0)                                           # 履帯
    cv.rect(6, 38, 41, G - 1, 'F', 0)
    for x in range(9, 40, 5):
        cv.rect(x, 39, x + 2, 41, 'M', -1)
    cv.rect(6, 37, 41, 37, 'M', 0)
    with cv.off(0, t.bob):
        cv.poly([(6, 36), (9, 30), (36, 30), (43, 36)], 'A', 0, v=True)    # 傾斜した車体
        cv.rect(12, 33, 20, 35, 'B', 0)
        cv.px(15, 34, 'K', 1); cv.px(16, 33, 'K', 1, False); cv.px(17, 34, 'K', 1, False)       # 山形
        with cv.off(-t.rec, 0):
            cv.poly([(14, 30), (16, 21), (28, 21), (33, 26), (33, 30)], 'A', 0, v=True)   # 砲塔
            cv.rect(17, 23, 23, 25, 'B', 0)
            cv.rect(26, 23, 29, 24, 'G', 1)
            cv.rect(19, 18, 24, 20, 'F', 0); cv.rect(25, 19, 28, 19, 'M', 0)   # 車長の機銃
            antenna(cv, 16, 20, 9)
            with cv.off(-2 * t.rec, 0):
                cv.rect(31, 26, 43, 28, 'M', 0)                             # 主砲
                cv.rect(36, 25, 38, 29, 'B', 0)
                cv.rect(43, 25, 45, 29, 'M', 0)
                flash(cv, 46, 27, t, True)


def ua_gunship(cv, t):
    with cv.off(-t.rec, t.bob):
        cv.line(6, 14, 14, 18, 'A', -1, 2)                                  # 尾
        cv.rect(4, 10, 6, 15, 'B', 0)
        cv.poly([(11, 15), (27, 13), (36, 17), (37, 21), (28, 24), (13, 22)], 'A', 0, v=True)
        cv.poly([(29, 15), (35, 17), (36, 20), (30, 19)], 'G', 0)           # 風防
        cv.rect(15, 18, 24, 19, 'B', 0)
        cv.px(19, 18, 'K', 1)
        cv.rect(10, 9, 30, 9, 'F', 0)                                       # 回転翼
        cv.rect(19, 10, 20, 12, 'F', 0)
        if t.bob: cv.rect(6, 9, 34, 9, 'M', 1)
        cv.rect(16, 24, 23, 26, 'F', 0)                                     # ミサイル
        cv.rect(24, 25, 25, 25, 'K', 0)
        cv.rect(30, 24, 38, 24, 'M', 0)                                     # 機首の機銃
        flash(cv, 39, 24, t)
    cv.glowfx(18, 28 + t.bob, 'G', 0); cv.glowfx(21, 29 + t.bob, 'G', -1)


def ua_siege(cv, t):
    """重攻城機（ボス級）: 枠いっぱいの箱型。"""
    leg(cv, (17, 28), (13, 35), (14, G - 2), 5, 'B', 'B', -1, 8)
    with cv.off(-t.rec, t.bob):
        cv.rect(6, 12, 13, 26, 'F', 0)                                      # 背の弾倉
        cv.rect(4, 14, 6, 22, 'M', 0)
        cv.poly([(11, 10), (31, 8), (36, 14), (36, 24), (30, 29), (13, 29)], 'A', 0, v=True)
        cv.rect(26, 12, 34, 16, 'B', 0)
        cv.rect(29, 13, 34, 14, 'G', 1)                                     # 操縦席
        cv.rect(14, 20, 24, 26, 'B', 0)
        for i in range(3): cv.px(16 + i * 3, 23 - (i == 1), 'K', 1)
        cv.rect(14, 3, 25, 9, 'F', 0)                                       # ミサイル架
        for i in range(3):
            cv.rect(15 + i * 4, 4, 16 + i * 4, 5, 'K', 0)
        antenna(cv, 11, 9, 8)
        banner(cv, 9, 11, 9, t)
    leg(cv, (27, 29), (31, 35), (28, G - 2), 5, 'A', 'A', 0, 9)
    cv.rect(26, 31, 32, 35, 'B', 0)
    cv.px(29, 33, 'K', 1)
    with cv.off(-2 * t.rec, t.bob):
        cv.rect(22, 17, 30, 23, 'F', 0)
        cv.rect(26, 18, 44, 21, 'M', 0)                                     # 攻城砲
        cv.rect(33, 17, 36, 22, 'B', 0)
        cv.rect(44, 17, 46, 22, 'M', 0)
        flash(cv, 45, 19, t, True)


# ---------- 1: 人類・赤黒の叛軍 ----------
def ue_raider(cv, t, tier=0):
    k = (0, 2, 5)[tier]; h = k // 2
    hy = 32 - h; top = hy - 9 - h
    # 逆関節の脚
    cv.line(19, hy, 15, hy + 4, 'F', -1, 3); cv.line(15, hy + 4, 18, G - 2, 'A', -1, 2); foot(cv, 17, -1, 5)
    with cv.off(-t.rec, t.bob):
        if tier == 2:
            cv.poly([(14, top + 2), (8, hy + 6 + t.bob), (11, hy + 8), (13, hy + 5), (15, hy + 8), (18, hy)], 'B', -1)   # 破れた外套
        cv.line(13, top + 1, 11, top - 4 - h, 'F', 0, 2)                    # 排気管
        cv.line(16, top, 15, top - 5 - h, 'F', 0, 2)
        cv.px(11, top - 5 - h, 'G', 0); cv.px(15, top - 6 - h, 'G', 0)
        cv.poly([(13, top + 1), (22, top - 2), (31 + h, top + 2), (30 + h, top + 7), (25, hy), (17, hy)], 'A', 0, v=True)   # 前傾の胴
        cv.rect(19, hy - 2, 24, hy, 'F', 0)
        cv.poly([(27, top + 2), (33 + h, top + 3), (33 + h, top + 7), (28, top + 7)], 'F', 0)   # 低い頭
        cv.rect(30 + h, top + 4, 31 + h, top + 5, 'G', 1)                   # 単眼
        if tier == 2:
            cv.line(29, top + 2, 26, top - 6, 'K', 0, 2)                    # 指揮官の角
            cv.line(32, top + 2, 33, top - 3, 'K', 0, 1)
        # 片肩だけ大きい装甲と棘
        cv.ell(20, top + 1, 5 + (tier > 0), 4, 'B', 0, v=True)
        cv.poly([(17, top - 2), (16, top - 8 - k), (21, top - 3)], 'B', 1)
        if tier >= 1:
            cv.poly([(21, top - 3), (23, top - 8 - h), (25, top - 2)], 'B', 1)
        for i in range(tier):
            cv.line(17 + i * 3, top + 3, 19 + i * 3, top + 1, 'K', 1, 1)   # 斜線の階級章
    cv.line(24, hy, 21, hy + 5, 'A', 0, 3); cv.line(21, hy + 5, 25, G - 2, 'A', 0, 2); cv.px(21, hy + 5, 'F'); foot(cv, 24, 0, 5)
    with cv.off(-2 * t.rec, t.bob):
        gy = top + 9
        cv.line(22, top + 5, 26, gy, 'F', 0, 2)
        L = 38 + h
        cv.rect(23, gy, 32, gy + 2, 'M', 0)                                 # 太い機関砲を腰だめ
        cv.rect(33, gy, L, gy + 1, 'M', -1)
        cv.rect(26, gy + 3, 28, gy + 5, 'B', 0)
        cv.px(L + 1, gy, 'F'); cv.px(L + 1, gy + 1, 'F', 0, False)
        flash(cv, L + 2, gy, t, tier == 2)


def ue_spider(cv, t):
    """多脚戦車: 低い胴と大きく開いた 4 脚。"""
    for hx, kx, fx, s in ((17, 8, 4, -1), (29, 38, 42, -1)):
        cv.line(hx, 30, kx, 25, 'F', s, 2); cv.line(kx, 25, fx, G, 'A', s, 2)
    with cv.off(-t.rec, t.bob):
        cv.poly([(13, 31), (17, 25), (30, 25), (35, 31), (30, 35), (17, 35)], 'A', 0, v=True)
        cv.ell(23, 26, 6, 4, 'B', 0, v=True)
        cv.rect(27, 26, 29, 27, 'G', 1)
        cv.poly([(16, 24), (14, 17), (20, 23)], 'B', 1)
        cv.line(20, 22, 19, 17, 'F', 0, 2); cv.px(19, 16, 'G')
        cv.line(18, 33, 21, 31, 'K', 1); cv.line(21, 33, 24, 31, 'K', 1)
        with cv.off(-2 * t.rec, 0):
            cv.rect(29, 29, 42, 30, 'M', 0)
            cv.rect(42, 28, 43, 31, 'F', 0)
            flash(cv, 44, 29, t, True)
    for hx, kx, fx in ((19, 12, 9), (27, 34, 37)):
        cv.line(hx, 32, kx, 28, 'F', 0, 3); cv.line(kx, 28, fx, G, 'A', 0, 3); cv.px(kx, 28, 'B')


def ue_brute(cv, t):
    """重装機（ボス級）: 猫背の塊。二連ガトリングと煙突。"""
    cv.line(17, 30, 12, 36, 'F', -1, 5); cv.line(12, 36, 15, G - 2, 'A', -1, 4); foot(cv, 12, -1, 8)
    with cv.off(-t.rec, t.bob):
        cv.poly([(10, 14), (4, 34 + t.bob), (8, 37), (11, 33), (13, 37), (17, 28)], 'B', -1)
        for x, hh in ((10, 12), (14, 15), (18, 11)):
            cv.line(x, 12, x - 1, 12 - hh + 4, 'F', 0, 3)
            cv.px(x - 1, 12 - hh + 3, 'G', 1)
        cv.poly([(8, 13), (22, 7), (37, 13), (38, 22), (30, 30), (13, 30)], 'A', 0, v=True)
        cv.poly([(31, 13), (40, 15), (40, 21), (32, 21)], 'F', 0)
        cv.rect(36, 16, 38, 18, 'G', 1)
        cv.line(33, 13, 30, 3, 'K', 0, 2); cv.line(37, 14, 39, 7, 'K', 0, 2)
        cv.ell(18, 12, 9, 6, 'B', 0, v=True)
        cv.poly([(11, 8), (9, -1), (16, 6)], 'B', 1); cv.poly([(17, 6), (19, -2), (23, 6)], 'B', 1)
        for i in range(2): cv.line(13 + i * 4, 15, 16 + i * 4, 12, 'K', 1, 1)
        cv.rect(16, 27, 28, 30, 'F', 0)
    cv.line(26, 30, 22, 36, 'A', 0, 5); cv.line(22, 36, 27, G - 2, 'A', 0, 4); cv.px(22, 36, 'F'); foot(cv, 25, 0, 9)
    cv.rect(23, 31, 27, 33, 'B', 0)
    with cv.off(-2 * t.rec, t.bob):
        cv.line(22, 18, 27, 25, 'F', 0, 4)
        for gy in (22, 27):
            cv.rect(24, gy, 34, gy + 3, 'M', 0)
            cv.rect(35, gy, 44, gy + 2, 'M', -1)
            cv.rect(38, gy, 39, gy + 2, 'F', 0); cv.rect(44, gy - 1, 45, gy + 3, 'F', 0)
            flash(cv, 46, gy + 1, t, True)
        cv.rect(27, 24, 30, 28, 'B', 0)


# ---------- 2: 原生生物 ----------
def wl_raptor(cv, t):
    b = t.bob
    cv.line(4, 24 - b, 14, 29, 'A', -1, 2); cv.line(2, 22 - 2 * b, 5, 24 - b, 'A', -1, 1)     # 尾
    cv.line(19, 31, 15, 36, 'A', -1, 3); cv.line(15, 36, 19, G - 1, 'A', -1, 2); cv.rect(18, G, 22, G, 'B', -1)
    with cv.off(t.rec * 2, b):
        cv.ell(20, 28, 8, 5, 'A', 0, ball=True)
        cv.ell(21, 31, 6, 2, 'B', -1)
        for i, x in enumerate((13, 16, 19, 22, 25)):
            cv.line(x, 24, x - 2, 20 - (i % 2) * 2, 'K', 0, 1)              # 背の棘
        cv.line(26, 26, 32, 20, 'A', 0, 3)                                  # 首
        cv.poly([(30, 16), (38, 17), (41, 20), (33, 22), (30, 20)], 'A', 0)
        jaw = 2 if (t.wind or t.flash) else 0
        cv.poly([(32, 22), (40, 22 + jaw), (33, 24 + jaw)], 'B', 0)
        cv.px(35, 18, 'G', 1)
        cv.line(29, 16, 25, 13, 'B', 0, 1)
        cv.line(26, 30, 30, 33, 'A', 0, 1); cv.px(31, 34, 'B')
        cv.px(17, 29, 'G', 0); cv.px(20, 30, 'G', 0, False)
        if t.flash:
            for i in range(3): cv.glowfx(42 + i, 22 + i, 'G', 1)
    cv.line(23, 31, 27, 36, 'A', 0, 3); cv.line(27, 36, 24, G - 1, 'A', 0, 2); cv.rect(23, G, 28, G, 'B', 0)


# ---------- 3: 友好文明・光晶 ----------
def pr_lancer(cv, t):
    b = t.bob
    cv.poly([(19, 32), (22, 32), (20, G)], 'A', -1)                         # 針の脚
    cv.poly([(25, 32), (28, 32), (27, G)], 'A', 0)
    with cv.off(-t.rec, b):
        cv.poly([(14, 18), (32, 21), (23, 36)], 'B', 0, v=True)             # 逆三角の胴
        cv.poly([(18, 20), (28, 22), (23, 31)], 'A', 0)
        cv.rect(22, 23, 24, 25, 'G', 1)
        cv.poly([(20, 9), (29, 16), (21, 18)], 'A', 0)                      # 頭も三角
        cv.rect(24, 15, 26, 15, 'G', 1)
    with cv.off(0, -b):
        cv.poly([(6, 13), (13, 19), (7, 26)], 'B', 0)                      # 浮いた欠片
        cv.px(9, 19, 'X', 0); cv.px(8, 20, 'X', 0, False)
        cv.poly([(13, 8), (17, 12), (13, 15)], 'B', 1)
        cv.poly([(8, 29), (12, 31), (9, 35)], 'B', -1)
    with cv.off(-2 * t.rec, b):
        cv.poly([(27, 23), (44, 25), (27, 28)], 'A', 0)                     # 光の槍
        cv.rect(30, 25, 40, 25, 'G', 1)
        cv.px(28, 24, 'X', 0)
        flash(cv, 44, 25, t, True)


# ---------- 4: 友好文明・環星 ----------
def or_gunner(cv, t):
    b = t.bob
    with cv.off(-t.rec, b):
        cv.ring(22, 23, 15, 5, 'B', -1, 1.6)                                # 環の奥側
        cv.ell(22, 23, 9, 9, 'A', 0, ball=True)                             # 黒い球
        cv.ell(26, 22, 3, 3, 'F', 0)
        cv.ell(26, 22, 1.5, 1.5, 'G', 1)                                    # 琥珀の核
        for x in range(8, 37):                                              # 環の手前側
            dy = 5 * (1 - ((x - 22) / 15.5) ** 2) ** 0.5
            cv.px(x, int(round(23 + dy)), 'B', 1 if 14 < x < 30 else 0)
            cv.px(x, int(round(23 + dy)) + 1, 'B', -1, False)
        cv.px(22, 29, 'K', 1)
        with cv.off(-t.rec, 0):
            cv.rect(31, 21, 41, 22, 'M', 0)
            cv.rect(41, 20, 42, 23, 'B', 0)
            flash(cv, 43, 21, t)
    for i, x in enumerate((17, 22, 27)):
        cv.glowfx(x, 38 + (i % 2) + b, 'G', -1 + (i == 1))
    cv.rect(18, 41 - b, 26, 41 - b, 'B', -1)                                # 反重力の輪
    cv.rect(20, G, 24, G, 'B', -1)


# ---------- 5: 友好文明・翠脈 ----------
def vd_walker(cv, t):
    b = t.bob
    for hx, fx in ((15, 11), (27, 31)):
        cv.line(hx, 33, fx, 37, 'B', -1, 2); cv.line(fx, 37, fx + 1, G, 'B', -1, 2)
    with cv.off(-t.rec, b):
        for i, (x, y) in enumerate(((12, 20), (15, 16), (19, 14))):           # 銅の葉の放熱板
            cv.poly([(x + 2, y + 8), (x - 5 + i, y - 2 - i), (x + 4, y + 3)], 'M', 0)
        cv.ell(23, 28, 12, 7, 'A', 0, v=True)                               # 象牙の殻
        for x in (15, 19, 23, 27, 31):
            cv.line(x, 23, x - 1, 32, 'A', -1, 1)                           # 畝
        cv.rect(13, 31, 33, 32, 'B', 0)
        cv.rect(14, 32, 32, 32, 'G', 0)                                     # 翡翠の導管
        cv.ell(32, 26, 3, 3, 'B', 0); cv.px(33, 26, 'G', 1); cv.px(32, 26, 'G', 1, False)
        with cv.off(-t.rec, 0):
            cv.rect(34, 29, 43, 30, 'B', 0)
            cv.rect(43, 28, 44, 31, 'M', 0)
            flash(cv, 45, 29, t)
    for hx, fx in ((18, 15), (30, 35)):
        cv.line(hx, 34, fx, 38, 'B', 0, 3); cv.line(fx, 38, fx + 1, G, 'B', 0, 2); cv.px(fx, 38, 'M')
        cv.rect(fx, G, fx + 3, G, 'A', 0)


# ---------- 6: 交流技術融合機 ----------
def hy_trooper(cv, t):
    ua_trooper(cv, t, 1, weapon=None)
    with cv.off(-2 * t.rec, t.bob):
        cv.rect(15, 14, 22, 18, 'B', 0)                                     # 紫の台座
        cv.poly([(19, 12), (40, 13), (44, 16), (40, 19), (19, 18)], 'X', -1)   # 光晶の肩砲
        cv.rect(22, 15, 41, 15, 'X', 1)
        cv.poly([(24, 12), (28, 9), (30, 12)], 'X', 0)
        cv.rect(22, 25, 30, 26, 'M', 0)
        flash(cv, 45, 15, t, True)


# ---------- 7: 敵対文明・鉄骸 ----------
def ir_driller(cv, t):
    cv.rect(8, 36, 37, G, 'F', 0); cv.rect(7, 37, 38, G - 1, 'F', 0)
    for x in range(10, 36, 4): cv.rect(x, 38, x + 1, 41, 'B', 0)
    with cv.off(0, t.bob):
        cv.rect(8, 24, 31, 35, 'A', 0, v=True)                              # 鋲打ちの箱
        for x in (10, 16, 22, 28):
            cv.px(x, 26, 'K', -1); cv.px(x, 33, 'F')
        cv.rect(13, 28, 21, 31, 'F', 0)
        for x in (14, 16, 18, 20): cv.rect(x, 28, x, 31, 'G', 0 + (t.flash or t.wind))   # 炉の格子
        cv.rect(11, 13, 14, 23, 'B', 0); cv.rect(10, 12, 15, 13, 'B', 1)    # 煙突
        cv.rect(18, 17, 20, 23, 'B', 0)
        if t.bob: cv.glowfx(12, 10, 'G', -1); cv.glowfx(13, 8, 'G', -2)
        else: cv.glowfx(13, 10, 'G', -1)
        cv.rect(24, 20, 30, 23, 'B', 0); cv.rect(27, 21, 29, 22, 'G', 1)
        with cv.off(t.flash * 2 - t.wind, 0):
            cv.poly([(31, 22), (45, 30), (31, 37)], 'M', 0, v=True)         # ドリル
            sp = 1 if (t.bob or t.flash) else 0
            for i in range(4):
                x = 33 + i * 3 + sp
                cv.line(x, 24 + i * 2, x - 1, 35 - i * 2, 'F', 0, 1)
            if t.flash:
                cv.glowfx(46, 29, 'G', 2); cv.glowfx(46, 31, 'G', 1); cv.glowfx(45, 27, 'G', 0)


# ---------- 8: 敵対文明・紫晶 ----------
def cr_spiker(cv, t):
    b = t.bob
    for hx, fx in ((16, 9), (28, 36)):
        cv.line(hx, 32, fx, 34, 'B', -1, 1); cv.line(fx, 34, fx, G, 'B', -1, 1)
    with cv.off(-t.rec, b):
        for (x, w, hh, s) in ((12, 5, 12, -1), (17, 6, 20, 0), (23, 7, 27, 0), (30, 5, 15, -1)):
            cv.poly([(x, 33), (x + w // 2 + 1, 33 - hh), (x + w, 33)], 'A', s, v=True)
            cv.line(x + w // 2 + 1, 33 - hh + 2, x + 1, 32, 'A', s + 1, 1)   # 結晶の稜線
        cv.poly([(13, 31), (34, 31), (30, 36), (17, 36)], 'F', 0)
        cv.poly([(22, 31), (24, 29), (26, 31), (24, 34)], 'G', 0)           # 菱形の核
        cv.poly([(31, 27), (44, 31), (31, 33)], 'A', 1)                     # 前へ突く結晶
        if t.flash:
            for i in range(4): cv.glowfx(44 + i % 2, 29 + i, 'G', 1)
    for hx, fx in ((19, 14), (30, 39)):
        cv.line(hx, 34, fx, 36, 'B', 0, 2); cv.line(fx, 36, fx, G, 'B', 0, 1); cv.px(fx, 36, 'K')


# ---------- 9: 敵対文明・深淵 ----------
def ab_drifter(cv, t):
    b = t.bob
    for i, x in enumerate((13, 17, 21, 25, 29)):                            # 垂れる触手
        sw = (1 if (i + b) % 2 else -1)
        L = (12, 16, 13, 17, 11)[i]
        cv.line(x, 26, x + sw, 26 + L // 2, 'B', -1 if i % 2 else 0, 1 + (i % 2 == 0))
        cv.line(x + sw, 26 + L // 2, x - sw + (2 if t.flash else 0), 26 + L, 'B', -1, 1)
        if i % 2 == 0: cv.px(x - sw + (2 if t.flash else 0), 26 + L, 'G', 0)
    with cv.off(-t.rec, b):
        cv.ell(21, 18, 12, 9, 'A', 0, ball=True)                            # 丸い頭
        for x in (12, 16, 20, 24):
            cv.line(x, 12 + abs(x - 19) // 3, x - 2, 25, 'B', 0, 1)         # 畝
        cv.rect(11, 25, 31, 27, 'B', 0)
        for x in (26, 29): cv.rect(x, 18, x + 1, 19, 'G', 1)                # 舷窓
        cv.px(23, 20, 'G', 0)
        cv.rect(30, 22, 40, 23, 'M', 0); cv.rect(40, 21, 41, 24, 'B', 0)
        flash(cv, 42, 22, t)


# ---------- 10: 敵対文明・群針 ----------
def sw_wasp(cv, t):
    b = t.bob
    with cv.off(0, b):
        up = 3 if b else 0
        cv.poly([(20, 16), (10 + up, 3 + up * 2), (16, 4 + up), (24, 15)], 'X', 0)        # 翅
        cv.poly([(22, 16), (20 + up, 2 + up), (26, 5 + up), (26, 15)], 'X', 1)
        with cv.off(-t.rec, 0):
            cv.poly([(4, 26), (16, 18), (19, 24), (14, 28)], 'A', 0, v=True)              # 縞の腹
            for x in (9, 13): cv.line(x, 22 + (13 - x) // 4, x + 2, 27 - (x - 9) // 2, 'B', 0, 2)
            cv.line(1, 28, 5, 26, 'M', 0, 1)                                              # 尻の針
            cv.ell(22, 20, 5, 4, 'B', 0, v=True)                                          # 胸
            cv.ell(30, 20, 4, 4, 'A', 0, v=True)                                          # 頭
            cv.rect(31, 19, 33, 20, 'G', 1)
            cv.line(32, 16, 36, 12, 'F', 0, 1)
            for x in (20, 23, 26):
                cv.line(x, 23, x - 2, 29, 'F', 0, 1); cv.line(x - 2, 29, x, 32, 'A', 0, 1)
            cv.rect(28, 24, 40, 25, 'M', 0); cv.px(41, 24, 'G'); cv.rect(30, 26, 32, 27, 'B', 0)
            flash(cv, 42, 24, t)


# ---------- 11: 敵対文明・虚環 ----------
def nu_wraith(cv, t):
    b = t.bob
    with cv.off(-t.rec, b):
        cv.ell(23, 22, 6, 6, 'B', 0, ball=True)                             # 虚ろな核
        cv.ring(23, 22, 4, 4, 'G', 0, 1.2)
        cv.px(23, 22, 'F')
    with cv.off(0, -b):
        cv.poly([(22, 5), (31, 8), (36, 16), (33, 13), (27, 10), (20, 10)], 'A', 0)      # 上の三日月
        cv.poly([(9, 14), (13, 9), (12, 20), (15, 30), (11, 27), (8, 20)], 'A', -1)      # 背の三日月
        cv.poly([(15, 34), (22, 38), (30, 36), (34, 31), (28, 40), (19, 42), (14, 38)], 'A', 0)   # 下の三日月
        cv.px(10, 33, 'A', 0); cv.px(8, 36, 'A', -1); cv.px(12, 40, 'A', -1)             # 欠片
    with cv.off(-2 * t.rec + t.wind, b):
        cv.poly([(31, 19), (44, 23), (31, 26), (34, 23)], 'A', 0)           # 鎌の刃
        cv.rect(35, 23, 42, 23, 'G', 0)
        flash(cv, 45, 23, t, True)


# 見本の一覧: (id, 勢力, 兵種, 段階, 名前, 描く関数, 引数)
UNITS = [
    ('c-ua-scout', 'human-ally', '偵察（二足）', '量産', '偵察機', ua_scout, {}),
    ('c-ua-t0', 'human-ally', '射撃（二足）', '量産', '射撃機', ua_trooper, dict(tier=0)),
    ('c-ua-t1', 'human-ally', '射撃（二足）', '精鋭', '射撃機・精鋭', ua_trooper, dict(tier=1)),
    ('c-ua-t2', 'human-ally', '射撃（二足）', '指揮官', '射撃機・指揮官', ua_trooper, dict(tier=2)),
    ('c-ua-tank', 'human-ally', '戦車', '量産', '主力戦車', ua_tank, {}),
    ('c-ua-air', 'human-ally', '飛行', '量産', '攻撃ヘリ', ua_gunship, {}),
    ('c-ua-siege', 'human-ally', 'ボス級', '指揮官', '重攻城機', ua_siege, {}),
    ('c-ue-t0', 'human-enemy', '射撃（二足）', '量産', '襲撃機', ue_raider, dict(tier=0)),
    ('c-ue-t1', 'human-enemy', '射撃（二足）', '精鋭', '襲撃機・精鋭', ue_raider, dict(tier=1)),
    ('c-ue-t2', 'human-enemy', '射撃（二足）', '指揮官', '襲撃機・指揮官', ue_raider, dict(tier=2)),
    ('c-ue-spider', 'human-enemy', '多脚', '量産', '多脚戦車', ue_spider, {}),
    ('c-ue-brute', 'human-enemy', 'ボス級', '指揮官', '重装機', ue_brute, {}),
    ('c-wl', 'wildlife', '生物', '量産', '走竜', wl_raptor, {}),
    ('c-pr', 'ally-prism', '二足（浮遊）', '量産', '光槍兵', pr_lancer, {}),
    ('c-or', 'ally-orbit', '浮遊', '量産', '環砲', or_gunner, {}),
    ('c-vd', 'ally-verdant', '四足', '量産', '殻歩行機', vd_walker, {}),
    ('c-hy', 'hybrid', '射撃（二足）', '精鋭', '光晶砲搭載機', hy_trooper, {}),
    ('c-ir', 'enemy-iron', '戦車', '量産', '掘削戦車', ir_driller, {}),
    ('c-cr', 'enemy-crystal', '四足', '量産', '晶棘', cr_spiker, {}),
    ('c-ab', 'enemy-abyss', '浮遊', '量産', '漂う者', ab_drifter, {}),
    ('c-sw', 'enemy-swarm', '飛行', '量産', '針蜂', sw_wasp, {}),
    ('c-nu', 'enemy-null', '浮遊', '量産', '虚の鎌', nu_wraith, {}),
]


def draw(unit, frame):
    from px import FRAMES
    cv = Cv()
    unit[5](cv, frame if isinstance(frame, T) else FRAMES[frame], **unit[6])
    return cv
