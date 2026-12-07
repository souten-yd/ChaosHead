const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox']});try{const page=await browser.newPage({viewport:{width:1280,height:900}}),errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto('file://'+root+'/story/index.html');await page.waitForFunction(()=>window.StoryLab);/* every character of the built cast (65 originals plus what the selected script adds) */const cast=JSON.parse(fs.readFileSync(root+'/story/characters.json','utf8'));assert.equal(await page.locator('#characters button').count(),cast.length);assert.equal(await page.locator('#stage option').count(),100);await page.selectOption('#faction','7');assert.equal(await page.locator('#characters button').count(),cast.filter(c=>c.faction===7).length);await page.selectOption('#direction','left');assert.match(await page.locator('#missing').innerText(),/未制作/);
const all=await page.evaluate(async()=>{const {core,data}=StoryLab;let count=0;const results=await Promise.all(Object.values(data.portraits).map(src=>new Promise(resolve=>{const image=new Image();image.onload=()=>resolve(image.naturalWidth===160&&image.naturalHeight===160);image.onerror=()=>resolve(false);image.src=src})));if(results.some(v=>!v))throw Error('Actual portrait decode failed');const prior=Array.from(new Uint8Array(core.memory.buffer,core.storySaveAddress(),core.storySaveBytes()));for(const scene of data.scenes){if(!core.storyStart(scene.id,1))throw Error('Scene start '+scene.id);for(let i=0;i<1000&&core.storyMetric(0);i++){core.storyNext();core.storyNext();}if(core.storyMetric(0))throw Error('Scene never ended');if(core.storyMetric(3)!==0)throw Error('Mouth not closed');count++;}const after=Array.from(new Uint8Array(core.memory.buffer,core.storySaveAddress(),core.storySaveBytes()));return {count,expected:data.scenes.length,replayUnchanged:JSON.stringify(prior)===JSON.stringify(after),portraits:results.length,allStagesAuthored:data.campaign.length===100&&data.campaign.every(s=>s.scriptStatus==='authored-unreviewed')}});assert.equal(all.count,all.expected);assert(all.replayUnchanged);/* the originals and the expansion characters have pictures; the script's pending characters do not */assert.equal(all.portraits,cast.filter(c=>c.portraitStatus!=='pending').length);
await page.locator('#opening').click();await page.waitForSelector('#storyDialog[open]');await page.waitForTimeout(200);assert(await page.locator('.story-text').innerText());await page.locator('[data-story="next"]').click();await page.locator('[data-story="log"]').click();assert(await page.locator('.story-log li').count()>0);await page.locator('[data-story="skip"]').click();await page.screenshot({path:root+'/story/evidence/lab.png',fullPage:true});
const toTravel=async()=>{for(let i=0;i<400;i++){const st=await page.evaluate(()=>({call:!!document.getElementById('titleCall')?.open,busy:!!ChaosGame.story.busy,card:!!document.getElementById('chapterCard')?.open,travel:!!document.getElementById('travelDialog')?.open}));if(st.travel)return;if(st.call)await page.locator('#titleCall').click();else if(st.busy)await page.keyboard.press('Enter');else if(st.card)await page.locator('#chapterCard').click();await page.waitForTimeout(100)}throw Error('travel never opened')};
await page.goto('file://'+root+'/game/index.html');await page.waitForFunction(()=>window.ChaosGame);const bytes=await page.evaluate(()=>Array.from(new Uint8Array(ChaosGame.core.memory.buffer,ChaosGame.core.saveAddress(),ChaosGame.core.saveBytes())));await page.locator('#start').click();/* a script with a title call opens on it and the prologue before the first chapter card */await toTravel();await page.locator('#travelDialog').getByText('中止',{exact:true}).click();assert.equal(await page.evaluate(()=>localStorage.getItem('chaoshead.travel.v1')),null);await page.locator('#start').click();await page.locator('#travelDialog').getByText('到着まで省略',{exact:true}).click();await page.waitForSelector('#storyDialog[open]');assert(await page.evaluate(()=>localStorage.getItem('chaoshead.travel.v1')));const time=await page.evaluate(()=>ChaosGame.metrics[4]);await page.waitForTimeout(200);assert.equal(await page.evaluate(()=>ChaosGame.metrics[4]),time);await page.keyboard.press('1');assert.equal(await page.evaluate(()=>ChaosGame.metrics[18]),0);await page.screenshot({path:root+'/story/evidence/game-dialogue.png',fullPage:true});for(let i=0;i<3;i++)await page.locator('[data-story="skip"]').click();await page.waitForFunction(()=>!ChaosGame.story.busy);assert.equal(await page.evaluate(()=>ChaosGame.core.storySeen(800)),1);assert.equal(await page.evaluate(()=>ChaosGame.core.storySeen(0)),1);const credits=await page.evaluate(()=>ChaosGame.setting(1));await page.locator('#retreat').click();await page.locator('#storyOpening').click();await page.locator('[data-story="skip"]').click();assert.equal(await page.evaluate(()=>ChaosGame.setting(1)),credits);assert.deepEqual(await page.evaluate(()=>Array.from(new Uint8Array(ChaosGame.core.memory.buffer,ChaosGame.core.saveAddress(),ChaosGame.core.saveBytes()))),bytes);
await page.reload();await page.waitForFunction(()=>window.ChaosGame);assert.equal(await page.evaluate(()=>ChaosGame.core.storySeen(800)),1);await page.evaluate(()=>localStorage.setItem('chaoshead.story.v1',btoa('bad')));await page.reload();await page.waitForFunction(()=>window.ChaosGame);assert(await page.evaluate(()=>localStorage.getItem('chaoshead.story.v1.original')));assert.equal(await page.evaluate(()=>ChaosGame.setting(1)),credits);
// Drive the normal result handler with the final-victory fixture. The C++ boss test covers the combat win condition.
// The final victory plays story only when stage 100 is released (story/release.json may hold chapters back).
const finalReleased=await page.evaluate(()=>!!ChaosGame.core.storyReleased(100));
if(all.allStagesAuthored&&finalReleased){
 await page.evaluate(()=>{
  const c=ChaosGame.core;
  new DataView(c.memory.buffer).setUint16(c.saveAddress()+6,100,true);
  c.chooseTech(c.setting(10,0));
  ChaosGame.start(false,100);
  if(ChaosGame.metrics[13]!==100)throw Error("Final stage did not start");
  ChaosGame.story.cancel();
  togglePause();
  ChaosGame.metrics[6]=1;
  result();
 });
 await page.waitForSelector('#storyDialog[open]');
 await page.locator('[data-story="skip"]').click();
 await page.waitForFunction(()=>ChaosGame.core.storySeen(796));
 // the cue table names faction/role (audio_cues.json); the default (v2) catalog maps it to its own track key
 assert.equal(await page.evaluate(()=>ChaosGame.sound.music?.dataset.key),await page.evaluate(()=>ChaosGame.sound.catalog.bgm.find(t=>t.faction==='human-ally'&&t.role==='frontier').key));
 assert.equal(await page.locator('#result').evaluate(el=>el.open),false);
 await page.locator('[data-story="skip"]').click();
 await page.waitForSelector('#result[open]');
 assert.equal(await page.evaluate(()=>ChaosGame.core.storySeen(798)),1);
 assert.equal(await page.locator('#resultTitle').innerText(),'最終作戦成功');
 assert(await page.locator('#nextStage').isDisabled());
 assert.equal(await page.evaluate(()=>ChaosGame.story.scene?.id??null),null);
 await page.locator('#backHangar').evaluate(button=>button.click());
 await page.locator('#storyEnding').click();
 for(let i=0;i<2;i++)await page.locator('[data-story="skip"]').click();
 assert.equal(await page.evaluate(()=>ChaosGame.story.busy),false);
}
await page.reload();
await page.waitForFunction(()=>window.ChaosGame);
// Seed the adjacent unlocked destination and drive the regular travel flow.
await page.evaluate(()=>{
 const c=ChaosGame.core;
 new DataView(c.memory.buffer).setUint16(c.saveAddress()+6,100,true);
 c.chooseTech(c.setting(10,0));
 if(!c.navBegin(31))throw Error('Could not seed Prisma departure');
 c.navSkip();
 c.navCancel();
});
await page.locator('#stage').evaluate(el=>{const option=el.querySelector('[value="41"]');option.disabled=false;el.value='41';});
await page.locator('#start').click();
await page.waitForFunction(()=>ChaosGame.story.scene?.id===805);
assert.equal(await page.evaluate(()=>ChaosGame.sound.music?.dataset.key),await page.evaluate(()=>ChaosGame.sound.catalog.bgm.find(t=>t.faction==='ally-orbit'&&t.role==='frontier').key));
const cruiseAge=await page.evaluate(()=>ChaosGame.core.navMetric(11));
await page.waitForTimeout(100);
assert.equal(await page.evaluate(()=>ChaosGame.core.navMetric(11)),cruiseAge);
assert.equal(await page.evaluate(()=>ChaosGame.core.navMetric(5)),31);
await page.locator('[data-story="skip"]').click();
await page.locator('#travelDialog').getByText('到着まで省略',{exact:true}).click();
await page.waitForFunction(()=>ChaosGame.core.navMetric(5)===41);
await page.waitForFunction(()=>[0,41].includes(ChaosGame.story.scene?.stage)&&ChaosGame.metrics[13]===41);
assert.deepEqual(errors,[]);const result={allSceneCursorPlayback:all.count,actualPortraitsDecoded:all.portraits,replayDoesNotMutateSave:true,battlePaused:true,inputIsolated:true,openingPersisted:true,corruptSidecarPreserved:true,combatSaveUnchanged:true,browserErrors:errors,transitPauseAndArrival:true,finalVictoryToEpilogue:all.allStagesAuthored&&finalReleased,fullCampaignAuthorshipComplete:all.allStagesAuthored,portraitAnimationAssetsComplete:false,hardwareTested:false};fs.writeFileSync(root+'/story/evidence/browser.json',JSON.stringify(result,null,2)+'\n');console.log(result);
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
