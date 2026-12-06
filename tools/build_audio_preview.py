from pathlib import Path
import base64,json
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'assets/audio/manifest.json').read_text())
fortresses=json.loads((root/'assets/fortresses/manifest.json').read_text())
for f in fortresses:f['sheet']='data:image/png;base64,'+base64.b64encode((root/'assets/fortresses'/f['sheet']).read_bytes()).decode()
data='const AUDIO='+json.dumps(manifest,ensure_ascii=False)+';\nconst FORTRESSES='+json.dumps(fortresses,ensure_ascii=False)+';'
html=(root/'preview/audio/template.html').read_text().replace('/*__AUDIO_DATA__*/',data).replace('/*__AUDIO_APP__*/',(root/'preview/audio/app.js').read_text())
(root/'preview/audio.html').write_text(html)
print('Built audio preview:',len(manifest['bgm']),'loops,',len(manifest['sfx']),'effects,',len(manifest['cues']),'cinematic cues')
