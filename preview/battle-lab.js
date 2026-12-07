/* 機体ラボ「戦闘の機体」: 戦闘と同じ順で 1 体を描く（物語の配置 → 勢力の関節つきの機体 → Arc Index → 共通の芯）。
   描く関数は window.LabBattle（tools/lab_bundle.py が game/app.js・game/faction-rigs.js・design/faction-mechanics から
   組み立てる）と、この頁の combat.js（共通の芯）。ここには絵も動きも無く、選ぶ・再生する・一覧にする所だけがある。
   一覧は止め絵で、見えている札だけ描く。動くのは選んだ 1 体だけ。 */
(function(){'use strict';
const B=window.LabBattle,el=(tag,props={},...children)=>{const e=Object.assign(document.createElement(tag),props);e.append(...children.filter(c=>c!=null));return e};
const {GROUND,VIEW_H,ATTACKS,DEFEAT_CLIP}=B,CODEX=B.CODEX;
const HOLD_MS=500,ZOOM_CYCLE=2300;
/* 戦場のどこを切り取るか: ふつうは機体に寄せ、大型機・高く浮く絵は広く */
const CLOSE={base:208,below:22},WIDE={base:304,below:14};   // base: 横に入る戦場の幅、below: 地面の下に見せる高さ
const STATE_LABEL=['待機','移動','攻撃','被弾','撃破','勝利'];
const ORDER=[['codex','物語の配置'],['rig','勢力の機体'],['arc','Arc Index'],['core','共通の芯']];
const KIND_LABEL={all:'すべて',rig:'関節つき（戦闘）',lab:'関節つき（試験場のみ）',codex:'物語の配置',arc:'Arc Index',core:'共通の芯'};
const RIG_FACTION={'オービット':'ally-orbit','アビス':'enemy-abyss','クリスタル':'enemy-crystal','アイアン':'enemy-iron','スウォーム':'enemy-swarm','ヌル':'enemy-null','ヴァーダント':'ally-verdant','プリズム':'ally-prism','ハイブリッド':'hybrid','原生生物':'wildlife','人類連合':'human-ally','敵対人類軍':'human-enemy'};
const SPRITE_FACTION={human:'human-enemy',null:'enemy-null',swarm:'enemy-swarm',abyss:'enemy-abyss',crystal:'enemy-crystal',iron:'enemy-iron',wildlife:'wildlife',hybrid:'hybrid',verdant:'ally-verdant',prism:'ally-prism',orbit:'ally-orbit'};
const ENV=DATA.environments.map(e=>e.key);
const factionNames=new Map(DATA.units.map(u=>[u.faction,u.factionName]));
const indexOfRuntime=new Map(LAB.runtimeKeys.map((k,i)=>[k,i]));
// 勢力の関節つきの機体（Codex の faction rig）は既定で off（game/faction-rigs.js の 1 つの切り替え）。off の間は、戦闘と同じく芯で出し、試験場のみの機体は一覧に出さない
const rigsOn=B.drawFactionRig.enabled;
const rigTable=rigsOn?B.drawFactionRig.rigs:new Map();

/* ---- どの作戦に出るか（runtime/catalog.json の stages）と、物語の配置（story/roster_placement.json） ---- */
const appear=DATA.units.map(()=>[]);
for(const row of LAB.stages){const stage=row[0],seen=new Set();
 for(const key of row[7]){const i=indexOfRuntime.get(key);if(i!=null&&!seen.has(i)){seen.add(i);appear[i].push({stage,boss:false})}}
 const boss=indexOfRuntime.get(row[8]);if(row[6]>0&&boss!=null)appear[boss].push({stage,boss:true})}
const placement=(stage,index,boss)=>{const st=CODEX.stages[stage];if(!st)return null;const id=boss?st.boss:st.skins&&st.skins[index];if(!id)return null;
 return boss?(CODEX.sprites[id+'/boss']||CODEX.sprites[id+'/midboss']):(CODEX.sprites[id+'/unit']||CODEX.sprites[id+'/large'])};
const stageOf=n=>LAB.stages[n-1];

/* ---- 一覧の項目 ---- */
const entries=[],byId=new Map();
function add(e){entries.push(e);byId.set(e.id,e);return e}
DATA.units.forEach((unit,index)=>{const rig=rigTable.get(unit.key),has=rig&&rig.unit,arc=unit.key==='ally-prism-00';
 add({id:'u:'+unit.key,type:'unit',unit,index,faction:unit.faction,kind:has?'rig':arc?'arc':'core',rig:has?rig:null,
  name:has?rig.unit.name:unit.name,sub:unit.key,search:[unit.name,unit.key,has?rig.unit.name+' '+rig.unit.id:''].join(' ').toLowerCase()})});
const used=new Set([...rigTable.values()].filter(r=>r.unit).map(r=>r.unit.id));let rigTotal=0;
if(rigsOn)for(const [label,units] of B.factions)for(const rigUnit of units){rigTotal++;if(used.has(rigUnit.id))continue;
 add({id:'r:'+rigUnit.id,type:'lab',rigUnit,faction:RIG_FACTION[label]||label,kind:'lab',name:rigUnit.name,sub:rigUnit.id,search:(rigUnit.name+' '+rigUnit.id+' '+label).toLowerCase()})}
{const seen=new Map(),use=(sprite,role,stage,index)=>{const id='c:'+sprite+'/'+role;let e=seen.get(id);
  if(!e){const s=role==='base'?CODEX.sprites[sprite+'/base']:placement(stage,index,role==='boss');if(!s)return;
   const unit=index!=null?DATA.units[index]:null;
   e=add({id,type:role==='base'?'base':'roster',sprite:s,spriteId:sprite,role,uses:[],unit,index,kind:'codex',
    faction:unit?unit.faction:SPRITE_FACTION[sprite.split('-')[0]]||'',name:s.label,sub:s.name,search:(s.label+' '+s.name+' '+sprite).toLowerCase()});seen.set(id,e)}
  e.uses.push({stage,index})};
 for(const [stage,st] of Object.entries(CODEX.stages)){const n=+stage,row=stageOf(n);
  if(st.boss)use(st.boss,'boss',n,indexOfRuntime.get(row[8]));
  for(const [index,sprite] of Object.entries(st.skins||{}))use(sprite,'skin',n,+index);
  if(st.base)use(st.base,'base',n,null)}}

/* 一覧の順: 関節つき（戦闘 → 試験場のみ）→ 物語の配置 → Arc Index → 共通の芯。同じ種類の中は元の順 */
{const rank={rig:0,lab:1,codex:2,arc:3,core:4};entries.sort((a,b)=>rank[a.kind]-rank[b.kind])}

/* ---- 1 体を戦闘の順で描く ---- */
const techSelect=document.getElementById('tech');
function drawCore(g,unit,fighter,x,phase,scale,type){
 // 敵・未改造の機体と同じ条件（固有技術・改造 0）。下の「改造と交流技術」の選択には引きずられない
 const keep=techSelect.value;if(keep!=='native')techSelect.value='native';
 jointForcedPhase=phase;worldProjectiles=true;
 try{drawUnit(g,unit,x+(fighter.side?24:-24)*scale,GROUND-44*scale,scale,phase*DATA.attacks[type].duration,B.STATE[fighter.state]||'idle',type,0,Math.abs(fighter.target-x)/scale)}
 finally{jointForcedPhase=null;worldProjectiles=false;if(keep!=='native')techSelect.value=keep}}
function fighterOf(spec,target){return {state:spec.state,attack:spec.attack,side:spec.unit.side==='enemy'?1:0,boss:!!spec.boss,index:spec.index,slot:0,flash:0,target,weaponLevel:0,armor:0,frame:0,hp:1,maxHp:1,animMs:0}}
/* spec: {unit,index,stage,boss,state,attack}. Returns which step of the order drew it. */
function paint(g,spec,x,target,phase,fx){
 const unit=spec.unit,fighter=fighterOf(spec,target),scale=spec.boss?1.25:1,type=ATTACKS[spec.attack]||unit.primary;
 B.setStage(spec.stage||0);
 const codex=B.codexLook(fighter);
 if(codex){B.drawCodexUnit(g,fighter,x,codex,unit,fx,phase,type);return 'codex'}
 if(B.drawFactionRig(g,unit,fighter,x,GROUND,phase,scale,fx,target))return 'rig';
 if(B.drawArcIndex(g,unit,fighter,x,phase,scale,fx))return 'arc';
 drawCore(g,unit,fighter,x,phase,scale,type);return 'core'}
function expectedPath(spec){if(placement(spec.stage,spec.index,spec.boss))return 'codex';if(B.drawFactionRig.has(spec.unit.key))return 'rig';
 if(spec.unit.key==='ally-prism-00'&&spec.attack===0)return 'arc';return 'core'}

/* ---- 選択と動き ---- */
const dom={};for(const id of ['blStage','blPhase','blNote','blMotions','blPause','blBack','blStep','blRestart','blFrame','blSpeed','blSpeedLabel','blSeek','blView','blStageSel','blWeapon','blWeaponWrap','blEnv','blInfo','blSearch','blShown','blFactions','blKinds','blGrid','blCount'])dom[id]=document.getElementById(id);
const sel={entry:null,unit:null,index:null,stage:0,boss:false,view:'battle',motions:[],motion:0,path:''};
let animMs=0,fxMs=0,playing=true,last=0,dirty=true,stageVisible=true,view={z:2,w:WIDE.base,top:0,rows:152};
function clipOf(state){return (sel.unit&&sel.unit.rig.clips[state])||DEFEAT_CLIP}
function zoomed(){return sel.entry&&(sel.entry.type==='lab'||sel.view==='zoom')}
function rigUnitOf(){const e=sel.entry;return e.type==='lab'?e.rigUnit:e.rig?e.rig.unit:null}
function buildMotions(){const e=sel.entry;let list;
 if(e.type==='base')list=[{label:'待機',base:'idle'},{label:'被弾',base:'hit'}];
 else if(zoomed()){const r=rigUnitOf();list=['待機','移動',...r.weapons].map((label,mode)=>({label:mode>1?`攻撃 ${mode-1}: ${label}`:label,mode}))}
 else{const path=expectedPath({...sel,attack:weaponIndex()});
  if(path==='rig'){const w=sel.entry.rig.unit.weapons;list=[{label:'待機',state:0},{label:'移動',state:1},{label:'攻撃 1: '+w[0],state:2,attack:0},{label:'攻撃 2: '+w[1],state:2,attack:4},{label:'攻撃 3: '+w[2],state:2,attack:5},{label:'被弾',state:3},{label:'撃破',state:4}]}
  else{list=[0,1,2,3,4].map(state=>({label:STATE_LABEL[state],state,attack:weaponIndex()}));if(path!=='codex')list.push({label:'勝利',state:5,attack:weaponIndex()})}}
 const keep=sel.motions[sel.motion]?sel.motions[sel.motion].label:null;sel.motions=list;sel.motion=Math.max(0,list.findIndex(m=>m.label===keep));
 dom.blMotions.replaceChildren(...list.map((m,i)=>el('button',{textContent:m.label,onclick:()=>setMotion(i)})));markMotion()}
function markMotion(){[...dom.blMotions.children].forEach((b,i)=>b.setAttribute('aria-pressed',i===sel.motion))}
function weaponIndex(){const v=dom.blWeapon.value;return v==='primary'||!v?Math.max(0,ATTACKS.indexOf(sel.unit?sel.unit.primary:'beam')):ATTACKS.indexOf(v)}
function setMotion(i){sel.motion=i;animMs=0;markMotion();dirty=true}
function motionLength(){const m=sel.motions[sel.motion];if(!m)return 1000;if(m.base||m.mode!=null)return m.base==='hit'?260:ZOOM_CYCLE;const c=clipOf(m.state);return c.count*1000/c.fps}
function phaseNow(){const m=sel.motions[sel.motion],len=motionLength();if(!m)return 0;
 if(m.mode!=null||m.base==='idle')return (animMs%len)/len;
 if(m.base==='hit')return Math.min(.9999,(animMs%(len+HOLD_MS))/len);
 const c=clipOf(m.state);return c.loop?(animMs%len)/len:Math.min(.9999,(animMs%(len+HOLD_MS))/len)}
function frameStep(){const m=sel.motions[sel.motion];return m&&m.state!=null?1000/clipOf(m.state).fps:1000/30}

function select(id,options={}){const e=byId.get(id);if(!e)return false;sel.entry=e;sel.unit=e.unit||null;sel.index=e.index!=null?e.index:null;sel.stage=0;sel.boss=false;sel.motions=[];sel.motion=0;animMs=0;
 if(e.type==='roster'){sel.stage=e.uses[0].stage;sel.boss=e.role==='boss'}
 if(e.type==='base')sel.stage=e.uses[0].stage;
 if(options.stage){sel.stage=options.stage;sel.boss=!!options.boss}
 if(e.type==='lab')sel.view='zoom';else if(!(e.type==='unit'&&e.rig))sel.view='battle';
 dom.blView.value=sel.view;dom.blView.disabled=!(e.type==='unit'&&e.rig);dom.blView.options[0].disabled=e.type==='lab';
 dom.blWeapon.value='primary';syncStage();buildMotions();info();resize();
 for(const b of dom.blGrid.children)b.setAttribute('aria-pressed',b.dataset.id===id);dirty=true;return true}
function syncStage(){const e=sel.entry,list=e.type==='unit'||e.type==='roster'?appear[sel.index]:[];
 const options=[el('option',{value:'',textContent:e.type==='base'?'—':'指定しない（機体そのもの）'})];
 for(const a of list){const s=placement(a.stage,sel.index,a.boss);options.push(el('option',{value:a.stage+(a.boss?':b':''),textContent:`作戦 ${String(a.stage).padStart(2,'0')}${a.boss?'・大型機':''}${s?' ／ 物語の配置 '+s.label:''}`}))}
 if(e.type==='base')for(const u of e.uses)options.push(el('option',{value:String(u.stage),textContent:`作戦 ${String(u.stage).padStart(2,'0')} の敵の拠点`}));
 dom.blStageSel.replaceChildren(...options);dom.blStageSel.value=sel.stage?sel.stage+(sel.boss?':b':''):'';dom.blStageSel.disabled=options.length<2;
 if(sel.stage){const row=stageOf(sel.stage);if(row&&ENV[row[4]])dom.blEnv.value=ENV[row[4]]}
 const core=e.type!=='lab'&&e.type!=='base'&&!zoomed()&&['core','arc'].includes(expectedPath({...sel,attack:0}));dom.blWeaponWrap.hidden=!core}
function setStage(stage,boss){sel.stage=stage||0;sel.boss=!!boss&&!!stage;animMs=0;syncStage();buildMotions();info();resize()}
function setView(v){if(!(sel.entry.type==='unit'&&sel.entry.rig))return;sel.view=v;dom.blView.value=v;animMs=0;syncStage();buildMotions();info();dirty=true}

/* ---- 説明 ---- */
function info(){const e=sel.entry,r=e.type==='base'?null:rigUnitOf(),box=dom.blInfo,kids=[];
 const path=e.type==='base'?'codex':e.type==='lab'?'lab':expectedPath({...sel,attack:weaponIndex()});
 kids.push(el('h3',{textContent:path==='codex'?(e.type==='base'?e.sprite.label:placement(sel.stage,sel.index,sel.boss).label):e.name}));
 kids.push(el('div',{className:'key',textContent:[e.type==='lab'?e.sub:e.type==='base'?e.spriteId:sel.unit.key,factionNames.get(e.faction)||e.faction,sel.unit&&e.type!=='lab'?sel.unit.name:null].filter(Boolean).join(' ・ ')}));
 if(e.type==='lab')kids.push(el('div',{className:'bl-order'},el('span',{className:'tag green',textContent:'試験場のみ'}),'Codex の関節つきの機体。戦闘にはまだ出ていない（game/faction-rigs.js に登録が無い）。'));
 else kids.push(el('div',{className:'bl-order'},el('span',{textContent:'戦闘の描き方'}),...ORDER.filter(([key])=>rigsOn||key!=='rig').flatMap(([key,label],i)=>[i?el('span',{textContent:'→'}):null,el('span',{className:'tag'+(key===path?' onpath':''),textContent:label})])));
 if(path==='codex'){const s=e.type==='base'?e.sprite:placement(sel.stage,sel.index,sel.boss);
  kids.push(el('p',{},el('span',{className:'tag amber',textContent:'Codex の roster の絵'}),` ${s.name}。作戦 ${sel.stage} の${e.type==='base'?'敵の拠点':sel.boss?'大型機':'敵の編成の 1 種類'}として、見た目だけを替える（強さ・当たり・時間は元の機体のまま。CoreS3 は元の絵）。`));
  if(e.type!=='base')kids.push(el('p',{className:'note',textContent:`元の機体: ${sel.unit.name}（${sel.unit.key}）${byId.get('u:'+sel.unit.key).rig?' ・ 配置の無い作戦では関節つきの機体「'+byId.get('u:'+sel.unit.key).rig.unit.name+'」':''}。一枚絵なので、動きは位置・傾き・明滅だけ。`}))}
 if(r&&path!=='codex'){kids.push(el('p',{},el('span',{className:'tag cyan',textContent:r.rank}),' '+r.mobility));kids.push(el('p',{className:'note',textContent:r.origin}));
  kids.push(el('p',{className:'note',textContent:'武装: '+r.weapons.join(' ／ ')+(e.type==='unit'&&!zoomed()?'。戦闘では機体の武装の種類で動きが決まる（特殊兵装 = 攻撃 2、最強・必殺 = 攻撃 3、ほかは攻撃 1）。':'')}))}
 if(path==='core'||path==='arc')kids.push(el('p',{className:'note',textContent:path==='arc'?'Codex の Arc Index の関節つきの絵（ビームのときだけ。ほかの武装は共通の芯）。':'元の 48px の絵を部位に分けて関節で動かす共通の芯。'}));
 if(e.type==='unit'||e.type==='roster'){const list=appear[sel.index];
  if(!list.length)kids.push(el('p',{className:'note',textContent:sel.unit.side==='ally'?'自軍の編成で出す機体（敵の編成には入っていない）。':'どの作戦の敵の編成にも入っていない。'}));
  else{kids.push(el('p',{className:'small',textContent:`出る作戦 ${list.length} か所（押すとその作戦の見た目）`}));
   kids.push(el('div',{className:'bl-stages'},...list.map(a=>{const s=placement(a.stage,sel.index,a.boss),b=el('button',{textContent:String(a.stage).padStart(2,'0')+(a.boss?'B':''),className:(a.boss?'boss ':'')+(s?'swap':''),title:`作戦 ${a.stage}${a.boss?'（大型機として）':''}${s?' ・ 物語の配置: '+s.label:''}`,onclick:()=>setStage(a.stage,a.boss)});
    b.setAttribute('aria-pressed',sel.stage===a.stage&&sel.boss===a.boss);return b})));
   kids.push(el('p',{className:'small',textContent:'B・赤 = 大型機（ボス）として出る ／ 琥珀の枠 = その作戦では物語の配置（Codex の roster の絵）に替わる'}))}}
 if(e.type==='base')kids.push(el('p',{className:'small',textContent:'敵の拠点として出る作戦: '+e.uses.map(u=>u.stage).join('・')}));
 box.replaceChildren(...kids)}

/* ---- 再生 ---- */
function frameOf(){const e=sel.entry;if(!e||e.type==='base'||sel.boss)return WIDE;const s=e.type!=='lab'&&placement(sel.stage,sel.index,false);
 if(s&&s.h+(s.lift||(s.air?10:0))>70)return WIDE;if(e.rig&&e.rig.unit.rank!=='機体')return WIDE;return CLOSE}
function resize(){const c=dom.blStage,dpr=window.devicePixelRatio||1,f=frameOf(),pixels=Math.max(f.base,Math.round((c.parentElement.clientWidth||608)*dpr));
 view.z=Math.max(1,Math.round(pixels/f.base));view.w=Math.ceil(pixels/view.z);
 /* 高さは幅の半分（拡大の表示と同じ比）。地面が下に来るように切り取る */view.rows=Math.round(view.w/2);view.top=GROUND+f.below-view.rows;
 const width=view.w*view.z,height=view.rows*view.z;if(c.width!==width||c.height!==height){c.width=width;c.height=height}dirty=true}
function drawStage(){const c=dom.blStage,g=c.getContext('2d'),e=sel.entry,m=sel.motions[sel.motion];if(!e||!m)return;
 const phase=phaseNow();let path;
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
 if(m.mode!=null){/* Codex の試験場と同じ 640x320 の場面（関節と武装を大きく） */
  const k=c.height/320;g.fillStyle='#0c151d';g.fillRect(0,0,c.width,c.height);g.setTransform(k,0,0,k,(c.width-640*k)/2,0);g.imageSmoothingEnabled=true;
  B.renderMachine(g,rigUnitOf(),m.mode,animMs/1000);path=e.type==='lab'?'lab':'rig'}
 else{const W=view.w,side=e.type==='base'?1:sel.unit.side==='enemy'?1:0,x=Math.round(W*(side?.66:.34)),target=Math.round(W*(side?.26:.74));
  g.setTransform(view.z,0,0,view.z,0,-view.top*view.z);g.imageSmoothingEnabled=false;
  stageEnvironment(g,W,VIEW_H,0,dom.blEnv.value);
  if(e.type==='base'){B.setStage(sel.stage);const s=B.codexBase();g.save();g.translate(W-20,0);g.scale(-1,1);if(s)B.drawCodexBase(g,s,0,fxMs/1000,m.base,phase);g.restore();path='codex'}
  else{/* 標的の位置（攻撃の届く先） */g.globalAlpha=.5;g.fillStyle='#8d959d';g.fillRect(target,GROUND-22,1,22);g.fillRect(target-3,GROUND-22,7,1);g.globalAlpha=1;
   path=paint(g,{unit:sel.unit,index:sel.index,stage:sel.stage,boss:sel.boss,state:m.state,attack:m.attack},x,target,phase,fxMs)}}
 sel.path=path;
 const text=m.label+(m.state===2?(phase<.34?' / 予備動作':phase<.67?' / 攻撃':' / 復帰'):'');if(dom.blPhase.textContent!==text)dom.blPhase.textContent=text;
 const note=path==='codex'?'物語の配置（Codex の roster の絵）':path==='rig'?'勢力の関節つきの機体'+(m.mode!=null?'（拡大）':''):path==='lab'?'関節つきの機体（試験場のみ）':path==='arc'?'Arc Index':'共通の芯';if(dom.blNote.textContent!==note)dom.blNote.textContent=note;
 let frame;if(m.state!=null){const clip=clipOf(m.state);frame=`コマ ${Math.min(clip.count,Math.floor(phase*clip.count)+1)} / ${clip.count} ・ ${clip.fps} fps`}else frame=(phase*motionLength()/1000).toFixed(2)+' 秒';
 if(dom.blFrame.textContent!==frame)dom.blFrame.textContent=frame;
 if(document.activeElement!==dom.blSeek)dom.blSeek.value=Math.round(phase*1000)}
function loop(now){const dt=Math.min(100,now-last);last=now;
 if(playing&&!document.hidden&&stageVisible){const k=+dom.blSpeed.value;animMs+=dt*k;fxMs+=dt*k;dirty=true}
 if(dirty&&sel.entry){dirty=false;drawStage()}
 requestAnimationFrame(loop)}
function pause(on){playing=!on;dom.blPause.textContent=playing?'一時停止':'再生';dom.blPause.setAttribute('aria-pressed',!playing)}
dom.blPause.onclick=()=>pause(playing);
dom.blStep.onclick=()=>{pause(true);const f=frameStep();animMs=(Math.floor(animMs/f+1e-6)+1)*f;fxMs+=f;drawStage()};
dom.blBack.onclick=()=>{pause(true);const f=frameStep();animMs=Math.max(0,(Math.ceil(animMs/f-1e-6)-1)*f);fxMs=Math.max(0,fxMs-f);drawStage()};
dom.blRestart.onclick=()=>{animMs=0;drawStage()};
dom.blSpeed.oninput=()=>{dom.blSpeedLabel.textContent=(+dom.blSpeed.value).toFixed(2)+'×'};
dom.blSeek.oninput=()=>{pause(true);animMs=dom.blSeek.value/1000*motionLength()*.9999;drawStage()};
dom.blView.onchange=()=>setView(dom.blView.value);
dom.blStageSel.onchange=()=>{const [stage,boss]=dom.blStageSel.value.split(':');setStage(+stage||0,boss==='b')};
dom.blWeapon.onchange=()=>{animMs=0;syncStage();buildMotions();info();dirty=true};
dom.blEnv.onchange=()=>{dirty=true};
dom.blWeapon.append(el('option',{value:'primary',textContent:'標準武装（機体ごと）'}),...ATTACKS.map(key=>el('option',{value:key,textContent:DATA.attacks[key].name})));

/* ---- 一覧: 止め絵。見えている札だけ描き、外れたら canvas を手放す ---- */
const THUMB_W=96,THUMB_H=64;
function thumb(canvas,e){const k=Math.min(2,window.devicePixelRatio||1);canvas.width=THUMB_W*k;canvas.height=THUMB_H*k;const g=canvas.getContext('2d');g.setTransform(k,0,0,k,0,0);
 if(e.type==='lab'){g.scale(.3,.3);g.translate(-105,-53);B.renderMachine(g,e.rigUnit,0,.9);return}
 if(e.type==='base'||e.type==='roster'){const s=e.sprite,done=()=>{if(!canvas.width)return;const f=Math.min((THUMB_W-8)/s.w,(THUMB_H-6)/s.h,1.6);g.imageSmoothingQuality='high';g.drawImage(s.image,(THUMB_W-s.w*f)/2,THUMB_H-3-s.h*f,s.w*f,s.h*f)};
  if(!s.image){s.image=new Image();s.image.src=s.src}if(s.image.complete&&s.image.naturalWidth)done();else s.image.addEventListener('load',done,{once:true});return}
 const unit=e.unit,enemy=unit.side==='enemy',spec={unit,index:e.index,stage:0,boss:false,state:0,attack:Math.max(0,ATTACKS.indexOf(unit.primary))};
 g.imageSmoothingEnabled=false;g.translate(0,THUMB_H-7-GROUND);
 if(e.kind==='arc'&&!B.arcIndexRig.ready){B.arcIndexRig.loaded.then(()=>{if(canvas.width)thumb(canvas,e)});return}
 paint(g,spec,enemy?THUMB_W*.56:THUMB_W*.44,enemy?-200:300,.3,900)}
const watcher=new IntersectionObserver(items=>{for(const item of items){const canvas=item.target.firstChild,e=byId.get(item.target.dataset.id);
 if(item.isIntersecting){if(!canvas.width)try{thumb(canvas,e)}catch(error){console.error('thumb',e.id,error)}}else if(canvas.width){canvas.width=0;canvas.height=0}}},{rootMargin:'160px'});
let factionFilter='all',kindFilter='all';
function buildGrid(){const cards=entries.map(e=>{const mark={rig:['p-rig','関節'],lab:['p-lab','試験場'],codex:['p-codex',e.type==='base'?'拠点':e.role==='boss'?'大型機':'配置'],arc:['p-arc','Arc'],core:['','芯']}[e.kind];
  const card=el('button',{className:'bl-card',title:e.name+' / '+e.sub,onclick:()=>{select(e.id);if(matchMedia('(max-width:900px)').matches)dom.blStage.scrollIntoView({block:'nearest'})}},el('canvas',{width:0,height:0}),el('b',{textContent:e.name}),el('small',{},el('i',{className:mark[0],textContent:mark[1]}),' '+e.sub));
  card.dataset.id=e.id;card.setAttribute('aria-pressed','false');watcher.observe(card);return card});
 dom.blGrid.replaceChildren(...cards)}
function applyFilter(){const q=dom.blSearch.value.trim().toLowerCase();let shown=0;
 entries.forEach((e,i)=>{const ok=(factionFilter==='all'||e.faction===factionFilter)&&(kindFilter==='all'||e.kind===kindFilter)&&(!q||e.search.includes(q));dom.blGrid.children[i].hidden=!ok;if(ok)shown++});
 dom.blShown.textContent=`${shown} / ${entries.length}`;
 for(const b of dom.blFactions.children)b.setAttribute('aria-pressed',b.dataset.value===factionFilter);for(const b of dom.blKinds.children)b.setAttribute('aria-pressed',b.dataset.value===kindFilter)}
function chips(box,items,set){box.replaceChildren(...items.map(([value,label])=>{const b=el('button',{textContent:label,onclick:()=>{set(value);applyFilter()}});b.dataset.value=value;return b}))}
dom.blSearch.oninput=applyFilter;

/* ---- 画面の外の canvas は描かない（下の「改造・要塞・一覧」の描画ループが読む） ---- */
window.LabVisible=new Set(['stage','gallery','baseStage','baseCompare','baseGallery']);
{const map=new Map([['stage','stage'],['scroller','gallery'],['baseStage','baseStage'],['baseCompare','baseCompare'],['baseGallery','baseGallery']]);
 const seen=new IntersectionObserver(items=>{for(const item of items){if(item.target===dom.blStage){stageVisible=item.isIntersecting;continue}const key=map.get(item.target.id);if(item.isIntersecting)window.LabVisible.add(key);else window.LabVisible.delete(key)}});
 for(const id of map.keys())seen.observe(document.getElementById(id));seen.observe(dom.blStage)}

function start(){
 const count=kind=>entries.filter(e=>e.kind===kind).length;
 chips(dom.blFactions,[['all','全勢力'],...[...factionNames].map(([key,name])=>[key,name])],v=>{factionFilter=v});
 chips(dom.blKinds,Object.entries(KIND_LABEL).filter(([key])=>rigsOn||(key!=='rig'&&key!=='lab')).map(([key,label])=>[key,key==='all'?label:`${label} ${count(key)}`]),v=>{kindFilter=v});
 dom.blCount.textContent=rigsOn?`機体 ${DATA.units.length} ・ 関節つき ${rigTotal}（戦闘 ${count('rig')} ／ 試験場のみ ${count('lab')}）・ 物語の配置 ${count('codex')}`:`機体 ${DATA.units.length} ・ 物語の配置 ${count('codex')}`;
 const total=document.getElementById('rigCount');if(total)total.textContent=rigsOn?rigTotal:'0（勢力の関節つきの機体は無効）';
 buildGrid();applyFilter();resize();new ResizeObserver(resize).observe(dom.blStage.parentElement);
 select((entries.find(e=>e.kind==='rig')||entries.find(e=>e.kind==='codex')||entries[0]).id);requestAnimationFrame(loop)}
if(window.CombatLabReady)start();else window.addEventListener('combatlab-ready',start,{once:true});

window.BattleLab={entries,appear,select,setMotion,setStage,setView,pause,expectedPath,
 get selection(){return sel},get motions(){return sel.motions},get path(){return sel.path},get rigTotal(){return rigTotal},
 seek(ms){animMs=ms;fxMs=ms;drawStage();dirty=false},length:motionLength,draw(){drawStage()},thumb};
})();
