#!/usr/bin/env python3
"""ブラウザ版の 20 分デモ（game/demo.html）のデータ story/demo/bundle.js を組む。

    python3 story/demo/build_browser_demo.py

入力: story/demo/script.json（台詞・章・人物）、runtime/demo/DemoData.h と同じ元（曲の選び方は build_demo.py を import して共有）、
      .runtime/demo-audio/{bgm,voice}（あれば。無い物は鳴らさない）、story/portraits・story/demo/portraits（立ち絵）
出力: story/demo/bundle.js  window.ChaosDemoData（会話の画面 story/dialogue_ui.js が読む形＋デモの題・曲・声の一覧）
      story/demo/portraits/<id>.png  expansion の人物の立ち絵（無ければ rewrite の expansion から写す。足すだけ）

デモの流れと戦闘の尺は書かない（runtime/Demo.h を game/core-demo.wasm で呼ぶ）。ここは表示用の素材の一覧だけ。
"""
import os
import json, shutil, sys, wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import build_demo as bd  # noqa: E402  曲の選び方（BATTLE・BOSS）と定数を共有する

AUDIO = ROOT / '.runtime/demo-audio'
EXPANSION_SRC = Path(os.environ.get('CHAOS_REWRITE', '../rewrite')) / 'story/expansion/portraits'  # story-rewrite の checkout（PNG が無いときだけ読む）


def wav_ms(path):
    with wave.open(str(path)) as w:
        return int(w.getnframes() * 1000 / w.getframerate())


def pick_bgm(*names):
    for n in names:
        if n and (AUDIO / 'bgm' / f'{n}.wav').exists():
            return n
    return ''


def lines_of(rows, scene_id):
    out, slots, previous = [], [None, None], 1
    for i, l in enumerate(rows):
        sp = l['speaker']
        slot = slots.index(sp) if sp in slots else 1 - previous  # build_demo.py と同じ左右の決め方
        slots[slot] = sp
        previous = slot
        row = {'speaker': sp, 'text': l['text'], 'expression': l.get('expression', 'neutral'), 'position': 'right' if slot else 'left',
               'skippable': True, 'voice': f"{scene_id}_{i}"}
        if l.get('cg'):
            row['cg'] = l['cg']
        out.append(row)
    return out


def main():
    script = json.loads((HERE / 'script.json').read_text())
    stages = {s['id']: s for s in json.loads((ROOT / 'runtime/stages.json').read_text())['stages']}
    scenes = [{'id': 800, 'stage': 0, 'trigger': 'opening', 'status': 'demo', 'lines': lines_of(script['prologue']['lines'], 800)}]
    for st in script['steps']:
        for trig, rows in st['scenes'].items():
            sid = (st['stage'] - 1) * 8 + bd.TRIGGERS.index(trig)
            scenes.append({'id': sid, 'stage': st['stage'], 'trigger': trig, 'status': 'demo', 'lines': lines_of(rows, sid)})
    scenes.append({'id': 801, 'stage': script['finale']['stage'], 'trigger': 'after', 'status': 'demo', 'lines': lines_of(script['finale']['lines'], 801)})

    portraits, cgs = {}, {}
    (HERE / 'portraits').mkdir(exist_ok=True)
    for c in script['cast']:
        if c['portrait'] == 'base':
            portraits[c['id']] = f"../story/portraits/{c['id']}/front.png"
        else:
            dst = HERE / 'portraits' / f"{c['id']}.png"
            if not dst.exists():
                shutil.copyfile(EXPANSION_SRC / c['id'] / 'front.png', dst)
            portraits[c['id']] = f"../story/demo/portraits/{c['id']}.png"
    for sc in scenes:
        for l in sc['lines']:
            if l.get('cg') and (ROOT / 'story' / l['cg']).exists():
                cgs[l['cg']] = '../story/' + l['cg']
            elif l.get('cg'):
                del l['cg']

    campaign = [{'chapter': '', 'title': ''} for _ in range(100)]
    for ch in script['chapters']:
        for k, t in ch['titles'].items():
            campaign[int(k) - 1] = {'chapter': ch['name'], 'title': t}
    steps = []
    for st in script['steps']:
        faction = stages[st['stage']]['bgmFaction']
        steps.append({'stage': st['stage'], 'title': st['title'], 'chapter': (st['stage'] - 1) // 10 + 1,
                      'bgm': pick_bgm(*bd.BATTLE.get(faction, []), 'hangar'), 'boss': pick_bgm(bd.BOSS.get(faction), *bd.BATTLE.get(faction, []), 'hangar')})
    tc = script.get('titleCall') or {}
    voices = {p.stem: wav_ms(p) for p in sorted((AUDIO / 'voice').glob('*.wav'))} if (AUDIO / 'voice').exists() else {}
    data = {
        'titleCall': tc,
        'characters': [{'id': c['id'], 'name': c['name'], 'faction': 0} for c in script['cast']],
        'scenes': scenes, 'portraits': portraits, 'cgs': cgs, 'campaign': campaign,
        'steps': steps, 'chapters': [{'number': c['number'], 'name': c['name']} for c in script['chapters']],
        # wasm の表（runtime/demo/DemoData.h）が空・古いときの代わり。wasm が答えればそちらを使う
        'bgm': {'titleCall': pick_bgm('title_call', 'title'), 'title': pick_bgm('title', 'hangar'), 'prologue': pick_bgm(script['prologue']['bgm'], 'prologue'),
                'finale': pick_bgm(script['finale']['bgm'], 'chapter_end', 'hangar')},
        'bgmBase': '../.runtime/demo-audio/bgm/', 'voiceBase': '../.runtime/demo-audio/voice/', 'voices': voices,
    }
    (HERE / 'bundle.js').write_text('window.ChaosDemoData=' + json.dumps(data, ensure_ascii=False) + ';\n')
    print(json.dumps({'scenes': len(scenes), 'lines': sum(len(s['lines']) for s in scenes), 'voices': len(voices), 'cgs': len(cgs), 'portraits': len(portraits),
                      'bgm': data['bgm'], 'step_bgm': [(s['bgm'], s['boss']) for s in steps]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
