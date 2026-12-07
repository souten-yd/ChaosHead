// サウンドラボ（preview/audio.html）の確かめ。音は出さない（--mute-audio。再生そのものは動かして、曲の位置が進むことを見る）。
// - 既定は新（v2）: 勢力と役の BGM・場面の曲・物語の場面の指定・効果音（sfx_pick.json で選んだ方）・演出・声の見本
// - 一覧にある全ファイルが assets/audio/ にあること
// - 旧（v1）へ切り替えると 60 ループ・44 効果音
// - 自動では鳴らないこと。PC 幅とスマホ幅（390px）
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),out=path.join(root,'evidence/lab');fs.mkdirSync(out,{recursive:true});
const v2=JSON.parse(fs.readFileSync(root+'/assets/audio/v2/manifest.json','utf8')),pick=JSON.parse(fs.readFileSync(root+'/assets/audio/v2/sfx_pick.json','utf8')).pick;
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio']});try{
const page=await browser.newPage({viewport:{width:1400,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto('file://'+root+'/preview/audio.html');
// 開いただけでは何も鳴らない
await page.waitForTimeout(600);assert.equal(await page.evaluate(()=>SoundLab.engine.music===null&&SoundLab.engine.voices.length===0),true,'自動で鳴っている');
assert.equal(await page.evaluate(()=>SoundLab.set),'new');assert.equal(await page.locator('#setNew').getAttribute('aria-pressed'),'true');
assert.equal(await page.locator('[data-faction]').count(),12);assert.equal(await page.locator('#tracks button').count(),5);
assert.equal(await page.locator('#scenes [data-scene]').count(),v2.bgm.length);assert.equal(await page.locator('#effects [data-sound]').count(),v2.sfx.length);assert.equal(await page.locator('#cues button').count(),5);
assert.equal(await page.locator('#storyCues tr').count(),await page.evaluate(()=>STORY_CUES.scenes.length));assert(await page.locator('#storyCues tr').count()>0);
// 一覧の全ファイルがある
const files=await page.evaluate(()=>SoundLab.files());assert(files.length>150,'ファイルの数 '+files.length);
const missing=files.filter(f=>!fs.existsSync(path.join(root,'assets/audio',f)));assert.deepEqual(missing,[],'無いファイル');
// 勢力と役の BGM: 新の曲が鳴る
await page.locator('#tracks button').nth(1).click();await page.waitForFunction(()=>SoundLab.engine.music?.currentTime>.25);assert.equal(await page.evaluate(()=>SoundLab.engine.music.paused),false);
assert.match(await page.evaluate(()=>SoundLab.engine.music.src),/\/v2\/bgm\/battle_human-ally\.ogg$/);
await page.waitForFunction(()=>document.querySelector('#tracks .playing'));
await page.locator('[data-faction=wildlife]').click();await page.locator('#tracks button').first().click();await page.waitForFunction(()=>SoundLab.engine.music?.dataset.key==='v2/battle_wildlife'&&SoundLab.engine.music.currentTime>.2);
// 場面の曲と継ぎ目
await page.locator('#scenes [data-scene=hangar]').click();await page.waitForFunction(()=>/\/v2\/bgm\/hangar\.ogg$/.test(SoundLab.engine.music?.src||'')&&SoundLab.engine.music.currentTime>.2);assert.match(await page.locator('#now').innerText(),/格納庫/);
await page.locator('.scenecard:has([data-scene=title]) .seam').click();await page.waitForFunction(()=>/title\.ogg$/.test(SoundLab.engine.music?.src||'')&&SoundLab.engine.music.duration-SoundLab.engine.music.currentTime<4.2);
// 物語の場面: 表の指定を今の音の組の曲に読み替える
await page.locator('#storyCues tr').first().locator('td button').first().click();await page.waitForFunction(()=>/\/v2\/bgm\//.test(SoundLab.engine.music?.src||''));
// 効果音: 選んだ方が鳴る。他方・旧も聞ける
const src=async key=>page.evaluate(k=>{SoundLab.engine.stop();document.querySelector(`#effects [data-sound=${k}]`).click();return SoundLab.engine.voices.at(-1).src},key);
assert.equal(pick.beam_fire,'stable_audio');assert.match(await src('beam_fire'),/\/v2\/sfx_sa\/beam_fire\.ogg$/);
assert.equal(pick.defeat,'synth');assert.match(await src('defeat'),/\/v2\/sfx\/defeat\.ogg$/);
assert.match(await page.evaluate(()=>{SoundLab.engine.stop();document.querySelector('[data-alt=beam_fire]').click();return SoundLab.engine.voices.at(-1).src}),/\/v2\/sfx\/beam_fire\.ogg$/);
await page.locator('[data-filter=organic]').click();assert.equal(await page.locator('#effects [data-sound]').count(),9);await page.locator('#effects [data-sound]').first().click();await page.waitForTimeout(100);assert(await page.evaluate(()=>SoundLab.engine.voices.length>0));
await page.locator('[data-filter=story]').click();assert.equal(await page.locator('#effects [data-sound]').count(),v2.sfx.filter(s=>s.key.startsWith('story_')||s.key==='text_advance').length);await page.locator('[data-filter=all]').click();
// 切り札の試射
await page.selectOption('#weapon','blackhole');await page.locator('#cinematic').click();assert.equal(await page.locator('[data-phase=charge]').getAttribute('class'),'active');await page.waitForTimeout(4500);assert.equal(await page.locator('[data-phase=impact]').getAttribute('class'),'active');assert(await page.evaluate(()=>SoundLab.engine.voices.some(v=>!v.paused&&v.currentTime>4)));
await page.evaluate(()=>{for(let i=0;i<12;i++)SoundLab.engine.playEffect('machinegun_burst');SoundLab.engine.update()});assert(await page.evaluate(()=>SoundLab.engine.voices.length<=8&&SoundLab.engine.voices.reduce((n,a)=>n+a.volume,0)+(SoundLab.engine.music?.volume||0)<=.901));
await page.locator('#stop').click();assert(await page.evaluate(()=>SoundLab.engine.voices.length===0&&SoundLab.engine.music.paused));await page.waitForTimeout(3500);assert.equal(await page.locator('[data-phase].active').count(),0);
await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:path.join(out,'sound-lab-pc.png')});await page.screenshot({path:root+'/preview/audio/sound-lab.png',fullPage:true});
// 声の見本
await page.locator('#voicePanel summary').click();assert.equal(await page.locator('#voices [data-voice]').count(),v2.voices.lines.length);
// 旧（v1）
await page.locator('#setOld').click();assert.equal(await page.evaluate(()=>SoundLab.set),'old');assert.equal(await page.locator('#effects [data-sound]').count(),44);assert.equal(await page.locator('#scenes').isVisible(),false);assert.equal(await page.locator('[data-filter=story]').isVisible(),false);
await page.locator('[data-faction=human-ally]').click();await page.locator('#tracks button').nth(1).click();await page.waitForFunction(()=>/\/assets\/audio\/bgm\/human-ally\/battle\.ogg$/.test(SoundLab.engine.music?.src||'')&&SoundLab.engine.music.currentTime>.2);
assert.match(await src('beam_fire'),/\/assets\/audio\/sfx\/beam_fire\.ogg$/);await page.locator('#stop').click();await page.locator('#setNew').click();assert.equal(await page.locator('#effects [data-sound]').count(),v2.sfx.length);
// スマホ幅
await page.setViewportSize({width:390,height:844});await page.waitForTimeout(200);assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'横にはみ出す');
const small=await page.evaluate(()=>[...document.querySelectorAll('main button')].filter(b=>b.offsetParent&&!b.closest('.side')&&b.getBoundingClientRect().height<32).length);assert.equal(small,0,'押しにくい釦');
await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:path.join(out,'sound-lab-sp.png')});await page.evaluate(()=>document.getElementById('effects').scrollIntoView());await page.screenshot({path:path.join(out,'sound-lab-effects-sp.png')});
assert.deepEqual(errors,[]);
const result={defaultSet:'v2',themes:12,tracksPerTheme:5,sceneTracks:v2.bgm.length,effects:v2.sfx.length,cues:5,storyCues:await page.evaluate(()=>STORY_CUES.scenes.length),voices:v2.voices.lines.length,filesListed:files.length,filesMissing:missing.length,v1Effects:44,noAutoplay:true,musicActuallyPlayed:true,effectActuallyPlayed:true,pickedEffectPlays:true,cueActuallyPlayed:true,sequenceTimingVerified:true,stopCancelsTimers:true,mobileFits:true,browserErrors:errors};
fs.writeFileSync(root+'/preview/audio/browser-verification.json',JSON.stringify(result,null,2)+'\n');console.log(result);
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
