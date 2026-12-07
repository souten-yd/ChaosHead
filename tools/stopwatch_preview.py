#!/usr/bin/env python3
"""StopWatch（丸い 466x466）の画面の見本を host で作る。

輪（ChaosHead/RingHud.h）と輪の内側（ChaosHead/RoundUi.h）は実機と同じコードと同じ M5GFX（.pio/libdeps の 0.3.1）で描く。
canvas の絵（戦場・要塞・機体・会話の場面・航行）は CoreS3 実機の写し（story/evidence/cores3・evidence/device/ui）を、
実機と同じ 1.25 倍の写し（blit54）で置く。機体の絵は assets/chaoshead-sprites の待機の 1 コマ。絵は作らない。

  python3 tools/stopwatch_preview.py --out <フォルダ>     # PNG と measure.json を書く
  先に `pio run -e stopwatch-launcher` を 1 回通しておく（M5GFX のソースを .pio/libdeps に取るため）。
"""
import argparse, json, pathlib, shutil, struct, subprocess, sys, tempfile
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
GFX = ROOT / '.pio/libdeps/stopwatch-launcher/M5GFX/src'
GFX_SOURCES = ['lgfx/v1/lgfx_v1.cpp', 'lgfx/v1/LGFXBase.cpp', 'lgfx/v1/lgfx_fonts.cpp', 'lgfx/v1/lgfx_v1_platforms.cpp', 'lgfx/v1/lgfx_v1_panel.cpp',
               'lgfx/v1/lgfx_v1_touch.cpp', 'lgfx/Fonts/efont/lgfx_efont_ja.c', 'lgfx/Fonts/efont/lgfx_efont_cn.c', 'lgfx/Fonts/efont/lgfx_efont_kr.c',
               'lgfx/Fonts/efont/lgfx_efont_tw.c', 'lgfx/Fonts/IPA/lgfx_font_japan.c', 'lgfx/utility/lgfx_miniz.c', 'lgfx/utility/lgfx_pngle.c',
               'lgfx/utility/lgfx_qoi.c', 'lgfx/utility/lgfx_qrcode.c', 'lgfx/utility/lgfx_tjpgd.c']


def rgb565(image, key=None):
    """RGB(A) の絵を RGB565（リトルエンディアン）へ。key を渡すと、透明な画素を 0xf81f にする"""
    image = image.convert('RGBA')
    out = bytearray()
    for r, g, b, a in image.getdata():
        value = 0xf81f if key and a < 128 else ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
        if key and a >= 128 and value == 0xf81f:
            value = 0xf81e
        out += struct.pack('<H', value)
    return bytes(out)


def build(work):
    """M5GFX の描画部分を静的ライブラリにして（作業フォルダに残して使い回す）、見本の道具を作る"""
    if not GFX.exists():
        sys.exit('M5GFX のソースが無い。先に `pio run -e stopwatch-launcher` を通す')
    lib = work / 'libgfx.a'
    if not lib.exists():
        objects = []
        jobs = []
        for source in GFX_SOURCES:
            obj = work / (source.replace('/', '_') + '.o')
            compiler = ['g++', '-std=gnu++17'] if source.endswith('.cpp') else ['gcc']
            jobs.append(subprocess.Popen(compiler + ['-O2', '-DLGFX_LINUX_FB', f'-I{GFX}', '-c', str(GFX / source), '-o', str(obj)]))
            objects.append(str(obj))
        if any(job.wait() for job in jobs):
            sys.exit('M5GFX のビルドに失敗')
        subprocess.run(['ar', 'rcs', str(lib)] + objects, check=True)
    exe = work / 'preview'
    here = ROOT / 'tools/stopwatch_preview'
    subprocess.run(['g++', '-std=gnu++17', '-O2', '-DLGFX_LINUX_FB', f'-I{here}', f'-I{GFX}', str(here / 'preview.cpp'), str(lib), '-Wl,--gc-sections', '-o', str(exe)], check=True)
    return exe


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    parser.add_argument('--work', help='ビルドの作業フォルダ（省くと一時フォルダ）')
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    work = pathlib.Path(args.work) if args.work else pathlib.Path(tempfile.mkdtemp(prefix='chaoshead-sw-'))
    work.mkdir(parents=True, exist_ok=True)
    exe = build(work)
    centers = {'battle': 'story/evidence/cores3/08-op51-battle.png', 'hangar': 'story/evidence/cores3/01-hangar.png',
               'story': 'story/evidence/cores3/s1-scene000.png', 'diag': 'evidence/device/ui/diag.png',
               'deck': 'evidence/device/ui/deck.png', 'travel': 'story/evidence/cores3/06-travel-3.png',
               # 航行のあとの戦闘の読み込み（canvas は CoreS3 と同じ航行の絵。要塞は読み込みの進み具合で進む: evidence/voyage-loading）
               'land000': 'evidence/voyage-loading/a-planet-02-loading-000.png', 'land043': 'evidence/voyage-loading/a-planet-04-loading-043.png',
               'land080': 'evidence/voyage-loading/a-planet-06-loading-080.png'}
    for name, path in centers.items():
        image = Image.open(ROOT / path).convert('RGB')
        if image.size != (320, 240):
            image = image.resize((320, 240))
        if name == 'hangar':   # 実機は要塞だけを canvas に描く。写しに入っている題と左右のボタンは地の色で消す
            draw = ImageDraw.Draw(image)
            draw.rectangle((44, 72, 276, 90), fill=(11, 16, 20))
        (work / f'{name}.565').write_bytes(rgb565(image))
    thumbs = b''
    for slot in range(10):   # 初期の編成（勢力 0 の機体 0・10・…・90）の待機の 1 コマ目
        sheet = Image.open(ROOT / f'assets/chaoshead-sprites/sprites/ally/{slot * 10:02d}.png')
        thumbs += rgb565(sheet.crop((0, 0, 48, 48)), key=True)
    (work / 'thumbs.565').write_bytes(thumbs)
    result = subprocess.run([str(exe), str(work)], check=True, capture_output=True, text=True)
    measure = json.loads(result.stdout)
    measure['story_text_fit'] = json.loads((work / 'story-fit.json').read_text())
    for old in work.glob('out-*.rgb'):
        pass
    (out / 'measure.json').write_text(json.dumps(measure, ensure_ascii=False, indent=1) + '\n')
    # 見える範囲は直径 466 の円（M5GFX のパネルは 468x468。見える円の中心は 234,234）
    mask = Image.new('L', (468, 468), 0)
    ImageDraw.Draw(mask).ellipse((1, 1, 467, 467), fill=255)
    for raw in sorted(work.glob('out-*.rgb')):
        image = Image.frombytes('RGB', (468, 468), raw.read_bytes())
        shown = Image.composite(image, Image.new('RGB', (468, 468), (40, 40, 44)), mask).crop((1, 1, 467, 467))
        shown.save(out / (raw.stem.replace('out-', 'stopwatch-') + '.png'))
        print(out / (raw.stem.replace('out-', 'stopwatch-') + '.png'))
    print(json.dumps(measure))
    if not args.work:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
