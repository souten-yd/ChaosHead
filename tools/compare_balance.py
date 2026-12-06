#!/usr/bin/env python3
"""Per-stage before/after table of two simulate_campaign.py runs: python3 tools/compare_balance.py <before-dir> <after-dir> <out.csv> [<before-dir-with-top3>]
Columns: first-try win rate, mean/max attempts, mean seconds of won battles, mean own-base HP% left in the won battle, mean upgrade steps at the win,
and the three player units deployed most often in the won battles (unit id:deployments summed over seeds)."""
import csv, sys
from collections import Counter, defaultdict
from pathlib import Path


def load(d):
    d = Path(d)
    prog = {int(r['stage']): r for r in csv.DictReader(open(d / 'campaign_progress.csv'))}
    st = defaultdict(list)
    for r in csv.DictReader(open(d / 'campaign_stages.csv')):
        if r['cleared'] == '1':
            st[int(r['stage'])].append(float(r['ownHpPct']))
    top = defaultdict(Counter)
    tp = d / 'campaign_battles.csv'
    for r in csv.DictReader(open(tp)):
        if r['won'] == '1' and r.get('top3'):
            for part in r['top3'].split('|'):
                k, n = part.split(':')
                top[int(r['stage'])][k] += int(n)
    return prog, st, top


def main():
    b, a, out = sys.argv[1:4]
    bt = sys.argv[4] if len(sys.argv) > 4 else b
    pb, hb, _ = load(b)
    pa, ha, ta = load(a)
    _, _, tb = load(bt)
    rows = []
    for n in range(1, 101):
        row = {'stage': n}
        for tag, p, h, t in (('before', pb, hb, tb), ('after', pa, ha, ta)):
            r = p[n]
            row.update({tag + '_first_try_win': r['first_try_win_rate'], tag + '_mean_attempts': r['mean_attempts'], tag + '_max_attempts': r['max_attempts'],
                        tag + '_won_battle_s': r['mean_battle_s'], tag + '_hp_left_pct': round(sum(h[n]) / len(h[n]), 1) if h[n] else '',
                        tag + '_upgrade_steps': r['mean_level_at_win'], tag + '_top3_units': ' '.join('%s:%d' % kv for kv in t[n].most_common(3))})
        rows.append(row)
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    main()
