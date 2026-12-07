/* デザインの見比べ用のスクリーンショットを撮る（evidence/design/<label>-<pc|sp>-<画面>.png）。
   目的: 見た目を変える前後で、同じ画面・同じ寸法の絵を並べて、崩れ・はみ出し・重なりを目で確かめる。
   使い方: node tools/shoot_design.cjs <label> [出力先]。音は鳴らさない。戦闘は演習（作戦 5）を決まった時刻まで進めた絵。 */
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),label=process.argv[2]||'after',out=path.resolve(process.argv[3]||root+'/evidence/design');fs.mkdirSync(out,{recursive:true});
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio']});try{
 for(const [name,context] of [['pc',{viewport:{width:1440,height:900}}],['sp',{viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true}]]){
  const ctx=await browser.newContext(context),page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
  const shot=(scene,opt={})=>page.screenshot({path:`${out}/${label}-${name}-${scene}.png`,...opt});
  const quiet=()=>page.evaluate(()=>{ChaosGame.sound.muted=true;ChaosGame.sound.stop();ChaosGame.sound.playEffect=()=>{};ChaosGame.sound.playBgm=()=>{};ChaosGame.sound.playScene=()=>{}});
  const save=()=>page.evaluate(()=>{const c=ChaosGame.core,a=new DataView(c.memory.buffer,c.saveAddress(),c.saveBytes());a.setUint16(6,12,true);a.setInt32(8,777,true);const bytes=new Uint8Array(c.memory.buffer,c.saveAddress(),c.saveBytes()-4);let crc=~0;for(const b of bytes){crc^=b;for(let j=0;j<8;j++)crc=(crc>>>1)^(0xedb88320&-(crc&1));}a.setUint32(c.saveBytes()-4,(~crc)>>>0,true);if(!c.restoreSave())throw Error('save rejected');ChaosGame.saveLocal()});
  await page.goto('file://'+root+'/game/index.html');await page.waitForFunction(()=>window.ChaosGame);await quiet();await save();
  await page.goto('file://'+root+'/game/index.html?title=1');await page.waitForFunction(()=>window.ChaosGame&&ChaosGame.title.open);await quiet();await page.waitForTimeout(4200);await shot('title');
  await page.locator('#title .menu button').first().click();await page.waitForTimeout(300);await shot('title-confirm');await page.keyboard.press('Escape');
  await page.locator('#title .menu button').nth(2).click();await page.waitForTimeout(300);await shot('title-settings');
  await page.goto('file://'+root+'/game/index.html');await page.waitForFunction(()=>window.ChaosGame);await quiet();await page.waitForTimeout(500);await shot('hangar',{fullPage:true});
  await page.evaluate(()=>{document.getElementById('rosterPanel').open=true});await page.waitForTimeout(300);await shot('hangar-roster',{fullPage:true});
  /* 物語: 章の扉 → 航行 → 会話 */
  await page.evaluate(()=>{document.getElementById('stage').value=11;document.getElementById('stage').onchange();document.getElementById('start').click()});await page.waitForSelector('#chapterCard[open]');await page.waitForTimeout(400);await shot('chapter-card');
  await page.locator('#chapterCard').click();await page.waitForSelector('#travelDialog[open]');await page.waitForTimeout(900);await shot('travel');
  await page.evaluate(()=>{for(const d of document.querySelectorAll('dialog[open]'))d.close();ChaosGame.returnHangar();ChaosGame.story.play(800,{replay:true})});await quiet();await page.waitForSelector('#storyDialog[open]');
  for(let i=0;i<3;i++){await page.locator('#storyDialog .story-box').click();await page.waitForTimeout(80)}await page.locator('#storyDialog .story-box').click();await page.waitForTimeout(700);await shot('story');
  await page.locator('[data-story="log"]').click();await page.waitForTimeout(200);await shot('story-log');
  await page.evaluate(()=>{ChaosGame.story.cancel();const t=window.ChaosStoryData?.titleCall;if(t)document.getElementById('storyOpening').click()});await page.waitForTimeout(500);if(await page.locator('#titleCall[open]').count()){await shot('title-call');await page.evaluate(()=>{document.getElementById('titleCall').click();ChaosGame.story.cancel()})}
  /* 戦闘: 演習を AUTO で 14 秒ぶん進めた絵、危険の警報、結果 */
  await page.evaluate(()=>{ChaosGame.story.cancel();for(const d of document.querySelectorAll('dialog[open]'))d.close();document.getElementById('storyMode').checked=false;ChaosGame.start(true);document.getElementById('auto').click()});await quiet();
  await page.evaluate(()=>{for(let i=0;i<440;i++)ChaosGame.advance(32)});await page.waitForTimeout(500);await shot('battle',{fullPage:true});
  await page.evaluate(()=>{for(let i=0;i<20000&&!ChaosGame.metrics[5];i++)ChaosGame.core.tick(32);ChaosGame.advance(32)});await page.waitForSelector('#result[open]',{timeout:15000});await page.waitForTimeout(500);await shot('result-won');
  /* 敗北: 何も出さずに自軍が落ちるまで進める（作戦 12・物語なし） */
  await page.evaluate(()=>{document.getElementById('result').close();ChaosGame.returnHangar();document.getElementById('storyMode').checked=false;document.getElementById('stage').value=12;ChaosGame.start(false);for(let i=0;i<60000&&!ChaosGame.metrics[5];i++)ChaosGame.core.tick(32);ChaosGame.advance(32)});await quiet();
  await page.waitForSelector('#result[open]',{timeout:15000});await page.waitForTimeout(500);await shot('result-lost');
  const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);if(overflow>0)throw Error(name+': 横にはみ出し '+overflow+'px');
  if(errors.length)throw Error('page errors: '+errors.join(' | '));await ctx.close()}
 console.log('shots:',out,label)}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
