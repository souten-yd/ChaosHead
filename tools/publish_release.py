#!/usr/bin/env python3
"""配布の ZIP を GitHub Release `dev`（pre-release）へ上げる。dist/ はリポジトリに入れない。

使い方: python tools/build_playable_packs.py && python tools/publish_release.py [--tag dev]
- 上げる前に tests/test_dist.py（と ZIP を見る試験）を手元の dist/ に対して走らせ、落ちたら上げない。
- 同じ名前の添付は置き換える（--clobber）。Release の本文に元のコミットと各 ZIP の sha256 を書く。
- 作業ツリーに未コミットの変更があれば止める（どのコミットの ZIP か分からなくなるため）。
"""
import argparse, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
REPO = 'souten-yd/ChaosHead'
def run(*a, **k): return subprocess.run(a, cwd=ROOT, check=True, text=True, **k)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--tag', default='dev'); ap.add_argument('--allow-dirty', action='store_true')
    o = ap.parse_args()
    if not o.allow_dirty and run('git', 'status', '--porcelain', '--untracked-files=no', capture_output=True).stdout.strip():
        sys.exit('未コミットの変更があります。コミットしてから上げてください')
    manifest = json.loads((DIST / 'story-distribution.json').read_text())
    files = sorted(manifest['files']) + [n for n in ('chaoshead-combat-lab.zip', 'chaoshead-sound-pack.zip', 'chaoshead-voice-pack.zip') if (DIST / n).exists()]
    for t in ('tests.test_dist', 'tests.test_audio_v2_pick'):
        run(sys.executable, '-m', 'unittest', t)
    sha = run('git', 'rev-parse', 'HEAD', capture_output=True).stdout.strip()
    lines = [f'開発版の配布物（main の {sha[:10]} から作成）。製品版ではありません（productionComplete: false）。', '',
             f'firmware {manifest["firmwareVersion"]} / story {manifest["storyVersion"]}', '', '| ファイル | バイト | sha256 |', '|---|---|---|']
    lines += [f'| {n} | {r["bytes"]:,} | `{r["sha256"]}` |' for n, r in manifest['files'].items()]
    notes = '\n'.join(lines) + '\n'
    if subprocess.run(['gh', 'release', 'view', o.tag, '-R', REPO], capture_output=True).returncode:
        run('gh', 'release', 'create', o.tag, '-R', REPO, '--prerelease', '--target', sha, '--title', 'ChaosHead 開発版', '--notes', notes)
    else:
        run('gh', 'release', 'edit', o.tag, '-R', REPO, '--prerelease', '--target', sha, '--notes', notes)
    run('gh', 'release', 'upload', o.tag, '-R', REPO, '--clobber', *[str(DIST / n) for n in files], str(DIST / 'story-distribution.json'))
    print('uploaded', len(files) + 1, 'files to', o.tag)

if __name__ == '__main__':
    main()
