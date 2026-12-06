"""Generate the shared navigation table, keeping all canonical stage IDs."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];data=json.loads((ROOT/'story/navigation/galaxy.json').read_text());assert len(data['chapterPlanets'])==10 and len(data['planets'])==8
lines=['#pragma once','#include <stdint.h>','namespace chaos { namespace nav {','struct Star {const char*name;int16_t x,y;};','struct Planet {const char*name;uint8_t star,base,alternative;};','inline const Star stars[]={']
for star in data['stars']:lines.append('{%s,%d,%d},'%(json.dumps(star['name'],ensure_ascii=False),star['x'],star['y']))
lines+=['};','inline const Planet planets[]={']
for planet in data['planets']:lines.append('{%s,%d,%d,%d},'%(json.dumps(planet['name'],ensure_ascii=False),planet['star'],planet['base'],planet['baseOptions'][-1]))
lines+=['};','constexpr uint8_t chapterPlanets[]={'+','.join(map(str,data['chapterPlanets']))+'};','inline uint8_t planetOf(uint16_t stage){return chapterPlanets[(stage-1)/10];}','inline bool baseAllowed(uint8_t planet,uint8_t base){return planet<8&&(base==planets[planet].base||base==planets[planet].alternative);}','}}']
(ROOT/'runtime/Galaxy.h').write_text('\n'.join(lines)+'\n');print('Navigation: 5 stars, 8 destinations, 100 canonical stage nodes, 10 local fortress types')

from PIL import Image,ImageOps
import hashlib,struct,zlib
records=[]
for key,vehicle in data['vehicles'].items():
 source=ROOT/'story/navigation/source'/f'{key}.png'
 if not source.exists():continue
 image=Image.open(source).convert('RGBA');w,h=vehicle['width'],vehicle['height'];sheet=Image.new('RGBA',(w*8,h));rgb=bytearray()
 for i in range(8):
  x,y=i%4,i//4;box=(round(x*image.width/4),round(y*image.height/2),round((x+1)*image.width/4),round((y+1)*image.height/2));cell=ImageOps.contain(image.crop(box),(w,h),Image.Resampling.LANCZOS);tile=Image.new('RGBA',(w,h));tile.alpha_composite(cell,((w-cell.width)//2,(h-cell.height)//2));tile.putalpha(tile.getchannel('A').point(lambda a:0 if a<32 else 255 if a>=250 else a));sheet.alpha_composite(tile,(w*i,0))
  for r,g,b,a in tile.getdata():
   value=(r>>3)<<11|(g>>2)<<5|b>>3 if a>=128 else 0xf81f
   if a>=128 and value==0xf81f:value=0xf81e
   rgb.extend(struct.pack('<H',value))
 folder=ROOT/'story/navigation/sprites';folder.mkdir(exist_ok=True);sheet.save(folder/f'{key}.png');(folder/f'{key}.rgb').write_bytes(rgb)
 for extension,fmt in [('png','rgba-png-sheet'),('rgb','rgb565le-frames')]:
  path=folder/f'{key}.{extension}';raw=path.read_bytes();records.append(dict(id=key,path=str(path.relative_to(ROOT/'story')),format=fmt,width=w,height=h,frames=8,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),crc32=zlib.crc32(raw)))
(ROOT/'story/navigation/manifest.json').write_text(json.dumps(dict(version=1,actualVehicles=len(records)//2,records=records),indent=2)+'\n')
header=['#pragma once','namespace chaos { namespace nav {','struct Art {const char*path;unsigned width,height,bytes,crc;};','inline const Art art[]={']
for key in ['interstellar','shuttle']:
 r=next((r for r in records if r['id']==key and r['format']=='rgb565le-frames'),None)
 header.append('{%s,%d,%d,%d,%du},'%(json.dumps('/ChaosHead/story/'+r['path']) if r else 'nullptr',r['width'] if r else 0,r['height'] if r else 0,r['bytes'] if r else 0,r['crc32'] if r else 0))
header+=['};','}}'];(ROOT/'runtime/NavArt.h').write_text('\n'.join(header)+'\n')
print('Actual vehicle sprite sets:',len(records)//2)
