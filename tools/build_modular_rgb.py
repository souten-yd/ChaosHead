"""Export tight RGB565 parts, avoiding transfers of transparent padding on MCU."""
from pathlib import Path
from PIL import Image
import json,struct
root=Path(__file__).resolve().parents[1]/'assets/modular'
total=0;entries=[]
for family in ('weapons','bases'):
    image=Image.open(root/f'{family}-parts.png').convert('RGBA')
    for part in json.loads((root/f'{family}-parts.json').read_text())['entries']:
        x,y,w,h=(part[k] for k in ('x','y','width','height'))
        crop=image.crop((x,y,x+w,y+h));raw=bytearray()
        for r,g,b,a in crop.getdata():
            v=((r>>3)<<11)|((g>>2)<<5)|(b>>3) if a>=128 else 0xf81f
            if a>=128 and v==0xf81f:v=0xf81e
            raw.extend(struct.pack('<H',v))
        path=root/'rgb'/family/(part['key']+'.rgb');path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        assert len(raw)==w*h*2
        entries.append(dict(family=family,**part,rgb=str(path.relative_to(root)),bytes=len(raw)))
        total+=len(raw)
(root/'rgb-manifest.json').write_text(json.dumps(dict(format='little-endian RGB565',transparentKey='0xf81f',entries=entries,totalBytes=total),indent=2)+'\n')
assert len(entries)==536
print(f'Verified: 536 tightly cropped RGB565 parts, {total:,} bytes total')
