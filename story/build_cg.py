"""Convert authored event-atlas cells to actual 320x240 game backgrounds."""
import hashlib,json,struct,zlib
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
ROOT=Path(__file__).resolve().parent
sets=['opening','border','verdant','prism','orbit','betrayal','revelation','horizon'];records=[]
for group,key in enumerate(sets):
 path=ROOT/'art/cg'/f'{key}.png'
 if not path.exists():continue
 source=Image.open(path).convert('RGB')
 for local in range(6):
  x,y=local%3,local//3;rect=[round(x*source.width/3),round(y*source.height/2),round((x+1)*source.width/3),round((y+1)*source.height/2)];image=ImageOps.fit(source.crop(rect),(320,240),Image.Resampling.LANCZOS);index=group*6+local;png=ROOT/f'cg/{index:03}.png';png.parent.mkdir(exist_ok=True);image.save(png)
  rgb=bytearray()
  for r,g,b in image.getdata():rgb.extend(struct.pack('<H',(r>>3)<<11|(g>>2)<<5|b>>3))
  png.with_suffix('.rgb').write_bytes(rgb)
  for path,fmt in [(png,'rgb-png'),(png.with_suffix('.rgb'),'rgb565le')]:
   raw=path.read_bytes();records.append(dict(id=index,path=str(path.relative_to(ROOT)),format=fmt,width=320,height=240,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),crc32=zlib.crc32(raw),source=f'art/cg/{key}.png',sourceRect=rect))
(ROOT/'cg_manifest.json').write_text(json.dumps(dict(version=1,complete=len(records)==96,actualScenes=len(records)//2,records=records),ensure_ascii=False,indent=2)+'\n')
contact=Image.new('RGB',(960,8*140),(16,22,29));d=ImageDraw.Draw(contact)
for row in records:
 if row['format']!='rgb-png':continue
 i=row['id'];im=Image.open(ROOT/row['path']);im.thumbnail((160,120));x=i%6*160;y=i//6*140;contact.paste(im,(x,y));d.text((x+4,y+122),str(i),fill='white')
contact=contact.crop((0,0,960,8*140));contact.save(ROOT/'evidence/event-cg-contact.png');print(f'{len(records)//2} real event CG with PNG/RGB565')
