"""Apply individually authored chapter sources without changing combat stages.

The selected script (story/release.py: CHAOS_STORY_SCRIPT, default 'rewrite') decides where the
chapter files come from. With the rewrite, stages that only have an outline get its title and
summary and no dialogue, so lines of the two scripts are never mixed in one build.
"""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import release
campaign=json.loads((ROOT/'campaign.json').read_text());seen=set()
# characters.json is rebuilt from the originals each time, so switching scripts never keeps the other script's cast.
characters=release.base_characters(ROOT.parent)
# New characters of the selected script join the cast (by name only until their portrait exists).
have={c['id'] for c in characters};characters+=[c for c in release.cast_additions(ROOT.parent) if c['id'] not in have]
known={c['id'] for c in characters}
for number,rows in sorted(release.chapter_sources(ROOT.parent).items()):
 for new in rows:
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
if release.script_name()!='codex':
 outline=release.outline_source(ROOT.parent)
 for row in campaign:
  if row['stage'] in seen:continue
  plan=outline.get(row['stage'],{})
  for key in ('title','objective','incident','foreshadow'):
   if plan.get(key):row[key]=plan[key]
  row['scenes']={};row['scriptStatus']='outline' if plan else 'planned'
(ROOT/'campaign.json').write_text(json.dumps(campaign,ensure_ascii=False,indent=2)+'\n')
for c in characters:
 stages=[s['stage'] for s in campaign if any(l['speaker']==c['id'] for lines in s['scenes'].values() for l in lines)]
 c['firstAppearance']=min(stages) if stages else None
 c['storyRole']='登場済み。個別場面と関係の発展は脚本のレビュー対象。' if stages else '設定済み・個別脚本への登場は未執筆'
(ROOT/'characters.json').write_text(json.dumps(characters,ensure_ascii=False,indent=2)+'\n')
print(f'{len(seen)} individually authored stages applied ({release.script_name()} script); combat data untouched')
