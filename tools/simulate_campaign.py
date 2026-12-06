#!/usr/bin/env python3
"""Campaign balance simulator driver.

Builds tools/sim/campaign_sim.cpp (native, includes runtime/*.h unchanged), runs every seed in parallel
(nice 10, <= 8 processes) and writes CSV + JSON under evidence/balance/<tag>/.

  python3 tools/simulate_campaign.py --tag after --seeds 1 2 3 4 5
  python3 tools/simulate_campaign.py --arena           # unit arena only (500 units x 6 situations)

Outputs
  campaign_battles.csv   every battle of every campaign run (seed, stage, attempt, stats...)
  campaign_stages.csv    per seed x stage: attempts, first-try win, upgrade level / credits at the win, winning-battle stats
  campaign_progress.csv  per stage across seeds: first-try win rate, mean attempts, level needed, battle time, cleared seeds
  ladder.csv             stage x upgrade-steps win rate (fresh default deck + first N purchases of the fixed policy, free)
  summary.json           headline numbers (stuck stages, clear rate, run time)
"""
import argparse, csv, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LADDER_STEPS = [0, 5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 103]
TMP = Path(os.environ.get("TMPDIR", "/tmp")) / "chaoshead-sim"


def build(src, name):
    TMP.mkdir(parents=True, exist_ok=True)
    exe = TMP / name
    deps = [src] + sorted((ROOT / "runtime").glob("*.h")) + sorted((ROOT / "runtime/generated").glob("*.h"))
    if not exe.exists() or exe.stat().st_mtime < max(p.stat().st_mtime for p in deps):
        subprocess.run(["g++", "-std=c++17", "-O2", str(src), "-o", str(exe)], check=True)
    return exe


def run(cmd):
    return subprocess.run(["nice", "-n", "10", *map(str, cmd)], check=True, capture_output=True, text=True).stdout


def rows(text):
    return list(csv.DictReader(text.strip().splitlines()))


def write_csv(path, data, fields=None):
    fields = fields or list(data[0].keys())
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(data)


def num(v):
    return float(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="current")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    ap.add_argument("--max-losses", type=int, default=10, help="consecutive losses on one stage that count as stuck")
    ap.add_argument("--arena", action="store_true", help="only run the unit arena (writes unit_arena.csv)")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    out = ROOT / "evidence/balance" / a.tag
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if a.arena:
        exe = build(ROOT / "tools/sim/unit_arena.cpp", "unit_arena")
        (out / "unit_arena.csv").write_text(run([exe, "units"]))
        (out / "weapon_arena.csv").write_text(run([exe, "weapons"]))
        print("arena done in %.1fs" % (time.time() - t0))
        return
    exe = build(ROOT / "tools/sim/campaign_sim.cpp", "campaign_sim")
    with ThreadPoolExecutor(a.jobs) as ex:
        camp = list(ex.map(lambda s: rows(run([exe, "campaign", s, a.max_losses])), a.seeds))
        lad = list(ex.map(lambda s: rows(run([exe, "ladder", s, 1, 100, *LADDER_STEPS])), a.seeds))
    battles = [r for c in camp for r in c]
    write_csv(out / "campaign_battles.csv", battles)
    # per seed x stage
    stage_rows, progress = [], {}
    for s, c in zip(a.seeds, camp):
        by = {}
        for r in c:
            by.setdefault(int(r["stage"]), []).append(r)
        for st, rs in sorted(by.items()):
            last = rs[-1]
            won = last["won"] == "1"
            row = dict(seed=s, stage=st, attempts=len(rs), first_try_win=int(rs[0]["won"]), cleared=int(won),
                       level_at_attempt=last["ladder"], credits_before=last["credits"], base=last["base"], weapon=last["weapon"],
                       armor=last["armor"], frame=last["frame"], tech=last["tech"])
            for k in ("ms", "ownHpPct", "enemyHpPct", "reward", "salvage", "deployed", "lost", "kills", "bossKills", "spentEnergy", "earnedEnergy",
                      "boosts", "abilities", "blockedEnemySpawns", "blockedDeploys", "whiffs", "retargets", "peakUnits"):
                row[k] = last[k]
            row["salvage_all_attempts"] = sum(int(x["salvage"]) for x in rs)
            row["timeouts"] = sum(int(x["timeout"]) for x in rs)
            stage_rows.append(row)
            progress.setdefault(st, []).append(row)
    write_csv(out / "campaign_stages.csv", stage_rows)
    prog = []
    ladder_by = {}
    for ls in lad:
        for r in ls:
            ladder_by.setdefault((int(r["stage"]), int(r["attempt"])), []).append(int(r["won"]))
    for st in range(1, 101):
        rs = progress.get(st, [])
        cleared = [r for r in rs if r["cleared"]]
        need = [steps for steps in LADDER_STEPS if sum(ladder_by[(st, steps)]) * 2 >= len(ladder_by[(st, steps)])]
        prog.append(dict(stage=st, seeds_reached=len(rs), seeds_cleared=len(cleared),
                         first_try_win_rate=round(sum(r["first_try_win"] for r in rs) / len(rs), 2) if rs else "",
                         mean_attempts=round(sum(r["attempts"] for r in rs) / len(rs), 2) if rs else "",
                         max_attempts=max((r["attempts"] for r in rs), default=""),
                         mean_level_at_win=round(sum(int(r["level_at_attempt"]) for r in cleared) / len(cleared), 1) if cleared else "",
                         mean_credits_before=round(sum(int(r["credits_before"]) for r in cleared) / len(cleared)) if cleared else "",
                         mean_battle_s=round(sum(int(r["ms"]) for r in cleared) / len(cleared) / 1000, 1) if cleared else "",
                         min_ladder_steps_for_50pct=need[0] if need else "none",
                         **{"ladder_win_%d" % t: round(sum(ladder_by[(st, t)]) / len(ladder_by[(st, t)]), 2) for t in LADDER_STEPS}))
    write_csv(out / "campaign_progress.csv", prog)
    write_csv(out / "ladder.csv", [dict(stage=st, steps=t, win_rate=round(sum(v) / len(v), 2), seeds=len(v)) for (st, t), v in sorted(ladder_by.items())])
    stuck = {}
    for s, c in zip(a.seeds, camp):
        last = c[-1]
        stuck[s] = dict(furthest_stage=int(last["stage"]), cleared_all=bool(last["won"] == "1" and int(last["stage"]) == 100),
                        battles=len(c), total_attempts_over_clears=len(c) - sum(1 for r in c if r["won"] == "1"))
    wall = [p["stage"] for p in prog if p["min_ladder_steps_for_50pct"] == "none"]
    weak_at_full = [p["stage"] for p in prog if p["ladder_win_103"] < 0.5]
    summary = dict(tag=a.tag, seeds=a.seeds, max_losses=a.max_losses, runs=stuck,
                   cleared_all_seeds=sum(1 for v in stuck.values() if v["cleared_all"]),
                   stages_unwinnable_even_fully_upgraded=wall,
                   stages_below_50pct_with_all_upgrades=weak_at_full,
                   mean_win_rate_all_upgrades=round(sum(p["ladder_win_103"] for p in prog) / 100, 3),
                   mean_first_try_win_rate_1_20=_mean(p["first_try_win_rate"] for p in prog[:20]),
                   mean_first_try_win_rate_21_60=_mean(p["first_try_win_rate"] for p in prog[20:60]),
                   mean_first_try_win_rate_61_100=_mean(p["first_try_win_rate"] for p in prog[60:]),
                   battles_simulated=len(battles) + sum(len(x) for x in lad), seconds=round(time.time() - t0, 1))
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


def _mean(it):
    v = [float(x) for x in it if x != ""]
    return round(sum(v) / len(v), 3) if v else None


if __name__ == "__main__":
    main()
