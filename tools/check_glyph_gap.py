"""CoreS3 の日本語の字形の穴（「□」）を、機器に書かずに PC で確かめる（試験と見本の撮影）。

画面・台本に出る文字（ChaosHead/・runtime/ のソースの文字列）を、実機と同じ M5GFX（.pio/libdeps/cores3/M5GFX。先に `pio run -e cores3` が要る）の
lgfxJapanGothic_12 で描き、字形が無くて「□」になる字が GlyphPatch.h で補われているかを tests/glyph_gap_host.cpp が確かめる。

  python3 tools/check_glyph_gap.py                  # 試験 + 見本（evidence/glyph/cores3-glyph-patch.png）
  python3 tools/check_glyph_gap.py --no-shots        # 試験だけ
  python3 tools/check_glyph_gap.py --out <フォルダ>  # 見本の置き場所

画面に出ない字（行頭禁則の字の一覧など。contains(...) を含む行）は集めない。台本に新しい字が増えて不合格になったら
tools/make_glyph_patch.py の CHARS に足して作り直す。
"""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shoot_settings_cores3 as host

root = host.root
LITERAL = re.compile(r'"(?:[^"\\\n]|\\.)*"')


def ui_text():
    """ソースの文字列リテラルにある全部の文字（ASCII 以外だけでよいが、並びは保つ）"""
    out = []
    for folder in ('ChaosHead', 'runtime'):
        for path in sorted((root / folder).glob('*')):
            if path.suffix not in ('.h', '.cpp', '.ino'):
                continue
            for line in path.read_text(encoding='utf8').splitlines():
                if line.lstrip().startswith('//') or 'contains(' in line:   # 注釈・禁則の字の一覧は画面に出ない
                    continue
                out += LITERAL.findall(line)
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-shots', action='store_true')
    ap.add_argument('--out', default=str(root / 'evidence/glyph'))
    args = ap.parse_args()
    exe = host.build('glyph_gap_host.cpp', 'glyph-gap-host')
    with tempfile.TemporaryDirectory() as tmp:
        text = Path(tmp) / 'text.txt'
        text.write_text(ui_text(), encoding='utf8')
        subprocess.run([str(exe), str(text)] + ([] if args.no_shots else [tmp]), check=True)
        if args.no_shots:
            return
        from PIL import Image
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        for ppm in sorted(Path(tmp).glob('*.ppm')):
            image = Image.open(ppm).convert('RGB')
            image.resize((image.width * 3, image.height * 3), Image.NEAREST).save(out / (ppm.stem + '.png'), optimize=True)
            print('見本 ->', out / (ppm.stem + '.png'))


if __name__ == '__main__':
    main()
