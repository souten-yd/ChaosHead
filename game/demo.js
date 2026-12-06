'use strict';
/* ブラウザ版の 20 分デモ。流れ（Menu→TitleCall→Prologue→Sortie→Finale→End）と戦闘の尺（pace）は
   runtime/Demo.h を core-demo.wasm で呼ぶ。ここは表示・音・会話の画面（story/dialogue_ui.js）の橋渡しだけ。
   URL: demo.html?from=N（作戦 N 番目 0..6 から）&auto=1（オート ON）。 */
(async()=>{
const $=id=>document.getElementById(id),D=window.ChaosDemoData,Q=new URLSearchParams(location.search);
const PHASE=['menu','titleCall','prologue','sortie','finale','end'];
const bytes=await (await fetch('core-demo.wasm')).arrayBuffer();
const core=(await WebAssembly.instantiate(bytes)).instance.exports;core.__wasm_call_ctors?.();core.initialize();
const mem=()=>core.memory.buffer,cstr=a=>{const u=new Uint8Array(mem(),a);let n=0;while(u[n])n++;return new TextDecoder().decode(u.subarray(0,n))};
const str=(k,a=0,b=0)=>cstr(core.demoString(k,a,b));
// SD のパス → 曲の名前。v1 の曲（/ChaosHead/audio/bgm/<勢力>/<曲>.wav、v2 がまだ無い作戦の代わり）は 'v1:bgm/<勢力>/<曲>'
const base=p=>p.startsWith('/ChaosHead/audio/')?'v1:'+p.slice(17).replace(/\.wav$/,''):p.replace(/^.*\//,'').replace(/\.wav$/,'');
const screens=['door','title','card','battle','end'];
function show(id){for(const s of screens)$(s).classList.toggle('on',s===id)}
/* ---- audio: 曲は wasm の表（DemoData.h）を優先し、空なら bundle の代わりを使う */
const bgmEl=new Audio();bgmEl.loop=true;bgmEl.volume=.5;let bgmName='',muted=false,voiceEl=null;const log=[];
function bgm(name){if(name===bgmName)return;bgmName=name;log.push('bgm:'+name);if(!name){bgmEl.pause();return}bgmEl.src=name.startsWith('v1:')?'../assets/audio/'+name.slice(3)+'.ogg':D.bgmBase+name+'.wav';if(!muted)bgmEl.play().catch(()=>{})}
const stepBgm=(i,boss)=>base(str(boss?5:4,i))||D.steps[i][boss?'boss':'bgm'];
const fixedBgm=(k,key)=>base(str(k))||D.bgm[key];
$('mute').onclick=()=>{muted=!muted;$('mute').textContent=muted?'BGM OFF':'BGM ON';if(muted)bgmEl.pause();else if(bgmName)bgmEl.play().catch(()=>{})};
let voiceUntil=0;   // 声の終わり（既知の長さ＋余白）。音の出ない環境でも自動送りが止まらないよう、時計でも閉じる
function voiceBusy(){return !!voiceEl&&!voiceEl.ended&&performance.now()<voiceUntil}
function playVoice(line){if(voiceEl){voiceEl.pause();voiceEl=null}if(!line.voice)return;const [s,i]=line.voice.split('_').map(Number);
 const ms=core.demoVoiceMs(s,i)||D.voices[line.voice]||0;if(!ms)return;           // 声の無い行は文字だけ
 const a=new Audio(D.voiceBase+line.voice+'.wav');voiceEl=a;voiceUntil=performance.now()+ms+600;log.push('voice:'+line.voice);a.play().catch(()=>{})}
/* ---- 会話 */
const data={scenes:D.scenes,characters:D.characters,portraits:D.portraits,cgs:D.cgs,campaign:D.campaign,navigation:null};
const ui=new ChaosDialogueUI(core,data,{debug:false,onAudio:playVoice});
const play=(id,done)=>{if(!ui.play(id,{onDone:()=>{if(voiceEl){voiceEl.pause();voiceEl=null}done&&done()}}));};
core.storyAuto(Q.get('auto')==='1'?1:0);
const setAutoLabel=()=>$('autoBtn').textContent='オート '+(core.storyMetric(6)?'ON':'OFF');
$('autoBtn').onclick=()=>{core.storyAuto(!core.storyMetric(6));setAutoLabel()};setAutoLabel();
/* ---- 流れ */
let startedAt=0,battleFor=-1,bossShown=false,outcome=false,timers=[];
const later=(fn,ms)=>{const t=setTimeout(fn,ms);timers.push(t)};const clear=()=>{timers.forEach(clearTimeout);timers=[]};
const phase=()=>PHASE[core.demoPhase()];
function enter(){clear();const p=phase();
 if(p==='menu'){ui.cancel();bgm(fixedBgm(1,'title'));show('door');return}
 if(p==='titleCall')return titleCall();
 if(p==='prologue')return prologue();
 if(p==='sortie')return sortie();
 if(p==='finale'){bgm(fixedBgm(3,'finale'));show('battle');return play(801,()=>{core.demoFinaleDone();enter()})}
 if(p==='end'){bgm('');show('end');const m=(performance.now()-startedAt)/60000;$('endInfo').textContent=`所要 ${m.toFixed(1)} 分 / 作戦 ${core.demoStepCount()} 件`}}
function titleCall(){const t=D.titleCall;$('tcKicker').textContent=t.kicker||'';$('tcTitle').textContent=t.title||'';$('tcSub').textContent=t.subtitle||'';$('tcJp').textContent=t.japanese||'';$('tcTag').textContent=t.tagline||'';
 bgm(fixedBgm(0,'titleCall'));show('title');const go=()=>{if(phase()!=='titleCall')return;core.demoTitleCallDone();enter()};$('title').onclick=()=>performance.now()-shownAt>1500&&go();const shownAt=performance.now();if(core.storyMetric(6))later(go,9000)}
function prologue(){bgm(fixedBgm(2,'prologue'));show('battle');play(800,()=>{core.demoPrologueDone();enter()})}
function sortie(){const i=core.demoStep(),st=D.steps[i],stage=core.demoStepInfo(0,i);bgm(stepBgm(i,false));
 const ch=D.chapters[st.chapter-1];$('cardNo').textContent=`CHAPTER ${st.chapter}　作戦 ${String(stage).padStart(2,'0')}`;$('cardName').textContent=ch?.name||'';$('cardTitle').textContent='「'+(str(6,i)||st.title)+'」';show('card');
 let done=false;const go=()=>{if(done)return;done=true;clear();battleIntro(i,stage)};$('card').onclick=go;later(go,3500)}
function battleIntro(i,stage){core.demoBattle();battleFor=i;bossShown=false;outcome=false;show('battle');$('stageName').textContent=`作戦 ${String(stage).padStart(2,'0')}「${str(6,i)||D.steps[i].title}」`;
 play((stage-1)*8+0,()=>play((stage-1)*8+1))}      // 出撃前 → 作戦開始。以後の戦闘は loop が進める
function closeStep(stage,i){const next=()=>{core.demoStepDone();enter()};
 if(core.storyClosesChapter(stage)){const ch=D.chapters[D.steps[i].chapter-1];$('cardNo').textContent='CHAPTER COMPLETE';$('cardName').textContent=`第${D.steps[i].chapter}章　完`;$('cardTitle').textContent=ch?`「${ch.name}」`:'';show('card');let d=false;const go=()=>{if(d)return;d=true;clear();next()};$('card').onclick=go;later(go,core.storyMetric(6)?3500:6000)}else next()}
/* ---- 戦闘の簡易表示（描画は表示だけ。判定は wasm） */
const cv=$('arena'),g=cv.getContext('2d');
function drawBattle(){const W=cv.width,H=cv.height,sx=W/1200;g.fillStyle='#0a1119';g.fillRect(0,0,W,H);g.fillStyle='#16222e';g.fillRect(0,H-50,W,50);
 const m=i=>core.metric(i),own=m(0)/Math.max(1,m(26)),en=m(1)/Math.max(1,m(20));g.fillStyle='#244a6a';g.fillRect(0,H-110,14,60);g.fillStyle='#6a2c24';g.fillRect(W-14,H-110,14,60);
 const dv=new DataView(mem(),core.unitAddress());let allies=0,enemies=0,boss=false;
 for(let k=0;k<64;k++){const o=k*80;if(!dv.getUint32(o,true))continue;const side=dv.getUint32(o+12,true),isBoss=dv.getUint32(o+36,true),x=dv.getFloat32(o+56,true),hp=dv.getFloat32(o+60,true),mx=dv.getFloat32(o+64,true),state=dv.getUint32(o+20,true);if(state===4)continue;
  const w=isBoss?70:18,h=isBoss?90:26;if(side)enemies++;else allies++;if(isBoss)boss=true;g.fillStyle=side?(isBoss?'#ff6a4a':'#c4584a'):'#5ab4d8';g.fillRect(x*sx-w/2,H-50-h,w,h);g.fillStyle='#000a';g.fillRect(x*sx-w/2,H-50-h-6,w,3);g.fillStyle=side?'#ef6f5e':'#6fe3ee';g.fillRect(x*sx-w/2,H-50-h-6,w*Math.max(0,hp/mx),3)}
 $('ownBar').style.width=Math.max(0,own*100)+'%';$('enemyBar').style.width=Math.max(0,en*100)+'%';$('allies').textContent=`味方 ${allies}`;$('enemies').textContent=`敵 ${enemies}${boss?'（大型機）':''}`;
 const s=m(4)/1000;$('clock').textContent=`経過 ${s.toFixed(1)} 秒`;$('energy').textContent=`ENERGY ${Math.round(m(2))}`;
 const i=core.demoStep();$('pace').textContent=`尺: 大型機 ${(core.demoStepInfo(2,i)/1000)|0} 秒まで / 勝ちで閉じる ${(core.demoStepInfo(3,i)/1000)|0} 秒（runtime/Demo.h の pace）`}
function battleEvents(stage){const n=core.drainEvents(),dv=new DataView(mem(),core.eventAddress());for(let k=0;k<n;k++){if(dv.getUint32(k*24,true)===4&&!bossShown){bossShown=true;$('warn').classList.add('on');later(()=>$('warn').classList.remove('on'),2600);bgm(stepBgm(core.demoStep(),true));play((stage-1)*8+3)}}}
let last=0,acc=0;
function loop(now){const dt=Math.min(100,now-last||16);last=now;
 if(ui.scene){const hold=core.storyMetric(6)&&core.storyMetric(5)&&voiceBusy();if(!hold)ui.tick(dt)}
 if(phase()==='sortie'&&battleFor===core.demoStep()&&!ui.busy&&$('battle').classList.contains('on')){const stage=core.demoStepInfo(0,battleFor);acc+=dt;let c=0;
  while(acc>=32&&c++<4){core.demoTick(32);acc-=32;battleEvents(stage);if(ui.busy)break}if(acc>64)acc=32;
  if(core.metric(5)&&!outcome){outcome=true;const i=battleFor;battleFor=-1;play((stage-1)*8+(core.metric(6)?4:5),()=>play((stage-1)*8+6,()=>closeStep(stage,i)))}}
 if($('battle').classList.contains('on')&&phase()==='sortie')drawBattle();
 requestAnimationFrame(loop)}
const kick=from=>{startedAt=performance.now();core.demoBegin(from);enter()};
for(let i=0;i<core.demoStepCount();i++)$('pick').append(new Option(`${i+1}. 作戦 ${String(core.demoStepInfo(0,i)).padStart(2,'0')} ${D.steps[i].title}`,i));
$('startNew').onclick=()=>kick(0);$('startFrom').onclick=()=>kick(+$('pick').value);$('again').onclick=()=>{core.demoMenu();enter()};
$('skipStep').onclick=()=>{if(phase()==='sortie'&&battleFor>=0&&!ui.busy)for(let k=0;k<400&&!core.metric(5);k++)core.demoTick(1000)};
$('startNew').disabled=$('startFrom').disabled=false;$('loading').textContent='準備できました';
window.Demo={core,ui,log,state:()=>({phase:phase(),step:core.demoStep(),scene:ui.scene?.id,line:core.storyMetric(1),bgm:bgmName,elapsed:core.metric(4),done:core.metric(5)}),kick};
requestAnimationFrame(loop);if(Q.has('from'))kick(Math.max(0,+Q.get('from')||0))
})().catch(e=>{document.body.append(Object.assign(document.createElement('pre'),{textContent:'デモを開始できません: '+e.message+'\n（python3 -m http.server をリポジトリ直下で動かし /game/demo.html を開く）'}));throw e});
