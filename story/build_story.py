"""Generate shared C++ scene tables and an offline browser data bundle.
Source scripts remain explicitly draft until individually authored and reviewed.
"""
from pathlib import Path
import base64,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cg_catalog import records as cg_records
ROOT=Path(__file__).resolve().parents[1]; S=ROOT/'story'
TRIGGERS=['before','start','important','boss','victory','defeat','after','retreat']
DIRECTIONS=['front','left','right'];EXPRESSIONS=['neutral','anger','sad','smile','shock','hurt'];POSES=['normal','salute','command','crossed','comms','hurt']
chars=json.loads((S/'characters.json').read_text());campaign=json.loads((S/'campaign.json').read_text());ids={c['id']:i for i,c in enumerate(chars)}
import sys;sys.path.insert(0,str(S));import release
# The selected script (CHAOS_STORY_SCRIPT, default codex) gives the prologue, its title call and the CG table.
opening,title_call=release.opening_source(ROOT);opening=[dict(l) for l in opening]
cgrefs=json.loads(release.cg_refs_path(ROOT).read_text()) if release.cg_refs_path(ROOT).exists() else {}
cg_manifest={'records':cg_records(S)}  # authored + claude-added (when switched on)
cgids={r['path']:r['id'] for r in cg_manifest['records'] if r['format']=='rgb-png'}
scenes=[]
for stage in campaign:
 for index,trigger in enumerate(TRIGGERS):
  lines=[dict(l) for l in stage['scenes'].get(trigger,[])]
  if lines and (picture:=cgrefs.get(f'{stage["stage"]}:{trigger}')):lines[0]['cg']=picture
  if lines:scenes.append(dict(id=(stage['stage']-1)*8+index,stage=stage['stage'],trigger=trigger,lines=lines,status=stage.get('scriptStatus','draft')))
if opening and cgrefs.get('0:opening'):opening[0]['cg']=cgrefs['0:opening']
if opening:scenes.append(dict(id=800,stage=0,trigger='opening',lines=opening,status='authored-unreviewed'))
transit=release.transit_source(ROOT)  # codex: story/navigation/transit.json, rewrite: story/rewrite/transit.json
for scene in transit:
 lines=[dict(line) for line in scene['lines']]
 if scene.get('cg'):lines[0]['cg']=scene['cg']
 scenes.append(dict(id=scene['id'],stage=scene['stage'],trigger='transit',lines=lines,status='authored-unreviewed'))
# Scene ids differ between scripts, so each script keeps its own cue table (codex: story/audio_cues.json,
# rewrite: story/rewrite/audio_cues.json).
cue_file=release.script_dir(ROOT)/'audio_cues.json'
cues={}
if cue_file.is_file():
 cues=json.loads(cue_file.read_text())
 audio=json.loads((ROOT/'assets/audio/manifest.json').read_text())
 music={track['key'] for track in audio['bgm']}
 effects={effect['key'] for effect in audio['sfx']+audio['cues']}
 by_id={str(scene['id']):scene for scene in scenes}
 for scene_id,cue in cues.items():
  if scene_id not in by_id or not cue or cue.keys()-{'bgm','sfx'}:
   raise ValueError(f'Invalid story audio cue for scene {scene_id}')
  if ('bgm' in cue and cue['bgm'] not in music) or ('sfx' in cue and cue['sfx'] not in effects):
   raise ValueError(f'Unknown story audio asset for scene {scene_id}')
  by_id[scene_id]['lines'][0].update(cue)
factions=json.loads((ROOT/'runtime/factions.json').read_text())
faction_ids={f['key']:f['id'] for f in factions}
roles=['frontier','battle','assault','boss','awakening']
cue_header=['#pragma once','#include <stdint.h>','namespace chaos { namespace story {',
            'struct AudioCue {uint16_t scene; int16_t track; const char* effect;};',
            'inline constexpr AudioCue audioCues[]={']
for scene_id,cue in sorted(cues.items(),key=lambda item:int(item[0])):
 theme,role=cue['bgm'].split('/') if 'bgm' in cue else (None,None)
 track=faction_ids[theme]*5+roles.index(role) if theme else -1
 effect=json.dumps(cue['sfx']) if 'sfx' in cue else 'nullptr'
 cue_header.append(f'{{{scene_id},{track},{effect}}},')
cue_header+=['};','inline const AudioCue* audioCue(uint16_t id){',
             ' for(const auto& cue:audioCues)if(cue.scene==id)return &cue;',
             ' return nullptr;','}','}}']
(ROOT/'runtime/StoryAudio.h').write_text('\n'.join(cue_header)+'\n')
# Each line of the rewrite script carries its voice key (tools/audio_v2/voice_keys.py is the one rule shared with the voice
# generator and encoder; tests/test_voice_web.py checks all lines against voice_keys.collect). The browser game plays
# <voice folder>/<key with / as __>.opus when the voice pack is installed (docs/AUDIO_REDESIGN.md ch.11).
if release.script_name()=='rewrite':
 sys.path.insert(0,str(ROOT/'tools/audio_v2'));import voice_keys
 for scene in scenes:
  for index,line in enumerate(scene['lines']):
   line['voice']='prologue/%d'%index if scene['trigger']=='opening' else 'transit/%s/%d'%(scene['id'],index) if scene['trigger']=='transit' else voice_keys.stage_key(scene['stage'],scene['trigger'],index)
scenes.sort(key=lambda s:s['id'])
for scene in scenes:
 slots=[None,None];previous=1
 for line in scene['lines']:
  slot=(0 if line['position']=='left' else 1) if line.get('position') else slots.index(line['speaker']) if line['speaker'] in slots else 1-previous
  line['position']='left' if slot==0 else 'right';slots[slot]=line['speaker'];previous=slot
out=['// Generated by story/build_story.py; script quality status is in scenes.json.','#pragma once','#include "Dialogue.h"','namespace chaos { namespace story {']
for scene in scenes:
 out.append(f'inline const Line lines{scene["id"]}[]={{')
 for line in scene['lines']:
  out.append('{%d,%d,%d,%d,%d,%s,%s,%d,%s,%d},'%(ids[line['speaker']],DIRECTIONS.index(line.get('direction','front')),EXPRESSIONS.index(line.get('expression','neutral')),POSES.index(line.get('pose','normal')),0 if line.get('position')=='left' else 1,json.dumps(line['text'],ensure_ascii=False),json.dumps(line.get('reading',''),ensure_ascii=False),line.get('duration',500),str(line.get('skippable',True)).lower(),cgids.get(line.get('cg'),255)))
 out.append('};')
out.append('inline const Scene scenes[]={')
for s in scenes:
 trigger=TRIGGERS.index(s['trigger']) if s['trigger'] in TRIGGERS else 10 if s['trigger']=='transit' else 8
 out.append('{%d,%d,Trigger(%d),lines%d,%d},'%(s['id'],s['stage'],trigger,s['id'],len(s['lines'])))
out+=['};','inline const Scene*find(uint16_t id){for(const auto&s:scenes)if(s.id==id)return &s;return nullptr;}','inline const char*names[]={'+','.join(json.dumps(c['name'],ensure_ascii=False) for c in chars)+'};','inline const char*characterIds[]={'+','.join(json.dumps(c['id']) for c in chars)+'};','}}']
(ROOT/'runtime/StoryData.h').write_text('\n'.join(out)+'\n')
import sys;sys.path.insert(0,str(S));import release;(ROOT/'runtime/StoryRelease.h').write_text(release.header())
(S/'scenes.json').write_text(json.dumps(scenes,ensure_ascii=False,indent=2)+'\n')
art={}
for c in chars:
 p=S/c['portrait']/'front.png'
 if p.exists():art[c['id']]='data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()
cgs={r['path']:'data:image/png;base64,'+base64.b64encode((S/r['path']).read_bytes()).decode() for r in cg_manifest['records'] if r['format']=='rgb-png'}
portrait_states={}
for record in json.loads((S/'portrait_manifest.json').read_text())['records']:
 if record['format']=='rgba-png' and record['state']['expression']!='neutral':portrait_states.setdefault(record['id'],{})[record['state']['expression']]='data:image/png;base64,'+base64.b64encode((S/record['path']).read_bytes()).decode()
charon=base64.b64encode((S/'boss/charon.png').read_bytes()).decode() if (S/'boss/charon.png').exists() else ''
navigation=json.loads((S/'navigation/galaxy.json').read_text());nav_images={}
for key in ['interstellar','shuttle']:
 path=S/'navigation/sprites'/f'{key}.png'
 if path.exists():nav_images[key]='data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()
data=dict(**({'titleCall':title_call} if title_call else {}),navigation=navigation,navImages=nav_images,charon='data:image/png;base64,'+charon if charon else None,portraitStates=portrait_states,cgs=cgs,wasm=base64.b64encode((ROOT/'game/core.wasm').read_bytes()).decode(),version=1,title='CHAOS HEAD — ASHEN HORIZON',characters=chars,campaign=campaign,scenes=scenes,portraits=art,artworkStatus='Base portraits only; animation layers pending',scriptStatus='All 100 stages authored; editorial review pending' if all(stage.get('scriptStatus')=='authored-unreviewed' for stage in campaign) else 'Mixed authored and templated draft; see each stage status')
emissions=json.loads((S/'emission_anchors.json').read_text())
for identity,anchor in emissions.items():
 radius=anchor['radius']
 if identity not in ids or not 1<=radius<=8 or any(not radius<=anchor[k]<160-radius for k in ('x','y')):
  raise ValueError(f'Invalid portrait emission anchor: {identity}')
 if len(anchor['color'])!=7 or not anchor['color'].startswith('#'):
  raise ValueError(f'Invalid emission color: {identity}')
 int(anchor['color'][1:],16)
emission_header=['#pragma once','#include <stdint.h>','namespace chaos { namespace story {',
                 'struct SpeechEmission {uint8_t speaker,x,y,radius;uint16_t color;};',
                 'inline constexpr SpeechEmission speechEmissions[]={']
for identity,anchor in emissions.items():
 color=int(anchor['color'][1:],16)
 rgb565=((color>>19)&31)<<11|((color>>10)&63)<<5|((color>>3)&31)
 emission_header.append(f'{{{ids[identity]},{anchor["x"]},{anchor["y"]},{anchor["radius"]},{rgb565}}},')
emission_header+=['};','inline const SpeechEmission* speechEmission(uint8_t id){',
                  ' for(const auto& anchor:speechEmissions)if(anchor.speaker==id)return &anchor;',
                  ' return nullptr;','}','}}']
(ROOT/'runtime/StoryEmission.h').write_text('\n'.join(emission_header)+'\n')
data['emissionAnchors']=emissions
expansion=S/'expansion'
expansion_manifest=expansion/'manifest.json'
if expansion_manifest.is_file():
 records=json.loads(expansion_manifest.read_text())['records']
 expansion_art={record['id']:'data:image/png;base64,'+base64.b64encode((expansion/record['path']).read_bytes()).decode()
                for record in records if record['format']=='rgba-png'}
 # When the script casts an expansion character its picture is already in data.portraits (story/index.html
 # falls back to it); embedding it twice would cost ~3 MB in each of game/index.html and story/bundle.js.
 data['expansionCharacters']=[dict(character,**({} if character['id'] in art else {'portraitImage':expansion_art[character['id']]}))
                              for character in json.loads((expansion/'characters.json').read_text())
                              if character['id'] in expansion_art]
(S/'bundle.js').write_text('window.ChaosStoryData='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n')
print(f'{len(scenes)} scenes compiled; {len(art)} actual base portraits; draft status retained')

manifest=json.loads((S/'portrait_manifest.json').read_text())
records={r['id']:r for r in manifest['records'] if r['format']=='rgb565le' and r['state']['expression']=='neutral'}
portrait=['// Generated actual RGB565 references only.','#pragma once','#include <stdint.h>','namespace chaos { namespace story {','struct Portrait {const char*path;uint32_t bytes,crc;};','inline const Portrait portraits[]={']
# Expansion characters cast by the script (portraitStatus 'expansion') use the expansion set's RGB565 file.
expansion_rgb={r['id']:dict(r,path='expansion/'+r['path']) for r in json.loads((S/'expansion/manifest.json').read_text())['records'] if r['format']=='rgb565le'} if (S/'expansion/manifest.json').is_file() else {}
for c in chars:
 r=records.get(c['id']) or (expansion_rgb.get(c['id']) if c.get('portraitStatus')=='expansion' else None)
 portrait.append('{%s,%d,%du},'%(json.dumps('/ChaosHead/story/'+r['path']) if r else 'nullptr',r['bytes'] if r else 0,r['crc32'] if r else 0))
portrait+=['};','}}']
(ROOT/'runtime/StoryPortraits.h').write_text('\n'.join(portrait)+'\n')

image_records={r['id']:r for r in cg_manifest['records'] if r['format']=='rgb565le'}
header=['// Generated actual event CG references.','#pragma once','#include <stdint.h>','namespace chaos { namespace story {','struct CGAsset {const char*path;uint32_t bytes,crc;};','inline const CGAsset cgAssets[]={']
for index in range(max([47]+list(image_records))+1):
 r=image_records.get(index)
 header.append('{%s,%d,%du},'%(json.dumps('/ChaosHead/story/'+r['path']) if r else 'nullptr',r['bytes'] if r else 0,r['crc32'] if r else 0))
header+=['};','}}'];(ROOT/'runtime/StoryCG.h').write_text('\n'.join(header)+'\n')

variants=[r for r in manifest['records'] if r['format']=='rgb565le' and r['state']['expression']!='neutral']
p=ROOT/'runtime/StoryPortraits.h';text=p.read_text();text=text.rsplit('}}',1)[0]
text+='struct PortraitVariant {uint8_t character,expression;Portrait asset;};\ninline const PortraitVariant portraitVariants[]={{255,255,{nullptr,0,0}},\n'
for r in variants:text+='{%d,%d,{%s,%d,%du}},\n'%(ids[r['id']],EXPRESSIONS.index(r['state']['expression']),json.dumps('/ChaosHead/story/'+r['path']),r['bytes'],r['crc32'])
text+='};\ninline uint16_t portraitKey(uint8_t id,uint8_t expression){for(const auto&v:portraitVariants)if(v.character==id&&v.expression==expression)return id*6+expression;return id*6;}\ninline const Portrait&portraitAsset(uint16_t key){for(const auto&v:portraitVariants)if(v.character==key/6&&v.expression==key%6)return v.asset;return portraits[key/6];}\n}}\n';p.write_text(text)

availability={}
for character in chars:
 availability[character['id']]={'actualPngFiles':[{'state':r['state'],'path':r['path'],'sha256':r['sha256']} for r in manifest['records'] if r['id']==character['id'] and r['format']=='rgba-png'],'allRequestedStatesAvailable':False}
(S/'portrait_availability.json').write_text(json.dumps(availability,ensure_ascii=False,indent=2)+'\n')
