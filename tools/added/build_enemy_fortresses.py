#!/usr/bin/env python3
"""Build the seven enemy-faction mobile fortresses (prototype, not wired into the game).

Usage (repository root, Pillow required):  python3 tools/added/build_enemy_fortresses.py
Writes assets/added/enemy-fortresses/ and preview/enemy-fortress/evidence/compare.png.
Source sprites (assets/chaoshead-sprites, assets/expansion) are only read.
"""
import hashlib,json,math,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from _fortress_kit import *
from _fortress_designs import *
import _fortress_parts as FP
OUT=ROOT/'assets/added/enemy-fortresses'
META={
 'enemy':dict(name='旧来の敵・深紅の四脚要塞',mobility='legs',move='四脚の重歩行(対角線の歩様)',color='#d6414c',weapon='赤い光弾',proj='bolt'),
 'enemy-iron':dict(name='鉄骸・掘削履帯要塞',mobility='tracks',move='履帯と転輪の送り・掘削ドリルの回転',color='#f08020',weapon='榴弾',proj='shell'),
 'enemy-crystal':dict(name='紫晶・結晶一枚岩の歩行要塞',mobility='legs',move='銀の尖った四脚で運ばれる一枚岩',color='#a864f0',weapon='結晶の光線',proj='beam'),
 'enemy-abyss':dict(name='深淵・耐圧ドーム触手要塞',mobility='tentacles',move='触手脚の波打ち前進',color='#3cb4dc',weapon='魚雷',proj='torpedo'),
 'enemy-swarm':dict(name='群針・砲弾型節足要塞',mobility='insect-legs',move='六本の節足と翼板の羽ばたき',color='#e8c850',weapon='針の群れ',proj='needles'),
 'enemy-null':dict(name='虚環・浮遊虚空核要塞',mobility='hover',move='三日月装甲と軌道環が回る浮遊',color='#e04cc0',weapon='桃色の粒子の槍',proj='spear'),
 'wildlife':dict(name='原生生物・巣を背負う甲殻獣',mobility='legs',move='甲殻獣の六脚歩行(尾が揺れる)',color='#9cc830',weapon='酸と胞子',proj='acid')}
FRAMES=dict(idle=4,move=4,fire=4,hit=2,destroyed=6)
IDLE_PH={'enemy-abyss','enemy-null'}
def white(im,k):
    o=im.copy();px=o.load()
    for y in range(H):
        for x in range(W):
            r,g,b,a=px[x,y]
            if a:px[x,y]=(int(r+(255-r)*k),int(g+(255-g)*k),int(b+(255-b)*k),255)
    return o
def shift(im,dx,dy):
    o=Image.new('RGBA',im.size,(0,0,0,0));o.alpha_composite(im,(dx,dy)) if dx>=0 and dy>=0 else o.paste(im.crop((max(0,-dx),max(0,-dy),W,H)),(max(0,dx),max(0,dy)));return o
def starburst(A,x,y,r,ramp,seed=0):
    rng=random.Random(seed);pts=[]
    for i in range(10):
        a=math.pi*2*i/10
        rr=r*(1.0 if i%2==0 else .45)*(0.8+rng.random()*.4)
        pts.append((x+math.cos(a)*rr*(1.4 if math.cos(a)<0 else .7),y+math.sin(a)*rr*.8))
    A.shape(Mpoly(pts),ramp,tone=1,grad=False,hl=False);A.shape(Mell(x-r*.4,y-r*.35,x+r*.3,y+r*.35),ramp,tone=3,grad=False,hl=False,outline=False)
    A.pix(x-1,y,ramp[4]);A.pix(x,y,ramp[4])
def fireball(A,x,y,r,ramp,kind=0):
    if r<=0:return
    if kind==0:cols=[ramp[1],ramp[2],ramp[3],ramp[4]];k=(1,.78,.52,.26)
    else:cols=[(30,26,30),(52,46,52),(78,70,76),(104,96,100)];k=(1,.8,.55,.3)
    A.shape(Mell(x-r,y-r*.9,x+r,y+r*.9),Ramp([ramp[0],ramp[1],ramp[2],ramp[3],ramp[4]],o=(16,8,10)),tone=1 if kind==0 else 0,grad=False,hl=False)
    for c,kk in zip(cols[1:],k[1:]):A.fill(Mell(x-r*kk,y-r*kk*.9,x+r*kk,y+r*kk*.9),c)
def destroyed(base,fac,glow,seed):
    """Six frames: shock, the upper hull breaks into shards that fly and fall, the lower hull slumps and burns."""
    rng=random.Random(seed);px=base.load();bb=base.getchannel('A').point(lambda a:255 if a>=128 else 0).getbbox()
    pts=[(x,y) for y in range(H) for x in range(W) if px[x,y][3]>=128]
    cx=(bb[0]+bb[2])/2;yb=bb[3]-20;seeds=[]
    cells={}
    for x,y in pts:
        if y>=yb:key=('low',)
        else:key=(int((x-bb[0]+2*math.sin(y*.5))/26),int((y-bb[1]+2*math.sin(x*.4))/20))
        cells.setdefault(key,[]).append((x,y,px[x,y][:3]))
    low=cells.pop(('low',),[]);shards=list(cells.values())
    vel=[]
    for ch in shards:
        mx=sum(p[0] for p in ch)/len(ch);my=sum(p[1] for p in ch)/len(ch);vel.append(((mx-cx)/16+rng.uniform(-.8,.8),-rng.uniform(1.6,3.4)*(1.3-(my-bb[1])/(bb[3]-bb[1]))))
    seeds=[(sum(p[0] for p in ch)/len(ch),sum(p[1] for p in ch)/len(ch)) for ch in shards]
    frames=[]
    for k in range(6):
        A=Art()
        if k==0:
            A.im.alpha_composite(white(shift(base,1,0),.35))
            for sx,sy in rng.sample(seeds,3):fireball(A,sx,sy,4,glow)
            frames.append(A.im);continue
        dark=max(.3,1-.12*k);sq=max(.5,1-.1*k)
        for x,y,c in low:
            Y=round(GY-1-(GY-1-y)*sq)
            for dx in (0,):A.px[x,Y]=(int(c[0]*dark),int(c[1]*dark),int(c[2]*dark),255)
        for ch,(vx,vy) in zip(shards,vel):
            ox=vx*k*3.4;oy=vy*k*3.4+1.7*k*k;maxy=max(y for x,y,c in ch);oy=min(oy,GY-2-maxy)
            for x,y,c in ch:
                X,Y=round(x+ox),round(y+oy)
                if 0<=X<W and 0<=Y<GY:A.px[X,Y]=(int(c[0]*dark),int(c[1]*dark),int(c[2]*dark),255)
        rad=[0,10,12,9,6,3][k]
        for j in range(4):
            sx,sy=seeds[(j*3+k)%len(seeds)];r=max(0,rad-(j%2)*3);fireball(A,sx+rng.randint(-3,3),(sy+GY-24)/2+rng.randint(-4,4),r,glow,1 if k>=4 and j%2 else 0)
        for _ in range(4+k*2):A.pix(rng.randint(bb[0],bb[2]),rng.randint(GY-6-k*3,GY-1),glow[3])
        frames.append(A.im)
    return frames
def projectile(fac,kind,glow,body):
    """4-frame 24x12 projectile strip, flying left."""
    out=Image.new('RGBA',(24*4,12),(0,0,0,0));
    for f in range(4):
        A=Art();A.im=Image.new('RGBA',(24,12),(0,0,0,0));A.px=A.im.load()
        def M(m):return m.crop((0,0,24,12))
        def poly(p):m=Image.new('L',(24,12),0);ImageDraw.Draw(m).polygon(p,fill=255);return m
        def ell(b):m=Image.new('L',(24,12),0);ImageDraw.Draw(m).ellipse(b,fill=255);return m
        def sh(m,ramp,tone):
            # reuse Art.shape on a 24x12 canvas
            global W,H
            import _fortress_kit as K;ow,oh=K.W,K.H;K.W,K.H=24,12
            try:A.shape(m,ramp,tone=tone,grad=False,hl=False)
            finally:K.W,K.H=ow,oh
        if kind=='bolt':sh(poly([(2,6),(8,3),(20,4),(20,8),(8,9)]),glow,3);[A.pix(x,6,glow[4]) for x in range(6,18)]
        elif kind=='shell':sh(ell((2,2,12,10)),glow,3);[A.pix(14+i,6+(i+f)%2-0,glow[2+(i%2)]) for i in range(8)];A.pix(5,5,glow[4])
        elif kind=='beam':sh(poly([(0,6),(5,3),(23,4),(23,8),(5,9)]),glow,3);[A.pix(x,6,glow[4]) for x in range(3,22)];[A.pix(4+f*5,2+(i*2)%2,glow[3]) for i in range(1)]
        elif kind=='torpedo':sh(poly([(1,6),(5,3),(17,3),(17,9),(5,9)]),body,3);sh(ell((1,4,7,8)),glow,3);[A.pix(18+i,5+((i+f)%3)-1,glow[3]) for i in range(0,6,2)];A.pix(19,2+f%2,glow[4]);A.pix(21,9-f%2,glow[4])
        elif kind=='needles':
            for j,(dx,dy) in enumerate(((0,3),(6,6),(2,9))):A.line([(dx,dy+(f+j)%2),(dx+13,dy+(f+j)%2)],glow[3]);A.pix(dx,dy+(f+j)%2,glow[4]);A.line([(dx+14,dy+(f+j)%2),(dx+19,dy+(f+j)%2)],glow[1])
        elif kind=='spear':sh(poly([(0,6),(8,4),(22,5),(22,7),(8,8)]),glow,3);[A.pix(x,6,glow[4]) for x in range(2,20)];[A.pix(10+(f*3+i*5)%12,2+i*7,glow[2]) for i in range(2)]
        elif kind=='acid':sh(ell((2,2,11,10)),glow,2+f%2);A.pix(5,4,glow[4]);[A.pix(14+i*3,5+(i+f)%3,glow[1+i%2]) for i in range(3)]
        out.paste(A.im,(f*24,0))
    return clean_alpha(out)
def band(frames):
    o=Image.new('RGBA',(W*len(frames),H),(0,0,0,0))
    for i,f in enumerate(frames):o.paste(f,(i*W,0))
    return o
def build():
    OUT.mkdir(parents=True,exist_ok=True);manifest=[];hulls=[]
    for n,fac in enumerate(DESIGNS):
        fn=DESIGNS[fac];meta=META[fac];d=OUT/fac;(d/'parts').mkdir(parents=True,exist_ok=True)
        glow=PAL[fac]['glow'];seed=100+n
        def render(ph,tick,b,rc=0,lit=0):
            A=Art();mz=fn(A,Ctx(ph=ph,tick=tick,b=b,rc=rc,lit=lit));return clean_alpha(A.im),mz
        bobs=dict(idle=[0,-1,-1,0],move=[0,-1,0,-1])
        if fac=='enemy-null':bobs=dict(idle=[0,-1,-2,-1],move=[0,-2,-3,-2])
        fr={};dy={};muzzle=None
        fr['idle']=[];fr['move']=[]
        for i in range(4):
            fr['idle'].append(render((i/4 if fac in IDLE_PH else 0.),i,bobs['idle'][i])[0])
            im,mz=render(i/4,i,bobs['move'][i]);fr['move'].append(im)
        dy['idle']=bobs['idle'];dy['move']=bobs['move']
        fire=[];mzs=[]
        for i,(rc,lit,sk) in enumerate(((0,1,0),(0,2,0),(4,1,1),(2,0,0))):
            im,mz=render(0.,i,sk,rc,lit);A=Art();A.im=im;A.px=im.load();mzs.append(mz)
            if i==1:starburst(A,mz[0]+6,mz[1],9,glow,n)
            if i==2:starburst(A,mz[0]+4,mz[1],5,glow,n+1)
            fire.append(clean_alpha(A.im))
        fr['fire']=fire;dy['fire']=[0,0,1,0]
        muzzle=[int(mzs[0][0]),int(mzs[0][1])]
        base=fr['idle'][0]
        hit=[]
        for i,(k,dx) in enumerate(((.42,-1),(.14,1))):
            A=Art();A.im=white(shift(base,dx,0),k);A.px=A.im.load()
            rng=random.Random(seed+i)
            for j in range(5):
                x=muzzle[0]+rng.randint(4,26)+i*6;y=rng.randint(24,48)-i*3-j;A.pix(x,y,(200,204,208));A.pix(x+1,y,(110,114,122));A.pix(x,y+1,(60,62,70))
            hit.append(clean_alpha(A.im))
        fr['hit']=hit;dy['hit']=[0,0]
        fr['destroyed']=[clean_alpha(f) for f in destroyed(base,fac,glow,seed)];dy['destroyed']=[0]*6
        files={};
        base.save(d/'hull.png');raw=to_rgb565(base);(d/'hull.rgb').write_bytes(raw);assert len(raw)==23040
        hulls.append(base)
        bandinfo={}
        for k,fl in fr.items():
            b=band(fl);b.save(d/f'{k}.png');rw=b''.join(to_rgb565(f) for f in fl);(d/f'{k}.rgb').write_bytes(rw)
            bandinfo[k]=dict(file=f'{fac}/{k}.png',rgb=f'{fac}/{k}.rgb',frames=len(fl),frame_size=[W,H],dy=dy[k],sha256=hashlib.sha256(rw).hexdigest(),rgb_bytes=len(rw))
        pr=projectile(fac,meta['proj'],glow,PAL[fac].get('shell') or PAL[fac].get('body') or PAL[fac].get('bone') or glow)
        pr.save(d/'projectile.png');prraw=to_rgb565(pr)
        (d/'projectile.rgb').write_bytes(prraw)
        lv=[dict(level=0,name=FP.LEVELS[0],part=None)];ov=FP.overlays(fac)
        names={1:'armor',2:'support',3:'strategic',4:'final'}
        for L in range(1,5):
            im,info=ov[L];im=clean_alpha(im);p=f'{fac}/parts/lv{L}-{names[L]}.png';im.save(OUT/p)
            (OUT/p.replace('.png','.rgb')).write_bytes(to_rgb565(im))
            lv.append(dict(level=L,name=FP.LEVELS[L],part=p,rgb=p.replace('.png','.rgb'),sha256=hashlib.sha256(to_rgb565(im)).hexdigest(),**info))
        m=FP.MOUNT[fac]
        occ=[(x,y) for y in range(H) for x in range(W) if base.getpixel((x,y))[3]>=200]
        manifest.append(dict(faction=fac,name=meta['name'],mobility=meta['mobility'],movement=meta['move'],weapon=meta['weapon'],accent=meta['color'],
            facing='left',width=W,height=H,ground_y=GY-1,bounds=[min(x for x,y in occ),min(y for x,y in occ),max(x for x,y in occ),max(y for x,y in occ)],
            hull=f'{fac}/hull.png',rgb=f'{fac}/hull.rgb',sha256=hashlib.sha256(raw).hexdigest(),muzzle=muzzle,
            projectile=dict(file=f'{fac}/projectile.png',rgb=f'{fac}/projectile.rgb',frames=4,frame_size=[24,12],kind=meta['proj'],sha256=hashlib.sha256(prraw).hexdigest()),
            sockets=dict(turret=list(m['sup'][0]),main=list(m['main']),missile=list(m['pod']),reactor=list(m['core']),shield=list(m['dish']),hangar=[60,62],armor=[list(p[0]) for p in m['plates']]),
            bands=bandinfo,levels=lv,source_sprites=source_ids(fac),author='claude-added',status='prototype, not wired into the game, unverified on CoreS3'))
    atlas=Image.new('RGBA',(W*len(hulls),H),(0,0,0,0))
    for i,h in enumerate(hulls):atlas.paste(h,(i*W,0))
    atlas.save(OUT/'atlas.png')
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    assert len(manifest)==7 and len({m['sha256'] for m in manifest})==7
    return manifest
def source_ids(fac):
    src=dict(enemy='assets/chaoshead-sprites/sprites/enemy/{}.png',wildlife='assets/expansion/wildlife/sprites/{}.png')
    ids={'enemy':[40,0],'enemy-iron':[16],'enemy-crystal':[15],'enemy-abyss':[3],'enemy-swarm':[2],'enemy-null':[0],'wildlife':[40]}[fac]
    tex={'enemy':48,'enemy-iron':16,'enemy-crystal':11,'enemy-abyss':11,'enemy-swarm':29,'enemy-null':22,'wildlife':11}[fac]
    pat=src.get(fac,'assets/expansion/%s/sprites/{}.png'%fac)
    return dict(pasted_1x=[pat.format(f'{i:02d}') for i in ids],texture_and_palette=pat.format(f'{tex:02d}'),palette_pool='all sprites of the faction (percentile ramp)')
def compare(manifest):
    ev=ROOT/'preview/enemy-fortress/evidence';ev.mkdir(parents=True,exist_ok=True)
    S=2;cell=96*S;ids=dict(enemy=[0,10,40,50,66],**{f:[1,6,15,25,29] for f in DESIGNS if f not in('enemy','wildlife')},wildlife=[0,12,20,31,45])
    sheet=Image.new('RGBA',(5*cell+W*S+20,len(DESIGNS)*(H*S+8)+8),(52,60,74,255));dr=ImageDraw.Draw(sheet)
    for r,fac in enumerate(DESIGNS):
        y=8+r*(H*S+8);dr.rectangle([0,y-4,sheet.width,y+H*S+2],fill=(58,66,82,255) if r%2==0 else (52,60,74,255));dr.line([(0,y+75*S),(sheet.width,y+75*S)],fill=(120,126,140,255))
        for c,i in enumerate(ids[fac]):
            p=sp(fac,i);sp_=Image.open(p).convert('RGBA').crop((0,0,48,48)).resize((48*S,48*S),Image.NEAREST);sheet.alpha_composite(sp_,(c*cell+24,y+(75-48)*S+0))
        h=Image.open(OUT/fac/'hull.png').resize((W*S,H*S),Image.NEAREST);sheet.alpha_composite(h,(5*cell+10,y))
        dr.text((6,y),fac,fill=(240,240,240,255))
    sheet.save(ev/'compare.png')
if __name__=='__main__':
    m=build();compare(m)
    print('Verified: 7 enemy mobile fortresses,',sum(len(x['bands']) for x in m),'animation bands, 4 modification overlays each')
