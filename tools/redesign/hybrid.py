"""6: 交流技術融合機（味方 40 体）。連合の機体に異星の部品を載せる。

5 体ずつ 8 行: 0〜9 光晶（結晶の肩部と浮く欠片）、10〜19 環星（青銅の環の背負いと浮く球）、
20〜29 翠脈（銅の葉の放熱翼と翡翠の導管）、30〜34 三技術の重歩行機、35〜39 指揮戦車（履帯）。
行の中は左から右へ体格が上がる（量産 2・精鋭 2・指揮官 1）。
"""
from .px import GROUND
from .parts import antenna, banner, rank
from . import union

G = GROUND


def prism(cv, i, n, big=0):
    """結晶の肩部と、浮いている欠片。"""
    n = min(n, 3)
    x, top = i['x0'] + 3, i['top']
    cv.rect(x - 1, top - 1, x + 5, top + 1, 'B', 0)
    cv.poly([(x, top - 1), (x + 1 + big, top - 8 - n - big), (x + 5 + big, top - 4 - n), (x + 6, top - 1)], 'X', -1)
    cv.line(x + 2 + big, top - 7 - n - big, x + 3, top - 2, 'X', 1, 1)
    if n >= 2: cv.poly([(x + 5, top - 1), (x + 8, top - 6 - n // 2), (x + 9, top - 1)], 'X', 0)
    with cv.part('float0', 'float', (i['x0'] - 5, top + 2), None, 0, False):
        cv.poly([(i['x0'] - 7, top + 2), (i['x0'] - 4, top - 3 - n // 2), (i['x0'] - 2, top + 3), (i['x0'] - 5, top + 6)], 'X', 0)
        cv.px(i['x0'] - 5, top + 1, 'X', 1)


def orbit(cv, i, n, big=0):
    """青銅の環を背負い、琥珀色の球が浮く。"""
    x, y = i['x0'] - 1, i['top'] + 5
    r = 5 + n // 2 + big
    cv.ring(x, y, r, r, 'O', 0, 1.6); cv.ell(x, y, 2, 2, 'F', 0); cv.px(x, y, 'K', 1)
    if n >= 2: cv.ring(x, y, r - 2, r + 1, 'O', -1, 1.0)
    with cv.part('float0', 'float', (i['x1'] - 2, i['top'] - 8), None, 0, False):
        cv.ell(i['x1'] - 2, i['top'] - 8 - n // 2, 2 + (n >= 3), 2 + (n >= 3), 'F', 0, ball=True); cv.px(i['x1'] - 2, i['top'] - 8 - n // 2, 'K', 1)
        cv.rect(i['x1'] - 6 - (n >= 3), i['top'] - 8 - n // 2, i['x1'] + 2 + (n >= 3), i['top'] - 8 - n // 2, 'O', 0)


def verdant(cv, i, n, big=0):
    """銅の葉の放熱翼と、翡翠の導管。"""
    x, top = i['x0'], i['top']
    with cv.part('wing', 'fin', (x + 1, top + 4), None, 0, True):
        for j in range(2 + (n >= 2) + big):
            cv.poly([(x + 1, top + 3 + j * 3), (x - 6 - n // 2 - j, top - 4 + j * 4 - n // 2), (x - 3, top + j * 4), (x + 1, top + 6 + j * 3)], 'C', -1 if j % 2 else 0)
            cv.line(x, top + 4 + j * 3, x - 4 - n // 2, top - 1 + j * 4 - n // 2, 'V', 0, 1)


def conduit(cv, i):
    cv.line(i['x0'] + 2, i['top'] + 3, i['x1'] - 2, i['top'] + i['TH'] - 3, 'V', 0, 1)


def walker(cv, uid):
    r, n = uid // 5, uid % 5; t = (0, 0, 1, 1, 2)[n]; tech = (prism, prism, orbit, orbit, verdant, verdant)[r] if r < 6 else None
    second = r % 2 if r < 6 else 0

    def ex(cv, i):
        if r == 6:
            orbit(cv, i, min(n, 2), 0); verdant(cv, i, min(n, 2))
        elif tech is not prism:
            tech(cv, i, n + second)
        if t == 2: antenna(cv, i['x0'] + 3, i['top'], 7)
    if r == 6:      # 三技術の重歩行機
        i = union.biped(cv, (3, 3, 4, 4, 4)[n], (2, 3, 3, 4, 4)[n], heads=(6, 0, 3, 6, 5)[n], backs=0, sh=(2, 3, 2, 3, 3)[n], tier=t, chest=(1, 2, 0, 2, 2)[n], extra=ex)
        prism(cv, i, min(n, 2), 0); conduit(cv, i)
    else:
        i = union.biped(cv, n + second, second * 2, heads=((0, 1, 2, 3, 5), (3, 7, 0, 4, 5))[second][n], backs=0, sh=(0, 1, 1, 2, 3)[n], tier=t,
                        chest=(0, 1, 2, 0, 2)[n], arm=('fwd', 'up')[second and tech is orbit], extra=ex)
        if tech is prism: prism(cv, i, n + second)
        if tech is verdant: conduit(cv, i)


def tank(cv, uid):
    n = uid % 5
    union.tank(cv, (1, 3, 5, 7, 9)[n])
    # 砲塔の後ろに結晶、車体に環、後部に葉
    cv.poly([(13, 21 - n // 2), (15, 13 - n), (19, 21 - n // 2)], 'X', -1); cv.line(15, 14 - n, 16, 20 - n // 2, 'X', 1, 1)
    cv.ring(9, 31, 4 + n // 3, 4 + n // 3, 'O', 0, 1.4); cv.px(9, 31, 'K', 1)
    for j in range(1 + n // 2):
        cv.poly([(6, 30 + j * 2), (1 - j, 24 + j * 3), (4, 28 + j * 3)], 'C', 0); cv.px(3 - j, 26 + j * 3, 'V', 0)


def draw(cv, uid):
    (tank if uid >= 35 else walker)(cv, uid)
