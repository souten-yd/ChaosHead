"""Pixel-art toolkit for the enemy mobile fortress prototypes (Pillow only, no anti-aliasing)."""
import math,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops
ROOT=Path(__file__).resolve().parents[2]
W,H=144,80;GY=75
def hexc(s):s=s.lstrip('#');return tuple(int(s[i:i+2],16) for i in (0,2,4))
class Ramp:
    def __init__(s,cols,o=None):
        s.c=[tuple(c) for c in cols];s.o=tuple(o) if o else tuple(max(0,int(v*.45)) for v in s.c[0])
    def __getitem__(s,i):return s.c[max(0,min(4,i))]
def mix(a,b,t):return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def luma(c):return .3*c[0]+.59*c[1]+.11*c[2]
def sprite_pixels(paths,frame=0):
    px=[]
    for p in paths:
        im=Image.open(p).convert('RGBA').crop((frame*48,0,frame*48+48,48))
        px+=[(luma(c),c[:3]) for c in im.getdata() if c[3]>200]
    return sorted(px)
def ramp_from(paths,cuts=(.02,.2,.42,.65,.9)):
    px=sprite_pixels(paths);n=len(px);out=[]
    for c in cuts:
        i=int(n*c);sl=px[max(0,i-n//25):i+n//25+1]
        out.append(tuple(sum(q[1][k] for q in sl)//len(sl) for k in range(3)))
    return Ramp(out,o=mix(out[0],(0,0,0),.35))
class Tex:
    """Texture deltas (-1/0/+1) taken from the real pixels of a faction sprite (relative brightness)."""
    def __init__(s,path,frame=0,thr=.32):
        im=Image.open(path).convert('RGBA').crop((frame*48,0,frame*48+48,48));bb=im.getchannel('A').point(lambda a:255 if a>200 else 0).getbbox()
        im=im.crop(bb);s.w,s.h=im.size;ls=[luma(c) for c in im.getdata() if c[3]>200];m=sum(ls)/max(1,len(ls))
        s.d=[]
        for c in im.getdata():
            if c[3]<=200:s.d.append(0)
            else:
                l=luma(c);s.d.append(1 if l>m*(1+thr) else -1 if l<m*(1-thr) else 0)
    def at(s,x,y):return s.d[(y%s.h)*s.w+(x%s.w)]
def mk():return Image.new('L',(W,H),0)
def Mpoly(pts):
    m=mk();ImageDraw.Draw(m).polygon([(round(x),round(y)) for x,y in pts],fill=255);return m
def Mell(x0,y0,x1,y1):
    m=mk();ImageDraw.Draw(m).ellipse([round(x0),round(y0),round(x1),round(y1)],fill=255);return m
def Mrect(x0,y0,x1,y1):
    m=mk();ImageDraw.Draw(m).rectangle([round(x0),round(y0),round(x1),round(y1)],fill=255);return m
def Mline(pts,w=2):
    m=mk();ImageDraw.Draw(m).line([(round(x),round(y)) for x,y in pts],fill=255,width=w,joint='curve');return m
def Mcircles(path):
    m=mk();d=ImageDraw.Draw(m)
    for x,y,r in path:d.ellipse([round(x-r),round(y-r),round(x+r),round(y+r)],fill=255)
    return m
def U(*ms):
    o=ms[0]
    for m in ms[1:]:o=ImageChops.lighter(o,m)
    return o
def Sub(a,b):return ImageChops.subtract(a,b)
def Inter(a,b):return ImageChops.darker(a,b)
def ik(hip,foot,l1,l2,bend=1):
    dx,dy=foot[0]-hip[0],foot[1]-hip[1];d=math.hypot(dx,dy);d=max(d,1e-3)
    if d>l1+l2-.5:k=(l1+l2-.5)/d;dx*=k;dy*=k;d=l1+l2-.5
    a=(l1*l1-l2*l2+d*d)/(2*d);hh=math.sqrt(max(0,l1*l1-a*a))
    mx,my=hip[0]+dx*a/d,hip[1]+dy*a/d
    return (mx+bend*hh*dy/d,my-bend*hh*dx/d),(hip[0]+dx,hip[1]+dy)
def gait(u,fx0,stride,lift,gy=74):
    u%=1
    if u<.6:return fx0-stride*(.5-u/.6),gy
    v=(u-.6)/.4;return fx0+stride/2-stride*v,gy-lift*math.sin(math.pi*v)
class Art:
    def __init__(s):s.im=Image.new('RGBA',(W,H),(0,0,0,0));s.px=s.im.load()
    def shape(s,mask,ramp,tone=2,tex=None,outline=True,grad=True,hl=True,dither=None):
        bb=mask.getbbox()
        if not bb:return
        x0,y0,x1,y1=bb;w,h=x1-x0,y1-y0;mp=mask.load()
        du=[[0]*w for _ in range(h)];dl=[[0]*w for _ in range(h)];dd=[[0]*w for _ in range(h)];dr=[[0]*w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                if mp[x0+x,y0+y]:du[y][x]=(du[y-1][x] if y else 0)+1;dl[y][x]=(dl[y][x-1] if x else 0)+1
        for y in range(h-1,-1,-1):
            for x in range(w-1,-1,-1):
                if mp[x0+x,y0+y]:dd[y][x]=(dd[y+1][x] if y<h-1 else 0)+1;dr[y][x]=(dr[y][x+1] if x<w-1 else 0)+1
        for y in range(h):
            for x in range(w):
                if not mp[x0+x,y0+y]:continue
                X,Y=x0+x,y0+y;a,b,c,d=du[y][x],dl[y][x],dd[y][x],dr[y][x]
                if outline and min(a,b,c,d)==1:col=ramp.o
                else:
                    t=tone
                    if hl and (a==2 or b==2) and min(c,d)>2:t+=1
                    elif hl and (c==2 or d==2) and min(a,b)>2:t-=1
                    elif grad and h>=12 and (y/h)>.62:t-=1
                    if tex is not None:t+=tex.at(X,Y)
                    if dither and (X+Y)%2==0:t+=dither
                    col=ramp[t]
                s.px[X,Y]=col+(255,)
    def fill(s,mask,col):
        s.im.paste(Image.new('RGBA',(W,H),tuple(col)+(255,)),(0,0),mask)
    def pix(s,x,y,col):
        x,y=round(x),round(y)
        if 0<=x<W and 0<=y<H:s.px[x,y]=tuple(col)+(255,)
    def line(s,pts,col,w=1):
        m=Mline(pts,w);s.fill(m,col)
    def spr(s,path,frame,cx,by,anchor0=True,flip=False):
        im=Image.open(path).convert('RGBA');f0=im.crop((0,0,48,48));bb=f0.getchannel('A').point(lambda a:255 if a>200 else 0).getbbox()
        f=im.crop((frame*48,0,frame*48+48,48))
        if flip:f=f.transpose(Image.FLIP_LEFT_RIGHT);bb=(48-bb[2],bb[1],48-bb[0],bb[3])
        ox=round(cx-(bb[0]+bb[2])/2);oy=round(by-bb[3]);s._pasteclip(f,ox,oy)
    def _pasteclip(s,f,ox,oy):
        for y in range(48):
            for x in range(48):
                c=f.getpixel((x,y))
                if c[3]>200 and 0<=ox+x<W and 0<=oy+y<H:s.px[ox+x,oy+y]=c
def to_rgb565(im):
    import struct
    raw=bytearray()
    for r,g,b,a in im.getdata():
        v=((r>>3)<<11)|((g>>2)<<5)|(b>>3) if a>=128 else 0xf81f
        if a>=128 and v==0xf81f:v=0xf81e
        raw.extend(struct.pack('<H',v))
    return bytes(raw)
def clean_alpha(im):
    """Keep only fully opaque or fully transparent pixels (no blending)."""
    a=im.getchannel('A').point(lambda v:255 if v>=128 else 0);o=im.copy();o.putalpha(a);return o
