// v2 音の切り替えと試聴の頁の試験。音は鳴らさない（Audio.play を差し替えて src だけ確かめる）。
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),cp=require('node:child_process');
const root=path.resolve(__dirname,'..'),fixture=root+'/tests/fixtures/audio_v2/manifest.json';
const gameFile=root+'/game/index.v2test.html',noV1File=root+'/game/index.nov1test.html',listenFile=root+'/preview/audio-v2.test.html';
const sh=(args)=>cp.execFileSync('python3',args,{cwd:root,stdio:'pipe'});
(async()=>{
sh(['tools/build_browser_game.py','--audio-v2',fixture,'--out',gameFile]);sh(['tools/audio_v2/build_listen.py','--audio-v2',fixture,'--out',listenFile]);
const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
try{
 const ctx=await browser.newContext({viewport:{width:1200,height:900}}),page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await ctx.addInitScript(()=>{window.__played=[];HTMLMediaElement.prototype.play=function(){window.__played.push(this.src);return Promise.resolve()}});
 const g='file://'+gameFile,open=async q=>{await page.goto(g+q);await page.waitForFunction(()=>window.ChaosGame)};
 const bgmSrc=async(f,r)=>page.evaluate(([f,r])=>{window.__played=[];ChaosGame.sound.playBgm(f,r);return ChaosGame.sound.music.src},[f,r]);
 const sfxSrc=async k=>page.evaluate(k=>{const a=ChaosGame.sound.playEffect(k);return a.src},k);
 // (a) default = v2 (2026-12-07 利用者の決定). 何も覚えていなくても新しい音
 await open('');assert.equal(await page.evaluate(()=>localStorage.getItem('chaoshead.audio')),null);
 assert.match(await bgmSrc('human-ally','battle'),/\/bgm\/human-ally\/frontier\.ogg$/);assert.match(await sfxSrc('beam_fire'),/\/sfx\/machinegun_burst\.ogg$/);
 assert.equal(await page.locator('#audioVer').innerText(),'音: 新');
 // ?audio=v1 で旧へ戻り、覚える。もう一度 ?audio=v2 で新へ
 await open('?audio=v1');assert.equal(await page.evaluate(()=>localStorage.getItem('chaoshead.audio')),'v1');assert.match(await bgmSrc('human-ally','battle'),/\/assets\/audio\/bgm\/human-ally\/battle\.ogg$/);
 assert.equal(await page.locator('#audioVer').innerText(),'音: 旧');
 // (b) ?audio=v2
 await open('?audio=v2');assert.equal(await page.evaluate(()=>localStorage.getItem('chaoshead.audio')),'v2');
 assert.match(await bgmSrc('human-ally','battle'),/\/bgm\/human-ally\/frontier\.ogg$/);assert.match(await sfxSrc('beam_fire'),/\/sfx\/machinegun_burst\.ogg$/);assert.match(await sfxSrc('ui_click'),/\/sfx\/ui_click\.ogg$/);
 assert.equal(await page.evaluate(()=>{window.__played=[];ChaosGame.sound.playScene('title');return ChaosGame.sound.music.src.split('/').pop()}),'assault.ogg');assert.equal(await page.evaluate(()=>ChaosGame.sound.playScene('nope')),null);
 await open('');assert.equal(await page.evaluate(()=>localStorage.getItem('chaoshead.audio')),'v2');assert.match(await bgmSrc('human-ally','battle'),/frontier\.ogg$/); // 覚えている
 assert.equal(await page.locator('#audioVer').innerText(),'音: 新');
 // title music at first gesture, hangar music on a later hangar click
 await open('');await page.mouse.click(5,5);await page.waitForFunction(()=>window.__played.some(s=>/assault\.ogg/.test(s)));
 // toggle button back to v1
 await page.locator('#audioVer').click();await page.waitForFunction(()=>window.ChaosGame);assert.equal(await page.evaluate(()=>localStorage.getItem('chaoshead.audio')),'v1');assert.match(await bgmSrc('human-ally','battle'),/battle\.ogg$/);
 // (c) ?audio=v2 then ?audio=v1
 await open('?audio=v2');await open('?audio=v1');assert.equal(await page.evaluate(()=>localStorage.getItem('chaoshead.audio')),'v1');assert.match(await bgmSrc('human-ally','battle'),/human-ally\/battle\.ogg$/);
 // no v2 data => always v1 (the committed game/index.html has AUDIO_V2=null unless v2 exists)
 // (e) 配布の ZIP には v1 の BGM が無い: 最初の読み込みで気づき、?audio=v1 でも v2 を鳴らし、旧/新の釦を出さない
 {const html=fs.readFileSync(gameFile,'utf8'),i=html.indexOf('const AUDIO='),j=html.indexOf('const AUDIO_V2=');
  fs.writeFileSync(noV1File,html.slice(0,i)+html.slice(i,j).split('"bgm/').join('"bgm-missing/')+html.slice(j));
  await page.goto('file://'+noV1File+'?audio=v1');await page.waitForFunction(()=>sessionStorage.getItem('chaoshead.noV1')==='1');
  await page.waitForFunction(()=>window.ChaosGame&&ChaosGame.sound.catalog===AUDIO_V2,null,{timeout:15000});
  assert.equal(await page.locator('#audioVer').count(),0);
  assert.match(await bgmSrc('human-ally','battle'),/frontier\.ogg$/);
  await page.evaluate(()=>sessionStorage.clear())}
 // (d) listen page
 await page.setViewportSize({width:375,height:800});await page.goto('file://'+listenFile);
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'横にはみ出す');
 const srcs=await page.$$eval('audio',a=>a.map(x=>x.getAttribute('src')));assert(srcs.length>=5,'audio 数');
 for(const s of srcs)assert(fs.existsSync(path.resolve(root,'preview',s)),'無い: '+s);
 assert((await page.locator('text=旧: なし（新しい場面）').count())>=1);assert((await page.locator('button:has-text("継ぎ目を聞く")').count())>=1);
 const small=await page.$$eval('button',b=>b.filter(x=>x.getBoundingClientRect().height<40).length);assert.equal(small,0);
 assert.match(await page.locator('#gameLink').getAttribute('href'),/game\/index\.html\?audio=v2/);
 // one at a time
 await page.evaluate(()=>{window.__paused=[];HTMLMediaElement.prototype.pause=function(){window.__paused.push(this.src)}});
 await page.evaluate(()=>{const [a,b]=document.querySelectorAll('audio');Object.defineProperty(a,'paused',{value:false});b.dispatchEvent(new Event('play'))});
 assert((await page.evaluate(()=>window.__paused)).length>=1);
 assert.deepEqual(errors,[]);console.log({defaultV2:true,zipWithoutV1PlaysV2:true,v2Switch:true,persisted:true,backToV1:true,listenFits375:true,audioFilesExist:srcs.length});
}finally{await browser.close();for(const f of [gameFile,noV1File,listenFile])fs.rmSync(f,{force:true})}
})().catch(e=>{console.error(e);process.exitCode=1});
