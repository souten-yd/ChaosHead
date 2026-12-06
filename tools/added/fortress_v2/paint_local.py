"""Paint v2 sources with FLUX.2 klein 4B run directly (diffusers, ROCm, bf16) when Media Forge's
host-managed lease is not available.  Weights: the copy already on this machine (read-only, offline).

    FLUX2_KLEIN_WEIGHTS=<local snapshot dir> HF_HUB_OFFLINE=1 <venv>/bin/python tools/added/fortress_v2/paint_local.py enemy-iron --seeds 11 12 13 14 [--refs] [--size 1408x704]

Refuses to start unless the GPU has at least --need GB free (the GPU is shared with other work).
Candidates: assets/added/enemy-fortresses/v2/<faction>/candidates/<seed>[-ref].png + .json provenance.
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CFG = json.loads(Path(__file__).with_name('prompts.json').read_text())
MODEL = 'black-forest-labs/FLUX.2-klein-4B'
WEIGHTS = os.environ.get('FLUX2_KLEIN_WEIGHTS', MODEL)  # a local snapshot folder of the weights (offline), else the Hub id


def free_gb():
    out = subprocess.run(['rocm-smi', '--showmeminfo', 'vram', '--json'], capture_output=True, text=True).stdout
    card = json.loads(out)['card0']
    total = int(card['VRAM Total Memory (B)']); used = int(card['VRAM Total Used Memory (B)'])
    return (total - used) / 2**30


def main():
    p = argparse.ArgumentParser(); p.add_argument('faction'); p.add_argument('--seeds', type=int, nargs='+', default=[11, 12, 13, 14])
    p.add_argument('--refs', action='store_true'); p.add_argument('--size', default='1408x704'); p.add_argument('--need', type=float, default=12)
    p.add_argument('--steps', type=int, default=4); a = p.parse_args()
    if free_gb() < a.need:
        raise SystemExit(f'GPU busy: {free_gb():.1f} GB free < {a.need} GB needed; not starting')
    import torch
    from diffusers import Flux2KleinPipeline
    sys.path.insert(0, str(Path(__file__).parent)); import refs
    w, h = map(int, a.size.split('x'))
    pipe = Flux2KleinPipeline.from_pretrained(WEIGHTS, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()  # one model on the GPU at a time: the GPU is shared
    f = CFG['factions'][a.faction]
    prompt = f"{f['subject']}. {CFG['common_creature'] if a.faction == 'wildlife' else CFG['common']}"
    images = [refs.style_reference(f['style_ref_cell']), refs.sprite_sheet(a.faction, f['sprite_ids'])] if a.refs else None
    folder = ROOT / 'assets/added/enemy-fortresses/v2' / a.faction / 'candidates'; folder.mkdir(parents=True, exist_ok=True)
    for seed in a.seeds:
        t = time.time()
        kw = dict(prompt=prompt, width=w, height=h, num_inference_steps=a.steps, generator=torch.Generator('cuda').manual_seed(seed))
        if images:
            kw['image'] = images
        img = pipe(**kw).images[0]
        name = f'{seed}{"-ref" if images else ""}'
        img.save(folder / f'{name}.png')
        (folder / f'{name}.json').write_text(json.dumps({'author': 'claude-added', 'tool': 'diffusers Flux2KleinPipeline (local, ROCm bf16)', 'model': MODEL,
            'license': 'Apache-2.0 (model card LICENSE.md)', 'seed': seed, 'size': [w, h], 'steps': a.steps, 'references': bool(images), 'prompt': prompt,
            'seconds': round(time.time() - t, 1)}, ensure_ascii=False, indent=2) + '\n')
        print('wrote', name, round(time.time() - t, 1), 's', flush=True)


if __name__ == '__main__':
    main()
