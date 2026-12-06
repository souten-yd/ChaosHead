"""Install actual registered story RGB assets; preserve unrelated SD contents."""
import argparse,hashlib,json,shutil,tempfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def install(output):
 manifest=json.loads((ROOT/'portrait_manifest.json').read_text());records=[]
 for record in manifest['records']:
  if record['format']!='rgb565le':continue
  source=(ROOT/record['path']).resolve()
  if not source.is_relative_to(ROOT) or not source.is_file():raise ValueError('Unsafe or missing path')
  raw=source.read_bytes()
  if len(raw)!=51200 or hashlib.sha256(raw).hexdigest()!=record['sha256'] or zlib.crc32(raw)!=record['crc32']:raise ValueError('Asset integrity failure')
  records.append((record,raw))
 for record,raw in records:
  dest=output/'ChaosHead/story'/record['path'];dest.parent.mkdir(parents=True,exist_ok=True)
  with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as tmp:tmp.write(raw);path=Path(tmp.name)
  path.replace(dest)
 dst=output/'ChaosHead/story';dst.mkdir(parents=True,exist_ok=True)
 for name in ['portrait_manifest.json','scenes.json','characters.json']:shutil.copyfile(ROOT/name,dst/name)
 print(f'{len(records)} actual RGB565 portraits installed; no animation layers claimed')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);install(p.parse_args().output)
