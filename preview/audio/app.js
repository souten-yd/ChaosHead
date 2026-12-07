'use strict';
/* サウンドラボ。ゲームと同じ再生の部品（audio-engine.js の ChaosAudio）で、ゲームと同じ表（新 = v2 の合成 catalog、旧 = v1）を鳴らす。
   押したときだけ鳴る。AUDIO_NEW が無い（v2 の manifest が無い）ときは旧だけ。 */
const $=id=>document.getElementById(id),el=(tag,props={},...children)=>{const e=Object.assign(document.createElement(tag),props);e.append(...children.filter(c=>c!=null));return e};
const HAS_NEW=!!AUDIO_NEW,engine=new ChaosAudio(HAS_NEW?AUDIO_NEW.catalog:AUDIO);
const roles={frontier:'境界・探索',battle:'遭遇・交戦',assault:'進軍・突破',boss:'決戦・ボス',awakening:'覚醒・最終兵装'};
const GROUPS=[[['title','prologue','hangar','voyage'],'タイトル・序章・格納庫・航行'],[['talk'],'会話'],[['battle'],'通常戦（勢力ごと）'],[['boss','assault'],'ボス戦・大型機接近'],[['result','finale'],'結果・終幕'],[['story'],'物語の場面（主題の変奏・ヘッド）']];
const TRIGGER={opening:'序章',before:'作戦の前',after:'作戦の後',boss:'大型機の出現',victory:'勝利のあと',transit:'航行'};
let set=HAS_NEW?'new':'old',faction='human-ally',phase='idle',sceneStart=0,fortressImages=[],filter='all',sceneDirty=true,sceneVisible=false;
const isNew=()=>set==='new',catalog=()=>engine.catalog,seconds=s=>(+s).toFixed(s<10?2:1)+' 秒';
engine.onStatus=s=>{$('status').textContent=s};engine.onPhase=s=>{phase=s;sceneDirty=true;document.querySelectorAll('[data-phase]').forEach(e=>e.classList.toggle('active',e.dataset.phase===s))};
function now(text){$('now').textContent=text}
/* 表に無いファイル（選ばなかった方の効果音・旧の効果音・声）を、効果音と同じ扱いで鳴らす */
function playRaw(entry,label){if(engine.voices.length>=8){const stale=engine.voices.shift();stale.pause();stale.src=''}
 const a=new Audio(engine.url(entry.ogg));a.preload='auto';a.baseGain=1;a.volume=engine.muted?0:Math.min(1,engine.effectGain);engine.voices.push(a);engine.duck(entry.duration,.55);engine.update();
 const release=()=>{engine.voices=engine.voices.filter(v=>v!==a)};a.onended=release;a.onerror=()=>{release();$('status').textContent='音源を開けませんでした: '+label};a.play().catch(e=>{release();$('status').textContent=label+': '+e.message});$('status').textContent=label;return a}

/* ---- 勢力と役の BGM ---- */
function selectTheme(key){faction=key;const t=AUDIO.themes.find(x=>x.key===key);$('title').textContent=t.name+(isNew()?'':' / '+t.title);$('description').textContent=isNew()?'':t.description;
 document.querySelectorAll('[data-faction]').forEach(b=>b.classList.toggle('active',b.dataset.faction===key));
 $('tracks').replaceChildren(...catalog().bgm.filter(t=>t.faction===key).map(track=>{
  const b=el('button',{className:'card',onclick:async()=>{await engine.playBgm(faction,track.role);now(track.name);$('details').textContent=`${t.name} ・ ${roles[track.role]} → ${track.name}（${track.ogg}）`}},
   el('strong',{textContent:roles[track.role]}),el('small',{textContent:isNew()?track.name:(track.bpm?track.bpm+' BPM ・ ':'')+seconds(track.duration)}),isNew()?el('small',{textContent:seconds(track.duration)+(track.loop===false?'':' / LOOP')}):null);
  b.dataset.track=track.key;return b}))}
function buildThemes(){$('themes').replaceChildren(...AUDIO.themes.map(t=>{const b=el('button',{className:'theme',onclick:()=>selectTheme(t.key)},t.name,el('small',{textContent:t.title}));b.dataset.faction=t.key;b.style.borderLeftColor=t.color;return b}))}

/* ---- 場面の曲（v2） ---- */
function buildScenes(){const box=$('scenes');box.replaceChildren();if(!HAS_NEW)return;const list=AUDIO_NEW.scenes;$('sceneCount').textContent=list.length+' 曲';
 const card=t=>{const play=async tail=>{await engine.playScene(t.scene);now(t.sceneName);const a=engine.music;if(tail&&a){const jump=()=>{a.currentTime=Math.max(0,(a.duration||t.duration)-4)};if(a.readyState>=1)jump();else a.addEventListener('loadedmetadata',jump,{once:true})}};
  const b=el('button',{className:'card',onclick:()=>play(false)},el('strong',{textContent:t.sceneName}),el('small',{textContent:seconds(t.duration)+(t.loop===false?' / 1 回':' / LOOP')+(t.bpm?' / '+t.bpm+' BPM':'')}),
   t.maps&&t.maps.length?el('small',{textContent:'役: '+(t.maps.length>4?t.maps.length+' か所（全勢力の'+roles[t.maps[0].split('/')[1]]+'）':t.maps.join(' '))}):null);
  b.dataset.track=t.key;b.dataset.scene=t.scene;return el('div',{className:'scenecard'},b,t.loop===false?null:el('button',{className:'seam',textContent:'継ぎ目を聞く',onclick:()=>play(true)}))};
 for(const [group,label] of [...GROUPS,[null,'その他']]){const items=list.filter(t=>group?group.includes(t.group):!GROUPS.some(g=>g[0].includes(t.group)));if(items.length)box.append(el('h3',{textContent:label}),el('div',{className:'grid'},...items.map(card)))}}

/* ---- 物語の場面の曲と効果音 ---- */
function buildStoryCues(){const rows=STORY_CUES.scenes;$('cueCount').textContent=rows.length+' 場面';
 $('cueNote').textContent=`台本の場面ごとの指定（${STORY_CUES.file}）。曲は「勢力/役」で書かれていて、いまの音の組の曲に読み替えて鳴らします。指定の無い場面は、その作戦の曲のままです。`;
 $('storyCues').replaceChildren(...rows.map(r=>{const [f,role]=(r.bgm||'').split('/'),track=r.bgm&&(catalog().bgm.find(t=>t.faction===f&&t.role===role)),fx=r.sfx&&(catalog().sfx.find(s=>s.key===r.sfx));
  const where=r.stage==null?'—':(r.stage?`作戦 ${r.stage}・`:'')+(TRIGGER[r.trigger]||r.trigger);
  const music=track?el('button',{textContent:track.name,title:r.bgm,onclick:async()=>{await engine.playBgm(f,role);now(track.name)}}):el('span',{className:'small',textContent:r.bgm||'—'});if(track)music.dataset.track=track.key;
  const effect=fx?el('button',{textContent:fx.name,title:r.sfx,onclick:()=>{engine.playEffect(r.sfx);$('status').textContent=fx.name}}):el('span',{className:'small',textContent:r.sfx||'—'});
  return el('tr',{},el('td',{textContent:'#'+r.id}),el('td',{textContent:where}),el('td',{},music,track?el('div',{className:'small',textContent:r.bgm}):null),el('td',{},effect),el('td',{className:'line small',textContent:r.line?r.line+(r.line.length>=60?'…':''):''}))}))}

/* ---- 効果音 ---- */
const categories={all:'すべて',machine:'機械兵装',organic:'生物',base:'移動要塞',boss:'ボス',ultimate:'必殺技・主砲',ui:'操作・勝敗',story:'物語'};
function category(key){if(key.startsWith('story_')||key==='text_advance')return 'story';if(key.startsWith('organic'))return 'organic';if(key.startsWith('boss'))return 'boss';if(key.startsWith('base'))return 'base';if(/charge|ultimate|particle|blackhole|rail/.test(key))return 'ultimate';if(/ui_|select|upgrade|exchange|victory|defeat/.test(key))return 'ui';return 'machine'}
function effects(){document.querySelectorAll('[data-filter]').forEach(b=>{b.classList.toggle('active',b.dataset.filter===filter);b.hidden=b.dataset.filter==='story'&&!isNew()});
 const list=catalog().sfx.filter(s=>filter==='all'||category(s.key)===filter);$('effectCount').textContent=catalog().sfx.length+' 種類';
 $('effectNote').textContent=isNew()?`大きい釦が、ゲームで鳴る方（${AUDIO_NEW.picked||''} に key ごとに選んだ結果・assets/audio/v2/sfx_pick.json）。右の小さい釦で、選ばなかった方と旧（v1）を聞き比べられます。`:'旧（v1）の効果音。加算合成・FM・打楽器合成。';
 $('effects').replaceChildren(...list.map(s=>{const info=isNew()?AUDIO_NEW.effects.find(e=>e.key===s.key):null,old=AUDIO.sfx.find(e=>e.key===s.key);
  const b=el('button',{className:'card',onclick:()=>{engine.playEffect(s.key);$('status').textContent=s.name}},el('strong',{textContent:s.name}),el('small',{textContent:s.key+' ・ '+seconds(s.duration)}),
   info?el('small',{},el('span',{className:'tag '+(info.chosen==='stable_audio'?'cyan':'amber'),textContent:info.chosen==='stable_audio'?'Stable Audio':'手元の合成'})):null);b.dataset.sound=s.key;
  if(!info)return b;const other=info.chosen==='stable_audio'?info.synth:info.stableAudio,otherName=info.chosen==='stable_audio'?'手元の合成':'Stable Audio';
  const side=el('div',{className:'side'},other?el('button',{textContent:'他方',title:'選ばなかった方: '+otherName+(other.clipped?'（割れあり）':''),onclick:()=>playRaw(other,s.name+'（'+otherName+'）')}):null,old?el('button',{textContent:'旧',title:'旧（v1）の同じ効果音',onclick:()=>playRaw(old,s.name+'（旧）')}):null);
  if(other)side.firstChild.dataset.alt=s.key;return el('div',{className:'fx'},b,side)}))}
function buildFilters(){$('filters').replaceChildren(...Object.entries(categories).map(([key,name])=>{const b=el('button',{textContent:name,onclick:()=>{filter=key;effects()}});b.dataset.filter=key;return b}))}
function buildCues(){$('cues').replaceChildren(...catalog().cues.map(cue=>{const name=(AUDIO.cues.find(c=>c.key===cue.key)||cue).name;return el('button',{className:'card',onclick:()=>{engine.duck(12,.12);engine.playEffect(cue.key,.9);$('status').textContent=name}},el('strong',{textContent:name}),el('small',{textContent:cue.key+' ・ '+cue.duration+' 秒'}))}))}
function buildVoices(){if(!HAS_NEW)return;const lines=AUDIO_NEW.voices;$('voiceCount').textContent=lines.length+' 件';
 $('voices').replaceChildren(...lines.map(l=>{const b=el('button',{textContent:'▶ '+l.speaker,onclick:()=>playRaw(l,l.speaker)});b.dataset.voice=l.key;return el('div',{className:'voice'},b,el('div',{},l.text,el('div',{className:'small',textContent:l.key+' ・ '+seconds(l.duration)+(l.needsReview?' ・ 読みを耳で確かめる':'')})))}))}

/* ---- 音の組（新 / 旧） ---- */
function applySet(next){if(next==='new'&&!HAS_NEW)next='old';set=next;engine.stop();engine.catalog=isNew()?AUDIO_NEW.catalog:AUDIO;now('曲を選んで再生');$('status').textContent='';$('details').textContent='';
 $('setNew').setAttribute('aria-pressed',isNew());$('setOld').setAttribute('aria-pressed',!isNew());$('setNew').disabled=!HAS_NEW;
 document.querySelectorAll('.v2only').forEach(e=>{e.hidden=!isNew()});if(filter==='story'&&!isNew())filter='all';
 $('bgmNote').textContent=isNew()?'12 勢力 × 5 つの役。ゲームは作戦の勢力と場面の役から、ここに出る曲を鳴らします（新しい音では、複数の役が同じ曲を共有します）。':'12 勢力 × 5 曲の旧（v1）のループ。各 8 小節。';
 $('counts').textContent=isNew()?`${AUDIO_NEW.scenes.length} tracks / ${catalog().sfx.length} effects / ${catalog().cues.length} cinematic cues / ${AUDIO_NEW.voices.length} voice samples`:`12 cultures / ${AUDIO.bgm.length} loops / ${AUDIO.sfx.length} effects / ${AUDIO.cues.length} cinematic cues`;
 selectTheme(faction);buildStoryCues();effects();buildCues()}
$('setNew').onclick=()=>applySet('new');$('setOld').onclick=()=>applySet('old');

/* ---- 再生の操作 ---- */
$('musicGain').oninput=()=>{engine.musicGain=+$('musicGain').value};$('effectGain').oninput=()=>{engine.effectGain=+$('effectGain').value};
$('resume').onclick=()=>{if(!engine.music)engine.playBgm(faction,'battle').then(t=>t&&now(t.name));else if(engine.music.paused)engine.resume();else engine.pause()};$('stop').onclick=()=>{engine.stop();$('status').textContent='停止しました'};$('mute').onclick=()=>{engine.muted=!engine.muted;$('mute').textContent=engine.muted?'ミュート解除':'ミュート';$('mute').setAttribute('aria-pressed',engine.muted)};
$('seek').oninput=()=>{if(engine.music&&Number.isFinite(engine.music.duration))engine.music.currentTime=+$('seek').value/1000*engine.music.duration};
setInterval(()=>{const a=engine.music,key=a&&!a.paused?a.dataset.key:null;if(a&&Number.isFinite(a.duration)&&document.activeElement!==$('seek'))$('seek').value=Math.round(a.currentTime/a.duration*1000);
 document.querySelectorAll('[data-track]').forEach(b=>b.classList.toggle('playing',b.dataset.track===key))},250);

/* ---- 切り札の試射 ---- */
function sequence(cinematic){sceneStart=performance.now();engine.sequence($('weapon').value,cinematic);$('status').textContent=cinematic?'演出の音で試射':'個別の効果音を連結'}
$('cinematic').onclick=()=>sequence(true);$('dry').onclick=()=>sequence(false);$('boss').onclick=async()=>{const t=await engine.playBgm(faction,'boss');if(t)now(t.name);engine.duck(4,.18);engine.playEffect('boss_encounter',.9)};
$('weapon').onchange=$('fortress').onchange=()=>{sceneDirty=true};
FORTRESSES.forEach((b,i)=>$('fortress').append(el('option',{value:i,textContent:b.name})));
Promise.all(FORTRESSES.map(b=>new Promise(resolve=>{const im=new Image();im.onload=()=>resolve(im);im.src=b.sheet}))).then(list=>{fortressImages=list;sceneDirty=true});
function drawScene(now){const c=$('scene').getContext('2d'),kind=$('weapon').value,t=(now-sceneStart)/1000;c.fillStyle='#0b1b2b';c.fillRect(0,0,960,240);c.fillStyle='#284254';c.fillRect(0,205,960,35);for(let i=0;i<10;i++){c.fillStyle='#152c3b';c.fillRect(i*110,110+i%3*20,70,95)}const im=fortressImages[+$('fortress').value];c.imageSmoothingEnabled=false;if(im)c.drawImage(im,35,50,288,160);c.fillStyle='#576c88';c.fillRect(264,110,100,16);c.fillStyle='#a8dbe8';c.fillRect(352,107,10,22);c.fillStyle='#4a384e';c.fillRect(820,151,52,54);const col=kind==='blackhole'?'#e2a5ff':kind==='particle'?'#9beaff':'#f8df9d';c.strokeStyle=col;c.fillStyle=col;
if(phase==='charge'){const r=3+Math.min(1,t/3.2)*15;c.lineWidth=2;c.beginPath();c.ellipse(363,118,r*.55,r,0,0,Math.PI*2);c.stroke();for(let i=0;i<4;i++){const a=i*Math.PI/2+t*3;c.beginPath();c.moveTo(363+Math.cos(a)*r*1.5,118+Math.sin(a)*r*1.5);c.lineTo(363,118);c.stroke()}}
if(phase==='fire'&&kind!=='blackhole'){c.lineWidth=kind==='particle'?10:5;c.beginPath();c.moveTo(363,118);c.lineTo(845,175);c.stroke();c.strokeStyle='#fff';c.lineWidth=2;c.stroke()}
if(phase==='fire'&&kind==='blackhole'){const q=Math.min(1,(t-3.2)/1.1),x=363+(845-363)*q,y=118+57*q;c.fillStyle='#03020a';c.beginPath();c.arc(x,y,10,0,Math.PI*2);c.fill();c.stroke()}
if(phase==='impact'){const r=kind==='blackhole'?32:25;if(kind==='blackhole'){c.lineWidth=3;c.beginPath();c.ellipse(845,175,r*1.7,r*.45,-.25,0,Math.PI*2);c.stroke();c.fillStyle='#03020a';c.beginPath();c.arc(845,175,r,0,Math.PI*2);c.fill();c.stroke()}else for(let i=0;i<8;i++){const a=i*Math.PI/4+t;c.beginPath();c.moveTo(845+Math.cos(a)*8,175+Math.sin(a)*8);c.lineTo(845+Math.cos(a)*r,175+Math.sin(a)*r);c.stroke()}}}
/* 試射の絵は、見えていて、動いているか変わったときだけ描く */
new IntersectionObserver(items=>{sceneVisible=items[0].isIntersecting;sceneDirty=true}).observe($('scene'));
function frame(t){if(sceneVisible&&(sceneDirty||phase!=='idle')){sceneDirty=false;drawScene(t)}requestAnimationFrame(frame)}

buildThemes();buildFilters();buildScenes();buildVoices();applySet(set);requestAnimationFrame(frame);
window.SoundLab={engine,get catalog(){return catalog()},get set(){return set},selectTheme,sequence,applySet,
 /* この頁が鳴らしうる全ファイル（assets/audio/ からの相対） */
 files(){const out=new Set();const add=list=>list.forEach(e=>e&&e.ogg&&out.add(e.ogg));add(AUDIO.bgm);add(AUDIO.sfx);add(AUDIO.cues);
  if(HAS_NEW){add(AUDIO_NEW.catalog.bgm);add(AUDIO_NEW.catalog.sfx);add(AUDIO_NEW.catalog.cues);add(Object.values(AUDIO_NEW.catalog.scenes));add(AUDIO_NEW.scenes);add(AUDIO_NEW.voices);for(const e of AUDIO_NEW.effects){add([e.synth,e.stableAudio])}}return [...out]}};
window.addEventListener('pagehide',()=>engine.dispose());
