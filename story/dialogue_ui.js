/* Browser presentation only: dialogue timing/state and save validation live in C++.
   Layout: header (chapter / operation / moment) → stage (CG or planet backdrop + two portraits)
   → text box (name plate, text, continue mark) → controls. Production notes only appear with
   {debug:true} (Story Lab default), never in the game. */
(function(){'use strict';
const TRIGGER_LABELS={before:'出撃前',start:'作戦開始',important:'戦況',boss:'大型機接近',victory:'作戦成功',defeat:'作戦失敗',after:'帰投',retreat:'敵機離脱',opening:'オープニング',transit:'航行中・船内'};
const CHAPTER_DIGITS='〇一二三四五六七八九十';
function chapterLabel(n){return '第'+(n<=10?CHAPTER_DIGITS[n]:n)+'章'}
window.ChaosDialogueUI=class {
 constructor(core,data,{onSave=()=>{},onAudio=()=>{},voicePlaying=()=>false,debug=true}={}){this.voicePlaying=voicePlaying;
  this.core=core;this.data=data;this.onSave=onSave;this.onAudio=onAudio;this.debug=debug;this.queue=[];this.log=[];this.scene=null;this.actors=[null,null];this.actorExpressions=['neutral','neutral'];this.lastIndex=-1;this.signature='';this.images=new Map();
  this.node=document.createElement('dialog');this.node.id='storyDialog';this.node.setAttribute('aria-label','ストーリー会話');
  this.node.innerHTML='<header class="story-title"><span class="story-chapter"></span><span class="story-where"></span></header>'
   +'<div class="story-stage"><div class="story-backdrop"></div><div class="story-actors"><figure class="left"><img alt=""><i class="story-emit" hidden></i><figcaption></figcaption></figure><figure class="right"><img alt=""><i class="story-emit" hidden></i><figcaption></figcaption></figure></div></div>'
   +'<div class="story-box"><strong class="story-name"></strong><p class="story-text" aria-live="polite"></p><span class="story-more" aria-hidden="true">▼</span></div>'
   +'<p class="story-art-status"></p>'
   +'<div class="story-controls"><button data-story="next" class="story-next">次へ</button><button data-story="auto">オート OFF</button><button data-story="log">ログ</button><button data-story="skip">スキップ</button></div><ol class="story-log" hidden></ol>';
  document.body.append(this.node);
  this.node.querySelector('.story-art-status').hidden=!debug;
  this.node.addEventListener('cancel',e=>e.preventDefault());
  this.node.addEventListener('keydown',e=>{e.stopPropagation();if(e.code==='Space'||e.code==='Enter'){e.preventDefault();this.next()}});
  /* Tapping the picture or the text box advances, like the 次へ button. */
  this.node.querySelector('.story-stage').addEventListener('click',()=>this.next());this.node.querySelector('.story-box').addEventListener('click',()=>this.next());
  this.node.querySelector('[data-story="next"]').onclick=()=>this.next();
  this.node.querySelector('[data-story="auto"]').onclick=()=>{core.storyAuto(!core.storyMetric(6));this.onSave();this.signature='';this.render()};
  this.node.querySelector('[data-story="skip"]').onclick=()=>{core.storySkip();this.finishIfNeeded()};
  this.node.querySelector('[data-story="log"]').onclick=()=>{const n=this.node.querySelector('.story-log');n.hidden=!n.hidden;if(!n.hidden)n.scrollTop=n.scrollHeight};
 }
 get busy(){return !!this.scene||this.queue.length>0;}
 play(id,{replay=false,onDone=()=>{}}={}){if(!this.data.scenes.some(s=>s.id===id)){onDone();return false;}this.queue.push({id,replay,onDone});if(!this.scene)this.begin();return true;}
 heading(scene){
  if(!scene.stage)return [TRIGGER_LABELS.opening,'ASHEN HORIZON'];
  const row=this.data.campaign?.[scene.stage-1],chapter=Math.ceil(scene.stage/10);
  return [chapterLabel(chapter)+(row?.chapter?'　'+row.chapter:''),'作戦 '+String(scene.stage).padStart(2,'0')+(row?.title?'「'+row.title+'」':'')+'　'+(TRIGGER_LABELS[scene.trigger]||scene.trigger)];
 }
 backdrop(scene){
  /* Without an event CG the scene sits over the chapter's planet picture (dimmed). */
  const map=this.data.navigation;if(!map||!scene.stage)return null;
  const planet=map.planets?.[map.chapterPlanets?.[Math.ceil(scene.stage/10)-1]];
  if(!planet||planet.cg==null)return null;const path='cg/'+String(planet.cg).padStart(3,'0')+'.png';
  return this.data.cgs?.[path]||null;
 }
 begin(){const task=this.queue.shift();if(!task)return;const scene=this.data.scenes.find(s=>s.id===task.id);if(!this.core.storyStart(task.id,task.replay?1:0)){task.onDone();if(!this.scene&&this.queue.length)this.begin();return;}
  this.scene=scene;this.task=task;this.actors=[null,null];this.actorExpressions=['neutral','neutral'];this.lastIndex=-1;this.signature='';
  const [chapter,where]=this.heading(scene);this.node.querySelector('.story-chapter').textContent=chapter;this.node.querySelector('.story-where').textContent=where+(this.debug?' / '+scene.status:'');
  this.setBackdrop(this.backdrop(scene),false);
  if(!this.node.open)this.node.showModal();this.node.focus({preventScroll:true});this.render();}
 setBackdrop(url,event){const b=this.node.querySelector('.story-backdrop');b.style.backgroundImage=url?'url('+url+')':'';this.node.classList.toggle('has-cg',!!event);}
 tick(ms){if(!this.scene)return;if(this.core.storyVoice)this.core.storyVoice(this.voicePlaying()?1:0);this.core.storyTick(Math.max(0,Math.min(1000,Math.round(ms))));this.finishIfNeeded();if(this.scene)this.render();}
 next(){if(!this.scene)return;this.core.storyNext();this.finishIfNeeded();if(this.scene)this.render();}
 finishIfNeeded(){if(!this.scene||this.core.storyMetric(0))return;const task=this.task;this.scene=null;this.onAudio(null);this.onSave();if(this.node.open)this.node.close();task.onDone();if(!this.scene&&this.queue.length)this.begin();}
 cancel(){this.queue=[];this.scene=null;this.onAudio(null);this.core.storyCancel();if(this.node.open)this.node.close();}
 image(url){let image=this.images.get(url);if(!image){image=new Image();image.decoding='async';image.src=url;this.images.set(url,image);}return image;}
 render(){const scene=this.scene;if(!scene)return;const i=this.core.storyMetric(1),visible=this.core.storyMetric(2),mouth=this.core.storyMetric(3),signature=scene.id+'/'+i+'/'+visible+'/'+this.core.storyMetric(6)+'/'+mouth;if(signature===this.signature)return;this.signature=signature;const line=scene.lines[i];if(!line)return;const character=this.data.characters.find(c=>c.id===line.speaker);
  if(i!==this.lastIndex){this.lastIndex=i;const position=line.position==='right'?1:line.position==='left'?0:character?.faction===0?0:1;if(this.actors[1-position]?.id===character?.id)this.actors[1-position]=null;this.actors[position]=character;this.actorExpressions[position]=line.expression||'neutral';
   this.log.push({speaker:character?.name||line.speaker,text:line.text});if(this.log.length>200)this.log.shift();
   const ol=this.node.querySelector('.story-log');ol.replaceChildren(...this.log.map(l=>{const li=document.createElement('li'),b=document.createElement('b');b.textContent=l.speaker;li.append(b,document.createTextNode(l.text));return li}));if(!ol.hidden)ol.scrollTop=ol.scrollHeight;
   this.onAudio(line);
   const cg=line.cg&&this.data.cgs?.[line.cg];if(cg)this.setBackdrop(cg,true);
   this.node.classList.toggle('cg-focus',!!cg);
   this.renderActors(line);}
  this.node.querySelector('.story-name').textContent=character?.name||line.speaker;
  this.renderEmission(line,mouth);
  const bytes=new TextEncoder().encode(line.text);this.node.querySelector('.story-text').textContent=new TextDecoder().decode(bytes.subarray(0,visible));
  this.node.classList.toggle('line-complete',visible>=bytes.length);
  const auto=this.node.querySelector('[data-story="auto"]');auto.textContent='オート '+(this.core.storyMetric(6)?'ON':'OFF');auto.classList.toggle('on',!!this.core.storyMetric(6));
  this.node.querySelector('[data-story="skip"]').disabled=scene.lines.slice(i).some(l=>l.skippable===false);
  if(this.debug)this.node.querySelector('.story-art-status').textContent='原画：'+(this.data.portraits[line.speaker]?'実素材':'未制作')+' / '+(this.data.portraitStates?.[line.speaker]?.[line.expression]?'選択表情は実素材あり。':'選択表情差分は未制作。')+(this.data.emissionAnchors?.[line.speaker]?'発話灯あり。':'')+'方向・口・目・ポーズは未制作';
 }
 /* Speech emitters (Codex, story/emission_anchors.json): a cyborg or Null speaker has no mouth to animate,
    so a light at its comms port pulses with the same mouth value (storyMetric 3) the C++ dialogue drives. */
 renderEmission(line,mouth){const figures=this.node.querySelectorAll('.story-actors figure');
  for(let side=0;side<2;side++){const actor=this.actors[side],light=figures[side].querySelector('.story-emit'),anchor=actor&&this.data.emissionAnchors?.[actor.id];
   if(!anchor||figures[side].classList.contains('missing')||figures[side].classList.contains('pending')){light.hidden=true;continue;}
   light.hidden=false;light.style.left=(anchor.x/1.6)+'%';light.style.top=(anchor.y/1.6)+'%';light.style.width=(anchor.radius*2/1.6)+'%';light.style.setProperty('--emit',anchor.color);
   const level=actor.id===line.speaker?mouth:0;light.style.opacity=level>0?String(.45+level*.065):'.18';light.style.transform='translate(-50%,-50%) scaleX('+(.65+level*.07)+')';}
 }
 renderActors(line){const figures=this.node.querySelectorAll('.story-actors figure');
  for(let side=0;side<2;side++){const actor=this.actors[side],figure=figures[side],img=figure.querySelector('img');figure.classList.toggle('speaking',actor?.id===line.speaker);figure.classList.toggle('empty',!actor);figure.querySelector('figcaption').textContent=actor?.name||'';
   if(!actor){img.removeAttribute('src');continue;}
   const url=this.data.portraitStates?.[actor.id]?.[this.actorExpressions[side]]||this.data.portraits[actor.id];
   const pending=!url&&actor.portraitStatus==='pending';/* a new character waiting for art: a shadow and the name */figure.classList.toggle('pending',pending);figure.classList.toggle('missing',!url&&!pending);if(!url){img.removeAttribute('src');img.alt=actor.name+(pending?'（立ち絵準備中）':'（立ち絵なし）');continue;}
   this.image(url);if(img.getAttribute('src')!==url)img.src=url;img.alt=actor.name;}
 }
};
const style=document.createElement('style');style.textContent=`
#storyDialog{width:min(860px,96vw);max-width:none;box-sizing:border-box;background:#10161d;color:#eef0f2;border:1px solid #9c8461;padding:0;max-height:96vh;max-height:96dvh;overflow:auto;text-align:left;font-family:"Hiragino Sans","Noto Sans JP","Noto Sans CJK JP","Yu Gothic UI",system-ui,sans-serif;box-shadow:0 12px 48px #000a}
#storyDialog::backdrop{background:#000d}
#storyDialog:focus{outline:none}
.story-title{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline;padding:10px 16px 8px;border-bottom:1px solid #2b3440;font-size:13px;letter-spacing:.04em}
.story-chapter{color:#e5c593;font-weight:700}.story-where{color:#aab6c3}
.story-stage{position:relative;height:min(52vh,calc(min(860px,96vw)*.5625));height:min(52dvh,calc(min(860px,96vw)*.5625));overflow:hidden;background:#0b1118;cursor:pointer}
.story-backdrop{position:absolute;inset:0;background:#0b1118 center/cover no-repeat;filter:brightness(.42) saturate(.8);transition:filter .35s}
#storyDialog.has-cg .story-backdrop{filter:brightness(.62)}#storyDialog.cg-focus .story-backdrop{filter:none}
.story-actors{position:absolute;inset:0;display:flex;justify-content:space-between;align-items:flex-end;padding:0 4%;transition:opacity .3s}
#storyDialog.cg-focus .story-actors{opacity:0}
/* The speaker is shown by light only. Scaling the speaker up and the listener down made the two portraits
   pump forward and back on every line (the opening alternates sides each line). */
.story-actors figure{position:relative;margin:0;width:min(34%,260px);transition:opacity .25s ease-out,filter .25s ease-out;opacity:.6;filter:brightness(.7)}
.story-actors figure.speaking{opacity:1;filter:none}.story-actors figure.empty{visibility:hidden}
.story-actors img{display:block;width:100%;aspect-ratio:1;object-fit:contain;-webkit-mask-image:linear-gradient(#000 78%,transparent);mask-image:linear-gradient(#000 78%,transparent)}
.story-actors figure.missing img,.story-actors figure.pending img{visibility:hidden}.story-actors figure.pending::before{content:'';position:absolute;left:22%;right:22%;top:18%;bottom:8%;background:radial-gradient(circle at 50% 22%,#3a4450 0 17%,transparent 18%),radial-gradient(ellipse at 50% 100%,#3a4450 0 48%,transparent 49%);opacity:.85}.story-actors figure.missing::before{content:'立ち絵なし';position:absolute;inset:40% 0 auto;text-align:center;color:#99a5b1;font-size:13px}
.story-actors .story-emit{position:absolute;aspect-ratio:2/1;border-radius:50%;background:var(--emit);box-shadow:0 0 6px 2px var(--emit);pointer-events:none;transition:opacity .06s linear}
.story-actors figcaption{position:absolute;left:0;right:0;bottom:6px;text-align:center;font-size:12px;color:#dfe5ea;text-shadow:0 1px 3px #000}
.story-box{position:relative;padding:12px 18px 14px;min-height:6.6em;border-top:2px solid #9c8461;background:linear-gradient(#18212b,#121920);cursor:pointer}
.story-name{display:inline-block;color:#f0cf98;font-size:15px;letter-spacing:.06em;margin-bottom:4px}
.story-text{margin:0;font-size:clamp(16px,2.1vw,19px);line-height:1.85;min-height:3.7em;white-space:pre-wrap;overflow-wrap:anywhere;line-break:strict;color:#f2f4f6}
.story-more{position:absolute;right:16px;bottom:10px;color:#e5c593;font-size:12px;opacity:0}
#storyDialog.line-complete .story-more{opacity:1;animation:storyMore 1s steps(2) infinite}@keyframes storyMore{50%{transform:translateY(3px)}}
.story-art-status{margin:0;padding:4px 16px;font-size:11px;color:#8b98a5}
.story-controls{display:flex;gap:8px;padding:8px 16px 12px;flex-wrap:wrap}
.story-controls button{min-height:40px;padding:8px 14px;background:#222c37;color:#e8ecef;border:1px solid #56636f;font:inherit;font-size:14px;cursor:pointer}
.story-controls .story-next{background:#2e4250;border-color:#7fb2c0;min-width:96px}
.story-controls [data-story="skip"]{margin-left:auto}.story-controls button.on{border-color:#7fd6a4;color:#a6f0c4}.story-controls button:disabled{opacity:.4}
.story-log{margin:0 16px 14px;max-height:30vh;overflow:auto;padding:8px 8px 8px 28px;line-height:1.7;background:#0b1015;border:1px solid #2b3440;font-size:14px}.story-log b{color:#e5c593;margin-right:.6em;font-weight:600}
@media (max-width:600px){#storyDialog{width:100vw;max-height:100dvh;margin:auto 0 0;border-width:1px 0 0}.story-stage{height:min(42dvh,75vw)}.story-actors figure{width:44%}.story-box{padding:10px 14px 12px}.story-controls{padding:6px 10px 10px;gap:6px}.story-controls button{flex:1;padding:8px 6px}.story-controls [data-story="skip"]{margin-left:0}}
`;document.head.append(style);
})();
