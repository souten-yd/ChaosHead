"""Bundle the offline browser game with the same combat kernel as CoreS3."""
from pathlib import Path
import base64,json
root=Path(__file__).resolve().parents[1];out=root/'game';data=json.loads((root/'preview/combat-profiles.json').read_text());catalog=json.loads((root/'runtime/catalog.json').read_text())
for i,u in enumerate(data['units']):
    u['sheet']='data:image/png;base64,'+base64.b64encode((root/'preview'/u['sheet']).read_bytes()).decode();u['runtimeKey']=catalog['units'][i]['runtimeKey'];u['locomotion']=catalog['units'][i]['locomotion']
for f in data['fortresses']:f['sheet']='data:image/png;base64,'+base64.b64encode((root/'preview'/f['sheet']).read_bytes()).decode()
source=(root/'preview/combat.js').read_text();prefix=source[:source.index('\nfunction currentAttack')]
# The shared rendering core is isolated from the Lab's DOM and controls.
prefix=prefix.replace("const $=id=>document.getElementById(id);","const $=id=>document.getElementById(id);let renderTechnology='native',equipment=null,jointForcedPhase=null;function equipmentCacheTag(){return equipment?equipment.join('.'):'lab'}")
prefix=prefix.replace("$('tech').value==='native'?u.technology:$('tech').value","renderTechnology==='native'?u.technology:renderTechnology")
prefix=prefix.replace("drawArticulated(c,u,lv,act,act==='move'?(t*12%8)/8:act==='idle'?(t*4%4)/4:act==='victory'?(t*8%4)/4:p)", "drawArticulated(c,u,lv,act,jointForcedPhase===null?(act==='move'?(t*12%8)/8:act==='idle'?(t*4%4)/4:act==='victory'?(t*8%4)/4:p):jointForcedPhase)")
a=prefix.index('function rig(');b=prefix.index('\nfunction state',a);part=prefix[a:b]
part=part.replace("const tech=technology(u),key=u.key+'/'+lv+'/'+tech;", "const tech=technology(u),armorLv=equipment?equipment[1]:lv,frameLv=equipment?equipment[2]:lv,key=u.key+'/'+lv+'/'+tech+'/'+equipmentCacheTag();")
part=part.replace('if(lv>=1)','if(armorLv>=1)').replace('if(lv>=2)','if(frameLv>=1)').replace('if(lv>=3)','if(frameLv>=3)').replace("if(lv>=1&&tech", "if((armorLv+frameLv)>0&&tech")
prefix=prefix[:a]+part+prefix[b:]
env=source[source.index('function stageEnvironment'):source.index('\nfunction drawStage')]
fortress=(root/'preview/fortress.js').read_text().split('\nfunction drawBaseStage')[0]
joints=(root/'preview/joints.js').read_text().replace("const key=u.key+'/'+lv+'/'+technology(u);", "const key=u.key+'/'+lv+'/'+technology(u)+'/'+equipmentCacheTag();")
renderer='(function(){\n'+joints+'\n'+prefix+'\n'+env+'\n'+fortress+'''\nwindow.ChaosRenderer={
async init(){const all=await Promise.all([...DATA.units,...DATA.fortresses].map(u=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=()=>reject(new Error(u.key));im.src=u.sheet})));images=all.slice(0,DATA.units.length);fortressImages=all.slice(DATA.units.length)},
setTechnology(value){renderTechnology=value},setEquipment(w,a,f){equipment=[w,a,f]},
drawCore(c,u,x,y,scale,t,mode,type,lv,distance,phase){jointForcedPhase=phase;drawUnit(c,u,x,y,scale,t,mode,type,lv,distance);jointForcedPhase=null},drawUnit,drawFortress,environment:stageEnvironment,palettes,rig,weapon,surface,
get cached(){return rigs.size+weapons.size+jointCache.size}
};\n})();'''
audio=json.loads((root/'assets/audio/manifest.json').read_text());wasm=base64.b64encode((out/'core.wasm').read_bytes()).decode()
script='const DATA='+json.dumps(data,ensure_ascii=False)+';\nconst AUDIO='+json.dumps(audio,ensure_ascii=False)+';\nconst CORE_WASM='+json.dumps(wasm)+';\n'
html=(out/'template.html').read_text().replace('/*__GAME_DATA__*/',script).replace('/*__GAME_RENDERER__*/',renderer).replace('/*__STORY_DATA__*/',(root/'story/bundle.js').read_text()).replace('/*__STORY_UI__*/',(root/'story/dialogue_ui.js').read_text()).replace('/*__GAME_APP__*/',(out/'app.js').read_text())
(out/'index.html').write_text(html)
print('Browser game bundled:',len(data['units']),'units, 10 fortresses, same C++ combat kernel')
