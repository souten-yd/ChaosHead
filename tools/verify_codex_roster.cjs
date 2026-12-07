/* Codex roster on the battlefield (story/roster_placement.json → DATA.codexRoster, game/app.js drawCodex*).
   For every placed stage: start the battle (story off), run AUTO until the placed boss / unit types are on the
   field, check the painting is the one drawn, and save a screenshot to story/evidence/codex-roster/.
   The screenshots are what a person looks at for size, ground contact and fit with the stage. */
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),out=root+'/story/evidence/codex-roster';
fs.mkdirSync(out,{recursive:true});
const only=process.argv.slice(2).map(Number).filter(Boolean);
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox']});const summary={};try{
 const page=await browser.newPage({viewport:{width:1280,height:900}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('file://'+root+'/game/index.html');await page.waitForFunction(()=>window.ChaosGame&&ChaosGame.core&&!document.getElementById('start').disabled);
 await page.evaluate(()=>{const s=ChaosGame.sound;s.muted=true;s.stop();s.playEffect=()=>null;s.playBgm=async()=>null;s.playScene=async()=>null;s.playTrack=async()=>null;
  /* test harness only: a sealed save with credits and every stage unlocked, then upgrades through the game's own purchase path */
  const c=ChaosGame.core,a=new DataView(c.memory.buffer,c.saveAddress(),c.saveBytes());a.setInt32(8,2000000,true);a.setUint16(6,100,true);
  const bytes=new Uint8Array(c.memory.buffer,c.saveAddress(),c.saveBytes()-4);let crc=~0;for(const b of bytes){crc^=b;for(let j=0;j<8;j++)crc=(crc>>>1)^(0xedb88320&-(crc&1));}a.setUint32(c.saveBytes()-4,(~crc)>>>0,true);
  if(!c.restoreSave())throw Error('harness save rejected');/* half the unit upgrades: strong enough to bring out the large unit, slow enough that every enemy type is sent */for(let category=0;category<7;category++)for(let slot=0;slot<10;slot++)for(let n=0;n<2;n++)c.buyUpgrade(category,slot);
  document.getElementById('storyMode').checked=false;});
 const placement=JSON.parse(fs.readFileSync(root+'/story/roster_placement.json','utf8'));
 /* stages without a large unit first, on half upgrades (every enemy type gets sent); then everything bought, so the
    large unit's 55% threshold is reached before the player's base falls */
 const order=Object.entries(placement.stages).sort((x,y)=>(!!x[1].boss-!!y[1].boss)||(+x[0]-+y[0]));let full=false;
 for(const [stage,row] of order){if(only.length&&!only.includes(+stage))continue;
  if(row.boss&&!full){full=true;await page.evaluate(()=>{const c=ChaosGame.core;for(let f=0;f<10;f++){c.chooseFortress(f);while(c.buyUpgrade(0,0));}c.chooseFortress(0);for(let category=0;category<7;category++)for(let slot=0;slot<10;slot++)while(c.buyUpgrade(category,slot));});}
  /* which enemy types are sent is drawn by the kernel's spawn roll: a battle can end before one appears, so try up to 3 times */
  let result;for(let attempt=0;attempt<3;attempt++){result=await page.evaluate(async({stage,row})=>{const g=ChaosGame;if(g.running)g.returnHangar();document.getElementById('stage').value=String(stage);
   const option=document.querySelector(`#stage option[value="${stage}"]`);if(option)option.disabled=false;g.start(false);
   if(!g.running)throw Error('stage '+stage+' did not start');if(g.story.busy)g.story.cancel();g.core.toggleAuto();
   const data=DATA.codexRoster,seen=new Set(),where={},want=new Set(Object.keys(data.stages[stage].skins||{}).map(Number));let boss=null;
   for(let i=0;i<9000;i++){g.advance(64);if(g.story.busy)g.story.cancel();
    const v=new DataView(g.core.memory.buffer),base=g.core.unitAddress();
    for(let k=0;k<64;k++){const p=base+k*80;if(!v.getUint32(p,true))continue;const index=v.getUint32(p+8,true),side=v.getUint32(p+12,true),isBoss=v.getUint32(p+36,true),state=v.getUint32(p+20,true);
     if(side!==1||state===4)continue;if(isBoss)boss={x:v.getFloat32(p+56,true),index};else if(want.has(index)){seen.add(index);where[index]=v.getFloat32(p+56,true)}}
    const bossDone=!row.boss||boss,skinsDone=[...want].every(x=>seen.has(x));if(bossDone&&skinsDone&&i>10)break;if(g.metrics[5])break}
   const xs=Object.values(where);return {boss,seen:[...seen],want:[...want],front:xs.length?Math.max(...xs):null,done:g.metrics[5],time:g.metrics[4]}},{stage,row});
   if((!row.boss||result.boss)&&result.want.every(x=>result.seen.includes(x)))break;}
  /* frame the subject: the boss, else the enemy base for a base-only stage, else the front */
  await page.evaluate(({row,result})=>{const g=ChaosGame,w=g.view.w;const target=result.boss?result.boss.x-w*.5:result.front!=null?result.front-w*.55:row.base?1200-w:null;if(target==null)return;
   const steps=Math.round((target-g.camera)/140);for(let i=0;i<Math.abs(steps);i++)document.getElementById(steps>0?'panRight':'panLeft').click();},{row,result});
  await page.waitForTimeout(150);
  const drawn=await page.evaluate(()=>{const g=ChaosGame,data=DATA.codexRoster,st=data.stages[g.metrics[13]];return {stage:g.metrics[13],hasBase:!!st.base,images:Object.values(data.sprites).filter(s=>s.image&&s.image.complete).length}});
  await page.locator('#arena').screenshot({path:`${out}/stage-${String(stage).padStart(3,'0')}.png`});
  if(row.base){await page.evaluate(()=>{const g=ChaosGame;for(let i=0;i<12;i++)document.getElementById('panRight').click()});await page.waitForTimeout(150);await page.locator('#arena').screenshot({path:`${out}/stage-${String(stage).padStart(3,'0')}-base.png`});}
  summary[stage]={...row,result,drawn};
  if(row.boss)assert(result.boss,`stage ${stage}: the large unit never appeared `+JSON.stringify(result));
  for(const index of result.want)assert(result.seen.includes(index),`stage ${stage}: unit ${index} never appeared `+JSON.stringify(result));
  assert.equal(drawn.stage,+stage);
 }
 assert.deepEqual(errors,[]);
 fs.writeFileSync(out+'/summary.json',JSON.stringify(summary,null,1)+'\n');console.log(Object.keys(summary).length+' stages shot; errors: 0');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
