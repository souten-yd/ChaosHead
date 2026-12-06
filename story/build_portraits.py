"""Crop an authored atlas into real front portraits; never invent animation layers."""
import hashlib,json,struct
from pathlib import Path
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parent
records=[]
characters=json.loads((ROOT/'characters.json').read_text())
for i,c in enumerate(characters):
 source='art/source/'+c['factionKey']+'-front-atlas.png'
 if not (ROOT/source).exists():continue
 im=Image.open(ROOT/source).convert('RGBA');rows=2 if c['faction']==0 else 1
 local=int(c['id'].split('_')[1]);x,y=local%5,local//5
 box=(round(x*im.width/5),round(y*im.height/rows),round((x+1)*im.width/5),round((y+1)*im.height/rows))
 cropped=im.crop(box);bounds=cropped.getbbox()
 if bounds:cropped=cropped.crop(bounds)
 fitted=ImageOps.contain(cropped,(160,160),Image.Resampling.LANCZOS)
 tile=Image.new('RGBA',(160,160));tile.alpha_composite(fitted,((160-fitted.width)//2,160-fitted.height))
 path=Path(f'portraits/{c["id"]}/front.png');(ROOT/path).parent.mkdir(parents=True,exist_ok=True);tile.save(ROOT/path)
 rgb=bytearray()
 for r,g,b,a in tile.getdata():
  value=(r>>3)<<11|(g>>2)<<5|b>>3 if a>=128 else 0xf81f
  if a>=128 and value==0xf81f:value=0xf81e
  rgb.extend(struct.pack('<H',value))
 (ROOT/path.with_suffix('.rgb')).write_bytes(rgb)
 for p,fmt in [(path,'rgba-png'),(path.with_suffix('.rgb'),'rgb565le')]:
  raw=(ROOT/p).read_bytes();records.append(dict(id=c['id'],state=dict(direction='front',expression='neutral',pose='normal',mouth='closed',eye='normal'),path=str(p),format=fmt,width=160,height=160,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),crc32=__import__('zlib').crc32(raw),anchor=[0,0],drawOrder=0,source=source,sourceRect=box))
# Five real full-portrait expression differences for Richter (neutral stays original).
source='art/expressions/richter-front.png'
if (ROOT/source).exists():
 im=Image.open(ROOT/source).convert('RGBA')
 for index,expression in enumerate(['neutral','anger','sad','smile','shock','hurt']):
  if not index:continue
  x,y=index%2,index//2;box=(round(x*im.width/2),round(y*im.height/3),round((x+1)*im.width/2),round((y+1)*im.height/3))
  tile=im.crop(box).resize((160,160),Image.Resampling.LANCZOS)
  tile.putalpha(tile.getchannel('A').point(lambda value:0 if value<24 else 255 if value>=250 else value))
  path=Path(f'portraits/f1_3/expression/{expression}.png');(ROOT/path).parent.mkdir(parents=True,exist_ok=True);tile.save(ROOT/path)
  rgb=bytearray()
  for red,green,blue,alpha in tile.getdata():
   value=(red>>3)<<11|(green>>2)<<5|blue>>3 if alpha>=128 else 0xf81f
   if alpha>=128 and value==0xf81f:value=0xf81e
   rgb.extend(struct.pack('<H',value))
  (ROOT/path.with_suffix('.rgb')).write_bytes(rgb)
  for target,fmt in [(path,'rgba-png'),(path.with_suffix('.rgb'),'rgb565le')]:
   raw=(ROOT/target).read_bytes();records.append(dict(id='f1_3',state=dict(direction='front',expression=expression,pose='normal',mouth='closed',eye='normal'),path=str(target),format=fmt,width=160,height=160,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),crc32=__import__('zlib').crc32(raw),anchor=[0,0],drawOrder=0,source=source,sourceRect=box))
manifest=dict(version=1,complete=False,logicalTargetStates=3900,actualBasePortraits=sum(r['format']=='rgba-png' and r['state']['expression']=='neutral' for r in records),actualExpressionVariants=sum(r['format']=='rgba-png' and r['state']['expression']!='neutral' for r in records),missingCharacters=65-sum(r['format']=='rgba-png' and r['state']['expression']=='neutral' for r in records),animationLayersComplete=False,records=records)
(ROOT/'portrait_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
contact=Image.new('RGB',(800,13*184),(23,27,32))
from PIL import ImageDraw
draw=ImageDraw.Draw(contact)
for i,c in enumerate(characters):
 p=ROOT/c['portrait']/'front.png'
 if p.exists():
  pic=Image.open(p);contact.paste(pic,(i%5*160,i//5*184),pic)
 draw.text((i%5*160+4,i//5*184+163),c['id'],fill='white')
contact.save(ROOT/'evidence/characters-65-contact.png')
print(f'65 real base portraits; {len(records)//2-65} actual expression variants; directions and speech layers pending')
