"""Validate real story data and artwork; incomplete production fails by default."""
import argparse,collections,hashlib,json,struct,sys,zlib
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cg_catalog
ROOT=Path(__file__).resolve().parents[1];S=ROOT/'story'
DIRECTIONS=['front','left','right'];EXPRESSIONS=['neutral','anger','sad','smile','shock','hurt'];POSES=['normal','salute','command','crossed','comms','hurt'];MOUTHS=['closed','half','open','a','i','u','e','o'];EYES=['normal','half','closed']
TRIGGERS=['before','start','important','boss','victory','defeat','after','retreat']

def verify(root=ROOT):
 s=root/'story';errors=[];pending=[]
 def read(name):return json.loads((root/name).read_text())
 chars=read('story/characters.json');campaign=read('story/campaign.json');stages=read('runtime/stages.json')['stages'];factions={x['key']:x['id'] for x in read('runtime/factions.json')};ids={x['id'] for x in chars};lines=[]
 # New characters of the rewrite script (portraitStatus pending) and the expansion cast are checked for their profile only; the base cast stays 65.
 cast=[c for c in chars if c.get('portraitStatus') not in ('pending','expansion')];extra=[c for c in chars if c.get('portraitStatus')=='pending']
 if len(cast)!=65 or len({c['id'] for c in cast})!=65 or len(ids)!=len(chars):errors.append('Character IDs must be 65 unique identities')
 if extra:pending.append(f'{len(extra)} new characters wait for portraits: '+', '.join(c['id'] for c in extra))
 counts=collections.Counter(c['faction'] for c in cast)
 if counts!={i:10 if i==0 else 5 for i in range(12)}:errors.append('Faction population mismatch')
 for c in chars:
  if factions.get(c.get('factionKey'))!=c['faction']:errors.append(c['id']+': faction ID mismatch')
  for key in ['species','age','role','personality','past','purpose','speech','appearance','clothing','voice','storyRole']:
   if not c.get(key) and c.get('profileStatus')!='expansion':errors.append(c['id']+': missing profile '+key)
  for relation in c.get('relations',[]):
   if relation.get('id') not in ids:errors.append(c['id']+': unknown relationship')
  for key,allowed in [('directions',DIRECTIONS),('expressions',EXPRESSIONS),('poses',POSES),('mouth',MOUTHS),('eye',EYES)]:
   if c.get('portraitStatus') not in ('pending','expansion') and c.get(key)!=allowed:errors.append(c['id']+': unsupported '+key)
 if [x['stage'] for x in campaign]!=list(range(1,101)):errors.append('Stages must be exactly 1..100')
 seen_speakers=set();authored=[];draft=[];boss_count=0
 for row,stage in zip(campaign,stages):
  if row['enemyFaction']!=factions[stage['bgmFaction']] or row['enemyKeys']!=stage['enemyKeys']:errors.append(f'Stage {row["stage"]}: combat lineup mismatch')
  (authored if row.get('scriptStatus')=='authored-unreviewed' else draft).append(row['stage'])
  speakers={l['speaker'] for lineset in row['scenes'].values() for l in lineset}
  if len(speakers)>16:errors.append(f'Stage {row["stage"]}: portrait preload exceeds 16-character budget')
  for trigger in ['before','start','important','victory','defeat','after'] + (['retreat'] if row['stage'] in (68,85) else []):
   if not row['scenes'].get(trigger):pending.append(f'Stage {row["stage"]}: {trigger} not authored')
  if stage.get('bossPercent'):
   boss_count+=1
   if not row['scenes'].get('boss'):pending.append(f'Stage {row["stage"]}: boss scene missing')
  elif row['stage'] not in [68,85,100] and row['scenes'].get('boss'):errors.append(f'Stage {row["stage"]}: boss scene on non-boss stage')
  for trigger,scene in row['scenes'].items():
   if trigger not in TRIGGERS:errors.append('Unknown trigger '+trigger)
   for line in scene:
    lines.append(line);seen_speakers.add(line.get('speaker'))
    if line.get('speaker') not in ids:errors.append('Unknown speaker '+str(line.get('speaker')))
    if not isinstance(line.get('text'),str) or not line['text'].strip():errors.append('Empty dialogue')
    for field,allowed,default in [('direction',DIRECTIONS,'front'),('expression',EXPRESSIONS,'neutral'),('pose',POSES,'normal'),('mouth',MOUTHS,'closed'),('eye',EYES,'normal')]:
     if line.get(field,default) not in allowed:errors.append('Unknown '+field)
    if not isinstance(line.get('skippable',True),bool):errors.append('Invalid skippable flag')
    if not isinstance(line.get('duration',500),int) or not 0<=line.get('duration',500)<=60000:errors.append('Invalid duration')
    for field in ['voice','background','cg']:
     if line.get(field) and not (s/line[field]).is_file():errors.append('Missing '+field+' '+line[field])
 transit_path=s/'navigation/transit.json'
 if transit_path.is_file():
  transit=read('story/navigation/transit.json')
  if sorted(scene['stage'] for scene in transit)!=list(range(21,92,10)):errors.append('Invalid chapter transit destinations')
  if sorted(scene['id'] for scene in transit)!=list(range(803,811)):errors.append('Invalid chapter transit IDs')
  for scene in transit:
   if not scene['lines']:errors.append('Empty transit scene')
   if scene.get('cg') and not (s/scene['cg']).is_file():errors.append('Missing transit CG')
   for line in scene['lines']:
    if line.get('speaker') not in ids:errors.append('Unknown transit speaker')
    if not isinstance(line.get('text'),str) or not line['text'].strip():errors.append('Empty transit dialogue')
    else:lines.append(line)
 manifest=read('story/portrait_manifest.json');hashes={};png_count=0;expression_count=0;rgb_count=0;registered=set()
 for rec in manifest['records']:
  p=(s/rec['path']).resolve()
  if not p.is_relative_to(s.resolve()) or not p.is_file():errors.append('Missing or unsafe asset '+rec['path']);continue
  if rec['id'] not in ids:errors.append('Unknown asset identity')
  raw=p.read_bytes();actual=hashlib.sha256(raw).hexdigest()
  if actual!=rec['sha256'] or zlib.crc32(raw)!=rec['crc32'] or len(raw)!=rec['bytes']:errors.append('Checksum or size mismatch '+rec['path'])
  if actual in hashes:errors.append('Duplicate actual file '+rec['path']+' and '+hashes[actual])
  hashes[actual]=rec['path']
  if rec['width']!=160 or rec['height']!=160 or rec['anchor']!=[0,0]:errors.append('Invalid dimensions or anchor')
  if rec['format']=='rgba-png':
   if rec['state']['expression']=='neutral':png_count+=1;registered.add(rec['id'])
   else:expression_count+=1
   im=Image.open(p)
   if im.size!=(160,160) or im.mode!='RGBA' or im.getchannel('A').getextrema()!=(0,255):errors.append('Invalid RGBA portrait '+rec['path'])
   expected=bytearray()
   for r,g,b,a in im.getdata():
    value=(r>>3)<<11|(g>>2)<<5|b>>3 if a>=128 else 0xf81f
    if a>=128 and value==0xf81f:value=0xf81e
    expected.extend(struct.pack('<H',value))
   if not p.with_suffix('.rgb').exists() or p.with_suffix('.rgb').read_bytes()!=expected:errors.append('RGB conversion mismatch '+rec['path'])
  elif rec['format']=='rgb565le':
   rgb_count+=1
   if len(raw)!=51200:errors.append('Invalid RGB565 length')
  else:errors.append('Unknown asset format')
 missing=sorted(ids-registered)
 if missing:pending.append('Missing base portraits: '+','.join(missing))
 if not manifest.get('animationLayersComplete'):pending.append('Direction/expression/mouth/eye/pose layers are not produced')
 if draft:pending.append(f'{len(draft)} stages remain templated drafts')
 if ids-seen_speakers:pending.append('No appearance: '+','.join(sorted(ids-seen_speakers)))
 cg_count=0
 if not (s/'cg_manifest.json').exists():pending.append('40-60 event CG not produced')
 else:
  cg_manifest={'records':cg_catalog.records(s)};cg_hashes={}
  for r in cg_catalog.added_records(s):
   if r.get('author')!='claude-added' or not r['path'].startswith('cg/added/') or not cg_catalog.ADDED_FIRST_ID<=r['id']<=cg_catalog.ADDED_LAST_ID:errors.append('Added CG must be marked claude-added under cg/added/ '+r['path'])
  for r in cg_manifest['records']:
   path=(s/r['path']).resolve()
   if not path.is_relative_to(s.resolve()) or not path.is_file():errors.append('Missing/unsafe CG '+r['path']);continue
   raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest()
   if digest!=r['sha256'] or zlib.crc32(raw)!=r['crc32'] or len(raw)!=r['bytes']:errors.append('CG integrity failure '+r['path'])
   if digest in cg_hashes:errors.append('Duplicate actual CG '+r['path'])
   cg_hashes[digest]=r['path']
   if r['width']!=320 or r['height']!=240:errors.append('CG dimensions invalid')
   if r['format']=='rgb-png':
    cg_count+=1;image=Image.open(path)
    if image.size!=(320,240) or image.mode!='RGB':errors.append('CG image format invalid')
    expected=bytearray()
    for red,green,blue in image.getdata():expected.extend(struct.pack('<H',(red>>3)<<11|(green>>2)<<5|blue>>3))
    if not path.with_suffix('.rgb').exists() or path.with_suffix('.rgb').read_bytes()!=expected:errors.append('CG RGB conversion mismatch')
   elif r['format']!='rgb565le' or len(raw)!=153600:errors.append('CG RGB format invalid')
  if not 40<=cg_count<=60:pending.append(f'Event CG actual count {cg_count}, target 40-60')
  if (s/'cg_refs.json').exists():
   for key,picture in read('story/cg_refs.json').items():
    stage,trigger=key.split(':')
    if not 0<=int(stage)<=100 or trigger not in TRIGGERS+['opening']:errors.append('Invalid CG event key')
    if picture not in {r['path'] for r in cg_manifest['records'] if r['format']=='rgb-png'}:errors.append('Unregistered CG reference')

 if (s/'charon_manifest.json').exists():
  boss=read('story/charon_manifest.json');by_format={r['format']:r for r in boss['records']}
  for r in boss['records']:
   path=s/r['path'];raw=path.read_bytes()
   if len(raw)!=r['bytes'] or hashlib.sha256(raw).hexdigest()!=r['sha256'] or zlib.crc32(raw)!=r['crc32']:errors.append('CHARON integrity mismatch')
  sheet=Image.open(s/by_format['rgba-png-sheet']['path']).convert('RGBA')
  if sheet.size!=(768,96):errors.append('CHARON sprite dimensions invalid')
  expected=bytearray();frame_hashes=[]
  for frame in range(8):
   pixels=sheet.crop((frame*96,0,(frame+1)*96,96));frame_hashes.append(hashlib.sha256(pixels.tobytes()).hexdigest())
   for red,green,blue,alpha in pixels.getdata():
    value=(red>>3)<<11|(green>>2)<<5|blue>>3 if alpha>=128 else 0xf81f
    if alpha>=128 and value==0xf81f:value=0xf81e
    expected.extend(struct.pack('<H',value))
  if len(set(frame_hashes))!=8:errors.append('Duplicate CHARON sprite frames')
  if (s/by_format['rgb565le-frames']['path']).read_bytes()!=expected:errors.append('CHARON RGB frame layout mismatch')
 else:pending.append('CHARON game sprites missing')
 freq=collections.Counter(l['text'] for l in lines);repeated=[{'text':t,'count':n} for t,n in freq.most_common() if n>3]
 if repeated:pending.append('Repeated templated dialogue remains')
 return dict(schemaValid=not errors,productionComplete=not errors and not pending,errors=errors,pending=pending,characters=len(chars),stages=len(campaign),lines=len(lines),uniqueTexts=len(freq),speakersUsed=len(seen_speakers),actualBasePortraits=png_count,actualRgb565=rgb_count,actualExpressionVariants=expression_count,actualEventCG=cg_count,animationLayersComplete=manifest.get('animationLayersComplete',False),authoredUnreviewedStages=authored,templatedDraftStages=draft,repeatedTexts=repeated,artVisualReview='Source contact sheet reviewed; per-state continuity and background cleanup remain pending',hardwareTested=False)

def main():
 p=argparse.ArgumentParser();p.add_argument('--allow-incomplete',action='store_true');p.add_argument('--output',type=Path,default=S/'evidence/verification.json');a=p.parse_args();result=verify();a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['pending','repeatedTexts','templatedDraftStages']},ensure_ascii=False,indent=2));print('Pending items:',len(result['pending']));return 0 if result['schemaValid'] and (a.allow_incomplete or result['productionComplete']) else 1
if __name__=='__main__':raise SystemExit(main())
