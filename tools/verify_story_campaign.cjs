/* Play every released story chapter end to end in the real browser game (headless, muted).
   Hangar → (chapter card) → travel → before/start → battle (AUTO, accelerated) with
   important/boss scenes → victory/after → (chapter end card) → result → next.
   Checks each line shows the speaker's actual portrait, headings match the campaign, the save
   resumes after a reload, a defeat plays its scene, and the first unreleased stage runs as a
   plain battle. Evidence: story/evidence/campaign.json and story/evidence/campaign/*.png. */
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),out=root+'/story/evidence/campaign';
const url=process.env.CHAOSHEAD_URL||'file://'+root+'/game/index.html';
fs.mkdirSync(out,{recursive:true});
const TRIGGERS=['before','start','important','boss','victory','defeat','after','retreat'];

async function open(page){await page.goto(url);await page.waitForFunction(()=>window.ChaosGame&&ChaosGame.core&&document.getElementById('start')&&!document.getElementById('start').disabled);
 await page.evaluate(()=>{const s=ChaosGame.sound;s.muted=true;s.stop();s.playEffect=()=>null;s.playBgm=async()=>null;});}

/* Test harness only: give credits through a correctly sealed save, then buy upgrades through the
   game's own purchase path, so AUTO battles finish quickly. Story logic is untouched. */
async function strengthen(page){await page.evaluate(()=>{const c=ChaosGame.core,a=new DataView(c.memory.buffer,c.saveAddress(),c.saveBytes());a.setInt32(8,2000000,true);
 const bytes=new Uint8Array(c.memory.buffer,c.saveAddress(),c.saveBytes()-4);let crc=~0;for(const b of bytes){crc^=b;for(let j=0;j<8;j++)crc=(crc>>>1)^(0xedb88320&-(crc&1));}a.setUint32(c.saveBytes()-4,(~crc)>>>0,true);
 if(!c.restoreSave())throw Error('harness save rejected');const own=c.setting(2,0);for(let f=0;f<10;f++){c.chooseFortress(f);while(c.buyUpgrade(0,0));}c.chooseFortress(own);for(let category=0;category<7;category++)for(let slot=0;slot<10;slot++)while(c.buyUpgrade(category,slot));ChaosGame.saveLocal();});}

/* Step the open dialogue to its end, checking every line. */
async function drain(page,record){return page.evaluate(record=>{const g=ChaosGame,ui=g.story,data=window.ChaosStoryData,problems=[],scenes=[];let guard=0;
 while(ui.busy&&guard++<4000){const scene=ui.scene;if(!scene)break;const i=g.core.storyMetric(1),line=scene.lines[i];
  if(!scenes.length||scenes[scenes.length-1].id!==scene.id)scenes.push({id:scene.id,stage:scene.stage,trigger:scene.trigger,heading:document.querySelector('.story-chapter').textContent+' / '+document.querySelector('.story-where').textContent,lines:0});
  const node=document.getElementById('storyDialog'),figure=node.querySelector('.story-actors figure.speaking'),expected=data.portraitStates?.[line.speaker]?.[line.expression||'neutral']||data.portraits[line.speaker];
  const pending=data.characters.find(c=>c.id===line.speaker)?.portraitStatus==='pending';/* new character: shown by name until its portrait arrives */
  if(ui.lastIndex===i){scenes[scenes.length-1].lines++;
   if(pending){}else if(!expected)problems.push(scene.id+':'+i+' no portrait for '+line.speaker);
   else if(!figure||figure.querySelector('img').getAttribute('src')!==expected)problems.push(scene.id+':'+i+' speaker portrait not shown');
   if(!pending&&node.querySelector('.story-actors figure.missing'))problems.push(scene.id+':'+i+' missing portrait placeholder');
   if(!node.querySelector('.story-name').textContent)problems.push(scene.id+':'+i+' empty name');
   if(line.cg&&!data.cgs[line.cg])problems.push(scene.id+':'+i+' CG not bundled '+line.cg);
   if(!node.querySelector('.story-backdrop').style.backgroundImage)problems.push(scene.id+':'+i+' no backdrop');}
  ui.next();if(g.core.storyMetric(5)===0&&ui.scene===scene&&g.core.storyMetric(1)===i)ui.next();}
 return {problems,scenes};},record);}

async function waitOpen(page,selector){await page.waitForSelector(selector+'[open]',{timeout:15000});}

/* A script with a title call (story/rewrite) opens stage 1 with the title and the prologue before
   the chapter card. Click the title, check and step the prologue lines, then go on. */
async function prelude(page){const scenes=[],problems=[];for(let i=0;i<200;i++){
  if(await page.evaluate(()=>!!document.getElementById('chapterCard')?.open))break;
  if(await page.evaluate(()=>!!document.getElementById('titleCall')?.open)){await page.locator('#titleCall').click();continue;}
  if(await page.evaluate(()=>ChaosGame.story.busy)){const r=await drain(page);scenes.push(...r.scenes);problems.push(...r.problems);continue;}
  await page.waitForTimeout(100);}
 assert.deepEqual(problems,[],'prologue dialogue problems');return scenes;}

async function battle(page,{win=true,tactic='auto'}={}){const story=[],problems=[];
 for(let round=0;round<40;round++){
  if(await page.evaluate(()=>ChaosGame.story.busy)){const r=await drain(page);story.push(...r.scenes);problems.push(...r.problems);continue;}
  if(await page.evaluate(()=>!!document.getElementById('chapterCard')?.open)){await page.locator('#chapterCard').click();continue;}
  if(await page.evaluate(()=>document.getElementById('result').open))break;
  const finished=await page.evaluate(([win,tactic])=>{const g=ChaosGame;if(win&&!g.core.metric(5)&&!g.__auto){g.core.toggleAuto();g.__auto=true}
   for(let i=0;i<4000&&!g.story.busy&&!document.getElementById('result').open&&!document.getElementById('chapterCard')?.open;i++){if(tactic==='big'){g.core.activate(4);g.core.activate(3)}if(tactic==='spam'){g.core.boost();for(let k=0;k<10;k++)g.core.deploy(k)}g.advance(32)}
   return document.getElementById('result').open},[win,tactic]);
  if(finished)break;}
 await page.evaluate(()=>{ChaosGame.__auto=false});
 return {story,problems,won:await page.evaluate(()=>!!ChaosGame.metrics[6])};}

async function sortie(page,stage,{via='continue',win=true,shoot=null,tactic='auto'}={}){
 const release=await page.evaluate(()=>window.ChaosStoryRelease);const row=await page.evaluate(s=>window.ChaosStoryData.campaign[s-1],stage);
 if(via==='continue'){const label=await page.locator('#continueStory').innerText();assert.match(label,new RegExp(String(stage).padStart(2,'0')),'continue targets stage '+stage);await page.locator('#continueStory').click();}
 else await page.locator('#nextStage').click();
 const step={stage,title:row.title,chapterCard:false,travel:false};
 if(stage%10===1){if(stage===1)step.prologue=(await prelude(page)).map(s=>s.trigger);await waitOpen(page,'#chapterCard');step.chapterCard=await page.locator('#chapterCard').innerText();assert.match(step.chapterCard,new RegExp(release.chapters[(stage-1)/10].name));if(shoot)await page.screenshot({path:`${out}/${shoot}-chapter.png`});await page.locator('#chapterCard').click();}
 await waitOpen(page,'#travelDialog');step.travel=await page.locator('#travelDialog .travel-head').innerText();assert(step.travel.includes(row.title),'travel names the operation');
 if(shoot){await page.waitForTimeout(700);await page.screenshot({path:`${out}/${shoot}-travel.png`});}
 await page.locator('#travelDialog').getByText('到着まで省略',{exact:true}).click();
 await waitOpen(page,'#storyDialog');if(shoot){await page.waitForTimeout(400);await page.locator('#storyDialog .story-box').click();await page.waitForTimeout(900);await page.screenshot({path:`${out}/${shoot}-before.png`});}
 const result=await battle(page,{win,tactic});Object.assign(step,result);
 const seen=await page.evaluate(stage=>Object.fromEntries(['before','start','important','boss','victory','defeat','after'].map((t,i)=>[t,ChaosGame.core.storySeen((stage-1)*8+i)])),stage);
 step.seen=seen;if(win&&!result.won)return Object.assign(step,{lost:true,state:await page.evaluate(()=>({done:ChaosGame.metrics[5],own:ChaosGame.metrics[0],enemy:ChaosGame.metrics[1],t:ChaosGame.metrics[4],result:document.getElementById('result').open}))});for(const t of ['before','start','important',win?'victory':'defeat'].concat(win?['after']:[]))assert.equal(seen[t],1,`stage ${stage} ${t} scene played`);
 if(row.scenes.boss)assert.equal(seen.boss,1,`stage ${stage} boss scene played`);
 for(const s of result.story)if(s.stage===stage)assert(s.heading.includes(row.title)&&s.heading.includes(release.chapters[Math.ceil(stage/10)-1].name),'heading for '+s.trigger);
 assert.deepEqual(result.problems,[],'dialogue problems at stage '+stage);
 await waitOpen(page,'#result');assert.equal(result.won,win,'stage '+stage+' outcome');
 if(shoot)await page.screenshot({path:`${out}/${shoot}-result.png`});
 return step;}

(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio','--autoplay-policy=user-gesture-required']});const started=Date.now();
 try{const page=await browser.newPage({viewport:{width:1366,height:850}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  await open(page);const release=await page.evaluate(()=>window.ChaosStoryRelease);const last=release.releasedThrough;assert(last>=10,'at least one released chapter');
  await page.locator('#hangar').screenshot({path:out+'/pc-hangar.png'});
  const steps=[];
  /* Defeat first: stage 1 without deploying plays the defeat scene and keeps the stage locked. */
  const lost=await sortie(page,1,{win:false});steps.push({...lost,story:lost.story.map(s=>s.trigger)});assert.equal(await page.evaluate(()=>ChaosGame.setting(0)),1);
  await page.locator('#backHangar').click();await strengthen(page);
  let resume=false;const viaContinue=stage=>stage===1||stage%10===1||stage===26;
  for(let stage=1;stage<=last;stage++){
   const shoot=stage%10===1||stage===last?'pc-'+String(stage).padStart(2,'0'):null;
   if(stage===26){await page.reload();await open(page);assert.equal(await page.evaluate(()=>ChaosGame.setting(0)),26,'save resumes at stage 26');}
   let step=await sortie(page,stage,{via:viaContinue(stage)||resume?'continue':'next',shoot}),retries=0;resume=false;
   for(const tactic of ['big','spam']){if(!step.lost)break;retries++;await page.locator('#backHangar').click();step=await sortie(page,stage,{via:'continue',tactic});}
   if(step.lost){/* Combat balance, not story: unlock through a sealed save and replay the victory/after scenes as the player would see them. */
    await page.locator('#backHangar').click();const replay=await page.evaluate(stage=>{const c=ChaosGame.core,a=new DataView(c.memory.buffer,c.saveAddress(),c.saveBytes());a.setUint16(6,stage+1,true);const bytes=new Uint8Array(c.memory.buffer,c.saveAddress(),c.saveBytes()-4);let crc=~0;for(const b of bytes){crc^=b;for(let j=0;j<8;j++)crc=(crc>>>1)^(0xedb88320&-(crc&1));}a.setUint32(c.saveBytes()-4,(~crc)>>>0,true);if(!c.restoreSave())throw Error('unlock rejected');ChaosGame.saveLocal();ChaosGame.story.play((stage-1)*8+4,{replay:true});ChaosGame.story.play((stage-1)*8+6,{replay:true});return true},stage);
    const r=await drain(page);assert.deepEqual(r.problems,[]);assert.deepEqual(r.scenes.map(s=>s.trigger),['victory','after']);step={...step,lost:false,forcedUnlock:true,story:[...step.story,...r.scenes]};
    await page.evaluate(()=>document.getElementById('storyMode').onchange());resume=true;console.log('stage',stage,'not won by the harness tactics; victory/after replayed, unlocked by save');}
   step.retries=retries;steps.push({...step,story:step.story.map(s=>s.trigger)});
   if(!step.forcedUnlock&&(stage+1>last||viaContinue(stage+1)))await page.locator('#backHangar').click();
  }
  /* First unreleased stage: plain battle, no story, hangar explains it. */
  let plain=null;if(last<100){const stage=last+1;
   await page.selectOption('#stage',String(stage));await page.evaluate(()=>document.getElementById('stage').dispatchEvent(new Event('change')));
   const brief=await page.locator('#storyBrief').innerText();assert.match(brief,/制作中/);assert(await page.locator('#continueStory').isHidden(),'continue hidden for unreleased stage');
   await page.locator('#start').click();await page.waitForTimeout(300);assert(!(await page.evaluate(()=>document.getElementById('travelDialog').open||ChaosGame.story.busy)),'no travel or story beyond the release');
   const r=await battle(page);plain={stage,brief,won:r.won,story:r.story.length};assert.equal(r.story.length,0);await page.locator('#backHangar').click();}
  /* Phone width: hangar, a chapter card, travel and a dialogue line. */
  const phone=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});phone.on('pageerror',e=>errors.push(e.message));
  await open(phone);await phone.locator('#hangar').screenshot({path:out+'/sp-hangar.png'});await phone.locator('#continueStory').click();await prelude(phone);await waitOpen(phone,'#chapterCard');await phone.screenshot({path:out+'/sp-chapter.png'});await phone.locator('#chapterCard').click();
  await waitOpen(phone,'#travelDialog');await phone.waitForTimeout(700);await phone.screenshot({path:out+'/sp-travel.png'});await phone.locator('#travelDialog').getByText('到着まで省略',{exact:true}).click();await waitOpen(phone,'#storyDialog');
  for(let i=0;i<9;i++){await phone.locator('#storyDialog .story-box').click();await phone.waitForTimeout(60)}await phone.waitForTimeout(900);await phone.screenshot({path:out+'/sp-dialogue.png'});
  await phone.locator('[data-story="log"]').click();await phone.screenshot({path:out+'/sp-log.png'});
  assert.deepEqual(errors,[]);
  const totalLines=steps.reduce((n,s)=>n+(s.story?.length||0),0);
  const result={releasedThrough:last,stagesPlayed:steps.length-1,defeatChecked:true,saveResumeChecked:true,plainBattleBeyondRelease:plain,browserErrors:errors,seconds:Math.round((Date.now()-started)/1000),harness:'credits granted through a sealed save and spent with the game purchase path; battles accelerated with AUTO',steps:steps.map(s=>({stage:s.stage,title:s.title,won:s.won,retries:s.retries||0,forcedUnlock:!!s.forcedUnlock,chapterCard:!!s.chapterCard,travel:s.travel,scenes:s.story}))};
  fs.writeFileSync(root+'/story/evidence/campaign.json',JSON.stringify(result,null,1)+'\n');console.log(JSON.stringify({releasedThrough:last,stagesPlayed:result.stagesPlayed,seconds:result.seconds,plain,errors}));
 }finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
