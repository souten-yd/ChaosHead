"""Draw the redesigned units into assets/redesign/ (the originals stay untouched).

    python3 tools/build_redesign.py            # every finished faction
    python3 tools/build_redesign.py human-ally # one faction

Per unit: sprites/<faction>/NN.png (384x48, eight frames like the originals),
sd/ChaosHead/units/<faction>/NN.rgb (36864 bytes, RGB565 LE, key 0xf81f) and, for units
drawn from the parts book, rigs/<faction>/NN.json: which pixels form each joint part, the
pivots, the parent chain and the weapon/shoulder/rear/core sockets (right-facing
coordinates, like preview/combat-profiles.json).  manifest.json lists what is covered;
tools/art_set.py switches the pipeline to these files.
"""
from pathlib import Path
from PIL import Image
import argparse,hashlib,json,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from redesign.px import Cv,to_rgb565,W,H
from redesign.factions import BY_KEY
import build_joint_rigs as B
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/redesign'
BOB=[0,0,1,1,0,0,1,1]      # the fallback 8 frames: whole-sprite bob, as in the originals

def kits():
    """faction -> (count, draw(cv, id), key prefix)."""
    from redesign import union
    table={'human-ally':(100,union.draw,'ally')}
    for name,faction,prefix,count in (('rebel','human-enemy','enemy',100),('hybrid','hybrid','hybrid',40)):
        try:module=__import__('redesign.'+name,fromlist=['draw'])
        except ImportError:continue
        table[faction]=(count,module.draw,prefix)
    return table

def rig_spec(cv,image_right):
    """Authored joint parts from the canvas ownership map (right-facing)."""
    alpha=image_right.getchannel('A');solid={(x,y) for y in range(H) for x in range(W) if alpha.getpixel((x,y))>=128}
    owners=cv.owners();assert set(owners)>=solid
    names=[p['name'] for p in cv.parts];parts=[];index={}
    for i,p in enumerate(cv.parts):
        own={q for q in solid if owners[q]==i+1}
        if len(own)<3:continue          # fully painted over: stays with the body
        parent=index.get(p['parent'],-1) if p['parent'] else -1
        index[p['name']]=len(parts)
        parts.append(dict(name=p['name'],role=p['role'],phase=p['phase'],parent=parent,pivot=p['pivot'],under=p['under'],runs=B.runs(own)))
    # A part keeps its main piece; scraps cut off by later drawing go back to the rigid body.
    for q in parts:
        own=B.from_runs(q['runs']);groups=B.components(own)
        if len(groups)>1:
            others=B.grow(solid-own,1);own=groups[0]|set().union(*[g for g in groups[1:] if not g&others]);q['runs']=B.runs(own)
    for name in ('weapon','shoulder','rear','core'):assert name in cv.sockets,name
    names_kept=[q['name'] for q in parts]
    sockets={}
    for name,(x,y) in cv.sockets.items():
        # Sockets sit on an opaque pixel; the weapon socket stays on the part it was declared in.
        want=owners.get((x,y)) if name=='weapon' else None;held=B.from_runs(parts[names_kept.index(cv.parts[want-1]['name'])]['runs']) if want and cv.parts[want-1]['name'] in names_kept else None
        pool=list(held or solid)
        sockets[name]=list(min(pool,key=lambda q:(q[0]-x)**2+(q[1]-y)**2))
    return dict(version=1,sockets=sockets,parts=parts)

def fall_room(cv,kind):
    """Machine bipeds fall backwards when destroyed (root rotation about the rear foot).  Tall
    units are moved forward in the cell so that the whole fall stays inside the 96x96 pose canvas."""
    if kind!='biped':return 0
    pixels=list(cv.owners());x0=min(p[0] for p in pixels);x1=max(p[0] for p in pixels);y1=max(p[1] for p in pixels);worst=0
    for rot,dx in zip([0,-4,-10,-22,-40,-60,-76,-80],[0,0,1,2,4,6,8,8]):
        a=math.radians(rot);c=math.cos(a);s=math.sin(a)
        worst=min(worst,min(x0+c*(x-x0)-s*(y-y1)+dx for x,y in pixels))
    need=math.ceil(-20-worst)
    if need>46-x1:print(f'  too tall to fall inside the pose canvas by {need-(46-x1)} px (box x {x0}-{x1}, top {min(p[1] for p in pixels)})')
    return max(0,min(46-x1,need))

def build_kit(faction,only=None):
    count,draw,prefix=kits()[faction];f=BY_KEY[faction];enemy=f['side']=='enemy';entries=[]
    for uid in range(count):
        cv=Cv();draw(cv,uid);print(end=f'{faction} {uid:02}\r');cv.shift(fall_room(cv,B.movement(dict(faction=faction,id=uid))));right=cv.render(f['pal']);image=right.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if enemy else right
        sheet=Image.new('RGBA',(W*8,H),(0,0,0,0))
        for i,dy in enumerate(BOB):sheet.alpha_composite(image,(i*W,0)) if not dy else sheet.paste(image.crop((0,0,W,H-dy)),(i*W,dy))
        raw=b''.join(to_rgb565(sheet.crop((i*W,0,(i+1)*W,H))) for i in range(8));assert len(raw)==36864
        rel=dict(sheet=f'sprites/{faction}/{uid:02}.png',rgb=f'sd/ChaosHead/units/{faction}/{uid:02}.rgb',rig=f'rigs/{faction}/{uid:02}.json')
        for path in rel.values():(OUT/path).parent.mkdir(parents=True,exist_ok=True)
        sheet.save(OUT/rel['sheet']);(OUT/rel['rgb']).write_bytes(raw)
        (OUT/rel['rig']).write_text(json.dumps(rig_spec(cv,right),separators=(',',':'))+'\n')
        entries.append(dict(key=f'{prefix}-{uid:02}',faction=faction,id=uid,source='kit',width=48,height=48,frames=8,sha256=hashlib.sha256(raw).hexdigest(),**rel))
    return entries

def main():
    p=argparse.ArgumentParser();p.add_argument('factions',nargs='*');a=p.parse_args()
    path=OUT/'manifest.json';whole=json.loads(path.read_text()) if path.exists() else {};old=whole.get('units',[]);extra={k:whole[k] for k in ('scenery','weapons') if k in whole}
    todo=a.factions or list(kits())+['refinish','scenery','weapons']
    for faction in todo:
        if faction=='scenery':      # fortress hulls and parts, backgrounds
            from redesign import fortress
            extra['scenery']=fortress.build(OUT);print('scenery: 10 hulls,',extra['scenery']['baseParts'],'fortress parts, 4 backgrounds');continue
        if faction=='weapons':
            from redesign import weapons
            extra['weapons']=dict(parts=weapons.build(OUT));print('weapons:',extra['weapons']['parts'],'overlay parts');continue
        if faction=='refinish':
            from redesign import refinish
            new=refinish.build(OUT)
        else:new=build_kit(faction)
        keys={e['key'] for e in new};old=[e for e in old if e['key'] not in keys]+new
        print(f'{faction}: {len(new)} units')
    order={f['key']:f['id'] for f in BY_KEY.values()}
    old.sort(key=lambda e:(order[e['faction']],e['id']))
    path.write_text(json.dumps(dict(version=1,format='48x48, 8 frames, RGB565 LE, transparent 0xf81f; enemies face left like the originals',units=old,**extra),ensure_ascii=False,indent=1)+'\n')
    print(f'assets/redesign: {len(old)} units listed')
if __name__=='__main__':main()
