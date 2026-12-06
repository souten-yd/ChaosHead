"""Derive articulated sprite layers without altering any original artwork.
Rectangular/circular extraction keeps source pixels; pivot transforms generate
35 explicit poses for MCU loading. Automatic rig quality remains reviewable.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops
import argparse,hashlib,json,math,struct
ROOT=Path(__file__).resolve().parents[1]
CLIPS=[dict(name='Idle',first=0,count=4,fps=4,loop=True),dict(name='Move',first=4,count=8,fps=12,loop=True),dict(name='Attack',first=12,count=8,fps=16,loop=False),dict(name='Hit',first=20,count=3,fps=15,loop=False),dict(name='Death',first=23,count=8,fps=12,loop=False),dict(name='Victory',first=31,count=4,fps=8,loop=True)]
IDENTITY=(1,0,0,0,1,0)
def mul(a,b):
    return (a[0]*b[0]+a[1]*b[3],a[0]*b[1]+a[1]*b[4],a[0]*b[2]+a[1]*b[5]+a[2],a[3]*b[0]+a[4]*b[3],a[3]*b[1]+a[4]*b[4],a[3]*b[2]+a[4]*b[5]+a[5])
def rotation(p,angle):
    a=math.radians(angle);c=math.cos(a);s=math.sin(a);x,y=p
    return(c,-s,x-c*x+s*y,s,c,y-s*x-c*y)
def point(m,p):return [m[0]*p[0]+m[1]*p[1]+m[2],m[3]*p[0]+m[4]*p[1]+m[5]]
def inverse(m):
    a,b,x,c,d,y=m;det=a*d-b*c
    return(d/det,-b/det,(b*y-d*x)/det,-c/det,a/det,(c*x-a*y)/det)
def movement(u):
    f=u['faction'];i=u['id'];r=i//5
    if f.startswith('human-'):return ['biped','biped','biped','biped','tracks','hover','quadruped','biped','quadruped','biped'][i//10]
    if f=='wildlife':return ['biped','quadruped','quadruped','fly','serpent','quadruped','quadruped','quadruped','serpent','quadruped'][i//5]
    if f=='hybrid':return 'tracks' if i>=35 else 'biped'
    if f.startswith('ally-'):
        if r==1:return 'biped'
        if f=='ally-verdant' and i in (0,15,16,18):return 'quadruped'
        return 'hover'
    return ['fly' if f=='enemy-swarm' else 'hover','biped','quadruped','tracks' if f in ('enemy-iron','enemy-swarm') else 'hover','quadruped' if f=='enemy-abyss' else 'hover','biped' if f=='enemy-iron' else 'hover'][r]
def make_rig(u,image):
    a=image.getchannel('A');box=a.point(lambda v:255 if v>=128 else 0).getbbox();x0,y0,x1,y1=box;w=x1-x0;h=y1-y0;cx=(x0+x1)/2;kind=movement(u);parts=[]
    occupied=[(x,y) for y in range(48) for x in range(48) if a.getpixel((x,y))>=128]
    def snap(x,y):return list(min(occupied,key=lambda p:(p[0]-x)**2+(p[1]-y)**2))
    def limb(name,rect,pivot,parent=-1,phase=0,shape='rect'):
        mask=Image.new('L',(48,48));d=ImageDraw.Draw(mask)
        if shape=='circle':d.ellipse(tuple(round(v) for v in rect),fill=255)
        else:d.rectangle(tuple(round(v) for v in rect),fill=255)
        mask=ImageChops.multiply(mask,a.point(lambda v:255 if v>=128 else 0))
        if not mask.getbbox() or sum(v>0 for v in mask.getdata())<3:return -1
        parts.append(dict(name=name,region=[round(v) for v in rect],shape=shape,pivot=snap(*pivot),parent=parent,phase=phase))
        return len(parts)-1
    if kind in ('biped','quadruped'):
        ly=round(y0+h*(.64 if kind=='biped' else .61));knee=round((ly+y1)/2)
        divisions=2 if kind=='biped' else 3
        for leg in range(divisions):
            left=x0+w*leg/divisions;right=x0+w*(leg+1)/divisions
            mid=(left+right)/2
            parent=limb(f'leg{leg}_upper',[left,ly,right,knee+1],(mid,ly),phase=leg%2)
            limb(f'leg{leg}_lower',[left,knee-1,right,y1],(mid,knee),parent=parent,phase=leg%2)
        if kind=='biped':
            ay=round(y0+h*.44);ey=round(y0+h*.61);elbow=cx+w*.2
            parent=limb('arm_upper',[cx+1,ay,elbow+1,ey],(cx+1,ay),phase=1)
            limb('arm_fore',[elbow-1,ay,x1,ey],(elbow,ay+2),parent=parent,phase=1)
        elif u['kind']=='organic':limb('tail',[x0,y0+h*.38,x0+w*.2,y0+h*.68],(x0+w*.2,y0+h*.55))
    elif kind=='tracks':
        radius=min(4,max(2,h*.1));cy=y1-radius-1
        for j in range(3):
            xx=x0+w*(.24+j*.25);limb(f'wheel{j}',[xx-radius,cy-radius,xx+radius,cy+radius],(xx,cy),phase=j,shape='circle')
        limb('turret',[cx,y0,x1,y0+h*.48],(cx+1,y0+h*.45))
    elif kind in ('fly','hover'):
        limb('wing',[x0,y0,cx,y0+h*.52],(cx,y0+h*.48))
        limb('stabilizer',[x0,y0+h*.55,x0+w*.35,y1],(x0+w*.35,y0+h*.58),phase=1)
    else:
        limb('tail',[x0,y0,cx-w*.16,y1],(cx-w*.17,y0+h*.52))
        limb('spine',[cx-w*.18,y0,cx+w*.16,y1],(cx+w*.17,y0+h*.52),phase=1)
    if not parts:limb('appendage',[x0,y0,cx,(y0+y1)/2],(cx,(y0+y1)/2))
    return dict(kind=kind,parts=parts,clips=CLIPS,review='automatic pixel-preserving rig; per-character artistic refinement remains reviewable')
def pose(rig,state,f):
    t=f/max(1,next(c['count'] for c in CLIPS if c['name']==state)-1);cycle=2*math.pi*f/(8 if state=='Move' else 4)
    dy=-round(abs(math.sin(cycle))*1) if state=='Move' else 0
    root=IDENTITY
    if state=='Hit':root=mul((1,0,-round(math.sin(t*math.pi)*3),0,1,0),rotation((24,43),-math.sin(t*math.pi)*8))
    elif state=='Death':root=mul((1,0,t*4,0,1,t*5),rotation((24,43),t*62))
    elif state=='Victory':root=mul((1,0,0,0,1,-abs(math.sin(cycle))*2),rotation((24,43),math.sin(cycle)*3))
    else:root=(1,0,0,0,1,dy)
    matrices=[]
    for part in rig['parts']:
        name=part['name'];sign=-1 if part['phase']%2 else 1;angle=0
        if state=='Idle':angle=math.sin(cycle)*1.5*sign
        elif state=='Move':
            if 'wheel' in name:angle=f*45
            elif 'lower' in name:angle=max(0,math.sin(cycle)*sign)*30
            elif 'leg' in name:angle=math.sin(cycle)*22*sign
            elif 'wing' in name:angle=math.sin(cycle)*12
            else:angle=math.sin(cycle)*7*sign
        elif state=='Attack':angle=math.sin(t*math.pi)*(-18 if 'arm' in name else 7)*sign
        elif state=='Hit':angle=math.sin(t*math.pi)*10*sign
        elif state=='Death':angle=t*25*sign
        elif state=='Victory':angle=math.sin(cycle)*(-12 if 'arm' in name or 'wing' in name else 5)*sign
        parent=matrices[part['parent']] if part['parent']>=0 else root
        matrices.append(mul(parent,rotation(part['pivot'],angle)))
    return root,matrices

def encode_rgb(im):
    raw=bytearray()
    for r,g,b,a in im.getdata():
        v=((r>>3)<<11)|((g>>2)<<5)|(b>>3) if a>=128 else 0xf81f
        if a>=128 and v==0xf81f:v=0xf81e
        raw+=struct.pack('<H',v)
    return bytes(raw)

def rle(raw):
    values=struct.unpack('<'+'H'*(len(raw)//2),raw);out=bytearray();last=values[0];count=0
    for value in values:
        if value==last and count<65535:count+=1
        else:out+=struct.pack('<HH',count,last);last=value;count=1
    out+=struct.pack('<HH',count,last);return bytes(out)
def frame_block(frames):
    encoded=[rle(raw) for raw in frames];offset=4*(len(encoded)+1);offsets=[offset]
    for raw in encoded:offset+=len(raw);offsets.append(offset)
    return struct.pack('<'+'I'*len(offsets),*offsets)+b''.join(encoded)
def build_unit(u,destination):
    src=(ROOT/'preview'/u['sheet']).resolve();original=Image.open(src).convert('RGBA').crop((0,0,48,48))
    image=original.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if u['side']=='enemy' else original
    rig=make_rig(u,image);masks=[];torso_mask=Image.new('L',(48,48),255)
    for part in rig['parts']:
        mask=Image.new('L',(48,48));draw=ImageDraw.Draw(mask)
        (draw.ellipse if part['shape']=='circle' else draw.rectangle)(part['region'],fill=255)
        masks.append(mask);torso_mask=ImageChops.subtract(torso_mask,mask)
    # Preserve a two-pixel socket overlap on the torso to hide seams during rotation.
    for p in rig['parts']:
        if p['parent']<0:
            x,y=p['pivot'];ImageDraw.Draw(torso_mask).ellipse((x-1,y-1,x+1,y+1),fill=255)
    masks=[torso_mask]+masks
    layers=[]
    for mask in masks:
        layer=image.copy();layer.putalpha(ImageChops.multiply(image.getchannel('A'),mask));layers.append(layer)
    allposes=[]
    for clip in CLIPS:
        for f in range(clip['count']):allposes.append(pose(rig,clip['name'],f))
    descriptors=[];payload=[];ports=[]
    mount=u['sockets']['weapon'];port_part=-1
    for i,p in enumerate(rig['parts']):
        if masks[i+1].getpixel(tuple(mount)) and ('arm' in p['name'] or 'turret' in p['name']):port_part=i
    for root,matrices in allposes:
        matrix=matrices[port_part] if port_part>=0 else root;px,py=point(matrix,mount);angle=math.degrees(math.atan2(matrix[3],matrix[0]));ports.append((round(47-px if u['side']=='enemy' else px),round(py),round(-angle if u['side']=='enemy' else angle)))
    for part_index,layer in enumerate(layers):
        frames=[]
        for root,matrices in allposes:
            m=root if part_index==0 else matrices[part_index-1];m=mul((1,0,24,0,1,24),m)
            frame=layer.transform((96,96),Image.Transform.AFFINE,inverse(m),Image.Resampling.NEAREST)
            if u['side']=='enemy':frame=frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            frames.append(frame)
        boxes=[im.getbbox() for im in frames if im.getbbox()]
        if not boxes:continue
        box=(min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes))
        unique=[];indices={};mapping=[]
        for im in frames:
            raw=encode_rgb(im.crop(box));digest=hashlib.sha256(raw).digest()
            if digest not in indices:indices[digest]=len(unique);unique.append(raw)
            mapping.append(indices[digest])
        descriptors.append((box[0]-24,box[1]-24,box[2]-box[0],box[3]-box[1],len(unique),mapping));payload.append(frame_block(unique))
    header_bytes=16+len(descriptors)*52+35*6;offset=header_bytes;records=bytearray()
    for (x,y,w,h,n,mapping),raw in zip(descriptors,payload):
        records+=struct.pack('<hhHHH2xI35B1x',x,y,w,h,n,offset,*mapping);offset+=len(raw)
    header=struct.pack('<4sHHHHI',b'CHR1',1,35,len(descriptors),1,offset)
    binary=header+records+b''.join(struct.pack('<hhh',*p) for p in ports)+b''.join(payload)
    assert len(binary)==offset and len(descriptors)>=2 and max(len(p) for p in payload)>0
    destination.parent.mkdir(exist_ok=True,parents=True);destination.write_bytes(binary)
    # Rest pose must reconstruct every source opaque pixel, except source alpha quantization.
    return rig,dict(key=u['key'],parts=len(descriptors),poses=35,bytes=len(binary),sha256=hashlib.sha256(binary).hexdigest())

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'.runtime/rigs');a=p.parse_args()
    units=json.loads((ROOT/'preview/combat-profiles.json').read_text())['units'];rigs={};stats=[]
    for u in units:
        rig,stat=build_unit(u,a.output/u['faction']/f'{u["id"]:02}.chr');rigs[u['key']]=rig;stats.append(stat)
    (ROOT/'runtime/joints.json').write_text(json.dumps(dict(version=1,clips=CLIPS,units=rigs),ensure_ascii=False,separators=(',',':'))+'\n')
    a.output.mkdir(exist_ok=True,parents=True);(a.output/'manifest.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(f'Built {len(stats)} articulated rigs, {sum(s["parts"] for s in stats)} parts, 35 poses each, {sum(s["bytes"] for s in stats):,} bytes')
if __name__=='__main__':main()
