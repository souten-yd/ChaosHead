#!/usr/bin/env python3
"""デモの文字が CoreS3 の字（M5GFX の lgfxJapanGothic_12・U8g2 形式）にあるか確かめる。無い字は豆腐（□）になる。
使い方: python3 story/demo/check_glyphs.py <M5GFX の lgfx_font_japan.c>   無い字があれば 1 で終わる"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]


def font_bytes(src, name='lgfx_font_japan_gothic_12'):
    text = Path(src).read_text(encoding='latin-1')
    i = text.index(f'{name}[')
    body = text[text.index('=', i) + 1:text.index('";\n', i) + 1]  # 文字列の中にも ; がある
    out = bytearray()
    for lit in re.findall(r'"((?:[^"\\]|\\.)*)"', body):
        j = 0
        while j < len(lit):
            c = lit[j]
            if c != '\\':
                out.append(ord(c)); j += 1; continue
            m = re.match(r'\\([0-7]{1,3})', lit[j:])
            if m:
                out.append(int(m.group(1), 8)); j += len(m.group(0)); continue
            n = lit[j + 1]
            out.append({'n': 10, 't': 9, 'r': 13, '"': 34, '\\': 92, "'": 39}.get(n, ord(n))); j += 2
    return bytes(out)


def glyphs(f):
    have = set()
    p = 23  # ASCII 部: [符号][次までの長さ]
    while f[p + 1]:
        have.add(f[p]); p += f[p + 1]
    start = 23 + (f[21] << 8 | f[22])
    p = start + (f[start] << 8 | f[start + 1])  # 引き表の最初の跳び先 = 字の並びの頭
    while p + 2 < len(f):  # 終わりの 0 が無い表もある（最後の字で表が終わる）
        e = f[p] << 8 | f[p + 1]
        if not e:
            break
        have.add(e); p += f[p + 2]
    return have


def demo_text():
    s = json.loads((ROOT / 'story/demo/script.json').read_text())
    texts = []
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ('text', 'name', 'title', 'kicker', 'subtitle', 'japanese', 'tagline', 'chapterTitle'):
                    if isinstance(v, str): texts.append(v)
                walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(s)
    return ''.join(texts) + ''.join(chapter_texts())


def chapter_texts():
    # CoreS3 の画面に出る固定の文字（デモの扉・終わり・章の名前）も確かめる
    out = []
    for p in ('ChaosHead/DemoScreen.h', 'runtime/demo/StoryRelease.h', 'runtime/demo/DemoData.h'):
        f = ROOT / p
        if f.exists():
            out += re.findall(r'"([^"\\]*)"', f.read_text())
    return out


def main():
    have = glyphs(font_bytes(sys.argv[1]))
    texts = [demo_text()]
    miss = {}
    for t in texts:
        for ch in t:
            if ord(ch) > 0x7e and ord(ch) not in have:
                miss.setdefault(ch, t[:30])
    for ch, t in miss.items():
        print(f'無い字 {ch} U+{ord(ch):04X}  例: {t}')
    print(f'{len(have)} 字の中で、デモの文字 {sum(map(len, texts))} 字を確かめた。無い字 {len(miss)}')
    return 1 if miss else 0


if __name__ == '__main__':
    sys.exit(main())
