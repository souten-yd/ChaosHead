"""生成した atlas を格子で切るとき、隣の機体のはみ出しを混ぜない（切り取り位置の自動の補正）。

目的: atlas の絵は格子の枠にぴったり収まっていない。枠どおりに切ると、隣のセルの機体の端
（角・脚・破片）が別の機体の絵に混ざる（2026-12-07 の実測: 300 セル中 45 セル）。
やり方: 不透明な画素のつながり（8 近傍）を数え、大きなつながり（本体）は重心のあるセルの持ち物、
小さな破片はいちばん近い本体の持ち物とする。
各セルは自分の持ち物だけを残し、他のセルの持ち物は消す。自分の持ち物が枠からはみ出すときは、
枠の大きさを変えずに（縮尺を保つ）はみ出しが収まる向きへ枠をずらす。絵そのものは描き直さない。
"""
from __future__ import annotations

from collections import deque

from PIL import Image

ALPHA = 64  # これより薄い画素はつながりに数えない（縁のにじみ）


def _components(alpha: bytes, w: int, h: int) -> list[list[int]]:
    seen = bytearray(w * h)
    out = []
    for i in range(w * h):
        if alpha[i] < ALPHA or seen[i]:
            continue
        q = deque([i]); seen[i] = 1; px = []
        while q:
            j = q.popleft(); px.append(j); x, y = j % w, j // w
            for ny in (y - 1, y, y + 1):
                if 0 <= ny < h:
                    for nx in (x - 1, x, x + 1):
                        if 0 <= nx < w:
                            k = ny * w + nx
                            if not seen[k] and alpha[k] >= ALPHA:
                                seen[k] = 1; q.append(k)
        out.append(px)
    return out


class Atlas:
    """1 枚の atlas のつながりを 1 回だけ数え、セルごとの絵を返す。"""

    def __init__(self, image: Image.Image, cols: int, rows: int):
        self.image = image.convert('RGBA')
        self.w, self.h = self.image.size
        self.cols, self.rows = cols, rows
        alpha = self.image.getchannel('A').tobytes()
        self.owner = {}  # 画素 → 持ち主のセル（不透明な画素だけ）
        self.spilled = set()  # 隣へはみ出しているセル・はみ出しを受けているセル
        comps = _components(alpha, self.w, self.h)
        info = []
        for px in comps:
            xs = [j % self.w for j in px]; ys = [j // self.w for j in px]
            info.append((sum(xs) / len(px), sum(ys) / len(px), min(xs), min(ys), max(xs), max(ys)))
        # 本体: 大きなつながり（セルの面積の 1.5% 以上）か、そのセルでいちばん大きなつながり。重心のセルの持ち物
        cell_area = (self.w / cols) * (self.h / rows)
        largest = {}
        for k, px in enumerate(comps):
            c = self._cell(info[k][0], info[k][1])
            if len(px) > len(comps[largest.get(c, k)]) or c not in largest:
                largest[c] = k
        body = {k for k, px in enumerate(comps) if len(px) >= cell_area * 0.015} | set(largest.values())
        def gap(a, b):  # 外接の箱どうしの距離
            dx = max(0, info[a][2] - info[b][4], info[b][2] - info[a][4])
            dy = max(0, info[a][3] - info[b][5], info[b][3] - info[a][5])
            return (dx * dx + dy * dy) ** 0.5
        for k, px in enumerate(comps):
            if k in body:
                cell = self._cell(info[k][0], info[k][1])
            else:
                # 小さな破片は、いちばん近い本体の持ち主へ（重心だけだと、隣の機体の切れ端が自分のセルに残る）
                near = min(body, key=lambda b: gap(k, b))
                cell = self._cell(info[near][0], info[near][1])
            for j in px:
                self.owner[j] = cell
                other = self._cell(j % self.w, j // self.w)
                if other != cell:
                    self.spilled.update((cell, other))

    def bounds(self, col: int, row: int) -> tuple[int, int, int, int]:
        return (round(col * self.w / self.cols), round(row * self.h / self.rows),
                round((col + 1) * self.w / self.cols), round((row + 1) * self.h / self.rows))

    def _cell(self, x: float, y: float) -> tuple[int, int]:
        return (min(self.rows - 1, int(y * self.rows / self.h)), min(self.cols - 1, int(x * self.cols / self.w)))

    def cell(self, uid: int) -> Image.Image:
        row, col = divmod(uid, self.cols)
        x0, y0, x1, y1 = self.bounds(col, row)
        if (row, col) not in self.spilled:
            return self.image.crop((x0, y0, x1, y1))  # 混ざりの無いセルは今までと同じ切り方
        mine = [j for j, c in self.owner.items() if c == (row, col)]
        xs = [j % self.w for j in mine]; ys = [j // self.w for j in mine]
        # 枠の大きさはそのまま、自分の持ち物が収まる向きへずらす（収まりきらなければ中心を合わせる）
        def shift(lo, hi, a, b, limit):
            size = hi - lo
            if b - a + 1 > size:
                lo = (a + b + 1) // 2 - size // 2
            elif a < lo:
                lo = a
            elif b >= hi:
                lo = b + 1 - size
            return max(0, min(limit - size, lo))
        nx0 = shift(x0, x1, min(xs), max(xs), self.w); ny0 = shift(y0, y1, min(ys), max(ys), self.h)
        nx1, ny1 = nx0 + (x1 - x0), ny0 + (y1 - y0)
        src = self.image.crop((nx0, ny0, nx1, ny1))
        out = Image.new('RGBA', src.size)
        sp, op = src.load(), out.load()
        keep = set(mine)
        for y in range(ny0, ny1):
            for x in range(nx0, nx1):
                j = y * self.w + x
                p = sp[x - nx0, y - ny0]
                if p[3] == 0:
                    continue
                c = self.owner.get(j)
                # 自分の持ち物と、どのつながりにも数えない薄い縁のうち自分の持ち物に接する物だけ残す
                if c == (row, col) or (c is None and any((j + d) in keep for d in (-1, 1, -self.w, self.w))):
                    op[x - nx0, y - ny0] = p
        return out
