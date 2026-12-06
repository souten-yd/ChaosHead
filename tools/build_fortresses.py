"""Package ten fortress hulls; upgrades and weapons are shared modular parts."""
import hashlib,json,struct
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]/'assets/fortresses'
source=Image.open(root/'atlas.png').convert('RGBA')
entries=json.loads((root/'catalog.json').read_text())
def main_body(cell):
    """The atlas is cut on an even 5x2 grid, so a cell also catches stray ends of its neighbours
    (a wheel, a gun tip, single dots).  Keep the largest opaque island and the islands that lie
    within its box (antennas, spires); clear everything else to transparent."""
    w,h=cell.size;alpha=cell.getchannel('A').load();label=[[0]*w for _ in range(h)];islands=[]
    for sy in range(h):
        for sx in range(w):
            if alpha[sx,sy]<128 or label[sy][sx]:continue
            n=len(islands)+1;stack=[(sx,sy)];label[sy][sx]=n;pts=[]
            while stack:
                x,y=stack.pop();pts.append((x,y))
                for dx in (-1,0,1):
                    for dy in (-1,0,1):
                        u,v=x+dx,y+dy
                        if 0<=u<w and 0<=v<h and not label[v][u] and alpha[u,v]>=128:label[v][u]=n;stack.append((u,v))
            islands.append(pts)
    if not islands:return cell
    body=max(islands,key=len);x0=min(x for x,_ in body)-2;x1=max(x for x,_ in body)+2;y0=min(y for _,y in body)-2;y1=max(y for _,y in body)+2
    out=cell.copy();px=out.load()
    for pts in islands:
        if pts is body:continue
        if all(x0<=x<=x1 and y0<=y<=y1 for x,y in pts):continue
        for x,y in pts:px[x,y]=(0,0,0,0)
    return out
for i,b in enumerate(entries):
    row,col=divmod(i,5)
    cell=source.crop((round(col*source.width/5),round(row*source.height/2),round((col+1)*source.width/5),round((row+1)*source.height/2)))
    cell=main_body(cell)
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
