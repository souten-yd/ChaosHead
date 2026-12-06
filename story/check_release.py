"""Hard checks for the chapters the game ships (see story/release.py).

Released chapters must be playable end to end: every stage has its moments, every speaker has
an actual portrait, every picture reference resolves, and the generated files (campaign.json,
scenes.json, runtime/StoryData.h, game/core.wasm, game/index.html) match the chapter sources.
Unreleased chapters are only checked for broken references, so work in progress never blocks
the build but can never ship broken either.

    python3 story/check_release.py            # exit 1 on any error
    python3 story/check_release.py --sources  # skip generated-file checks (before building)
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import release  # noqa: E402
import cg_catalog  # noqa: E402

ROOT = release.ROOT
TRIGGERS = ['before', 'start', 'important', 'boss', 'victory', 'defeat', 'after', 'retreat']
SHIPPED_TRIGGERS = ('before', 'start', 'important', 'victory', 'defeat', 'after')
STAGE_KEYS = {'stage', 'title', 'objective', 'incident', 'foreshadow', 'scenes'}
OPTION_VALUES = {
    'direction': ['front', 'left', 'right'],
    'expression': ['neutral', 'anger', 'sad', 'smile', 'shock', 'hurt'],
    'pose': ['normal', 'salute', 'command', 'crossed', 'comms', 'hurt'],
    'position': ['left', 'right'],
    'mouth': ['closed', 'half', 'open', 'a', 'i', 'u', 'e', 'o'],
    'eye': ['normal', 'half', 'closed'],
}
FREE_OPTIONS = {'reading', 'duration', 'skippable', 'cg', 'sfx', 'bgm', 'voice', 'background'}
# Stages where CHARON enters as the boss (read from runtime/StoryBoss.h, the C++ that spawns it),
# so a CHARON stage without a regular boss still has its "boss" moment.
def charon_stages(root):
    import re
    text = (root / 'runtime/StoryBoss.h').read_text()
    m = re.search(r'charonEncounter\(uint16_t stage\)\{return ([^;]*);', text)
    return {int(n) for n in re.findall(r'stage==(\d+)', m.group(1))} if m else set()


LONG_LINE = 120  # characters; about three lines in the game's text box at PC width


def load(root, name):
    return json.loads((root / name).read_text())


def check_sources(root=ROOT):
    """Check chapter sources and art references. Returns (errors, warnings, info)."""
    errors, warnings = [], []
    info = release.compute(root)
    shipped = {c['number'] for c in info['chapters'] if c['status'] == 'released'}
    characters = {c['id']: c for c in load(root, 'story/characters.json')}
    stages = load(root, 'runtime/stages.json')['stages']
    galaxy = load(root, 'story/navigation/galaxy.json')
    portraits = load(root, 'story/portrait_manifest.json')['records']
    base = {r['id'] for r in portraits if r['format'] == 'rgba-png' and r['state']['expression'] == 'neutral'
            and (root / 'story' / r['path']).is_file()}
    variants = {(r['id'], r['state']['expression']) for r in portraits if r['format'] == 'rgba-png'}
    cg_paths = {r['path'] for r in cg_catalog.records(root / 'story')
                if r['format'] == 'rgb-png' and (root / 'story' / r['path']).is_file()}
    cg_refs = load(root, 'story/cg_refs.json') if (root / 'story/cg_refs.json').exists() else {}

    charon = charon_stages(root)
    for number, rows in release.chapter_sources(root).items():
        expected = set(release.chapter_stages(number))
        ships = number in shipped
        where = f'chapter{number:02d}.json'
        seen = set()
        for row in rows:
            stage = row.get('stage')
            if stage not in expected:
                errors.append(f'{where}: stage {stage} is outside chapter {number} ({min(expected)}–{max(expected)})')
                continue
            if stage in seen:
                errors.append(f'{where}: stage {stage} appears twice')
            seen.add(stage)
            label = f'作戦{stage:02d}'
            extra = set(row) - STAGE_KEYS
            if extra:
                errors.append(f'{label}: unknown keys {sorted(extra)}')
            for key in ('title', 'objective'):
                if not str(row.get(key, '')).strip():
                    errors.append(f'{label}: missing {key}')
            scenes = row.get('scenes', {})
            for trigger, pairs in scenes.items():
                if trigger not in TRIGGERS:
                    errors.append(f'{label}: unknown moment "{trigger}"')
                    continue
                if not pairs:
                    errors.append(f'{label} {trigger}: empty scene')
                for index, pair in enumerate(pairs):
                    at = f'{label} {trigger}[{index}]'
                    if not isinstance(pair, list) or len(pair) < 2:
                        errors.append(f'{at}: line must be [speaker, text, options?]')
                        continue
                    speaker, text = pair[0], pair[1]
                    if speaker not in characters:
                        errors.append(f'{at}: unknown speaker {speaker}')
                    elif speaker not in base:
                        (errors if ships else warnings).append(f'{at}: {speaker} has no portrait image')
                    if not isinstance(text, str) or not text.strip():
                        errors.append(f'{at}: empty text')
                    elif ships and len(text) > LONG_LINE:
                        warnings.append(f'{at}: long line ({len(text)} chars) may need scrolling on phones')
                    options = pair[2] if len(pair) > 2 else {}
                    if not isinstance(options, dict):
                        errors.append(f'{at}: options must be an object')
                        continue
                    for key, value in options.items():
                        if key in OPTION_VALUES:
                            if value not in OPTION_VALUES[key]:
                                errors.append(f'{at}: {key}="{value}" is not one of {OPTION_VALUES[key]}')
                            elif key == 'expression' and value != 'neutral' and (speaker, value) not in variants:
                                warnings.append(f'{at}: {speaker} has no "{value}" picture; the neutral portrait is shown')
                        elif key not in FREE_OPTIONS:
                            errors.append(f'{at}: unknown option "{key}"')
                    if options.get('cg') and options['cg'] not in cg_paths:
                        errors.append(f'{at}: CG {options["cg"]} is not a registered image')
            if ships:
                for trigger in SHIPPED_TRIGGERS:
                    if not scenes.get(trigger):
                        errors.append(f'{label}: released stage has no "{trigger}" scene')
                boss = bool(stages[stage - 1].get('bossPercent')) or stage in charon
                if boss and not scenes.get('boss'):
                    errors.append(f'{label}: boss stage has no "boss" scene')
                if not boss and scenes.get('boss'):
                    errors.append(f'{label}: "boss" scene on a stage without a boss')
        if ships and seen != expected:
            errors.append(f'{where}: released chapter is missing stages {sorted(expected - seen)}')

    for key, picture in cg_refs.items():
        stage = int(key.split(':')[0])
        if picture not in cg_paths and (stage == 0 or release.chapter_of(stage) in shipped):
            errors.append(f'cg_refs.json {key}: {picture} is missing or unregistered')
    for number in shipped:
        planet_index = galaxy['chapterPlanets'][number - 1]
        planet = galaxy['planets'][planet_index]
        backdrop = 'cg/%03d.png' % planet['cg'] if planet.get('cg') is not None else None
        if backdrop not in cg_paths:
            warnings.append(f'第{number}章: planet {planet["name"]} has no backdrop picture')
    return errors, warnings, info


def check_generated(root=ROOT, info=None):
    """The build outputs must match the chapter sources (catches a forgotten build_all.py)."""
    errors = []
    info = info or release.compute(root)
    shipped = {c['number'] for c in info['chapters'] if c['status'] == 'released'}
    campaign = load(root, 'story/campaign.json')
    scenes = {(s['stage'], s['trigger']): s for s in load(root, 'story/scenes.json')}
    wasm = (root / 'game/core.wasm').read_bytes() if (root / 'game/core.wasm').exists() else b''
    game = (root / 'game/index.html').read_text() if (root / 'game/index.html').exists() else ''
    header = (root / 'runtime/StoryData.h').read_text() if (root / 'runtime/StoryData.h').exists() else ''
    for number, rows in release.chapter_sources(root).items():
        for row in rows:
            stage = row['stage']
            target = campaign[stage - 1]
            for trigger, pairs in row['scenes'].items():
                texts = [p[1] for p in pairs]
                if [l['text'] for l in target['scenes'].get(trigger, [])] != texts:
                    errors.append(f'作戦{stage:02d} {trigger}: campaign.json is stale (run story/build_all.py)')
                    continue
                compiled = scenes.get((stage, trigger))
                if not compiled or [l['text'] for l in compiled['lines']] != texts:
                    errors.append(f'作戦{stage:02d} {trigger}: scenes.json is stale (run story/build_all.py)')
                    continue
                if number in shipped:
                    last = json.dumps(texts[-1], ensure_ascii=False)
                    if last not in header:
                        errors.append(f'作戦{stage:02d} {trigger}: runtime/StoryData.h is stale')
                    elif wasm and texts[-1].encode() not in wasm:
                        errors.append(f'作戦{stage:02d} {trigger}: game/core.wasm is stale (rebuild WebAssembly)')
                    elif game and json.dumps(texts[-1], ensure_ascii=False).replace('<', '\\u003c') not in game:
                        errors.append(f'作戦{stage:02d} {trigger}: game/index.html is stale (run tools/build_browser_game.py)')
    table = root / 'runtime/StoryRelease.h'
    if (root / 'runtime/StoryData.h').exists() and (not table.exists() or table.read_text() != release.header(info, root)):
        errors.append('runtime/StoryRelease.h is stale (run story/build_story.py; CoreS3 and WebAssembly read it)')
    marker = 'window.ChaosStoryRelease='
    if game:
        start = game.find(marker)
        if start < 0:
            errors.append('game/index.html has no release table (run tools/build_browser_game.py)')
        else:
            body = game[start + len(marker):game.index(';\n', start)]
            if json.loads(body) != info:
                errors.append('game/index.html release table is stale (run tools/build_browser_game.py)')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--sources', action='store_true', help='only check sources, not build outputs')
    parser.add_argument('--quiet', action='store_true', help='do not list warnings')
    args = parser.parse_args()
    errors, warnings, info = check_sources()
    if not args.sources:
        errors += check_generated(info=info)
    for c in info['chapters']:
        print(f"第{c['number']:>2}章 {c['name']:<10} 作戦{c['first']:02d}–{c['last']:02d} {c['planet'] or '-':<10} {c['status']}")
    if not args.quiet:
        for w in warnings:
            print('warning:', w)
    for e in errors:
        print('ERROR:', e)
    print(f"released through stage {info['releasedThrough']}; {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
