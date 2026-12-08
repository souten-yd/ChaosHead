"""Canonical CoreS3 SD installer: retain all originals, add indexed joint assets.
Never deletes the destination directory (only ChaosHead/audio/ is replaced when the v2 audio is installed, so old v1 WAVs are not left behind). Every installed file is checksummed.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse,hashlib,json,math,shutil,struct,subprocess,sys,zlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import art_set
ROOT=Path(__file__).resolve().parents[1]
KINDS=dict(Body=1,Rig=2,Weapon=3,Fortress=4,Hull=5,Background=6,Stage=7,Bgm=8,Sfx=9,Cue=10)
PART_NAMES=['hull','armor','turret','missile','main','hangar','shield','reactor','capacitor','singularity']

def rgb(image):
    out=bytearray()
    for r,g,b,a in image.convert('RGBA').getdata():
        v=((r>>3)<<11)|((g>>2)<<5)|(b>>3) if a>=128 else 0xf81f
        if a>=128 and v==0xf81f:v=0xf81e
        out+=struct.pack('<H',v)
    return bytes(out)
def from_rgb(raw,w,h):
    assert len(raw)==w*h*2
    out=Image.new('RGBA',(w,h));values=struct.unpack('<'+'H'*(len(raw)//2),raw)
    out.putdata([((v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,0 if v==0xf81f else 255) for v in values]);return out

def weapon_frames(e,enemy):
    source=art_set.weapon_rgb(e['key']).read_bytes();image=from_rgb(source,e['width'],e['height']);px,py=e['pivot'];frames=[]
    # Higher levels add visible structure while retaining the original 336 parts.
    # These are derived modular layers, never overwrites of the source material.
    level=e['level']
    if level>=2 and not art_set.weapons_redesigned():      # the redesigned parts already grow with the level
        old=image;extra=4 if level==2 else 7;image=Image.new('RGBA',(old.width+extra,old.height+4));image.alpha_composite(old,(0,2));py+=2;d=ImageDraw.Draw(image)
        if e['faction']==2:
            d.polygon([(1,4),(4,0),(7,4)],fill=(185,180,130,255))
            d.ellipse((old.width-4,3,old.width+extra-1,old.height),fill=(136,155,89,255),outline=(44,51,32,255))
            if level==3:d.ellipse((old.width-1,old.height//2,old.width+extra-2,old.height//2+3),fill=(198,229,143,255))
        else:
            steel=(178,193,209,255);light=(110,226,239,255) if not enemy else (246,136,100,255)
            d.rectangle((max(2,old.width-13),0,old.width+extra-2,1),fill=steel);d.rectangle((max(2,old.width-13),old.height+2,old.width+extra-2,old.height+3),fill=steel)
            d.rectangle((old.width-2,3,old.width+extra-1,old.height),fill=(48,65,86,255));d.line((old.width+extra-1,5,old.width+extra-1,max(5,old.height-2)),fill=light,width=1)
            if level==3:
                for x in range(max(2,old.width-15),old.width-3,4):d.rectangle((x,2,x+1,4),fill=light)

    for f in range(16):
        if f<8:angle=[-45,-60,-70,-20,35,55,15,0][f] if e['attack']==2 else 0;recoil=2 if f in (3,4) else 0
        else:angle=(f-8)*62/7;recoil=0
        # Pixel-preserving affine rotation around the weapon's declared pivot.
        a=math.radians(angle);c=math.cos(a);s=math.sin(a);ox,oy=48-recoil,48
        coefficients=(c,s,px-c*ox-s*oy,-s,c,py+s*ox-c*oy)
        frame=image.transform((96,96),Image.Transform.AFFINE,coefficients,Image.Resampling.NEAREST)
        if enemy:frame=frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        frames.append(frame)
    bounds=[f.getbbox() for f in frames if f.getbbox()];box=(min(b[0] for b in bounds),min(b[1] for b in bounds),max(b[2] for b in bounds),max(b[3] for b in bounds))
    pivot=[47-box[0] if enemy else 48-box[0],48-box[1]]
    return b''.join(rgb(f.crop(box)) for f in frames),[box[2]-box[0],box[3]-box[1],16,*pivot]

def background(kind):
    im=Image.new('RGBA',(640,132),(15,29,46,255));d=ImageDraw.Draw(im)
    palettes=[((24,43,61),(35,60,76),(64,78,89)),((61,43,43),(102,74,61),(133,103,74)),((27,46,66),(62,85,105),(167,193,207)),((46,24,37),(79,42,48),(104,65,59))]
    far,near,soil=palettes[kind]
    for i,x in enumerate(range(-30,650,65)):
        if kind==0:d.rectangle((x,20+i%3*12,x+48,131),fill=far);d.rectangle((x+9,53,x+13,90),fill=near)
        else:d.polygon([(x-60,132),(x+30,32+i%3*10),(x+115,132)],fill=far)
    for i,x in enumerate(range(-10,670,100)):
        if kind==0:d.rectangle((x,76+i%2*16,x+38,131),fill=near)
        else:d.polygon([(x-20,132),(x+45,83+i%2*12),(x+110,132)],fill=near)
    d.rectangle((0,126,639,131),fill=soil)
    if kind==2:
        for i in range(45):d.point(((i*79)%640,(i*37)%126),fill=(210,230,238))
    if kind==3:
        for x in range(0,640,55):d.line((x,129,x+25,129),fill=(242,120,52),width=2)
    return rgb(im)

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'.runtime/sd');p.add_argument('--rebuild-rigs',action='store_true');p.add_argument('--audio',choices=('v1','v2'),default='v2');a=p.parse_args();out=a.output.resolve()
    if out in (Path('/'),ROOT,ROOT.parent):raise SystemExit('Choose a dedicated SD root, not the repository or filesystem root')
    if a.rebuild_rigs or not (ROOT/'.runtime/rigs/manifest.json').exists():subprocess.run([sys.executable,str(ROOT/'tools/build_joint_rigs.py')],check=True)
    subprocess.run([sys.executable,str(ROOT/'tools/build_runtime_catalog.py')],check=True)
    data=json.loads((ROOT/'runtime/catalog.json').read_text());records=[];images=[]
    def install(kind,id,path,raw):
        assert path.startswith('/ChaosHead/') and '..' not in path and len(path.encode())<96
        target=out/path.lstrip('/');target.parent.mkdir(exist_ok=True,parents=True);temporary=target.with_suffix(target.suffix+'.part');temporary.write_bytes(raw);temporary.replace(target)
        records.append(dict(kind=KINDS[kind],id=id,path=path,bytes=len(raw),crc=zlib.crc32(raw),sha256=hashlib.sha256(raw).hexdigest()))
    # An 8-frame RGB565 body (fallback without a rig) is installed alongside every articulated rig.
    for u in data['units']:
        faction=u['faction'];uid=u['id'];key=u['runtimeKey']
        source=art_set.rgb(u['key'],faction,u['side'],uid)      # the redesigned body when the unit has one; originals stay in the repository
        raw=source.read_bytes();assert len(raw)==36864
        install('Body',key,f'/ChaosHead/units/{faction}/{uid:02}.rgb',raw)
        install('Rig',key,f'/ChaosHead/rigs/{faction}/{uid:02}.chr',(ROOT/'.runtime/rigs'/faction/f'{uid:02}.chr').read_bytes())
    for e in data['weapons']:
        enemy=any(u['runtimeKey']>>8==e['faction'] and u['side']=='enemy' for u in data['units'])
        raw,meta=weapon_frames(e,enemy);install('Weapon',e['id'],f'/ChaosHead/parts/weapons/{e["id"]:03}.rgb',raw)
        images.append([KINDS['Weapon'],e['id'],*meta])
    for e in json.loads((ROOT/'assets/modular/bases-parts.json').read_text())['entries']:
        typ,side,name=e['key'].split('/');types=json.loads((ROOT/'assets/fortresses/catalog.json').read_text());typeindex=next(i for i,t in enumerate(types) if t['key']==typ);part=PART_NAMES.index(name);enemy=side=='enemy';id=typeindex*20+int(enemy)*10+part
        w,h=e['width'],e['height'];image=from_rgb(art_set.base_rgb(e['key']).read_bytes(),w,h);pivot=e['pivot'][:]
        if enemy:image=image.transpose(Image.Transpose.FLIP_LEFT_RIGHT);pivot[0]=w-1-pivot[0]
        raw=rgb(image);install('Fortress',id,f'/ChaosHead/parts/fortresses/{id:03}.rgb',raw);images.append([KINDS['Fortress'],id,w,h,1,*pivot])
    for i,b in enumerate(json.loads((ROOT/'assets/fortresses/manifest.json').read_text())):
        install('Hull',i,f'/ChaosHead/hulls/{i:02}.rgb',art_set.hull_rgb(b['key']).read_bytes());images.append([KINDS['Hull'],i,144,80,1,0,0])
    for i in range(4):install('Background',i,f'/ChaosHead/backgrounds/{i}.rgb',art_set.background_rgb(i).read_bytes() if art_set.background_rgb(i) else background(i));images.append([KINDS['Background'],i,640,132,1,0,0])
    for r in data['stages']:
        raw=struct.pack('<H6B8HHHIii',*r[:7],*r[7],*r[8:]);assert len(raw)==40
        install('Stage',r[0],f'/ChaosHead/stages/{r[0]:03}.bin',raw)
    # 音: 既定は v2（tools/audio_v2/device_audio.py が assets/audio/v2/device.json どおりに作る。勢力×役・効果音の key と並びは v1 と同じ id）。
    # --audio v1 で旧の WAV（assets/audio/manifest.json）。ファームの kSoundNames は v1 の 44 の key の並びのまま（どちらでも同じ）。
    audio=json.loads((ROOT/'assets/audio/manifest.json').read_text());audio_defs=[(s['key'],i) for i,s in enumerate(audio['sfx'])]
    if a.audio=='v1':
        for group,kind in [('bgm','Bgm'),('sfx','Sfx'),('cues','Cue')]:
            for i,s in enumerate(audio[group]):
                id=data['factions'].index(s['faction'])*5+['frontier','battle','assault','boss','awakening'].index(s['role']) if group=='bgm' else i
                install(kind,id,'/ChaosHead/audio/'+s['wav'],(ROOT/'assets/audio'/s['wav']).read_bytes())
    else:
        sys.path.insert(0,str(ROOT/'tools/audio_v2'));import device_audio
        stale=out/'ChaosHead/audio'
        if stale.is_dir():shutil.rmtree(stale)  # v1 の WAV（勢力ごとのフォルダ）を残さない。音のフォルダだけ消す
        for kind,id,path,raw in device_audio.render(ROOT):install(kind,id,path,raw)
    rows=[]
    for r in sorted(records,key=lambda r:(r['kind'],r['id'])):
        rows.append(struct.pack('<HHII96s32s',r['kind'],r['id'],r['bytes'],r['crc'],r['path'].encode(),bytes.fromhex(r['sha256'])))
    blob=b''.join(rows);assert len(records)<=2048 and len({(r['kind'],r['id']) for r in records})==len(records)
    manifest=struct.pack('<4sHHIII',b'CHMF',1,len(records),len(blob),zlib.crc32(blob),data['catalogCrc'])+blob
    (out/'ChaosHead/manifest.bin').write_bytes(manifest)
    (out/'ChaosHead/manifest.json').write_text(json.dumps(dict(version=1,catalogCrc=data['catalogCrc'],records=records),indent=2)+'\n')
    lines=['#pragma once','#include "../AssetFormat.h"','namespace chaos {','struct ImageDef{uint16_t kind,id,w,h,frames;int16_t pivotX,pivotY;};','constexpr ImageDef kImages[]={']
    lines+=[' {'+','.join(map(str,r))+'},' for r in sorted(images)];lines+=['};','inline const ImageDef*imageDef(AssetKind kind,uint16_t id){for(const auto&d:kImages)if(d.kind==uint16_t(kind)&&d.id==id)return &d;return nullptr;}','constexpr const char*kSoundNames[]={'+','.join(json.dumps(n) for n,i in audio_defs)+'};','inline int soundId(const char*name){for(size_t i=0;i<sizeof(kSoundNames)/sizeof(kSoundNames[0]);i++)if(!strcmp(name,kSoundNames[i]))return i;return -1;}','}']
    (ROOT/'runtime/generated/Images.h').write_text('\n'.join(lines)+'\n')
    print(f'Installed {len(records)} indexed SD assets, {sum(r["bytes"] for r in records):,} bytes; {sum(1 for u in data["units"] if art_set.redesigned(u["key"]))} redesigned bodies, originals untouched in assets/')
if __name__=='__main__':main()
