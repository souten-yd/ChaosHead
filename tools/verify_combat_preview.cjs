const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const root=path.resolve(__dirname,'..'),out=path.join(root,'preview/evidence');
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try {
 const page=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[],requests=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>requests.push(r.url()));
 await page.goto(pathToFileURL(path.join(root,'preview/index.html')).href);
 await page.waitForFunction(()=>document.getElementById('loading').textContent.includes((CombatLab.data.units.length*4)+'改造構成'),null,{timeout:30000});
 await page.click('#pause');
 assert.equal(await page.locator('#unit option').count(),await page.evaluate(()=>CombatLab.data.units.length));
 const matrix=await page.evaluate(()=>{
  const {data,drawUnit}=window.CombatLab,c=document.createElement('canvas');c.width=600;c.height=160;const g=c.getContext('2d');let renders=0,empty=0;const started=performance.now();
  for(const u of data.units){
   for(const a of Object.keys(data.attacks))for(let lv=0;lv<4;lv++)for(const phase of [.12,.45,.72,.95]){
    g.clearRect(0,0,600,160);drawUnit(g,u,250,45,1,phase*data.attacks[a].duration,'attack',a,lv,130);renders++;
   }
   for(const mode of ['idle','move','hit','death','victory'])for(let lv=0;lv<4;lv++){
    g.clearRect(0,0,600,160);drawUnit(g,u,250,45,1,.3,mode,u.primary,lv,130);renders++;
   }
   g.clearRect(0,0,600,160);drawUnit(g,u,250,45,1,0,'idle',u.primary,0,130);
   if(!g.getImageData(190,40,140,65).data.some((v,i)=>i%4===3&&v))empty++;
  }
  return {units:data.units.length,renders,empty,cpuMs:performance.now()-started};
 });
 assert.equal(matrix.empty,0);assert.equal(matrix.renders,matrix.units*132);
 // Verify every connection point is on an opaque pixel in the normalized source.
 const attachmentErrors=await page.evaluate(async()=>{
  const bad=[];for(const u of window.CombatLab.data.units){const im=new Image();im.src=u.sheet;await im.decode();const c=document.createElement('canvas');c.width=c.height=48;const g=c.getContext('2d');if(u.side==='enemy'){g.translate(48,0);g.scale(-1,1)}g.drawImage(im,0,0,48,48,0,0,48,48);const pixels=g.getImageData(0,0,48,48).data;for(const [name,[x,y]]of Object.entries(u.sockets))if(pixels[(y*48+x)*4+3]<200)bad.push(u.key+'/'+name)}return bad;
 });assert.deepEqual(attachmentErrors,[]);
 // Filters and organic-specific UI.
 for(const faction of ['wildlife','ally-prism','hybrid','enemy-null']){
  await page.selectOption('#faction',faction);
  const count=await page.evaluate(key=>CombatLab.data.units.filter(u=>u.faction===key).length,faction);
  assert.equal(await page.locator('#count').innerText(),'/ '+count);
 }
 await page.selectOption('#unit','200');assert.equal(await page.locator('#tech').isDisabled(),true);assert.match(await page.locator('#spec').innerText(),/原生生物/);
 await page.selectOption('#unit','0');assert.equal(await page.locator('#tech').isDisabled(),false);
 await page.selectOption('#faction','all');
 for(const side of ['ally','enemy']){
  await page.selectOption('#side',side);
  const count=await page.evaluate(which=>CombatLab.data.units.filter(u=>u.side===which).length,side);
  assert.equal(await page.locator('#count').innerText(),'/ '+count);
 }
 await page.selectOption('#side','all');
 await page.selectOption('#upgrade','3');
 for(const tech of ['prism','orbit','verdant']){await page.selectOption('#tech',tech);await page.evaluate(()=>window.CombatLab.seek(.8))}
 await page.selectOption('#attack','finisher');await page.click('[data-action=attack]');await page.evaluate(()=>window.CombatLab.seek(1.4));await page.screenshot({path:path.join(out,'combat-lab.png'),fullPage:true});
 await page.locator('#stage').screenshot({path:path.join(out,'attack-finisher.png')});
 await page.selectOption('#unit','237');await page.selectOption('#attack','special');await page.evaluate(()=>window.CombatLab.seek(1.15));await page.locator('#stage').screenshot({path:path.join(out,'organic-attack.png')});
 // Base equipment locks, both factions, all environments and upgraded attacks.
 for(const side of ['ally','enemy']){await page.selectOption('#baseSide',side);for(let lv=0;lv<5;lv++){await page.selectOption('#baseLevel',String(lv));const allowed=await page.locator('#baseAction option:enabled').evaluateAll(o=>o.map(v=>v.value));assert.equal(allowed.includes('main'),lv>=3);for(const act of allowed){await page.selectOption('#baseAction',act);await page.evaluate(()=>window.CombatLab.seek(1.6))}}}
 assert.equal(await page.locator('#baseType option').count(),10);
 const fortresses=await page.evaluate(()=>{
  const c=document.createElement('canvas');c.width=320;c.height=140;const g=c.getContext('2d');let count=0;
  for(let type=0;type<DATA.fortresses.length;type++)for(const side of ['ally','enemy'])for(let lv=0;lv<5;lv++)for(const act of BASE_ACTIONS[lv])for(const phase of [.12,.45,.78]){g.clearRect(0,0,320,140);drawFortress(g,side,lv,20,25,1,phase*3.2,act,phase,type);count++}
  return {types:DATA.fortresses.length,levels:5,renders:count};
 });
 for(let type=0;type<10;type++){await page.selectOption('#baseType',String(type));for(const lv of ['0','1','2','3','4']){await page.selectOption('#baseLevel',lv);const options=await page.locator('#baseAction option:enabled').evaluateAll(o=>o.map(v=>v.value));assert.equal(options.includes('blackhole'),lv==='4');for(const act of options){await page.selectOption('#baseAction',act);await page.evaluate(()=>window.CombatLab.seek(1.6))}}}
 await page.selectOption('#baseType','0');await page.selectOption('#baseSide','ally');await page.selectOption('#baseLevel','4');await page.selectOption('#baseAction','main');
 for(const environment of ['city','desert','snow','volcano']){await page.selectOption('#environment',environment);await page.evaluate(()=>window.CombatLab.seek(1.6));await page.locator('#baseStage').screenshot({path:path.join(out,'fortress-'+environment+'.png')})}
 for(const act of ['strongest','charged','blackhole']){await page.selectOption('#baseAction',act);await page.evaluate(t=>window.CombatLab.seek(t),act==='blackhole'?2.28:1.6);await page.locator('#baseStage').screenshot({path:path.join(out,'fortress-'+act+'.png')})}
 const fleetImage=await page.evaluate(()=>{document.getElementById('fortressFleet').open=true;drawFortressFleet(1.6);return document.getElementById('baseGallery').toDataURL()});fs.writeFileSync(path.join(out,'fortress-50-upgrades.png'),Buffer.from(fleetImage.split(',')[1],'base64'));
 await page.locator('#baseGallery').click({position:{x:20,y:30}});assert.equal(await page.locator('#baseLevel').inputValue(),'0');await page.evaluate(()=>document.getElementById('fortressFleet').open=false);
 // Single-step while paused.
 await page.click('#restart');const before=await page.evaluate(()=>window.CombatLab.time);await page.click('#step');const after=await page.evaluate(()=>window.CombatLab.time);assert(Math.abs(after-before-1/30)<1e-9);
 // Local CPU submission timings: fixed scene, no screenshot work inside samples.
 const perf=await page.evaluate(()=>{const sample=[];document.getElementById('stress').checked=true;for(let i=0;i<35;i++){const t=performance.now();window.CombatLab.seek(i/30+.8);if(i>=5)sample.push(performance.now()-t)}sample.sort((a,b)=>a-b);document.getElementById('stress').checked=false;return {allUnits:CombatLab.data.units.length,medianMs:sample[15],p95Ms:sample[28],samples:sample.length}});
 const parts=await page.evaluate(()=>window.CombatLab.exportParts());const dir=path.join(root,'assets/modular');fs.mkdirSync(dir,{recursive:true});
 for(const [name,atlas]of Object.entries(parts)){fs.writeFileSync(path.join(dir,name+'-parts.png'),Buffer.from(atlas.png.split(',')[1],'base64'));fs.writeFileSync(path.join(dir,name+'-parts.json'),JSON.stringify({cellFormat:'RGBA8888',transparent:true,entries:atlas.entries},null,2)+'\n')}
 // Narrow viewport still exposes every control without horizontal document scrolling.
 await page.setViewportSize({width:390,height:844});await page.evaluate(()=>window.CombatLab.render());assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await page.screenshot({path:path.join(out,'mobile.png')});
 assert.deepEqual(errors,[]);assert(!requests.some(url=>/^https?:/.test(url)));
 const result={matrix,fortresses,attachmentErrors:attachmentErrors.length,offline:true,browserErrors:errors,perf,parts:{weapons:parts.weapons.entries.length,bases:parts.bases.entries.length}};
 fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
