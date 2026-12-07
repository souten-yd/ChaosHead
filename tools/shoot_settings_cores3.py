"""CoreS3 の設定の画面を、機器に書かずに PC で描いて確かめる（試験と撮影）。

tests/settings_screen_host.cpp を、実機と同じ M5GFX（.pio/libdeps/cores3/M5GFX。先に `pio run -e cores3` が要る）と
一緒に PC 向けに組んで走らせる。試験（保存と読み込み・同じ中身なら描き直さない・触った場所の意味）が通ったら、
書き出した 320x240 の画面を PNG にして evidence/settings/ に置く。

  python3 tools/shoot_settings_cores3.py            # 試験 + 撮影
  python3 tools/shoot_settings_cores3.py --no-shots  # 試験だけ（PNG を書かない）

M5GFX の組んだ物は .runtime/host-m5gfx/ に取っておく（2 回目からは数秒）。Pillow が要る（requirements-assets.txt）。
"""
import argparse, subprocess, sys, tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
gfx = root / '.pio/libdeps/cores3/M5GFX/src'
cache = root / '.runtime/host-m5gfx'
SOURCES = ['lgfx/v1/lgfx_v1.cpp', 'lgfx/v1/lgfx_v1_platforms.cpp', 'lgfx/v1/lgfx_fonts.cpp', 'lgfx/v1/LGFXBase.cpp', 'lgfx/v1/lgfx_v1_panel.cpp',
           'lgfx/utility/lgfx_tjpgd.c', 'lgfx/utility/lgfx_qoi.c', 'lgfx/utility/lgfx_pngle.c', 'lgfx/utility/lgfx_qrcode.c', 'lgfx/utility/lgfx_miniz.c',
           'lgfx/Fonts/IPA/lgfx_font_japan.c', 'lgfx/Fonts/efont/lgfx_efont_ja.c', 'lgfx/Fonts/efont/lgfx_efont_cn.c', 'lgfx/Fonts/efont/lgfx_efont_kr.c', 'lgfx/Fonts/efont/lgfx_efont_tw.c']
FLAGS = ['-O1', '-DLGFX_LINUX_FB', '-I' + str(gfx)]


def build(test='settings_screen_host.cpp', name='settings-screen-host', host=None):
    test = host or test  # 呼び名は 2 通り（voyage-loading は host=・main は test=）
    if not gfx.is_dir():
        sys.exit('M5GFX が見つかりません: ' + str(gfx) + '（先に pio run -e cores3）')
    cache.mkdir(parents=True, exist_ok=True)
    objects = []
    for source in SOURCES:
        obj = cache / (source.replace('/', '_') + '.o')
        objects.append(str(obj))
        if obj.exists() and obj.stat().st_mtime >= (gfx / source).stat().st_mtime:
            continue
        compiler = ['gcc'] if source.endswith('.c') else ['g++', '-std=c++17']
        subprocess.run(compiler + FLAGS + ['-w', '-c', str(gfx / source), '-o', str(obj)], check=True)
    exe = cache / name
    subprocess.run(['g++', '-std=c++17', '-g', '-fsanitize=address,undefined', '-fno-omit-frame-pointer'] + FLAGS +
                   ['-I' + str(root / 'tests/host_stubs'), str(root / 'tests' / test)] + objects + ['-o', str(exe)], check=True)
    return exe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-shots', action='store_true')
    ap.add_argument('--out', default=str(root / 'evidence/settings'))
    args = ap.parse_args()
    exe = build()
    if args.no_shots:
        subprocess.run([str(exe)], check=True)
        return
    from PIL import Image
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([str(exe), tmp], check=True)
        shots = sorted(Path(tmp).glob('*.ppm'))
        images = [Image.open(p).convert('RGB') for p in shots]
        for p, image in zip(shots, images):
            image.save(out / (p.stem + '.png'), optimize=True)
        # 一覧（4 列）。1 枚で全部の項目を見比べられるように
        cols = 4
        rows = (len(images) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 328 + 8, rows * 248 + 8), (30, 30, 30))
        for i, image in enumerate(images):
            sheet.paste(image, (8 + (i % cols) * 328, 8 + (i // cols) * 248))
        sheet.save(out / 'cores3-sheet.png', optimize=True)
    print('CoreS3 の設定の画面:', len(images), '枚 ->', out)


if __name__ == '__main__':
    main()
