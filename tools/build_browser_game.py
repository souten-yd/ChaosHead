"""Bundle the offline browser game with the same combat kernel as CoreS3."""
from pathlib import Path
import base64,json,sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent))
import renderer_bundle
root=Path(__file__).resolve().parents[1];out=root/'game';data=renderer_bundle.embedded_data(root)
catalog=json.loads((root/'runtime/catalog.json').read_text());data['stages']=catalog['stages'];data['factionKeys']=catalog['factions']
# The cards show the same numbers the kernel uses (runtime/generated/Catalog.h comes from the same function).
import unit_stats
rank=unit_stats.rank_in_role(data['units'])
for u in data['units']:u['stats']=unit_stats.stats(u,rank,catalog['factions'],u['locomotion'])
sys.path.insert(0,str(root/'story'))
import release
# Which chapters the game plays with story (story/release.py derives it from chapterNN.json).
story_release='window.ChaosStoryRelease='+json.dumps(release.compute(root),ensure_ascii=False)+';\n'
sys.path.insert(0,str(Path(__file__).resolve().parent/'audio_v2'))
import catalog as audio_catalog
ap=argparse.ArgumentParser();ap.add_argument('--audio-v2',default=str(root/'assets/audio/v2/manifest.json'),help='v2 audio manifest (absent file = no v2)');ap.add_argument('--out',default=str(out/'index.html'),help='output html (must live in game/)');args=ap.parse_args()
audio=json.loads((root/'assets/audio/manifest.json').read_text());audio_v2=audio_catalog.compose(audio,audio_catalog.load_v2(args.audio_v2));wasm=base64.b64encode((out/'core.wasm').read_bytes()).decode()
script='const DATA='+json.dumps(data,ensure_ascii=False)+';\nconst AUDIO='+json.dumps(audio,ensure_ascii=False)+';\nconst AUDIO_V2='+json.dumps(audio_v2,ensure_ascii=False)+';\nconst CORE_WASM='+json.dumps(wasm)+';\n'
arc_rig=root/'design/redesign/roster/rigs/prism-arcindex'
arc_script='\n'.join((arc_rig/name).read_text() for name in ('parts.js','render.js'))
painted_rigs=arc_rig.parent
painted_script='\n'.join((painted_rigs/rig/name).read_text()
    for rig in ('army-telltale','wildlife-basaltbell','orbit-periapsis','swarm-shearstitch','iron-talusrigger','crystal-veilcathedral','abyss-tidemantle','null-deadletter','verdant-rootlantern','ally-breakwater','swarm-gyromantis','wildlife-ribbonray','iron-anvilwarden','swarm-scarletarbiter','orbit-mantascout','wildlife-stoneshovel','wildlife-reedstrider','hybrid-spinecourier') for name in ('parts.js','render.js'))
annelid_png=(painted_rigs.parent/'sprites/hybrid-bellows-annelid.png').read_bytes()
painted_script+='\nconst annelidEmbedded="data:image/png;base64,'+base64.b64encode(annelid_png).decode()+'";\n'
painted_script+=(painted_rigs/'hybrid-bellows-annelid/render.js').read_text()+'\n'+(out/'illustrated-rigs.js').read_text()
html=(out/'template.html').read_text().replace('/*__GAME_DATA__*/',script).replace('/*__GAME_RENDERER__*/',renderer_bundle.renderer(root)).replace('/*__STORY_DATA__*/',(root/'story/bundle.js').read_text()+story_release).replace('/*__STORY_UI__*/',(root/'story/dialogue_ui.js').read_text()).replace('/*__NAV_UI__*/',(root/'story/navigation/ui.js').read_text()).replace('/*__ARC_RIG__*/',arc_script).replace('/*__ILLUSTRATED_RIGS__*/',painted_script).replace('/*__GAME_APP__*/',(out/'app.js').read_text()).replace('/*__GAME_TITLE__*/',(out/'title.js').read_text())
Path(args.out).write_text(html)
print('Browser game bundled:',len(data['units']),'units, 10 fortresses, same C++ combat kernel; story through stage',release.compute(root)['releasedThrough'])
