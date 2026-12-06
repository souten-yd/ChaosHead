"""勢力をまたいで使う小部品と、関節の部品として描く脚・腕の決まり。全機 右向きで描く。"""
from .px import GROUND

G = GROUND


def foot(cv, x, s=0, n=5, m='F'):
    cv.rect(x, G - 1, x + n - 1, G, m, s)


def leg(cv, i, phase, under, hip, knee, ank, w=3, mt='A', ms='A', s=0, toe=5, w2=None, heel=1, plate=None):
    """関節 2 つの脚。上は腰で、下は膝で回る。足は下の部品に含める。plate=腿に貼る勢力色の板の材質。"""
    with cv.part(f'leg{i}_upper', 'leg_upper', hip, None, phase, under):
        cv.line(hip[0], hip[1], knee[0], knee[1], mt, s, w)
        if plate:
            cv.rect(hip[0] - w // 2, hip[1] + 2, hip[0] + w // 2 + 1, knee[1] - 2, plate, s)
    with cv.part(f'leg{i}_lower', 'leg_lower', knee, f'leg{i}_upper', phase, under):
        cv.line(knee[0], knee[1], ank[0], ank[1], ms, s, w2 or w)
        cv.px(knee[0], knee[1], 'F', s)
        foot(cv, ank[0] - heel, s, toe)


def leg1(cv, i, phase, under, hip, knee, tip, w=2, m='A', s=0, mk='F'):
    """多脚・四足の脚（腰で回る 1 部品＋膝から先）。"""
    with cv.part(f'leg{i}_upper', 'leg_upper', hip, None, phase, under):
        cv.line(hip[0], hip[1], knee[0], knee[1], mk, s, w)
    with cv.part(f'leg{i}_lower', 'leg_lower', knee, f'leg{i}_upper', phase, under):
        cv.line(knee[0], knee[1], tip[0], G, m, s, w)
        cv.px(knee[0], knee[1], 'B', s)
        cv.rect(tip[0] - 1, G, tip[0] + w, G, 'F', s)


def antenna(cv, x, y, h, tip='G', lean=0):
    cv.line(x, y, x - lean, y - h, 'F', 0, 1)
    cv.px(x - lean, y - h, tip, 1)


def rank(cv, tier, x, y, w=4):
    """階級: 精鋭=帯 1 本、指揮官=帯 2 本。色は勢力の章の色 K。"""
    for i in range(tier):
        cv.rect(x, y + i * 2, x + w - 1, y + i * 2, 'K', 1)


def banner(cv, x, y, h=9, shape=0, name='banner'):
    """旗。竿の根元で揺れる部品にする。"""
    with cv.part(name, 'fin', (x, y), None, 1, True):
        cv.line(x, y, x, y - h, 'F', 0, 1)
        if shape == 0:      # 燕尾
            cv.poly([(x - 1, y - h), (x - 7, y - h + 1), (x - 5, y - h + 3), (x - 7, y - h + 5), (x - 1, y - h + 4)], 'K', 0)
            cv.px(x - 3, y - h + 2, 'B', 0)
        elif shape == 1:    # 長方形の軍旗
            cv.rect(x - 7, y - h, x - 1, y - h + 4, 'K', 0); cv.rect(x - 5, y - h + 1, x - 3, y - h + 3, 'B', 0)
        elif shape == 2:    # 三角の小旗
            cv.poly([(x - 1, y - h), (x - 8, y - h + 2), (x - 1, y - h + 4)], 'K', 0)
        else:               # 縦長の幟
            cv.rect(x - 4, y - h, x - 1, y - h + 7, 'K', 0); cv.rect(x - 3, y - h + 2, x - 2, y - h + 4, 'B', 0)
            cv.px(x - 4, y - h + 8, 'K', 0); cv.px(x - 1, y - h + 8, 'K', 0, False)
