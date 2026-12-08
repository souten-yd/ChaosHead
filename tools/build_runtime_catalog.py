"""Generate a single stable faction+ID catalog for host, browser and CoreS3."""
from pathlib import Path
import hashlib,json,struct,sys,zlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unit_stats,art_set
ROSTER = Path(__file__).resolve().parents[1] / "design/redesign/roster"
sys.path.insert(0, str(ROSTER))
from painted_batches import catalog_additions
ROOT=Path(__file__).resolve().parents[1]
p=json.loads((ROOT/'preview/combat-profiles.json').read_text());rigs=json.loads((ROOT/'runtime/joints.json').read_text())['units'];units=p['units'];registry=json.loads((ROOT/'runtime/factions.json').read_text());assert [f['id'] for f in registry]==list(range(12));factions=[f['key'] for f in registry];assert len(set(factions))==12 and all(u['faction'] in factions for u in units)
attacks=['beam','machinegun','sword','ram','special','strongest','finisher'];locomotion=['biped','quadruped','fly','hover','tracks','serpent']
lines=['#pragma once','#include "../Types.h"','namespace chaos {']
records=[];pos=unit_stats.rank_in_role(units)
for u in units:
    faction=factions.index(u['faction']);key=(faction<<8)|u['id'];u['runtimeKey']=key;u['locomotion']=rigs[u['key']]['kind']
    role=u['family'];st=unit_stats.stats(u,pos,factions,u['locomotion']);attack=attacks.index(u['primary'])
    values=[key,faction,u['id'],0 if u['side']=='ally' else 1,attack,locomotion.index(u['locomotion']),int(u['kind']=='organic'),role,*u['sockets']['weapon'],st['cost'],st['hp'],st['damage'],st['reach'],st['speed']]
    records.append(values)
audio=json.loads((ROOT/'assets/audio/manifest.json').read_text())
identity=dict(keys=sorted(r[0] for r in records),factions=registry,
    weapons=json.loads(art_set.weapons_json().read_text()),
    fortresses=json.loads((ROOT/'assets/modular/bases-parts.json').read_text()),
    audio=[(group,t['key'],t['wavSha256']) for group in ('bgm','sfx','cues') for t in audio[group]],
    encoders={name:hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest() for name in ('build_joint_rigs.py','build_runtime_pack.py')})
crc=zlib.crc32(json.dumps(identity,sort_keys=True,separators=(',',':')).encode())
additions = catalog_additions(ROSTER, units, factions)
base_count = len(records)
base_records = {record[0]: record for record in records}
for added in additions:
    values = base_records[added['fallbackRuntimeKey']].copy()
    values[0], values[2] = added['runtimeKey'], added['id']
    if locomotion.index(added['locomotion']) != values[5]:
        stats = unit_stats.stats(added, {added['key']: pos[added['fallbackKey']]}, factions, added['locomotion'])
        values[5] = locomotion.index(added['locomotion'])
        values[-5:] = [stats[name] for name in ('cost', 'hp', 'damage', 'reach', 'speed')]
        added['stats'] = stats
    records.append(values)
lines+=['constexpr uint32_t kCatalogCrc='+str(crc)+'u;','constexpr UnitDef kUnits[]={']
lines += [' {'+','.join(map(str,r))+'},' for r in records];lines+=['};','constexpr size_t kCatalogCount=sizeof(kUnits)/sizeof(kUnits[0]);','constexpr const char* kFactions[]={'+','.join(json.dumps(s) for s in factions)+'};',
f'constexpr size_t kBaseCatalogCount={base_count};',
'constexpr uint16_t kAddedArtFallbacks[]={'+','.join(str(u['fallbackRuntimeKey']) for u in additions)+',kNoKey};',
'inline uint16_t fallbackArtKey(size_t index){return index<kBaseCatalogCount?kUnits[index].key:kAddedArtFallbacks[index-kBaseCatalogCount];}',
'inline int unitIndex(uint16_t key){for(size_t i=0;i<kCatalogCount;i++)if(kUnits[i].key==key)return i;return -1;}',
'inline bool validDeck(const SaveData&s){if(!saveEnvelopeValid(s))return false;for(size_t i=0;i<kDeckSize;i++){int n=unitIndex(s.deck[i]);if(n<0||kUnits[n].side||s.armor[i]>3||s.frame[i]>3||s.weaponLevel[i]>3||(s.weapon[i]!=255&&s.weapon[i]>6))return false;for(size_t j=0;j<i;j++)if(s.deck[i]==s.deck[j])return false;}for(uint8_t l:s.technology)if(l>3)return false;for(uint8_t l:s.fortressLevels)if(l>4)return false;return s.activeTech<3&&s.fortressLevels[s.fortress]==s.baseLevel;}',
'inline SaveData defaultSave(){SaveData s{};s.unlocked=1;for(size_t i=0;i<kDeckSize;i++){s.deck[i]=i*10;s.weapon[i]=255;}sealSave(s);return s;}',
'inline SaveData migrateLegacy(int stage,int credits,const int32_t upgrades[4]){auto s=defaultSave();s.unlocked=clampi(stage,1,kStageCount);s.credits=credits<0?0:credits;for(int i=0;i<4;i++)s.legacyUpgrades[i]=upgrades[i];s.baseLevel=clampi(upgrades[3]/5,0,4);s.fortressLevels[0]=s.baseLevel;for(size_t i=0;i<kDeckSize;i++){s.weaponLevel[i]=clampi(upgrades[0]/5,0,3);s.armor[i]=clampi(upgrades[1]/5,0,3);s.frame[i]=clampi(upgrades[2]/5,0,3);}sealSave(s);return s;}','}']
(ROOT/'runtime/generated/Catalog.h').write_text('\n'.join(lines)+'\n')
source=[]
enemyfactions=[f for f in factions if any(u['faction']==f and u['side']=='enemy' for u in units)]
for n in range(1,101):
    f=enemyfactions[(n-1)%len(enemyfactions)];pool=[u for u in units if u['faction']==f];cycle=(n-1)//len(enemyfactions);selected=[pool[(cycle*8+i)%len(pool)] for i in range(8)];boss=pool[-1]
    source.append(dict(id=n,enemyKeys=[u['key'] for u in selected],bossKey=boss['key'],bossPercent=55 if n%5==0 else 0,fortress=(n-1)%10,fortressLevel=min(4,(n-1)//20),background=(n-1)%4,bgmFaction=f,spawnEveryMs=max(900,2900-n*13),income=16,baseHp=800+n*45,reward=100+n*15))
path=ROOT/'runtime/stages.json'
if not path.exists():path.write_text(json.dumps(dict(version=1,stages=source),ensure_ascii=False,indent=2)+'\n')
bykey={u['key']:u for u in units+additions};stages=json.loads(path.read_text())['stages'];assert len(stages)==100
stage_rows=[]
for s in stages:
    enemies=[bykey[k]['runtimeKey'] for k in s['enemyKeys']];assert 1<=len(enemies)<=8 and all(bykey[k]['side']=='enemy' for k in s['enemyKeys'])
    stage_rows.append([s['id'],len(enemies),s['fortress'],s['fortressLevel'],s['background'],factions.index(s['bgmFaction']),s['bossPercent'],enemies+[65535]*(8-len(enemies)),bykey[s['bossKey']]['runtimeKey'],s['income'],s['spawnEveryMs'],s['baseHp'],s['reward']])
lines=['#pragma once','#include "Catalog.h"','namespace chaos {','constexpr StageConfig kStages[]={']
for r in stage_rows:lines+=[' {'+','.join(map(str,r[:7]))+', {'+','.join(map(str,r[7]))+'},'+','.join(map(str,r[8:]))+'},']
lines+=['};','inline bool validStage(const StageConfig&s){if(!s.id||s.id>kStageCount||!s.enemyCount||s.enemyCount>8||s.fortress>=10||s.fortressLevel>4||s.background>3||s.faction>=12||s.spawnEveryMs<300||s.spawnEveryMs>60000||s.baseHp<1||s.baseHp>1000000||s.reward<0||s.reward>1000000||s.income>1000||s.bossPercent>100)return false;for(size_t i=0;i<s.enemyCount;i++){int n=unitIndex(s.enemyKeys[i]);if(n<0||!kUnits[n].side)return false;}int boss=unitIndex(s.bossKey);return boss>=0&&kUnits[boss].side;}','}']
(ROOT/'runtime/generated/Stages.h').write_text('\n'.join(lines)+'\n')
drills = []
seen_drills = set()
for unit in additions:
    if 'drill' not in unit:
        continue
    drill = unit['drill']
    stage_id = drill['stage']
    sequence, recovery = drill['attacks'], drill['recovery']
    if (not 1 <= stage_id <= len(stages) or stage_id in seen_drills or unit['side'] != 'enemy'
            or not stages[stage_id-1]['bossPercent']
            or stages[stage_id-1]['bossKey'] != unit['fallbackKey']
            or len(sequence) != 3 or len(set(sequence)) != 3
            or any(attack not in attacks for attack in sequence)
            or len(recovery) != 3 or any(not 1 <= ms <= 65535 for ms in recovery)):
        raise ValueError(f"{unit['key']}: invalid training boss configuration")
    seen_drills.add(stage_id)
    names = ','.join('Attack::' + attack.title() for attack in sequence)
    times = ','.join(map(str, recovery))
    drills.append(f" {{{stage_id},{unit['runtimeKey']},{{{names}}},{{{times}}}}},")
(ROOT/'runtime/generated/BossDrillEntries.inc').write_text(
    '// Generated by tools/build_runtime_catalog.py.\n' + '\n'.join(drills) + '\n')
meta=[]
for e in json.loads(art_set.weapons_json().read_text())['entries']:
    pal,attack,lv=e['key'].split('/');faction=0 if pal=='ally' else 1 if pal=='enemy' else factions.index(pal);meta.append(dict(**e,id=(faction*7+attacks.index(attack))*4+int(lv),faction=faction,attack=attacks.index(attack),level=int(lv)))
(ROOT/'runtime/catalog.json').write_text(json.dumps(dict(version=1,catalogCrc=crc,factions=factions,units=units,additions=additions,stages=stage_rows,weapons=meta),ensure_ascii=False,separators=(',',':'))+'\n')
print(f'Catalog: {base_count} original units, {len(additions)} additions, 100 stage definitions')
