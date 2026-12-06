"""Package ten fortress hulls; upgrades and weapons are shared modular parts."""
import hashlib,json,struct
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]/'assets/fortresses'
source=Image.open(root/'atlas.png').convert('RGBA')
entries=json.loads((root/'catalog.json').read_text())
def fortress_boxes(image):
    """Each fortress is one opaque island in the atlas, but several reach 10-40 px into the
    neighbouring cell of the even 5x2 grid (cutting on the grid clipped them and left their ends
    in the neighbour).  Box every island and give it to the grid cell that holds its centre;
    dots inside a box stay with that fortress."""
    w,h=image.size;alpha=image.getchannel('A').load();seen=bytearray(w*h);islands=[]
    for sy in range(h):
        for sx in range(w):
            if alpha[sx,sy]<128 or seen[sy*w+sx]:continue
            seen[sy*w+sx]=1;stack=[(sx,sy)];box=[sx,sy,sx,sy];n=0
            while stack:
                x,y=stack.pop();n+=1;box=[min(box[0],x),min(box[1],y),max(box[2],x),max(box[3],y)]
                for dx in (-1,0,1):
                    for dy in (-1,0,1):
                        u,v=x+dx,y+dy
                        if 0<=u<w and 0<=v<h and not seen[v*w+u] and alpha[u,v]>=128:seen[v*w+u]=1;stack.append((u,v))
            islands.append((n,box))
    bodies=sorted(islands,key=lambda t:-t[0])[:10];cells={}
    for n,(x0,y0,x1,y1) in bodies:
        col=min(4,int((x0+x1)/2*5/w));row=min(1,int((y0+y1)/2*2/h));cells[row*5+col]=(x0,y0,x1+1,y1+1)
    assert len(cells)==10,'expected one fortress per grid cell'
    return cells
boxes=fortress_boxes(source)
for i,b in enumerate(entries):
    row,col=divmod(i,5)
    cell=source.crop(boxes[i])
    # The ten boxes do not overlap in this atlas, so a box holds only its own fortress (and its own dots).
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
