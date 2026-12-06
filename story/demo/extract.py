#!/usr/bin/env python3
"""CoreS3 20 分デモの抜粋を、新しい版の台本から写す（本編のデータとは別に持つ）。

    python3 story/demo/extract.py --rewrite <story-rewrite の checkout>

- 選び方は story/demo/selection.json（作戦と行の番号）。
- 書き出すもの:
  - story/demo/script.json   抜粋の台詞（話者 id・本文・CG・表情）と人物の表（立ち絵の出どころ・声の配役 id）
  - story/demo/portraits/<id>.rgb  expansion（Codex の追加人物）の立ち絵のうち、抜粋で話す人の分だけ
- 立ち絵待ちの人物（portraitStatus が pending）の行を選んでいたら止まる（デモは立ち絵を見せるのが目的）。
- 本編（story/chapterNN.json・campaign.json）には触らない。
"""
import argparse, json, os, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRIGGERS = ['before', 'start', 'important', 'boss', 'victory', 'defeat', 'after', 'retreat']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rewrite', required=True, help='ブランチ story-rewrite の checkout（story/rewrite と story/expansion がある）')
    a = ap.parse_args()
    rw = Path(a.rewrite).resolve()
    os.environ['CHAOS_STORY_SCRIPT'] = 'rewrite'
    sys.path.insert(0, str(rw / 'story'))
    import release  # noqa: E402  (story-rewrite の release.py: 人物の追加と expansion の配役)
    sel = json.loads((HERE / 'selection.json').read_text())
    base = {c['id']: c for c in json.loads((ROOT / 'story/characters.json').read_text())}
    extra = {c['id']: c for c in release.cast_additions(rw)}
    chapters = {}
    for n, rows in release.chapter_sources(rw).items():
        for row in rows:
            chapters[row['stage']] = row
    prologue = json.loads((rw / 'story/rewrite/prologue.json').read_text())
    used = []

    def take(rows, picks, where):
        out = []
        for i in picks:
            speaker, text = rows[i][0], rows[i][1]
            extras = rows[i][2] if len(rows[i]) > 2 else {}
            c = base.get(speaker) or extra.get(speaker)
            if not c:
                raise SystemExit(f'{where} {i}: 話者 {speaker} が人物の表に無い')
            if speaker not in base and c.get('portraitStatus') != 'expansion':
                raise SystemExit(f'{where} {i}: {speaker} {c["name"]} は立ち絵待ち（{c.get("portraitStatus")}）。デモの抜粋では選ばない')
            if speaker not in used:
                used.append(speaker)
            line = {'speaker': speaker, 'text': text, 'source': f'{where}:{i}'}
            for k in ('cg', 'expression', 'pose'):
                if extras.get(k):
                    line[k] = extras[k]
            out.append(line)
        return out

    script = {'note': '自動生成（story/demo/extract.py）。出どころは新しい版（story-rewrite）の台本。手で直さない。',
              'titleCall': prologue.get('titleCall'),
              'prologue': {'bgm': sel['prologue']['bgm'], 'lines': take(prologue['lines'], sel['prologue']['lines'], 'prologue')},
              'steps': [], 'chapters': []}
    for path in sorted((rw / 'story/rewrite').glob('chapter[0-9][0-9].json')):
        d = json.loads(path.read_text())
        script['chapters'].append({'number': d['chapter'], 'name': d['name'], 'titles': {str(s['stage']): s['title'] for s in d['stages']}})
    for st in sel['steps']:
        row = chapters[st['stage']]
        scenes = {}
        for trig, picks in st['scenes'].items():
            if trig not in TRIGGERS:
                raise SystemExit(f'unknown trigger {trig}')
            scenes[trig] = take(row['scenes'][trig], picks, f"{st['stage']}:{trig}")
        script['steps'].append({k: v for k, v in st.items() if k != 'scenes'} | {'title': row['title'], 'scenes': scenes})
    fin = sel['finale']
    script['finale'] = {'stage': fin['stage'], 'bgm': fin['bgm'],
                        'lines': take(chapters[fin['stage']]['scenes'][fin['trigger']], fin['lines'], f"{fin['stage']}:{fin['trigger']}")}
    cast = []
    pdir = HERE / 'portraits'
    pdir.mkdir(exist_ok=True)
    for cid in used:
        if cid in base:
            c = base[cid]
            cast.append({'id': cid, 'name': c['name'], 'portrait': 'base', 'voice': cid})
        else:
            c = extra[cid]
            src = rw / 'story/expansion/portraits' / cid / 'front.rgb'
            if not src.exists() or src.stat().st_size != 51200:
                raise SystemExit(f'{cid}: expansion の立ち絵 {src} が無いか大きさが違う')
            shutil.copyfile(src, pdir / f'{cid}.rgb')
            cast.append({'id': cid, 'name': c['name'], 'portrait': 'expansion', 'voice': 'exp_' + cid})
    script['cast'] = cast
    # 行の鍵（声のファイル名・CoreS3 の表）: <場面の id>_<行>。場面の id は本編と同じ (作戦-1)*8+きっかけ、序章 800・終幕 801
    for i, l in enumerate(script['prologue']['lines']):
        l['key'] = f'800_{i}'
    for i, l in enumerate(script['finale']['lines']):
        l['key'] = f'801_{i}'
    for st in script['steps']:
        for trig, rows in st['scenes'].items():
            for i, l in enumerate(rows):
                l['key'] = f"{(st['stage'] - 1) * 8 + TRIGGERS.index(trig)}_{i}"
    (HERE / 'script.json').write_text(json.dumps(script, ensure_ascii=False, indent=1) + '\n')
    n = len(script['prologue']['lines']) + len(script['finale']['lines']) + sum(len(v) for s in script['steps'] for v in s['scenes'].values())
    print(f'{n} lines, {len(cast)} speakers ({sum(c["portrait"] == "expansion" for c in cast)} expansion portraits)')


if __name__ == '__main__':
    main()
