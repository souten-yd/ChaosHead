// 機体ラボ「戦闘の機体」の確かめ（preview/index.html）。音は無い頁。ヘッドレスで開き、
// - 関節つきの機体の全部（勢力ごとの機体 × 待機・移動・攻撃 3 種）が、例外なく描けて、止め絵でないこと
// - 戦闘の順（物語の配置 → 勢力の機体 → Arc Index → 共通の芯）のどれで描いたかが、500 体すべてで表と合うこと
// - 物語の配置（Codex の roster）が、置かれた作戦で絵として出ること
// - 一覧が止め絵で、見えている札しか描いていないこと。絞り込み・検索・コマ送り。PC 幅とスマホ幅（390px）
// を確かめ、evidence/lab/ に撮る。使い方: NODE_PATH=<playwright のある node_modules> node tools/verify_rig_lab.cjs
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..'),out=path.join(root,'evidence/lab');fs.mkdirSync(out,{recursive:true});
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio']});
try{
 const page=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[],requests=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});page.on('request',r=>requests.push(r.url()));
 await page.goto(pathToFileURL(path.join(root,'preview/index.html')).href);
 await page.waitForFunction(()=>window.BattleLab&&BattleLab.selection.entry,null,{timeout:60000});
 // Codex の試験場（design/faction-mechanics/lab.js）と同じ数の機体があること
 const sources=fs.readdirSync(path.join(root,'design/faction-mechanics')).filter(f=>f.endsWith('.js')).map(f=>fs.readFileSync(path.join(root,'design/faction-mechanics',f),'utf8')).join('\n');
// 勢力の関節つきの機体（faction rig）は既定で off（game/faction-rigs.js の切り替え）。off のとき: 一覧に rig・lab が無く、500 体は芯・Arc で出る
 const rigsOn=await page.evaluate(()=>LabBattle.drawFactionRig.enabled);
 const declared=new Set(sources.match(/\bid: ?'[a-z0-9-]+'/g)).size;
 const counts=await page.evaluate(()=>{const n=k=>BattleLab.entries.filter(e=>e.kind===k).length;return {entries:BattleLab.entries.length,rigTotal:BattleLab.rigTotal,rig:n('rig'),lab:n('lab'),codex:n('codex'),arc:n('arc'),core:n('core'),unresolved:[...LabBattle.drawFactionRig.rigs].filter(([,r])=>!r.unit).map(([k])=>k)}});
 if(rigsOn){assert.equal(counts.rigTotal,declared,'関節つきの機体の数が design/faction-mechanics と合わない');assert.equal(counts.rig+counts.lab,counts.rigTotal)}
 else{assert.equal(counts.rigTotal,0);assert.equal(counts.rig,0);assert.equal(counts.lab,0,'試験場のみの機体が一覧に出ている');assert(counts.arc+counts.core===500,'rig だった機体が芯で出ていない');assert.equal(await page.locator('#blKinds button[data-value=lab]').count(),0);assert.equal(await page.locator('#blKinds button[data-value=rig]').count(),0)}
 assert.equal(counts.rig+counts.arc+counts.core,500);assert(counts.codex>0);assert.deepEqual(counts.unresolved,[],'game/faction-rigs.js に、機体の無い登録がある');
 await page.click('#blPause');
 // 物語の配置の絵と Arc Index の読み込みを待つ（戦闘と同じく、読めるまでは次の描き方で描く）
 await page.evaluate(async()=>{await LabBattle.arcIndexRig.loaded;await Promise.all(Object.values(LabBattle.CODEX.sprites).map(s=>{if(!s.image){s.image=new Image();s.image.src=s.src}return s.image.decode()}))});
 // 全項目 × 全動作 × 4 つの時点: 描けること・絵が出ること・動くこと
 const sweep=await page.evaluate(()=>{
  const canvas=document.getElementById('blStage'),g=canvas.getContext('2d',{willReadFrequently:true}),bad=[],paths={};let draws=0,motions=0,zoomMotions=0;
  const sample=()=>{const d=g.getImageData(0,0,canvas.width,canvas.height).data;let h=0;for(let i=0;i<d.length;i+=28)h=(h*31+d[i]+d[i+1]*3+d[i+2]*7)|0;return h};
  const run=(e,label)=>{for(let i=0;i<BattleLab.motions.length;i++){BattleLab.setMotion(i);motions++;const m=BattleLab.motions[i],len=BattleLab.length(),seen=new Set();
    for(const q of [.12,.41,.58,.83]){try{BattleLab.seek(len*q);draws++;seen.add(sample())}catch(error){bad.push(label+' '+m.label+': '+error.message)}}
    paths[BattleLab.path]=(paths[BattleLab.path]||0)+1;
    // 関節つきの機体は、どの動きも止め絵ではない
    if((BattleLab.path==='rig'||BattleLab.path==='lab')&&seen.size<2)bad.push(label+' '+m.label+': 止め絵');
    if(m.mode!=null)zoomMotions++}};
  // 背景だけの絵（比べる元）
  for(const e of BattleLab.entries){BattleLab.select(e.id);
   if(e.type==='unit'){const want=BattleLab.expectedPath({unit:e.unit,index:e.index,stage:0,boss:false,attack:BattleLab.motions[0].attack||0});BattleLab.seek(100);if(BattleLab.path!==want)bad.push(e.id+': '+BattleLab.path+' != '+want)}
   run(e,e.id);
   if(e.type==='unit'&&e.rig){BattleLab.setView('zoom');run(e,e.id+' 拡大');BattleLab.setView('battle')}}
  // 物語の配置: 置かれた作戦を選ぶと roster の絵で描く。置かれていない作戦では元の描き方
  let placed=0;for(const e of BattleLab.entries){if(e.type!=='unit')continue;for(const a of BattleLab.appear[e.index]){const st=LabBattle.CODEX.stages[a.stage],id=st&&(a.boss?st.boss:st.skins&&st.skins[e.index]);
    BattleLab.select(e.id,{stage:a.stage,boss:a.boss});BattleLab.seek(100);draws++;if(id){placed++;if(BattleLab.path!=='codex')bad.push(e.id+' 作戦 '+a.stage+': 配置の絵が出ない')}else if(BattleLab.path==='codex')bad.push(e.id+' 作戦 '+a.stage+': 配置が無いのに roster の絵')}}
  return {draws,motions,zoomMotions,placed,paths,bad};
 });
 assert.deepEqual(sweep.bad.slice(0,20),[]);assert.equal(sweep.zoomMotions,counts.rigTotal*5,'関節つきの機体の動き（機体 × 5）');assert(sweep.placed>0);
 // 画面: 一覧は止め絵で、見えている札だけ canvas を持つ
 await page.evaluate(()=>{BattleLab.pause(false);BattleLab.select((BattleLab.entries.find(e=>e.kind==='rig')||BattleLab.entries.find(e=>e.kind==='codex')).id)});await page.waitForTimeout(400);
 const live=await page.evaluate(()=>[...document.querySelectorAll('#blGrid canvas')].filter(c=>c.width>0).length);assert(live>0&&live<140,'描いている札 '+live);
 // 絞り込み・検索
 const shown=async()=>page.evaluate(()=>[...document.querySelectorAll('#blGrid .bl-card')].filter(c=>!c.hidden).length);
 if(rigsOn){await page.click('#blKinds button[data-value=lab]');assert.equal(await shown(),counts.lab)}
 await page.click('#blKinds button[data-value=codex]');assert.equal(await shown(),counts.codex);
 await page.click('#blKinds button[data-value=all]');await page.click('#blFactions button[data-value=enemy-iron]');const iron=await shown();assert(iron>=30&&iron<counts.entries);
 await page.click('#blFactions button[data-value=all]');
 if(rigsOn){await page.fill('#blSearch','ゲージランナー');assert.equal(await shown(),1);
 await page.click('#blGrid .bl-card:not([hidden])');assert.match(await page.locator('#blInfo h3').innerText(),/ゲージランナー/);assert.match(await page.locator('#blNote').innerText(),/関節つき/)}
 else{const name=await page.evaluate(()=>BattleLab.entries.find(e=>e.id==='u:enemy-iron-00').name);await page.fill('#blSearch',name);assert(await shown()>=1);await page.click('#blGrid .bl-card:not([hidden])');assert.notEqual(await page.evaluate(()=>BattleLab.path),'rig');assert.doesNotMatch(await page.locator('#blNote').innerText(),/勢力の関節つき/)}
 await page.fill('#blSearch','');
 // 動きの切り替え・コマ送り・速さ
 const buttons=await page.locator('#blMotions button').allInnerTexts();assert.equal(buttons.length,rigsOn?7:6);assert(buttons.includes('被弾')&&buttons.includes('撃破'));
 await page.click('#blMotions button:nth-child(3)');await page.click('#blPause');const f0=await page.locator('#blFrame').innerText();await page.click('#blStep');const f1=await page.locator('#blFrame').innerText();assert.notEqual(f0,f1);await page.click('#blBack');assert.equal(await page.locator('#blFrame').innerText(),f0);
 if(rigsOn){await page.selectOption('#blView','zoom');assert.equal(await page.locator('#blMotions button').count(),5);await page.selectOption('#blView','battle')}
 await page.click('#blPause');
 await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:path.join(out,'rig-lab-pc.png')});
 // 物語の配置を 1 つ撮る
 await page.click('#blKinds button[data-value=codex]');await page.click('#blGrid .bl-card:not([hidden])');await page.waitForTimeout(300);assert.match(await page.locator('#blNote').innerText(),/物語の配置/);await page.screenshot({path:path.join(out,'rig-lab-roster-pc.png')});
 await page.fill('#blSearch','');await page.click('#blKinds button[data-value='+(rigsOn?'lab':'core')+']');await page.click('#blGrid .bl-card:not([hidden])');await page.click('#blMotions button:nth-child(4)');await page.evaluate(()=>{BattleLab.pause(true);BattleLab.seek(1250)});await page.screenshot({path:path.join(out,'rig-lab-zoom-pc.png')});await page.evaluate(()=>BattleLab.pause(false));
 await page.click('#blKinds button[data-value=all]');
 // スマホ幅
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'横にはみ出す');
 await page.evaluate(()=>{BattleLab.select((BattleLab.entries.find(e=>e.kind==='rig')||BattleLab.entries.find(e=>e.kind==='core')).id);BattleLab.setMotion(2);window.scrollTo(0,0)});await page.waitForTimeout(300);await page.screenshot({path:path.join(out,'rig-lab-sp.png')});
 await page.evaluate(()=>document.getElementById('blGrid').scrollIntoView());await page.waitForTimeout(400);await page.screenshot({path:path.join(out,'rig-lab-list-sp.png')});
 const small=await page.evaluate(()=>[...document.querySelectorAll('#battleLab button')].filter(b=>b.offsetParent&&!b.closest('.bl-stages')&&b.getBoundingClientRect().height<34).length);assert.equal(small,0,'押しにくい釦');
 assert.deepEqual(errors,[]);assert(!requests.some(u=>/^https?:/.test(u)));
 const result={...counts,draws:sweep.draws,motions:sweep.motions,rigMotions:sweep.zoomMotions,placedLooks:sweep.placed,paths:sweep.paths,liveThumbnails:live,mobileFits:true,browserErrors:errors,bytes:fs.statSync(path.join(root,'preview/index.html')).size};
 fs.writeFileSync(path.join(out,'rig-lab.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
