"""Package ten fortress hulls; upgrades and weapons are shared modular parts."""
import hashlib,json,struct
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]/'assets/fortresses'
source=Image.open(root/'atlas.png').convert('RGBA')
entries=json.loads((root/'catalog.json').read_text())
for i,b in enumerate(entries):
    row,col=divmod(i,5)
    cell=source.crop((round(col*source.width/5),round(row*source.height/2),round((col+1)*source.width/5),round((row+1)*source.height/2)))
    cell=cell.crop(cell.getchannel('A').point(lambda a:255 if a>=200 else 0).getbbox())
    cell.thumbnail((134,66),Image.Resampling.NEAREST)
    image=Image.new('RGBA',(144,80))
    image.alpha_composite(cell,((144-cell.width)//2,75-cell.height))
    folder=root/b['key'];folder.mkdir(exist_ok=True)
    image.save(folder/'hull.png')
    raw=bytearray()
    for r,g,blue,a in image.getdata():
        v=((r>>3)<<11)|((g>>2)<<5)|(blue>>3) if a>=128 else 0xf81f
        if a>=128 and v==0xf81f:v=0xf81e
        raw.extend(struct.pack('<H',v))
    (folder/'hull.rgb').write_bytes(raw)
    occupied=[(x,y) for y in range(80) for x in range(144) if image.getpixel((x,y))[3]>=200]
    def socket(x,y):return list(min(occupied,key=lambda xy:(xy[0]-x)**2+(xy[1]-y)**2))
    b.update(bounds=[min(x for x,y in occupied),min(y for x,y in occupied),max(x for x,y in occupied),max(y for x,y in occupied)],width=144,height=80,sheet=b['key']+'/hull.png',rgb=b['key']+'/hull.rgb',sha256=hashlib.sha256(raw).hexdigest(),
        sockets=dict(turret=socket(94,34),main=socket(97,27),missile=socket(26,41),reactor=socket(12,47),shield=socket(18,24),hangar=socket(35,60),armor=[socket(x,52) for x in range(24,123,18)]),
        levels=[dict(level=lv,name=name) for lv,name in enumerate(['標準車体','装甲強化','支援武装','戦略改装','最終戦略改造'])])
    assert len(raw)==23040
(root/'manifest.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
assert len(entries)==10 and len({b['sha256'] for b in entries})==10
print('Verified: 10 unique fortress hulls; 5 modular upgrade levels each')
