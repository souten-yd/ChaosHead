"""Convert the actual CHARON atlas into eight game-ready frames."""
import hashlib,json,struct,zlib
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent
source=Image.open(ROOT/'art/charon/source.png').convert('RGBA');sheet=Image.new('RGBA',(768,96));rgb=bytearray();frames=[]
for i,state in enumerate(['idle','move-left','move-right','charge','fire','hit','damaged','retreat']):
 x,y=i%4,i//4;rect=[round(x*source.width/4),round(y*source.height/2),round((x+1)*source.width/4),round((y+1)*source.height/2)];im=source.crop(rect).resize((96,96),Image.Resampling.LANCZOS);im.putalpha(im.getchannel('A').point(lambda value:0 if value<32 else 255 if value>=250 else value));sheet.alpha_composite(im,(i*96,0));frames.append(dict(index=i,state=state,sourceRect=rect))
 for r,g,b,a in im.getdata():
  value=(r>>3)<<11|(g>>2)<<5|b>>3 if a>=128 else 0xf81f
  if a>=128 and value==0xf81f:value=0xf81e
  rgb.extend(struct.pack('<H',value))
directory=ROOT/'boss';directory.mkdir(exist_ok=True);sheet.save(directory/'charon.png');(directory/'charon.rgb').write_bytes(rgb)
records=[]
for name,fmt in [('charon.png','rgba-png-sheet'),('charon.rgb','rgb565le-frames')]:
 raw=(directory/name).read_bytes();records.append(dict(path='boss/'+name,format=fmt,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),crc32=zlib.crc32(raw)))
manifest=dict(version=1,id='story-boss:charon',runtimeKey=356,catalogIndex=500,width=96,height=96,frames=frames,records=records)
(ROOT/'charon_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(ROOT.parent/'runtime/StoryBossArt.h').write_text('#pragma once\nnamespace chaos { namespace story { constexpr unsigned kCharonCrc='+str(zlib.crc32(rgb))+'u; constexpr unsigned kCharonBytes=147456; }}\n')
print('CHARON: eight distinct real sprite frames, preserved source, PNG and RGB565')
