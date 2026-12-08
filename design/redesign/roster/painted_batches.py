"""Load hand-authored joint masks and motion tracks for production batches."""
import json
import re

from rigs.pack_pixels import pack

ATTACKS = ('beam', 'machinegun', 'sword', 'ram', 'special', 'strongest', 'finisher')


def load_batches(roster):
    records = []
    seen = set()
    for path in sorted((roster / 'batches').glob('*.json')):
        for row in json.loads(path.read_text()):
            key = row['design']['id']
            if not re.fullmatch(r'[a-z\d]+(?:-[a-z\d]+)*', key) or key in seen:
                raise ValueError(f'{path.name}: invalid or duplicate design ID {key!r}')
            names = {part[0] for part in row['cuts']}
            draw_order = row['drawOrder']
            if (len(names) != len(row['cuts']) or len(draw_order) != len(names) + 1
                    or set(draw_order) != names | {'chassis'}):
                raise ValueError(f'{key}: cut parts and draw order disagree')
            if set(row['clips']) != {'move', 'attack', 'special', 'finisher'}:
                raise ValueError(f'{key}: a motion is missing')
            parents = row.get('parents', {})
            if not set(parents) <= names or not set(parents.values()) <= names:
                raise ValueError(f'{key}: unknown linked joint')
            for name in parents:
                lineage = set()
                while name in parents:
                    if name in lineage:
                        raise ValueError(f'{key}: circular joint chain')
                    lineage.add(name)
                    name = parents[name]
            for mode, clip in row['clips'].items():
                spins = clip.get('spins', {})
                if spins and (mode != 'move' or not set(spins) <= set(clip['parts'])
                              or any(not isinstance(turns, int) for turns in spins.values())):
                    raise ValueError(f'{key}/{mode}: invalid continuous rotation')
                if not set(clip['parts']) <= names:
                    raise ValueError(f'{key}/{mode}: a track names an unknown joint')
                if 'body' in clip:
                    stretch, height, ripple = clip['body']
                    if stretch - abs(ripple) <= -1 or height <= -1:
                        raise ValueError(f'{key}/{mode}: inverted body deformation')
                for track in clip['parts'].values():
                    timing = track[2]
                    if len(track) not in (3, 4) or not (0 <= timing < 1 if mode == 'move' else 0 < timing < 1):
                        raise ValueError(f'{key}/{mode}: invalid timing')
            seen.add(key)
            records.append(row)
    return records


def variable(key):
    return 'painted_' + key.replace('-', '_')


def write_parts(roster, row, sprite):
    key = row['design']['id']
    out = roster / 'rigs' / key
    out.mkdir(exist_ok=True)
    cuts = [(name, tuple(pivot), [tuple(point) for point in polygon])
            for name, pivot, polygon in row['cuts']]
    pack(out, key, sprite, cuts, row['drawOrder'], variable(key))


def catalog_additions(roster, units, factions):
    """Append selected paintings as independent units with stock asset fallbacks."""
    base = {unit['key']: unit for unit in units}
    used = {unit['runtimeKey'] for unit in units}
    keys = set(base)
    additions = []
    for row in load_batches(roster):
        binding = row.get('binding', {})
        if 'unitId' not in binding:
            continue
        design = row['design']
        fallback = base[binding['key']]
        faction = factions.index(design['faction'])
        uid = binding['unitId']
        key = faction << 8 | uid
        if (not 128 <= uid <= 255 or key in used or design['id'] in keys
                or fallback['faction'] != design['faction']):
            raise ValueError(f"{design['id']}: invalid independent unit ID")
        used.add(key)
        keys.add(design['id'])
        additions.append(dict(fallback, key=design['id'], name=design['name'], id=uid,
                              runtimeKey=key, locomotion=binding.get('locomotion', fallback['locomotion']),
                              fallbackKey=fallback['key'],
                              fallbackRuntimeKey=fallback['runtimeKey']))
        if 'drill' in row:
            additions[-1]['drill'] = row['drill']
    return additions


def browser_source(roster, catalog):
    """Bind each generated part pack to its canonical combat ID."""
    by_id = {unit['key']: unit for unit in catalog['units'] + catalog.get('additions', [])}
    output = []
    mappings = []
    for row in load_batches(roster):
        key = row['design']['id']
        if 'binding' not in row:
            continue
        binding = row['binding']
        combat_key = key if 'unitId' in binding else binding['key']
        unit = by_id.get(combat_key)
        if not unit or unit['faction'] != row['design']['faction']:
            raise ValueError(f'{key}: invalid combat ID {combat_key}')
        options = {name: value for name, value in binding.items() if name not in ('key', 'unitId', 'locomotion')}
        options['stock'] = ATTACKS.index(unit['primary'])
        config = ', '.join(json.dumps(v) for v in (row['clips'], row['strideHz'], row.get('parents', {})))
        output.append((roster / 'rigs' / key / 'parts.js').read_text())
        mappings.append(f'  [{json.dumps(combat_key)}, '
                        f'{{...paintedKeyframeRig({variable(key)}, {config}), ...{json.dumps(options)}}}],')
    output.append('const paintedBatchRigs = [\n' + '\n'.join(mappings) + '\n];\n')
    return '\n'.join(output)
