"""Shared pieces of the standalone pages: embedded data and the DOM-free renderer.

The browser game and the pose viewer use the same joints.js / combat.js / fortress.js
drawing code as the Combat Lab, isolated from the Lab's controls.
"""
from pathlib import Path
import base64,json
ROOT=Path(__file__).resolve().parents[1]

def embedded_data(root=ROOT):
    data=json.loads((root/'preview/combat-profiles.json').read_text());catalog=json.loads((root/'runtime/catalog.json').read_text())
    for i,u in enumerate(data['units']):
        u['sheet']='data:image/png;base64,'+base64.b64encode((root/'preview'/u['sheet']).read_bytes()).decode();u['runtimeKey']=catalog['units'][i]['runtimeKey'];u['locomotion']=catalog['units'][i]['locomotion']
    for f in data['fortresses']:f['sheet']='data:image/png;base64,'+base64.b64encode((root/'preview'/f['sheet']).read_bytes()).decode()
    data['units'] = with_catalog_additions(data['units'], catalog)
    return data

def with_catalog_additions(units, catalog):
    by_key = {unit['key']: unit for unit in units}
    return units + [dict(added, sheet=by_key[added['fallbackKey']]['sheet'])
                    for added in catalog.get('additions', [])]


def renderer(root=ROOT):
    source=(root/'preview/combat.js').read_text();prefix=source[:source.index('\nfunction currentAttack')]
    # The shared rendering core is isolated from the Lab's DOM and controls.
    def swap(text,old,new):
        assert old in text,'renderer source changed: '+old[:60];return text.replace(old,new)
    prefix=swap(prefix,"const $=id=>document.getElementById(id);","const $=id=>document.getElementById(id);let renderTechnology='native',equipment=null;function equipmentCacheTag(){return equipment?equipment.join('.'):'lab'}")
    prefix=swap(prefix,"$('tech').value==='native'?u.technology:$('tech').value","renderTechnology==='native'?u.technology:renderTechnology")
    a=prefix.index('function rig(');b=prefix.index('\nfunction state',a);part=prefix[a:b]
    part=swap(part,"const tech=technology(u),key=u.key+'/'+lv+'/'+tech;","const tech=technology(u),armorLv=equipment?equipment[1]:lv,frameLv=equipment?equipment[2]:lv,key=u.key+'/'+lv+'/'+tech+'/'+equipmentCacheTag();")
    part=part.replace('if(lv>=1)','if(armorLv>=1)').replace('if(lv>=2)','if(frameLv>=1)').replace('if(lv>=3)','if(frameLv>=3)').replace("if(lv>=1&&tech","if((armorLv+frameLv)>0&&tech")
    prefix=prefix[:a]+part+prefix[b:]
    env=source[source.index('function stageEnvironment'):source.index('\nfunction drawStage')]
    fortress=(root/'preview/fortress.js').read_text().split('\nfunction drawBaseStage')[0]
    joints=swap((root/'preview/joints.js').read_text(),"const key=u.key+'/'+lv+'/'+technology(u);","const key=u.key+'/'+lv+'/'+technology(u)+'/'+equipmentCacheTag();")
    return '(function(){\n'+joints+'\n'+prefix+'\n'+env+'\n'+fortress+'''\nwindow.ChaosRenderer={
async init(){const all=await Promise.all([...DATA.units,...DATA.fortresses].map(u=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=()=>reject(new Error(u.key));im.src=u.sheet})));images=all.slice(0,DATA.units.length);fortressImages=all.slice(DATA.units.length)},
setTechnology(value){renderTechnology=value},setEquipment(w,a,f){equipment=w===null?null:[w,a,f]},setSmooth(value){jointSmooth=value},
drawCore(c,u,x,y,scale,t,mode,type,lv,distance,phase){jointForcedPhase=phase;worldProjectiles=true;const r=drawUnit(c,u,x,y,scale,t,mode,type,lv,distance);jointForcedPhase=null;worldProjectiles=false;return r},
drawPose(c,u,act,phase,smooth=false){return drawArticulated(c,u,0,act,phase,smooth)},jointMotion,jointLayers,jointAltitude,
drawUnit,glowLine,ring,disc,star,zigzag,sparks,blast,rect,line,poly,smooth,clamp,pulse,fxNoise,drawFortress,basePart,environment:stageEnvironment,palettes,rig,weapon,surface,
get cached(){return rigs.size+weapons.size+jointCache.size}
};\n})();'''
