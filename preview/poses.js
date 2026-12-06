'use strict';
/* Pose Inspector: every unit in all 35 baked poses, with filters and a large stepped view. */
const $=id=>document.getElementById(id),R=window.ChaosRenderer;
const CLIPS=DATA.units[0].rig.clips,POSES=[];for(const c of CLIPS)for(let f=0;f<c.count;f++)POSES.push({state:c.name,act:c.name.toLowerCase(),frame:f,count:c.count,index:c.first+f});
const STATE_JP={Idle:'待機',Move:'移動',Attack:'攻撃',Hit:'被弾',Death:'撃破',Victory:'勝利',Defeat:'敗北'},FAMILY=['偵察','防衛','射撃','近接','戦車','飛行','砲撃','重装','多脚','指揮'];
const CELL=64,TINT=['#ff5a5a','#5aff7a','#5aa8ff','#ffe75a','#ff5aff','#5affff','#ffa040','#a078ff','#d0d0d0','#78c878'];
let list=[],selected=null,pose=0,playing=true,smooth=true,playState='Move',clock=0,last=0;
const flagged=u=>CHECK.findings[u.key]||null,healed=u=>CHECK.healed[u.key]||null;
function drawPose(g,u,p,x,y,scale,joints,weapons){g.save();g.translate(x,y);g.scale(scale,scale);g.imageSmoothingEnabled=false;const phase=(p.frame+.01)/p.count,rig=u.rig,lift=44-rig.ground-R.jointAltitude(u);
 g.fillStyle='#22313f';g.fillRect(0,53,CELL,1);
 g.translate(8,8);
 if(weapons){R.setSmooth(false);R.drawCore(g,u,0,0,1,0,p.act,u.primary,0,60,phase);R.setSmooth(true)}
 else{g.save();g.translate(0,lift);R.drawPose(g,u,p.act,phase,false);g.restore()}
 if(joints){const m=R.jointMotion(u,p.act,phase,false),apply=(q,pt)=>[q[0]*pt[0]+q[1]*pt[1]+q[2],q[3]*pt[0]+q[4]*pt[1]+q[5]+lift];
  rig.parts.forEach((part,i)=>{const a=apply(m.matrices[i],[part.pivot[0]+.5,part.pivot[1]+.5]);g.fillStyle=TINT[i%10];g.fillRect(a[0]-1,a[1]-1,2,2)});
  const layers=R.jointLayers(u,0),w=apply(layers.holder>=0?m.matrices[layers.holder]:m.root,[u.sockets.weapon[0]+.5,u.sockets.weapon[1]+.5]);g.strokeStyle='#fff';g.lineWidth=.5;g.strokeRect(w[0]-1.5,w[1]-1.5,3,3)}
 g.restore()}
function header(){const zoom=+$('zoom').value,w=CELL*zoom;$('head').replaceChildren(Object.assign(document.createElement('div'),{className:'name',textContent:'機体 / ポーズ'}),...CLIPS.map(c=>{const d=document.createElement('div');d.className='group';d.style.width=c.count*w+'px';d.textContent=`${c.name} ${STATE_JP[c.name]} ${c.first}–${c.first+c.count-1}`;const i=document.createElement('i');for(let f=0;f<c.count;f++){const s=document.createElement('span');s.textContent=c.first+f;i.append(s)}d.append(i);return d}))}
function paintRow(row){const u=row.unit,zoom=+$('zoom').value,canvas=row.querySelector('canvas');if(canvas.dataset.done===String(zoom)+$('joints').checked+$('weapons').checked)return;canvas.width=POSES.length*CELL*zoom;canvas.height=CELL*zoom;const g=canvas.getContext('2d');
 POSES.forEach((p,i)=>{if(p.frame===0&&i){g.fillStyle='#1b2733';g.fillRect(i*CELL*zoom,0,1,CELL*zoom)}drawPose(g,u,p,i*CELL*zoom,0,zoom,$('joints').checked,$('weapons').checked)});canvas.dataset.done=String(zoom)+$('joints').checked+$('weapons').checked}
const watcher=new IntersectionObserver(entries=>{for(const e of entries){const canvas=e.target.querySelector('canvas');if(e.isIntersecting)paintRow(e.target);else if(canvas.dataset.done){canvas.width=canvas.height=0;canvas.dataset.done='';const zoom=+$('zoom').value;canvas.style.width=POSES.length*CELL*zoom+'px';canvas.style.height=CELL*zoom+'px'}}},{root:$('sheet'),rootMargin:'400px 0px'});
function build(){const side=$('side').value,faction=$('faction').value,family=$('family').value,kind=$('kind').value,nature=$('nature').value,text=$('search').value.trim().toLowerCase(),review=$('review').checked;
 list=DATA.units.filter(u=>(side==='all'||u.side===side)&&(faction==='all'||u.faction===faction)&&(family==='all'||u.family===+family)&&(kind==='all'||u.rig.kind===kind)&&(nature==='all'||u.kind===nature)&&(!text||(u.name+' '+u.key).toLowerCase().includes(text))&&(!review||flagged(u)||healed(u)));
 watcher.disconnect();const zoom=+$('zoom').value;header();
 $('rows').replaceChildren(...list.map(u=>{const row=document.createElement('div');row.className='row';row.unit=u;row.dataset.key=u.key;const name=document.createElement('div');name.className='name';const b=document.createElement('b');b.textContent=u.name;const s=document.createElement('small');s.textContent=`${u.key} · ${u.rig.kind}${u.rig.bio?' · 生物':''}`;name.append(b,s);
  const f=flagged(u),h=healed(u);if(f){const x=document.createElement('small');x.className='flag';x.textContent=' ⚑'+Object.keys(f).join(',');name.append(x)}if(h){const x=document.createElement('small');x.className='heal';x.textContent=` ◆抑制${h.damped}/統合${h.merged}`;name.append(x)}
  const canvas=document.createElement('canvas');canvas.style.width=POSES.length*CELL*zoom+'px';canvas.style.height=CELL*zoom+'px';row.append(name,canvas);row.onclick=e=>{const rect=canvas.getBoundingClientRect(),i=Math.floor((e.clientX-rect.left)/(CELL*zoom));select(u,i>=0&&i<POSES.length?i:null)};if(u===selected)row.classList.add('sel');watcher.observe(row);return row}));
 $('count').textContent=`${list.length} / ${DATA.units.length} 体 · ${list.length*35} ポーズ`}
function select(u,index=null){selected=u;for(const r of $('rows').children)r.classList.toggle('sel',r.unit===u);if(index!==null){pose=index;playing=false;$('play').classList.remove('on');$('play').textContent='再生'}
 $('unitName').textContent=u.name;$('unitMeta').textContent=`${u.key} · ${u.factionName} · ${u.rig.kind}${u.rig.bio?' · 生物':''} · 兵種 ${FAMILY[u.family]} · 部品 ${u.rig.parts.length+1}`;
 const f=flagged(u),h=healed(u);$('findings').replaceChildren(...(f?Object.entries(f).map(([k,n])=>Object.assign(document.createElement('span'),{className:'pill warn',textContent:`検査: ${k} ×${n}`})):[Object.assign(document.createElement('span'),{className:'pill',textContent:'検査: 検出なし'})]),...(h?[Object.assign(document.createElement('span'),{className:'pill heal',textContent:`自動調整: 振り幅を抑制 ${h.damped} / 本体へ統合 ${h.merged}`})]:[]));
 $('parts').replaceChildren(Object.assign(document.createElement('tr'),{innerHTML:'<th>部品</th><th>役割</th><th>親</th><th>支点</th><th>振幅</th><th>層</th>'}),...u.rig.parts.map((p,i)=>{const tr=document.createElement('tr');for(const v of [p.name,p.role,p.parent<0?'本体':u.rig.parts[p.parent].name,p.pivot.join(','),p.amp,p.under?'奥':'手前']){const td=document.createElement('td');td.textContent=v;tr.append(td)}tr.firstChild.style.color=TINT[i%10];return tr}));
 strip();big()}
function strip(){if(!selected)return;const g=$('strip').getContext('2d');g.clearRect(0,0,1680,48);POSES.forEach((p,i)=>{g.fillStyle=i===pose?'#17414e':i%2?'#0d1620':'#101b26';g.fillRect(i*48,0,48,48);g.save();g.beginPath();g.rect(i*48,0,48,48);g.clip();drawPose(g,selected,p,i*48-8,-10,1,false,false);g.restore()})}
function big(){if(!selected)return;const g=$('big').getContext('2d'),u=selected;g.fillStyle='#0c1620';g.fillRect(0,0,384,384);g.fillStyle='#16232f';for(let i=0;i<=8;i++){g.fillRect(i*48-(i===8),0,1,384);g.fillRect(0,i*48-(i===8),384,1)}
 let p=POSES[pose],label;
 if(playing){const clip=CLIPS.find(c=>c.name===(playState==='Defeat'?'Hit':playState)),fps=playState==='Defeat'?4:clip.fps,position=clip.loop?(clock*fps)%clip.count:Math.min(clip.count-.001,(clock*fps)%(clip.count+fps*.6)),frame=Math.floor(position);pose=clip.first+frame;p=POSES[pose];
  g.save();g.translate(0,0);g.scale(6,6);g.imageSmoothingEnabled=false;g.fillStyle='#2b3d4d';g.fillRect(0,53,64,1);g.translate(8,8);g.translate(0,44-u.rig.ground-R.jointAltitude(u));R.drawPose(g,u,p.act,smooth?position/clip.count:(frame+.01)/clip.count,smooth);g.restore();label=`${playState} ${STATE_JP[playState]} · ポーズ ${pose}（${frame+1}/${clip.count}）· ${fps}fps${smooth?' · 補間':''}`}
 else{drawPose(g,u,p,0,0,6,true,$('weapons').checked);label=`ポーズ ${p.index} · ${p.state} ${STATE_JP[p.state]} ${p.frame+1}/${p.count}`}
 $('poseLabel').textContent=label}
function loop(now){const dt=Math.min(.1,(now-last)/1000||0);last=now;if(playing&&selected){clock+=dt;big()}requestAnimationFrame(loop)}
function step(d){playing=false;$('play').classList.remove('on');pose=(pose+d+POSES.length)%POSES.length;strip();big()}
(async()=>{await R.init();R.setTechnology('native');
 for(const [key,name]of new Map(DATA.units.map(u=>[u.faction,u.factionName]))){const o=document.createElement('option');o.value=key;o.textContent=name;$('faction').append(o)}
 FAMILY.forEach((n,i)=>{const o=document.createElement('option');o.value=i;o.textContent=`${i} ${n}`;$('family').append(o)});
 $('states').replaceChildren(...['Idle','Move','Attack','Hit','Death','Victory','Defeat'].map(s=>{const b=document.createElement('button');b.textContent=`${s} ${STATE_JP[s]}`;b.dataset.state=s;b.onclick=()=>{playState=s;clock=0;playing=true;$('play').classList.add('on');for(const x of $('states').children)x.classList.toggle('on',x===b)};if(s===playState)b.classList.add('on');return b}));
 for(const id of ['side','faction','family','kind','nature','zoom','joints','weapons','review'])$(id).onchange=()=>{build();strip();big()};$('search').oninput=build;
 $('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);$('play').onclick=()=>{playing=!playing;clock=0;$('play').classList.toggle('on',playing)};$('smooth').onclick=()=>{smooth=!smooth;$('smooth').textContent='補間 '+(smooth?'ON':'OFF')};
 $('strip').onclick=e=>{const r=$('strip').getBoundingClientRect();pose=Math.max(0,Math.min(34,Math.floor((e.clientX-r.left)/r.width*35)));playing=false;$('play').classList.remove('on');strip();big()};
 window.addEventListener('keydown',e=>{if(['INPUT','SELECT'].includes(e.target.tagName))return;if(e.key==='ArrowLeft')step(-1);if(e.key==='ArrowRight')step(1);if(e.key==='ArrowDown'||e.key==='ArrowUp'){const i=list.indexOf(selected)+(e.key==='ArrowDown'?1:-1);if(list[i]){select(list[i]);e.preventDefault()}}});
 build();select(DATA.units[0]);$('loading').textContent=`500 体・${POSES.length} ポーズ・検査 ${CHECK.summary.findings} 件（旧リグ ${CHECK.legacy?CHECK.legacy.findings:'—'} 件）`;requestAnimationFrame(loop);
 window.PoseLab={get list(){return list},select,get pose(){return pose},step,poses:POSES,check:CHECK,build}})().catch(e=>{$('loading').textContent='読み込みエラー: '+e.message;console.error(e)});
