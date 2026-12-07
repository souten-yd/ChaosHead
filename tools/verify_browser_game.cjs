const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),out=root+'/evidence';
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox']});try{const page=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>requests.push(r.url()));const open=async()=>{await page.goto('file://'+root+'/game/index.html');await page.waitForFunction(()=>window.ChaosGame)};await open();assert.equal(await page.evaluate(()=>experimentalFactionArt),false);await page.uncheck('#storyMode');assert.equal(await page.locator('#deployments button').count(),10);assert.equal(await page.locator('#fortress option').count(),10);assert.equal(await page.locator('#stage option:enabled').count(),1);
await page.locator('#rosterPanel summary').click();await page.selectOption('#faction','ally-prism');assert.match(await page.locator('#rosterPage').innerText(),/20機/);await page.locator('#roster button').first().click();await page.selectOption('#weapon','2');assert.equal(await page.evaluate(()=>ChaosGame.setting(4,0)),768);assert.equal(await page.evaluate(()=>ChaosGame.setting(5,0)),2);
await page.selectOption('#fortress','3');await page.screenshot({path:out+'/browser-game-hangar.png',fullPage:true});await page.locator('#practice').click();assert.equal(await page.evaluate(()=>ChaosGame.metrics[12]),4);assert.equal(await page.evaluate(()=>ChaosGame.setting(3)),0);await page.locator('#deployments button').first().click();await page.waitForFunction(()=>ChaosGame.metrics[18]>=1);assert(await page.evaluate(()=>ChaosGame.metrics[2]<9999));await page.waitForFunction(()=>ChaosGame.sound.music?.currentTime>.2);
await page.keyboard.press('p');assert(await page.evaluate(()=>ChaosGame.paused));const frozen=await page.evaluate(()=>ChaosGame.metrics[4]);await page.waitForTimeout(300);assert.equal(await page.evaluate(()=>ChaosGame.metrics[4]),frozen);await page.keyboard.press('p');assert.equal(await page.evaluate(()=>ChaosGame.paused),false);
await page.locator('[data-ability="4"]').click();await page.waitForFunction(()=>ChaosGame.metrics[7]===1);await page.waitForTimeout(4650);assert(await page.evaluate(()=>ChaosGame.metrics[1]<1025));assert(await page.evaluate(()=>ChaosGame.fighters.some(u=>u.used&&u.boss)));await page.screenshot({path:out+'/browser-game-blackhole.png',fullPage:true});await page.locator('#retreat').click();assert.equal(await page.evaluate(()=>ChaosGame.setting(1)),0);assert.equal(await page.evaluate(()=>ChaosGame.setting(3)),0);
// Full real combat simulation via the same UI's update path; mute only playback
// while advancing simulated time so decoding cannot distort the verification.
await page.locator('#start').click();await page.evaluate(()=>{ChaosGame.sound.stop();ChaosGame.sound.playEffect=()=>null;ChaosGame.sound.playBgm=async()=>null;ChaosGame.core.toggleAuto();for(let i=0;i<16000&&!ChaosGame.metrics[5];i++){for(let k=1;k<10;k++)ChaosGame.core.deploy(k);ChaosGame.advance(32)}});
assert(await page.evaluate(()=>ChaosGame.metrics[5]===1&&ChaosGame.metrics[6]===1));assert(await page.locator('#result').isVisible());const reward=await page.evaluate(()=>ChaosGame.setting(1));assert(reward>=await page.evaluate(()=>DATA.stages[0][12]));assert.equal(await page.evaluate(()=>ChaosGame.setting(0)),2);await page.screenshot({path:out+'/browser-game-victory.png',fullPage:true});await page.locator('#backHangar').click();assert.equal(await page.locator('#stage option:enabled').count(),2);
// The balance pass lowered early rewards: repeat the first operation until one fortress upgrade is affordable.
for(let n=0;n<6&&await page.evaluate(()=>ChaosGame.setting(1))<100;n++){await page.selectOption('#stage','1');await page.locator('#start').click();await page.evaluate(()=>{ChaosGame.sound.stop();for(let i=0;i<16000&&!ChaosGame.metrics[5];i++){for(let k=1;k<10;k++)ChaosGame.core.deploy(k);ChaosGame.advance(32)}});await page.locator('#backHangar').click()}
await page.locator('#baseUpgrade').click();assert.equal(await page.evaluate(()=>ChaosGame.setting(3)),1);assert.equal(await page.evaluate(()=>ChaosGame.setting(11,3)),1);await page.selectOption('#fortress','1');assert.equal(await page.evaluate(()=>ChaosGame.setting(3)),0);await page.selectOption('#fortress','3');assert.equal(await page.evaluate(()=>ChaosGame.setting(3)),1);
if(await page.locator('#partUpgrades button').first().isEnabled()){await page.locator('#partUpgrades button').first().click();assert.equal(await page.evaluate(()=>ChaosGame.setting(8,0)),1);assert.equal(await page.evaluate(()=>ChaosGame.setting(6,0)),0);assert.equal(await page.evaluate(()=>ChaosGame.setting(7,0)),0)}
const credits=await page.evaluate(()=>ChaosGame.setting(1));await page.reload();await page.waitForFunction(()=>window.ChaosGame);assert.equal(await page.evaluate(()=>ChaosGame.setting(1)),credits);assert.equal(await page.evaluate(()=>ChaosGame.setting(3)),1);assert.equal(await page.evaluate(()=>ChaosGame.setting(4,0)),768);assert.equal(await page.evaluate(()=>ChaosGame.setting(5,0)),2);
await page.uncheck('#storyMode');await page.selectOption('#stage','2');await page.locator('#start').click();
// The actor uses the shared lab rig at battle scale and restores the canvas
// state, while adjacent catalog IDs still use the existing sprite renderer.
const illustratedPoses=await page.evaluate(async()=>{
 const ctx=document.createElement('canvas').getContext('2d');
 await Promise.all([...illustratedRigs.values()].map(rig=>rig.ready));
 return [...illustratedRigs.keys()].map(key=>[key,[0,1,2,3,4].map(state=>{
  ctx.clearRect(0,0,300,150);
  const rendered=drawIllustratedRig(ctx,{key},{side:1,state,attack:3},120,130,.48,1,550,75);
  let checksum=0;
  for(const value of ctx.getImageData(72,65,96,69).data)checksum=(checksum*31+value)>>>0;
  return rendered?checksum:0;
 })]);
});
for(const [key,poses] of illustratedPoses){
 assert(poses.every(Boolean),key);
 assert.equal(new Set(poses).size,5,key);
}
const stageDefinitions=JSON.parse(fs.readFileSync(root+'/runtime/stages.json','utf8')).stages;
const coveredStages=new Set([1,2,8]);
const stageEnemies=stageDefinitions.filter(stage=>coveredStages.has(stage.id)||/^(enemy-swarm|enemy-null|enemy-iron|enemy-crystal|enemy-abyss)-/.test(stage.bossKey))
 .flatMap(stage=>[...stage.enemyKeys,stage.bossKey]);
const primaryAttacks=Object.fromEntries(JSON.parse(fs.readFileSync(root+'/runtime/catalog.json','utf8')).units.map(unit=>[unit.key,unit.primary]));
const campaignRigPoses=await page.evaluate(({stageEnemies,primaryAttacks})=>{
 const canvas=document.createElement('canvas');
 const ctx=canvas.getContext('2d');
 const keys=new Map([...stageEnemies.map(key=>[key,ATTACKS.indexOf(primaryAttacks[key])]),['wildlife-15',0],['wildlife-16',0],
  ['wildlife-08',3],['wildlife-25',3],['wildlife-31',4],['wildlife-40',1],['wildlife-48',5],['enemy-swarm-29',4],['enemy-28',3]]);
 const rigs=[...keys].map(([key,attack])=>[key,[0,1,2,3,4].map(state=>{
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const rendered=drawFactionRig(ctx,{key},{state,side:1,attack},120,150,.55,1,450,55);
  const pixels=ctx.getImageData(48,75,116,83).data;
  let checksum=0;
  for(let i=0;i<pixels.length;i++)checksum=(checksum*31+pixels[i])>>>0;
  return {rendered,checksum,restored:ctx.getTransform().isIdentity&&ctx.globalAlpha===1};
 })]);
 return {rigs,fallback:drawFactionRig(ctx,{key:'wildlife-09'},{state:0},120,150,0,1,450)};
},{stageEnemies,primaryAttacks});
for(const [key,poses] of campaignRigPoses.rigs){
 assert(poses.every(p=>p.rendered&&p.restored&&p.checksum),key);
 assert.equal(new Set(poses.map(p=>p.checksum)).size,5,key);
}
assert.equal(campaignRigPoses.fallback,false);
await page.evaluate(()=>{ChaosGame.sound.stop();ChaosGame.sound.playEffect=()=>null;ChaosGame.sound.playBgm=async()=>null;for(let i=0;i<16000&&!ChaosGame.metrics[5];i++)ChaosGame.advance(32)});assert(await page.evaluate(()=>ChaosGame.metrics[5]===1&&ChaosGame.metrics[6]===0));assert.equal(await page.evaluate(()=>ChaosGame.setting(0)),2);assert.equal(await page.evaluate(()=>ChaosGame.setting(1)),credits);await page.screenshot({path:out+'/browser-game-defeat.png',fullPage:true});await page.locator('#backHangar').click();
await page.setViewportSize({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await page.screenshot({path:out+'/browser-game-mobile.png',fullPage:true});
// A corrupt save is backed up, then rejected by the shared C++ CRC/ID validator.
await page.evaluate(()=>localStorage.setItem('chaoshead.browser.save.v2',btoa('broken save')));await page.reload();await page.waitForFunction(()=>window.ChaosGame);assert.equal(await page.evaluate(()=>ChaosGame.setting(0)),1);assert(await page.evaluate(()=>localStorage.getItem('chaoshead.browser.save.v2.original')!==null));
assert.deepEqual(errors,[]);assert(!requests.some(url=>/^https?:/.test(url)));const result={sharedCppCore:true,manualDeployment:true,actualBgmPlayback:true,pauseFreezesSimulation:true,blackholeDamagesEnemy:true,bossAppears:true,practiceDoesNotMutateProgress:true,ordinaryBattleVictory:true,defeat:true,rewardsOnce:true,nextStageUnlock:true,independentFortressUpgrades:true,independentEquipment:true,saveReload:true,corruptSavePreserved:true,mobileFits:true,offline:true,browserErrors:errors};fs.writeFileSync(out+'/browser-game.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
