"""Slice AI atlases and assemble simple translation animation, SD data and previews."""
from pathlib import Path
from PIL import Image, ImageDraw
import hashlib, json, math, struct, zipfile

ROOT = Path(__file__).resolve().parent
manifest = []
units = []
for side in ('ally', 'enemy'):
    atlas = Image.open(ROOT / f'{side}-atlas.png').convert('RGBA')
    for uid in range(100):
        row, col = divmod(uid, 10)
        cell = atlas.crop((round(col*atlas.width/10), round(row*atlas.height/10),
                           round((col+1)*atlas.width/10), round((row+1)*atlas.height/10)))
        cell.thumbnail((42, 40), Image.Resampling.NEAREST)
        base = Image.new('RGBA', (48, 48))
        base.alpha_composite(cell, ((48-cell.width)//2, 45-cell.height))
        frames = []
        raw = bytearray()
        for frame in range(8):
            # Whole-sprite movement only; no synthesized joint motion.
            dx = (0,1,2,1,0,-1,-2,-1)[frame]
            dy = (0,-1,-2,-1,0,1,0,-1)[frame]
            im = Image.new('RGBA', (48,48))
            im.alpha_composite(base, (dx if side == 'ally' else -dx, dy))
            frames.append(im)
            for r,g,b,a in im.getdata():
                value = ((r>>3)<<11)|((g>>2)<<5)|(b>>3) if a >= 128 else 0xf81f
                if a >= 128 and value == 0xf81f:
                    value = 0xf81e
                raw.extend(struct.pack('<H', value))
        directory = ROOT / 'sprites' / side
        directory.mkdir(parents=True, exist_ok=True)
        sheet = Image.new('RGBA', (384,48))
        for i, im in enumerate(frames):
            sheet.paste(im, (i*48,0))
        sheet.save(directory / f'{uid:02}.png')
        sd = ROOT / 'sd' / 'ChaosHead' / 'units' / side / f'{uid:02}.rgb'
        sd.parent.mkdir(parents=True, exist_ok=True)
        sd.write_bytes(raw)
        manifest.append(dict(side=side,id=uid,width=48,height=48,frames=8,
                             animation='whole-sprite translation and bob; no articulated walk',
                             rgb=str(sd.relative_to(ROOT)),sha256=hashlib.sha256(raw).hexdigest()))
        units.append((side, uid, frames))

previews=[]
for f in range(8):
    image = Image.new('RGB',(1440,850),(10,17,30))
    d=ImageDraw.Draw(image)
    d.text((20,12),'CHAOS HEAD | ALLY 100 / ENEMY 100 | SIMPLE MOTION PREVIEW',fill='white')
    d.text((20,32),'CYAN: ALLIES >      RED: ENEMIES <      48x48 / 8 frames / 12.5 fps',fill=(150,180,200))
    for side,uid,frames in units:
        row,col=divmod(uid,10)
        x=col*70+(20 if side=='ally' else 730)
        y=row*76+65
        d.line((x,y+58,x+62,y+58),fill=(35,55,70))
        phase=(f+uid)%8
        image.paste(frames[phase],(x+8,y),frames[phase])
        d.text((x+10,y+60),f'{"A" if side=="ally" else "E"}{uid:02}',fill=(90,215,250) if side=='ally' else (255,110,90))
    previews.append(image)
previews[0].save(ROOT/'preview.png')
previews[0].save(ROOT/'motion-200.gif',save_all=True,append_images=previews[1:],duration=80,loop=0,optimize=False)
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
assert len(manifest)==200
assert all((ROOT/x['rgb']).stat().st_size==36864 for x in manifest)
assert len({x['sha256'] for x in manifest})==200, 'duplicate RGB units'
with zipfile.ZipFile(ROOT/'chaoshead-200-sprites.zip','w',zipfile.ZIP_DEFLATED) as z:
    for path in ROOT.rglob('*'):
        if path.is_file() and path.suffix!='.zip':
            z.write(path,path.relative_to(ROOT))
print('Verified: 200 unique units, 1600 frames, 36864 bytes per RGB565 file')
