/* Motion check for the travel screen (browser game, headless, muted).
   Drives the game's own requestAnimationFrame loop with chosen frame intervals (steady 60 fps,
   30 fps, random jitter, a background-tab gap) and records what the navigation screen draws
   each frame: carrier on the star map, shuttle, mobile base, star field, road marks, progress
   bar and the animation clock. Within one scene every one of them must move one way only
   (no going back, no shaking) and must not teleport.
   The carrier keeps its place while the shuttle boards (no cut back to the left), and the bubble
   frames of its sheet are only an overlay at the moment of the jump (no blinking).
   Journeys: same planet (the opening: stage 1 → 1), planet to planet in one system (40 → 41),
   star to star with a jump (20 → 21).
   The opening dialogue (scene 800) is checked too: the portraits must not grow and shrink from line
   to line (the speaker is shown by light only).
   Usage: NODE_PATH=<playwright node_modules> node tools/verify_motion.cjs [--record-only] [--label before|after]
   Evidence: story/evidence/motion/<label>.json and frame strips story/evidence/motion/<label>-*.png */
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),out=root+'/story/evidence/motion';
const url=process.env.CHAOSHEAD_URL||'file://'+root+'/game/index.html';
const args=process.argv.slice(2),recordOnly=args.includes('--record-only'),label=args.includes('--label')?args[args.indexOf('--label')+1]:'after';
const frames=!args.includes('--no-frames');
fs.mkdirSync(out,{recursive:true});

const JOURNEYS=[{name:'opening-ground',from:1,to:1},{name:'planet-cruise',from:40,to:41},{name:'star-jump',from:20,to:21}];
/* Frame intervals in ms. "gap" stands for a hidden tab: the browser stops animation frames for 5 s. */
function schedule(kind,seed=7){let s=seed;const rnd=()=>{s=(s*1103515245+12345)&0x7fffffff;return s/0x7fffffff};
 return i=>kind==='steady'?16.67:kind==='slow'?33.3:kind==='jitter'?8+rnd()*112:kind==='gap'?(i===40?5000:16.67):16.67;}
const PROFILES=['steady','slow','jitter','gap'];

async function open(page){
 await page.addInitScript(()=>{const q=[];window.__raf=q;window.requestAnimationFrame=cb=>{q.push(cb);return q.length};window.__step=now=>{const run=q.splice(0);for(const cb of run)cb(now)};});
 await page.goto(url);await page.waitForFunction(()=>window.ChaosGame&&ChaosGame.core&&document.getElementById('start')&&!document.getElementById('start').disabled);
 await page.evaluate(()=>{const s=ChaosGame.sound;s.muted=true;s.stop();s.playEffect=()=>null;s.playBgm=async()=>null;
  /* Harness only: unlock every stage through a correctly sealed save. */
  const crc=bytes=>{let c=~0;for(const b of bytes){c^=b;for(let j=0;j<8;j++)c=(c>>>1)^(0xedb88320&-(c&1));}return (~c)>>>0};
  const c=ChaosGame.core,a=new DataView(c.memory.buffer,c.saveAddress(),c.saveBytes());a.setUint16(6,100,true);a.setUint32(c.saveBytes()-4,crc(new Uint8Array(c.memory.buffer,c.saveAddress(),c.saveBytes()-4)),true);if(!c.restoreSave())throw Error('harness save rejected');
  window.__setStage=stage=>{const n=new DataView(c.memory.buffer,c.navSaveAddress(),c.navSaveBytes());c.navInitialize();n.setUint16(6,stage,true);n.setUint32(c.navSaveBytes()-4,crc(new Uint8Array(c.memory.buffer,c.navSaveAddress(),c.navSaveBytes()-4)),true);if(!c.navRestore()||c.navMetric(5)!==stage)throw Error('harness nav save rejected')};
  /* Watch what the navigation screen draws (calls are passed through unchanged). */
  const P=ChaosNavigationUI.prototype,draw=P.draw,sprite=P.sprite;window.__rec=null;
  P.sprite=function(key,x,y,frame,scale){if(window.__rec)window.__rec.sprites.push({key,x,y,frame});return sprite.apply(this,arguments)};
  P.draw=function(){if(!this.__hooked){this.__hooked=true;window.__nav=this;const base=this.drawBase;if(base)this.drawBase=(g,x,t,type)=>{if(window.__rec)window.__rec.base={x,t};return base(g,x,t,type)};
    const ctx=this.ctx,fr=ctx.fillRect.bind(ctx),mt=ctx.moveTo.bind(ctx);
    ctx.fillRect=(x,y,w,h)=>{const r=window.__rec;if(r){if(y===0&&h===1&&r.star==null)r.star=x;if(x===10&&y===231&&h===3)r.bar=w;}return fr(x,y,w,h)};
    ctx.moveTo=(x,y)=>{const r=window.__rec;if(r&&y===155&&r.road==null)r.road=x;return mt(x,y)};}
   return draw.apply(this,arguments)};});}

async function run(page,journey,profile,keepFrames){
 return page.evaluate(([journey,profile,keepFrames,src])=>{const schedule=eval('('+src+')')(profile);const c=ChaosGame.core,dialog=document.getElementById('travelDialog');
  if(dialog.open)dialog.close();window.__setStage(journey.from);if(!c.navBegin(journey.to))throw Error('navBegin '+journey.to);dialog.showModal();
  let now=performance.now()+1000;window.__step(now);const rows=[],pictures=[];let i=0,shot=0;
  while(c.navMetric(0)&&i<3000){const dt=schedule(i);now+=dt;window.__rec={sprites:[]};window.__step(now);const r=window.__rec;window.__rec=null;
   if(!c.navMetric(0)&&!c.navMetric(14))break;
   rows.push({i,dt:Math.round(dt*100)/100,phase:c.navMetric(1),leg:c.navMetric(12),p:c.navMetric(2),age:c.navMetric(11),
    ship:r.sprites.find(s=>s.key==='interstellar')||null,overlay:r.sprites.filter(s=>s.key==='interstellar').length>1,shuttle:r.sprites.find(s=>s.key==='shuttle')||null,
    frame:r.sprites.find(s=>s.key==='shuttle')?.frame??null,base:r.base||null,star:r.star??null,road:r.road??null,bar:r.bar??null});
   if(keepFrames&&now-shot>=100){shot=now;pictures.push(window.__nav.canvas.toDataURL('image/png'))}
   i++;}
  if(dialog.open)dialog.close();c.navCancel();
  return {rows,pictures};},[journey,profile,keepFrames,schedule.toString().replace(/^function schedule\(kind,seed=7\)/,'function(kind,seed=7)')]);}

/* Opening dialogue: sample both portraits while each line's transition runs. */
async function openingPortraits(page){
 return page.evaluate(async()=>{const ui=ChaosGame.story,rows=[];for(const d of document.querySelectorAll('dialog[open]'))d.close();ui.play(800,{replay:true});
  for(let line=0;line<12&&ui.scene;line++){const t0=performance.now();while(performance.now()-t0<450){const f=[...document.querySelectorAll('#storyDialog .story-actors figure')].map(n=>{const r=n.getBoundingClientRect();return {w:r.width,h:r.height,x:r.x,y:r.y,shown:!n.classList.contains('empty')&&r.width>0}});rows.push({line,t:Math.round(performance.now()-t0),f});await new Promise(r=>setTimeout(r,30));}
   const i=ChaosGame.core.storyMetric(1);ui.next();if(ui.scene&&ChaosGame.core.storyMetric(1)===i)ui.next();}
  ui.cancel();return rows;});}

/* Which picture is on screen. Changing scene is a cut; inside one scene things must move one way. */
const SCENE={1:'ground',10:'ground',11:'ground',2:'ascent',9:'ascent',3:'space',8:'space',4:'space',5:'space',6:'space',7:'space'};
const wrap=(d,m)=>((d%m)+m+m/2)%m-m/2;
function analyse(rows,journey){const issues=[];const add=(kind,row,detail)=>issues.push({kind,frame:row.i,phase:row.phase,detail});
 /* The carrier picture itself is never swapped for the bubble frames (3/4: blinks); the jump light is an overlay, once per jump. */
 let flashes=0;for(let k=0;k<rows.length;k++){const r=rows[k];if(r.ship&&(r.ship.frame===3||r.ship.frame===4))add('carrier-bubble-frame',r,'frame '+r.ship.frame);
  if(r.overlay&&r.phase!==6)add('glow-outside-jump',r,'');if(r.overlay&&!rows[k-1]?.overlay)flashes++;}
 if(flashes>1)add('glow-blinks',rows[rows.length-1],flashes+' separate flashes');
 for(let k=1;k<rows.length;k++){const a=rows[k-1],b=rows[k],same=SCENE[a.phase]===SCENE[b.phase];
  if(a.bar!=null&&b.bar!=null&&b.bar<a.bar-0.01)add('progress-bar-back',b,`${a.bar.toFixed(1)} → ${b.bar.toFixed(1)}`);
  if(a.base&&b.base&&b.base.t<a.base.t-1e-6)add('base-clock-back',b,`${a.base.t} → ${b.base.t}`);
  if(a.frame!=null&&b.frame!=null&&same&&(((b.frame-a.frame)%8)+8)%8>4)add('sprite-frame-back',b,`${a.frame} → ${b.frame}`);
  if(!same)continue;
  if(a.ship&&b.ship){const d=Math.hypot(b.ship.x-a.ship.x,b.ship.y-a.ship.y),ref=Math.hypot(...(journey.dir||[1,0]));const along=((b.ship.x-a.ship.x)*journey.dir[0]+(b.ship.y-a.ship.y)*journey.dir[1])/ref;
   if(along<-0.01)add('carrier-back',b,`moved ${along.toFixed(1)} px against the route`);else if(d>Math.max(8,b.dt*0.25))add('carrier-teleport',b,`${d.toFixed(1)} px in ${b.dt} ms`);}
  if(a.shuttle&&b.shuttle&&a.phase===b.phase){const dx=b.shuttle.x-a.shuttle.x,dy=b.shuttle.y-a.shuttle.y,want={2:[0,-1],9:[0,1],3:[0,-1],8:[0,1],10:[0,1]}[b.phase];
   if(want&&dx*want[0]+dy*want[1]<-0.01)add('shuttle-back',b,`(${dx.toFixed(1)},${dy.toFixed(1)})`);}
  if(a.base&&b.base){if(b.base.x<a.base.x-0.01)add('base-back',b,`${a.base.x.toFixed(1)} → ${b.base.x.toFixed(1)}`);else if(b.base.x-a.base.x>Math.max(6,b.dt*0.2))add('base-teleport',b,`${(b.base.x-a.base.x).toFixed(1)} px in ${b.dt} ms`);}
  if(a.star!=null&&b.star!=null){const d=wrap(b.star-a.star,320);if(d>0.01)add('stars-back',b,`+${d.toFixed(1)} px`);}
  if(a.road!=null&&b.road!=null){const d=wrap(b.road-a.road,360);if(d>0.01)add('road-back',b,`+${d.toFixed(1)} px`);else if(d<-Math.max(10,b.dt*0.3))add('road-teleport',b,`${d.toFixed(1)} px in ${b.dt} ms`);}}
 const summary={};for(const x of issues)summary[x.kind]=(summary[x.kind]||0)+1;return {summary,issues:issues.slice(0,40)};}

async function strip(page,pictures,file){if(!pictures.length)return;
 await page.evaluate(()=>{for(const d of document.querySelectorAll('dialog[open]'))d.close()});
 await page.evaluate(async([pictures])=>{const cols=8,w=320,h=240,s=0.5,rowsN=Math.ceil(pictures.length/cols);const cv=document.createElement('canvas');cv.width=cols*w*s;cv.height=rowsN*h*s;cv.id='__strip';const g=cv.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,cv.width,cv.height);
  for(let k=0;k<pictures.length;k++){const im=new Image();im.src=pictures[k];await im.decode();g.drawImage(im,(k%cols)*w*s,Math.floor(k/cols)*h*s,w*s,h*s);g.fillStyle='#ff0';g.font='10px sans-serif';g.fillText(String(k*100)+'ms',(k%cols)*w*s+3,Math.floor(k/cols)*h*s+10)}
  window.__stripData=cv.toDataURL('image/png')},[pictures]);
 const data=await page.evaluate(()=>window.__stripData);fs.writeFileSync(file,Buffer.from(data.split(',')[1],'base64'));}

(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio','--autoplay-policy=user-gesture-required']});let failed=0;
 try{const page=await browser.newPage({viewport:{width:1000,height:800}}),errors=[];page.on('pageerror',e=>errors.push(e.message));await open(page);
  const stars=await page.evaluate(()=>window.ChaosStoryData.navigation.stars),planets=await page.evaluate(()=>window.ChaosStoryData.navigation.planets),chapterPlanets=await page.evaluate(()=>window.ChaosStoryData.navigation.chapterPlanets);
  const report={label,url:url.startsWith('file:')?'game/index.html':url,journeys:{}};
  for(const j of JOURNEYS){const a=stars[planets[chapterPlanets[Math.floor((j.from-1)/10)]].star],b=stars[planets[chapterPlanets[Math.floor((j.to-1)/10)]].star];j.dir=[b.x-a.x,b.y-a.y];if(!j.dir[0]&&!j.dir[1])j.dir=[1,0];
   report.journeys[j.name]={};
   for(const profile of PROFILES){const keep=frames&&profile==='steady';const {rows,pictures}=await run(page,j,profile,keep);const result=analyse(rows,j);
    report.journeys[j.name][profile]={frames:rows.length,phases:[...new Set(rows.map(r=>r.phase))],...result};
    if(keep){fs.writeFileSync(`${out}/${label}-${j.name}-trace.json`,JSON.stringify(rows));await strip(page,pictures,`${out}/${label}-${j.name}.png`);}
    const n=Object.values(result.summary).reduce((s,x)=>s+x,0);if(n)failed++;
    console.log(`${j.name.padEnd(15)} ${profile.padEnd(7)} frames ${String(rows.length).padStart(4)}  ${n?'NG '+JSON.stringify(result.summary):'OK'}`);}}
  const portraits=await openingPortraits(page),moved=[];for(const side of [0,1]){const shown=portraits.filter(r=>r.f[side].shown);if(!shown.length)continue;
   const w=shown.map(r=>r.f[side].w),x=shown.map(r=>r.f[side].x),y=shown.map(r=>r.f[side].y+r.f[side].h);const span=a=>Math.max(...a)-Math.min(...a);
   if(span(w)>1||span(x)>1||span(y)>1)moved.push({side,width:span(w),x:span(x),bottom:span(y)});}
  report.opening={samples:portraits.length,lines:new Set(portraits.map(r=>r.line)).size,portraitMoves:moved};if(moved.length)failed++;
  console.log(`opening dialog  portraits ${portraits.length} samples  ${moved.length?'NG '+JSON.stringify(moved):'OK (no zooming in and out)'}`);
  report.errors=errors;fs.writeFileSync(`${out}/${label}.json`,JSON.stringify(report,null,1));
  if(errors.length){console.log('page errors',errors);failed++;}
 }finally{await browser.close();}
 if(failed&&!recordOnly){console.log('motion check failed ('+failed+')');process.exit(1)}console.log(failed?'motion recorded with problems (record only)':'motion check passed');})().catch(e=>{console.error(e);process.exit(1)});
