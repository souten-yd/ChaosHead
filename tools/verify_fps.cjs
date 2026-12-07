/* 画面ごとのフレーム時間を測る道具（見た目を変える前後で比べるためのもの）。
   目的: デザインの変更が FPS を悪くしていないことを、同じ条件の数字で確かめる。
   条件: pc = 1440x900、sp = 390x844（DPR 3・タッチ）＋ CDP の Emulation.setCPUThrottlingRate 4。音は鳴らさない。
   測るもの: requestAnimationFrame の間隔（平均 FPS・p95）と、主スレッドの仕事量（CDP Performance.getMetrics の
   TaskDuration・LayoutDuration・RecalcStyleDuration を 1 フレームあたりの ms に直したもの）と、ブラウザの
   全プロセスの CPU 時間（SystemInfo.getProcessInfo。描画の合成・ラスタライズも含む）。ヘッドレスの
   rAF は 60Hz で頭打ちなので、差は主に「1 フレームの仕事量」に出る。
   使い方: node tools/verify_fps.cjs [--label 名前] [--out 出力.json] [--runs 3] [--only pc|sp] [--strict]
   既定は測って表を出すだけ（機械の負荷で揺れるので落とさない）。--strict のときだけ、スマホ条件で
   平均 30fps を割る画面があれば終了コード 1。 */
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),args=process.argv.slice(2),opt=(k,d)=>{const i=args.indexOf('--'+k);return i>=0?args[i+1]:d};
const label=opt('label','run'),runs=+opt('runs',3),only=opt('only',''),strict=args.includes('--strict'),out=opt('out','');
const PROFILES=[['pc',{viewport:{width:1440,height:900}},1],['sp',{viewport:{width:390,height:844},deviceScaleFactor:3,isMobile:true,hasTouch:true},4]].filter(p=>!only||p[0]===only);
const median=a=>{const s=[...a].sort((x,y)=>x-y);return s[Math.floor(s.length/2)]};
const round=(v,n=1)=>Math.round(v*10**n)/10**n;

let system=null;
async function sample(page,cdp,ms){
 const pick=async()=>{const m=Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(m=>[m.name,m.value]));try{m.cpu=(await system.send('SystemInfo.getProcessInfo')).processInfo.reduce((s,p)=>s+p.cpuTime,0)}catch(e){m.cpu=0}return m};
 const a=await pick();
 const deltas=await page.evaluate(ms=>new Promise(done=>{const d=[];let last=0,t0=0;const f=now=>{if(!t0)t0=now;else d.push(now-last);last=now;if(now-t0<ms)requestAnimationFrame(f);else done(d)};requestAnimationFrame(f)}),ms);
 const b=await pick(),n=deltas.length||1,sorted=[...deltas].sort((x,y)=>x-y),mean=deltas.reduce((s,v)=>s+v,0)/n;
 return {cpu:(b.cpu-a.cpu)*1000/n,fps:1000/mean,p95:sorted[Math.min(n-1,Math.floor(n*.95))],max:sorted[n-1],task:(b.TaskDuration-a.TaskDuration)*1000/n,script:(b.ScriptDuration-a.ScriptDuration)*1000/n,layout:(b.LayoutDuration-a.LayoutDuration)*1000/n,style:(b.RecalcStyleDuration-a.RecalcStyleDuration)*1000/n,frames:n};
}
const quiet=page=>page.evaluate(()=>{ChaosGame.sound.muted=true;ChaosGame.sound.stop();ChaosGame.sound.playEffect=()=>{};ChaosGame.sound.playBgm=()=>{};ChaosGame.sound.playScene=()=>{}});
const SCENES={
 /* タイトル: 入場の演出（最初の 4 秒）と、落ち着いた後 */
 'title-intro':async(page,cdp)=>{await page.goto('file://'+root+'/game/index.html?title=1');await page.waitForFunction(()=>window.ChaosGame&&ChaosGame.title.open);await quiet(page);return sample(page,cdp,3500)},
 'title':async(page,cdp)=>{await page.waitForTimeout(1500);return sample(page,cdp,5000)},
 /* 格納庫・編成 */
 'hangar':async(page,cdp)=>{await page.goto('file://'+root+'/game/index.html');await page.waitForFunction(()=>window.ChaosGame);await quiet(page);await page.waitForTimeout(800);return sample(page,cdp,4000)},
 /* 戦闘の最中: 演習（作戦 5・最終装備・ボスあり）を AUTO で。開始 3 秒後から 6 秒 */
 'battle':async(page,cdp)=>{await page.evaluate(()=>{document.getElementById('storyMode').checked=false;ChaosGame.start(true);document.getElementById('auto').click()});await quiet(page);await page.waitForTimeout(3000);const r=await sample(page,cdp,6000);r.draw=await page.evaluate(()=>{const s=ChaosGame.frameStats;return s.reduce((a,b)=>a+b,0)/Math.max(1,s.length)});r.ended=await page.evaluate(()=>!!ChaosGame.metrics[5]);return r},
 /* 物語の再生: 序章をオートで（文字送りと立ち絵の切り替えが続く状態） */
 'story':async(page,cdp)=>{await page.evaluate(()=>{ChaosGame.returnHangar();for(const d of document.querySelectorAll('dialog[open]'))d.close();ChaosGame.story.play(800,{replay:true});if(!ChaosGame.core.storyMetric(6))document.querySelector('[data-story="auto"]').click()});await quiet(page);await page.waitForTimeout(1200);return sample(page,cdp,6000)},
 /* 勝敗の画面: 戦闘の上に結果のダイアログが出ている状態 */
 'result':async(page,cdp)=>{await page.evaluate(()=>{ChaosGame.story.cancel();document.getElementById('storyMode').checked=false;ChaosGame.start(true);for(let i=0;i<20000&&!ChaosGame.metrics[5];i++)ChaosGame.core.tick(32);ChaosGame.advance(32)});await page.waitForSelector('#result[open]',{timeout:15000});await page.waitForTimeout(600);return sample(page,cdp,3000)},
 /* 航行: 作戦 21（恒星間の移動。約 3.4 秒で船内の会話に入る）の出発直後から 2.8 秒 */
 'travel':async(page,cdp)=>{await page.evaluate(()=>{document.getElementById('result').close();ChaosGame.returnHangar();const c=ChaosGame.core,a=new DataView(c.memory.buffer,c.saveAddress(),c.saveBytes());a.setUint16(6,30,true);const bytes=new Uint8Array(c.memory.buffer,c.saveAddress(),c.saveBytes()-4);let crc=~0;for(const x of bytes){crc^=x;for(let j=0;j<8;j++)crc=(crc>>>1)^(0xedb88320&-(crc&1));}a.setUint32(c.saveBytes()-4,(~crc)>>>0,true);if(!c.restoreSave())throw Error('save rejected');document.getElementById('storyMode').checked=true;const s=document.getElementById('stage');s.value=21;s.onchange();ChaosGame.start(false,0,true)});await page.waitForSelector('#travelDialog[open]');await page.waitForTimeout(200);const r=await sample(page,cdp,2800);await page.evaluate(()=>{ChaosGame.story.cancel();ChaosGame.core.navCancel();for(const d of document.querySelectorAll('dialog[open]'))d.close()});return r},
};
(async()=>{const browser=await chromium.launch({headless:true,args:['--no-sandbox','--mute-audio']}),table={};system=await browser.newBrowserCDPSession();
 try{for(let run=0;run<runs;run++)for(const [name,context,throttle] of PROFILES){const ctx=await browser.newContext(context),page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
   const cdp=await ctx.newCDPSession(page);await cdp.send('Performance.enable');await cdp.send('Emulation.setCPUThrottlingRate',{rate:throttle});
   for(const [scene,fn] of Object.entries(SCENES)){const r=await fn(page,cdp);(table[name+'/'+scene]??=[]).push(r)}
   if(errors.length)throw Error('page errors: '+errors.join(' | '));await ctx.close()}
 }finally{await browser.close()}
 const result={label,date:new Date().toISOString().slice(0,10),runs,conditions:{pc:'1440x900',sp:'390x844 DPR3 + CPU throttle 4'},scenes:{}};
 for(const [key,list] of Object.entries(table)){const m=k=>round(median(list.map(r=>r[k])),2);result.scenes[key]={fps:m('fps'),cpu:m('cpu'),p95:m('p95'),max:m('max'),task:m('task'),script:m('script'),layout:m('layout'),style:m('style'),...(list[0].draw!=null?{draw:m('draw')}:{})}}
 console.log(`| 画面 | 平均 FPS | p95 (ms) | 最大 (ms) | 主スレッド (ms/フレーム) | うち script | layout | style | 全プロセス CPU (ms/フレーム) |`);console.log('|---|---|---|---|---|---|---|---|---|');
 for(const [k,v] of Object.entries(result.scenes))console.log(`| ${k} | ${v.fps.toFixed(1)} | ${v.p95.toFixed(1)} | ${v.max.toFixed(1)} | ${v.task.toFixed(2)} | ${v.script.toFixed(2)} | ${v.layout.toFixed(2)} | ${v.style.toFixed(2)} | ${v.cpu.toFixed(2)} |`);
 if(out){fs.mkdirSync(path.dirname(path.resolve(out)),{recursive:true});fs.writeFileSync(out,JSON.stringify(result,null,1)+'\n')}
 if(strict){const slow=Object.entries(result.scenes).filter(([k,v])=>k.startsWith('sp/')&&v.fps<30);if(slow.length){console.error('30fps を割った画面: '+slow.map(([k,v])=>k+' '+v.fps).join(', '));process.exit(1)}}
})().catch(e=>{console.error(e);process.exit(1)});
