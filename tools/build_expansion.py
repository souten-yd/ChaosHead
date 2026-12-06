"""Package generated expansion atlases; no repainting of the source artwork.
Each source cell becomes an eight-frame 48px translation-only sprite sheet.
"""
from pathlib import Path
from PIL import Image
import hashlib, json, struct, zipfile
ROOT=Path(__file__).resolve().parents[1]
PACK=ROOT/'assets/expansion'
briefs=json.loads((PACK/'briefs.json').read_text())
manifest=[]
for b in briefs:
    source=PACK/b['key']/'atlas.png'
    if not source.exists():
        raise FileNotFoundError(source)
    atlas=Image.open(source).convert('RGBA')
    for uid in range(b['count']):
        row,col=divmod(uid,b['cols'])
        bounds=(round(col*atlas.width/b['cols']),round(row*atlas.height/b['rows']),round((col+1)*atlas.width/b['cols']),round((row+1)*atlas.height/b['rows']))
        cell=atlas.crop(bounds)
        cell.thumbnail((40,40),Image.Resampling.NEAREST)
        sheet=Image.new('RGBA',(384,48))
        raw=bytearray()
        for f in range(8):
            frame=Image.new('RGBA',(48,48))
            dx=(0,1,2,1,0,-1,-2,-1)[f]*(1 if b['side']=='ally' else -1)
            dy=(0,-1,-2,-1,0,1,0,-1)[f]
            frame.alpha_composite(cell,((48-cell.width)//2+dx,45-cell.height+dy))
            sheet.paste(frame,(f*48,0))
            for r,g,blue,a in frame.getdata():
                v=((r>>3)<<11)|((g>>2)<<5)|(blue>>3) if a>=128 else 0xf81f
                if a>=128 and v==0xf81f:v=0xf81e
                raw.extend(struct.pack('<H',v))
        imagepath=PACK/b['key']/'sprites'/f'{uid:02}.png'
        imagepath.parent.mkdir(exist_ok=True,parents=True)
        sheet.save(imagepath)
        rgbpath=PACK/'sd/ChaosHead/units'/b['key']/f'{uid:02}.rgb'
        rgbpath.parent.mkdir(exist_ok=True,parents=True)
        rgbpath.write_bytes(raw)
        assert len(raw)==36864
        manifest.append(dict(key=f'{b["key"]}-{uid:02}',faction=b['key'],id=uid,side=b['side'],kind=b['kind'],width=48,height=48,frames=8,sheet=str(imagepath.relative_to(PACK)),rgb=str(rgbpath.relative_to(PACK)),sha256=hashlib.sha256(raw).hexdigest(),animation='whole-sprite translation; articulated gait not included'))
assert len(manifest)==300
assert len({u['sha256'] for u in manifest})==300
(PACK/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
with zipfile.ZipFile(PACK/'chaoshead-expansion-300.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in PACK.rglob('*'):
        if p.is_file() and p.suffix!='.zip':z.write(p,p.relative_to(PACK))
print('Verified: 300 unique expansion units / 2400 frames, grouped by faction')
