"""Seven enemy-faction mobile fortresses, drawn procedurally with the factions' own sprite pixels."""
import math
from _fortress_kit import *
EXP=ROOT/'assets/expansion'
OLD=ROOT/'assets/chaoshead-sprites/sprites/enemy'
def sp(fac,i):
    return (OLD if fac=='enemy' else EXP/fac/'sprites')/f'{i:02d}.png'
def R(*cols,o=None):return Ramp([hexc(c) if isinstance(c,str) else c for c in cols],o=hexc(o) if isinstance(o,str) else o)
class Ctx:
    def __init__(s,ph=0.,tick=0,b=0,rc=0,fl=0,lit=0):s.ph=ph;s.tick=tick;s.b=b;s.rc=rc;s.fl=fl;s.lit=lit
PAL={}
def build_pal():
    PAL['enemy']=dict(body=R('#16141f','#2b2840','#443d5c','#675b80','#9487a8',o='#07060c'),red=R('#3a0c16','#6e1426','#a82238','#d6414c','#f08a86',o='#1a0409'),
        glow=R('#4a0508','#a01620','#e0333a','#ff7a5a','#ffd8b8'),tex=Tex(sp('enemy',48)),spr=[48,66,0])
    PAL['enemy-iron']=dict(body=R('#241a18','#3d2a22','#5e4030','#8a5c3e','#b88458',o='#0b0706'),dark=R('#120d0d','#1e1613','#33241d','#4c352a','#6e4c38',o='#050303'),
        steel=R('#2c2a2c','#4a4546','#6d6665','#948a86','#c0b4ac',o='#0b0909'),glow=R('#5a1e08','#aa4610','#f08020','#ffbc58','#fff0b0'),tex=Tex(sp('enemy-iron',16)),spr=[16,20])
    PAL['enemy-crystal']=dict(body=R('#3a1e58','#5e3484','#8744b8','#b480d8','#e4d0f4',o='#1a0a2a'),silver=R('#3c3a54','#6c6a8c','#a4a4c2','#d6d6ea','#fafaff',o='#14122a'),
        glow=R('#3c1470','#7232c0','#a864f0','#d8b0ff','#fcecff'),tex=Tex(sp('enemy-crystal',11)),spr=[11,14])
    PAL['enemy-abyss']=dict(body=R('#12141e','#262c42','#364260','#4a5e86','#7a9ac0',o='#06070c'),shell=R('#1a2034','#303a5a','#46567e','#6280aa','#9cc0e0',o='#070a12'),
        glow=R('#0a2844','#146898','#3cb4dc','#96e6fa','#eaffff'),tex=Tex(sp('enemy-abyss',11)),spr=[29,26])
    PAL['enemy-swarm']=dict(yel=R('#4a3a14','#8a6c26','#c09c34','#e8c850','#fff0a0',o='#1a1306'),blk=R('#0d0a09','#1c1713','#2e2720','#463d32','#6c5e4a',o='#050403'),
        glow=R('#460808','#961a18','#e0341c','#ff7848','#ffe0a8'),tex=Tex(sp('enemy-swarm',29)),spr=[0,2,24])
    PAL['enemy-null']=dict(bone=R('#4a3848','#8c7486','#bca8b0','#e0d4d0','#f8f2ea',o='#1c1018'),void=R('#050308','#100816','#1e0e2c','#38204e','#64388a',o='#000000'),
        glow=R('#4c0c44','#a0248c','#e04cc0','#ff96e2','#fff0fa'),tex=Tex(sp('enemy-null',22)),spr=[20,22])
    PAL['wildlife']=dict(body=R('#2e1c1e','#583a38','#7a5648','#a07c60','#d0b088',o='#140b0c'),bone=R('#4a3a30','#8c7458','#c0a880','#e4d4b0','#f8eed4',o='#1c1410'),
        plum=R('#2a1230','#52265e','#7c3c88','#a864b0','#d8a4d8',o='#12081a'),glow=R('#2c4208','#5c8a14','#9cc830','#d4f060','#f8ffb8'),orange=R('#5a2008','#a8480c','#e88820','#ffc450','#fff0b0'),
        tex=Tex(sp('wildlife',11)),spr=[46,11])
def legs(A,hips,fx,ph,offs,stride,lift,l1,l2,ramp,w=3,bend=-1,tone=2,gy=74,foot=None):
    for (hx,hy),f0,o in zip(hips,fx,offs):
        fx_,fy_=gait(ph+o,f0,stride,lift,gy);knee,ft=ik((hx,hy),(fx_,fy_),l1,l2,bend)
        A.shape(Mline([(hx,hy),knee,ft],w),ramp,tone=tone,grad=False)
        if foot:foot(A,ft)
# ---------------------------------------------------------------- old enemy: quadruped mech fortress
def d_enemy(A,C):
    P=PAL['enemy'];B=P['body'];Rd=P['red'];G=P['glow'];b=C.b;ph=C.ph;rc=C.rc;T=P['tex']
    hips=[(34,52),(54,54),(92,54),(112,52)];fx=[16,44,100,126]
    def foot(A,ft):A.shape(Mpoly([(ft[0]-6,ft[1]+1),(ft[0]-3,ft[1]-3),(ft[0]+5,ft[1]-3),(ft[0]+7,ft[1]+1)]),B,tone=1,grad=False)
    for i,o in ((1,.5),(2,0.)):legs(A,[hips[i]],[fx[i]],ph,[o],14,7,16,21,B,w=6,tone=1,foot=foot)
    A.spr(sp('enemy',40),0,64,30+b);A.spr(sp('enemy',0),C.tick*2%8,108,30+b)
    A.shape(Mpoly([(14,48+b),(20,38+b),(38,32+b),(110,32+b),(124,38+b),(128,50+b),(116,60+b),(30,60+b)]),B,tone=2,tex=T)
    A.shape(Mpoly([(38,32+b),(110,32+b),(120,38+b),(30,38+b)]),Rd,tone=2,tex=T)
    A.shape(Mrect(46,42+b,104,50+b),B,tone=0,hl=False,grad=False)
    for k,x in enumerate(range(50,102,10)):A.shape(Mrect(x,44+b,x+5,47+b),G,tone=1+((C.tick+k)%3)+C.lit,grad=False,hl=False)
    A.shape(Mpoly([(30,52+b),(114,52+b),(120,60+b),(34,62+b)]),B,tone=1,tex=T)
    for x in (44,68,92):A.shape(Mrect(x,53+b,x+14,58+b),Rd,tone=2,grad=False)
    A.shape(Mpoly([(6,46+b),(14,38+b),(32,34+b),(36,58+b),(18,58+b)]),B,tone=3,tex=T)
    A.shape(Mpoly([(14,38+b),(32,34+b),(32,40+b),(12,44+b)]),Rd,tone=2,grad=False)
    A.shape(Mpoly([(10,46+b),(30,41+b),(30,47+b),(12,50+b)]),G,tone=2+(C.tick%2)+C.lit,grad=False,hl=False)
    for x in (62,90,118):A.shape(Mrect(x-5,28+b,x+5,33+b),Rd,tone=3,grad=False)
    A.shape(Mrect(1+rc,49+b,28+rc,54+b),B,tone=2,grad=False);A.shape(Mrect(0+rc,47+b,7+rc,56+b),B,tone=3,grad=False)
    A.shape(Mrect(16+rc,46+b,22+rc,57+b),Rd,tone=2,grad=False)
    for i,o in ((0,0.),(3,.5)):legs(A,[hips[i]],[fx[i]],ph,[o],14,7,16,21,B,w=7,tone=2,foot=foot)
    for i in (0,3):
        hx,hy=hips[i];A.shape(Mrect(hx-6,hy-5,hx+6,hy+4),Rd,tone=2,grad=False)
    return (1+rc,51+b)
# ---------------------------------------------------------------- iron: tracked drill fortress
def d_iron(A,C):
    P=PAL['enemy-iron'];B=P['body'];D=P['dark'];S=P['steel'];G=P['glow'];b=C.b;ph=C.ph;rc=C.rc
    off=int(round(ph*4))%4 if C.ph is not None else 0
    # rear furnace + chimneys
    for x0 in (108,120):A.shape(Mrect(x0,8+b,x0+7,34+b),D,tone=2,grad=False);A.shape(Mrect(x0-1,6+b,x0+8,10+b),B,tone=3,grad=False);A.shape(Mrect(x0+1,6+b,x0+6,7+b),G,tone=2+C.lit,grad=False,hl=False)
    A.shape(Mpoly([(98,34+b),(104,26+b),(128,26+b),(134,34+b),(134,60),(98,60)]),B,tone=2,tex=P['tex'])
    # casemate
    A.shape(Mpoly([(28,60),(30,42+b),(40,30+b),(98,30+b),(112,44+b),(114,60)]),B,tone=2,tex=P['tex'])
    for k,x in enumerate((44,62,80)):
        A.shape(Mrect(x,38+b,x+11,45+b),G,tone=1+((C.tick+k)%3)+C.lit,grad=False,hl=False)
        A.line([(x-1,37+b),(x+12,37+b)],B.o);A.line([(x-1,46+b),(x+12,46+b)],B.o)
    # lower hull and skirt
    A.shape(Mpoly([(10,62),(12,52),(22,46),(122,46),(134,52),(136,62)]),B,tone=1,tex=P['tex'])
    A.shape(Mpoly([(14,62),(16,54),(24,50),(118,50),(130,54),(132,62)]),S,tone=2,tex=P['tex'])
    for x in range(16,132,7):A.pix(x,51,S[4]);A.pix(x,58,S[4])
    for x in range(30,128,24):A.line([(x,52),(x,60)],S.o)
    A.shape(Mrect(34,54,108,56),G,tone=1+(C.tick%2)+C.lit,grad=False,hl=False)
    # tracks
    trk=U(Mrect(16,62,126,74),Mell(8,62,28,74),Mell(114,62,134,74))
    A.shape(trk,D,tone=1,grad=False)
    for x in range(10,134):
        if (x+off)%4==0:A.pix(x,63,D[3]);A.pix(x,73,D[3])
    for k,cx in enumerate((24,42,60,78,96,114,128)):
        r=5 if k<6 else 4
        A.shape(Mell(cx-r,67-r+1,cx+r,67+r+1),B,tone=2,grad=False)
        a0=ph*math.radians(120)+k
        for j in range(3):
            a=a0+j*2*math.pi/3;A.line([(cx,68),(cx+math.cos(a)*(r-1.5),68+math.sin(a)*(r-1.5))],B.o)
        A.pix(cx,68,S[4])
    # drill
    m=Mpoly([(20,43),(20,62),(0,52)])
    A.shape(m,S,tone=2,grad=False)
    px=m.load()
    for y in range(43,63):
        for x in range(0,21):
            if px[x,y] and (x*2+y+off*2+(0))%8<2:A.pix(x,y,S[0] if x>1 else S.o)
    A.pix(1,52,S[4])
    # sprite deck gun (real iron tank pixels) and main gun
    A.spr(sp('enemy-iron',16),0,64,30+b)
    A.shape(Mrect(0+rc,33+b,34+rc,38+b),S,tone=2,grad=False)
    A.shape(Mrect(-1+rc,31+b,7+rc,40+b),S,tone=3,grad=False)
    A.shape(Mrect(32,31+b,44,41+b),B,tone=3,grad=False)
    return (0+rc,35+b)
# ---------------------------------------------------------------- crystal: monolith carried on silver legs
def d_crystal(A,C):
    P=PAL['enemy-crystal'];B=P['body'];Sv=P['silver'];G=P['glow'];b=C.b;ph=C.ph;rc=C.rc;T=P['tex']
    hips=[(50,50),(66,52),(86,52),(102,50)];fx=[14,42,102,130]
    def tip(A,ft):A.shape(Mpoly([(ft[0]-2,ft[1]-3),(ft[0]+2,ft[1]-3),(ft[0],ft[1]+1)]),Sv,tone=4,grad=False)
    for i,o in ((1,.5),(2,0.)):legs(A,[hips[i]],[fx[i]],ph,[o],20,12,26,30,Sv,w=4,tone=1,bend=1,foot=tip)
    A.spr(sp('enemy-crystal',15),(C.tick*2)%8,84,30+b)
    pts=[(28,44),(40,34),(62,28),(100,26),(120,34),(128,46),(112,56),(48,58)]
    body=Mpoly([(x,y+b) for x,y in pts]);A.shape(body,B,tone=2,tex=T)
    facets=[([(28,44),(48,58),(66,40),(40,34)],1),([(40,34),(62,28),(74,36),(66,40)],4),([(62,28),(100,26),(96,38),(74,36)],3),([(100,26),(120,34),(96,38)],2),
       ([(66,40),(74,36),(96,38),(112,56),(48,58)],2),([(96,38),(120,34),(128,46),(112,56)],1)]
    for p,t in facets:
        m=Inter(Mpoly([(x,y+b) for x,y in p]),body);A.shape(m,B,tone=t,outline=False,hl=False,grad=False,tex=T)
        A.line([(x,y+b) for x,y in p]+[(p[0][0],p[0][1]+b)],B.o)
    for x,y,h in ((40,34,12),(54,30,16),(112,32,14),(122,40,10)):
        A.shape(Mpoly([(x-4,y+b+2),(x+1,y-h+b),(x+6,y+b+2)]),B,tone=3,tex=T)
    A.shape(Mell(20,32+b,42,54+b),Sv,tone=2,grad=False);A.shape(Mell(24,36+b,38,50+b),G,tone=2+C.lit+(C.tick%2),grad=False,hl=False)
    A.shape(Mpoly([(0+rc,43+b),(22+rc,36+b),(26+rc,42+b),(26+rc,46+b),(22+rc,52+b)]),Sv,tone=3,grad=False)
    A.shape(Mpoly([(2+rc,43+b),(18+rc,40+b),(18+rc,46+b)]),G,tone=3,grad=False,hl=False)
    for i,o in ((0,0.),(3,.5)):legs(A,[hips[i]],[fx[i]],ph,[o],20,12,26,30,Sv,w=5,tone=3,bend=1,foot=tip)
    return (1+rc,44+b)
# ---------------------------------------------------------------- abyss: pressure dome on tentacles
def d_abyss(A,C):
    P=PAL['enemy-abyss'];B=P['body'];Sh=P['shell'];G=P['glow'];b=C.b;ph=C.ph;rc=C.rc;T=P['tex']
    def tent(x0,side,k,tone,L):
        pts=[];n=30
        for i in range(n+1):
            s=i/n;wv=math.sin(2*math.pi*(ph-s*1.0+k*.19))
            x=x0+side*(s*L+6*s*s)+5*wv*s;y=50+b+(24-b)*(1-(1-s)**2.2)+1.5*math.cos(2*math.pi*(ph-s+k*.19))*s
            pts.append((x,min(74,y),4.4*(1-s)+1.2))
        A.shape(Mcircles(pts),B,tone=tone,tex=T,grad=False)
    for k,(x,sd,L) in enumerate(((38,-1,18),(58,-1,12),(80,1,12),(100,1,16))):tent(x,sd,k,1,L)
    for k,(x,sd,L) in enumerate(((22,-1,10),(44,-1,20),(66,1,8),(88,1,22),(110,1,14),(124,1,10))):tent(x,sd,k+4,2,L)
    for y in (45,51):
        A.shape(Mrect(2+rc,y+b,34+rc,y+4+b),Sh,tone=2,grad=False);A.shape(Mrect(0+rc,y-1+b,5+rc,y+5+b),Sh,tone=3,grad=False)
        A.shape(Mrect(1+rc,y+1+b,3+rc,y+3+b),G,tone=1+C.lit+(C.tick%2),grad=False,hl=False,outline=False)
    A.shape(Mpoly([(14,50+b),(26,43+b),(118,43+b),(130,50+b),(120,58+b),(24,58+b)]),Sh,tone=2,tex=T)
    dome=Inter(Mell(24,12+b,120,90+b),Mrect(0,0,143,46+b))
    A.shape(dome,Sh,tone=2,tex=T)
    for fct in (-.8,-.52,-.24,.06,.34,.62,.88):
        pts=[(72+fct*48*math.sin(p/10*math.pi/2),51+b-39*math.cos(p/10*math.pi/2)) for p in range(0,11)]
        A.fill(Inter(Mline(pts,1),dome),Sh.o)
    for x in range(30,116,7):A.pix(x,46+b,Sh[4])
    A.shape(Mell(36,22+b,54,40+b),G,tone=2+C.lit+(C.tick%2),grad=False)
    A.shape(Mell(42,28+b,48,34+b),Sh,tone=0,grad=False,outline=False);A.pix(44,29+b,G[4])
    for k,x in enumerate((64,76,88,100)):A.shape(Mell(x,49+b,x+5,54+b),G,tone=1+((C.tick+k)%3),grad=False,hl=False)
    A.line([(100,13+b),(110,2+b)],Sh[3]);A.pix(110,2+b,G[4]);A.pix(111,2+b,G[2])
    A.spr(sp('enemy-abyss',3),C.tick*2%8,26,14+b-(C.tick%2)*2)
    return (0+rc,47+b)
# ---------------------------------------------------------------- swarm: needle-launching hornet carrier
def d_swarm(A,C):
    P=PAL['enemy-swarm'];Y=P['yel'];K=P['blk'];G=P['glow'];b=C.b;ph=C.ph;rc=C.rc
    # wings (stippled, behind)
    fl=math.sin(2*math.pi*C.tick/4)*.5+.5
    for rot,wd in ((0,1),(1,0)):
        up=(10+8*fl)*(1 if rot==0 else .75)
        pts=[(86,30+b),(100-12*rot,30+b-up*1.6),(128-8*rot,22+b-up),(132-10*rot,36+b-up*.4),(104,36+b)]
        m=Mpoly(pts);bb=m.getbbox();px=m.load()
        mm=Image.new('L',(W,H),0);mp=mm.load()
        for y in range(bb[1],bb[3]):
            for x in range(bb[0],bb[2]):
                if px[x,y] and ((x+y)%2==0 or not (px[x-1,y] and px[x+1,y] and px[x,y-1] and px[x,y+1])):mp[x,y]=255
        A.fill(mm,Y[1+rot])
        A.line(pts+[pts[0]],Y[0])
    # legs
    hips=[(34,52),(46,54),(58,55),(84,55),(98,54),(112,52)];fx=[18,36,52,92,110,128];offs=[0,.5,0,.5,0,.5]
    for i,(h,f0,o) in enumerate(zip(hips,fx,offs)):
        fx_,fy_=gait(ph+o,f0,9,6);knee,ft=ik(h,(fx_,fy_),15,17,-1)
        A.line([h,knee,ft],K[0],3);A.line([h,knee,ft],K[2] if i%2 else Y[1],1)
        A.line([(ft[0]-2,ft[1]),(ft[0]+1,ft[1])],K[0],2)
    # shell
    body=U(Mell(30,22+b,130,60+b),Mpoly([(8,42+b),(44,23+b),(44,59+b)]))
    A.shape(body,Y,tone=2,tex=P['tex'])
    for x0,x1 in ((48,54),(66,72),(84,90),(102,108)):
        A.shape(Inter(Mrect(x0,0,x1,H),body),K,tone=2,grad=False)
    A.shape(Inter(Mrect(0,50+b,143,62+b),body),Y,tone=1,grad=False,tex=P['tex'])
    cells=Sub(body,U(*[Mrect(x0,0,x1,H) for x0,x1 in ((48,54),(66,72),(84,90),(102,108))]))
    for rowi,cy in enumerate((30,38,46,54)):
        for cxh in range(36+(rowi%2)*6,122,12):
            hx=[(cxh+5*math.cos(math.radians(60*q+30))*1.0,cy+b+4.6*math.sin(math.radians(60*q+30))) for q in range(6)]
            A.fill(Inter(Mline(hx+[hx[0]],1),cells),Y[1])
            A.pix(cxh-3,cy+b-3,Y[4])
    # nose launcher and needles
    A.shape(Mrect(4+rc,38+b,26+rc,46+b),K,tone=2,grad=False)
    for k,y in enumerate((39,42,45)):A.line([(0+rc,y+b),(8+rc,y+b)],Y[4]);A.pix(0+rc,y+b,G[3+(0 if C.lit==0 else 1)])
    A.shape(Mell(20,36+b,32,48+b),G,tone=1+C.lit+(C.tick%2),grad=False,hl=False)
    # hornet escorts (real sprites)
    A.spr(sp('enemy-swarm',2),C.tick*2%8,26,22+b-2*(C.tick%2))
    return (0+rc,42+b)
# ---------------------------------------------------------------- null: hovering void core
def d_null(A,C):
    P=PAL['enemy-null'];Bn=P['bone'];V=P['void'];G=P['glow'];b=C.b;ph=C.ph;rc=C.rc
    th=2*math.pi*ph
    # ground shadow (dithered)
    for y,x0,x1 in ((74,28,118),(75,38,108)):
        for x in range(x0,x1):
            if (x+y)%2==0:A.pix(x,y,(8,4,12))
    cx,cy=72,36+b
    def ring(rx,ry,tilt,back):
        for i in range(0,360,9):
            a=math.radians(i)+th*.0+ (th if True else 0)
            x=cx+rx*math.cos(a);y=cy+ry*math.sin(a)
            if (math.sin(a)<0)==back:
                A.pix(x,y,G[3] if i%18==0 else G[2]);A.pix(x+1,y,G[2]);A.pix(x,y+1,G[1]);A.pix(x+1,y+1,G[1])
    ring(58,9,0,True)
    # keel crescent
    keel=Sub(Mell(20,38+b,128,80+b),Mell(10,26+b,140,66+b))
    A.shape(keel,Bn,tone=2,tex=P['tex'])
    # core
    A.shape(Mell(cx-15,cy-15,cx+15,cy+15),V,tone=2,grad=False)
    A.shape(Mell(cx-6,cy-6,cx+6,cy+6),G,tone=2+C.lit+(C.tick%2),grad=False,hl=False)
    A.pix(cx-1,cy-1,G[4]);A.pix(cx,cy-1,G[4])
    # side crescents orbiting
    dx=round(3*math.sin(th))
    A.shape(Sub(Mell(18+dx,8+b,64+dx,62+b),Mell(30+dx,4+b,76+dx,58+b)),Bn,tone=3,tex=P['tex'])
    A.shape(Sub(Mell(80-dx,8+b,126-dx,62+b),Mell(68-dx,4+b,114-dx,58+b)),Bn,tone=2,tex=P['tex'])
    # top halo crescent
    A.shape(Sub(Mell(52,0+b,92,26+b),Mell(48,6+b,96,34+b)),Bn,tone=4)
    # emitter horns (front)
    A.shape(Mpoly([(2+rc,30+b),(22+rc,26+b),(30+rc,34+b),(16+rc,34+b)]),Bn,tone=3,grad=False)
    A.shape(Mpoly([(2+rc,44+b),(22+rc,46+b),(30+rc,38+b),(16+rc,38+b)]),Bn,tone=2,grad=False)
    A.shape(Mell(8+rc,34+b,14+rc,40+b),G,tone=2+C.lit,grad=False,hl=False)
    ring(58,9,0,False)
    for i in range(0,360,12):
        a=math.radians(i)+th*(-1)
        x=cx+9*math.cos(a);y=cy+30*math.sin(a)
        if math.cos(a)>0:A.pix(x,y,G[3]);A.pix(x,y+1,G[1])
    # null sprite lance as a real-pixel decoration under the keel
    A.spr(sp('enemy-null',0),C.tick*2%8,126,22+b-2*(C.tick%2))
    return (6+rc,37+b)
# ---------------------------------------------------------------- wildlife: carapace beast with a hive
def d_wild(A,C):
    P=PAL['wildlife'];B=P['body'];Bn=P['bone'];Pl=P['plum'];G=P['glow'];O=P['orange'];b=C.b;ph=C.ph;rc=C.rc;T=P['tex']
    def claw(A,ft):A.shape(Mpoly([(ft[0]-5,ft[1]+1),(ft[0]-5,ft[1]-2),(ft[0]+3,ft[1]-3),(ft[0]+2,ft[1]+1)]),Bn,tone=3,grad=False)
    hips=[(42,62),(68,64),(94,64),(116,62)];fx=[22,52,96,128]
    for i,o in ((1,.5),(2,0.)):legs(A,[hips[i]],[fx[i]],ph,[o],12,7,12,14,B,w=5,tone=1,foot=claw)
    tail=[]
    for i in range(20):
        s=i/19;a=-0.5+s*2.5;tail.append((130+13*math.sin(a)+2*math.sin(2*math.pi*ph+s*3),60+b-34*s+6*math.sin(s*3),3.6*(1-s)+1.2))
    A.shape(Mcircles(tail),B,tone=2,tex=T,grad=False)
    tx,ty,_=tail[-1];A.shape(Mpoly([(tx-3,ty+1),(tx+1,ty-9),(tx+4,ty+2)]),Bn,tone=3,grad=False)
    A.spr(sp('wildlife',40),(C.tick*2)%8,94,36+b)
    shell=Mell(26,30+b,138,68+b)
    A.shape(Mell(30,46+b,132,72+b),Pl,tone=1,tex=T)
    A.shape(shell,B,tone=1,tex=T)
    for inset,t in ((5,2),(11,3),(18,2)):
        m=Mell(26+inset,30+b+inset*.8,138-inset,68+b-inset*.2);A.shape(Inter(m,Mrect(0,0,143,60+b)),B,tone=t,outline=False,hl=False,grad=False,tex=T)
        A.fill(Sub(Inter(m,Mrect(0,0,143,60+b)),Inter(Mell(26+inset+1,30+b+inset*.8+1,138-inset-1,68+b-inset*.2-1),Mrect(0,0,143,60+b))),B.o)
    for x in (52,70,88,106):A.fill(Inter(Mline([(x,32+b+abs(x-82)//6),(x-(x-82)//3,56+b)],1),Mell(27,31+b,137,67+b)),B.o)
    A.fill(Sub(shell,Mell(27,31+b,137,67+b)),B.o)
    for x,h in ((50,9),(62,11),(76,12),(112,11),(124,9),(134,7)):
        yy=33+b+round(((x-82)/54)**2*16)
        A.shape(Mpoly([(x-3,yy+3),(x-1,yy-h),(x+3,yy+3)]),Bn,tone=3,grad=False)
    A.shape(Mpoly([(36,42+b),(26,36+b),(12,40+b),(2,52+b),(6,64+b),(22,70+b),(40,66+b)]),B,tone=2,tex=T)
    A.shape(Mpoly([(28,40+b),(18,20+b),(31,36+b)]),Bn,tone=3,grad=False);A.shape(Mpoly([(34,40+b),(30,20+b),(41,40+b)]),Bn,tone=2,grad=False)
    A.shape(Mpoly([(6,58+b),(-1,70+b),(8,72+b),(16,62+b)]),Bn,tone=3,grad=False)
    A.shape(Mpoly([(16,64+b),(16,73+b),(24,73+b),(28,64+b)]),Bn,tone=2,grad=False)
    A.shape(Mell(14,42+b,21,49+b),G,tone=2+C.lit,grad=False,hl=False)
    A.shape(Mell(9-rc,58+b,19-rc,66+b),G,tone=1+C.lit+(C.tick%2),grad=False,hl=False)
    for k,(x,y,r) in enumerate(((58,36,4),(72,34,5),(114,38,4),(126,44,3))):
        A.shape(Mell(x-r,y-r+b,x+r,y+r+b),G if k%2 else O,tone=1+((C.tick+k)%3)+C.lit,grad=False)
    for i,o in ((0,0.),(3,.5)):legs(A,[hips[i]],[fx[i]],ph,[o],12,7,12,14,B,w=6,tone=2,foot=claw)
    return (6-rc,62+b)
DESIGNS=dict(enemy=d_enemy)
DESIGNS={'enemy':d_enemy,'enemy-iron':d_iron,'enemy-crystal':d_crystal,'enemy-abyss':d_abyss,'enemy-swarm':d_swarm,'enemy-null':d_null,'wildlife':d_wild}
build_pal()
