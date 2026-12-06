#!/usr/bin/env python3
"""Per-stage touch-up of tools/stage_tuning.csv after `campaign_sim tune`: python3 tools/patch_stage_tuning.py 59:0.85 100:1.1 ...  (factor < 1 = easier: spawn interval / f, baseHp * f^0.6).
Used for stages whose 8-seed result broke the gates (mean attempts <= 2.0, max <= 4, ladder_win_103 >= 0.5, won battle 35-110 s); then run tune_stages.py --params tools/stage_tuning.csv and build_runtime_catalog.py."""
import csv, sys
p=str(__import__('pathlib').Path(__file__).resolve().parents[1]/'tools/stage_tuning.csv')
rows=list(csv.DictReader(open(p)));f=rows[0].keys()
for a in sys.argv[1:]:
    st,fac=a.split(':');fac=float(fac)
    for r in rows:
        if r['stage']==st:
            r['spawnEveryMs']=str(int(round(int(r['spawnEveryMs'])/fac)));r['baseHp']=str(int(round(int(r['baseHp'])*fac**0.6)))
w=csv.DictWriter(open(p,'w',newline=''),fieldnames=list(f));w.writeheader();w.writerows(rows)
