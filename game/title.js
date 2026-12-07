/* Title screen (ASHEN HORIZON / 灰燼の地平線). The menu rules (which items can be chosen, the overwrite
   confirmation, where "continue" lands) are runtime/Title.h in the shared kernel, the same code CoreS3 uses;
   this file only draws them, plays existing sounds and stores the save in this browser.
   A new game never discards the previous save: it is copied to KEY+'.previous' first and can be restored from
   the settings panel (restoring swaps the two, so neither is lost).
   Automated browsers (navigator.webdriver) start in the hangar as before unless the page has ?title=1;
   ?title=0 always skips the title. tools/verify_title.cjs drives it with ?title=1. */
const ChaosTitle=(()=>{
 const ACTION={none:0,startNew:1,confirm:2,continue:3,settings:4,cancel:5},PREV=KEY+'.previous',PREV_AT=KEY+'.previous.at';
 const params=new URLSearchParams(location.search),forced=params.get('title');
 const sky=$('titleSky'),g=sky.getContext('2d'),stack=$('titleStack'),root=$('title');
 let open=false,mode='menu',raf=0,t0=0,voiced=false,fortressArt=null,fortressType=-1;
 const stars=[],ash=[],ruins=[];
 /* fixed scene: stars, ruin silhouettes on the horizon, ash particles (all allocated once) */
 const rnd=(s=>()=>(s=(s*1664525+1013904223)>>>0)/4294967296)(20261207);
 for(let i=0;i<80;i++)stars.push({x:rnd()*640,y:rnd()*150,b:.25+rnd()*.6,p:rnd()*6.3,s:rnd()<.08?2:1});
 for(let x=0;x<640;){const w=6+Math.floor(rnd()*22),h=4+Math.floor(rnd()*(rnd()<.2?34:16));ruins.push({x,w,h,spire:rnd()<.25});x+=w+Math.floor(rnd()*10)}
 for(let i=0;i<110;i++)ash.push({x:rnd()*640,y:rnd()*270,v:3+rnd()*9,d:(rnd()-.4)*4,a:.15+rnd()*.5,ember:rnd()<.12,p:rnd()*6.3});
 let W=480,HORIZON=222;const H=270;
 /* the sky keeps square pixels: 270 rows, width follows the window's aspect */
 function fit(){W=Math.max(180,Math.min(640,Math.round(H*innerWidth/Math.max(1,innerHeight))));if(sky.width!==W){sky.width=W;sky.height=H}HORIZON=innerWidth<600?232:222}
 function prepareFortress(){const type=setting(2);if(fortressArt&&fortressType===type)return;fortressType=type;const c=document.createElement('canvas');c.width=220;c.height=110;const f=c.getContext('2d');f.imageSmoothingEnabled=false;
  try{R.drawFortress(f,'ally',setting(3),20,110-74,1,0,'move',0,type)}catch(e){}
  /* silhouette with a thin warm rim: darken everything drawn, keep only a hint of the top edge */
  f.globalCompositeOperation='source-atop';f.fillStyle='rgba(5,7,10,.86)';f.fillRect(0,0,220,110);f.globalCompositeOperation='source-over';fortressArt=c}
 function drawSky(now){const t=(now-t0)/1000;g.setTransform(1,0,0,1,0,0);g.imageSmoothingEnabled=false;
  const hz=HORIZON/H,sk=g.createLinearGradient(0,0,0,H);sk.addColorStop(0,'#020306');sk.addColorStop(hz*.72,'#07090d');sk.addColorStop(hz-.005,'#1a130d');sk.addColorStop(hz,'#0b0c0e');sk.addColorStop(1,'#040507');g.fillStyle=sk;g.fillRect(0,0,W,H);
  /* a dead sun under the horizon, breathing very slowly */
  const pulse=.55+.45*Math.sin(t*.35),sunX=W*.62,glow=g.createRadialGradient(sunX,HORIZON+8,4,sunX,HORIZON+8,170);glow.addColorStop(0,`rgba(214,140,70,${.34+.12*pulse})`);glow.addColorStop(.35,`rgba(140,70,40,${.14+.05*pulse})`);glow.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=glow;g.fillRect(0,40,W,H-40);
  for(const s of stars){const a=s.b*(.55+.45*Math.sin(t*.8+s.p));g.fillStyle=`rgba(210,214,224,${a*.8})`;if(s.x<W)g.fillRect(Math.round(s.x),Math.round(s.y*HORIZON/196),s.s,s.s)}
  /* slow search beam from the fortress */
  const fx=((t*5)%(W+140))-140,beam=Math.sin(t*.22)*.5-1.15;g.save();g.globalAlpha=.07+.03*pulse;g.fillStyle='#f3d7a0';g.beginPath();g.moveTo(fx+120,HORIZON-58);g.lineTo(fx+120+Math.cos(beam-.05)*420,HORIZON-58+Math.sin(beam-.05)*420);g.lineTo(fx+120+Math.cos(beam+.05)*420,HORIZON-58+Math.sin(beam+.05)*420);g.closePath();g.fill();g.restore();
  /* horizon line and ruins */
  g.fillStyle='#050608';for(const r of ruins){if(r.x>W)break;g.fillRect(r.x,HORIZON-r.h,r.w,r.h);if(r.spire)g.fillRect(r.x+Math.floor(r.w/2),HORIZON-r.h-8,1,8)}
  g.fillStyle=`rgba(242,193,120,${.35+.25*pulse})`;g.fillRect(0,HORIZON,W,1);g.fillStyle='#030405';g.fillRect(0,HORIZON+1,W,H);
  for(let y=HORIZON+4;y<H;y+=6){g.fillStyle=`rgba(60,48,36,${.25-(y-HORIZON)/200})`;g.fillRect(0,y,W,1)}
  /* the player's fortress crossing the horizon as a silhouette */
  if(fortressArt){g.drawImage(fortressArt,Math.round(fx),HORIZON-108);g.fillStyle=`rgba(242,193,120,${.5+.4*Math.sin(t*3)})`;g.fillRect(Math.round(fx)+118,HORIZON-60,2,2)}
  /* ash and embers */
  for(const p of ash){p.y-=p.v*.016;p.x+=(p.d+Math.sin(t*.5+p.p)*1.5)*.016;if(p.y<-4){p.y=H+4;p.x=Math.random()*W}if(p.x>W+4)p.x=-4;if(p.x<-4)p.x=W+4;
   g.fillStyle=p.ember?`rgba(255,170,90,${p.a*(.6+.4*Math.sin(t*2+p.p))})`:`rgba(170,160,150,${p.a*.6})`;g.fillRect(Math.round(p.x),Math.round(p.y),1,1)}}
 function frame(now){if(!open)return;drawSky(now);raf=requestAnimationFrame(frame)}
 const btn=(label,sub,onclick,extra={})=>{const b=element('button',{type:'button',onclick,...extra},label);if(sub)b.append(element('small',{textContent:sub}));return b};
 function summary(){const s=setting(0),cr=setting(1),c=core.titleContinueStage();return `作戦 ${String(c).padStart(2,'0')} ／ CR ${cr}${s>=100?' ／ 全作戦解放':''}`}
 function heading(){return [element('div',{className:'mark',textContent:'CHAOS HEAD — MOBILE FORTRESS SIEGE'}),element('h1',{innerHTML:'ASHEN <b>HORIZON</b>'}),element('div',{className:'ja',textContent:'灰燼の地平線'}),element('div',{className:'rule'})]}
 let pointerMoved=false;addEventListener('pointermove',e=>{if(e.movementX||e.movementY)pointerMoved=true},{passive:true});
 function renderMenu(){mode='menu';const cursor=core.titleCursor(),items=[['はじめから',core.titleHasProgress()?'前の進行は保管されます':'プロローグから'],['続きから',core.titleHasProgress()?summary():'記録がありません'],['設定','音・物語・保管した進行']];
  const menu=element('div',{className:'menu',role:'menu'},...items.map(([label,sub],i)=>{const b=btn(label,sub,()=>choose(core.titleSelect(i)),{role:'menuitem',disabled:!core.titleEnabled(i)});b.dataset.item=i;if(i===cursor)b.classList.add('cursor');b.onpointerenter=e=>{/* a pointer resting where the last click was must not move the default item (続きから) */if(!b.disabled&&(e.pointerType!=='mouse'||pointerMoved))setCursor(i)};return b}));
  stack.replaceChildren(...heading(),menu,element('div',{className:'press',textContent:'↑↓ で選び Enter で決定'}));
  menu.querySelector('.cursor')?.focus({preventScroll:true})}
 function setCursor(i){for(let k=0;k<3&&core.titleCursor()!==i;k++)core.titleMove(i>core.titleCursor()?1:-1);for(const b of stack.querySelectorAll('.menu button'))b.classList.toggle('cursor',+b.dataset.item===core.titleCursor())}
 function renderConfirm(){mode='confirm';const yes=btn('はじめから始める','',()=>choose(core.titleAnswer(1)),{className:'primary'}),no=btn('やめる','',()=>choose(core.titleAnswer(0)));
  stack.replaceChildren(...heading(),element('div',{className:'panel2',role:'alertdialog','aria-label':'はじめからの確認'},element('h2',{textContent:'新しい進行'}),element('p',{textContent:`今の進行（${summary()}）は、このブラウザの中に保管されます。設定からいつでも戻せます。はじめから始めますか？`}),element('div',{className:'row'},no,yes)));no.focus({preventScroll:true})}
 function renderSettings(){mode='settings';const story=$('storyMode'),prev=localStorage.getItem(PREV),at=+localStorage.getItem(PREV_AT)||0;
  const soundBtn=btn(sound.muted?'音 OFF':'音 ON','',()=>{$('sound').click();soundBtn.textContent=sound.muted?'音 OFF':'音 ON'}),storyBtn=btn(story.checked?'物語 ON':'物語 OFF','',()=>{story.checked=!story.checked;story.onchange?.();storyBtn.textContent=story.checked?'物語 ON':'物語 OFF'}),calm=btn(root.classList.contains('calm')?'タイトルの演出 短く':'タイトルの演出 通常','',()=>{const on=!root.classList.contains('calm');root.classList.toggle('calm',on);try{localStorage.setItem('chaoshead.title.calm',on?'1':'')}catch(e){}calm.textContent=on?'タイトルの演出 短く':'タイトルの演出 通常'});
  const rows=[element('h2',{textContent:'設定'}),element('div',{className:'row'},soundBtn,storyBtn),element('div',{className:'row'},calm)];
  if(prev)rows.push(element('p',{textContent:`保管した進行があります${at?'（'+new Date(at).toLocaleString('ja-JP')+'）':''}。戻すと今の進行と入れ替わります（どちらも消えません）。`}),element('div',{className:'row'},btn('保管した進行と入れ替える','',swapPrevious)));
  const back=btn('戻る','',()=>{core.titleOpen();renderMenu()},{className:'primary'});rows.push(element('div',{className:'row'},back));
  stack.replaceChildren(...heading(),element('div',{className:'panel2',role:'dialog','aria-label':'設定'},...rows));back.focus({preventScroll:true})}
 function voice(){if(voiced)return;voiced=true;try{sound.playEffect('base_engine',.6);sound.playBgm('human-ally','frontier')}catch(e){}}
 function choose(action){voice();
  if(action===ACTION.confirm)renderConfirm();else if(action===ACTION.cancel){core.titleOpen();renderMenu()}else if(action===ACTION.settings)renderSettings();
  else if(action===ACTION.continue){const stage=core.titleContinueStage();close();$('stage').value=stage;updateOperations();updateHangar()}
  else if(action===ACTION.startNew)newGame()}
 /* はじめから: keep the previous progress, write a fresh save, then the prologue (the story system plays it) and operation 01. */
 function newGame(){try{if(core.titleHasProgress()){const raw=localStorage.getItem(KEY);if(raw){localStorage.setItem(PREV,raw);localStorage.setItem(PREV_AT,String(Date.now()))}}}catch(e){say('前の進行を保管できませんでした。はじめからを中止します。',7000);return}
  core.newGame();saveLocal();storeTravel?.();close();icons?.clear?.();$('stage').value=1;opsPage=0;updateOperations();updateHangar();updateDeck();
  api.prologue(()=>start(false))}
 function swapPrevious(){try{const prev=localStorage.getItem(PREV),cur=localStorage.getItem(KEY);if(!prev)return;const bytes=Uint8Array.from(atob(prev),c=>c.charCodeAt(0));if(bytes.length!==core.saveBytes()){say('保管した進行の形が違うため戻せません（元のまま残しています）。',7000);return}
  const view=new Uint8Array(core.memory.buffer,core.saveAddress(),core.saveBytes()),keep=view.slice();view.set(bytes);if(!core.restoreSave()){view.set(keep);core.restoreSave();say('保管した進行が壊れているため戻せません（元のまま残しています）。',7000);return}
  if(cur){localStorage.setItem(PREV,cur);localStorage.setItem(PREV_AT,String(Date.now()))}saveLocal();core.navInitialize();storeTravel?.();icons?.clear?.();updateHangar();updateDeck();core.titleOpen();renderMenu()}catch(e){say('進行を入れ替えられませんでした。',7000)}}
 function onKey(e){if(!open)return;if(storyUI?.busy)return;const k=e.key;e.stopPropagation();
  if(mode==='menu'){if(k==='ArrowUp'||k==='ArrowDown'){core.titleMove(k==='ArrowUp'?-1:1);setCursor(core.titleCursor());stack.querySelector('.menu .cursor')?.focus({preventScroll:true});e.preventDefault()}else if(k==='Enter'||k===' '){if(document.activeElement?.closest?.('.menu'))return;choose(core.titleChoose());e.preventDefault()}}
  else if(k==='Escape'){mode==='confirm'?choose(core.titleAnswer(0)):(core.titleOpen(),renderMenu());e.preventDefault()}}
 function show(){if(!loaded)return;open=true;pointerMoved=false;core.titleOpen();prepareFortress();try{root.classList.toggle('calm',localStorage.getItem('chaoshead.title.calm')==='1')}catch(e){}
  root.hidden=false;fit();$('titleFoot').textContent=`v${(window.ChaosStoryRelease?.releasedThrough?'物語 作戦 01–'+String(window.ChaosStoryRelease.releasedThrough).padStart(2,'0')+' 公開 ・ ':'')}ローカルセーブ ・ 500 機体`.replace(/^v/,'');renderMenu();t0=performance.now();cancelAnimationFrame(raf);raf=requestAnimationFrame(frame)}
 function close(){open=false;cancelAnimationFrame(raf);root.hidden=true;window.scrollTo(0,0)}
 window.addEventListener('keydown',onKey,true);window.addEventListener('resize',()=>{if(open)fit()});
 root.addEventListener('pointerdown',voice);
 $('toTitle').onclick=e=>{e.preventDefault();if(running)return;show()};
 const api={show,close,get open(){return open},get mode(){return mode},
  /* The prologue is the story system's (scene 800). Story builds may replace this hook; it must call done() when finished. */
  prologue(done){if($('storyMode').checked&&storyReleased(1)&&window.ChaosStoryData?.scenes?.some?.(s=>s.id===800)!==false)storyUI.play(800,{replay:true,onDone:done});else done()},
  boot(){if(forced==='0'||(navigator.webdriver&&forced!=='1'))return;show()}};
 return api})();
