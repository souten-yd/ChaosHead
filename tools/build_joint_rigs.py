"""Derive articulated sprite layers without altering any original artwork.

Every layer is a mask over the original pixels, so the rest pose is the source
image.  Limbs are found from the silhouette (ground-touching leg components,
the turret above the hull deck, thin appendages left by a morphological
opening, body slabs for serpents) instead of fixed bounding-box rectangles.
Motion is table driven: `motion_tables()` is the single source for the browser
renderer (runtime/joints.json) and for the 35 baked poses of the MCU files.
`tools/check_joint_rigs.py` inspects every pose; parts that would detach or
crack are damped or merged back into their parent before anything is written.
"""
from pathlib import Path
from PIL import Image,ImageChops
import argparse,hashlib,json,math,struct,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import art_set
ROOT=Path(__file__).resolve().parents[1]
CLIPS=[dict(name='Idle',first=0,count=4,fps=4,loop=True),dict(name='Move',first=4,count=8,fps=12,loop=True),dict(name='Attack',first=12,count=8,fps=16,loop=False),dict(name='Hit',first=20,count=3,fps=15,loop=False),dict(name='Death',first=23,count=8,fps=12,loop=False),dict(name='Victory',first=31,count=4,fps=8,loop=True)]
IDENTITY=(1,0,0,0,1,0)
GROUND_ROW=44          # cell row of the battlefield baseline for airborne units
UNDERLAY=2             # child pixels kept under the parent near a joint

# ---------------------------------------------------------------- matrices
def mul(a,b):
    return (a[0]*b[0]+a[1]*b[3],a[0]*b[1]+a[1]*b[4],a[0]*b[2]+a[1]*b[5]+a[2],a[3]*b[0]+a[4]*b[3],a[3]*b[1]+a[4]*b[4],a[3]*b[2]+a[4]*b[5]+a[5])
def rotation(p,angle):
    a=math.radians(angle);c=math.cos(a);s=math.sin(a);x,y=p
    return(c,-s,x-c*x+s*y,s,c,y-s*x-c*y)
def scaling(p,sx,sy):
    x,y=p;return(sx,0,x-sx*x,0,sy,y-sy*y)
def translation(x,y):return(1,0,x,0,1,y)
def point(m,p):return [m[0]*p[0]+m[1]*p[1]+m[2],m[3]*p[0]+m[4]*p[1]+m[5]]
def inverse(m):
    a,b,x,c,d,y=m;det=a*d-b*c
    return(d/det,-b/det,(b*y-d*x)/det,-c/det,a/det,(c*x-a*y)/det)

# ---------------------------------------------------------------- locomotion (unchanged identities)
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

# ---------------------------------------------------------------- motion tables
def _k(values,f):return values[min(f,len(values)-1)]
def root_motion(key,state,f,n):
    """[dx,dy,rotation,sx,sy,pivot,drop]; pivot 0 centre-bottom, 1 rear-bottom, 2 front-bottom, 3 centre."""
    kind,_,bio=key.partition('-');bio=bool(bio);c=2*math.pi*f/n;s=math.sin(c);dx=dy=rot=drop=0.;sx=sy=1.;pv=0
    breathe=bio and kind!='serpent'
    if kind in('biped','quadruped'):
        if state=='Idle':
            dy=.5-.5*math.cos(c)
            if breathe:sy=1+.035*s;sx=1-.02*s
        elif state=='Move':
            rot=2. if kind=='biped' else 1.5*s        # the ground lock turns the stride into the body's rise and fall
            if breathe:sx=1+.04*math.sin(2*c);sy=1-.03*math.sin(2*c)
        elif state=='Attack':
            if kind=='biped':dx=_k([0,-1,-1,2,2,1,0,0],f);rot=_k([0,-3,-5,4,3,1,0,0],f)
            else:dx=_k([0,-2,-3,3,4,2,1,0],f);rot=_k([0,-3,-5,5,4,2,0,0],f)
            if breathe:sx=_k([1,.96,.93,1.1,1.06,1.02,1,1],f);sy=_k([1,1.03,1.06,.94,.97,.99,1,1],f)
        elif state=='Hit':
            dx=_k([-1,-3,-1],f);rot=_k([-4,-9,-3],f) if kind=='biped' else _k([-3,-6,-2],f)
            if breathe:sx=_k([.97,.93,.98],f)
        elif state=='Death':
            if kind=='biped' and not bio:pv=1;rot=_k([0,-4,-10,-22,-40,-60,-76,-80],f);dx=_k([0,0,1,2,4,6,8,8],f)
            else:
                rot=_k([0,1,2,3,4,5,5,5],f)
                if bio:sy=_k([1,1,.98,.94,.88,.8,.76,.75],f);sx=_k([1,1,1.01,1.02,1.04,1.06,1.07,1.07],f)
        elif state=='Victory':
            if kind=='biped':dy=-1.5*abs(s)
            else:pv=1;rot=-3*(1-math.cos(c))
            if breathe:sy=1+.04*s
    elif kind=='tracks':
        if state=='Idle':dy=.4*(.5-.5*math.cos(2*c))
        elif state=='Move':dy=_k([0,0,-1,0,0,0,-1,0],f%8);rot=1.5*math.sin(2*c)
        elif state=='Attack':pv=1;dx=_k([0,0,1,-2,-2,-1,0,0],f);rot=_k([0,0,1,-4,-2.5,-1,.5,0],f)
        elif state=='Hit':pv=1;dx=_k([-1,-2,-1],f);rot=_k([-2,-4,-1],f)
        elif state=='Death':dx=_k([1,-1,1,0,0,0,0,0],f);dy=_k([0,0,1,1,2,2,2,2],f);rot=_k([0,0,1,2,3,4,4,4],f);sy=_k([1,1,.98,.95,.92,.9,.9,.9],f)
        elif state=='Victory':dy=-.5*(1-math.cos(c))
    elif kind=='fly':
        pv=3
        if state=='Idle':dy=2*s;rot=1-math.cos(c)
        elif state=='Move':dy=2.5*s;rot=6+2*math.sin(c+1)
        elif state=='Attack':rot=_k([0,-6,-10,10,14,8,3,0],f);dy=_k([0,-2,-4,1,3,2,1,0],f);dx=_k([0,-1,-2,3,4,2,1,0],f)
        elif state=='Hit':rot=_k([-6,-14,-5],f);dy=_k([-1,-2,-1],f);dx=_k([-2,-4,-2],f)
        elif state=='Death':rot=_k([0,12,30,55,85,120,150,165],f);drop=_k([0,.03,.1,.22,.4,.62,.85,1],f);dx=_k([0,1,2,3,4,5,6,6],f)
        elif state=='Victory':rot=-8*s;dy=-2-2*math.sin(c+1)
        if bio and state in('Idle','Move'):sx=1+.03*s;sy=1-.03*s
    elif kind=='hover':
        pv=3
        if state=='Idle':dy=1.5*s;rot=.6*(1-math.cos(c))
        elif state=='Move':dy=1.2*s;rot=5+math.sin(c+1)
        elif state=='Attack':dx=_k([0,1,1,-3,-2,-1,0,0],f);rot=_k([0,2,3,-6,-3,-1,1,0],f);dy=_k([0,0,0,-1,0,1,0,0],f)
        elif state=='Hit':dx=_k([-2,-4,-2],f);rot=_k([-5,-10,-4],f);dy=_k([0,-1,0],f)
        elif state=='Death':dy=_k([0,-1,1,0,0,0,0,0],f);drop=_k([0,0,.05,.2,.45,.75,1.04,1],f);rot=_k([0,-4,6,14,22,28,30,30],f);dx=_k([0,0,1,2,3,3,3,3],f)
        elif state=='Victory':dy=-2+2*math.cos(c);rot=6*s
    elif kind=='serpent':
        pv=1
        if state=='Idle':sy=1+.03*s
        elif state=='Move':sx=1+.07*s;sy=1-.04*s
        elif state=='Attack':sx=_k([1,.94,.88,1.14,1.1,1.04,1,1],f);sy=_k([1,1.04,1.08,.94,.96,.98,1,1],f)
        elif state=='Hit':sx=_k([.96,.92,.97],f)
        elif state=='Death':sy=_k([1,1,.96,.9,.8,.7,.62,.6],f);sx=_k([1,1,1.02,1.05,1.1,1.14,1.16,1.16],f)
        elif state=='Victory':sy=1.05+.02*s
    if pv==0 and rot and kind in('biped','quadruped','tracks'):pv=1 if rot<0 else 2     # rock on the heel or the toe, never through the ground
    return [dx,dy,rot,sx,sy,pv,drop]

def part_motion(key,role,phase,state,f,n):
    """[angle,tx,ty,sx,sy] in the parent's frame.  Leg phase: bit0 gait parity, bit1 front leg."""
    kind,_,bio=key.partition('-');bio=bool(bio);c=2*math.pi*f/n;s=math.sin(c);angle=tx=ty=0.;sx=sy=1.
    parity=phase&1;front=bool(phase&2);theta=c+math.pi*parity;sign=-1 if parity else 1
    if role=='leg_upper':
        if state=='Idle':ty=-(.5-.5*math.cos(c))          # feet stay planted while the body settles
        elif state=='Move':angle=(21 if kind=='biped' else 18)*math.sin(theta)
        elif state=='Attack':angle=_k([0,3,5,-5,-4,-1,0,0],f) if kind=='biped' else _k([0,-6,-10,12,12,6,2,0],f)
        elif state=='Hit':angle=_k([-4,-8,-3],f)
        elif state=='Death':
            if kind=='biped' and not bio:angle=_k([0,-10,-22,-30,-36,-38,-38,-38],f)*(1 if front else .6)
            else:angle=(-1 if front else 1)*_k([0,10,25,45,65,72,70,70],f)
        elif state=='Victory' and kind=='quadruped' and front:angle=6*(1-math.cos(c))
    elif role=='leg_lower':
        if state=='Move':angle=(30 if kind=='biped' else 22)*max(0,-math.cos(theta))
        elif state=='Attack' and kind=='biped':angle=_k([0,2,4,-2,-1,0,0,0],f)
        elif state=='Death' and kind=='biped' and not bio:angle=_k([0,14,28,38,43,45,45,45],f)
    elif role=='arm':
        if state=='Idle':angle=2*s
        elif state=='Move':angle=5*math.sin(c+math.pi)
        elif state=='Attack':angle=_k([0,-6,-12,5,3,-2,-1,0],f);tx=_k([0,0,-1,-3,-2,-1,0,0],f)
        elif state=='Hit':angle=_k([8,14,5],f)
        elif state=='Death':angle=_k([0,-10,-22,-34,-44,-52,-55,-55],f) if not bio else _k([0,6,14,22,30,34,36,36],f)
        elif state=='Victory':angle=-16+6*math.cos(c)
    elif role=='turret':
        if state=='Idle':angle=1.5*s
        elif state=='Move':angle=-1.5*math.sin(2*c-.8)
        elif state=='Attack':angle=_k([0,-3,-5,-7,-4,-2,-1,0],f);tx=_k([0,1,1,-3,-3,-2,-1,0],f)
        elif state=='Hit':angle=_k([3,6,2],f)
        elif state=='Death':angle=_k([0,-8,-30,-60,-95,-125,-150,-160],f);tx=_k([0,0,-2,-5,-8,-10,-12,-13],f);ty=_k([0,-2,-7,-10,-10,-7,-2,3],f)
        elif state=='Victory':angle=-5*(1-math.cos(c))
    elif role=='wheel':
        if state=='Move':angle=45.*f
        elif state=='Attack':angle=_k([0,0,10,-25,-30,-20,-8,0],f)
        elif state=='Death':ty=_k([0,0,0,1,1,1,1,1],f)
    elif role=='wing':
        flap=bio or kind=='fly'
        if state=='Idle':angle=(10 if flap else 3)*s;sy=1-.18*(.5-.5*math.cos(c)) if bio else 1
        elif state=='Move':angle=(16 if flap else 5)*math.sin(2*c);sy=1-.35*(.5+.5*math.sin(2*c)) if bio else 1
        elif state=='Attack':angle=_k([0,-10,-18,12,8,0,-4,0],f)*(1 if flap else .4)
        elif state=='Hit':angle=_k([10,20,8],f)*(1 if flap else .4)
        elif state=='Death':angle=_k([0,10,20,30,38,42,45,45],f)*(1 if flap else .5);sy=_k([1,.95,.9,.85,.8,.75,.7,.7],f) if bio else 1
        elif state=='Victory':angle=(14 if flap else 5)*s
    elif role=='rotor':
        if state in('Idle','Move','Victory','Attack'):sx=1-.45*(f%2)
        elif state=='Hit':sx=_k([.6,1,.6],f)
        elif state=='Death':sx=_k([.55,1,.6,1,.75,1,1,1],f);angle=_k([0,0,4,8,14,18,20,20],f)
    elif role=='fin':
        if state=='Idle':angle=4*(math.sin(c+phase)-math.sin(phase))
        elif state=='Move':angle=-8+4*math.sin(2*c+phase)
        elif state=='Attack':angle=_k([0,-4,-6,10,6,2,0,0],f)
        elif state=='Hit':angle=_k([6,12,5],f)
        elif state=='Death':angle=_k([0,4,8,14,20,24,25,25],f)
        elif state=='Victory':angle=8*s
    elif role=='pod':
        if state=='Idle':angle=3*(math.sin(c+1.5+phase)-math.sin(1.5+phase))
        elif state=='Move':angle=8+3*math.sin(2*c+phase)
        elif state=='Attack':angle=_k([0,3,5,-8,-5,-2,0,0],f)
        elif state=='Hit':angle=_k([-6,-12,-5],f)
        elif state=='Death':angle=sign*_k([0,4,10,18,26,32,35,35],f)
        elif state=='Victory':angle=6*math.sin(c+phase)
    elif role=='float':
        if state=='Idle':ty=1.5*(math.sin(c+2.1*phase)-math.sin(2.1*phase))
        elif state in('Move','Victory'):ty=1.5*math.sin(c+2.1*phase);tx=.6*math.cos(c+2.1*phase) if state=='Move' else 0
        elif state=='Attack':tx=_k([0,-1,-2,2,2,1,0,0],f)
        elif state=='Hit':tx=_k([-1,-3,-1],f);ty=_k([-1,-2,0],f)*sign
        elif state=='Death':tx=sign*_k([0,1,2,3,4,5,6,6],f);ty=_k([0,-1,-1,0,2,5,8,9],f);angle=sign*_k([0,8,20,35,50,62,70,72],f)
    elif role=='tail':
        if state=='Idle':angle=6*s
        elif state=='Move':angle=10*math.sin(c+1)
        elif state=='Attack':angle=_k([0,10,16,-12,-8,0,4,0],f)
        elif state=='Hit':angle=_k([-8,-14,-5],f)
        elif state=='Death':angle=_k([0,5,10,18,25,30,32,32],f)
        elif state=='Victory':angle=12*s
    elif role=='head':
        if state=='Idle':angle=2*(math.sin(c+1.5)-math.sin(1.5))
        elif state=='Move':angle=3*math.sin(2*c)
        elif state=='Attack':angle=_k([0,-8,-14,12,8,2,0,0],f);tx=_k([0,-1,-1,2,2,1,0,0],f)
        elif state=='Hit':angle=_k([-6,-12,-4],f)
        elif state=='Death':angle=_k([0,4,10,16,22,26,28,28],f)
        elif state=='Victory':angle=-4*(1-math.cos(c))
    elif role=='seg':
        lag=phase
        if state=='Idle':angle=3*(math.sin(c-.9*lag)+math.sin(.9*lag))
        elif state=='Move':angle=8*math.sin(c-1.1*lag)
        elif state=='Attack':angle=_k([0,-6,-10,-1,0,-1,0,0],f)
        elif state=='Hit':angle=_k([-5,-9,-3],f)
        elif state=='Death':angle=_k([-8,-12,-4,-9,-2,2,4,4],f)
        elif state=='Victory':angle=-5-4*math.sin(c-lag)
    return [angle,tx,ty,sx,sy]

def motion_key(rig):return rig['kind']+('-bio' if rig['bio'] else '')
def motion_tables(rigs):
    """Sampled channels per clip; looping clips carry a closing frame for interpolation."""
    wanted={}
    for rig in rigs:
        entry=wanted.setdefault(motion_key(rig),set())
        for p in rig['parts']:entry.add((p['role'],p['phase']))
    tables={}
    for key in sorted(wanted):
        table=dict(root={},parts={})
        for clip in CLIPS:
            frames=range(clip['count']+(1 if clip['loop'] else 0))
            table['root'][clip['name']]=[[round(v,4) for v in root_motion(key,clip['name'],f,clip['count'])] for f in frames]
        for role,phase in sorted(wanted[key]):
            rows={}
            for clip in CLIPS:
                frames=range(clip['count']+(1 if clip['loop'] else 0))
                rows[clip['name']]=[[round(v,4) for v in part_motion(key,role,phase,clip['name'],f,clip['count'])] for f in frames]
            table['parts'][f'{role}:{phase}']=rows
        tables[key]=table
    return tables

def pose(rig,state,f):
    """Matrices of one baked pose: (root, [matrix per part])."""
    key=motion_key(rig);n=next(c['count'] for c in CLIPS if c['name']==state)
    dx,dy,rot,sx,sy,pv,drop=root_motion(key,state,f,n);pivot=rig['anchors'][int(pv)];lock=rig.get('lock',{}).get(state)
    root=mul(mul(translation(dx,dy+drop*rig['drop']+(lock[f] if lock else 0)),rotation(pivot,rot)),scaling(pivot,sx,sy))
    matrices=[]
    for part in rig['parts']:
        angle,tx,ty,px,py=part_motion(key,part['role'],part['phase'],state,f,n)
        parent=matrices[part['parent']] if part['parent']>=0 else root
        matrices.append(mul(mul(mul(parent,translation(tx,ty)),rotation(part['pivot'],angle*part['amp'])),scaling(part['pivot'],px,py)))
    return root,matrices

# ---------------------------------------------------------------- silhouette analysis
def components(pixels,diagonal=True):
    todo=set(pixels);out=[]
    steps=[(-1,0),(1,0),(0,-1),(0,1)]+([(-1,-1),(1,-1),(-1,1),(1,1)] if diagonal else [])
    while todo:
        start=todo.pop();group={start};stack=[start]
        while stack:
            x,y=stack.pop()
            for dx,dy in steps:
                q=(x+dx,y+dy)
                if q in todo:todo.remove(q);group.add(q);stack.append(q)
        out.append(group)
    return sorted(out,key=lambda g:(-len(g),min(g)))
def grow(pixels,radius):
    return {(x+dx,y+dy) for x,y in pixels for dx in range(-radius,radius+1) for dy in range(-radius,radius+1)}
def opening(pixels,radius):
    eroded={p for p in pixels if all((p[0]+dx,p[1]+dy) in pixels for dx in range(-radius,radius+1) for dy in range(-radius,radius+1))}
    return grow(eroded,radius)&pixels
def runs(pixels):
    out=[]
    for y in sorted({p[1] for p in pixels}):
        xs=sorted(p[0] for p in pixels if p[1]==y);start=prev=xs[0]
        for x in xs[1:]+[None]:
            if x is None or x!=prev+1:out+=[y,start,prev];start=x
            prev=x
    return out
def from_runs(values):
    return {(x,values[i]) for i in range(0,len(values),3) for x in range(values[i+1],values[i+2]+1)}
def mask_image(pixels):
    im=Image.new('L',(48,48));px=im.load()
    for x,y in pixels:
        if 0<=x<48 and 0<=y<48:px[x,y]=255
    return im
def middle(values):
    values=sorted(values);return values[len(values)//2]

class Builder:
    """Collects disjoint parts of one silhouette."""
    def __init__(self,main,solid):self.free=set(main);self.parts=[];self.solid=solid
    def add(self,name,role,pixels,pivot,parent=-1,phase=0,under=False,minimum=4,reach=None):
        own=set(pixels)&self.free
        if not own:return -1
        # Never tear pixels off a neighbouring structure: keep the main component and truly isolated bits.
        groups=components(own);others=grow(self.solid-own,1);own=groups[0]|set().union(*[g for g in groups[1:] if not g&others])
        if len(own)<minimum:return -1
        self.free-=own
        if reach is None:reach=max(math.hypot(x-pivot[0],y-pivot[1]) for x,y in own)
        self.parts.append(dict(name=name,role=role,phase=phase,parent=parent,pivot=[round(pivot[0]),round(pivot[1])],under=under,amp=1.0,reach=round(reach,1),own=own))
        return len(self.parts)-1

def find_legs(main,box,kind):
    """Ground-touching components below the highest row where the legs are separate."""
    x0,y0,x1,y1=box;w=x1-x0+1;h=y1-y0+1;cx=(x0+x1)/2
    def ground(y):
        return [c for c in components({p for p in main if p[1]>=y},False) if max(p[1] for p in c)>=y1-1]
    def without_slab(c):
        # A shield or blade standing on the ground at the leading edge: its columns stay filled far
        # above the hip.  Those columns are not a leg; whatever remains of the component may be.
        right=max(p[0] for p in c);top=min(q[1] for q in c);columns=0
        if right<x1-1:return c
        for x in range(right,min(p[0] for p in c)-1,-1):
            rows=0
            for y in range(top-1,y0-1,-1):
                if (x,y) not in main:break
                rows+=1
            if rows<h*.3:break
            columns+=1
        if columns<3:return c
        rest={p for p in c if p[0]<=right-columns-1};groups=[g for g in components(rest,False) if max(p[1] for p in g)>=y1-1]
        return groups[0] if groups else set()
    def plausible(c):
        if len(c)<4:return False
        top=min(q[1] for q in c);span=max(p[0] for p in c)-min(p[0] for p in c)+1
        return span<=w*.55 and sum(1 for p in c if p[1]==top)<=w*.42 and y1-top+1>=3
    chosen=None
    for y in range(y0+round(h*.45),y0+round(h*.82)+1):
        legs=[c for c in map(without_slab,ground(y)) if plausible(c)]
        if len(legs)>=2:chosen=(y,legs);break
    if not chosen:
        # Fused legs: split the lower band at its thinnest interior columns.
        y=y0+round(h*.66);raw=ground(y);trimmed=[without_slab(c) for c in raw]
        if any(len(t)<len(c) for t,c in zip(trimmed,raw)):return y,sorted([c for c in trimmed if plausible(c)],key=lambda c:min(c))
        band={p for p in main if p[1]>=y};xs=sorted({p[0] for p in band})
        if len(xs)<6:return y,[]
        count=2 if kind=='biped' or len(xs)<14 else 3;cuts=[]
        for i in range(1,count):
            centre=xs[0]+(xs[-1]-xs[0])*i/count
            cuts.append(min((x for x in xs if abs(x-centre)<=max(1,len(xs)*.12)),key=lambda x:(sum(1 for p in band if p[0]==x),abs(x-centre))))
        edges=[xs[0]]+cuts+[xs[-1]+1];legs=[{p for p in band if edges[i]<=p[0]<edges[i+1]} for i in range(count)]
        return y,[c for c in legs if len(c)>=4 and max(p[1] for p in c)>=y1-1]
    y,legs=chosen
    limit=2 if kind=='biped' else 4
    if len(legs)>limit:legs=sorted(legs,key=lambda c:abs(sum(p[0] for p in c)/len(c)-cx))[:limit]
    return y,sorted(legs,key=lambda c:min(c))

def add_legs(b,main,box,kind):
    hip,legs=find_legs(main,box,kind);drop=0
    for index,leg in enumerate(legs):
        top=min(p[1] for p in leg);bottom=max(p[1] for p in leg);height=bottom-top+1
        front=index>=(len(legs)+1)//2 if len(legs)>1 else False;phase=(index&1)|(2 if front else 0)
        pivot=(middle(p[0] for p in leg if p[1]==top),top)
        if height>=7:
            knee=top+height//2;kx=middle([p[0] for p in leg if p[1]==knee] or [p[0] for p in leg])      # a leg may skip a row (scraps under it)
            upper=b.add(f'leg{index}_upper','leg_upper',{p for p in leg if p[1]<=knee},pivot,phase=phase,under=True,reach=height)
            below=[p[0] for p in leg if p[1]==knee+1] or [kx]
            if upper>=0:b.add(f'leg{index}_lower','leg_lower',{p for p in leg if p[1]>knee},(middle(below),knee),parent=upper,phase=phase,under=True,reach=bottom-knee)
        else:b.add(f'leg{index}','leg_upper',leg,pivot,phase=phase,under=True,reach=height)
        drop=max(drop,height)
    return hip,drop

def thin_column(pixels,low,high,prefer):
    xs=[x for x in range(math.ceil(low),math.floor(high)+1)]
    if not xs:return round(prefer)
    return min(xs,key=lambda x:(sum(1 for p in pixels if p[0]==x),abs(x-prefer)))

def add_front_arm(b,main,box,hip,socket):
    """Arm, weapon or shield in front of the torso, grown along what it is connected to."""
    x0,y0,x1,y1=box;w=x1-x0+1;h=y1-y0+1;cx=(x0+x1)/2;top=y0+round(h*.30);available=b.free
    band={p for p in available if top<=p[1]<hip-1}        # the pelvis rows stay with the torso so legs hinge on it
    if not band:return -1
    cut=thin_column(band,cx,cx+w*.25,cx+w*.12);domain={p for p in band if p[0]>=cut}
    if not domain:return -1
    groups=components(domain,False);arm=next((g for g in groups if tuple(socket) in g),groups[0])
    forward={p for p in available if p[0]>cut+1 and p[1]<hip-1}|arm
    grown=next(g for g in components(forward,False) if g&arm)
    if len(grown)<=len(main)*.34 and len(grown)<=len(arm)*3.2:arm=grown
    if len(arm)>len(main)*.34:return -1
    edge=[p[1] for p in arm if p[0]<=cut+1] or [p[1] for p in arm]
    return b.add('arm','arm',arm,(cut,middle(edge)),phase=1,reach=max(p[0] for p in arm)-cut)

def add_side_part(b,main,box,hip,name,role,rear):
    """Tail (rear) or head (front) of a creature: everything beyond the thinnest neck column."""
    x0,y0,x1,y1=box;w=x1-x0+1;upper={p for p in b.free if p[1]<hip}
    if not upper:return -1
    if rear:cut=thin_column(upper,x0+w*.12,x0+w*.34,x0+w*.22);side={p for p in upper if p[0]<=cut}
    else:cut=thin_column(upper,x1-w*.34,x1-w*.12,x1-w*.22);side={p for p in upper if p[0]>=cut}
    if not side:return -1
    extreme=min(side) if rear else max(side);group=next(g for g in components(side,False) if extreme in g)
    if len(group)>len(main)*.3:return -1
    column=[p[1] for p in group if p[0]==cut] or [p[1] for p in group]
    return b.add(name,role,group,(cut,middle(column)),under=rear)

def appendages(main):
    """Thin protrusions left after a morphological opening, with their contact to the core."""
    core=set()
    for radius in (2,1):
        core=opening(main,radius)
        if core and len(components(core)[0])>=len(main)*.35:break
    if not core:return [],main
    core=components(core)[0];found=[]
    for group in components(main-core,False):
        xs=[p[0] for p in group];ys=[p[1] for p in group]
        contact={p for p in group if any((p[0]+dx,p[1]+dy) in core for dx in (-1,0,1) for dy in (-1,0,1))}
        if len(group)<6 or max(max(xs)-min(xs),max(ys)-min(ys))<3 or not contact:continue
        found.append(dict(pixels=group,contact=contact,cx=sum(xs)/len(xs),cy=sum(ys)/len(ys),wide=max(xs)-min(xs)+1,tall=max(ys)-min(ys)+1))
    return found,core

def static_part(u,solid):
    sx,sy=u['sockets']['core'];main=components(solid)[0]
    return dict(name='core',role='static',phase=0,parent=-1,pivot=[sx,sy],under=False,amp=1.0,reach=1,own={p for p in main if abs(p[0]-sx)<=1 and abs(p[1]-sy)<=1})

def make_rig(u,image):
    alpha=image.getchannel('A');solid={(x,y) for y in range(48) for x in range(48) if alpha.getpixel((x,y))>=128}
    groups=components(solid);main=groups[0];kind=movement(u);bio=u['kind']=='organic'
    x0=min(p[0] for p in main);x1=max(p[0] for p in main);y0=min(p[1] for p in main);y1=max(p[1] for p in main);box=(x0,y0,x1,y1)
    w=x1-x0+1;h=y1-y0+1;cx=(x0+x1)/2;cy=(y0+y1)/2;b=Builder(main,solid);drop=0;socket=u['sockets']['weapon']
    spec=art_set.authored(u['key'])
    if spec:
        # Drawn from the parts book: the generator knows every part, pivot and parent exactly.
        for q in spec['parts']:
            own=from_runs(q['runs'])&solid;px,py=q['pivot']
            if not own:continue
            top=min(p[1] for p in own);bottom=max(p[1] for p in own)
            reach=bottom-top+1 if q['role'] in('leg_upper','leg_lower') else max(math.hypot(x-px,y-py) for x,y in own)
            if q['role']=='leg_upper':drop=max(drop,G_leg_height(spec,q,solid))
            b.parts.append(dict(name=q['name'],role=q['role'],phase=q['phase'],parent=q['parent'],pivot=[px,py],under=q['under'],amp=1.0,reach=round(reach,1),own=own))
        return finish_rig(kind,bio,solid,groups,b.parts,drop,(x0,y0,x1,y1),'parts authored by the redesign parts book; tools/check_joint_rigs.py inspects every pose')
    if kind in('biped','quadruped'):
        hip,drop=add_legs(b,main,box,kind)
        if kind=='biped' and not bio:add_front_arm(b,main,box,hip,socket)
        if bio:
            add_side_part(b,main,box,hip,'tail','tail',True)
            add_side_part(b,main,box,hip,'head','head',False)
    elif kind=='tracks':
        radius=min(4,max(2,h*.1));wy=y1-radius-1
        widths={y:sum(1 for p in main if p[1]==y) for y in range(y0,y1+1)};widest=max(widths.values())
        deck=next((y for y in range(y0+round(h*.25),y0+round(h*.62)+1) if widths[y]>=widest*.72),y0+round(h*.48))
        turret={p for p in main if p[1]<deck}
        if 4<=len(turret)<=len(main)*.6:
            base=middle([p[0] for p in turret if p[1]==deck-1]);b.add('turret','turret',turret,(base,deck-1),reach=max(p[0] for p in turret)-base)
        for j in range(3):
            xx=x0+w*(.24+j*.25)
            b.add(f'wheel{j}','wheel',{p for p in main if (p[0]-xx)**2+(p[1]-wy)**2<=(radius+.3)**2},(xx,wy),phase=j,minimum=6,reach=radius)
    elif kind in('fly','hover'):
        found,core=appendages(main);ccx=sum(p[0] for p in core)/len(core);ccy=sum(p[1] for p in core)/len(core);count=0
        if bio or kind=='fly':
            # Membranes and swept wings are wider than any opening: flap what rises above the body line.
            line=y0+round(h*.5);upper={p for p in main if p[1]<line and p[0]<cx+w*.2}
            if 6<=len(upper)<=len(main)*.55:
                base=[p[0] for p in upper if p[1]==line-1] or [p[0] for p in upper]
                if b.add('wing','wing',upper,(middle(base),line-1),under=True,reach=line-y0)>=0:count+=1
        for a in sorted(found,key=lambda a:(-len(a['pixels']),min(a['pixels']))):
            if count>=4:break
            pivot=(middle(p[0] for p in a['contact']),middle(p[1] for p in a['contact']))
            if a['cx']>ccx+w*.2 and abs(a['cy']-ccy)<h*.3:continue      # barrels and prows stay rigid: the weapon mounts there
            if a['cy']<ccy-h*.12 and a['cx']<ccx+w*.25:
                role='rotor' if a['wide']>=a['tall']*2.5 and not bio else 'wing'
                if role=='rotor':pivot=((min(p[0] for p in a['pixels'])+max(p[0] for p in a['pixels']))/2,pivot[1])
            elif a['cx']<ccx-w*.12:role='fin'
            elif a['cy']>ccy+h*.12:role='pod'
            else:continue
            if b.add(f'{role}{count}',role,a['pixels'],pivot,phase=count,under=role!='rotor')>=0:count+=1
    else:
        # Serpents: body slabs chained from the anchored rear to the head.
        cuts=[x0+round(w*f) for f in (.30,.53,.76)];parent=-1
        for i,cut in enumerate(cuts):
            end=cuts[i+1] if i+1<len(cuts) else x1+1;slab={p for p in main if cut<=p[0]<end}
            if len(slab)<4:continue
            column=[p[1] for p in main if p[0]==cut] or [p[1] for p in slab]
            added=b.add(f'seg{i+1}','seg',slab,(cut,middle(column)),parent=parent,phase=i+1,reach=end-cut)
            if added>=0:parent=added
    # Separate satellites (rings, shards, drones) hover on their own.
    floats=0
    for group in groups[1:]:
        if len(group)>=8 and floats<3 and len(b.parts)<10:
            gx=sum(p[0] for p in group)/len(group);gy=sum(p[1] for p in group)/len(group)
            b.free|=group
            if b.add(f'float{floats}','float',group,(gx,gy),phase=floats,minimum=8)>=0:floats+=1
    parts=b.parts
    if not parts:parts.append(static_part(u,solid))     # rigid bodies still need one indexed component
    return finish_rig(kind,bio,solid,groups,parts,drop,(x0,y0,x1,y1),'silhouette-derived pixel-preserving rig; tools/check_joint_rigs.py inspects every pose')

def G_leg_height(spec,upper,solid):
    """Hip-to-sole height of an authored leg (upper part plus what hangs from it)."""
    index=spec['parts'].index(upper);pixels=from_runs(upper['runs'])
    for q in spec['parts']:
        if q['parent']==index:pixels|=from_runs(q['runs'])
    pixels&=solid
    return max(p[1] for p in pixels)-min(p[1] for p in pixels)+1 if pixels else 0

def finish_rig(kind,bio,solid,groups,parts,drop,box,review):
    x0,y0,x1,y1=box;cx=(x0+x1)/2;cy=(y0+y1)/2
    claimed=set().union(*[p['own'] for p in parts]);body=solid-claimed
    for part in parts:
        # A limb hinges where it actually meets its parent.
        if part['role'] in('float','static','wheel','rotor','seg'):continue
        owner=parts[part['parent']]['own'] if part['parent']>=0 else body;touch=part['own']&grow(owner,1);px,py=part['pivot']
        if touch and min(math.hypot(x-px,y-py) for x,y in touch)>2:part['pivot']=[middle(p[0] for p in touch),middle(p[1] for p in touch)]
    for part in parts:
        if part['role'] in('leg_upper','leg_lower','arm','tail','head','fin','pod','wing','seg'):part['amp']=round(min(1.0,max(.45,11/max(part['reach'],1))),2)
    airborne=kind in('fly','hover');settled=max(p[1] for p in solid-set().union(*[q['own'] for q in parts if q['role']=='float']));ground=max(settled,GROUND_ROW) if airborne else settled
    return dict(kind=kind,bio=bio,box=[x0,y0,x1,y1],ground=ground,anchors=[[round(cx),y1],[x0,y1],[x1,y1],[round(cx),round(cy)]],drop=drop,parts=parts,solid=solid,clips=CLIPS,
        review=review)

def layer_pixels(rig):
    """Pixels of the body followed by each part, including joint underlays."""
    parts=rig['parts'];claimed=set().union(*[p['own'] for p in parts]);body=set(rig['solid'])-claimed
    layers=[set(body)]+[set(p['own']) for p in parts];owners=[body]+[p['own'] for p in parts]
    for part in parts:
        if part['role'] in('float','static'):continue
        parent=part['parent']+1;near=grow(owners[parent],UNDERLAY)
        layers[parent]|={p for p in part['own'] if p in near}
    return layers

def all_poses(rig):
    return [pose(rig,clip['name'],f) for clip in CLIPS for f in range(clip['count'])]

LOCKED=dict(Idle=4,Move=8,Attack=8,Hit=3,Death=8)     # Victory may leave the ground
DEBRIS=('turret','wheel','rotor','float')             # thrown clear on destruction; they do not hold the wreck up
def lowest(rig,state,f,layers):
    root,matrices=pose(rig,state,f);bottom=-1e9
    for index,(pixels,m) in enumerate(zip(layers,[root]+matrices)):
        if index and (rig['parts'][index-1]['role']=='float' or state=='Death' and rig['parts'][index-1]['role'] in DEBRIS):continue
        for x,y in pixels:
            for corner in ((x,y),(x+1,y),(x,y+1),(x+1,y+1)):bottom=max(bottom,point(m,corner)[1])
    return bottom
def calibrate_drop(rig):
    """Ground contact per unit.  Walkers get a vertical correction for every living and dying
    pose so that the lowest foot, track or belly stays on the ground line; airborne units get
    the fall distance that lands the last death pose on it."""
    layers=layer_pixels(rig);rig['drop']=0;rig['lock']={}
    if rig['kind'] in('fly','hover'):
        if root_motion(motion_key(rig),'Death',7,8)[6]:rig['drop']=max(0,round(rig['ground']+1-lowest(rig,'Death',7,layers)))
        return
    for state,count in LOCKED.items():
        rig['lock'][state]=[round((rig['ground']+1-lowest(rig,state,f,layers))*4)/4 for f in range(count)]

def public_rig(rig):
    """JSON form: masks as [y,x0,x1,...] runs; `keep` is what the torso retains under moving parts."""
    layers=layer_pixels(rig);claimed=set().union(*[p['own'] for p in rig['parts']])
    parts=[dict(name=p['name'],role=p['role'],phase=p['phase'],parent=p['parent'],pivot=p['pivot'],amp=p['amp'],under=p['under'],runs=runs(layers[i+1])) for i,p in enumerate(rig['parts'])]
    return dict(kind=rig['kind'],bio=rig['bio'],box=rig['box'],ground=rig['ground'],anchors=rig['anchors'],drop=rig['drop'],lock=rig['lock'],keep=runs(layers[0]&claimed),parts=parts,clips=CLIPS,review=rig['review'])

def draw_order(rig):
    """Layer indices (0 = body) back to front."""
    return [i+1 for i,p in enumerate(rig['parts']) if p['under']]+[0]+[i+1 for i,p in enumerate(rig['parts']) if not p['under']]

def port_part(rig,mount):
    for i,p in enumerate(rig['parts']):
        if tuple(mount) in p['own']:return i
    return -1

# ---------------------------------------------------------------- MCU encoding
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

def load_unit(u):
    src=(ROOT/'preview'/u['sheet']).resolve();original=Image.open(src).convert('RGBA').crop((0,0,48,48))
    return original.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if u['side']=='enemy' else original

def build_rig(u,image,check=None):
    """Segment, then let the inspector damp or merge parts that would visibly break."""
    rig=make_rig(u,image);healed=dict(damped=0,merged=0)
    if check:
        for attempt in range(10):
            calibrate_drop(rig);bad=check(u,rig)
            if not bad:break
            index=max(bad);part=rig['parts'][index]
            if part['amp']>.5 and attempt<3:part['amp']=round(part['amp']*.6,2);healed['damped']+=1;continue
            # Merge the part (and whatever hangs from it) back into its rigid parent.
            doomed={index};changed=True
            while changed:
                changed=False
                for i,p in enumerate(rig['parts']):
                    if p['parent'] in doomed and i not in doomed:doomed.add(i);changed=True
            keep=[i for i in range(len(rig['parts'])) if i not in doomed];remap={old:new for new,old in enumerate(keep)}
            rig['parts']=[dict(rig['parts'][i],parent=remap.get(rig['parts'][i]['parent'],-1)) for i in keep];healed['merged']+=len(doomed)
        if not rig['parts']:rig['parts']=[static_part(u,rig['solid'])]
    calibrate_drop(rig);return rig,healed

def build_unit(u,destination,check=None):
    image=load_unit(u);rig,healed=build_rig(u,image,check);layers=layer_pixels(rig);poses=all_poses(rig)
    assert all(abs(a-b)<1e-9 for m in [poses[0][0]]+poses[0][1] for a,b in zip(m,IDENTITY)),u['key']+': pose 0 must be the untouched source image'
    mount=u['sockets']['weapon'];holder=port_part(rig,mount);ports=[]
    for root,matrices in poses:
        matrix=matrices[holder] if holder>=0 else root;px,py=point(matrix,mount);angle=math.degrees(math.atan2(matrix[3],matrix[0]))
        px=max(-90,min(138,px));py=max(-90,min(138,py))
        ports.append((round(47-px if u['side']=='enemy' else px),round(py),round(-angle if u['side']=='enemy' else angle)))
    descriptors=[];payload=[]
    for layer_index in draw_order(rig):
        layer=image.copy();layer.putalpha(ImageChops.multiply(image.getchannel('A'),mask_image(layers[layer_index])));frames=[]
        for root,matrices in poses:
            m=root if layer_index==0 else matrices[layer_index-1];m=mul((1,0,24,0,1,24),m)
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
    assert len(binary)==offset and 2<=len(descriptors)<=12 and max(len(p) for p in payload)>0,u['key']
    destination.parent.mkdir(exist_ok=True,parents=True);destination.write_bytes(binary)
    return rig,dict(key=u['key'],parts=len(descriptors),poses=35,bytes=len(binary),sha256=hashlib.sha256(binary).hexdigest(),**healed)

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'.runtime/rigs');p.add_argument('--no-heal',action='store_true',help='skip the pose inspector (diagnostics only)');a=p.parse_args()
    check=None
    if not a.no_heal:
        import check_joint_rigs
        check=check_joint_rigs.failing_parts
    units=json.loads((ROOT/'preview/combat-profiles.json').read_text())['units'];rigs={};stats=[];internal=[]
    for u in units:
        rig,stat=build_unit(u,a.output/u['faction']/f'{u["id"]:02}.chr',check);rigs[u['key']]=public_rig(rig);stats.append(stat);internal.append(rig)
    (ROOT/'runtime/joints.json').write_text(json.dumps(dict(version=2,clips=CLIPS,motion=motion_tables(internal),units=rigs),ensure_ascii=False,separators=(',',':'))+'\n')
    a.output.mkdir(exist_ok=True,parents=True);(a.output/'manifest.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(f'Built {len(stats)} articulated rigs, {sum(s["parts"] for s in stats)} parts, 35 poses each, {sum(s["bytes"] for s in stats):,} bytes; inspector damped {sum(s["damped"] for s in stats)} and merged {sum(s["merged"] for s in stats)} parts')
if __name__=='__main__':main()
