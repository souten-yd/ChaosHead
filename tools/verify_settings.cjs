/* 設定の画面（ブラウザ版）の試験と撮影。
   目的: 設定の項目が並び、変えるとその場で効き、閉じたらこのブラウザに保存され、開き直しても残ること。初期値に戻すのは
         2 回押しであること。保存の版の読み替え（短い保存・新しい版の長い保存・壊れた保存）で画面が壊れないこと。
         セーブ（進行）と物語の既読には触れないこと。開いているだけでは何も描き直さないこと（FPS を落とさない約束）。
   根拠: 2026-12-07 の依頼（設定を SplashBox の設定を手本に作り直す。CoreS3 版とブラウザ版の両方）。
         決まり（項目・値の変わり方・保存の形）は runtime/Settings.h で、CoreS3 と同じ（tests/settings_test.cpp が核を確かめる）。
   撮影: evidence/settings/browser-<pc|sp>-<場面>.png。
   使い方: NODE_PATH=<playwright のある node_modules> node tools/verify_settings.cjs */
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),out=root+'/evidence/settings',KEY='chaoshead.browser.save.v2',STORE='chaoshead.settings';fs.mkdirSync(out,{recursive:true});
const near=(a,b,msg)=>assert.ok(Math.abs(a-b)<1e-6,`${msg}: ${a} != ${b}`);
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio']});const report={};try{
 for(const [name,viewport] of [['pc',{width:1440,height:900}],['sp',{width:390,height:844}]]){
  const page=await browser.newPage({viewport}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  const open=async q=>{await page.mouse.move(1,1);await page.goto('file://'+root+'/game/index.html'+q);await page.waitForFunction(()=>window.ChaosGame)};
  const stored=()=>page.evaluate(k=>{const raw=localStorage.getItem(k);return raw===null?null:[...atob(raw)].map(c=>c.charCodeAt(0))},STORE);
  const state=()=>page.evaluate(()=>({music:ChaosGame.sound.musicGain,effect:ChaosGame.sound.effectGain,story:document.getElementById('storyMode').checked,ms:ChaosGame.core.settingsTextSpeedMs(),auto:ChaosGame.core.storyMetric(6),meter:!document.getElementById('loadMeter').hidden,open:document.getElementById('settings').open}));
  const slide=(label,value)=>page.evaluate(([label,value])=>{const input=document.querySelector(`#settings input[aria-label="${label}"]`);input.value=value;input.dispatchEvent(new Event('input',{bubbles:true}))},[label,value]);
  const rowButton=label=>page.locator('#settings .set',{has:page.locator('span',{hasText:label})}).locator('button');
  const visibleRows=()=>page.evaluate(()=>[...document.querySelectorAll('#settings .set')].filter(r=>!r.hidden).map(r=>r.firstChild.firstChild.textContent));
  /* the dialog's close event (where the settings are stored) is delivered a task after it closes */
  const close=async()=>{await page.keyboard.press('Escape');await page.waitForFunction(()=>!document.getElementById('settings').open);await page.evaluate(()=>new Promise(done=>setTimeout(done,40)))};

  /* 初期値は従来の固定値と同じ。開いただけ・読み込んだだけでは何も保存しない */
  await open('');
  let s=await state();near(s.music,.42,'default music gain');near(s.effect,.72,'default effect gain');assert.equal(s.story,true);assert.equal(s.ms,35);assert.equal(s.auto,0);assert.equal(s.meter,false);
  assert.equal(await stored(),null,'nothing stored before a change');
  const saveBefore=await page.evaluate(k=>localStorage.getItem(k),KEY);
  /* 格納庫の入口（見出しの「設定」） */
  await page.locator('#toSettings').click();await page.waitForSelector('#settings[open]');
  assert.deepEqual(await visibleRows(),['BGM の音量','効果音の音量','音','物語','文字送りの速さ','自動送り','負荷の表示','タイトルの演出','設定を初期値に']);
  await page.waitForTimeout(350);await page.screenshot({path:`${out}/browser-${name}-hangar.png`});
  /* 開いているだけでは何も書き換えない（同じ中身なら描き直さない） */
  const idle=await page.evaluate(()=>new Promise(done=>{let n=0;const o=new MutationObserver(r=>{n+=r.length});o.observe(document.getElementById('settings'),{subtree:true,childList:true,characterData:true,attributes:true});setTimeout(()=>{o.disconnect();done(n)},600)}));
  assert.equal(idle,0,'an open settings dialog does not touch the DOM');
  await close();assert.equal(await stored(),null,'closing without a change stores nothing');

  /* 変えるとその場で効く */
  await page.locator('#toSettings').click();await page.waitForSelector('#settings[open]');
  await slide('BGM の音量',3);await slide('効果音の音量',10);s=await state();near(s.music,.21,'music gain at 3');near(s.effect,1.2,'effect gain at 10');
  await rowButton('物語').click();s=await state();assert.equal(s.story,false);assert.ok(!(await visibleRows()).includes('文字送りの速さ')&&!(await visibleRows()).includes('自動送り'),'story off hides its items');
  await rowButton('物語').click();assert.equal((await state()).story,true);
  await slide('文字送りの速さ',4);await rowButton('自動送り').click();s=await state();assert.equal(s.ms,12);assert.equal(s.auto,1);
  await rowButton('負荷の表示').click();assert.equal((await state()).meter,true);
  await page.waitForTimeout(350);await page.screenshot({path:`${out}/browser-${name}-changed.png`});
  assert.equal(await stored(),null,'stored on close, not on every change');
  /* 閉じたら保存（版 1・11 バイト。11 バイト目は実機の声の音量（既定 6）。文字送りと自動送りは物語の保存の側。ブラウザの声は chaoshead.voice に別に持つ） */
  await close();assert.deepEqual(await stored(),[1,3,10,3,1,1,2,1,0,0,6]);
  await page.waitForFunction(()=>/^FPS \d+ ・ 描画 [\d.]+ ms$/.test(document.getElementById('loadMeter').textContent),null,{timeout:5000});
  assert.equal(await page.evaluate(k=>localStorage.getItem(k),KEY),saveBefore,'the save data is not touched');
  /* 開き直しても残る */
  await open('');s=await state();near(s.music,.21,'music gain kept');near(s.effect,1.2,'effect gain kept');assert.equal(s.ms,12);assert.equal(s.auto,1);assert.equal(s.meter,true);assert.equal(s.story,true);
  /* 会話の「オート」で変えた値は、設定を開くとそのまま見える（置き場は 1 つ） */
  await page.evaluate(()=>ChaosGame.core.storyAuto(0));
  await page.locator('#toSettings').click();await page.waitForSelector('#settings[open]');
  assert.equal(await rowButton('自動送り').textContent(),'なし');assert.equal(await page.evaluate(()=>document.querySelector('#settings input[aria-label="BGM の音量"]').value),'3');
  /* 初期値に戻す: 1 回目は構えるだけ、他を触ると解ける、2 回続けて押すと戻る */
  const reset=rowButton('設定を初期値に');
  await reset.click();assert.equal(await reset.textContent(),'もう一度押すと戻します');near((await state()).music,.21,'armed only');
  await rowButton('負荷の表示').click();assert.equal(await reset.textContent(),'初期値に戻す');await rowButton('負荷の表示').click();
  await reset.click();await reset.click();s=await state();near(s.music,.42,'reset music');near(s.effect,.72,'reset effect');assert.equal(s.ms,35);assert.equal(s.auto,0);assert.equal(s.meter,false);assert.equal(s.story,true);
  await close();assert.deepEqual(await stored(),[1,6,6,3,1,1,2,0,0,0,6]);
  /* 格納庫の「ストーリー」の切り替えも同じ設定に残る */
  await page.locator('#storyMode').click();assert.equal((await stored())[4],0);await page.locator('#storyMode').click();assert.equal((await stored())[4],1);

  /* 版の読み替え: 短い保存（ある分だけ）・新しい版の長い保存（知っている分だけ）・壊れた値（初期値）・読めない保存（初期値） */
  const put=async bytes=>{await page.evaluate(([k,b])=>localStorage.setItem(k,typeof b==='string'?b:btoa(String.fromCharCode(...b))),[STORE,bytes]);await open('')};
  await put([1,4]);s=await state();near(s.music,.42*4/6,'short blob: music');near(s.effect,.72,'short blob: rest default');
  await put([2,2,8,3,0,1,2,1,0,0,9,9,9,9]);s=await state();near(s.music,.42*2/6,'newer blob: music');near(s.effect,.72*8/6,'newer blob: effect');assert.equal(s.story,false);assert.equal(s.meter,true);
  await put([1,200,99,0,1,1,9,0,0,0]);s=await state();near(s.music,.42,'out of range: default');near(s.effect,.72,'out of range: default');
  await put('@@not base64@@');s=await state();near(s.music,.42,'unreadable: default');assert.equal(s.story,true);
  await page.evaluate(k=>localStorage.removeItem(k),STORE);

  /* タイトルの「設定」: 同じ画面が開き、閉じるとメニューへ戻る */
  await open('?title=1');await page.locator('#title .menu button').nth(2).click();await page.waitForSelector('#settings[open]');assert.equal(await page.evaluate(()=>ChaosGame.title.mode),'settings');
  await page.waitForTimeout(350);await page.screenshot({path:`${out}/browser-${name}-title.png`});
  await rowButton('タイトルの演出').click();assert.equal(await page.evaluate(()=>document.getElementById('title').classList.contains('calm')),true);await rowButton('タイトルの演出').click();
  await close();await page.waitForFunction(()=>ChaosGame.title.mode==='menu');assert.equal(await page.evaluate(()=>ChaosGame.title.open),true);

  /* 遊んでいる途中: 戦闘中に開くと止まり、閉じると続く（PC は見出しから。スマホの戦闘は見出しを隠すので、呼び出しで確かめる） */
  await open('');await page.evaluate(()=>{document.getElementById('storyMode').checked=false;ChaosGame.sound.muted=true;ChaosGame.start(true)});await page.waitForTimeout(400);
  if(name==='pc')await page.locator('#toSettings').click();else await page.evaluate(()=>ChaosGame.settings.open());
  await page.waitForSelector('#settings[open]');assert.equal(await page.evaluate(()=>ChaosGame.paused),true,'battle pauses while the settings are open');
  const t0=await page.evaluate(()=>ChaosGame.metrics[4]);await page.waitForTimeout(400);assert.equal(await page.evaluate(()=>ChaosGame.metrics[4]),t0,'battle clock stopped');
  await page.screenshot({path:`${out}/browser-${name}-battle.png`});
  await close();assert.equal(await page.evaluate(()=>ChaosGame.paused),false,'battle resumes');
  assert.deepEqual(errors,[]);report[name]={ok:true};await page.close();
 }
 fs.writeFileSync(out+'/verification.json',JSON.stringify({checked:'settings dialog: items, live apply, store on close, reload, reset by two presses, version reading, save data untouched, idle dialog does not redraw, title and battle entries',report},null,1)+'\n');console.log('Settings verified on PC and 390px');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
