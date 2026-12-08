'use strict';
/* Presentation, input and audio of the browser game.  Every rule of the battle lives in the
   shared C++ kernel (core.wasm); this file only reads its state and draws it. */
/* Sound set: v2 (default) or v1. ?audio=v2|v1 chooses and is remembered in localStorage 'chaoshead.audio'; no v2 data = always v1. */
/* The distributed ZIP leaves out the v1 music (size cap). A first-load probe of one v1 track remembers 'chaoshead.noV1' for this tab: then v2 always plays, even with ?audio=v1, and the 旧/新 button is not shown. */
const NO_V1=(()=>{try{return sessionStorage.getItem('chaoshead.noV1')==='1'}catch(e){return false}})();
const AUDIO_ON2=(()=>{if(!AUDIO_V2)return false;if(NO_V1)return true;try{const q=new URLSearchParams(location.search).get('audio');if(q==='v1'||q==='v2')localStorage.setItem('chaoshead.audio',q);return localStorage.getItem('chaoshead.audio')!=='v1'}catch(e){return new URLSearchParams(location.search).get('audio')!=='v1'}})();
const $=id=>document.getElementById(id),R=window.ChaosRenderer,sound=new ChaosAudio(AUDIO_ON2?AUDIO_V2:AUDIO);
 /* Story voice pack: voice/index.js next to game/index.html (chaoshead-voice-pack.zip, extracted beside the browser game). ?voice=<folder> picks another folder.
   No pack = no voice rows in the settings and the story plays as before. */
const VOICE_ROOT=(()=>{try{return new URLSearchParams(location.search).get('voice')||'voice/'}catch(e){return 'voice/'}})().replace(/\/?$/,'/');
(()=>{const s=document.createElement('script');s.src=new URL(VOICE_ROOT+'index.js',location.href).href;s.onload=()=>{if(window.ChaosVoiceIndex?.voices){sound.setVoices(window.ChaosVoiceIndex.voices,VOICE_ROOT);try{ChaosSettings.refresh()}catch(e){}}};s.onerror=()=>s.remove();document.head.append(s)})();
const ATTACKS=['beam','machinegun','sword','ram','special','strongest','finisher'];
const STATE=['idle','move','attack','hit','death','victory','defeat'];          // AnimState 0..6 of the kernel
const DEFEAT_CLIP={first:20,count:3,fps:4,loop:false};
const KEY='chaoshead.browser.save.v2',WORLD=1200,VIEW_H=200,GROUND=VIEW_H-49,TICK=32;
const ENVIRONMENTS=['city','desert','snow','volcano'],ENV_NAMES=['市街','砂漠','雪原','火山'];
const abilityNames=['榴弾砲','防御シールド','全砲門斉射','荷電粒子砲','ブラックホール'],abilityCosts=[80,120,260,260,260],abilityLevels=[0,2,4,4,4],abilityKeys=['Q','W','E','R','T'],abilityCooldowns=[8000,20000,20000,20000,20000];
const DEPLOY_ERRORS=['','作戦は終了しています。','このデッキ枠は使えません。','出撃準備中です。','エネルギーが足りません。','同時出撃の上限です。撃破されるか前進するまで待機。'];
let core,memory,loaded=false,running=false,paused=false,training=false,selectedSlot=0,rosterPage=0,opsPage=0,camera=0,following=true,drag=null,accumulator=0,last=0,wonSaved=false,startCredits=0,noticeUntil=0,fxClock=0,shake=0,flash=0,flashColor='#fff',banner=null,baseFlash=-1e9,ended=-1,lastHp=[0,0],hurtAt=[-1e9,-1e9],uiClock=0;
let storyUI=null,storyImportant=false;const STORY_KEY='chaoshead.story.v1';
function storyStore(){try{const a=new Uint8Array(core.memory.buffer,core.storySaveAddress(),core.storySaveBytes());localStorage.setItem(STORY_KEY,btoa(String.fromCharCode(...a)))}catch(e){say('物語の閲覧履歴を保存できません。')}}
function storyLoad(){try{const raw=localStorage.getItem(STORY_KEY);if(!raw)return;const a=Uint8Array.from(atob(raw),c=>c.charCodeAt(0));if(a.length!==core.storySaveBytes()){if(!localStorage.getItem(STORY_KEY+'.original'))localStorage.setItem(STORY_KEY+'.original',raw);return;}new Uint8Array(core.memory.buffer,core.storySaveAddress(),a.length).set(a);if(!core.storyRestore()&&!localStorage.getItem(STORY_KEY+'.original'))localStorage.setItem(STORY_KEY+'.original',raw)}catch(e){core.storyRestore()}}
/* Story campaign: only released chapters (window.ChaosStoryRelease, built from story/chapterNN.json) play scenes. */
const RELEASE=window.ChaosStoryRelease||{releasedThrough:0,releasedChapters:0,chapters:[]};
const KANJI='〇一二三四五六七八九十';function chapterName(n){return '第'+(n<=10?KANJI[n]:n)+'章'}
function storyChapter(stage){return RELEASE.chapters[Math.ceil(stage/10)-1]}
/* The release decisions live in the shared C++ (runtime/Campaign.h); CoreS3 uses the same code. */
function storyReleased(stage){return !!core?.storyReleased(stage)}
function storyOn(stage){return !!$('storyMode')?.checked&&storyReleased(stage)}
function storyRow(stage){return window.ChaosStoryData?.campaign?.[stage-1]}
function chapterCard(stage,ending,onDone){const chapter=storyChapter(stage);if(!chapter){onDone();return}let card=$('chapterCard');if(!card){card=element('dialog',{id:'chapterCard'});card.setAttribute('aria-label','章の表示');card.addEventListener('cancel',e=>e.preventDefault());document.body.append(card)}
 const next=storyChapter(stage+1),closing=ending?(!storyChapter(chapter.last+1)?'全作戦の物語が完結しました。':next&&storyReleased(chapter.last+1)?`次は${chapterName(next.number)}「${next.name}」`:`${chapterName(chapter.number+1)}は制作中です。作戦 ${String(chapter.last+1).padStart(2,'0')} 以降は戦闘のみで遊べます。`):`${chapter.planet||''}　作戦 ${String(chapter.first).padStart(2,'0')}–${String(chapter.last).padStart(2,'0')}`;
 card.className=ending?'end':'';card.replaceChildren(element('small',{textContent:ending?'CHAPTER COMPLETE':'CHAPTER '+chapter.number}),element('h2',{textContent:chapterName(chapter.number)+(ending?'　完':'')}),element('p',{textContent:ending?'「'+chapter.name+'」':chapter.name}),element('p',{textContent:closing}),element('p',{className:'small',textContent:'クリック／タップで続ける'}));
 let done=false;const finish=()=>{if(done)return;done=true;clearTimeout(timer);card.close();onDone()};const timer=setTimeout(finish,ending?6000:3500);card.onclick=finish;card.onkeydown=e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();finish()}};card.showModal()}
/* Title call before the prologue, only when the story script defines one (story/rewrite/prologue.json). */
function titleCall(onDone){const t=window.ChaosStoryData?.titleCall;if(!t){onDone();return}let card=$('titleCall');if(!card){card=element('dialog',{id:'titleCall'});card.setAttribute('aria-label','タイトル');card.addEventListener('cancel',e=>e.preventDefault());document.body.append(card)}
 card.replaceChildren(element('small',{textContent:t.kicker||''}),element('h2',{textContent:t.title}),element('p',{className:'sub',textContent:t.subtitle||''}),element('p',{className:'ja',textContent:t.japanese||''}),element('p',{textContent:t.tagline||''}),element('p',{className:'small',textContent:'クリック／タップで続ける'}));
 let done=false;const finish=()=>{if(done)return;done=true;clearTimeout(timer);card.close();onDone()};const timer=setTimeout(finish,7000);card.onclick=finish;card.onkeydown=e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();finish()}};card.showModal()}
function storyPlay(trigger,onDone=()=>{}){if(training||!storyOn(Math.round(metrics[13]))){onDone();return;}const t=['before','start','important','boss','victory','defeat','after','retreat'].indexOf(trigger);storyUI.play((Math.round(metrics[13])-1)*8+t,{onDone})}

const view={w:640,z:1},metrics=new Float32Array(27);
const fighters=Array.from({length:64},()=>({used:0,px:0,seen:-1}));
const particles=Array.from({length:160},()=>({life:0,max:1,x:0,y:0,vx:0,vy:0,gravity:0,color:'#fff',size:1}));
const blasts=Array.from({length:20},()=>({until:0,start:0,x:0,y:0,size:6,color:'#ffb35c',seed:0}));
const texts=Array.from({length:20},()=>({until:0,start:0,x:0,y:0,text:'',color:'#fff'}));
const shots=Array.from({length:24},()=>({total:0,x0:0}));
const byKey=new Map(DATA.units.map(u=>[u.runtimeKey,u])),factions=[...new Map(DATA.units.filter(u=>u.side==='ally').map(u=>[u.faction,u.factionName]))],factionNames=new Map(DATA.units.map(u=>[u.faction,u.factionName])),icons=new Map();
const data=()=>new DataView(core.memory.buffer),STAT_MAX={};for(const k of ['cost','hp','damage'])STAT_MAX[k]=Math.max(...DATA.units.filter(u=>u.side==='ally').map(u=>u.stats[k]));

function say(text,ms=3000){$('status').textContent=text;$('hangarStatus').textContent=running?'':text;noticeUntil=performance.now()+ms}
sound.onStatus=s=>{if(/開けません|必要です|効果音:/.test(s)&&!/play\(\)|pause\(\)/.test(s))say(s)};
function saveLocal(){try{const bytes=new Uint8Array(core.memory.buffer,core.saveAddress(),core.saveBytes());let s='';for(const b of bytes)s+=String.fromCharCode(b);localStorage.setItem(KEY,btoa(s));$('saveState').textContent='セーブ済み / このブラウザ';return true}catch(e){$('saveState').textContent='保存できません：この回の進行は一時保存';return false}}
function loadLocal(){try{const s=localStorage.getItem(KEY);if(!s)return;const bytes=Uint8Array.from(atob(s),c=>c.charCodeAt(0));if(bytes.length!==core.saveBytes()){localStorage.setItem(KEY+'.original',s);say('以前のセーブを別名で保持しました。新しい編成で開始します。',7000);return}new Uint8Array(core.memory.buffer,core.saveAddress(),bytes.length).set(bytes);if(!core.restoreSave()){localStorage.setItem(KEY+'.original',s);say('破損したセーブを保管し、初期編成で開始します。',7000)}}catch(e){say('保存データを読み込めませんでした。元データは変更していません。',7000)}}
const setting=(field,index=0)=>core.setting(field,index);
function getMetrics(){for(let i=0;i<metrics.length;i++)metrics[i]=core.metric(i)}
const unitCost=u=>u.stats.cost,unitHp=u=>u.stats.hp,unitDamage=u=>u.stats.damage,unitReach=u=>u.stats.reach,unitCooldown=u=>1100+u.family*90;
const techName=()=>setting(9,setting(10))?['prism','orbit','verdant'][setting(10)]:'native';
/* The HUD is refreshed 15 times a second: text and transforms are written only when they changed, and bars move by transform (no layout). */
const put=(e,text)=>{if(e._t!==text){e._t=text;e.textContent=text}},setScale=(e,axis,v)=>{const k=Math.round(Math.max(0,Math.min(1,v))*1000)/1000;if(e._k!==k){e._k=k;e.style.transform='scale'+axis+'('+k+')'}};
const element=(tag,props={},...children)=>{const e=Object.assign(document.createElement(tag),props);e.append(...children);return e};

/* ------------------------------------------------------------------ portraits */
function icon(u,weapon,armor=0,frame=0,weaponLevel=0){const tag=[u.key,weapon,armor,frame,weaponLevel,setting(10),setting(9,setting(10))].join('/');if(icons.has(tag))return icons.get(tag);const c=document.createElement('canvas');c.width=72;c.height=50;const g=c.getContext('2d');g.imageSmoothingEnabled=false;
 R.setEquipment(weaponLevel,armor,frame);R.setTechnology(u.side==='ally'?techName():'native');R.drawUnit(g,u,u.side==='ally'?8:64,3,1,0,'idle',weapon===255||weapon<0?u.primary:ATTACKS[weapon],weaponLevel,35);icons.set(tag,c);return c}
function portrait(u,weapon,armor=0,frame=0,weaponLevel=0){const source=icon(u,weapon,armor,frame,weaponLevel),c=document.createElement('canvas');c.width=source.width;c.height=source.height;c.getContext('2d').drawImage(source,0,0);return c}
function pips(value,max){const p=element('span',{className:'pips'});for(let i=0;i<max;i++)p.append(element('i',{className:i<value?'on':''}));return p}

/* ------------------------------------------------------------------ hangar */
function stageRow(id){return DATA.stages[id-1]}
function updateStoryBrief(stage){const box=$('storyBrief'),chapter=storyChapter(stage),row=storyRow(stage),unlocked=setting(0),target=core.storyContinueStage(unlocked),cont=$('continueStory');
 box.hidden=!$('storyMode').checked||!chapter;cont.hidden=!$('storyMode').checked||!target||!storyRow(target);
 if(!cont.hidden)cont.textContent=`続きから 作戦${String(target).padStart(2,'0')}`;
 if(box.hidden)return;
 if(storyReleased(stage)&&row)box.replaceChildren(element('div',{className:'chapter',textContent:`${chapterName(chapter.number)}　${chapter.name}　／　${chapter.planet||''}`}),element('h3',{textContent:`作戦 ${String(stage).padStart(2,'0')}「${row.title}」`}),element('p',{textContent:row.objective}));
 else box.replaceChildren(element('div',{className:'chapter',textContent:`${chapterName(chapter.number)}　${chapter.name}`}),element('p',{className:'note',textContent:`${chapterName(chapter.number)}は制作中です。この作戦はストーリーなしの戦闘として出撃します（${chapterName(RELEASE.releasedChapters)}・作戦 ${RELEASE.releasedThrough} までが物語つき）。`}))}
function updateOperations(){const stage=$('stage'),unlocked=setting(0),chosen=+stage.value||1,first=opsPage*20+1;$('opsPage').textContent=`作戦 ${String(first).padStart(2,'0')}–${String(first+19).padStart(2,'0')} / 解放 ${unlocked}`;$('opsPrev').disabled=opsPage<=0;$('opsNext').disabled=opsPage>=4;
 $('ops').replaceChildren(...Array.from({length:20},(_,i)=>{const id=first+i,b=element('button',{textContent:String(id).padStart(2,'0'),title:`作戦 ${id}${id%5===0?' / BOSS':''}`});b.className=(id<=unlocked?'open ':'')+(id%5===0?'boss ':'')+(id<unlocked?'cleared ':'')+(id===chosen?'active ':'')+(id%10===1&&storyReleased(id)?'chapter-start':'');if(storyReleased(id)&&storyRow(id))b.title+=` 「${storyRow(id).title}」`;b.disabled=id>unlocked;b.onclick=()=>{stage.value=id;updateOperations()};return b}));
 updateStoryBrief(chosen);
 const row=stageRow(chosen),faction=DATA.factionKeys[row[5]];$('brief').replaceChildren(...[['作戦',`${String(chosen).padStart(2,'0')}${row[6]?' / 大型機あり':''}`],['戦域',ENV_NAMES[row[4]]],['敵勢力',element('span',{},factionNames.get(faction)||faction,...(core.playFirstAppearance(chosen)?[element('span',{className:'first',textContent:'初登場'})]:[]))],['敵拠点',`${DATA.fortresses[row[2]].name} 改造${row[3]} / HP ${row[11]}`],['報酬',`CR ${row[12]}`]].flatMap(([k,v])=>[element('dt',{textContent:k}),element('dd',typeof v==='string'?{textContent:v}:{},...(typeof v==='string'?[]:[v]))]));
 const enemies=[...new Set(row[7].slice(0,row[1]))].map(k=>byKey.get(k)).filter(Boolean);$('lineup').replaceChildren(...enemies.map(u=>Object.assign(portrait(u,-1),{title:u.name})),...(row[6]&&byKey.get(row[8])?[Object.assign(portrait(byKey.get(row[8]),6),{className:'boss',title:'BOSS '+byKey.get(row[8]).name})]:[]))}
function updateHangar(){$('storyEnding').hidden=!core.storySeen(798);const stage=$('stage'),unlocked=setting(0),previous=+stage.value||unlocked;stage.replaceChildren(...Array.from({length:100},(_,i)=>{const o=element('option',{value:i+1,textContent:`作戦 ${String(i+1).padStart(2,'0')}${(i+1)%5===0?' / BOSS':''}${$('storyMode').checked&&storyReleased(i+1)&&storyRow(i+1)?'　'+storyRow(i+1).title:''}`});o.disabled=i+1>unlocked;return o}));stage.value=Math.min(previous,unlocked);opsPage=Math.floor((+stage.value-1)/20);updateOperations();
 $('fortress').value=setting(2);$('technology').value=setting(10);$('credits').textContent='CR '+setting(1);const lv=setting(3);$('fortressInfo').replaceChildren(DATA.fortresses[setting(2)].name+' / 改造 ',pips(lv,4),` ${lv} / 4 — `+['榴弾砲のみ','装甲増設','防御シールド解放','戦略主砲・格納庫','全砲門斉射・荷電粒子砲・ブラックホール解放'][lv]);$('baseUpgrade').textContent=lv<4?`要塞改造 / CR ${100+lv*100}`:'最終改造済み';$('baseUpgrade').disabled=lv>=4||setting(1)<100+lv*100;
 $('research').replaceChildren(...['光晶','環星','翠脈'].map((name,i)=>{const v=setting(9,i),b=element('button',{},name+' ',pips(v,3),element('small',{textContent:v<3?'CR '+(120+v*100):'MAX'}));b.disabled=v>=3||setting(1)<120+v*100;b.onclick=()=>{if(core.buyUpgrade(4+i,0)){saveLocal();icons.clear();updateHangar();updateDeck();sound.playEffect('exchange')}};return b}));
 $('deckslots').replaceChildren(...Array.from({length:10},(_,i)=>{const u=byKey.get(setting(4,i)),b=element('button',{},element('em',{textContent:i===9?'0':String(i+1)}),portrait(u,setting(5,i),setting(6,i),setting(7,i),setting(8,i)),element('span',{textContent:u.name}));b.classList.toggle('active',i===selectedSlot);b.onclick=()=>{selectedSlot=i;updateHangar();renderRoster()};return b}));
 const u=byKey.get(setting(4,selectedSlot));$('selectedSlot').textContent=`SLOT ${selectedSlot+1} / ${u.name}`;$('weapon').value=setting(5,selectedSlot);
 const bar=(label,value,max,text)=>[element('span',{textContent:label}),element('i',{},element('b',{style:`width:${Math.min(100,100*value/max)}%`})),element('span',{textContent:text})];
 $('unitStats').replaceChildren(...bar('コスト',unitCost(u),STAT_MAX.cost,'E '+unitCost(u)),...bar('耐久',unitHp(u),STAT_MAX.hp,unitHp(u)),...bar('火力',unitDamage(u),STAT_MAX.damage,unitDamage(u)),...bar('射程',unitReach(u),140,unitReach(u)),...bar('速度',u.stats.speed,90,u.stats.speed),...bar('再出撃',unitCooldown(u),2000,(unitCooldown(u)/1000).toFixed(1)+'s'),element('span',{textContent:'移動'}),element('span',{textContent:({biped:'二足',quadruped:'四足',tracks:'履帯',hover:'浮上',fly:'飛行',serpent:'蛇行'})[u.rig.kind]+(u.kind==='organic'?' / 生物':'')}),element('span'));
 $('partUpgrades').replaceChildren(...['武器','装甲','フレーム'].map((name,i)=>{const v=setting([8,6,7][i],selectedSlot),b=element('button',{},name+' ',pips(v,3),element('small',{textContent:v<3?'CR '+(60+v*80):'MAX'}));b.disabled=v>=3||setting(1)<60+v*80;b.onclick=()=>{if(core.buyUpgrade(i+1,selectedSlot)){saveLocal();icons.clear();updateHangar();updateDeck();sound.playEffect('upgrade')}};return b}))}
function rosterList(){return DATA.units.filter(u=>u.side==='ally'&&($('faction').value==='all'||u.faction===$('faction').value))}
function renderRoster(){const list=rosterList(),pages=Math.ceil(list.length/12);rosterPage=Math.max(0,Math.min(rosterPage,pages-1));$('rosterPage').textContent=`${rosterPage+1} / ${pages} · ${list.length}機`;$('roster').replaceChildren(...list.slice(rosterPage*12,rosterPage*12+12).map(u=>{const b=element('button',{},portrait(u,ATTACKS.indexOf(u.primary)),element('span',{textContent:u.name}),element('small',{textContent:'E '+unitCost(u)}));b.classList.toggle('active',setting(4,selectedSlot)===u.runtimeKey);b.onclick=()=>{if(core.chooseUnit(selectedSlot,u.runtimeKey)){saveLocal();updateHangar();updateDeck();renderRoster();sound.playEffect('unit_select')}else say('この機体は別のデッキ枠に編成済みです。')};return b}))}
function updateDeck(){$('deployments').replaceChildren(...Array.from({length:10},(_,i)=>{const u=byKey.get(setting(4,i)),b=element('button',{className:'deploy'},element('span',{className:'art'},element('span',{className:'key',textContent:i===9?'0':String(i+1)}),element('span',{className:'cost',textContent:'E'+unitCost(u)}),portrait(u,setting(5,i),setting(6,i),setting(7,i),setting(8,i)),element('span',{className:'wipe'}),element('span',{className:'why'}),element('span',{className:'flash'})),element('span',{className:'need'},element('i')),element('strong',{textContent:u.name}));b.dataset.slot=i;b._wipe=b.querySelector('.wipe');b._need=b.querySelector('.need i');b._why=b.querySelector('.why');b._flash=b.querySelector('.flash');b.title=`${u.name} / E${unitCost(u)}`;b.onclick=()=>deploy(i);return b}))}
function abilityIcon(i){const c=element('canvas',{width:16,height:16}),g=c.getContext('2d');g.imageSmoothingEnabled=false;const a='#d9ab60',b='#7fd3dc';
 if(i===0){R.rect(g,2,10,7,3,b);R.line(g,6,10,13,4,a,2);R.rect(g,13,2,2,2,'#fff')}
 if(i===1){g.strokeStyle=b;g.lineWidth=2;g.beginPath();g.arc(4,8,8,-1.2,1.2);g.stroke();R.rect(g,2,6,3,4,a)}
 if(i===2){for(let k=0;k<3;k++){R.line(g,2,13-k*4,12,9-k*4,a,1);R.rect(g,12,8-k*4,2,2,'#fff')}}
 if(i===3){R.rect(g,1,7,14,3,b);R.rect(g,1,8,14,1,'#fff');R.rect(g,0,5,3,7,a)}
 if(i===4){R.disc(g,8,8,4,'#000');R.ring(g,8,8,5,'#d4a0f4',1);g.strokeStyle=a;g.beginPath();g.ellipse(8,8,7,2.5,-.4,0,Math.PI*2);g.stroke()}
 return c}
function setupUI(){DATA.fortresses.forEach((f,i)=>$('fortress').append(element('option',{value:i,textContent:f.name})));for(const [key,name]of factions)$('faction').append(element('option',{value:key,textContent:name}));
 $('stage').onchange=()=>{opsPage=Math.floor((+$('stage').value-1)/20);updateOperations()};$('opsPrev').onclick=()=>{opsPage--;updateOperations()};$('opsNext').onclick=()=>{opsPage++;updateOperations()};
 $('fortress').onchange=()=>{core.chooseFortress(+$('fortress').value);saveLocal();icons.clear();updateHangar();updateDeck()};$('technology').onchange=()=>{core.chooseTech(+$('technology').value);saveLocal();icons.clear();updateHangar();updateDeck()};$('weapon').onchange=()=>{core.chooseWeapon(selectedSlot,+$('weapon').value);saveLocal();icons.clear();updateHangar();updateDeck()};$('baseUpgrade').onclick=()=>{if(core.buyUpgrade(0,0)){saveLocal();updateHangar();sound.playEffect('upgrade')}};
 $('faction').onchange=()=>{rosterPage=0;renderRoster()};$('previousRoster').onclick=()=>{rosterPage--;renderRoster()};$('nextRoster').onclick=()=>{rosterPage++;renderRoster()};$('rosterPanel').ontoggle=()=>{if($('rosterPanel').open)renderRoster()};
 $('storyMode').onchange=()=>updateHangar();$('continueStory').onclick=()=>{$('stage').value=core.storyContinueStage(setting(0))||Math.min(setting(0),100);updateOperations();start(false)};$('storyEnding').onclick=()=>{const back=keepMusic();storyUI.play(796,{replay:true,onDone:()=>storyUI.play(798,{replay:true,onDone:back})})};$('storyOpening').onclick=()=>{const back=keepMusic();titleCall(()=>storyUI.play(800,{replay:true,onDone:back}))};$('start').onclick=()=>start(false);$('practice').onclick=()=>start(true);$('pause').onclick=togglePause;$('auto').onclick=()=>{if(running&&!paused){core.toggleAuto();refreshUI()}};$('boost').onclick=()=>{if(running&&!paused&&!core.boost())say('収入強化に必要なエネルギーが足りません。')};$('retreat').onclick=returnHangar;
 const pan=d=>{following=false;camera=Math.max(0,Math.min(WORLD-view.w,camera+d));$('follow').classList.remove('active')};$('panLeft').onclick=()=>pan(-140);$('panRight').onclick=()=>pan(140);$('follow').onclick=()=>{following=!following;$('follow').classList.toggle('active',following)};
 $('sound').onclick=()=>{sound.muted=!sound.muted;$('sound').textContent=sound.muted?'音 OFF':'音 ON'};$('nextStage').onclick=()=>{const id=+metrics[13];$('result').close();$('stage').value=Math.min(setting(0),id+1);start(false)};$('backHangar').onclick=()=>{$('result').close();returnHangar()};
 $('abilities').replaceChildren(...abilityNames.map((name,i)=>{const b=element('button',{},abilityIcon(i),element('b',{textContent:name}),element('small',{textContent:`${abilityKeys[i]} / E${abilityCosts[i]}`}),element('span',{className:'cd'}));b._cd=b.querySelector('.cd');b._note=b.querySelector('small');b.dataset.ability=i;b.onclick=()=>ability(i);return b}));
 window.addEventListener('keydown',e=>{if(storyUI?.busy||travelDialog?.open||$('settings').open)return;if(['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;const key=e.key.toLowerCase();if(key==='p'){togglePause();e.preventDefault()}if(running&&!paused&&/^\d$/.test(key)){deploy(key==='0'?9:+key-1);e.preventDefault()}const i=['q','w','e','r','t'].indexOf(key);if(i>=0&&running){ability(i);e.preventDefault()}if(key==='arrowleft')$('panLeft').click();if(key==='arrowright')$('panRight').click()});
 const canvas=$('arena');canvas.onpointerdown=e=>{drag={x:e.clientX,camera};canvas.setPointerCapture(e.pointerId)};canvas.onpointermove=e=>{if(drag){following=false;$('follow').classList.remove('active');camera=Math.max(0,Math.min(WORLD-view.w,drag.camera-(e.clientX-drag.x)*view.w/canvas.clientWidth))}};canvas.onpointerup=()=>drag=null;canvas.onpointercancel=()=>drag=null;
 window.addEventListener('resize',resize);document.addEventListener('visibilitychange',()=>{if(document.hidden&&running&&!paused)togglePause()});resize();updateHangar();updateDeck();renderRoster();$('start').disabled=$('practice').disabled=false;window.scrollTo(0,0)}
/* Integer zoom: one sprite pixel is always a whole number of device pixels. */
/* Phones (CSS width < 600) use a ~400 world-px base so units are about 1.5x larger; PCs keep 640. */
function resize(){const c=$('arena'),dpr=window.devicePixelRatio||1,pixels=Math.max(320,Math.round((c.parentElement.clientWidth||1000)*dpr)),base=window.innerWidth<600?400:640;view.z=Math.max(1,Math.round(pixels/base));view.w=Math.ceil(pixels/view.z);c.width=view.w*view.z;c.height=VIEW_H*view.z;c.style.height=Math.round(VIEW_H*view.z/dpr)+'px';camera=Math.max(0,Math.min(WORLD-view.w,camera))}

const TRAVEL_KEY='chaoshead.travel.v1';
let travelDialog,travelUI,travelHead;
function loadTravel(){
 core.navInitialize();
 try{
  const raw=localStorage.getItem(TRAVEL_KEY);
  if(!raw)return;
  let valid=false;
  try{
   const bytes=Uint8Array.from(atob(raw),c=>c.charCodeAt(0));
   if(bytes.length===core.navSaveBytes()){
    new Uint8Array(core.memory.buffer,core.navSaveAddress(),bytes.length).set(bytes);
    valid=!!core.navRestore();
   }
  }catch{}
  if(!valid&&!localStorage.getItem(TRAVEL_KEY+'.original'))localStorage.setItem(TRAVEL_KEY+'.original',raw);
 }catch{}
}
function storeTravel(){
 try{
  const bytes=new Uint8Array(core.memory.buffer,core.navSaveAddress(),core.navSaveBytes());
  localStorage.setItem(TRAVEL_KEY,btoa(String.fromCharCode(...bytes)));
 }catch{}
}
function setupTravel(){
 const screen=element('canvas',{width:320,height:240});
 const skip=element('button',{textContent:'到着まで省略',className:'primary'});
 const cancel=element('button',{textContent:'中止'});
 travelHead=element('div',{className:'travel-head'});
 travelDialog=element('dialog',{id:'travelDialog'},travelHead,screen,element('div',{className:'row'},cancel,skip));
 travelDialog.setAttribute('aria-label','作戦地点への航行');
 document.body.append(travelDialog);
 travelUI=new ChaosNavigationUI(core,window.ChaosStoryData,screen);
 travelUI.drawBase=(g,x,t,type)=>R.drawFortress(g,'ally',setting(11,type),x,77,1,t,'move',0,type);
 travelUI.baseName=type=>DATA.fortresses[type]?.name||'現地基地';
 /* story/navigation/ui.js draws in 320x240 units. The canvas itself is sized to the pixels it covers (device pixel
    ratio capped at TRAVEL_DPR) and the context is scaled once, so the labels are drawn sharp instead of magnified.
    Measured only when the dialog opens or the window changes, never per frame. */
 window.addEventListener('resize',()=>{if(travelDialog.open)fitTravel()});
 skip.onclick=()=>core.navSkip();
 cancel.onclick=()=>{core.navCancel();travelDialog.close();};
 travelDialog.addEventListener('cancel',()=>core.navCancel());
}
const TRAVEL_DPR=3;
function fitTravel(){
 const c=travelUI.canvas,k=Math.max(1,(c.clientWidth||320)*Math.min(window.devicePixelRatio||1,TRAVEL_DPR)/320),w=Math.round(320*k),h=Math.round(240*k);
 if(c.width!==w||c.height!==h){c.width=w;c.height=h}
 travelUI.ctx.setTransform(w/320,0,0,h/240,0,0);travelUI.ctx.imageSmoothingEnabled=false;
}
function tickTravel(delta){
 if(!travelDialog?.open||storyUI?.busy)return;
 core.navTick(Math.round(delta));
 travelUI.draw();
 if(core.navMetric(1)===5){
  const stage=core.navMetric(4);
  const scene=window.ChaosStoryData.scenes.find(scene=>scene.stage===stage&&scene.trigger==='transit');
  if(scene&&storyOn(stage)&&!core.storySeen(scene.id)){
   storyUI.play(scene.id,{onDone:keepMusic()});
   return;
  }
 }
 if(core.navMetric(14)){
  const target=core.navMetric(4);
  const base=core.navMetric(10),changed=base!==setting(2);
  core.chooseFortress(base);
  storeTravel();
  if(changed)say(`現地基地《${DATA.fortresses[base].name}》に搭乗しました。`,5000);
  saveLocal();
  travelDialog.close();
  start(false,target);
 }
}

/* ------------------------------------------------------------------ battle flow */
function start(isTraining,arrival=0,skipCard=false){
 const stage=isTraining?5:arrival||+$('stage').value;
 if(!isTraining&&!arrival&&storyOn(stage)){
  if(storyUI.busy||travelDialog.open||$('chapterCard')?.open||$('titleCall')?.open)return;
  if(core.storyOpensChapter(stage)&&!skipCard){const card=()=>chapterCard(stage,false,()=>start(false,0,true));
   /* With a title call the game opens on it and the prologue, then the first chapter card. */
   if(stage===1&&window.ChaosStoryData?.titleCall&&!core.storySeen(800))titleCall(()=>{if(!storyUI.play(800,{onDone:card}))card()});else card();return;}
  const map=window.ChaosStoryData.navigation;
  const origin=map.chapterPlanets[Math.floor((core.navMetric(5)-1)/10)];
  core.navChooseBase(origin,setting(2));
  if(!core.navBegin(stage)){say('未解放の作戦です。');return;}
  const row=storyRow(stage),chapter=storyChapter(stage);
  travelHead.replaceChildren(element('small',{textContent:chapterName(chapter.number)+'　'+chapter.name}),element('strong',{textContent:`作戦 ${String(stage).padStart(2,'0')}「${row?.title||''}」へ　`+(core.navMetric(6)===core.navMetric(7)?`${map.planets[core.navMetric(7)]?.name||''}（地上移動）`:`${map.planets[core.navMetric(6)]?.name||''} → ${map.planets[core.navMetric(7)]?.name||''}`)}));
  travelDialog.showModal();
  fitTravel();
  travelUI.draw();
  return;
 }
 storyUI?.cancel();storyImportant=false;startCredits=setting(1);const newFaction=!isTraining&&core.playFirstAppearance(stage);if(!core.startStage(stage,isTraining)){say('作戦・デッキを確認してください。');return}core.storyBattle(storyOn(stage)&&!isTraining?1:0);training=isTraining;running=true;paused=false;wonSaved=false;camera=0;following=true;accumulator=0;fxClock=0;shake=flash=0;banner=null;baseFlash=-1e9;ended=-1;hurtAt=[-1e9,-1e9];
 for(const p of particles)p.life=0;for(const b of blasts)b.until=0;for(const t of texts)t.until=0;for(const s of shots)s.total=0;for(const f of fighters){f.used=0;f.seen=-1}
 sound.stop();getMetrics();lastHp=[metrics[0],metrics[1]];sound.playBgm(AUDIO.themes[metrics[22]].key,'battle');$('hangar').classList.add('hide');$('battle').classList.remove('hide');document.body.classList.add('in-battle');$('hangarStatus').textContent='';$('alarm').classList.remove('on');$('intro').classList.add('hide');$('follow').classList.add('active');$('pause').textContent='一時停止';resize();$('arena').focus({preventScroll:true});$('battle').scrollIntoView({block:'start'});
 if(newFaction){const fname=factionNames.get(DATA.factionKeys[stageRow(stage)[5]])||'';showBanner('新たな勢力と接触: '+fname,'#d9ab60',2800);sound.playEffect('boss_phase',.5)}else showBanner(isTraining?'演習開始':`作戦 ${String(stage).padStart(2,'0')} 開始`,'#7fd3dc',1600);say(isTraining?'演習開始。要塞の最終兵装を試せます。':'作戦開始。カードで出撃、またはAUTO出撃を使ってください。',5000);refreshUI();if(!isTraining&&storyOn(stage)){const begin=()=>storyPlay('before',()=>storyPlay('start',()=>sound.playBgm(AUDIO.themes[metrics[22]].key,'battle')));if(!core.storySeen(800))storyUI.play(800,{onDone:begin});else begin();}}
function returnHangar(){storyUI?.cancel();if(running&&!training&&!metrics[5])core.playAbandon();running=false;$('battle').classList.add('hide');document.body.classList.remove('in-battle');$('alarm').classList.remove('on');paused=false;sound.stop();if(AUDIO_ON2)sound.playScene('hangar');$('hangar').classList.remove('hide');$('intro').classList.remove('hide');if($('result').open)$('result').close();core.startStage(Math.min(setting(0),+$('stage').value||1),0);getMetrics();updateHangar();updateDeck();refreshUI();saveLocal();window.scrollTo(0,0)}
/* Story scenes may switch the music to their own cue (story/*audio_cues.json, Codex). keepMusic() remembers what
   was playing and returns the onDone that puts it back (v1 or v2 track, by key), or stops if nothing was playing. */
function keepMusic(){const previous=sound.music&&!sound.music.paused?sound.music.dataset.key:null;return ()=>{if(!previous){sound.stop();return}if(sound.music?.dataset.key===previous&&!sound.music.paused)return;const c=sound.catalog,track=[...(c.bgm||[]),...Object.values(c.scenes||{})].find(t=>t.key===previous);if(track)sound.playTrack(track);else sound.stop()}}
function togglePause(){if(!running||metrics[5])return;paused=!paused;$('pause').textContent=paused?'再開':'一時停止';if(paused){sound.stop();say('一時停止中',86400000)}else{sound.playBgm(AUDIO.themes[metrics[22]].key,metrics[13]%5===0?'boss':'battle');say('作戦再開')}}
function deploy(i){if(!running||paused||storyUI?.busy||metrics[5])return;const card=$('deployments').children[i];if(core.deploy(i)){if(!REDUCED)card._flash?.animate?.([{opacity:.55},{opacity:0}],{duration:300,easing:'ease-out'})}else say(DEPLOY_ERRORS[core.deployError?core.deployError():0]||'エネルギー・出撃待ち・同時出撃上限を確認してください。');refreshUI()}
function ability(i){if(!running||paused||storyUI?.busy||metrics[5])return;if(!core.activate(i))say(metrics[12]<abilityLevels[i]?`${abilityNames[i]}は要塞改造 ${abilityLevels[i]} で解放されます。`:'エネルギー、または兵装の再使用待ちを確認してください。');else say(i<2?abilityNames[i]+'を使用':abilityNames[i]+' チャージ開始',4500);refreshUI()}

/* ------------------------------------------------------------------ effect pools (fixed size, never allocate in battle) */
function spark(x,y,vx,vy,life,color,size=1,gravity=90){for(const p of particles)if(p.life<=0){p.life=p.max=life;p.x=x;p.y=y;p.vx=vx;p.vy=vy;p.gravity=gravity;p.color=color;p.size=size;return}}
function burst(x,y,count,color,speed=60,size=1,gravity=90){for(let i=0;i<count;i++){const a=Math.random()*Math.PI*2,v=speed*(.35+Math.random()*.65);spark(x,y,Math.cos(a)*v,Math.sin(a)*v-speed*.3,.25+Math.random()*.35,i%3?color:'#fff',size,gravity)}}
function boom(x,y,size,color='#ffb35c',delay=0){let best=blasts[0];for(const b of blasts){if(b.until<=fxClock){best=b;break}if(b.until<best.until)best=b}best.start=fxClock+delay;best.until=best.start+260+size*22;best.x=x;best.y=y;best.size=size;best.color=color;best.seed=Math.floor(Math.random()*90)}
function floatText(x,y,text,color){let best=texts[0];for(const t of texts){if(t.until<=fxClock){best=t;break}if(t.until<best.until)best=t}best.start=fxClock;best.until=fxClock+650;best.x=x;best.y=y;best.text=text;best.color=color}
function showBanner(text,color,ms){banner={text,color,start:fxClock,until:fxClock+ms}}
const REDUCED=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches,quake=v=>{shake=Math.max(shake,REDUCED?v*.3:v)};
function muzzle(){const b=DATA.fortresses[metrics[14]];return [b.sockets.main[0]+30,GROUND-b.bounds[3]+b.sockets.main[1]-3]}

function events(){const n=core.drainEvents(),base=core.eventAddress(),view8=data();for(let i=0;i<n;i++){const p=base+i*24,type=view8.getUint32(p,true),key=view8.getUint32(p+4,true),attack=view8.getUint32(p+8,true),side=view8.getUint32(p+12,true),x=view8.getFloat32(p+16,true),value=view8.getInt32(p+20,true),u=byKey.get(key),organic=u?.kind==='organic',tint=organic?'#d5df9b':side?'#f79776':'#b5e7ff';
 if(type===0){burst(x,GROUND-3,5,'#9aa7b0',30,1,40)}
 if(type===1){const mech=['beam_fire','machinegun_burst','sword_swing','ram_impact','missile_launch','rail_fire','ultimate_fire'],bio=['organic_beam','organic_spore','organic_claw','organic_ram','organic_acid','organic_roar','organic_ultimate_fire'];sound.playEffect((organic?bio:mech)[attack],.7);if(attack>=5)quake(attack===6?3:2)}
 if(type===2){burst(x,GROUND-18,3,tint,45);if(value>0)floatText(x,GROUND-40,String(value),side?'#ffd9a0':'#ff9d8c');sound.playEffect(organic?'organic_hit':'unit_hit',.55)}
 if(type===3){const big=!!value;boom(x,GROUND-18,big?14:7,organic?'#c8e28b':'#ffb35c');burst(x,GROUND-18,big?18:8,organic?'#b9c77a':'#ffcf8a',big?110:70,2);if(big){boom(x-12,GROUND-30,10,'#ffb35c',140);boom(x+10,GROUND-12,11,'#fff0c0',300);quake(7);flash=REDUCED?.2:.5;flashColor='#fff3d0';sound.playEffect('boss_destroy')}else quake(1.5);sound.playEffect(organic?'organic_destroy':'unit_destroy',.55)}
 if(type===10){sound.playEffect('boss_phase');burst(x,GROUND-22,16,'#e2a6ed',120,2);boom(x,GROUND-22,12,'#e2a6ed');quake(4);showBanner('敵大型機 第二形態','#e2a6ed',1800);say('敵大型機が第二形態へ移行。',4000)}
 if(type===11){storyPlay('retreat');say('カロンが離脱。破損した重力輪の痕跡を記録します。',5000);}
 if(type===4){storyPlay('boss');sound.playBgm(AUDIO.themes[metrics[22]].key,'boss');sound.playEffect('boss_enter');showBanner('WARNING — 大型機接近','#de6a5a',2600);quake(3);say('敵大型機が出現。前線を維持してください。',5000)}
 if(type===5||type===6){sound.cancelSequence();sound.playEffect(type===5?'victory':'defeat');if(type===5)sound.playBgm('human-ally','awakening');else if(AUDIO_ON2)sound.playScene('defeat');ended=fxClock;const bx=type===5?WORLD-70:70;for(let k=0;k<7;k++)boom(bx+(Math.random()-.5)*110,GROUND-12-Math.random()*50,8+Math.random()*8,k%2?'#ffb35c':'#fff0c0',k*170);quake(8);flash=REDUCED?.2:.6;flashColor=type===5?'#fff3d0':'#ff8a7a';showBanner(type===5?'敵拠点 撃破':'自軍要塞 陥落',type===5?'#7fd3dc':'#de6a5a',2400)}
 if(type>=7&&type<=9){const kind=metrics[8]===4?'blackhole':metrics[8]===3?'particle':'ultimate';
  if(type===7){sound.duck(7,.2);sound.playEffect(kind+'_charge');say(abilityNames[metrics[8]]+' チャージ中',3400)}
  else if(type===8){baseFlash=fxClock;sound.playEffect(metrics[8]===0?'base_artillery':metrics[8]===1?'shield_on':kind+'_fire');const [mx,my]=muzzle();
   if(metrics[8]===0){burst(mx,my,6,'#ffe1a2',70);boom(metrics[23],GROUND-16,10,'#ffb35c',200);quake(3)}
   else if(metrics[8]===1)burst(140,GROUND-34,12,'#80e1ee',80,1,0);
   else{say(abilityNames[metrics[8]]+' 発射',1400);quake(metrics[8]===2?4:6);flash=REDUCED?.15:.35;flashColor=metrics[8]===4?'#d4a0f4':'#bff4ff'}}
  else{sound.playEffect(kind+'_impact');const tx=metrics[23];quake(9);flash=REDUCED?.25:.7;flashColor=metrics[8]===4?'#e4c4ff':'#fff';for(let k=0;k<6;k++)boom(tx+(Math.random()-.5)*(metrics[8]===2?100:50),GROUND-10-Math.random()*36,9+Math.random()*9,metrics[8]===4?'#b98cf0':metrics[8]===3?'#9fe9ff':'#ffb35c',k*90);burst(tx,GROUND-20,22,metrics[8]===4?'#e4c4ff':'#ffe1a2',140,2)}}
}}
function readUnits(){const base=core.unitAddress(),v=data();for(let i=0;i<64;i++){const p=base+i*80,u=fighters[i],used=v.getUint32(p,true);if(!used){u.used=0;u.seen=-1;continue}const key=v.getUint32(p+4,true),x=v.getFloat32(p+56,true),fresh=!u.used||u.key!==key||Math.abs(x-u.x)>40;u.px=fresh?x:u.x;u.used=used;u.seen=0;u.key=key;u.index=v.getUint32(p+8,true);u.side=v.getUint32(p+12,true);u.attack=v.getUint32(p+16,true);u.state=v.getUint32(p+20,true);u.pose=v.getUint32(p+24,true);u.frameIndex=v.getUint32(p+28,true);u.animMs=v.getUint32(p+32,true);u.boss=v.getUint32(p+36,true);u.slot=v.getUint32(p+40,true);u.armor=v.getUint32(p+44,true);u.frame=v.getUint32(p+48,true);u.weaponLevel=v.getUint32(p+52,true);u.x=x;u.hp=v.getFloat32(p+60,true);u.maxHp=v.getFloat32(p+64,true);u.target=v.getFloat32(p+68,true);u.cooldown=v.getUint32(p+72,true);u.flash=v.getUint32(p+76,true)}
 /* Drawing-load test only (ChaosGame.stress=n): fills free view slots with copies of living units. The kernel never sees them. */
 if(stress){const real=fighters.filter(u=>u.used&&u.seen!==-2);let k=0,n=real.length;for(const u of fighters){if(n>=stress||!real.length)break;if(u.used)continue;Object.assign(u,real[k%real.length]);u.x=u.px=camera+40+((k*53)%Math.max(60,view.w-80));u.state=[1,2,2,3,0][k%5];u.boss=0;u.seen=-2;k++;n++}}}
function result(){if(wonSaved)return;wonSaved=true;saveLocal();const won=!!metrics[6],stage=Math.round(metrics[13]),done=()=>showResult(won,stage),closing=()=>{if(!training&&won&&core.storyClosesChapter(stage)&&storyOn(stage))chapterCard(stage,true,done);else done()};storyPlay(won?'victory':'defeat',()=>{if(won)storyPlay('after',closing);else done();});}
/* won/stage are taken when the battle ends: the metrics are read again while the victory scenes play. */
function showResult(won,stage){const final=stage===100;resultBadges(won);$('result').className=won?'won':'lost';$('resultTitle').textContent=won?(final?'最終作戦成功':'作戦成功'):'作戦失敗';$('resultText').textContent=training?'演習終了。報酬・改造データへの変更はありません。':`報酬 CR ${setting(1)-startCredits} / 合計 CR ${setting(1)}。${won?(final?'全100作戦を攻略しました。':'次の作戦が解放されました。'):'編成と改造を見直して再出撃できます。'}`;
 const stat=i=>core.battleStat?core.battleStat(i):0,s=Math.floor(metrics[4]/1000);$('resultStats').replaceChildren(...[['出撃',stat(0)],['撃破',stat(2)],['損失',stat(1)],['大型機',stat(3)],['兵装使用',stat(7)],['時間',`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`]].map(([k,v])=>element('div',{},element('b',{textContent:v}),k)));
 $('nextStage').disabled=training||!won||metrics[13]>=100;$('result').showModal();($('backHangar').classList.contains('primary')||$('nextStage').disabled?$('backHangar'):$('nextStage')).focus({preventScroll:true})}
/* First clear, streak, grade and the "you can upgrade" hint come from the shared kernel (runtime/Play.h). */
function resultBadges(won){const box=$('resultBadges'),hint=$('resultHint');box.replaceChildren();let upgrade=false;
  if(!training&&won){const rank=core.playGrade(),streak=core.playStreak();if(core.playFirstClear())box.append(element('span',{className:'first',textContent:'初回突破'}));if(streak>=2)box.append(element('span',{textContent:`連勝 ${streak}`}));if(rank)box.append(element('span',{className:'rank '+String.fromCharCode(rank),textContent:'評価 '+String.fromCharCode(rank)}));upgrade=!!core.playCanUpgrade()}
  hint.classList.toggle('hide',!upgrade);hint.textContent=upgrade?'改造可能 — 格納庫で強化できます':'';
  /* the primary button is the one the player will most likely want: back to the hangar after a defeat, a practice run, the last operation, or when an upgrade is affordable */
  const back=upgrade||!won||training||metrics[13]>=100;$('backHangar').classList.toggle('primary',back);$('nextStage').classList.toggle('primary',!back)}
function refreshUI(){if(!loaded)return;getMetrics();const active=running&&!paused&&!storyUI?.busy&&!metrics[5],energy=metrics[2],own=core.sideUnits?core.sideUnits(0):metrics[18],cap=core.sideUnits?30:64;
 $('pause').disabled=$('retreat').disabled=!running;$('auto').disabled=!active;put($('auto'),'AUTO 出撃 '+(metrics[19]?'ON':'OFF'));$('auto').classList.toggle('on',!!metrics[19]);$('boost').disabled=!active||energy<100+metrics[3]*60||metrics[3]>=8;put($('boost'),metrics[3]>=8?'収入 MAX':`収入強化 Lv${metrics[3]} / E${100+metrics[3]*60}`);
 for(const b of $('deployments').children){const i=+b.dataset.slot,u=byKey.get(setting(4,i)),cost=unitCost(u),cd=core.deckCooldown(i),state=!active?'idle':cd>0?'wait':own>=cap?'full':energy<cost?'poor':'ready';if(b.dataset.state!==state){b.dataset.state=state;b.className='deploy '+state;b.disabled=state!=='ready'}
  setScale(b._wipe,'Y',cd/unitCooldown(u));setScale(b._need,'X',energy/cost);put(b._why,state==='wait'?(cd/1000).toFixed(1)+'s':state==='poor'?'あと E'+Math.ceil(cost-energy):state==='full'?'上限':'')}
 for(const b of $('abilities').children){const i=+b.dataset.ability,locked=metrics[12]<abilityLevels[i],ready=active&&!locked&&energy>=abilityCosts[i]&&metrics[10]<=0&&!metrics[7];const mark=(ready?1:0)+(locked&&running?2:0);if(b._mark!==mark){b._mark=mark;b.disabled=!ready;b.classList.toggle('ready',ready);b.classList.toggle('locked',locked&&running)}setScale(b._cd,'X',running?metrics[10]/abilityCooldowns[i]:0);put(b._note,locked&&running?`改造 ${abilityLevels[i]} で解放`:`${abilityKeys[i]} / E${abilityCosts[i]}`)}
 const ownMax=metrics[26];put($('ownHP'),`${Math.ceil(metrics[0])} / ${ownMax}`);put($('enemyHP'),`${Math.ceil(metrics[1])} / ${metrics[20]}`);{const row=stageRow(Math.round(metrics[13])||1),pct=100*metrics[1]/metrics[20],m=$('bossMark'),show=running&&!training&&row[6]>0&&pct>row[6],left=show?(100-row[6])+'%':'';if(m._left!==left){m._left=left;m.classList.toggle('hide',!show);if(show)m.style.left=left}};setScale($('ownBar'),'X',metrics[0]/ownMax);setScale($('enemyBar'),'X',metrics[1]/metrics[20]);
 put($('resourceValue'),String(Math.floor(energy)));put($('resourceRate'),running?`+${16+metrics[3]*4}/s`:'');const s=Math.floor(metrics[4]/1000);put($('hudStage'),`${training?'演習':'STAGE'} ${String(metrics[13]).padStart(2,'0')} / ${String(Math.floor(s/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`);{const c=$('charge'),v=metrics[7]?Math.round(metrics[9]/50)*50:0;if(c._v!==v){c._v=v;c.value=v}}
 put($('battleInfo'),running?`出撃 ${own} / ${cap} · 敵 ${core.sideUnits?core.sideUnits(1):'—'} · 収入 E${16+metrics[3]*4}/秒 · 兵装待ち ${(metrics[10]/1000).toFixed(1)}秒${paused?' · 一時停止':''}`:'出撃キー：1〜9・0 / 兵装：Q W E R T / 視点：← → / 一時停止：P')}

/* ------------------------------------------------------------------ drawing */
function weather(g,env,t,W){if(env==='snow'){g.fillStyle='#c9dde6';for(let i=0;i<34;i++){const x=(i*53+t*(14+i%5*4)+Math.sin(t+i)*6-camera*.6)%W,y=(i*29+t*(22+i%4*7))%(GROUND+6);g.fillRect((x+W)%W,y,i%3?1:2,i%3?1:2)}}
 if(env==='volcano'){for(let i=0;i<16;i++){const q=(t*.25+i/16)%1;g.globalAlpha=1-q;g.fillStyle=i%2?'#ff9c4a':'#ffd27a';g.fillRect(((i*97-camera*.7)%W+W)%W+Math.sin(t*2+i)*5,GROUND-q*(60+i%5*14),1,1)}g.globalAlpha=1}
 if(env==='desert'){g.fillStyle='#b49a7755';for(let i=0;i<10;i++){const x=((i*131+t*70-camera)%(W+60)+W+60)%(W+60)-30;g.fillRect(x,GROUND-4-i%4*9,14+i%3*8,1)}}
 if(env==='city'){g.fillStyle='#9fd6e033';for(let i=0;i<22;i++){const x=((i*61-t*30-camera*.5)%W+W)%W,y=(i*37+t*150)%GROUND;g.fillRect(x,y,1,5)}}}
function drawBase(g,side,x,type,level,t,mode,p,ruin){const y=GROUND-74;g.save();if(side==='enemy'){g.translate(x,0);g.scale(-1,1);x=0}
 if(ruin>0){const q=Math.min(1,ruin/2200);g.translate(x+70,GROUND);g.rotate(-.06*q);g.translate(-x-70,-GROUND+q*9);g.globalAlpha=1-q*.35}
 const look=side==='enemy'&&running?codexBase():null;if(look)drawCodexBase(g,look,x,t,mode,p);else R.drawFortress(g,side,level,x,y,1,t,mode,p,type);g.restore()}
function drawAbility(g,t){const kind=metrics[8],elapsed=metrics[9],[mx0,my]=muzzle(),mx=mx0-camera,tx=metrics[23]-camera,ty=GROUND-18,black=kind===4,color=black?'#d4a0f4':kind===3?'#8fe9ff':'#ffd27a';
 if(elapsed<3200){const q=elapsed/3200;/* charge: target lock and gathering energy */
  g.globalAlpha=.25+.5*q;R.line(g,mx,my,tx,ty,color,1);g.globalAlpha=1;const r=10-6*q;R.ring(g,tx,ty,r+4,color);R.line(g,tx-r-7,ty,tx-r,ty,color);R.line(g,tx+r,ty,tx+r+7,ty,color);R.line(g,tx,ty-r-7,tx,ty-r,color);R.line(g,tx,ty+r,tx,ty+r+7,color);
  for(let i=0;i<10;i++){const a=i*.628+t*4,d=(1-((q*3+i/10)%1))*26;R.rect(g,mx+Math.cos(a)*d,my+Math.sin(a)*d*.7,1,1,i%2?color:'#fff')}
  if(black){R.disc(g,mx,my,2+q*5,'#05040c');R.ring(g,mx,my,3+q*5,color)}else{R.disc(g,mx,my,1+q*4,color);R.disc(g,mx,my,q*2.5,'#fff')}}
 else if(elapsed<4300){const q=(elapsed-3200)/1100;
  if(black){const bx=mx+(tx-mx)*q,by=my+(ty-my)*q-Math.sin(q*Math.PI)*14;for(let i=1;i<5;i++){g.globalAlpha=.5-i*.1;R.ring(g,bx-(tx-mx)*.05*i,by,6-i,color)}g.globalAlpha=1;R.disc(g,bx,by,6,'#05040c');R.ring(g,bx,by,7,color,2);g.strokeStyle='#fff';g.lineWidth=1;g.beginPath();g.ellipse(bx,by,10,3,t*6,0,Math.PI*2);g.stroke()}
  else if(kind===3){const w=9+Math.sin(t*60)*2;R.glowLine(g,mx,my,tx,ty,color,w);for(let i=0;i<14;i++){const k=(i/14+t*2)%1;R.rect(g,mx+(tx-mx)*k,my+(ty-my)*k+Math.sin(i*2+t*30)*7,2,1,'#fff')}R.star(g,mx,my,8+Math.sin(t*50)*2,'#fff');R.blast(g,tx,ty,(q*3)%1,9,color,3)}
  else{for(let i=0;i<8;i++){const k=Math.min(1,Math.max(0,q*1.6-i*.08));if(k<=0||k>=1)continue;const bx=mx+(tx+(i-4)*11-mx)*k,by=my+(ty-my)*k-Math.sin(k*Math.PI)*(26+i%3*10);R.rect(g,bx-3,by,5,2,'#e8eef2');R.rect(g,bx-6,by,3,1,'#ffb35c');g.globalAlpha=.4;R.disc(g,bx-9,by+1,2,'#9aa0a6');g.globalAlpha=1}if(q<.5)R.star(g,mx,my,5+(t*40%3),'#ffe1a2')}}
 else if(elapsed<6500){const q=(elapsed-4300)/2200;
  if(black){const r=22*Math.sin(Math.min(1,q*1.4)*Math.PI*.5)*(q>.8?(1-q)*5:1);for(let i=0;i<18;i++){const a=i*.7+t*5,d=(1-((q*2+i/18)%1))*52;R.rect(g,tx+Math.cos(a)*d,ty+Math.sin(a)*d*.45,1,1,i%3?color:'#fff')}
   g.strokeStyle=color;g.lineWidth=2;g.beginPath();g.ellipse(tx,ty,r*1.8,r*.5,-.2+t,0,Math.PI*2);g.stroke();R.disc(g,tx,ty,r,'#03020a');R.ring(g,tx,ty,r+1,'#fff');R.ring(g,tx,ty,r+4+Math.sin(t*20)*2,color)}
  else{g.globalAlpha=1-q;R.rect(g,tx-2-(kind===3?4:0),ty-70,4+(kind===3?8:0),86,color);R.rect(g,tx-1,ty-70,2,86,'#fff');g.globalAlpha=1;R.ring(g,tx,ty+10,10+q*46,color,2);g.globalAlpha=(1-q)*.6;g.fillStyle='#1a1410';g.beginPath();g.ellipse(tx,GROUND+2,34,3,0,0,Math.PI*2);g.fill();g.globalAlpha=1}}}
function draw(time,blend){const c=$('arena'),g=c.getContext('2d'),W=view.w,live=running&&!paused,simMs=metrics[4]+(live&&!metrics[5]?blend*TICK:0),fx=fxClock+(live?blend*TICK:0),t=running?simMs/1000:time/1000,env=running?ENVIRONMENTS[metrics[21]]:ENVIRONMENTS[stageRow(+$('stage').value||1)[4]];
 g.setTransform(view.z,0,0,view.z,0,0);g.imageSmoothingEnabled=false;
 if(!running){R.environment(g,W,VIEW_H,time/1000,env);weather(g,env,time/1000,W);return}
 readUnits();if(following){let front=145;for(const u of fighters)if(u.used&&!u.side&&u.state!==4)front=Math.max(front,u.x);/* strategic weapons: the camera leaves the front to show the shot arriving */const focus=metrics[7]&&metrics[8]>=2&&metrics[9]>2700?metrics[23]-W*.62:front-W*.42,target=Math.max(0,Math.min(WORLD-W,focus));camera+=(target-camera)*.08}
 const sx=shake>0?Math.round((Math.random()-.5)*shake):0,sy=shake>0?Math.round((Math.random()-.5)*shake*.6):0;
 R.environment(g,W,VIEW_H,camera/26,env);g.save();g.translate(sx,sy);weather(g,env,fx/1000,W);
 const over=metrics[5],ruin=ended>=0?fx-ended:0,mode=metrics[7]?['artillery','shield','strongest','charged','blackhole'][metrics[8]]:fx-hurtAt[0]<260?'hit':metrics[11]?'shield':fx-baseFlash<900?'artillery':'move',p=metrics[7]?metrics[9]/7500:fx-hurtAt[0]<260?(fx-hurtAt[0])/260:fx-baseFlash<900?.3+(fx-baseFlash)/2400:0;
 drawBase(g,'ally',-camera,metrics[14],metrics[12],t,mode==='move'?'idle':mode,p,over&&!metrics[6]?ruin:0);
 drawBase(g,'enemy',WORLD-camera,metrics[15],metrics[16],t,fx-hurtAt[1]<260?'hit':'idle',fx-hurtAt[1]<260?(fx-hurtAt[1])/260:0,over&&metrics[6]?ruin:0);
 if(metrics[11]){const q=(fx/900)%1,cx=118-camera,cy=GROUND-34;g.strokeStyle='#80e1ee';g.lineWidth=2;g.globalAlpha=.85;g.beginPath();g.ellipse(cx,cy,34,52,0,-Math.PI/2,Math.PI/2);g.stroke();g.lineWidth=1;g.globalAlpha=.35;for(let i=1;i<4;i++){g.beginPath();g.ellipse(cx,cy,34-i*8,52,0,-Math.PI/2,Math.PI/2);g.stroke()}g.globalAlpha=1-q;g.beginPath();g.ellipse(cx,cy,34+q*8,52+q*8,0,-Math.PI/2,Math.PI/2);g.stroke();g.globalAlpha=1}
 const tech=metrics[25]?['prism','orbit','verdant'][metrics[24]]:'native';
  // 物語の配置（Codex の roster・作戦ごとの人物と大ボス）を先に、無ければ勢力の関節つきの機体（faction-rigs）、Arc Index、共通の芯の順
 for(let pass=0;pass<2;pass++)for(const u of fighters){if(!u.used||(u.state===4)!==(pass===0))continue;const x=u.px+(u.x-u.px)*(live?blend:1)-camera;if(x<-90||x>W+90)continue;if(u.index===500){drawCharon(g,u,x);continue;}const unit=DATA.units[u.index],clip=unit.rig.clips[u.state]||DEFEAT_CLIP,ms=u.animMs+(live?blend*TICK:0),phase=Math.min(.9999,(clip.loop?(ms*clip.fps/1000)%clip.count:Math.min(clip.count-.001,ms*clip.fps/1000))/clip.count),type=ATTACKS[u.attack]||unit.primary,scale=u.boss?1.25:1,codex=codexLook(u);
  if(codex)drawCodexUnit(g,u,x,codex,unit,fx,phase,type);else{R.setTechnology(u.side?'native':tech);R.setEquipment(u.weaponLevel,Math.max(u.armor,!u.side&&metrics[25]?1:0),u.frame);if(!drawFactionRig(g,unit,u,x,GROUND,phase,scale,fx,u.target-camera)&&!drawArcIndex(g,unit,u,x,phase,scale,fx))R.drawCore(g,unit,x+(u.side?24:-24)*scale,GROUND-44*scale,scale,phase*DATA.attacks[type].duration,STATE[u.state]||'idle',type,u.weaponLevel,Math.abs(u.target-(x+camera))/scale,phase);}
  if(u.state!==4){const top=codex?codexTop(u,codex,unit):GROUND-50*scale-R.jointAltitude(unit);if(u.boss){R.rect(g,x-24,top-8,48,4,'#1a0f12');R.rect(g,x-23,top-7,46*u.hp/u.maxHp,2,'#ffe3a0');g.fillStyle='#de6a5a';g.font='7px monospace';const label=codex?codex.label:'BOSS';g.fillText(label,x-g.measureText(label).width/2,top-10)}else if(u.hp<u.maxHp){R.rect(g,x-8,top,16,2,'#10161c');R.rect(g,x-8,top,16*u.hp/u.maxHp,2,u.side?'#de6a5a':'#7fd3dc')}
   if(u.flash>40){g.globalAlpha=.8;R.star(g,x+(u.side?4:-4),GROUND-20,4,'#fff');g.globalAlpha=1}}}
 const v=data(),address=core.projectileAddress();for(let i=0;i<24;i++){const q=address+i*24,s=shots[i];if(!v.getUint32(q,true)){s.total=0;continue}const remaining=v.getUint32(q+12,true),targetX=v.getFloat32(q+8,true);if(!s.total||remaining>s.total){s.total=remaining;s.x0=v.getFloat32(q+4,true)}
  const k=Math.min(1,1-(remaining-(live?blend*TICK:0))/s.total),x=s.x0+(targetX-s.x0)*k-camera,y=GROUND-26-Math.sin(k*Math.PI)*24,dir=targetX>s.x0?1:-1,slope=-Math.cos(k*Math.PI)*24*Math.PI/Math.max(40,Math.abs(targetX-s.x0));g.save();g.translate(x,y);g.rotate(Math.atan2(slope,1)*dir);g.scale(dir,1);R.rect(g,-4,-1,7,2,'#e8eef2');R.rect(g,3,-1,1,2,'#de6a5a');R.rect(g,-7,-1,3,2,(fx/40|0)%2?'#ffb35c':'#fff');g.restore();if(live&&Math.random()<.5)spark(x+camera-dir*6,y+1,-dir*8,-6,.4,'#9aa0a6',2,-10)}
 if(metrics[7])drawAbility(g,fx/1000);
 for(const b of blasts)if(b.until>fx&&b.start<=fx)R.blast(g,b.x-camera,b.y,(fx-b.start)/(b.until-b.start),b.size,b.color,b.seed);
 for(const q of particles)if(q.life>0){g.globalAlpha=Math.min(1,q.life/q.max*1.6);g.fillStyle=q.color;g.fillRect(Math.round(q.x-camera),Math.round(q.y),q.size,q.size)}g.globalAlpha=1;
 g.font='bold 8px monospace';g.textAlign='center';for(const q of texts)if(q.until>fx){const k=(fx-q.start)/(q.until-q.start);g.globalAlpha=1-k*k;g.fillStyle='#05080c';g.fillText(q.text,q.x-camera+1,q.y-k*14+1);g.fillStyle=q.color;g.fillText(q.text,q.x-camera,q.y-k*14)}g.globalAlpha=1;g.textAlign='start';g.restore();
 /* tactical strip: whole battlefield, camera window and both fronts */
 const mw=Math.min(W-16,300),mx=(W-mw)/2,my=5,scale=mw/WORLD;R.rect(g,mx-1,my-1,mw+2,7,'#05090dcc');R.rect(g,mx,my+5,mw,1,'#222b34');R.rect(g,mx,my,5,5,'#7fd3dc');R.rect(g,mx+mw-5,my,5,5,'#de6a5a');for(const u of fighters)if(u.used&&u.state!==4)R.rect(g,mx+u.x*scale-(u.boss?1:0),my+(u.side?3:1)-(u.boss?1:0),u.boss?3:1,u.boss?4:2,u.side?'#ff9d8c':'#b5f3fa');g.strokeStyle='#d9ab60';g.lineWidth=1;g.strokeRect(mx+camera*scale+.5,my-.5,W*scale,6);
 if(flash>0){g.globalAlpha=Math.min(.6,flash);g.fillStyle=flashColor;g.fillRect(0,0,W,VIEW_H);g.globalAlpha=1}
 if(banner&&banner.until>fx){const k=(fx-banner.start)/(banner.until-banner.start),a=Math.min(1,k*8,(1-k)*5),y=62;g.globalAlpha=a*.85;R.rect(g,0,y-11,W,22,'#05090d');g.globalAlpha=a;R.rect(g,0,y-11,W,1,banner.color);R.rect(g,0,y+10,W,1,banner.color);for(let i=-1;i<W/12+1;i++)R.rect(g,i*12+(fx/30%12),y+12,6,2,banner.color);g.fillStyle=banner.color;g.font='bold 11px monospace';g.textAlign='center';g.fillText(banner.text,W/2+(1-Math.min(1,k*6))*40,y+4);g.textAlign='start';g.globalAlpha=1}
 if(paused){g.fillStyle='#05070ab0';g.fillRect(0,0,W,VIEW_H);g.fillStyle='#e6e3dc';g.font='bold 14px monospace';g.textAlign='center';g.fillText('PAUSED',W/2,VIEW_H/2);g.textAlign='start'}}
function drawHangar(time){const t=time/1000,bay=$('bay'),g=bay.getContext('2d');g.imageSmoothingEnabled=false;g.setTransform(1,0,0,1,0,0);R.environment(g,360,130,t,ENVIRONMENTS[stageRow(+$('stage').value||1)[4]]);R.drawFortress(g,'ally',setting(3),100,130-49-74,1,t,'move',0,setting(2));
 const show=$('showcase'),s=show.getContext('2d'),u=byKey.get(setting(4,selectedSlot)),weapon=setting(5,selectedSlot);s.imageSmoothingEnabled=false;s.setTransform(1,0,0,1,0,0);s.fillStyle='#070d13';s.fillRect(0,0,180,150);s.fillStyle='#101a24';for(let i=0;i<9;i++)s.fillRect(i*20+(t*14%20),0,1,150);s.fillStyle='#1b2a38';s.fillRect(0,121,180,29);s.fillStyle='#2a3d50';s.fillRect(0,121,180,1);
 R.setTechnology(techName());R.setEquipment(setting(8,selectedSlot),setting(6,selectedSlot),setting(7,selectedSlot));s.save();s.scale(2,2);R.drawUnit(s,u,6,16,1,t%19.2,'cycle',weapon===255?u.primary:ATTACKS[weapon],setting(8,selectedSlot),70);s.restore();s.fillStyle='#d9ab60';s.font='10px monospace';s.fillText(['待機','移動','攻撃','被弾','撃破','勝利'][Math.floor((t%19.2)/3.2)],6,13)}

/* ------------------------------------------------------------------ loop */
function cues(mask){if(!mask)return;
  if(mask&1){showBanner('大型機の反応 増大','#d9ab60',2400);say('大型機の反応が増大。出現が近い。',4000);quake(1.5);sound.playEffect('boss_phase',.45)}
  if(mask&2){showBanner('警報 — 自軍要塞 危険域','#ff5a48',2600);say('自軍要塞が危険です。シールドや防衛を。',4500);const a=$('alarm');a.classList.add('on');if(!REDUCED)a.animate?.([{opacity:1},{opacity:.35},{opacity:1},{opacity:.35},{opacity:1},{opacity:0}],{duration:2400,easing:'ease-out'});quake(2);sound.playEffect('shield_on',.5)}
  if(mask&4){showBanner('敵拠点 崩壊寸前 — 押し切れ','#7fd3dc',2400);say('敵拠点が崩壊寸前。押し切ってください。',4000);quake(1.5)}}
function advance(dt){if(!running||paused||storyUI?.busy)return;core.tick(dt);fxClock+=dt;getMetrics();events();cues(core.playCues());if(!storyImportant&&metrics[4]>=12000&&!metrics[5]){storyImportant=true;storyPlay('important',keepMusic());}
 for(let side=0;side<2;side++){const hp=metrics[side];if(hp<lastHp[side]-.5){hurtAt[side]=fxClock;const x=side?WORLD-95:95;burst(x+(Math.random()-.5)*30,GROUND-20-Math.random()*34,4,side?'#ffb38a':'#b5e7ff',60);if(!REDUCED)$(side?'enemyGauge':'ownGauge').animate?.([{transform:'translateX(0)',opacity:1},{transform:'translateX(-3px)',opacity:.55,offset:.3},{transform:'translateX(2px)',opacity:1,offset:.6},{transform:'translateX(0)',opacity:1}],250);if(!side)quake(2)}lastHp[side]=hp}
 const k=dt/1000;for(const p of particles)if(p.life>0){p.life-=k;p.x+=p.vx*k;p.y+=p.vy*k;p.vy+=p.gravity*k;if(p.y>GROUND+4&&p.gravity>0){p.y=GROUND+4;p.vy*=-.3;p.vx*=.5}}
 shake=Math.max(0,shake-dt*.02);flash=Math.max(0,flash-dt*.004);if(metrics[5]){if(ended<0)ended=fxClock;/* live play shows the collapse first; an externally fast-forwarded battle reports at once */if(!inFrame||fxClock-ended>=1600)result()}}
function loop(now){const delta=Math.min(100,now-last||16);last=now;storyUI?.tick(delta);tickTravel(delta);if(!travelDialog?.open&&running&&!paused&&!storyUI?.busy){accumulator+=delta;let count=0;inFrame=true;while(accumulator>=TICK&&count++<4){advance(TICK);accumulator-=TICK}inFrame=false;if(accumulator>TICK)accumulator=TICK}
 if(loaded){const begin=performance.now(),covered=typeof ChaosTitle!=='undefined'&&ChaosTitle.open&&!storyUI?.busy,behind=!!(storyUI?.node.open||$('result').open||travelDialog?.open||$('chapterCard')?.open||$('titleCall')?.open||settingsDialog.open),skip=covered||(behind&&++behindFrame%2!==0);
  if(!skip){if(running||!$('battle').classList.contains('hide'))draw(now,Math.min(1,accumulator/TICK));if(!running&&!$('hangar').classList.contains('hide'))drawHangar(now)}frameStats.push(performance.now()-begin);if(frameStats.length>240)frameStats.shift();if(loadMeter)loadMeter(now);if(now-uiClock>=66){uiClock=now;refreshUI();if(performance.now()>noticeUntil&&($('status').textContent||$('hangarStatus').textContent))$('status').textContent=$('hangarStatus').textContent=''}}
 requestAnimationFrame(loop)}
const frameStats=[],settingsDialog=$('settings');let stress=0,inFrame=false,behindFrame=0,loadMeter=null; /* loadMeter: the settings' load readout (game/settings.js), null when off */
(async()=>{const bytes=Uint8Array.from(atob(CORE_WASM),c=>c.charCodeAt(0)),instance=await WebAssembly.instantiate(bytes);core=instance.instance.exports;core.__wasm_call_ctors?.();core.initialize();await R.init();loadLocal();loadTravel();setupTravel();storyLoad();storyUI=new ChaosDialogueUI(core,window.ChaosStoryData,{debug:false,onSave:storyStore,voicePlaying:()=>sound.voicePlaying(),onAudio:l=>{sound.stopVoice();if(!l)return;if(l.voice)sound.playVoice(l.voice);if(l.sfx)sound.playEffect(l.sfx);if(l.bgm){const [theme,mood]=l.bgm.split('/');sound.playBgm(theme,mood);}}});loaded=true;getMetrics();setupUI();$('loading').textContent='500 機体・関節リグ・10 要塞 準備完了';requestAnimationFrame(loop);ChaosSettings.boot();ChaosTitle.boot();
 /* はじめから: 台本にタイトルコールがあれば タイトルコール → 序章（既読にする）→ 第一章の扉。序章を二度出さない。 */
 if(typeof ChaosTitle!=='undefined'&&window.ChaosStoryData?.titleCall)ChaosTitle.prologue=done=>{if(!$('storyMode').checked||!storyReleased(1)){done();return}titleCall(()=>{if(!storyUI.play(800,{replay:core.storySeen(800)===1,onDone:done}))done()})};
 window.ChaosGame={get story(){return storyUI},title:ChaosTitle,settings:ChaosSettings,core,metrics,fighters,sound,start,advance,returnHangar,saveLocal,setting,view,frameStats,get running(){return running},get paused(){return paused},get training(){return training},set stress(n){stress=n},get camera(){return camera}}})().catch(e=>{$('loading').textContent='読み込みに失敗しました: '+e.message;console.error(e)});
window.addEventListener('pagehide',()=>sound.dispose());
if(AUDIO_V2&&!NO_V1){const p=new Audio();p.preload='metadata';p.onerror=()=>{try{sessionStorage.setItem('chaoshead.noV1','1')}catch(e){}$('audioVer')?.remove();if(!AUDIO_ON2)location.reload()};p.src=new URL('../assets/audio/'+AUDIO.bgm[0].ogg,location.href).href}
if(AUDIO_V2&&!NO_V1){const b=element('button',{id:'audioVer',textContent:'音: '+(AUDIO_ON2?'新':'旧'),title:'音の組を切り替えて再読み込み（旧 / 新）'});b.onclick=()=>{try{localStorage.setItem('chaoshead.audio',AUDIO_ON2?'v1':'v2')}catch(e){}const u=new URL(location.href);u.searchParams.delete('audio');location.href=u.href};b.style.marginRight='8px';$('toTitle').parentNode.prepend(b)}
if(AUDIO_ON2){/* title music at the first gesture (autoplay policy); a later click in the hangar switches to the hangar music */let scene='title',armed=false;const first=()=>{removeEventListener('pointerdown',first,true);removeEventListener('keydown',first,true);if(!running)sound.playScene('title');setTimeout(()=>{armed=true},800)};addEventListener('pointerdown',first,true);addEventListener('keydown',first,true);$('hangar').addEventListener('click',()=>{if(armed&&!running&&scene==='title'){scene='hangar';sound.playScene('hangar')}})}

let charonSprite=null;const arcIndexRig = new ArcIndexRenderer(window.ArcIndexParts);
/* Codex's roster paintings (design/redesign/roster) on the stages story/roster_placement.json names: the stage's
   large unit, its enemy base, or the look of some enemy unit types. Only the picture changes; the kernel's unit
   keeps its stats and timing (CoreS3 draws the original art and plays the same battle). tools/codex_roster.py
   crops and scales the paintings: w/h are world pixels, the image holds 2 device pixels per world pixel. */
const CODEX=DATA.codexRoster||{sprites:{},stages:{}};
function codexImage(s){if(!s.image){s.image=new Image();s.image.src=s.src}return s.image.complete&&s.image.naturalWidth?s:null}
function codexLook(u){const st=CODEX.stages[metrics[13]];if(!st)return null;const id=u.boss?st.boss:st.skins?.[u.index];if(!id)return null;const s=u.boss?(CODEX.sprites[id+'/boss']||CODEX.sprites[id+'/midboss']):(CODEX.sprites[id+'/unit']||CODEX.sprites[id+'/large']);return s?codexImage(s):null}
function codexBase(){const id=CODEX.stages[metrics[13]]?.base,s=id&&CODEX.sprites[id+'/base'];return s?codexImage(s):null}
function codexLift(s,unit){return s.lift||(s.air?Math.max(10,R.jointAltitude(unit)):0)}
function codexTop(u,s,unit){return GROUND+3-codexLift(s,unit)-s.h-2}
/* A white silhouette of the painting for the hit flash (made once per sprite). */
function codexFlash(s){if(!s.flash){const c=document.createElement('canvas');c.width=s.image.naturalWidth;c.height=s.image.naturalHeight;const k=c.getContext('2d');k.drawImage(s.image,0,0);k.globalCompositeOperation='source-in';k.fillStyle='#fff';k.fillRect(0,0,c.width,c.height);s.flash=c}return s.flash}
function drawCodexUnit(g,u,x,s,unit,fx,phase,type){
 const dir=u.side?-1:1,flip=(s.facing==='left')!==(dir<0),t=fx/1000,seed=u.slot*1.7,lift=codexLift(s,unit),melee=type==='sword'||type==='ram';
 let dx=0,dy=0,rot=0,alpha=1;
 if(u.state===1){dy=s.air?Math.sin(t*3+seed)*2:-Math.abs(Math.sin(t*6+seed))*1.2;rot=s.air?Math.sin(t*2+seed)*.03:Math.sin(t*6+seed)*.012}
 else if(u.state===2){const k=Math.sin(Math.PI*phase);dx=dir*k*(melee?7:2.5);rot=dir*k*(melee?.05:-.02)}
 else if(u.state===3){dx=-dir*Math.sin(Math.PI*phase)*2}
 else if(u.state===4){alpha=1-phase;dy=phase*6;rot=-dir*phase*.16}
 else dy=s.air?Math.sin(t*1.6+seed)*1.5:Math.sin(t*1.3+seed)*.4;
 const bottom=GROUND+3-lift+dy;
 g.save();g.globalAlpha=alpha*(s.air?.22:.42);g.fillStyle='#000';g.beginPath();g.ellipse(x,GROUND+2,s.w*(s.air?.22:.4),s.air?1.4:2.2,0,0,Math.PI*2);g.fill();g.restore();
 g.save();g.globalAlpha=alpha;g.translate(x+dx,bottom);g.rotate(rot);if(flip)g.scale(-1,1);g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(s.image,-s.w/2,-s.h,s.w,s.h);
 if((u.state===3&&phase<.5)||u.flash>40){g.globalAlpha=alpha*.55;g.drawImage(codexFlash(s),-s.w/2,-s.h,s.w,s.h)}g.restore();
 if(u.state===2&&phase>=.36&&phase<.62&&!melee){const mx=x+dir*s.w*.42,my=bottom-s.h*.55;R.star(g,mx,my,3+(fx/40%2),'#ffe1a2');if(type==='beam')R.glowLine(g,mx,my,u.target-camera,GROUND-20,'#ffc58a',2)}
}
function drawCodexBase(g,s,x,t,mode,p){
 const bob=Math.sin(t*1.2)*.5;g.save();g.translate(x+70,GROUND+3+bob);if(s.facing==='left')g.scale(-1,1);
 g.globalAlpha*=.42;g.fillStyle='#000';g.beginPath();g.ellipse(0,-1,s.w*.45,2.6,0,0,Math.PI*2);g.fill();g.globalAlpha/=.42;
 if(mode==='hit'&&p>.2&&p<.6&&Math.floor(p*18)%2===0)g.globalAlpha*=.5;
 g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(s.image,-s.w/2,-s.h,s.w,s.h);
 if(mode==='hit'&&p<.4){g.globalAlpha*=.5;g.drawImage(codexFlash(s),-s.w/2,-s.h,s.w,s.h)}g.restore()}
function drawArcIndex(g, unit, fighter, x, phase, scale, time) {
 const redesignKey = 'ally-prism-00';
 if(unit.key!==redesignKey||fighter.attack!==0)return false;
 const dash = fighter.state===1 ? 0.55 + 0.35*Math.sin(time/135) : 0;
 const charge = fighter.state===2 ? Math.sin(Math.PI*phase) : 0;
 const scatter = fighter.state===3 ? Math.sin(Math.PI*phase) : fighter.state===4 ? phase : 0;
 const y = GROUND - 27*scale + Math.sin(time/420)*2;
 const drawn = arcIndexRig.draw(g,{x,y,scale:0.35*scale,facing:fighter.side?-1:1,time,dash,charge,scatter,
                                   fade:fighter.state===4?1-phase:1});
 if(drawn&&fighter.state===2&&phase>=0.38&&phase<0.66){
  const target=fighter.target-camera;
  R.glowLine(g,x+9*scale,y,target,GROUND-20,'#cbb5ff',2+fighter.weaponLevel);
 }
 return drawn;
}

function drawCharon(g,u,x){if(!charonSprite&&window.ChaosStoryData.charon){charonSprite=new Image();charonSprite.src=window.ChaosStoryData.charon;}if(!charonSprite?.complete)return;const frame=u.state===7?7:u.state===4?6:u.state===3?5:u.state===2?(u.animMs<200?3:4):u.hp<u.maxHp*.5?6:u.state===1?1+Math.floor(u.animMs/150)%2:0;g.drawImage(charonSprite,frame*96,0,96,96,x-48,GROUND-91,96,96);if(u.state===2&&u.animMs>200&&u.animMs<430)R.glowLine(g,x-30,GROUND-52,u.target-camera,GROUND-20,'#a4e8ff',5);R.rect(g,x-35,GROUND-95,70,4,'#512e28');R.rect(g,x-35,GROUND-95,70*u.hp/u.maxHp,3,'#eac17a');g.fillStyle='#f0d8b0';g.font='9px monospace';g.fillText('CH-00 CHARON',x-35,GROUND-99);}
