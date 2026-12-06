/* Browser presentation only: dialogue timing/state and save validation live in C++. */
(function(){'use strict';
window.ChaosDialogueUI=class {
 constructor(core,data,{onSave=()=>{},onAudio=()=>{}}={}){
  this.core=core;this.data=data;this.onSave=onSave;this.onAudio=onAudio;this.queue=[];this.log=[];this.drawnPortraits=[null,null];this.scene=null;this.actors=[null,null];this.actorExpressions=['neutral','neutral'];this.node?.querySelector('.story-actors')?.style.removeProperty('background-image');this.lastIndex=-1;this.signature="";
  this.node=document.createElement('dialog');this.node.id='storyDialog';this.node.setAttribute('aria-label','ストーリー会話');this.node.innerHTML='<div class="story-title"></div><div class="story-actors"><figure><canvas width="160" height="160"></canvas><figcaption></figcaption></figure><figure><canvas width="160" height="160"></canvas><figcaption></figcaption></figure></div><strong class="story-name"></strong><p class="story-text"></p><p class="story-art-status"></p><div class="story-controls"><button data-story="next">次へ</button><button data-story="auto">オート OFF</button><button data-story="skip">スキップ</button><button data-story="log">ログ</button></div><ol class="story-log" hidden></ol>';
  document.body.append(this.node);this.node.addEventListener('cancel',e=>e.preventDefault());this.node.addEventListener('keydown',e=>{e.stopPropagation();if(e.code==='Space'||e.code==='Enter'){e.preventDefault();this.next()}});
  this.node.querySelector('[data-story="next"]').onclick=()=>this.next();this.node.querySelector('[data-story="auto"]').onclick=()=>{core.storyAuto(!core.storyMetric(6));this.onSave();this.render()};this.node.querySelector('[data-story="skip"]').onclick=()=>{core.storySkip();this.finishIfNeeded()};this.node.querySelector('[data-story="log"]').onclick=()=>{const n=this.node.querySelector('.story-log');n.hidden=!n.hidden};
 }
 get busy(){return !!this.scene||this.queue.length>0;}
 play(id,{replay=false,onDone=()=>{}}={}){if(!this.data.scenes.some(s=>s.id===id)){onDone();return false;}this.queue.push({id,replay,onDone});if(!this.scene)this.begin();return true;}
 begin(){const task=this.queue.shift();if(!task)return;const scene=this.data.scenes.find(s=>s.id===task.id);if(!this.core.storyStart(task.id,task.replay?1:0)){task.onDone();return;}this.scene=scene;this.task=task;this.actors=[null,null];this.actorExpressions=['neutral','neutral'];this.node?.querySelector('.story-actors')?.style.removeProperty('background-image');this.lastIndex=-1;this.signature="";this.node.querySelector('.story-title').textContent=(scene.stage?'作戦 '+scene.stage+' / ':'')+scene.trigger+' / '+scene.status;if(!this.node.open)this.node.showModal();this.render();}
 tick(ms){if(!this.scene)return;this.core.storyTick(Math.max(0,Math.min(1000,Math.round(ms))));this.finishIfNeeded();if(this.scene)this.render();}
 next(){if(!this.scene)return;this.core.storyNext();this.finishIfNeeded();if(this.scene)this.render();}
 finishIfNeeded(){if(!this.scene||this.core.storyMetric(0))return;const task=this.task;this.scene=null;this.onSave();if(this.node.open)this.node.close();task.onDone();if(!this.scene&&this.queue.length)this.begin();}
 cancel(){this.queue=[];this.scene=null;this.core.storyCancel();if(this.node.open)this.node.close();}
 render(){const scene=this.scene;if(!scene)return;const signature=scene.id+"/"+this.core.storyMetric(1)+"/"+this.core.storyMetric(2)+"/"+this.core.storyMetric(6)+"/"+this.core.storyMetric(3);if(signature===this.signature)return;this.signature=signature;const i=this.core.storyMetric(1),line=scene.lines[i];if(!line)return;const character=this.data.characters.find(c=>c.id===line.speaker);if(i!==this.lastIndex){this.lastIndex=i;const position=line.position==='right'?1:line.position==='left'?0:character?.faction===0?0:1;if(this.actors[1-position]?.id===character?.id)this.actors[1-position]=null;this.actors[position]=character;this.actorExpressions[position]=line.expression||'neutral';this.log.push({speaker:character?.name||line.speaker,text:line.text});if(this.log.length>200)this.log.shift();const ol=this.node.querySelector('.story-log');ol.replaceChildren(...this.log.map(l=>{const li=document.createElement('li');li.textContent=l.speaker+'：'+l.text;return li}));this.onAudio(line);if(line.cg&&this.data.cgs?.[line.cg])this.node.querySelector('.story-actors').style.backgroundImage='url('+this.data.cgs[line.cg]+')';}
  this.node.querySelector('.story-name').textContent=character?.name||line.speaker;
  const bytes=new TextEncoder().encode(line.text),visible=this.core.storyMetric(2);this.node.querySelector('.story-text').textContent=new TextDecoder().decode(bytes.subarray(0,visible));
  this.node.querySelector('[data-story="auto"]').textContent='オート '+(this.core.storyMetric(6)?'ON':'OFF');
  this.node.querySelector('[data-story="skip"]').disabled=scene.lines.slice(i).some(l=>l.skippable===false);
  for(let side=0;side<2;side++){const actor=this.actors[side],figure=this.node.querySelectorAll('figure')[side],canvas=figure.querySelector('canvas'),ctx=canvas.getContext('2d');figure.style.opacity=actor?.id===line.speaker?'1':'.4';figure.querySelector('figcaption').textContent=actor?.name||'';if(!actor){if(this.drawnPortraits[side]!==null)ctx.clearRect(0,0,160,160);this.drawnPortraits[side]=null;continue;}const expression=this.actorExpressions[side],tag=actor.id+'/'+expression,url=this.data.portraitStates?.[actor.id]?.[expression]||this.data.portraits[actor.id];if(!url){this.drawnPortraits[side]='missing';ctx.clearRect(0,0,160,160);ctx.fillStyle='#aaa';ctx.font='14px sans-serif';ctx.fillText('立ち絵未制作',25,80);continue;}this.images??=new Map();let image=this.images.get(tag);if(!image){image=new Image();image.onload=()=>{this.signature=""};image.src=url;this.images.set(tag,image);}const emission=this.data.emissionAnchors?.[actor.id];
   const mouth=emission&&actor.id===line.speaker?this.core.storyMetric(3):0;
   const drawKey=tag+'/'+Boolean(image.complete&&image.naturalWidth)+'/'+mouth;
   if(this.drawnPortraits[side]===drawKey)continue;
   this.drawnPortraits[side]=drawKey;
   ctx.clearRect(0,0,160,160);
   if(image.complete&&image.naturalWidth){
    ctx.drawImage(image,0,0,160,160);
   if(emission&&mouth>0){
    const {x,y,radius,color}=emission;
    ctx.save();
    ctx.globalAlpha=.45+mouth*.065;
    ctx.shadowColor=color;
    ctx.shadowBlur=radius*2;
    ctx.fillStyle=color;
    ctx.beginPath();
    ctx.ellipse(x,y,radius*(.65+mouth*.07),radius*.48,0,0,2*Math.PI);
    ctx.fill();
    ctx.restore();
   }
  }}
  this.node.querySelector('.story-art-status').textContent='原画：'+(this.data.portraits[line.speaker]?'実素材':'未制作')+' / '+(this.data.portraitStates?.[line.speaker]?.[line.expression]?'選択表情は実素材あり。':'選択表情差分は未制作。')+(this.data.emissionAnchors?.[line.speaker]?'発話灯あり。':'')+'方向・口画像・目・ポーズ差分は未制作';
 }
};
const style=document.createElement('style');style.textContent='#storyDialog{width:min(760px,92vw);box-sizing:border-box;background:#181e25;color:#eee;border:1px solid #aa9070;padding:20px;max-height:94vh;overflow:auto}#storyDialog::backdrop{background:#000c}.story-title,.story-art-status{font-size:12px;color:#aab6c3}.story-actors{display:flex;justify-content:space-between;background-size:cover;background-position:center;border-radius:4px}.story-actors figure{background:#10182055}.story-actors figure{margin:8px 0;text-align:center;max-width:46%}.story-actors canvas{width:min(160px,100%);height:auto}.story-text{min-height:5em;line-height:1.8;white-space:pre-wrap;overflow-wrap:anywhere;line-break:strict}.story-name{color:#e5c593}.story-controls{display:flex;gap:8px;flex-wrap:wrap}.story-controls button{padding:10px;background:#293440;color:white;border:1px solid #7b8894}.story-log{max-height:220px;overflow:auto;padding-left:24px;line-height:1.7}';document.head.append(style);
})();
