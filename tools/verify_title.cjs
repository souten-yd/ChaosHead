/* タイトル画面（ASHEN HORIZON）の試験。目的: 入口の3つの項目が runtime/Title.h の決まりどおりに動き、
   「はじめから」が前の進行を捨てない（保管→入れ替えで戻せる）ことを、実際の画面の操作で確かめる。
   ?title=1 で開く（自動のブラウザでは既定でタイトルを出さない。他の試験は従来どおり格納庫から始まる）。 */
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),out=root+'/evidence/title',KEY='chaoshead.browser.save.v2';fs.mkdirSync(out,{recursive:true});
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio']});const report={};try{
 for(const [name,viewport] of [['pc',{width:1440,height:900}],['sp',{width:390,height:844}]]){
  const page=await browser.newPage({viewport}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  /* The pointer stays where the last click was; park it off the menu so a hover never moves the title cursor before it is checked. */
  const open=async q=>{await page.mouse.move(1,1);await page.goto('file://'+root+'/game/index.html'+q);await page.waitForFunction(()=>window.ChaosGame)};
  const items=()=>page.evaluate(()=>[...document.querySelectorAll('#title .menu button')].map(b=>({text:b.firstChild.textContent,disabled:b.disabled,cursor:b.classList.contains('cursor')})));
  /* 自動のブラウザでは既定で出ない・?title=0 でも出ない */
  await open('');assert.equal(await page.evaluate(()=>ChaosGame.title.open),false);
  await open('?title=1');assert.equal(await page.evaluate(()=>ChaosGame.title.open),true);
  let m=await items();assert.deepEqual(m.map(i=>i.text),['はじめから','続きから','設定']);assert.equal(m[1].disabled,true,'no progress: continue disabled');assert.equal(m[0].cursor,true);
  await page.waitForTimeout(3600);await page.screenshot({path:`${out}/${name}-title-new.png`});
  /* キー: ↓ は選べない「続きから」を飛ばして「設定」へ */
  await page.keyboard.press('ArrowDown');m=await items();assert.equal(m[2].cursor,true);
  /* はじめから（進行なし）→ 確認なしでタイトルが閉じ、作戦 01 へ（物語 ON なら章の扉・プロローグ・航行のどれかが開く） */
  await page.locator('#title .menu button').first().click();
  assert.equal(await page.evaluate(()=>ChaosGame.title.open),false);
  const started=await page.evaluate(()=>!!(ChaosGame.story.busy||document.getElementById('titleCall')?.open||document.getElementById('chapterCard')?.open||document.getElementById('travelDialog')?.open||ChaosGame.running));assert.ok(started,'new game leads into operation 01');
  /* 進行を作る: CR と解放を書き込んで保存 → 開き直すと「続きから」が初期の項目 */
  await open('');await page.evaluate(()=>{const c=ChaosGame.core,a=new DataView(c.memory.buffer,c.saveAddress(),c.saveBytes());a.setUint16(6,12,true);a.setInt32(8,777,true);const bytes=new Uint8Array(c.memory.buffer,c.saveAddress(),c.saveBytes()-4);let crc=~0;for(const b of bytes){crc^=b;for(let j=0;j<8;j++)crc=(crc>>>1)^(0xedb88320&-(crc&1));}a.setUint32(c.saveBytes()-4,(~crc)>>>0,true);if(!c.restoreSave())throw Error('save rejected');ChaosGame.saveLocal()});
  const before=await page.evaluate(k=>localStorage.getItem(k),KEY);
  await open('?title=1');m=await items();assert.equal(m[1].disabled,false);assert.equal(m[1].cursor,true,'progress: continue is the default');
  await page.waitForTimeout(3600);await page.screenshot({path:`${out}/${name}-title-continue.png`});
  /* はじめから（進行あり）→ 確認。やめる＝何も変わらない */
  await page.locator('#title .menu button').first().click();assert.equal(await page.evaluate(()=>ChaosGame.title.mode),'confirm');await page.screenshot({path:`${out}/${name}-title-confirm.png`});
  await page.keyboard.press('Escape');assert.equal(await page.evaluate(()=>ChaosGame.title.mode),'menu');assert.equal(await page.evaluate(k=>localStorage.getItem(k),KEY),before);
  /* 続きから → 格納庫で作戦 12 が選ばれている */
  await page.locator('#title .menu button').nth(1).click();assert.equal(await page.evaluate(()=>[ChaosGame.title.open,+document.getElementById('stage').value].join()),'false,12');
  /* はじめから（はい）→ 前の進行は .previous へ。新しい進行は作戦 1・CR 0 */
  await open('?title=1');await page.locator('#title .menu button').first().click();await page.locator('#title .panel2 button.primary').click();
  assert.equal(await page.evaluate(k=>localStorage.getItem(k+'.previous'),KEY),before,'previous progress kept');
  assert.deepEqual(await page.evaluate(()=>[ChaosGame.setting(0),ChaosGame.setting(1)]),[1,0]);
  /* 設定 → 保管した進行と入れ替え → 作戦 12・CR 777 に戻り、新しい方は .previous に残る */
  await page.evaluate(()=>{ChaosGame.story.cancel?.();for(const d of document.querySelectorAll('dialog[open]'))d.close()});
  await open('?title=1');await page.locator('#title .menu button').nth(2).click();assert.equal(await page.evaluate(()=>ChaosGame.title.mode),'settings');await page.screenshot({path:`${out}/${name}-title-settings.png`});
  await page.getByText('保管した進行と入れ替える').click();
  assert.deepEqual(await page.evaluate(()=>[ChaosGame.setting(0),ChaosGame.setting(1)]),[12,777]);
  const swapped=await page.evaluate(k=>atob(localStorage.getItem(k+'.previous')).length,KEY);assert.ok(swapped>0);
  await page.reload();await page.waitForFunction(()=>window.ChaosGame);assert.deepEqual(await page.evaluate(()=>[ChaosGame.setting(0),ChaosGame.setting(1)]),[12,777],'swap persisted');
  assert.deepEqual(errors,[]);report[name]={ok:true};await page.close();
 }
 fs.writeFileSync(out+'/verification.json',JSON.stringify({checked:'title menu, new game confirmation, previous save kept and restorable, continue stage',report},null,1)+'\n');console.log('Title verified on PC and 390px');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
