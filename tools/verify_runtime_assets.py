"""Cross-check preserved sources, joint rest poses, SD references and budgets."""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse,collections,hashlib,json,struct,sys,zlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import art_set
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--sd',type=Path,default=ROOT/'.runtime/sd');a=p.parse_args();sd=a.sd.resolve()
profiles=json.loads((ROOT/'runtime/catalog.json').read_text());manifest=json.loads((sd/'ChaosHead/manifest.json').read_text());records={(r['kind'],r['id']):r for r in manifest['records']}
assert len(profiles['units'])==500 and len(records)==1759
assert len({u['runtimeKey'] for u in profiles['units']})==500
assert collections.Counter(u['side'] for u in profiles['units'])=={'ally':200,'enemy':300}
source_manifests={}
for name,path in [('original',ROOT/'assets/chaoshead-sprites/manifest.json'),('expansion',ROOT/'assets/expansion/manifest.json')]:source_manifests[name]=json.loads(path.read_text())
old={(x['side'],x['id']):x for x in source_manifests['original']};expanded={x['key']:x for x in source_manifests['expansion']}

def quantize(im):
    out=[]
    for r,g,b,alpha in im.convert('RGBA').getdata():
        value=((r>>3)<<11)|((g>>2)<<5)|(b>>3) if alpha>=128 else 0xf81f
        if alpha>=128 and value==0xf81f:value=0xf81e
        out.append(value)
    return out

def rig_rest(raw):
    magic,version,poses,parts,flags,total=struct.unpack_from('<4sHHHHI',raw)
    assert magic==b'CHR1' and version==1 and poses==35 and flags==1 and total==len(raw)
    assert 2<=parts<=12
    result=[0xf81f]*2304;moving=0
    for i in range(parts):
        x,y,w,h,frames,offset,*mapping=struct.unpack_from('<hhHHH2xI35B1x',raw,16+i*52)
        if frames>1:moving+=1
        index=mapping[0];begin,end=struct.unpack_from('<II',raw,offset+index*4);pixels=[]
        for pos in range(offset+begin,offset+end,4):
            count,value=struct.unpack_from('<HH',raw,pos);pixels.extend([value]*count)
        assert len(pixels)==w*h
        for yy in range(h):
            for xx in range(w):
                value=pixels[yy*w+xx]
                if value!=0xf81f and 0<=x+xx<48 and 0<=y+yy<48:result[(y+yy)*48+x+xx]=value
    assert moving>=1
    return result,parts

contact=Image.new('RGB',(1000,math_height:=25*70),(9,18,29));draw=ImageDraw.Draw(contact);part_count=0;redesigned=0
for i,u in enumerate(profiles['units']):
    entry=old[(u['side'],u['id'])] if u['faction'].startswith('human-') else expanded[u['key']]
    source=(ROOT/'assets/chaoshead-sprites'/entry['rgb']) if u['faction'].startswith('human-') else ROOT/'assets/expansion'/entry['rgb']
    original=source.read_bytes();assert len(original)==36864 and hashlib.sha256(original).hexdigest()==entry['sha256'],u['key']+' original changed'
    def sheet_bytes(path):
        png=Image.open(path).convert('RGBA');assert png.size==(384,48)
        return png,b''.join(struct.pack('<H',v) for v in [v for frame in range(8) for v in quantize(png.crop((frame*48,0,(frame+1)*48,48)))] )
    # The preserved original sheet still matches its RGB565 file ...
    assert sheet_bytes(art_set.original_sheet(u['faction'],u['side'],u['id']))[1]==original,u['key']+' original PNG/RGB mismatch'
    # ... and the artwork in use (redesigned or original) is what the SD card carries.
    new=art_set.redesigned(u['key']);active=art_set.rgb(u['key'],u['faction'],u['side'],u['id']).read_bytes();redesigned+=bool(new)
    assert not new or hashlib.sha256(active).hexdigest()==new['sha256'],u['key']+' redesign manifest mismatch'
    assert (ROOT/'preview'/u['sheet']).resolve()==art_set.sheet(u['key'],u['faction'],u['side'],u['id']).resolve(),u['key']+' profile points at another sheet'
    png,packed=sheet_bytes((ROOT/'preview'/u['sheet']).resolve());assert packed==active,u['key']+' PNG/RGB mismatch'
    body=(sd/records[(1,u['runtimeKey'])]['path'].lstrip('/')).read_bytes();assert body==active
    raw=(sd/records[(2,u['runtimeKey'])]['path'].lstrip('/')).read_bytes();rest,parts=rig_rest(raw);part_count+=parts
    assert rest==list(struct.unpack('<2304H',body[:4608])),u['key']+' rest pose differs from the sheet'
    tile=png.crop((0,0,48,48));x=(i%20)*50;y=(i//20)*70;contact.paste(tile,(x,y),tile);draw.text((x+2,y+49),f'{u["runtimeKey"]:04x}',fill='#9dd3df')
for r in records.values():
    file=sd/r['path'].lstrip('/');raw=file.read_bytes();assert len(raw)==r['bytes'];assert zlib.crc32(raw)==r['crc'];assert hashlib.sha256(raw).hexdigest()==r['sha256'];assert '..' not in r['path']
# Calculate the same selected-stage image plan; never all 500 images in PSRAM.
def unit_plan(key,attack=None,level=0):
    u=next(u for u in profiles['units'] if u['runtimeKey']==key);f=key>>8;kind=['beam','machinegun','sword','ram','special','strongest','finisher'].index(u['primary']) if attack is None else attack
    return {(2,key),(3,(f*7+kind)*4+level)}
minlevels=[0,1,0,2,3,3,2,2,4,4]
max_bytes=0;max_items=0
friendly=[u for u in profiles['units'] if u['side']=='ally']
def biggest_weapon(u):return max(range(7),key=lambda a:records[(3,((u['runtimeKey']>>8)*7+a)*4+3)]['bytes'])
worst=sorted(friendly,key=lambda u:records[(2,u['runtimeKey'])]['bytes']+records[(3,((u['runtimeKey']>>8)*7+biggest_weapon(u))*4+3)]['bytes'],reverse=True)[:10]
plans=[]
for stage in profiles['stages']:
    selected={(6,stage[4]),(7,stage[0])}
    for u in worst:selected|=unit_plan(u['runtimeKey'],biggest_weapon(u),3)
    for key in stage[7][:stage[1]]:selected|=unit_plan(key)
    if stage[6]:selected|=unit_plan(stage[8],6)
    for typ,side,level in [(0,0,4),(stage[2],1,stage[3])]:
        selected|={(4,typ*20+side*10+i) for i,v in enumerate(minlevels) if level>=v}
    assert all(key in records for key in selected)
    total=sum(records[k]['bytes'] for k in selected);max_bytes=max(max_bytes,total);max_items=max(max_items,len(selected));assert total<=4*1024*1024 and len(selected)<=128
    plans.append(dict(stage=stage[0],bytes=total,cacheEntries=len(selected)))
# Every enemy is reachable through the external 100-stage lineups or boss pool.
reached={key for s in profiles['stages'] for key in s[7][:s[1]]}|{s[8] for s in profiles['stages']}
assert reached=={u['runtimeKey'] for u in profiles['units'] if u['side']=='enemy'}
result=dict(units=500,preservedPngSheets=500,preservedRgbFiles=500,redesignedUnits=redesigned,originalUnitsInUse=500-redesigned,jointParts=part_count,poses=35,restPosePixelExact=True,sdRecords=len(records),allChecksums=True,allEnemiesReferenced=True,stagePlans=plans,worstPlanBytes=max_bytes,maxCacheEntries=max_items,imageBudgetBytes=4*1024*1024,sfxBytes=sum(r['bytes'] for r in records.values() if r['kind']==9),hardwarePerformance='NOT TESTED')
(ROOT/'evidence/runtime-assets.json').write_text(json.dumps(result,indent=2)+'\n');contact.save(ROOT/'evidence/joint-rest-500.png');print('Verified 500 unchanged originals,',redesigned,'redesigned units in use and articulated rest poses;',part_count,'moving components;',max_bytes,'bytes worst tested stage image plan')
