// ブラウザ版の台詞の声の試験（ヘッドレス・無音: --mute-audio。実際の再生は音の出口が無いので、読み込みと切り替えを見る）。
// 声の包みの代わりに、試験が一時の voice フォルダ（.runtime/voice-test/）へ本物の短い opus（ffmpeg で作る）を置き、
// ?voice=../.runtime/voice-test/ で読ませる。確かめること:
//  1. 声ありで台詞を進めると、行ごとに声の要素（ChaosGame.sound.voiceEl）の src・voiceKey が切り替わり、前の声は止まる（pause が呼ばれる）
//  2. 声のファイルが無い行・読めないファイルの行でも止まらない（無音で飛ばす）。場面が終わると声は止まる
//  3. 実際に opus が読める（duration > 0）。BGM は声の間だけ下がり（ダッキング）、止まれば戻る
//  4. 設定: 声の音量・ON/OFF の行が声の包みがあるときだけ出て、0 / OFF では鳴らさず、値は localStorage に残る
//  5. 声の包みが無い（?voice= が空振り）ときは、設定の行が出ず、物語は今まで通り進む
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),cp=require('node:child_process');
const root=path.resolve(__dirname,'..'),dir=root+'/.runtime/voice-test';
const keys=['prologue/0','prologue/1','prologue/3'];   // prologue/2 は index にあるがファイルが無い（読めない）・prologue/4 は index に無い
const name=k=>k.replace(/\//g,'__')+'.opus';
function makePack(){
 fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 for(const k of keys.filter(k=>k!=='prologue/3'))cp.execFileSync('ffmpeg',['-v','error','-y','-f','lavfi','-i','sine=frequency=220:duration=0.5','-ac','1','-c:a','libopus','-b:a','24k','-f','ogg',dir+'/'+name(k)]);
 const voices=Object.fromEntries(['prologue/0','prologue/1','prologue/2','prologue/3'].map(k=>[k,{file:name(k),sec:.5}]));
 fs.writeFileSync(dir+'/index.js','window.ChaosVoiceIndex='+JSON.stringify({format:1,voices})+';\n');
}
(async()=>{
makePack();
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio','--autoplay-policy=no-user-gesture-required']});
try{
 const ctx=await browser.newContext({viewport:{width:1200,height:900}}),page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await ctx.addInitScript(()=>{window.__paused=0;const p=HTMLMediaElement.prototype.pause;HTMLMediaElement.prototype.pause=function(){window.__paused++;return p.call(this)}});
 const open=async q=>{await page.goto('file://'+root+'/game/index.html'+q);await page.waitForFunction(()=>window.ChaosGame);
  await page.evaluate(()=>{ChaosGame.returnHangar();for(const d of document.querySelectorAll('dialog[open]'))d.close()})};
 const state=()=>page.evaluate(()=>({key:ChaosGame.sound.voiceKey,src:ChaosGame.sound.voiceEl?.src?.split('/').pop()||null,line:ChaosGame.core.storyMetric(1),open:!!ChaosGame.story.scene,paused:window.__paused}));
 const nextLine=async()=>{const from=(await state()).line;for(let i=0;i<20;i++){await page.locator('[data-story="next"]').click();if((await state()).line!==from||!(await state()).open)return}};
 // --- 1〜3 声あり
 await open('?voice=../.runtime/voice-test/');
 await page.waitForFunction(()=>ChaosGame.sound.hasVoices);
 assert(await page.evaluate(()=>ChaosGame.story.data.scenes.find(s=>s.id===800).lines.slice(0,5).map(l=>l.voice).join()===['prologue/0','prologue/1','prologue/2','prologue/3','prologue/4'].join()),'台本の行に声の key が付いていない');
 await page.evaluate(()=>{ChaosGame.sound.muted=false;ChaosGame.story.play(800,{replay:true})});
 await page.waitForSelector('#storyDialog[open]');
 let s=await state();assert.equal(s.line,0);assert.equal(s.key,'prologue/0');assert.equal(s.src,name('prologue/0'));
 await page.waitForFunction(()=>ChaosGame.sound.voiceEl.readyState>=1&&ChaosGame.sound.voiceEl.duration>0,null,{timeout:10000}); // 本物の opus が読めた
 const before=s.paused;
 await page.waitForTimeout(400);
 const ducked=await page.evaluate(()=>ChaosGame.sound.voiceDuckNow);assert(ducked<.7,'声の間に BGM が下がっていない '+ducked);
 await nextLine();s=await state();assert.equal(s.line,1);assert.equal(s.key,'prologue/1');assert.equal(s.src,name('prologue/1'));assert(s.paused>before,'前の声を止めていない');
 await nextLine();s=await state();assert.equal(s.line,2);assert.equal(s.key,'prologue/2');assert.equal(s.src,name('prologue/2')); // 読めないファイル
 await page.waitForFunction(()=>ChaosGame.sound.voiceKey===null,null,{timeout:10000});            // 読めない → 黙って終わる
 assert.equal((await state()).open,true,'読めない声で物語が止まった');
 await nextLine();s=await state();assert.equal(s.line,3);assert.equal(s.key,'prologue/3'); // index にあるがファイルが無い
 await nextLine();s=await state();assert.equal(s.line,4);assert.equal(s.key,null);assert.equal(s.open,true);     // index に無い行は声なし
 await page.evaluate(()=>ChaosGame.story.cancel());s=await state();assert.equal(s.key,null);assert.equal(s.open,false);   // 場面が終われば止まる
 await page.waitForTimeout(400);assert((await page.evaluate(()=>ChaosGame.sound.voiceDuckNow))>.9,'声が止まっても BGM が戻らない');
 // --- 4 設定
 await page.evaluate(()=>ChaosGame.settings.open());
 for(const id of ['voice','voiceOn'])assert.equal(await page.evaluate(i=>[...document.querySelectorAll('#settingsRows .set')].some(r=>!r.hidden&&r.textContent.includes(i)),id==='voice'?'声の音量':'台詞の声'),true,id+' の行が出ない');
 await page.evaluate(()=>{const i=document.querySelector('#settingsRows input[aria-label="声の音量"]');i.value=0;i.dispatchEvent(new Event('input'))});
 assert.equal(await page.evaluate(()=>ChaosGame.sound.voiceOn),false);assert.equal(JSON.parse(await page.evaluate(()=>localStorage.getItem('chaoshead.voice'))).level,0);
 await page.evaluate(()=>{const i=document.querySelector('#settingsRows input[aria-label="声の音量"]');i.value=10;i.dispatchEvent(new Event('input'))});
 assert.deepEqual(await page.evaluate(()=>[ChaosGame.sound.voiceOn,ChaosGame.sound.voiceGain]),[true,1]);
 await page.evaluate(()=>{[...document.querySelectorAll('#settingsRows button')].find(b=>b.getAttribute('aria-pressed')&&b.closest('.set').textContent.includes('台詞の声')).click()});
 assert.equal(await page.evaluate(()=>ChaosGame.sound.voiceOn),false);
 await page.evaluate(()=>ChaosGame.settings.close());
 await page.evaluate(()=>ChaosGame.story.play(800,{replay:true}));await page.waitForSelector('#storyDialog[open]');assert.equal((await state()).key,null,'OFF なのに声を鳴らした');
 await page.reload();await page.waitForFunction(()=>window.ChaosGame&&ChaosGame.sound.hasVoices);assert.equal(await page.evaluate(()=>ChaosGame.sound.voiceOn),false,'ON/OFF が残らない');
 await page.evaluate(()=>localStorage.removeItem('chaoshead.voice'));
 // --- 5 声の包みが無い
 await open('?voice=../.runtime/voice-none/');
 await page.waitForTimeout(500);assert.equal(await page.evaluate(()=>ChaosGame.sound.hasVoices),false);
 await page.evaluate(()=>ChaosGame.story.play(800,{replay:true}));await page.waitForSelector('#storyDialog[open]');
 await nextLine();s=await state();assert.equal(s.line,1);assert.equal(s.key,null);
 await page.evaluate(()=>{ChaosGame.story.cancel();ChaosGame.settings.open()});
 assert.equal(await page.evaluate(()=>[...document.querySelectorAll('#settingsRows .set')].filter(r=>r.textContent.includes('声')&&!r.hidden).length),0,'声の包みが無いのに声の行が出る');
 assert.deepEqual(errors,[]);
 console.log({voiceSwitchesPerLine:true,missingFileKeepsStory:true,realOpusDecodes:true,ducking:true,settings:true,noPackSilent:true});
}finally{await browser.close();fs.rmSync(dir,{recursive:true,force:true})}
})().catch(e=>{console.error(e);process.exitCode=1});
