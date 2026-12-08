/* Local original audio playback. No WebAudio/file-fetch dependency. */
(function(global){
'use strict';
class ChaosAudio{
 constructor(catalog,root='../assets/audio/'){
  this.catalog=catalog;this.root=new URL(root,location.href);this.music=null;this.old=null;this.voices=[];this.timers=[];this.musicGain=.42;this.effectGain=.72;this.muted=false;this.duckUntil=0;this.duckLevel=.25;this.voiceIndex=null;this.voiceRoot=null;this.voiceEl=null;this.voiceKey=null;this.voiceOn=true;this.voiceGain=.8;this.voiceDuck=.45;this.voiceDuckNow=1;this.fadeStart=0;this.sequenceToken=0;this.onStatus=()=>{};this.onPhase=()=>{};
  this.clock=setInterval(()=>this.update(),40);
 }
 url(path){return new URL(path,this.root).href}
 /* Story voice channel: one <audio> for the spoken line (the pack of docs/AUDIO_REDESIGN.md ch.11). index = {key:{file,sec}} from
    voice/index.js, root = the voice folder. A missing index, key or file is silent and never throws; music is ducked while a line plays. */
 setVoices(index,root){this.voiceIndex=index||null;this.voiceRoot=root?new URL(root,location.href):null}
 get hasVoices(){return !!this.voiceIndex&&!!this.voiceRoot}
 playVoice(key){
  this.stopVoice();const entry=this.voiceIndex?.[key];if(!entry||!this.voiceRoot||!this.voiceOn)return null;
  const a=this.voiceEl||(this.voiceEl=new Audio());a.preload='auto';this.voiceKey=key;a.dataset.key=key;a.src=new URL(entry.file,this.voiceRoot).href;
  const done=()=>{if(this.voiceKey===key)this.voiceKey=null};a.onended=done;a.onerror=()=>{done();this.onStatus('声を開けませんでした: '+key)};
  this.update();a.play().catch(()=>done());return a;
 }
 voicePlaying(){const v=this.voiceEl;return !!(v&&this.voiceKey&&!v.paused&&!v.ended)} // 台詞の声が鳴っている間はオートで進まない（runtime/Dialogue.h の voicePlaying）
 stopVoice(){this.voiceKey=null;if(this.voiceEl){this.voiceEl.onended=this.voiceEl.onerror=null;this.voiceEl.pause()}}
 async playBgm(faction,role='battle'){
  const track=this.catalog.bgm.find(t=>t.faction===faction&&t.role===role)||this.catalog.bgm.find(t=>t.faction==='human-ally'&&t.role===role);
  return track?this.playTrack(track):null;
 }
 async playScene(scene){const track=this.catalog.scenes?.[scene];return track?this.playTrack(track):null}
 async playTrack(track){
  if(this.music?.dataset.key===track.key){if(this.music.paused)await this.music.play().catch(e=>this.onStatus('再生には画面の操作が必要です: '+e.message));return track}
  if(this.old){this.old.pause();this.old.src=''}this.old=this.music;
  const a=new Audio(this.url(track.ogg));a.preload='auto';a.loop=track.loop!==false;a.volume=0;a.dataset.key=track.key;this.music=a;this.fadeStart=performance.now();
  try{await a.play();this.onStatus(track.name)}catch(e){this.onStatus('音源を開けませんでした: '+e.message)}return track;
 }
 pause(){if(this.music)this.music.pause();if(this.old)this.old.pause()}
 resume(){return this.music?.play().catch(e=>this.onStatus(e.message))}
 stop(){this.cancelSequence();this.pause();if(this.music)this.music.currentTime=0;for(const v of this.voices)v.pause();this.voices=[];this.stopVoice();this.onPhase('idle')}
 playEffect(key,gain=1){
  const entry=this.catalog.sfx.find(t=>t.key===key)||this.catalog.cues.find(t=>t.key===key);if(!entry)return null;
  if(this.voices.length>=8){const stale=this.voices.shift();stale.pause();stale.src=''}
  const a=new Audio(this.url(entry.ogg));a.preload='auto';a.baseGain=gain;a.volume=this.muted?0:Math.min(1,this.effectGain*gain);this.voices.push(a);this.duck(entry.duration,.55);this.update();
  const release=()=>{this.voices=this.voices.filter(v=>v!==a)};a.onended=release;a.onerror=()=>{release();this.onStatus('効果音を開けませんでした: '+entry.name)};
  a.play().catch(e=>{release();this.onStatus('効果音: '+e.message)});return a;
 }
 duck(seconds,level=.2){const now=performance.now();this.duckLevel=now<this.duckUntil?Math.min(this.duckLevel,level):level;this.duckUntil=Math.max(this.duckUntil,now+seconds*1000)}
 sequence(kind='ultimate',cinematic=true){
  this.cancelSequence();const token=this.sequenceToken;const charge=kind==='blackhole'?'blackhole':kind==='particle'?'particle':'ultimate';this.duck(cinematic?12:7,cinematic?.12:.24);
  if(cinematic)this.playEffect(charge+'_sequence',.9);else this.playEffect(charge+'_charge');
  this.onPhase('charge');
  for(const [ms,phase,key] of [[3200,'fire',charge+'_fire'],[4300,'impact',charge+'_impact'],[7500,'recover',null],[12000,'idle',null]]){
   this.timers.push(setTimeout(()=>{if(token!==this.sequenceToken)return;if(!cinematic&&key)this.playEffect(key);this.onPhase(phase)},ms));
  }
 }
 cancelSequence(){this.sequenceToken++;for(const t of this.timers)clearTimeout(t);this.timers=[];for(const v of this.voices){v.pause();v.src=''}this.voices=[];this.duckUntil=0}
 update(){
  const now=performance.now(),fade=Math.min(1,(now-this.fadeStart)/800);this.voiceDuckNow+=((this.voiceKey?this.voiceDuck:1)-this.voiceDuckNow)*.3;const duck=Math.min(now<this.duckUntil?this.duckLevel:1,this.voiceDuckNow),volume=this.muted?0:this.musicGain*duck;
  if(this.voiceEl)this.voiceEl.volume=this.muted||!this.voiceOn?0:Math.max(0,Math.min(1,this.voiceGain));
  if(this.music)this.music.volume=Math.max(0,Math.min(1,volume*fade));
  if(this.old){this.old.volume=Math.max(0,Math.min(1,volume*(1-fade)));if(fade===1){this.old.pause();this.old.src='';this.old=null}}
  const weights=this.voices.reduce((n,a)=>n+a.baseGain,0),musicLevel=(this.music&&!this.music.paused?this.music.volume:0)+(this.old&&!this.old.paused?this.old.volume:0),budget=Math.min(this.effectGain,Math.max(0,.9-musicLevel));for(const a of this.voices)a.volume=this.muted?0:Math.min(1,budget*a.baseGain/Math.max(1,weights));
 }
 dispose(){this.stop();clearInterval(this.clock)}
}
global.ChaosAudio=ChaosAudio;
})(window);
