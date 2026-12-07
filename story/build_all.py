"""One command that turns story sources into the playable browser game.

    python3 story/build_all.py            # full build + checks (needs clang++ and wasm-ld)
    python3 story/build_all.py --no-wasm  # reuse game/core.wasm (fails the check if dialogue changed)
    python3 story/build_all.py --script rewrite  # build the restructured script (story/rewrite);
                                                 # do this in a separate checkout (preview), the
                                                 # committed outputs stay on the default script

Steps (order matters: the WebAssembly kernel compiles runtime/StoryData.h, and the Story Lab
bundle embeds that WebAssembly):
 1. story/check_release.py --sources  chapter files are well formed before anything is written
 2. story/apply_chapters.py           chapterNN.json → campaign.json / characters.json
 3. story/build_story.py              campaign.json → scenes.json, runtime/Story*.h, bundle.js
 4. tools/build_wasm.py               shared C++ kernel (combat + dialogue + travel) → game/core.wasm
 5. story/build_story.py              bundle.js again with the new WebAssembly
 6. tools/build_browser_game.py       game/index.html (with the release table from story/release.py)
 7. story/verify.py --allow-incomplete, story/check_release.py   art integrity and release checks
See docs/STORY_PIPELINE.md.
"""
import argparse, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    print('$', ' '.join(str(a) for a in args), flush=True)
    subprocess.run([sys.executable, *map(str, args)], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description='Build the story campaign into the browser game.')
    parser.add_argument('--no-wasm', action='store_true', help='skip the WebAssembly rebuild')
    parser.add_argument('--compiler', help='clang++ for tools/build_wasm.py')
    parser.add_argument('--linker', help='wasm-ld for tools/build_wasm.py')
    parser.add_argument('--script', choices=['codex', 'rewrite'], help='story script to build (default: CHAOS_STORY_SCRIPT or rewrite)')
    args = parser.parse_args()
    if args.script:
        os.environ['CHAOS_STORY_SCRIPT'] = args.script  # inherited by every step below
    run('story/check_release.py', '--sources', '--quiet')
    run('story/apply_chapters.py')
    run('story/build_story.py')
    if not args.no_wasm:
        wasm = ['tools/build_wasm.py'] + (['--compiler', args.compiler] if args.compiler else []) + (['--linker', args.linker] if args.linker else [])
        run(*wasm)
        run('story/build_story.py')
    run('tools/build_browser_game.py')
    run('story/verify.py', '--allow-incomplete')
    run('story/check_release.py')


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as error:
        print('story build stopped:', error, file=sys.stderr)
        raise SystemExit(1)
