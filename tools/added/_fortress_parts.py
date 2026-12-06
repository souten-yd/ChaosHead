"""Modification-level overlays (full 144x80 RGBA, same coordinate system as the hull) for each faction."""
from _fortress_designs import *
MOUNT={ # sup: support turrets, pod: missile pod, core: reactor, dish: shield emitter, main: final weapon (x,y of its muzzle), plates: armour polygons
 'enemy':dict(style='gun',ramp='red',sup=[(44,26),(96,26)],pod=(112,20),core=(120,46),dish=(22,28),main=(2,20),plates=[[(34,50),(50,50),(52,58),(36,58)],[(58,50),(74,50),(76,58),(60,58)],[(82,50),(98,50),(100,58),(84,58)],[(104,50),(116,50),(118,58),(106,58)],[(12,44),(20,38),(24,52),(14,52)]]),
 'enemy-iron':dict(style='gun',ramp='steel',sup=[(94,28),(22,28)],pod=(112,40),core=(60,56),dish=(104,24),main=(0,25),plates=[[(30,40),(40,32),(44,44),(32,48)],[(100,36),(110,44),(108,50),(98,46)],[(36,57),(60,57),(62,61),(38,61)],[(70,57),(104,57),(106,61),(72,61)],[(14,50),(24,46),(26,54),(16,56)]]),
 'enemy-crystal':dict(style='crystal',ramp='silver',sup=[(52,28),(108,30)],pod=(78,24),core=(76,46),dish=(36,32),main=(0,40),plates=[[(34,44),(44,38),(50,52),(40,54)],[(96,36),(112,36),(118,46),(104,50)],[(60,50),(80,48),(86,56),(64,58)],[(124,44),(130,48),(122,54)]]),
 'enemy-abyss':dict(style='tube',ramp='shell',sup=[(60,8),(84,8)],pod=(100,18),core=(72,32),dish=(30,16),main=(0,40),plates=[[(28,30),(40,22),(44,34),(30,38)],[(96,30),(108,36),(110,42),(98,42)],[(50,10),(70,6),(70,12),(52,16)],[(18,50),(40,50),(44,58),(24,58)]]),
 'enemy-swarm':dict(style='needle',ramp='blk',sup=[(52,20),(100,22)],pod=(70,16),core=(76,40),dish=(40,24),main=(0,34),plates=[[(34,34),(46,28),(50,42),(36,46)],[(110,34),(122,38),(120,50),(108,48)],[(58,52),(100,52),(98,58),(60,58)],[(56,22),(90,22),(92,26),(58,26)]]),
 'enemy-null':dict(style='orb',ramp='bone',sup=[(40,10),(104,10)],pod=(72,66),core=(72,36),dish=(36,56),main=(0,37),plates=[[(54,50),(90,50),(96,58),(48,58)],[(38,4),(52,2),(48,8)],[(92,2),(106,4),(96,8)]]),
 'wildlife':dict(style='bio',ramp='bone',sup=[(46,30),(126,32)],pod=(110,34),core=(84,50),dish=(20,36),main=(0,60),plates=[[(36,42),(50,36),(54,48),(38,54)],[(66,50),(90,50),(94,58),(70,60)],[(112,48),(124,44),(128,56),(116,58)]])}
def _r(fac,name):return PAL[fac][name]
def small(A,fac,x,y):
    m=MOUNT[fac];st=m['style'];Rp=_r(fac,m['ramp']);G=PAL[fac]['glow']
    if st=='gun':
        A.shape(Mrect(x-12,y-2,x,y+1),Rp,tone=2,grad=False);A.shape(Mrect(x-12,y+2,x,y+4),Rp,tone=2,grad=False);A.shape(Mrect(x,y-4,x+10,y+6),Rp,tone=3,grad=False);return (x-12,y)
    if st=='crystal':
        A.shape(Mpoly([(x-14,y),(x,y-5),(x+8,y),(x,y+5)]),Rp,tone=3,grad=False);A.shape(Mpoly([(x-12,y),(x-3,y-2),(x-3,y+2)]),G,tone=3,hl=False,grad=False);return (x-14,y)
    if st=='tube':
        A.shape(Mrect(x-14,y-2,x+6,y+3),Rp,tone=2,grad=False);A.shape(Mrect(x-15,y-3,x-11,y+4),G,tone=2,grad=False,hl=False);return (x-15,y)
    if st=='needle':
        A.shape(Mell(x-5,y-4,x+7,y+4),Rp,tone=2,grad=False)
        for dy in (-2,0,2):A.line([(x-14,y+dy),(x-4,y+dy)],PAL[fac]['yel'][4])
        return (x-14,y)
    if st=='orb':
        A.shape(Sub(Mell(x-8,y-8,x+8,y+8),Mell(x-4,y-9,x+12,y+7)),Rp,tone=3,grad=False);A.shape(Mell(x-5,y-3,x,y+2),G,tone=2,grad=False,hl=False);return (x-6,y)
    A.shape(Mpoly([(x-10,y+1),(x-4,y-3),(x+4,y-3),(x+6,y+5),(x-4,y+6)]),_r(fac,'body'),tone=2,grad=False,tex=PAL[fac]['tex']);A.shape(Mpoly([(x-14,y+1),(x-8,y-1),(x-8,y+3)]),Rp,tone=3,grad=False);A.shape(Mell(x-2,y-6,x+4,y),G,tone=3,grad=False,hl=False);return (x-14,y)
def pod(A,fac,x,y):
    m=MOUNT[fac];st=m['style'];Rp=_r(fac,m['ramp']);G=PAL[fac]['glow']
    A.shape(Mrect(x,y,x+16,y+10),_r(fac,'body') if st in('gun','bio') else Rp,tone=2,grad=False)
    for k in range(3):
        tx=x+2+k*5
        if st=='crystal':A.shape(Mpoly([(tx-1,y),(tx+2,y-9),(tx+4,y)]),_r(fac,'body'),tone=3+(k%2),grad=False)
        elif st=='orb':A.shape(Mell(tx-1,y-6,tx+4,y-1),G,tone=2+k%2,grad=False)
        elif st=='bio':A.shape(Mell(tx-2,y-7,tx+4,y),G,tone=1+k,grad=False)
        elif st=='needle':A.line([(tx,y),(tx-5,y-9)],PAL[fac]['yel'][4])
        else:A.shape(Mpoly([(tx,y),(tx,y-7),(tx+2,y-9),(tx+3,y-7),(tx+3,y)]),PAL[fac]['glow'] if st=='tube' else _r(fac,'red') if fac=='enemy' else _r(fac,'steel'),tone=3,grad=False)
    return (x+8,y-9)
def core(A,fac,x,y):
    G=PAL[fac]['glow'];A.shape(Mell(x-6,y-6,x+6,y+6),_r(fac,MOUNT[fac]['ramp']),tone=1,grad=False);A.shape(Mell(x-4,y-4,x+4,y+4),G,tone=3,grad=False,hl=False);A.pix(x-1,y-1,G[4])
def dish(A,fac,x,y):
    G=PAL[fac]['glow'];Rp=_r(fac,MOUNT[fac]['ramp'])
    A.line([(x,y),(x,y+8)],Rp[0],2);A.shape(Sub(Mell(x-7,y-7,x+7,y+7),Mell(x-3,y-8,x+11,y+8)),Rp,tone=3,grad=False);A.shape(Mell(x-2,y-2,x+1,y+1),G,tone=3,grad=False,hl=False,outline=False)
def main(A,fac,x,y):
    m=MOUNT[fac];st=m['style'];Rp=_r(fac,m['ramp']);G=PAL[fac]['glow']
    if st=='gun':
        A.shape(Mrect(x,y-3,x+52,y+2),Rp,tone=2,grad=False);A.shape(Mrect(x-1,y-5,x+8,y+4),Rp,tone=3,grad=False)
        for k in range(3):A.shape(Mrect(x+16+k*10,y-6,x+20+k*10,y+5),G,tone=1+k,grad=False,hl=False)
    elif st=='crystal':
        A.shape(Mpoly([(x,y),(x+24,y-5),(x+54,y-4),(x+54,y+4),(x+24,y+5)]),Rp,tone=3,grad=False)
        for k in range(3):A.shape(Mell(x+14+k*12,y-8,x+18+k*12,y+8),G,tone=2,grad=False,hl=False)
    elif st=='tube':
        A.shape(Mrect(x,y-4,x+50,y+4),Rp,tone=2,grad=False);A.shape(Mrect(x-2,y-6,x+6,y+6),G,tone=2,grad=False)
        for k in range(3):A.line([(x+14+k*11,y-4),(x+14+k*11,y+4)],Rp.o)
    elif st=='needle':
        A.shape(Mrect(x+4,y-3,x+48,y+3),Rp,tone=2,grad=False)
        for dy in (-5,5):A.line([(x,y+dy),(x+30,y+dy)],PAL[fac]['yel'][3],1)
        A.line([(x-2,y),(x+8,y)],PAL[fac]['yel'][4],1);A.shape(Mell(x+28,y-5,x+38,y+5),G,tone=2,grad=False,hl=False)
    elif st=='orb':
        A.shape(Sub(Mell(x,y-12,x+26,y+12),Mell(x+8,y-13,x+34,y+11)),Rp,tone=3,grad=False);A.shape(Mell(x+10,y-3,x+16,y+3),G,tone=3,grad=False,hl=False)
        A.line([(x+30,y-12),(x+30,y+12)],G[2],1)
    else:
        A.shape(Mpoly([(x+2,y-2),(x+36,y-9),(x+52,y-7),(x+52,y+7),(x+36,y+9),(x+2,y+2)]),_r(fac,'body'),tone=2,grad=False,tex=PAL[fac]['tex']);A.shape(Mell(x+30,y-6,x+44,y+6),G,tone=3,grad=False,hl=False)
        A.shape(Mpoly([(x,y),(x+14,y-8),(x+14,y+8)]),Rp,tone=3,grad=False)
    return (x,y)
LEVELS=['標準車体','装甲強化','支援武装','戦略改装','最終戦略改造']
def overlays(fac):
    """Return {level: (Image, info)} for levels 1..4."""
    m=MOUNT[fac];out={};Rp=_r(fac,m['ramp'])
    A=Art()
    for p in m['plates']:A.shape(Mpoly(p),Rp,tone=3,tex=PAL[fac]['tex'])
    out[1]=(A.im,{})
    A=Art();mz=[small(A,fac,x,y) for x,y in m['sup']];out[2]=(A.im,{'muzzles':[list(q) for q in mz]})
    A=Art();pm=pod(A,fac,*m['pod']);core(A,fac,*m['core']);dish(A,fac,*m['dish']);out[3]=(A.im,{'muzzles':[list(pm)],'core':list(m['core']),'shield':list(m['dish'])})
    A=Art();mm=main(A,fac,*m['main']);out[4]=(A.im,{'muzzles':[list(mm)]})
    return out
