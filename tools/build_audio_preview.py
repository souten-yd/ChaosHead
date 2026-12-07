"""Build preview/audio.html, the Sound Lab.

The page plays what the game plays: the v2 catalog by default (tools/audio_v2/catalog.py composes it from
assets/audio/manifest.json, assets/audio/v2/manifest.json and the effect choices in sfx_pick.json), the old v1
set behind a switch. It also lists the scene music of the story (the cue table of the script the game builds,
story/release.py) and, for each effect, the source that was not chosen. Nothing plays until a button is pressed.
"""
from pathlib import Path
import argparse, json, sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / 'audio_v2'))
sys.path.insert(0, str(root / 'story'))
import catalog as audio_catalog
import lab_bundle
import release

ap = argparse.ArgumentParser()
ap.add_argument('--audio-v2', default=str(root / 'assets/audio/v2/manifest.json'), help='v2 audio manifest (absent file = v1 only)')
ap.add_argument('--out', default=str(root / 'preview/audio.html'))
args = ap.parse_args()

manifest = json.loads((root / 'assets/audio/manifest.json').read_text())
v2 = audio_catalog.load_v2(args.audio_v2)
composed = audio_catalog.compose(manifest, v2)


def slim(entry, keys):
    return {k: entry[k] for k in keys if k in entry}


# v1: only what the page shows and the player needs (the score recipe and checksums stay in the manifest)
v1 = dict(themes=[slim(t, ('key', 'name', 'title', 'color', 'description')) for t in manifest['themes']],
          bgm=[dict(slim(t, ('key', 'faction', 'role', 'name', 'ogg', 'duration', 'loop')), bpm=t['score']['bpm']) for t in manifest['bgm']],
          sfx=[slim(s, ('key', 'name', 'ogg', 'duration', 'loop')) for s in manifest['sfx']],
          cues=[slim(s, ('key', 'name', 'ogg', 'duration', 'loop', 'chargeSeconds', 'impactSeconds')) for s in manifest['cues']])
new = None
if composed:
    names = {s['key']: s['name'] for s in manifest['sfx']}
    alt = {s['key']: s for s in v2.get('sfxAlt', [])}
    pick = v2.get('sfxPick') or {}
    effects = []
    for s in v2.get('sfx', []):
        other = alt.get(s['key'])
        # the same rule as tools/audio_v2/catalog.py: Stable Audio only when chosen and not clipped
        chosen = 'stable_audio' if pick.get(s['key']) == 'stable_audio' and other and not other.get('clipped') else 'synth'
        effects.append(dict(key=s['key'], name=names.get(s['key']) or s.get('note') or s['key'], note=s.get('note'), category=s.get('category'), chosen=chosen,
                            synth=slim(s, ('ogg', 'duration')), stableAudio=slim(other, ('ogg', 'duration', 'clipped')) if other else None))
    voices = v2.get('voices') or {}
    pick_file = Path(args.audio_v2).parent / 'sfx_pick.json'
    new = dict(catalog=dict(themes=v1['themes'], bgm=[slim(t, ('key', 'faction', 'role', 'name', 'ogg', 'duration', 'loop')) for t in composed['bgm']],
                            sfx=[slim(s, ('key', 'name', 'ogg', 'duration', 'loop')) for s in composed['sfx']],
                            cues=[slim(s, ('key', 'name', 'ogg', 'duration', 'loop')) for s in composed['cues']], scenes=composed['scenes']),
               scenes=[slim(t, ('key', 'scene', 'sceneName', 'group', 'ogg', 'duration', 'loop', 'bpm', 'maps')) for t in v2.get('bgm', [])],
               effects=effects, picked=json.loads(pick_file.read_text()).get('decided') if pick_file.is_file() else None,
               voices=[slim(l, ('key', 'speaker', 'text', 'ogg', 'duration', 'needsReview')) for l in voices.get('lines', [])])

# scene music of the story: the cue table of the script the game is built from, with where each scene sits
script = release.script_name()
cue_file = release.script_dir(root) / 'audio_cues.json'
cues = json.loads(cue_file.read_text()) if cue_file.is_file() else {}
scenes = {str(s['id']): s for s in json.loads((root / 'story/scenes.json').read_text())}
story = []
for scene_id, cue in sorted(cues.items(), key=lambda item: int(item[0])):
    scene = scenes.get(scene_id)
    story.append(dict(id=int(scene_id), stage=scene['stage'] if scene else None, trigger=scene['trigger'] if scene else None,
                      line=scene['lines'][0]['text'][:60] if scene and scene.get('lines') else None, bgm=cue.get('bgm'), sfx=cue.get('sfx')))

fortresses = json.loads((root / 'assets/fortresses/manifest.json').read_text())
fortresses = [dict(name=f['name'], sheet=lab_bundle.webp_sheet(root / 'assets/fortresses' / f['sheet'])) for f in fortresses]
compact = dict(ensure_ascii=False, separators=(',', ':'))
data = ('const AUDIO=' + json.dumps(v1, **compact) + ';\nconst AUDIO_NEW=' + json.dumps(new, **compact) +
        ';\nconst STORY_CUES=' + json.dumps(dict(script=script, file=cue_file.relative_to(root).as_posix(), scenes=story), **compact) +
        ';\nconst FORTRESSES=' + json.dumps(fortresses, **compact) + ';').replace('</', '<\\/')
html = ((root / 'preview/audio/template.html').read_text().replace('/*__LAB_THEME__*/', lab_bundle.theme(root)).replace('/*__LAB_NAV__*/', lab_bundle.nav('audio.html'))
        .replace('/*__AUDIO_DATA__*/', data).replace('/*__AUDIO_APP__*/', (root / 'preview/audio/app.js').read_text()))
Path(args.out).write_text(html)
print('Built audio preview:', len(new['scenes']) if new else 0, 'v2 tracks,', len(new['effects']) if new else 0, 'v2 effects /', len(v1['bgm']), 'v1 loops,', len(v1['sfx']), 'v1 effects,',
      len(v1['cues']), 'cinematic cues,', len(story), 'story cues;', format(Path(args.out).stat().st_size, ','), 'bytes')
