"""Install actual registered story RGB assets; preserve unrelated SD contents."""
import os, argparse,hashlib,json,shutil,tempfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
import sys;sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent/'tools/audio_v2'))
import voice_keys
from cg_catalog import records as cg_records,added_enabled

def annotate_voice(scenes_path,dest,voice_dir):
 """SD の scenes.json の各行へ声の番号（vn＝実機の声の番号。場面 id*64+行。voice はブラウザの key なので別の名前）を足す。声がある行だけ（目録 catalog.json に載った行）。
 実機は scenes.json を読まず（StoryData.h が正）、場面 id と行の位置から同じ番号を計算する。これは人・サーバー・点検のための写し。"""
 scenes=json.loads(scenes_path.read_text());have=set()
 cat=voice_dir/'catalog.json'
 if cat.is_file():have={e['vn'] for e in json.loads(cat.read_text())['entries'].values()}
 for scene in scenes:
  for index,line in enumerate(scene['lines']):
   vn=voice_keys.voice_no(scene['id'],index)
   if vn in have:line['vn']=vn
 dest.write_text(json.dumps(scenes,ensure_ascii=False,indent=2)+'\n')
 return len(have)

def install(output,voice_dir=None):
 manifest=json.loads((ROOT/'portrait_manifest.json').read_text());records=[]
 manifest['records']+=cg_records(ROOT)
 for record in manifest['records']:
  if record['format']!='rgb565le':continue
  source=(ROOT/record['path']).resolve()
  if not source.is_relative_to(ROOT) or not source.is_file():raise ValueError('Unsafe or missing path')
  raw=source.read_bytes()
  if len(raw)!=record['width']*record['height']*2 or hashlib.sha256(raw).hexdigest()!=record['sha256'] or zlib.crc32(raw)!=record['crc32']:raise ValueError('Asset integrity failure')
  records.append((record,raw))
 # 増えた人物の立ち絵（台本が配役したとき runtime/StoryPortraits.h が /ChaosHead/story/expansion/portraits/*/front.rgb を指す）
 if (ROOT/'expansion/manifest.json').exists():
  for record in json.loads((ROOT/'expansion/manifest.json').read_text())['records']:
   if record['format']!='rgb565le':continue
   source=(ROOT/'expansion'/record['path']).resolve()
   if not source.is_relative_to(ROOT) or not source.is_file():raise ValueError('Unsafe or missing path')
   raw=source.read_bytes()
   if len(raw)!=record['width']*record['height']*2 or hashlib.sha256(raw).hexdigest()!=record['sha256'] or zlib.crc32(raw)!=record['crc32']:raise ValueError('Expansion portrait integrity failure')
   records.append((dict(record,path='expansion/'+record['path']),raw))
 # 航行の乗り物（runtime/NavArt.h の /ChaosHead/story/navigation/sprites/*.rgb。CoreS3 の航行の画面が読む）
 if (ROOT/'navigation/manifest.json').exists():
  for record in json.loads((ROOT/'navigation/manifest.json').read_text())['records']:
   if record['format']!='rgb565le-frames':continue
   source=(ROOT/record['path']).resolve()
   if not source.is_relative_to(ROOT) or not source.is_file():raise ValueError('Unsafe or missing path')
   raw=source.read_bytes()
   if len(raw)!=record['width']*record['height']*2*record['frames'] or hashlib.sha256(raw).hexdigest()!=record['sha256'] or zlib.crc32(raw)!=record['crc32']:raise ValueError('Navigation art integrity failure')
   records.append((record,raw))
 if (ROOT/'boss/charon.rgb').exists():
  boss=json.loads((ROOT/'charon_manifest.json').read_text());record=next(r for r in boss['records'] if r['format']=='rgb565le-frames');raw=(ROOT/record['path']).read_bytes()
  if len(raw)!=147456 or hashlib.sha256(raw).hexdigest()!=record['sha256']:raise ValueError('CHARON integrity failure')
  records.append((record,raw))
 # Prisma の Arc Index（関節つきの戦闘の姿勢。runtime/ArcIndexArt.h の /ChaosHead/story/variants/arc-index.rgb）
 arc=ROOT.parent/'design/redesign/roster/rigs/prism-arcindex'
 if (arc/'cores3.json').is_file():
  record=json.loads((arc/'cores3.json').read_text())
  raw=(arc/'arc-index.rgb').read_bytes()
  if len(raw)!=record['bytes'] or len(raw)!=record['width']*record['height']*record['frames']*2 or hashlib.sha256(raw).hexdigest()!=record['sha256'] or zlib.crc32(raw)!=record['crc32']:raise ValueError('Arc Index integrity failure')
  records.append((dict(record,path='variants/arc-index.rgb'),raw))
 # 勢力の関節つきの機体（Codex の faction rig）の焼き込みは既定で入れない（2026-12-08・従来の機体の絵で描く）。戻すときは CHAOS_FACTION_RIGS=1 で入れ、ファームも -DCHAOS_FACTION_RIGS=1 で作る
 faction=ROOT.parent/'design/faction-mechanics/cores3'
 for record in (json.loads((faction/'manifest.json').read_text())['records'] if os.environ.get('CHAOS_FACTION_RIGS')=='1' else []):
  source=(faction/record['path']).resolve()
  if source.parent!=faction.resolve() or not source.is_file():raise ValueError('Unsafe or missing faction pose path')
  raw=source.read_bytes()
  if len(raw)!=record['bytes'] or len(raw)!=record['width']*record['height']*record['frames']*2 or hashlib.sha256(raw).hexdigest()!=record['sha256'] or zlib.crc32(raw)!=record['crc32']:raise ValueError('Faction pose integrity failure')
  records.append((dict(record,path='variants/'+source.name),raw))
 for record,raw in records:
  dest=output/'ChaosHead/story'/record['path'];dest.parent.mkdir(parents=True,exist_ok=True)
  with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as tmp:tmp.write(raw);path=Path(tmp.name)
  path.replace(dest)
 dst=output/'ChaosHead/story';dst.mkdir(parents=True,exist_ok=True)
 voices=annotate_voice(ROOT/'scenes.json',dst/'scenes.json',voice_dir or output/'ChaosHead/voice')
 for name in ['portrait_manifest.json','cg_manifest.json','characters.json']+(['cg_added.json'] if added_enabled(ROOT) and (ROOT/'cg_added.json').exists() else []):shutil.copyfile(ROOT/name,dst/name)
 print(f'{len(records)} actual story RGB565 records installed; no animation layers claimed; {voices} story lines carry a voice number')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--voice-dir',type=Path,help='tools/audio_v2/voice_device.py が作った声のフォルダ（既定は output/ChaosHead/voice）');a=p.parse_args();install(a.output,a.voice_dir)
