"""Apply individually authored chapter sources without changing combat stages."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
campaign=json.loads((ROOT/'campaign.json').read_text());known={c['id'] for c in json.loads((ROOT/'characters.json').read_text())};seen=set()
for source in sorted(ROOT.glob('chapter[0-9][0-9].json')):
 for new in json.loads(source.read_text()):
  stage=new['stage']
  if stage in seen or not 1<=stage<=100:raise ValueError('Invalid/duplicate chapter stage')
  seen.add(stage);row=campaign[stage-1]
  for key in ('title','objective','incident','foreshadow'):row[key]=new[key]
  scenes={}
  for key,pairs in new['scenes'].items():
   scenes[key]=[]
   for pair in pairs:
    speaker,text=pair[:2]
    if speaker not in known or not text.strip():raise ValueError('Invalid authored line')
    line=dict(speaker=speaker,text=text,expression='neutral',pose='normal')
    if len(pair)>2:line.update(pair[2])
    scenes[key].append(line)
  row['scenes']=scenes;row['scriptStatus']='authored-unreviewed'
(ROOT/'campaign.json').write_text(json.dumps(campaign,ensure_ascii=False,indent=2)+'\n')
characters=json.loads((ROOT/'characters.json').read_text())
for c in characters:
 stages=[s['stage'] for s in campaign if any(l['speaker']==c['id'] for lines in s['scenes'].values() for l in lines)]
 c['firstAppearance']=min(stages) if stages else None
 c['storyRole']='登場済み。個別場面と関係の発展は脚本のレビュー対象。' if stages else '設定済み・個別脚本への登場は未執筆'
(ROOT/'characters.json').write_text(json.dumps(characters,ensure_ascii=False,indent=2)+'\n')
print(f'{len(seen)} individually authored stages applied; combat data untouched')
