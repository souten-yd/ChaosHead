'use strict';
// Enemy mobile fortress prototype viewer. Assets: ../../assets/added/enemy-fortresses/ (relative paths, no network).
(function(){
const BASE='../../assets/added/enemy-fortresses/',ALLY='../../assets/fortresses/bastion/hull.png';
const FW=144,FH=80,GROUND=88,LH=100;                 // logical stage height, ground row
const LV=['標準車体','装甲強化','支援武装','戦略改装','最終戦略改造'];
const MODE_NAME={idle:'待機',move:'移動',fire:'攻撃',hit:'被弾',destroy:'撃破'};
const S={ver:'v2',v2:{},blasts:[],man:[],fac:null,mode:'idle',level:0,view:'duel',zoom:0,demo:false,t:0,modeT:0,imgs:{},ally:null,manual:false,
  shots:[],parts:[],flash:0,allyFlash:0,scroll:0,beam:0,fireClock:0,demoStep:0,demoT:0,hitShots:0,dead:false,enemyHitT:-1};
const cv=document.getElementById('stage'),cx=cv.getContext('2d');cx.imageSmoothingEnabled=false;
const tmp=document.createElement('canvas');tmp.width=FW;tmp.height=FH;const tx=tmp.getContext('2d');
const $=s=>document.querySelector(s);
function load(src){return new Promise((ok,ng)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>ng(new Error(src));i.src=src;});}
function rng(seed){let s=seed>>>0;return()=>((s=(s*1664525+1013904223)>>>0)/4294967296);}
function logicalW(){return S.view==='duel'?372:FW+40;}
function enemyX(){return S.view==='duel'?372-8-FW:20;}
function allyX(){return 8;}
function fit(){
  const lw=logicalW();const avail=(cv.parentElement.clientWidth||lw)-2;
  let sc=S.zoom||Math.max(1,Math.min(4,Math.floor(avail/lw)));
  cv.width=lw;cv.height=LH;cv.style.width=lw*sc+'px';cv.style.height=LH*sc+'px';cx.imageSmoothingEnabled=false;S.scale=sc;
}
async function init(){
  S.man=await (await fetch(BASE+'manifest.json')).json();
  S.ally=await load(ALLY);
  await Promise.all(S.man.map(async m=>{
    const o={hull:await load(BASE+m.hull),proj:await load(BASE+m.projectile.file),bands:{},parts:{}};
    for(const k of Object.keys(m.bands))o.bands[k]=await load(BASE+m.bands[k].file);
    for(const l of m.levels)if(l.part)o.parts[l.level]=await load(BASE+l.part);
    S.imgs[m.faction]=o;
  }));
  try{const v2=await (await fetch(BASE+'v2/manifest.json')).json();
    for(const e of v2.fortresses){const o={entry:e,bands:{}};for(const k of Object.keys(e.strips))o.bands[k]=await load(BASE+e.strips[k].png);S.v2[e.key]=o;}}catch(e){}
  const f=$('#facs');
  S.man.forEach(m=>{const b=document.createElement('button');b.textContent=m.name.split('・')[0];b.title=m.name;b.dataset.fac=m.faction;b.style.setProperty('--c',m.accent);f.appendChild(b);});
  const l=$('#levels');LV.forEach((n,i)=>{const b=document.createElement('button');b.textContent=i+' '+n;b.dataset.level=i;l.appendChild(b);});
  document.addEventListener('click',onClick);
  const q=new URLSearchParams(location.search);
  S.view=q.get('view')||(window.innerWidth<700?'single':'duel');S.zoom=+(q.get('zoom')||0);
  S.ver=q.get('ver')||'v2';
  setFaction(q.get('fac')||S.man[0].faction);setLevel(+(q.get('level')||0));setMode(q.get('mode')||'move');
  if(q.get('demo'))setDemo(true);
  fit();markButtons();window.addEventListener('resize',fit);
  $('#status').textContent='準備完了';
  requestAnimationFrame(loop);
}
function onClick(e){
  const b=e.target.closest('button');if(!b)return;
  if(b.dataset.fac){setDemo(false);setFaction(b.dataset.fac);}
  else if(b.dataset.mode){setDemo(false);setMode(b.dataset.mode);}
  else if(b.dataset.level!==undefined){setLevel(+b.dataset.level);}
  else if(b.dataset.view){S.view=b.dataset.view;fit();}
  else if(b.dataset.zoom!==undefined){S.zoom=+b.dataset.zoom;fit();}
  else if(b.id==='demo'){setDemo(!S.demo);}
  else if(b.dataset.ver){S.ver=b.dataset.ver;setMode(S.mode);info();}
  markButtons();
}
function markButtons(){
  document.querySelectorAll('button').forEach(b=>{let on=false;
    if(b.dataset.fac)on=b.dataset.fac===S.fac.faction;else if(b.dataset.mode)on=!S.demo&&b.dataset.mode===S.mode;
    else if(b.dataset.level!==undefined)on=+b.dataset.level===S.level;else if(b.dataset.view)on=b.dataset.view===S.view;
    else if(b.dataset.zoom!==undefined)on=+b.dataset.zoom===S.zoom;else if(b.id==='demo')on=S.demo;else if(b.dataset.ver)on=b.dataset.ver===S.ver;
    b.classList.toggle('on',on);});
}
function setFaction(id){S.fac=S.man.find(m=>m.faction===id)||S.man[0];S.shots=[];S.parts=[];S.beam=0;document.documentElement.style.setProperty('--acc',S.fac.accent);setMode(S.mode==='destroy'?'idle':S.mode);info();markButtons();}
function setLevel(n){S.level=n;info();markButtons();}
function setMode(m){S.mode=m;S.modeT=0;S.dead=false;S.fireClock=0;S.cycleDone=-1;S.hitShots=0;S.enemyHitT=-1;S.shots=[];S.beam=0;S.parts=[];markButtons();}
function setDemo(on){S.demo=on;S.demoStep=0;S.demoT=0;if(on)demoApply();markButtons();}
function info(){
  const m=S.fac;if(!m)return;const v2=S.v2[m.faction];
  $('#vnote').textContent=S.ver==='v2'?(v2?'v2: '+v2.entry.name+'（手元で描いた原画を縮小）':'この勢力の v2 はまだ無い（v1 を表示）'):'v1: 初版（手で組んだドット絵）';
  if(S.ver==='v2'&&v2){const e=v2.entry;$('#info').innerHTML='<div><b>'+e.name+'</b></div><div>移動: <b>'+({tracks:'履帯の送り',legs:'脚の踏み込み',hover:'浮遊の上下'}[e.mobility]||e.mobility)+'</b></div><div>撃破: <b>'+({collapse:'上部構造が崩れ落ち燃える',implode:'核が潰れ装甲が割れて落ちる'}[e.destroy]||e.destroy)+'</b></div><div>弾: <b>ゲームの砲弾と同じ</b></div><div>原画: <b>'+e.source.split('/').slice(-2).join('/')+'</b>（claude-added）</div>';return;}
  $('#info').innerHTML='<div><b>'+m.name+'</b></div><div>移動方式: <b>'+m.movement+'</b></div><div>主武装: <b>'+m.weapon+'</b></div><div>改造段階: <b>'+S.level+' '+LV[S.level]+'</b></div>'+
   '<div>素材: <b>'+m.faction+'</b>（144×80・RGB565 帯 '+Object.keys(m.bands).length+' 本）</div><div>元の機体: <b>'+m.source_sprites.pasted_1x.map(s=>s.split('/').pop()).join(', ')+'（1倍で搭載）</b></div>';
}
// ---- demo: fixed script per faction, then the next faction
const DEMO=[['move',0,1600],['fire',0,2000],['fire',2,2000],['fire',4,2600],['hit',4,1500],['destroy',4,2400]];
function demoApply(){const st=DEMO[S.demoStep%DEMO.length];if(S.demoStep>0&&S.demoStep%DEMO.length===0){const i=S.man.indexOf(S.fac);setFaction(S.man[(i+1)%S.man.length].faction);}
  S.level=st[1];setMode(st[0]);S.demo=true;info();markButtons();}
function demoUpdate(dt){S.demoT+=dt;const st=DEMO[S.demoStep%DEMO.length];if(S.demoT>=st[2]){S.demoT=0;S.demoStep++;demoApply();}}
// ---- simulation
function isV2(){return S.ver==='v2'&&!!S.v2[S.fac.faction];}
function bandName(){return S.mode==='destroy'?'destroyed':S.mode==='hit'?'hit':S.mode;}
function band(){if(isV2()){const s=S.v2[S.fac.faction].entry.strips[bandName()];return {frames:s.frames,dy:[0]};}return S.fac.bands[bandName()];}
function curFrame(){
  const b=band();const n=b.frames;let i=0;const t=S.modeT;
  if(S.mode==='idle')i=Math.floor(t/180)%n;
  else if(S.mode==='move')i=Math.floor(t/110)%n;
  else if(S.mode==='fire'){const c=(t%1500);i=c<400?Math.floor(c/100):0;}
  else if(S.mode==='hit'){i=S.enemyHitT>=0?(Math.floor(S.enemyHitT/90)%2):0;}
  else {i=Math.min(n-1,Math.floor(t/170));}
  return i;
}
function spawn(kind,x,y,tx,vx,extra){S.shots.push(Object.assign({kind,x,y,tx,vx,t:0},extra||{}));}
function burst(x,y,col,n,sp){for(let i=0;i<n;i++){const a=Math.random()*6.283,v=(.3+Math.random())*sp;S.parts.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v-sp*.3,t:0,life:300+Math.random()*300,col});}}
function update(dt){
  S.t+=dt;S.modeT+=dt;if(S.demo)demoUpdate(dt);
  const m=S.fac,ex=enemyX(),ey=GROUND-75,mv=S.mode==='move';
  if(mv)S.scroll+=dt*.045;
  const tgtX=allyX()+118;
  if(S.mode==='fire'){
    S.fireClock+=dt;const cyc=Math.floor((S.modeT-100)/1500);
    if(S.modeT>=100&&cyc>S.cycleDone){S.cycleDone=cyc;
      if(isV2()){const mz=S.v2[m.faction].entry.muzzle;spawn('game',ex+mz[0],ey+mz[1],tgtX,-.22,{x0:ex+mz[0]});}
      else{const mz=m.muzzle;const fi=1;const dy=m.bands.fire.dy[fi];
      spawn('main',ex+mz[0],ey+mz[1]+dy,tgtX,-.26);}
      if(!isV2()){
      if(S.level>=2){const L=m.levels[2];(L.muzzles||[]).forEach((q,i)=>spawn('sup',ex+q[0],ey+q[1],tgtX,-.3,{delay:60*i,small:1}));}
      if(S.level>=3){const L=m.levels[3];const q=L.muzzles[0];for(let i=0;i<3;i++)spawn('missile',ex+q[0],ey+q[1],tgtX+i*6,-.2,{delay:120*i+80,arc:26+i*8,x0:ex+q[0]});}
      if(S.level>=4){const L=m.levels[4];const q=L.muzzles[0];S.beam=520;S.beamFrom=[ex+q[0],ey+q[1]];}
      }
    }
  }
  if(S.mode==='hit'){
    // an allied shot flies in, then the enemy plays its hit frames
    if(S.enemyHitT<0&&S.shots.length===0&&S.hitShots<1&&S.modeT>200){S.hitShots=1;spawn('ally',allyX()+112,GROUND-40,ex+40,.3);}
    if(S.enemyHitT>=0){S.enemyHitT+=dt;if(S.enemyHitT>700){S.enemyHitT=-1;S.hitShots=0;S.modeT=0;}}
  }
  if(S.mode==='destroy'&&!S.dead&&S.modeT>=170*6){S.dead=true;}
  for(const s of S.shots){
    if(s.delay>0){s.delay-=dt;continue;}
    s.t+=dt;const vx=s.vx*dt;s.x+=vx;
    if(s.kind==='missile'){s.arcT=(s.arcT||0)+dt;}
    const hitx=s.kind==='ally'?s.tx<s.x:s.x<=s.tx;
    if(hitx&&!s.dead){s.dead=true;
      if(s.kind==='ally'){S.enemyHitT=0;S.flash=140;burst(s.x,s.y,'#dfe6f2',10,.12);burst(s.x,s.y,m.accent,8,.1);}
      else if(s.kind==='game'){S.allyFlash=160;const gy=gameY(s);S.blasts.push({x:s.x,y:gy,t:0});burst(s.x,gy,'#ffb35c',10,.12);burst(s.x,gy,'#9aa0a6',8,.08);}
      else{S.allyFlash=160;burst(s.x,s.y,m.accent,s.small?5:12,.14);burst(s.x,s.y,'#ffffff',4,.1);}}
  }
  S.shots=S.shots.filter(s=>!s.dead);
  for(const b of S.blasts)b.t+=dt;S.blasts=S.blasts.filter(b=>b.t<420);
  for(const s of S.shots)if(s.kind==='game'&&s.t>0&&Math.random()<.5)S.parts.push({x:s.x+6,y:gameY(s)+1,vx:.03,vy:-.02,t:0,life:260,col:'#9aa0a6'});
  if(S.beam>0){S.beam-=dt;if(S.beam>0&&Math.random()<.5)burst(allyX()+118,GROUND-38+Math.random()*10,m.accent,2,.12);S.allyFlash=Math.max(S.allyFlash,(Math.floor(S.t/80)%2)*60);}
  if(S.flash>0)S.flash-=dt;if(S.allyFlash>0)S.allyFlash-=dt;
  for(const p of S.parts){p.t+=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=.0006*dt;}
  S.parts=S.parts.filter(p=>p.t<p.life);
  if(S.mode==='destroy'&&S.modeT<900&&Math.random()<.4)burst(ex+30+Math.random()*80,ey+20+Math.random()*40,m.accent,3,.1);
}
// ---- drawing
const SKY=['#06090f','#0a1220','#0f1a2c','#142238','#1a2c46'];
function mount(seed,off,h,col){const r=rng(seed);const hs=[];for(let i=0;i<64;i++)hs.push(r());cx.fillStyle=col;
  for(let x=0;x<cv.width;x++){const u=(x+off)/10,i=Math.floor(u)%64,f=u-Math.floor(u);const a=hs[(i+64)%64],b=hs[(i+1+64)%64];const y=h*(.4+.6*(a+(b-a)*f));cx.fillRect(x,GROUND-Math.round(y),1,Math.round(y));}}
function drawBg(){
  const W=cv.width;for(let i=0;i<SKY.length;i++){cx.fillStyle=SKY[i];cx.fillRect(0,Math.floor(i*GROUND/SKY.length),W,Math.ceil(GROUND/SKY.length)+1);}
  const r=rng(7);cx.fillStyle='#cfe4ff';for(let i=0;i<40;i++){const x=Math.floor((r()*W*2-S.scroll*.05)%W+W)%W,y=Math.floor(r()*50);cx.fillRect(x,y,1,1);}
  const tint=S.fac?S.fac.accent:'#70e4ef';cx.globalAlpha=.12;cx.fillStyle=tint;cx.fillRect(0,GROUND-24,W,24);cx.globalAlpha=1;
  mount(3,-S.scroll*.15,34,'#122034');mount(9,-S.scroll*.3,20,'#0d1828');
  cx.fillStyle='#1c2330';cx.fillRect(0,GROUND,W,LH-GROUND);cx.fillStyle='#39414f';cx.fillRect(0,GROUND,W,1);cx.fillStyle='#10151d';cx.fillRect(0,GROUND+5,W,1);
  cx.fillStyle='#2b3342';for(let x=-((S.scroll)%24);x<W;x+=24)cx.fillRect(Math.round(x),GROUND+2,10,1);
  cx.fillStyle='#252c3a';for(let x=-((S.scroll*1.2)%40);x<W;x+=40)cx.fillRect(Math.round(x),GROUND+8,6,2);
}
function drawEnemy(){
  const m=S.fac,im=S.imgs[m.faction],b=band(),i=curFrame();
  const ex=enemyX(),ey=GROUND-75;
  let dy=b.dy[Math.min(i,b.dy.length-1)]||0;
  let sx=0;if(S.enemyHitT>=0)sx=Math.floor(S.enemyHitT/60)%2?1:-1;
  const bandName=S.mode==='destroy'?'destroyed':S.mode==='hit'?'hit':S.mode;
  const bands=isV2()?S.v2[m.faction].bands:im.bands;
  let src=bands[bandName];
  let useIdleBody=S.mode==='hit'&&S.enemyHitT<0;
  if(useIdleBody){src=bands.idle;}
  const fi=useIdleBody?0:i;
  cx.drawImage(src,fi*FW,0,FW,FH,ex+sx,ey+dy,FW,FH);
  // modification overlays (not for the wreck)
  const showOv=!isV2()&&(S.mode!=='destroy'||S.modeT<120);
  if(showOv&&S.level>0){
    tx.clearRect(0,0,FW,FH);
    for(let L=1;L<=S.level;L++)if(im.parts[L])tx.drawImage(im.parts[L],0,0);
    if(S.mode==='hit'&&S.enemyHitT>=0){tx.globalCompositeOperation='source-atop';tx.fillStyle='rgba(255,255,255,'+(Math.floor(S.enemyHitT/60)%2?.15:.4)+')';tx.fillRect(0,0,FW,FH);tx.globalCompositeOperation='source-over';}
    cx.drawImage(tmp,ex+sx,ey+dy);
  }
}
/* the game's own shell (game/app.js): 7x2 body, red tip, flickering orange/white tail, arcing flight */
function gameY(s){const k=Math.max(0,Math.min(1,(s.x0-s.x)/Math.max(1,s.x0-s.tx)));return s.y-Math.sin(k*Math.PI)*24+((GROUND-40)-s.y)*k;}
function drawGameShell(s){const k=Math.max(0,Math.min(1,(s.x0-s.x)/Math.max(1,s.x0-s.tx))),y=gameY(s),slope=-Math.cos(k*Math.PI)*24*Math.PI/Math.max(40,s.x0-s.tx);
  cx.save();cx.translate(Math.round(s.x),Math.round(y));cx.rotate(-Math.atan2(slope,1));cx.scale(-1,1);
  cx.fillStyle='#e8eef2';cx.fillRect(-4,-1,7,2);cx.fillStyle='#ef6f5e';cx.fillRect(3,-1,1,2);cx.fillStyle=(Math.floor(S.t/40)%2)?'#ffb35c':'#fff';cx.fillRect(-7,-1,3,2);cx.restore();}
function drawBlasts(){for(const b of S.blasts){const k=b.t/420,r=3+k*14;cx.globalAlpha=1-k;cx.fillStyle='#ffb35c';cx.beginPath();cx.arc(b.x,b.y,r*.6,0,6.283);cx.fill();cx.strokeStyle='#fff';cx.lineWidth=1;cx.beginPath();cx.arc(b.x,b.y,r,0,6.283);cx.stroke();cx.globalAlpha=1;}}
function drawShots(){
  const m=S.fac,im=S.imgs[m.faction];drawBlasts();
  for(const s of S.shots){
    if(s.delay>0)continue;
    if(s.kind==='game'){drawGameShell(s);continue;}
    if(s.kind==='ally'){cx.fillStyle='#bfe9ff';cx.fillRect(Math.round(s.x)-6,Math.round(s.y),10,2);cx.fillStyle='#ffffff';cx.fillRect(Math.round(s.x)+2,Math.round(s.y),3,2);continue;}
    const f=Math.floor(s.t/70)%4;let y=s.y;
    if(s.kind==='missile'){const u=Math.max(0,Math.min(1,(s.x0-s.x)/(s.x0-s.tx)));y=s.y+((GROUND-40)-s.y)*u-s.arc*Math.sin(Math.PI*u);}
    const sc=s.kind==='sup'||s.kind==='missile'?.75:1;
    cx.drawImage(im.proj,f*24,0,24,12,Math.round(s.x-12*sc),Math.round(y-6*sc),24*sc,12*sc);
  }
  if(S.beam>0){const [bx,by]=S.beamFrom,ex=allyX()+118,k=Math.min(1,S.beam/520),w=Math.max(2,Math.round(7*k));
    cx.globalAlpha=.55;cx.fillStyle=m.accent;cx.fillRect(ex,Math.round(by-w/2-1),bx-ex,w+2);cx.globalAlpha=1;cx.fillStyle=m.accent;cx.fillRect(ex,Math.round(by-w/2),bx-ex,w);cx.fillStyle='#ffffff';cx.fillRect(ex,Math.round(by-w/4),bx-ex,Math.max(1,Math.round(w/2)));}
  for(const p of S.parts){const a=1-p.t/p.life;cx.globalAlpha=Math.max(0,a);cx.fillStyle=p.col;cx.fillRect(Math.round(p.x),Math.round(p.y),2,2);}
  cx.globalAlpha=1;
}
function drawAlly(){
  if(S.view!=='duel')return;
  const ax=allyX(),ay=GROUND-75;
  tx.clearRect(0,0,FW,FH);tx.drawImage(S.ally,0,0);
  if(S.allyFlash>0){tx.globalCompositeOperation='source-atop';tx.fillStyle='rgba(255,255,255,.4)';tx.fillRect(0,0,FW,FH);tx.globalCompositeOperation='source-over';}
  const sh=S.allyFlash>0?(Math.floor(S.allyFlash/50)%2?1:-1):0;
  cx.drawImage(tmp,ax+sh,ay+(S.mode==='move'?Math.round(Math.sin(S.t/90)):0));
}
function draw(){drawBg();drawAlly();drawEnemy();drawShots();
  $('#status').textContent=S.fac.name+' / '+(S.demo?'自動デモ(':'')+MODE_NAME[S.mode]+(S.demo?')':'')+' / 改造'+S.level+' '+LV[S.level];}
let last=0;
function loop(ts){if(!S.manual){const dt=Math.min(50,ts-last||16);last=ts;update(dt);draw();}requestAnimationFrame(loop);}
window.FortressPreview={state:S,setFaction:(f)=>{setFaction(f);markButtons();},setMode:(m)=>{setMode(m);},setLevel:(l)=>{setLevel(l);},setDemo,setView:(v)=>{S.view=v;fit();markButtons();},setZoom:(z)=>{S.zoom=z;fit();markButtons();},
  manual:(on)=>{S.manual=!!on;},step:(ms)=>{let r=ms;while(r>0){const d=Math.min(16,r);update(d);r-=d;}draw();},ready:false,canvas:cv};
init().then(()=>{window.FortressPreview.ready=true;}).catch(e=>{$('#status').textContent='読み込み失敗: '+e.message;console.error(e);});
})();
