#!/usr/bin/env python3
"""M5GFX の日本語ゴシック（lgfxJapanGothic_*）に入っていない漢字を、20x20 の 1 ビットの字形として ChaosHead/GlyphPatch.h へ書き出す。

台本・題に出てくるのに字形が無く「□」になる字（2026-12 時点で 6 字: 燼 剥 廠 梟 筐 錨）だけを補う。
20x20 は StopWatch の丸い画面（RoundUi.h）、12x12 は CoreS3（lgfxJapanGothic_12。Ui.h の jpText・StoryUI.h の台本）が使う。
どの字が「□」かは tests/glyph_gap_test.cpp が、本物の M5GFX の字形で全文字を描いて確かめる。
字形の元は Noto Sans CJK JP（SIL Open Font License 1.1）。台本に新しい字が増えて「□」が出たら、CHARS に足して作り直す:

  python3 tools/make_glyph_patch.py
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont

CHARS = '燼剥廠梟筐錨'
SIZE = 20
THRESHOLD_S = 96
SIZE_S = 12   # CoreS3 の lgfxJapanGothic_12 の全角の升
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'
ROOT = pathlib.Path(__file__).resolve().parent.parent


def glyph(ch, SIZE=SIZE, THRESHOLD=112):
    font = ImageFont.truetype(FONT, SIZE - 1, index=0)   # index 0 = JP
    big = Image.new('L', (SIZE * 3, SIZE * 3), 0)
    ImageDraw.Draw(big).text((SIZE, SIZE), ch, font=font, fill=255)
    box = big.getbbox()
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    cell = big.crop((cx - SIZE // 2, cy - SIZE // 2, cx - SIZE // 2 + SIZE, cy - SIZE // 2 + SIZE))
    rows = []
    for y in range(SIZE):
        bits = 0
        for x in range(SIZE):
            if cell.getpixel((x, y)) >= THRESHOLD:
                bits |= 1 << (SIZE - 1 - x)
        rows.append(bits)
    return rows


def main():
    out = ['#pragma once',
           '// tools/make_glyph_patch.py が書く。手で直さない。',
           '// M5GFX の日本語ゴシックに無い漢字（「□」になる字）の 20x20 の字形。元は Noto Sans CJK JP（SIL Open Font License 1.1）。',
           '#include <stdint.h>',
           '#include <stddef.h>',
           'namespace device {',
           f'struct GlyphPatch {{ uint32_t code; uint32_t rows[{SIZE}]; }};   // rows: 上の行から。ビット {SIZE - 1} が左端',
           f'constexpr int kGlyphPatchSize = {SIZE};',
           'constexpr GlyphPatch kGlyphPatches[] = {']
    for ch in CHARS:
        out.append(f' {{0x{ord(ch):04x}, {{{", ".join(f"0x{r:05x}" for r in glyph(ch))}}}}},   // {ch}')
    out += ['};',
            f'struct GlyphPatch12 {{ uint32_t code; uint16_t rows[{SIZE_S}]; }};   // rows: 上の行から。ビット {SIZE_S - 1} が左端',
            f'constexpr int kGlyphPatch12Size = {SIZE_S};',
            'constexpr GlyphPatch12 kGlyphPatches12[] = {']
    for ch in CHARS:
        out.append(f' {{0x{ord(ch):04x}, {{{", ".join(f"0x{r:03x}" for r in glyph(ch, SIZE_S, THRESHOLD_S))}}}}},   // {ch}')
    out += ['};',
            '// UTF-8 の 1 文字（p から bytes バイト）が補う字なら、その字形。違えば nullptr',
            'inline const GlyphPatch* glyphPatch(const char* p, size_t bytes) {',
            ' if (bytes != 3) return nullptr;',
            ' const uint32_t code = (uint32_t(uint8_t(p[0]) & 0x0f) << 12) | (uint32_t(uint8_t(p[1]) & 0x3f) << 6) | uint32_t(uint8_t(p[2]) & 0x3f);',
            ' for (const auto& g : kGlyphPatches) if (g.code == code) return &g;',
            ' return nullptr;',
            '}',
            '// 12x12（CoreS3）。UTF-8 の 1 文字が補う字なら、その字形。違えば nullptr',
            'inline const GlyphPatch12* glyphPatch12(const char* p, size_t bytes) {',
            ' if (bytes != 3) return nullptr;',
            ' const uint32_t code = (uint32_t(uint8_t(p[0]) & 0x0f) << 12) | (uint32_t(uint8_t(p[1]) & 0x3f) << 6) | uint32_t(uint8_t(p[2]) & 0x3f);',
            ' for (const auto& g : kGlyphPatches12) if (g.code == code) return &g;',
            ' return nullptr;',
            '}',
            '}', '']
    (ROOT / 'ChaosHead/GlyphPatch.h').write_text('\n'.join(out), encoding='utf8')
    print('wrote ChaosHead/GlyphPatch.h', len(CHARS), 'glyphs')


if __name__ == '__main__':
    main()
