"""Generate SD assets using Pillow: python tools/make_assets.py /path/to/sd."""
from pathlib import Path
import sys, struct, random
from PIL import Image, ImageDraw
root=Path(sys.argv[1])/'ChaosHead'
def write(path, images):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('wb') as f:
        for im in images:
            for r,g,b in im.convert('RGB').getdata():
                f.write(struct.pack('<H',((r>>3)<<11)|((g>>2)<<5)|(b>>3)))
def unit(t,side,frame):
    im=Image.new('RGB',(48,48),(255,0,255)); d=ImageDraw.Draw(im)
    k=t%8; tier=t//8; c=(255,70,60) if side else (30,220,255)
    steel=(180+tier*12,190+tier*10,210+tier*8); dark=(32,42,65)
    if k in (4,6):
        d.rounded_rectangle((3,35,40,46),4,fill=dark)
        for x in range(8,39,8): d.ellipse((x-3,37,x+3,43),fill=steel)
        d.polygon([(4,34),(10,25),(34,25),(40,35)],fill=steel,outline=dark)
        d.rectangle((16,19,31,26),fill=dark);d.rectangle((28,20,46,23),fill=c)
        if k==6:d.line((20,18,38,9),fill=steel,width=5)
    elif k==5:
        y=16+frame%4
        d.ellipse((3,y,44,y+13),fill=steel,outline=dark)
        d.rectangle((15,y+3,32,y+8),fill=c)
        for x in (10,36):d.polygon([(x-3,y+12),(x+3,y+12),(x,y+20)],fill=c)
    else:
        w=12 if k==7 else 8; a=frame%4-2
        for x,delta in ((19,a),(28,-a)):
            d.line((x,31,x+delta,44),fill=dark,width=7);d.line((x,31,x+delta,42),fill=steel,width=4)
        d.polygon([(24-w,17),(24+w,17),(30,34),(18,34)],fill=steel,outline=dark)
        d.rectangle((18,7,30,18),fill=steel,outline=dark);d.rectangle((21,10,30,13),fill=c)
        d.rectangle((22,22,26,26),fill=c);d.rectangle((29,23,45,27),fill=dark);d.line((34,23,45,23),fill=c,width=2)
        if k==1:d.ellipse((30,15,46,35),outline=c,width=2)
        if k==3:d.line((31,25,47,25),fill=c,width=2)
        if k==0:d.polygon([(15,18),(8,12),(12,30)],fill=steel)
    for i in range(tier):d.point((17+i*3,5),fill=c)
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if side else im
for side,name in enumerate(('ally','enemy')):
    for t in range(40):write(root/'units'/name/f'{t:02}.rgb',[unit(t,side,f) for f in range(8)])
for stage in range(1,101):
    rng=random.Random(stage); im=Image.new('RGB',(640,132));d=ImageDraw.Draw(im)
    for y in range(132):d.line((0,y,639,y),fill=(12+y//5,12+y//8,35+y//3))
    for x in range(0,640,24):
        h=rng.randrange(20,100);d.rectangle((x,132-h,x+19,131),fill=(28,34,65))
        for y in range(136-h,130,10):d.rectangle((x+4,y,x+6,y+3),fill=(35,110,150))
    write(root/'stages'/f'{stage:03}.rgb',[im])
print(root)
