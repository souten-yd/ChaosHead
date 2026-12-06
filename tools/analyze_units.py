#!/usr/bin/env python3
"""Analyse the unit-arena CSV (500 units x 6 situations): group means, spread, dominated units, cost efficiency.

  python3 tools/analyze_units.py evidence/balance/<tag>/unit_arena.csv [--write evidence/balance/<tag>]
"""
import argparse, csv, json, statistics as st
from collections import defaultdict
from pathlib import Path

SC = ["swarm", "heavy", "melee", "ranged", "mixed", "fast"]
ATT = ["beam", "machinegun", "sword", "ram", "special", "strongest", "finisher"]
LOC = ["biped", "quadruped", "fly", "hover", "tracks", "serpent"]


def load(p):
    out = []
    for r in csv.DictReader(open(p)):
        for k in r:
            r[k] = float(r[k])
        r["score"] = {s: r[s] for s in SC}
        r["avg"] = sum(r[s] for s in SC) / len(SC)
        out.append(r)
    return out


def table(rows, keyf, names=None):
    g = defaultdict(list)
    for r in rows:
        g[keyf(r)].append(r)
    res = {}
    for k, v in sorted(g.items()):
        res[str(names[int(k)] if names and isinstance(k, (int, float)) else k)] = dict(n=len(v), **{s: round(st.mean(x[s] for x in v), 3) for s in SC}, avg=round(st.mean(x["avg"] for x in v), 3))
    return res


def analyse(rows, margin=0.15):
    res = {}
    for side, name in ((0, "allies"), (1, "enemies")):
        rs = [r for r in rows if r["side"] == side]
        dom = []
        for r in rs:
            for o in rs:
                if o is r or o["cost"] > r["cost"]:
                    continue
                if all(o[s] >= r[s] + margin for s in SC):
                    dom.append((int(r["key"]), int(o["key"])))
                    break
        best = defaultdict(int)  # situations in which a unit is within 0.05 of that situation's best
        for s in SC:
            top = max(r[s] for r in rs)
            for r in rs:
                if r[s] >= top - 0.05:
                    best[int(r["key"])] += 1
        useless = [int(r["key"]) for r in rs if int(r["key"]) not in best]
        # fraction of units that are top-quartile (by that situation) in at least one situation
        q = {}
        for s in SC:
            v = sorted(r[s] for r in rs)
            q[s] = v[int(len(v) * 0.75)]
        niche = sum(1 for r in rs if any(r[s] >= q[s] for s in SC))
        res[name] = dict(
            units=len(rs), avg_mean=round(st.mean(r["avg"] for r in rs), 3), avg_stdev=round(st.pstdev([r["avg"] for r in rs]), 3),
            avg_min=round(min(r["avg"] for r in rs), 3), avg_max=round(max(r["avg"] for r in rs), 3),
            per_situation_stdev={s: round(st.pstdev([r[s] for r in rs]), 3) for s in SC},
            dominated_units=len(dom), dominated_examples=dom[:12],
            units_in_top_quartile_of_some_situation=niche,
            winners_by_situation={s: sorted(rs, key=lambda r: -r[s])[0]["key"] for s in SC},
            by_attack=table(rs, lambda r: int(r["attack"]), ATT), by_family=table(rs, lambda r: int(r["family"])),
            by_locomotion=table(rs, lambda r: int(r["locomotion"]), LOC),
            by_faction=table(rs, lambda r: int(r["faction"])),
        )
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--write")
    a = ap.parse_args()
    res = analyse(load(a.csv))
    txt = json.dumps(res, ensure_ascii=False, indent=1)
    if a.write:
        (Path(a.write) / "unit_analysis.json").write_text(txt + "\n")
    for name, v in res.items():
        print(name, {k: v[k] for k in ("units", "avg_mean", "avg_stdev", "avg_min", "avg_max", "dominated_units", "units_in_top_quartile_of_some_situation")})
        print(" per-situation stdev", v["per_situation_stdev"])
        for grp in ("by_attack", "by_family", "by_locomotion"):
            print(" ", grp)
            for k, x in v[grp].items():
                print("   ", k.ljust(11), x["n"], *[("%+.2f" % x[s]) for s in SC], "avg %+.2f" % x["avg"])
