"""v1 の manifest と v2 の manifest から、ゲームへ埋め込む「v2 の合成 catalog」を作る。
v2 に無い音は v1 のまま。v2 manifest が無ければ None（ゲームは常に v1）。"""
import copy, json
from pathlib import Path

def load_v2(path):
    p = Path(path)
    return json.loads(p.read_text()) if p.is_file() else None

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
    for kind in ('sfx', 'cues'):
        idx = {e['key']: e for e in cat[kind]}
        for s in v2.get(kind, []):
            if s['key'] in idx:
                idx[s['key']].update(ogg=s['ogg'], duration=s['duration'])
            else:  # v2 で足した音（物語専用など）も key で鳴らせるようにする
                cat[kind].append({'key': s['key'], 'name': s.get('note') or s['key'], 'ogg': s['ogg'], 'duration': s['duration'], 'loop': False})
    cat['scenes'] = {t['scene']: {'key': t['key'], 'name': t.get('sceneName', t['scene']), 'ogg': t['ogg'], 'duration': t['duration'], 'loop': t.get('loop', True), 'group': t.get('group')} for t in v2.get('bgm', [])}
    cat['voices'] = v2.get('voices')
    return cat
