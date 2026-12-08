"""CoreS3 の「読み込みの間も航行の画面を見せる」を、機器に書かずに PC で描いて確かめる（試験と撮影）。

tests/voyage_loading_host.cpp を、実機と同じ M5GFX（.pio/libdeps/cores3/M5GFX。先に `pio run -e cores3`）と
SD の中身（.runtime/sd。先に `python3 tools/build_joint_rigs.py && python3 tools/build_runtime_pack.py`）で走らせる。
試験（着地の始まりで止まる・進み具合で要塞が進む・絵の置き場を余分に使わない・到着の保存）が通ったら、
書き出した 320x240 を PNG にして evidence/voyage-loading/ に置く。組み方は tools/shoot_settings_cores3.py と同じ。

  python3 tools/shoot_voyage_loading.py            # 試験 + 撮影
  python3 tools/shoot_voyage_loading.py --no-shots  # 試験だけ
"""
import argparse, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shoot_settings_cores3 import build, root  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-shots', action='store_true')
    ap.add_argument('--sd', default=str(root / '.runtime/sd'))
    ap.add_argument('--out', default=str(root / 'evidence/voyage-loading'))
    args = ap.parse_args()
    if not (Path(args.sd) / 'ChaosHead/manifest.bin').is_file():
        sys.exit('SD の中身が見つかりません: ' + args.sd + '（先に tools/build_joint_rigs.py と tools/build_runtime_pack.py）')
    exe = build('voyage_loading_host.cpp', 'voyage-loading-host')
    if args.no_shots:
        subprocess.run([str(exe), args.sd], check=True)
        return
    from PIL import Image
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('*.png'):
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([str(exe), args.sd, tmp], check=True)
        shots = sorted(Path(tmp).glob('*.ppm'))
        images = [Image.open(p).convert('RGB') for p in shots]
        for p, image in zip(shots, images):
            image.save(out / (p.stem + '.png'), optimize=True)
        cols = 4
        rows = (len(images) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 328 + 8, rows * 248 + 8), (30, 30, 30))
        for i, image in enumerate(images):
            sheet.paste(image, (8 + (i % cols) * 328, 8 + (i // cols) * 248))
        sheet.save(out / 'sheet.png', optimize=True)
    print('読み込み中の航行の画面:', len(images), '枚 ->', out)


if __name__ == '__main__':
    main()
