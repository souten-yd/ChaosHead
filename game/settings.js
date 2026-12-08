/* Settings (設定). Which items exist, how a press changes a value, the reset-by-pressing-twice rule and the stored
   bytes (version first) are runtime/Settings.h in the shared kernel, the same code CoreS3 uses (its settings screen is
   ChaosHead/SettingsScreen.h). This file only draws them, applies them to this page and stores them in this browser
   (localStorage 'chaoshead.settings'; the save data and the story record are separate keys and are not touched).
   Items here: music volume, effect volume, voice volume and on/off (browser-only, shown when the voice pack is installed), mute (this visit only, as before), story on/off, text speed, auto-advance,
   load readout (FPS), title intro length, swapping the kept progress back, reset (press twice), close.
   Text speed and auto-advance live in the story record (the dialogue's own "オート" button changes the same value);
   the kernel mirrors them on open and writes them back only when changed here.
   Brightness, tilt and the launcher exist only on CoreS3 and are not listed (the kernel hides them: caps 0).
   Cost: the dialog is built once on first open and only the nodes whose text changed are written; nothing runs per
   frame unless the load readout is on (then one counter per frame and one text write per second). */
const ChaosSettings=(()=>{
 const ITEM={bgm:0,sfx:1,story:3,textSpeed:4,auto:5,load:9,reset:11},ACTION={resetDone:5},STORE='chaoshead.settings',CALM='chaoshead.title.calm',PREV=KEY+'.previous',PREV_AT=KEY+'.previous.at';
 const VOICE='chaoshead.voice',BASE_VOICE=.8; /* browser-only: the shared kernel (runtime/Settings.h, CoreS3 too) has no voice item. level 6 = BASE_VOICE */
 const SPEEDS=['ゆっくり','やや遅い','ふつう','速い','最速'],BASE_MUSIC=.42,BASE_EFFECT=.72; /* level 6 = the gains the game always used */
 const dialog=$('settings'),meterNode=$('loadMeter'),c={},rows={};
 const voiceRead=()=>{try{const o=JSON.parse(localStorage.getItem(VOICE)||'null');if(o)return {on:o.on!==false,level:Math.max(0,Math.min(10,Math.round(+o.level)||0))}}catch(e){}return {on:true,level:6}};
 let voice=voiceRead();const voiceSave=()=>{try{localStorage.setItem(VOICE,JSON.stringify(voice))}catch(e){}};
 let built=false,onClose=null,pausedHere=false,meterFrames=0,meterClock=0;
 const write=(node,text)=>{if(node.textContent!==text)node.textContent=text};
 const calm=()=>{try{return localStorage.getItem(CALM)==='1'}catch(e){return false}};
 const kept=()=>{try{return localStorage.getItem(PREV)?(+localStorage.getItem(PREV_AT)||1):0}catch(e){return 0}};
 function load(){let n=0;try{const raw=localStorage.getItem(STORE);if(raw){const a=Uint8Array.from(atob(raw),ch=>ch.charCodeAt(0));n=Math.min(a.length,core.settingsBytes());new Uint8Array(core.memory.buffer,core.settingsAddress(),n).set(a.subarray(0,n))}}catch(e){n=0}core.settingsRestore(n)}
 function save(){if(!core.settingsDirty())return;const n=core.settingsStore();try{localStorage.setItem(STORE,btoa(String.fromCharCode(...new Uint8Array(core.memory.buffer,core.settingsAddress(),n))))}catch(e){say('設定を保存できません（この回だけ有効です）。',5000)}}
 /* once a second: frames counted here, draw time from the game's own frameStats */
 function meter(now){meterFrames++;if(!meterClock){meterClock=now;meterFrames=0;return}const dt=now-meterClock;if(dt<1000)return;let sum=0;for(const x of frameStats)sum+=x;
  write(meterNode,`FPS ${Math.round(meterFrames*1000/dt)} ・ 描画 ${(sum/Math.max(1,frameStats.length)).toFixed(1)} ms`);meterClock=now;meterFrames=0}
 function apply(){const v=core.settingsValue,story=$('storyMode'),on=!!v(ITEM.story),show=!!v(ITEM.load);
  sound.musicGain=BASE_MUSIC*v(ITEM.bgm)/6;sound.effectGain=BASE_EFFECT*v(ITEM.sfx)/6;sound.voiceOn=voice.on&&voice.level>0;sound.voiceGain=Math.min(1,BASE_VOICE*voice.level/6);if(!sound.voiceOn)sound.stopVoice();sound.update();
  if(story.checked!==on){story.checked=on;story.onchange?.()}
  if(meterNode.hidden===show){meterNode.hidden=!show;meterClock=0;write(meterNode,show?'FPS —':'')}loadMeter=show?meter:null;
  if(core.settingsStoryChanged())storyStore()}
 const flag=(label,press)=>element('button',{type:'button',onclick:press,textContent:label});
 const row=(key,label,hint,...controls)=>rows[key]=element('div',{className:'set'},element('span',{},label,...(hint?[element('small',{textContent:hint})]:[])),element('div',{className:'ctl'},...controls));
 const level=(key,item,max,label)=>{const input=element('input',{type:'range',min:0,max,step:1,oninput:()=>{core.settingsSet(item,+input.value);changed()}}),out=element('output');input.setAttribute('aria-label',label);c[key]=input;c[key+'Out']=out;return [input,out]};
 const press=item=>()=>{core.settingsPress(item,1);changed()};
 function changed(){apply();refresh()}
 function build(){if(built)return;built=true;
  c.mute=flag('',()=>{core.settingsDisarm();$('sound').click();refresh()});c.story=flag('',press(ITEM.story));c.auto=flag('',press(ITEM.auto));c.load=flag('',press(ITEM.load));
  c.calm=flag('',()=>{core.settingsDisarm();const on=!calm();try{localStorage.setItem(CALM,on?'1':'')}catch(e){}$('title').classList.toggle('calm',on);refresh()});
  c.swap=flag('保管した進行と入れ替える',()=>{dialog.close();ChaosTitle.swapPrevious()});c.keptNote=element('small');
  c.reset=flag('',()=>{if(core.settingsPress(ITEM.reset,1)===ACTION.resetDone){voice={on:true,level:6};voiceSave();try{localStorage.setItem(CALM,'')}catch(e){}$('title').classList.remove('calm')}changed()});
  c.voiceOn=flag('',()=>{voice.on=!voice.on;voiceSave();changed()});
  c.voice=element('input',{type:'range',min:0,max:10,step:1,oninput:()=>{voice.level=+c.voice.value;voiceSave();changed()}});c.voice.setAttribute('aria-label','声の音量');c.voiceOut=element('output');
  c.close=element('button',{type:'button',className:'primary',textContent:'閉じる',onclick:()=>dialog.close()});
  $('settingsRows').append(
   row('bgm','BGM の音量','',...level('bgm',ITEM.bgm,10,'BGM の音量')),
   row('sfx','効果音の音量','',...level('sfx',ITEM.sfx,10,'効果音の音量')),
   row('voice','声の音量','台詞の声（声の包みがあるとき）',c.voice,c.voiceOut),
   row('voiceOn','台詞の声','',c.voiceOn),
   row('mute','音','この回だけ',c.mute),
   row('story','物語','会話・章の扉・航行',c.story),
   row('speed','文字送りの速さ','',...level('speed',ITEM.textSpeed,4,'文字送りの速さ')),
   row('auto','自動送り','会話の「オート」と同じ',c.auto),
   row('load','負荷の表示','FPS と描画の時間',c.load),
   row('calm','タイトルの演出','',c.calm),
   row('kept','保管した進行','',c.swap),
   row('reset','設定を初期値に','2 回押す',c.reset),
   element('div',{className:'foot'},c.close));
  rows.kept.firstChild.append(c.keptNote)}
 const flagText=(b,on,yes='あり',no='なし')=>{write(b,on?yes:no);b.classList.toggle('on',!!on);b.setAttribute('aria-pressed',on?'true':'false')};
 function refresh(){if(!built)return;const v=core.settingsValue,range=(key,item,text)=>{const n=v(item);if(+c[key].value!==n)c[key].value=n;write(c[key+'Out'],text(n))};
  range('bgm',ITEM.bgm,String);range('sfx',ITEM.sfx,String);range('speed',ITEM.textSpeed,n=>SPEEDS[n]||'');
  flagText(c.mute,!sound.muted,'ON','OFF');flagText(c.story,v(ITEM.story));flagText(c.auto,v(ITEM.auto));flagText(c.load,v(ITEM.load));flagText(c.calm,calm(),'短く','通常');c.calm.classList.remove('on');
  rows.speed.hidden=rows.auto.hidden=!core.settingsVisible(ITEM.textSpeed);
  rows.voice.hidden=rows.voiceOn.hidden=!sound.hasVoices;if(+c.voice.value!==voice.level)c.voice.value=voice.level;write(c.voiceOut,String(voice.level));flagText(c.voiceOn,voice.on,'ON','OFF');
  const at=running?0:kept();rows.kept.hidden=!at;if(at)write(c.keptNote,(at>1?new Date(at).toLocaleString('ja-JP')+'。':'')+'今の進行と入れ替わります（どちらも消えません）');
  const armed=!!core.settingsResetArm();write(c.reset,armed?'もう一度押すと戻します':'初期値に戻す');c.reset.classList.toggle('armed',armed)}
 /* opts.onClose: called after the dialog closed and the settings were stored */
 function open(opts={}){if(!loaded||dialog.open)return;build();core.settingsOpen();
  /* the hangar's checkbox can be changed without an event; what the player sees there wins */
  const story=$('storyMode').checked?1:0;if(core.settingsValue(ITEM.story)!==story)core.settingsSet(ITEM.story,story);
  onClose=opts.onClose||null;pausedHere=running&&!paused&&!metrics[5];if(pausedHere)togglePause();refresh();dialog.showModal();c.close.focus({preventScroll:true})}
 dialog.addEventListener('close',()=>{save();core.settingsDisarm();if(pausedHere&&running&&paused)togglePause();pausedHere=false;const done=onClose;onClose=null;done?.()});
 /* called once after the kernel, the saves and the hangar are ready */
 function boot(){load();apply();$('toSettings').onclick=e=>{e.preventDefault();open()};
  $('storyMode').addEventListener('change',()=>{core.settingsSet(ITEM.story,$('storyMode').checked?1:0);save()})}
 return {boot,open,close:()=>{if(dialog.open)dialog.close()},get isOpen(){return dialog.open},apply,refresh,STORE}})();
