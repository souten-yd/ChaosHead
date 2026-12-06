"""Import current 48x48x8 or legacy 64x64 packs into canonical faction paths.
The original 500 source assets are never changed. Existing SD files unrelated
to the imported IDs are retained. Changed bodies invalidate only their rig refs.
"""
import argparse,hashlib,io,json,struct,zlib,zipfile
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('pack',type=Path);p.add_argument('sd',type=Path);a=p.parse_args()
catalog=json.loads((ROOT/'runtime/catalog.json').read_text());factions=catalog['factions'];valid={u['runtimeKey'] for u in catalog['units']};converted={}
with zipfile.ZipFile(a.pack) as z:
    names=z.namelist();manifest_name=next((n for n in ('manifest.json','ChaosHead/manifest.json') if n in names),None)
    if not manifest_name:raise SystemExit('Pack must contain manifest.json or ChaosHead/manifest.json')
    manifest=json.loads(z.read(manifest_name));entries=manifest if isinstance(manifest,list) else [r for r in manifest.get('records',[]) if r['kind']==1]
    if not entries or len(entries)>500:raise SystemExit('Expected 1-500 uniquely identified unit entries')
    for item in entries:
        if 'kind' in item:
            components=item['path'].strip('/').split('/');faction=components[-2];uid=int(Path(components[-1]).stem);path=item['path'].lstrip('/')
        else:
            faction=item.get('faction') or 'human-'+item['side'];uid=int(item['id']);path=item.get('rgb') or item.get('path') or item.get('sheet')
        if faction not in factions or not 0<=uid<256:raise SystemExit('Unknown faction/ID')
        key=(factions.index(faction)<<8)|uid
        if key not in valid or key in converted:raise SystemExit('Unknown or duplicate unit ID')
        if not path or path.startswith('/') or '..' in Path(path).parts or z.getinfo(path).file_size>2*1024*1024:raise SystemExit('Unsafe source path/size')
        raw=z.read(path)
        if hashlib.sha256(raw).hexdigest()!=item['sha256']:raise SystemExit('Source checksum mismatch: '+path)
        if path.endswith('.rgb'):
            if len(raw)!=36864:raise SystemExit('RGB body must be eight contiguous 48x48 frames')
            pixels=raw
        else:
            image=Image.open(io.BytesIO(raw));size=image.size
            if size not in ((64,64),(384,48)):raise SystemExit('Supported PNG shapes: legacy 64x64 or current 384x48 sheet')
            image=image.convert('RGBA')
            if size==(64,64):
                image=image.resize((48,48),Image.Resampling.NEAREST)
                if item.get('side')=='enemy':image=image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                frames=[image]*8
            else:frames=[image.crop((i*48,0,(i+1)*48,48)) for i in range(8)]
            pixels=bytearray()
            for frame in frames:
                for r,g,b,alpha in frame.getdata():
                    v=((r>>3)<<11)|((g>>2)<<5)|(b>>3) if alpha>=128 else 0xf81f
                    if alpha>=128 and v==0xf81f:v=0xf81e
                    pixels+=struct.pack('<H',v)
            pixels=bytes(pixels)
        converted[key]=(faction,uid,pixels)
root=a.sd.resolve()/'ChaosHead';root.mkdir(exist_ok=True,parents=True)
manifest_path=root/'manifest.json';old=json.loads(manifest_path.read_text()) if manifest_path.exists() else dict(version=1,catalogCrc=catalog['catalogCrc'],records=[])
if old.get('catalogCrc')!=catalog['catalogCrc']:raise SystemExit('SD catalog version differs; use build_runtime_pack.py to install a matching catalog')
records={(r['kind'],r['id']):r for r in old['records']};rig_refs_removed=0
for key,(faction,uid,raw) in converted.items():
    path=f'/ChaosHead/units/{faction}/{uid:02}.rgb';destination=a.sd.resolve()/path.lstrip('/');destination.parent.mkdir(exist_ok=True,parents=True);sha=hashlib.sha256(raw).hexdigest()
    if (1,key) in records and records[(1,key)]['sha256']!=sha:
        if records.pop((2,key),None):rig_refs_removed+=1
    temporary=destination.with_suffix('.rgb.part');temporary.write_bytes(raw);temporary.replace(destination)
    records[(1,key)]=dict(kind=1,id=key,path=path,bytes=len(raw),crc=zlib.crc32(raw),sha256=sha)
old['records']=sorted(records.values(),key=lambda r:(r['kind'],r['id']));manifest_path.write_text(json.dumps(old,indent=2)+'\n')
blob=b''.join(struct.pack('<HHII96s32s',r['kind'],r['id'],r['bytes'],r['crc'],r['path'].encode(),bytes.fromhex(r['sha256'])) for r in old['records'])
(root/'manifest.bin').write_bytes(struct.pack('<4sHHIII',b'CHMF',1,len(old['records']),len(blob),zlib.crc32(blob),old['catalogCrc'])+blob)
print(f'Imported {len(converted)} canonical bodies; {rig_refs_removed} outdated rig refs removed (files retained).')
print('Legacy single-frame images remain static; install the full runtime pack for joint rigs, stages, parts and audio.')
