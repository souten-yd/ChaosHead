"""Paint v2 enemy fortress source art with the local Media Forge (127.0.0.1:9130, FLUX.2 klein 4B).

    python3 tools/added/fortress_v2/generate.py enemy-iron --seeds 11 12 13 14 [--with-refs]

Only the local Media Forge on this machine is called (no external image service, no model download).
Writes candidates to assets/added/enemy-fortresses/v2/<faction>/candidates/<seed>[-ref].png with a
provenance JSON next to each.  Picking one is a human/Claude decision: copy it to source.png.
Reference images (--with-refs): the matching allied fortress cell (art style) and a sheet of the
faction's own unit sprites (design language), imported into Media Forge as source assets.
"""
import argparse, io, json, time, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
API = 'http://127.0.0.1:9130/api/v1'
OUT = ROOT / 'assets/added/enemy-fortresses/v2'
CFG = json.loads((Path(__file__).with_name('prompts.json')).read_text())


def call(method, path, body=None, ctype='application/json'):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method, headers={'Content-Type': ctype})
    with urllib.request.urlopen(req, timeout=600) as r:
        raw = r.read()
    return json.loads(raw) if r.headers.get_content_type() == 'application/json' else raw


def png_bytes(image):
    buf = io.BytesIO(); image.save(buf, 'PNG'); return buf.getvalue()


def references(faction):
    from refs import style_reference, sprite_sheet
    ids = []
    for image in (style_reference(CFG['factions'][faction]['style_ref_cell']), sprite_sheet(faction, CFG['factions'][faction]['sprite_ids'])):
        ids.append(call('POST', '/assets/import?purpose=source', png_bytes(image), 'image/png')['id'])
    return ids


def run(faction, seed, refs=None):
    f = CFG['factions'][faction]
    intent = f"{f['subject']}. {CFG['common']}"
    request = {'operation': 'image.edit' if refs else 'image.generate', 'intent': intent,
               'constraints': {'width': 1024, 'height': 512, 'seed': seed}, 'output': {'format': 'png', 'count': 1}}
    if refs:
        request['inputs'] = [{'asset_id': a} for a in refs]
        request['constraints']['edit_mode'] = 'multi_reference'
    job = call('POST', '/jobs', request)
    jid = job.get('id') or job.get('job_id')
    while True:
        job = call('GET', f'/jobs/{jid}')
        if job.get('status') in ('succeeded', 'completed', 'failed', 'canceled', 'cancelled'):
            break
        time.sleep(5)
    if job.get('status') not in ('succeeded', 'completed'):
        raise SystemExit(f'{faction} seed {seed}: job {jid} {job.get("status")} {job.get("error")}')
    assets = (job.get('result') or {}).get('asset_ids') or job.get('asset_ids') or [(job.get('result') or {}).get('asset_id')]
    raw = call('GET', f'/assets/{assets[0]}/content')
    folder = OUT / faction / 'candidates'; folder.mkdir(parents=True, exist_ok=True)
    name = f'{seed}{"-ref" if refs else ""}'
    (folder / f'{name}.png').write_bytes(raw)
    (folder / f'{name}.json').write_text(json.dumps({'author': 'claude-added', 'tool': 'Media Forge (local)', 'job_id': jid,
        'asset_id': assets[0], 'request': request, 'model': job.get('model_id') or (job.get('result') or {}).get('model_id')}, ensure_ascii=False, indent=2) + '\n')
    print('wrote', folder / f'{name}.png')


def main():
    p = argparse.ArgumentParser(); p.add_argument('faction'); p.add_argument('--seeds', type=int, nargs='+', default=[11, 12, 13, 14])
    p.add_argument('--with-refs', action='store_true'); a = p.parse_args()
    refs = references(a.faction) if a.with_refs else None
    for seed in a.seeds:
        run(a.faction, seed, refs)


if __name__ == '__main__':
    main()
