"""Package offline browser play and the matching indexed CoreS3 SD layout.
No device is flashed. Factory images are excluded to avoid overwriting NVS.
dist/ is not committed: tools/publish_release.py uploads these files to the GitHub Release `dev`.
"""
from pathlib import Path
import hashlib,json,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];dist=ROOT/'dist';dist.mkdir(exist_ok=True)
# GitHub Release の添付は 1 ファイル 2 GiB まで。余裕を見て 1.9 GB で止める
MAX_ASSET=1_900_000_000
web=[ROOT/'game/index.html',ROOT/'game/core.wasm',ROOT/'game/README.md',ROOT/'preview/index.html',ROOT/'preview/audio.html',ROOT/'preview/audio/audio-engine.js',ROOT/'assets/audio/manifest.json',ROOT/'assets/audio/README.md']
# 音: 既定の v2 を全部（効果音は key ごとの選択 sfx_pick.json で sfx/ と sfx_sa/ の両方を使う）と v1 の効果音・cue。v1 の BGM（約 15 MB）は入れない（v2 が既定。ZIP をリポジトリに置いていた頃の 95 MB の上限の名残で、Release では上限は 2 GB）。
# ZIP の中で ?audio=v1 にすると BGM は鳴らない（効果音は鳴る）。旧の BGM はリポジトリと試聴の頁で聞ける。
web+=[p for p in (ROOT/'assets/audio').rglob('*.ogg') if not p.relative_to(ROOT/'assets/audio').parts[0]=='bgm']
web+=[ROOT/'assets/audio/v2/manifest.json',ROOT/'assets/audio/v2/README.md',ROOT/'assets/audio/v2/sfx_pick.json']
web += [ROOT/'story'/name for name in ('index.html','bundle.js','dialogue_ui.js','portrait_runtime.js','README.md','portrait_manifest.json','scenes.json','characters.json','campaign.json','audio_cues.json','emission_anchors.json','PROGRESS.md')]
web += list((ROOT/'story/portraits').rglob('*.png'))
web += list((ROOT/'story/cg').glob('*.png'))
web += [ROOT/'story/boss/charon.png',ROOT/'story/charon_manifest.json']
web += [ROOT/'story/cg_manifest.json',ROOT/'story/cg_refs.json']
# Claude-added event CG (author claude-added) live apart from the authored ones; see story/cg_catalog.py.
web += list((ROOT/'story/cg/added').glob('*.png')) + [p for p in (ROOT/'story/cg_added.json',ROOT/'story/cg_assign.json') if p.exists()]
web += [ROOT/'story/navigation'/name for name in ('index.html','ui.js','galaxy.json','manifest.json','transit.json')]
web += list((ROOT/'story/navigation/sprites').glob('*.png'))
# どの絵の組で作ったか（組の名前と manifest の sha256）。ブラウザ版・SD の両方に art-set.json として入れる。
# rebuild_art.sh が書いた .runtime/art-set.jsonが今の CHAOSHEAD_ART と食い違うなら止める（別の組の SD を包まない）。
sys.path.insert(0,str(ROOT/'tools'));import art_set
art_record=art_set.record();built=ROOT/'.runtime/art-set.json'
if built.exists():assert json.loads(built.read_text())==art_record,f'.runtime/sd was built from another art set ({built.read_text().strip()}); rerun with CHAOSHEAD_ART matching or rebuild'
art_json=json.dumps(art_record,indent=1)+'\n'
with zipfile.ZipFile(dist/'chaoshead-browser-game.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(web):z.write(p,p.relative_to(ROOT))
 z.writestr('art-set.json',art_json)
 z.writestr('PLAY.txt','Extract this archive and open game/index.html. Keep the folders together. The game runs offline. The browser bundle includes the default (v2) OGG audio; the old v1 music is not in this archive; CoreS3 WAV/RGB assets are in the separate SD pack.\n')
# 台詞の声の包み（任意）: tools/audio_v2/voice_web.py の出力（既定 .runtime/voice-web/voice。CHAOS_VOICE_DIR で変える）。
# ブラウザ版の ZIP と同じフォルダへ展開すると game/voice/ に入り、ゲームが鳴らす。声が無ければ作らない（ブラウザ版は声なしで遊べる）。
# opus は圧縮済みなので STORED。MAX_ASSET を超えたら失敗にする（1.9 GB の上限は守る）。
import os
sys.path.insert(0,str(ROOT/'tools/audio_v2'));import voice_pack
voice_dir=Path(os.environ.get('CHAOS_VOICE_DIR',ROOT/'.runtime/voice-web/voice'))
voice_zip=dist/'chaoshead-voice-pack.zip'
voice_zip.unlink(missing_ok=True)
if (voice_dir/'index.json').exists():voice_pack.build_pack(voice_dir,voice_zip,MAX_ASSET)
sd=ROOT/'.runtime/sd'
with zipfile.ZipFile(dist/'chaoshead-cores3-sd.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(sd.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(sd))
 app=ROOT/'.pio/build/cores3/firmware.bin';z.write(app,'firmware/firmware.bin')
 # The launcher build (souten-yd/M5BootLoader) for SD install: copy apps/ to the card root and install ChaosHead from the launcher list.
 launcher=ROOT/'.pio/build/cores3-launcher/firmware.bin';import re
 version=re.search(r'CHAOS_VERSION\s+"([^"]+)"',(ROOT/'ChaosHead/Version.h').read_text()).group(1)
 z.write(launcher,'apps/chaoshead/app.bin');icon=json.loads((ROOT/'assets/app-icon/app-icon.json').read_text())  # ランチャーのホームの絵と色（M5BootLoader docs/app-guide.md 5.1）
 z.writestr('apps/chaoshead/app.json',json.dumps(dict(name='ChaosHead',version=version,sha256=hashlib.sha256(launcher.read_bytes()).hexdigest(),description='移動要塞で星をめぐる攻城の戦略ゲーム',color=icon['color'],icon=icon['icon']),ensure_ascii=False,separators=(',',':')))
 z.writestr('ChaosHead/art-set.json',art_json)
 z.writestr('INSTALL.txt','Copy ChaosHead/ (and apps/ when you use the souten-yd/M5BootLoader launcher: install ChaosHead from its SD list) to the microSD root. Firmware requires a CoreS3 and Arduino-ESP32 3.3.13. The included firmware.bin is an application image, not a combined factory image. No flashing script is provided. Preserve/backup the current NVS and use a matching partition layout when updating an existing device. Do not erase the chip or flash a combined factory image over a save you need to retain. Device upload, real FPS, sustained audio/SD, touch/IMU and power-loss behavior are NOT TESTED.\n')
 (ROOT/'evidence/firmware.json').write_text(json.dumps(dict(arduinoEsp32='3.3.13',platform='55.03.313',m5Unified='0.3.1',m5gfx='0.3.1',appBytes=app.stat().st_size,sha256=hashlib.sha256(app.read_bytes()).hexdigest(),catalogCrc=json.loads((ROOT/'runtime/catalog.json').read_text())['catalogCrc'],hardwareTested=False),indent=2)+'\n')
for name in ('chaoshead-browser-game.zip','chaoshead-cores3-sd.zip')+(('chaoshead-voice-pack.zip',) if voice_zip.exists() else ()):
 p=dist/name
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
 assert p.stat().st_size<MAX_ASSET
 print(name,format(p.stat().st_size,','),'bytes; CRC verified')

# A review/development art pack retains actual source art and only produced states.
# Files git ignores (e.g. the full screenshot set tools/verify_story_campaign.cjs leaves in story/evidence/campaign) stay out of the pack.
import subprocess
def ignored(paths):
 r=subprocess.run(['git','check-ignore','--stdin'],cwd=ROOT,input='\n'.join(str(p.relative_to(ROOT)) for p in paths),capture_output=True,text=True)
 return {ROOT/line for line in r.stdout.splitlines()}
with zipfile.ZipFile(dist/'chaoshead-story-portraits.zip','w',zipfile.ZIP_DEFLATED) as z:
 for folder in ('art','portraits','boss','navigation','docs','evidence'):
  files=sorted((ROOT/'story'/folder).rglob('*'));skip=ignored([p for p in files if p.is_file()])
  for p in files:
   if p in skip:continue
   # story/evidence/motion は動きの検査の記録（GIF・コマ・数値）。配布の包みには入れない
   if p.is_file() and not p.is_relative_to(ROOT/'story/art/cg') and not p.is_relative_to(ROOT/'story/evidence/motion'):z.write(p,p.relative_to(ROOT))
 for name in ('README.md','PROGRESS.md','characters.json','campaign.json','scenes.json','audio_cues.json','emission_anchors.json','portrait_manifest.json','portrait_availability.json','charon_manifest.json','build_charon.py','build_portraits.py','build_story.py','install_sd.py','index.html','bundle.js','dialogue_ui.js','portrait_runtime.js'):
  p=ROOT/'story'/name;z.write(p,p.relative_to(ROOT))
expansion=ROOT/'story/expansion'
expansion_manifest=json.loads((expansion/'manifest.json').read_text())
with zipfile.ZipFile(dist/'chaoshead-story-expansion.zip','w',zipfile.ZIP_DEFLATED) as z:
 files=[expansion/name for name in ('build.py','verify.py','characters.json','manifest.json','contact.png')]
 files.extend(sorted((expansion/'source').glob('*.png')))
 files.extend(expansion/record['path'] for record in expansion_manifest['records'])
 files.extend((ROOT/'story/characters.json',ROOT/'runtime/factions.json'))
 for p in files:z.write(p,p.relative_to(ROOT))
with zipfile.ZipFile(dist/'chaoshead-story-cg.zip','w',zipfile.ZIP_DEFLATED) as z:
 for folder in ('art/cg','cg'):
  for p in sorted((ROOT/'story'/folder).rglob('*')):
   if p.is_file():z.write(p,p.relative_to(ROOT))
 for name in ('cg_manifest.json','cg_refs.json','build_cg.py','attach_cg.py','cg_catalog.py','build_cg_added.py','cg_added.json','cg_assign.json','cg_requests.json','cg_requests.py'):
  p=ROOT/'story'/name
  if p.exists():z.write(p,p.relative_to(ROOT))
checks={}
for name in ('chaoshead-browser-game.zip','chaoshead-cores3-sd.zip','chaoshead-story-portraits.zip','chaoshead-story-expansion.zip','chaoshead-story-cg.zip'):
 p=dist/name
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
 assert p.stat().st_size<MAX_ASSET
 checks[name]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(dist/'story-distribution.json').write_text(json.dumps({'firmwareVersion':version,'storyVersion':'0.1.0-dev.1','productionComplete':False,'hardwareStoryTested':True,'portraitsAnimated':False,'files':checks},indent=2)+'\n')
print('Review distributions packaged with explicit incomplete-production flags')
