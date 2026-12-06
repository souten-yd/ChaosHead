#!/usr/bin/env python3
"""Rewrite the balance numbers and enemy line-ups of runtime/stages.json from a few knot curves.

Stage identity (faction rotation, background, music, fortress, boss unit, boss timing) is kept.
Pipeline: (1) edit KNOTS, run this; (2) build_runtime_catalog.py; (3) `campaign_sim tune 1 24 > tools/stage_tuning.csv`;
(4) run this again with `--params tools/stage_tuning.csv` and rebuild the catalog. Edit KNOTS, run this, then `python3 tools/build_runtime_catalog.py` and `python3 tools/simulate_campaign.py`.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unit_stats

ROOT = Path(__file__).resolve().parents[1]
# stage number -> value, linearly interpolated
KNOTS = {
    'spawnEveryMs': {1: 3200, 25: 2700, 50: 2300, 75: 1900, 100: 1600},
    'baseHp': {1: 700, 25: 1300, 50: 2200, 75: 3400, 100: 5000},
    'income': {1: 16, 100: 20},
    'reward': {1: 55, 100: 115},
    # boss = line-up member at this position (0 = cheapest .. 1 = dearest), lifted by this fraction of the faction roster
    'bossPos': {1: 0.0, 50: 0.5, 100: 1.0},
    'bossLift': {1: 0.0, 100: 0.1},
}


# Stage 1 is the tutorial and must be won by the autopilot with any one-slot change of the starting deck (tests/runtime_core_test.cpp).
STAGE_OVERRIDES = {1: {'spawnEveryMs': 4000, 'baseHp': 600, 'reward': 100}}
# Hand swaps of line-up members between two stages of the same faction (stage a gives `ka`, stage b gives `kb`); every enemy still appears somewhere.
# 36/29: the dear leftover enemy-42 made stage 36 battles last ~105-130 s (the others 40-90 s); swapping it with the cheap enemy-01 brings both stages into range.
LINEUP_SWAPS = [(36, 'enemy-42', 29, 'enemy-01')]
TIER_EXPONENT = 0.6  # < 1: the line-up tier climbs fast early and flattens


def curve(name, n):
    k = sorted(KNOTS[name].items())
    for (a, va), (b, vb) in zip(k, k[1:]):
        if a <= n <= b:
            return va + (vb - va) * (n - a) / (b - a)
    return k[-1][1]


def build_lineups(stages, units, price):
    """8 neighbours (by price) centred on the stage's place in its faction's stage sequence (tiers rise with the campaign, concave so the
    early game is not trivial); then units no stage reached are swapped into the stage with the nearest tier, because
    tools/verify_runtime_assets.py requires every enemy unit to appear in some line-up or as a boss."""
    result = {}
    by_faction = {}
    for st in stages:
        by_faction.setdefault(st['bgmFaction'], []).append(st['id'])
    for faction, ids in by_faction.items():
        pool = sorted((u for u in units if u['faction'] == faction and u['side'] == 'enemy'), key=lambda u: (price[u['key']], u['key']))
        m, count = len(pool), len(ids)
        centers = {}
        lists = {}
        for k, n in enumerate(ids):
            c = (((k + 0.5) / count) ** TIER_EXPONENT) * m
            centers[n] = c
            start = max(0, min(m - 8, int(round(c)) - 4))
            lists[n] = list(range(start, start + 8))
        seen = {}
        for n in ids:
            for i in lists[n]:
                seen[i] = seen.get(i, 0) + 1
        for i in range(m):
            if i in seen:
                continue
            n = min(ids, key=lambda t: abs(centers[t] - i))
            dup = [j for j in lists[n] if seen[j] > 1]
            if not dup:  # fall back to the nearest stage that has a spare duplicate
                for t in sorted(ids, key=lambda t: abs(centers[t] - i)):
                    dup = [j for j in lists[t] if seen[j] > 1]
                    if dup:
                        n = t
                        break
            out = max(dup, key=lambda j: abs(j - centers[n]))
            lists[n][lists[n].index(out)] = i
            seen[out] -= 1
            seen[i] = 1
        for n in ids:
            idx = sorted(lists[n])
            boss = pool[min(m - 1, idx[int(round(curve('bossPos', n) * 7))] + int(round(curve('bossLift', n) * m)))]
            result[n] = ([pool[i]['key'] for i in idx], boss['key'])
    return result


def load_params(path):
    """stage,d,spawnEveryMs,baseHp,... rows written by `campaign_sim tune`"""
    import csv
    return {int(r['stage']): r for r in csv.DictReader(open(path))}


def main():
    args = sys.argv[1:]
    params = load_params(args[args.index('--params') + 1]) if '--params' in args else {}
    prof = json.loads((ROOT / 'preview/combat-profiles.json').read_text())
    units = prof['units']
    rigs = json.loads((ROOT / 'runtime/joints.json').read_text())['units']
    factions = [f['key'] for f in json.loads((ROOT / 'runtime/factions.json').read_text())]
    pos = unit_stats.rank_in_role(units)
    price = {u['key']: unit_stats.stats(u, pos, factions, rigs[u['key']]['kind'])['cost'] for u in units}
    path = ROOT / 'runtime/stages.json'
    data = json.loads(path.read_text())
    lineups = build_lineups(data['stages'], units, price)
    for a, ka, b, kb in LINEUP_SWAPS:
        la, lb = lineups[a][0], lineups[b][0]
        la[la.index(ka)], lb[lb.index(kb)] = kb, ka
    for s in data['stages']:
        n = s['id']
        s['enemyKeys'] = lineups[n][0]
        s['bossKey'] = lineups[n][1]
        s['spawnEveryMs'] = int(round(curve('spawnEveryMs', n)))
        s['baseHp'] = int(round(curve('baseHp', n)))
        s['income'] = int(round(curve('income', n)))
        s['reward'] = int(round(curve('reward', n)))
        if n in params:  # measured calibration replaces the curve for the two pressure knobs
            s['spawnEveryMs'] = int(params[n]['spawnEveryMs'])
            s['baseHp'] = int(params[n]['baseHp'])
    for s in data['stages']:
        s.update(STAGE_OVERRIDES.get(s['id'], {}))
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    print('stages.json rewritten')


if __name__ == '__main__':
    main()
