"""v1 の manifest と v2 の manifest から、ゲームへ埋め込む「v2 の合成 catalog」を作る。
v2 に無い音は v1 のまま。v2 manifest が無ければ None（ゲームは常に v1）。"""
import copy, json
from pathlib import Path

def load_v2(path):
    """v2 の manifest を読む。同じフォルダに sfx_pick.json（効果音の key ごとの選択）があれば添える"""
    p = Path(path)
    if not p.is_file():
        return None
    v2 = json.loads(p.read_text())
    pick = p.parent / 'sfx_pick.json'
    if pick.is_file():
        v2['sfxPick'] = json.loads(pick.read_text()).get('pick', {})
    return v2

def compose(v1, v2):
    if not v2:
        return None
    cat = copy.deepcopy(v1)
    cat['version'] = 2
    cat['author'] = v2.get('author')
    for t in v2.get('bgm', []):
        for m in t.get('maps', []):
            faction, _, role = m.partition('/')
            for e in cat['bgm']:
                if e['faction'] == faction and e['role'] == role:
                    e.update(key=t['key'], ogg=t['ogg'], duration=t['duration'], loop=t.get('loop', True), name=t.get('sceneName') or e['name'])
    # 効果音は key ごとに選ぶ: stable_audio を選んだ key は sfxAlt（sfx_sa/）の音を既定にする。選択が無ければ手元の合成
    alt = {s['key']: s for s in v2.get('sfxAlt', [])}
    pick = v2.get('sfxPick') or {}
    chosen = {'sfx': [dict(s, **{k: alt[s['key']][k] for k in ('ogg', 'duration')}, source='stable_audio') if pick.get(s['key']) == 'stable_audio' and s['key'] in alt and not alt[s['key']].get('clipped') else dict(s, source='synth') for s in v2.get('sfx', [])],
              'cues': v2.get('cues', [])}
    for kind in ('sfx', 'cues'):
        idx = {e['key']: e for e in cat[kind]}
        for s in chosen[kind]:
            if s['key'] in idx:
                idx[s['key']].update(ogg=s['ogg'], duration=s['duration'])
            else:  # v2 で足した音（物語専用など）も key で鳴らせるようにする
                cat[kind].append({'key': s['key'], 'name': s.get('note') or s['key'], 'ogg': s['ogg'], 'duration': s['duration'], 'loop': False})
    cat['scenes'] = {t['scene']: {'key': t['key'], 'name': t.get('sceneName', t['scene']), 'ogg': t['ogg'], 'duration': t['duration'], 'loop': t.get('loop', True), 'group': t.get('group')} for t in v2.get('bgm', [])}
    cat['voices'] = v2.get('voices')
    return cat
