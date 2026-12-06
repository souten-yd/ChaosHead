"""ChaosHead 機体の描き直し（本制作）: 48x48 ドット絵の小さな描画エンジン。

design/redesign/tools/px.py（提案時の見本用・凍結）から分けた本制作用。こちらは関節の部品
（どの画素がどの部品か・軸・親子）と武器の取り付け位置も一緒に書き出す。

材質（装甲・骨格・発光など）と明暗の段だけを置き、色・縁取り・面取りは最後にまとめて決める。
同じ部品を勢力の配色表に通すだけで別の勢力の機体になる。外部の素材・画像生成は使わない。
"""
import colorsys
from contextlib import contextmanager
from PIL import Image

W = H = 48
GROUND = 43  # 足の裏の行（縁取りは 44）


def _hex(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _toward(h, target, amount):
    d = ((target - h + 0.5) % 1.0) - 0.5
    return (h + max(-amount, min(amount, d))) % 1.0


def ramp(base):
    """基準色から 5 段（影2・影1・基準・光1・光2）。影は青へ、光は黄へ色相を寄せる。"""
    r, g, b = [v / 255 for v in _hex(base)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    out = []
    for dv, ds, tgt, amt in ((0.40, 1.20, 0.68, 0.06), (0.66, 1.10, 0.68, 0.03), (1, 1, 0, 0),
                             (1.22, 0.80, 0.14, 0.02), (1.48, 0.50, 0.14, 0.03)):
        hh = _toward(h, tgt, amt) if s > 0.05 else h
        vv = min(1.0, v * dv + (0.06 if dv > 1 else 0))
        ss = min(1.0, s * ds)
        out.append(tuple(round(c * 255) for c in colorsys.hsv_to_rgb(hh, ss, vv)))
    return out


def q565(c):
    """RGB565 に丸めた色（実機で出る色）。透過色 0xf81f と重ならないようにする。"""
    r, g, b = c[0] >> 3, c[1] >> 2, c[2] >> 3
    if (r, g, b) == (31, 0, 31):
        g = 1
    return (r * 255 // 31, g * 255 // 63, b * 255 // 31)


class Pal:
    def __init__(self, line, glow=('G',), **mats):
        self.line = _hex(line)
        self.ramps = {k: ramp(v) for k, v in mats.items()}
        self.base = dict(mats)
        self.glow = set(glow)

    def color(self, m, s):
        return self.ramps[m][max(0, min(4, s + 2))]


class Cv:
    def __init__(self):
        self.m = [[None] * W for _ in range(H)]
        self.s = [[0] * W for _ in range(H)]
        self.p = [[0] * W for _ in range(H)]
        self.pid = 0
        self.ox = self.oy = 0
        self.fx = []  # 縁取りを付けない発光（マズルフラッシュなど）: (x,y,mat,shade)
        self.g = [[0] * W for _ in range(H)]   # 画素ごとの関節部品の番号（0 = 胴体）
        self.parts = []                        # 関節部品: name, role, pivot, parent(名前), phase, under
        self.cur = 0
        self.sockets = {}

    @contextmanager
    def part(self, name, role, pivot, parent=None, phase=0, under=False):
        """この中で描いた画素を 1 つの関節部品にする。pivot は回る軸（右向きの座標）。"""
        names = [p['name'] for p in self.parts]
        if name in names:
            index = names.index(name) + 1
        else:
            self.parts.append(dict(name=name, role=role, pivot=[int(pivot[0]) + self.ox, int(pivot[1]) + self.oy], parent=parent, phase=phase, under=under))
            index = len(self.parts)
        before = self.cur; self.cur = index
        try:
            yield
        finally:
            self.cur = before

    def shift(self, dx):
        """描き終えた絵を丸ごと右へ dx 画素ずらす（部品の軸と取り付け位置も）。"""
        if not dx: return
        for layer in (self.m, self.s, self.p, self.g):
            for y in range(H):
                row = layer[y]; fill = None if layer is self.m else 0
                layer[y] = ([fill] * dx + row[:W - dx]) if dx > 0 else (row[-dx:] + [fill] * (-dx))
        for p in self.parts: p['pivot'][0] += dx
        for v in self.sockets.values(): v[0] += dx
        self.fx = [(x + dx, y, k, sh) for x, y, k, sh in self.fx]

    def socket(self, name, x, y):
        self.sockets[name] = [int(x) + self.ox, int(y) + self.oy]

    @contextmanager
    def off(self, dx=0, dy=0):
        self.ox += dx; self.oy += dy
        try:
            yield
        finally:
            self.ox -= dx; self.oy -= dy

    def _put(self, x, y, m, s):
        x += self.ox; y += self.oy
        if 0 <= x < W and 0 <= y < H:
            if m is None:
                self.m[y][x] = None
            else:
                self.m[y][x] = m; self.s[y][x] = s; self.p[y][x] = self.pid; self.g[y][x] = self.cur

    def px(self, x, y, m, s=0, new=True):
        if new: self.pid += 1
        self._put(int(x), int(y), m, s)

    def rect(self, x0, y0, x1, y1, m, s=0, v=False):
        self.pid += 1
        x0, x1 = sorted((int(x0), int(x1))); y0, y1 = sorted((int(y0), int(y1)))
        for y in range(y0, y1 + 1):
            ss = s + self._v(y, y0, y1) if v else s
            for x in range(x0, x1 + 1):
                self._put(x, y, m, ss)

    @staticmethod
    def _v(y, y0, y1):
        if y1 - y0 < 3: return 0
        f = (y - y0) / (y1 - y0)
        return 1 if f < 0.28 else (-1 if f > 0.72 else 0)

    def poly(self, pts, m, s=0, v=False):
        self.pid += 1
        ys = [p[1] for p in pts]; y0, y1 = int(min(ys)), int(max(ys))
        xs = [p[0] for p in pts]
        n = len(pts)
        for y in range(y0, y1 + 1):
            ss = s + self._v(y, y0, y1) if v else s
            for x in range(int(min(xs)), int(max(xs)) + 1):
                cx, cy = x + 0.5, y + 0.5
                inside = False
                for i in range(n):
                    ax, ay = pts[i]; bx, by = pts[(i + 1) % n]
                    ax += .5; ay += .5; bx += .5; by += .5
                    if (ay > cy) != (by > cy) and cx < (bx - ax) * (cy - ay) / (by - ay) + ax:
                        inside = not inside
                if inside or (x, y) in [(int(a), int(b)) for a, b in pts]:
                    self._put(x, y, m, ss)

    def ell(self, cx, cy, rx, ry, m, s=0, v=False, ball=False):
        self.pid += 1
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / (rx + 0.45); dy = (y - cy) / (ry + 0.45)
                if dx * dx + dy * dy <= 1:
                    ss = s
                    if ball:
                        d = (dx + 0.35) ** 2 + (dy + 0.45) ** 2
                        ss = s + (1 if d < 0.22 else (-1 if d > 1.05 else 0))
                    elif v:
                        ss = s + (1 if dy < -0.45 else (-1 if dy > 0.45 else 0))
                    self._put(x, y, m, ss)

    def ring(self, cx, cy, rx, ry, m, s=0, w=1.0):
        self.pid += 1
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                dx = (x - cx) / (rx + 0.45); dy = (y - cy) / (ry + 0.45)
                d = dx * dx + dy * dy
                dxi = (x - cx) / max(0.3, rx - w + 0.45); dyi = (y - cy) / max(0.3, ry - w + 0.45)
                if d <= 1 and dxi * dxi + dyi * dyi > 1:
                    self._put(x, y, m, s + (1 if dy < -0.3 else 0))

    def line(self, x0, y0, x1, y1, m, s=0, w=1):
        """太さ w の線（w=1 は 1 ドット）。"""
        self.pid += 1
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        r = (w - 1) / 2
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
            if w <= 1:
                self._put(int(round(x)), int(round(y)), m, s)
            else:
                for yy in range(int(round(y - r)), int(round(y + r)) + 1):
                    for xx in range(int(round(x - r)), int(round(x + r)) + 1):
                        self._put(xx, yy, m, s)

    def glowfx(self, x, y, m='G', s=1):
        self.fx.append((int(x) + self.ox, int(y) + self.oy, m, s))

    def render(self, pal, flip=False, outline=True):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        px = im.load()
        m, s, p = self.m, self.s, self.p
        for y in range(H):
            for x in range(W):
                k = m[y][x]
                if k is None: continue
                sh = s[y][x]
                if k not in pal.glow:
                    up = m[y - 1][x] if y > 0 else None
                    dn = m[y + 1][x] if y < H - 1 else None
                    if up is None: sh += 1
                    elif p[y - 1][x] > p[y][x] and up not in pal.glow: sh -= 1  # 上に重なる部品の影
                    if dn is None: sh -= 1
                px[x, y] = q565(pal.color(k, sh)) + (255,)
        if outline:
            lc = q565(pal.line) + (255,)
            for y in range(H):
                for x in range(W):
                    if m[y][x] is not None: continue
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < W and 0 <= yy < H and m[yy][xx] is not None:
                            px[x, y] = lc; break
        for x, y, k, sh in self.fx:
            if 0 <= x < W and 0 <= y < H:
                px[x, y] = q565(pal.color(k, sh)) + (255,)
        return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

    def owners(self):
        """不透明な画素（縁取りを含む）→ 部品番号。縁取りは隣の画素の部品に付ける。右向きの座標。"""
        own = {}
        for y in range(H):
            for x in range(W):
                if self.m[y][x] is not None:
                    own[(x, y)] = self.g[y][x]
        edge = {}
        for y in range(H):
            for x in range(W):
                if self.m[y][x] is not None: continue
                near = [self.g[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                        if 0 <= x + dx < W and 0 <= y + dy < H and self.m[y + dy][x + dx] is not None]
                if near:
                    edge[(x, y)] = max(sorted(set(near)), key=near.count)
        own.update(edge)
        for x, y, k, sh in self.fx:
            if 0 <= x < W and 0 <= y < H: own.setdefault((x, y), 0)
        return own


def to_rgb565(im):
    """ゲームと同じ並び（リトルエンディアン RGB565・透過 0xf81f）。"""
    out = bytearray()
    for r, g, b, a in im.getdata():
        v = 0xf81f if a < 128 else ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
        out += bytes((v & 255, v >> 8))
    return bytes(out)
