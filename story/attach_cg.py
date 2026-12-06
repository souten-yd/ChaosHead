"""Map actual event pictures to scenes; never register missing pictures.

Order of rules:
 1. the old stage rules below (stage -> authored picture, mostly in rotation)
 2. cg_assign.json: pictures chosen scene by scene (chapters 4-5 now; new chapters later).
    An entry may point at a Claude-added picture (cg/added/NNN.png); while added pictures are
    switched off (cg_catalog.py) its "fallback" authored picture is used instead.
Open requests in cg_requests.json are only reported here (story/cg_requests.py lists them).
"""
import json
from pathlib import Path
from cg_catalog import records as cg_records
ROOT=Path(__file__).resolve().parent
campaign=json.loads((ROOT/'campaign.json').read_text());refs={};base=[1,12,8,9,10,11,3,6,12,2,7,10,11,19,6,12,8,9,10,11,16,16,12,8,18,10,15,16,6,13]
registered={r['path'] for r in cg_records(ROOT) if r['format']=='rgb-png' and (ROOT/r['path']).is_file()}
for stage in range(1,101):
 if stage<=30:cg=base[stage-1]
 elif stage<=40:cg=18+(stage-31)%6
 elif stage<=50:cg=24+(stage-41)%6
 elif stage<=60:cg=30+(stage-51)%6
 elif stage<=70:cg=[36,37,36,33,3,36,37,38,39,40][stage-61]
 elif stage<=80:cg=42+(stage-71)%3
 elif stage<=90:cg=45 if stage>85 else 36
 else:cg=44 if stage<96 else 45 if stage<99 else 46
 path=f'cg/{cg:03}.png'
 if (ROOT/path).exists():refs[f'{stage}:before']=path
for key,index in [('0:opening',0),('10:victory',5),('20:victory',14),('30:victory',17),('70:after',41),('100:victory',46),('100:after',47)]:
 path=f'cg/{index:03}.png'
 if (ROOT/path).exists() and (key=='0:opening' or campaign[int(key.split(':')[0])-1]['scenes'].get(key.split(':')[1])):refs[key]=path
assign=json.loads((ROOT/'cg_assign.json').read_text()) if (ROOT/'cg_assign.json').exists() else {'scenes':{}}
chosen=added=fallback=0
for key,entry in assign['scenes'].items():
 stage,trigger=key.split(':');stage=int(stage)
 if stage and not campaign[stage-1]['scenes'].get(trigger):continue
 for path in (entry['cg'],entry.get('fallback')):
  if path and path in registered:
   refs[key]=path;chosen+=1;added+=path.startswith('cg/added/');fallback+=path!=entry['cg'];break
 else:raise SystemExit(f'cg_assign.json {key}: neither {entry["cg"]} nor its fallback is a registered CG')
requests=json.loads((ROOT/'cg_requests.json').read_text())['requests'] if (ROOT/'cg_requests.json').exists() else []
(ROOT/'cg_refs.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2)+'\n')
print(f'{len(refs)} scene references to actual CG ({chosen} chosen scene by scene: {added} claude-added, {fallback} fallback); {sum(r.get("status")=="open" for r in requests)} open CG requests')
