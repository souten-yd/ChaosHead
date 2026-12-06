#!/usr/bin/env python3
"""デモの文字で CoreS3 の字（lgfxJapanGothic_12）に無い字を、efontJA_12 の同じ字で補った字の表を作る → runtime/demo/DemoFont.h
（新しい版の「灰梟」「灰燼」「兵器廠」などが豆腐（□）になっていた。本編の字は変えない。デモの CHAOS_DEMO だけが使う）
使い方: python3 story/demo/build_font.py <M5GFX の src/lgfx/Fonts>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_glyphs as cg  # noqa: E402
ROOT = Path(__file__).resolve().parents[2]


class Bits:
    def __init__(self, data, pos):
        self.d, self.p, self.b = data, pos, 0

    def u(self, n):
        v = 0
        for i in range(n):
            v |= ((self.d[self.p] >> self.b) & 1) << i
            self.b += 1
            if self.b == 8:
                self.b, self.p = 0, self.p + 1
        return v

    def s(self, n):
        return self.u(n) - (1 << (n - 1))


class Writer:
    def __init__(self):
        self.out, self.cur, self.b = bytearray(), 0, 0

    def u(self, v, n):
        assert 0 <= v < (1 << n), (v, n)
        for i in range(n):
            self.cur |= ((v >> i) & 1) << self.b
            self.b += 1
            if self.b == 8:
                self.out.append(self.cur); self.cur = self.b = 0

    def s(self, v, n):
        self.u(v + (1 << (n - 1)), n)

    def done(self):
        if self.b:
            self.out.append(self.cur)
        return bytes(self.out)


def hdr(f):
    return dict(b0=f[2], b1=f[3], w=f[4], h=f[5], x=f[6], y=f[7], d=f[8])


def unicode_records(f):
    start = 23 + (f[21] << 8 | f[22])
    table, p = [], start
    while True:
        j, e = f[p] << 8 | f[p + 1], f[p + 2] << 8 | f[p + 3]
        table.append((j, e)); p += 4
        if e == 0xFFFF or len(table) > 4096:
            break
    p = start + table[0][0]
    recs = {}
    while p + 2 < len(f):
        e, n = f[p] << 8 | f[p + 1], f[p + 2]
        if not e or not n:
            break
        recs[e] = f[p:p + n]; p += n
    return start, table, recs


def decode(rec, h):
    r = Bits(rec, 3)
    w, ht, x, y, d = r.u(h['w']), r.u(h['h']), r.s(h['x']), r.s(h['y']), r.s(h['d'])
    px = []
    while w and len(px) < w * ht:
        a, b = r.u(h['b0']), r.u(h['b1'])
        while True:
            px += [0] * a + [1] * b
            if len(px) >= w * ht or not r.u(1):
                break
    return w, ht, x, y, d, px[:w * ht]


def encode(code, g, h):
    w, ht, x, y, d, px = g
    wr = Writer()
    wr.u(w, h['w']); wr.u(ht, h['h']); wr.s(x, h['x']); wr.s(y, h['y']); wr.s(d, h['d'])
    m0, m1 = (1 << h['b0']) - 1, (1 << h['b1']) - 1
    pairs, i = [], 0
    while i < len(px):
        a = 0
        while i < len(px) and px[i] == 0 and a < m0:
            a += 1; i += 1
        b = 0
        while i < len(px) and px[i] == 1 and b < m1:
            b += 1; i += 1
        pairs.append((a, b))
    k = 0
    while k < len(pairs):
        wr.u(pairs[k][0], h['b0']); wr.u(pairs[k][1], h['b1'])
        while k + 1 < len(pairs) and pairs[k + 1] == pairs[k]:
            wr.u(1, 1); k += 1
        wr.u(0, 1); k += 1
    body = wr.done()
    return bytes([code >> 8, code & 255, 3 + len(body)]) + body


def main():
    fonts = Path(sys.argv[1])
    goth = cg.font_bytes(fonts / 'IPA/lgfx_font_japan.c')[:-1]  # 文字列の終わりの 0 は表ではない
    ef = cg.font_bytes(fonts / 'efont/lgfx_efont_ja.c', 'lgfx_efont_ja_12')[:-1]
    hg, he = hdr(goth), hdr(ef)
    start, table, recs = unicode_records(goth)
    _, _, erecs = unicode_records(ef)
    have = cg.glyphs(goth + b'\0')
    # 両方にある字で高さをそろえる（下の線の位置の差）
    ref = ord('灰')
    dy = decode(recs[ref], hg)[3] - decode(erecs[ref], he)[3]
    need = sorted({ord(ch) for ch in cg.demo_text() if ord(ch) > 0x7e and ord(ch) not in have})
    added, missing = [], []
    for c in need:
        if c not in erecs:
            missing.append(chr(c)); continue
        w, ht, x, y, d, px = decode(erecs[c], he)
        g = (w, ht, x, y + dy, decode(recs[ref], hg)[4], px)
        rec = encode(c, g, hg)
        assert decode(rec, hg)[5] == px, chr(c)  # 作った物を読み戻して同じ絵か確かめる
        recs[c] = rec; added.append(chr(c))
    # 引き表を作り直す（元の区切りの「最後の字」を保つ）
    bounds = [e for _, e in table]
    blocks = [[] for _ in bounds]
    for c in sorted(recs):
        blocks[next(i for i, e in enumerate(bounds) if c <= e)].append(recs[c])
    sizes = [sum(map(len, b)) for b in blocks]
    tab = bytearray()
    for i, e in enumerate(bounds):
        j = len(bounds) * 4 if i == 0 else sizes[i - 1]
        tab += bytes([j >> 8, j & 255, e >> 8, e & 255])
    font = goth[:start] + bytes(tab) + b''.join(b''.join(b) for b in blocks)
    assert cg.glyphs(font + b'\0') >= have | {ord(a) for a in added}
    lines = ['// 生成: story/demo/build_font.py（手で直さない）。M5GFX の lgfxJapanGothic_12（IPA ゴシック）に、デモの文字で足りない字を efontJA_12 から足した字の表',
             f'// 足した字: {"".join(added)}' + (f'  どちらにも無い字: {"".join(missing)}' if missing else ''),
             '#pragma once', '#include <stdint.h>', '#include <pgmspace.h>', 'namespace chaos { namespace demo {',
             f'inline const uint8_t kJpFont[{len(font)}] PROGMEM = {{']
    for i in range(0, len(font), 32):
        lines.append(','.join(str(b) for b in font[i:i + 32]) + ',')
    lines += ['};', '}}', '']
    (ROOT / 'runtime/demo/DemoFont.h').write_text('\n'.join(lines))
    print(f'足した字 {"".join(added)}・どちらにも無い字 {"".join(missing) or "なし"}・{len(font)} バイト')
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main())
