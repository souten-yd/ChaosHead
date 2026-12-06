'use strict';
const $=id=>document.getElementById(id);
const ATT=DATA.attacks;
const ACTIONS=['idle','move','attack','hit','death','victory'];
const LABELS={idle:'待機',move:'移動',attack:'攻撃',hit:'被弾',death:'撃破',victory:'勝利'};
const PARTS={weapon_collar:'武装カラー',shoulder_armor:'追加装甲',backpack:'推進器',reactor:'増設炉',wing:'放熱翼',stabilizer:'安定脚'};
let selected=0,time=0,paused=false,action='cycle',tour=false,upgrade=0,environment='city',baseLevel=0,baseAction='move';
let images=[],rigs=new Map(),weapons=new Map(),frameCount=0,lastCost=0,lastDraw=0,lastTime=0,tourIndex=-1;
const palettes={ally:{light:'#74e6f1',steel:'#c0d6e5',mid:'#526b84',dark:'#172b3d'},enemy:{light:'#ff8b68',steel:'#a58c99',mid:'#5f4353',dark:'#291c2a'}};
const phaseDescriptions={beam:'予備収束 → ビーム照射 → 放熱',machinegun:'照準 → 3連射・銃身反動 → 排熱',sword:'振りかぶり → 斬撃 → 構え直し',ram:'推進器点火 → 突進 → 衝撃・後退',special:'ポッド開放 → 追尾弾2発 → 爆発',strongest:'砲身展開 → 収束 → レール射撃',finisher:'増設炉起動 → 双砲展開 → 一斉照射'};
for(const f of DATA.factions){palettes[f.key]={light:f.accent,steel:f.kind==='organic'?'#a3996c':'#b4b7c8',mid:f.kind==='organic'?'#6b6249':'#4e526c',dark:f.kind==='organic'?'#282c22':'#1c2235'}}
const organicNames={beam:'電撃放射',machinegun:'胞子連射',sword:'爪・牙の斬撃',ram:'突進',special:'酸液・毒胞',strongest:'衝撃咆哮',finisher:'生体プラズマ放出'};
const attackName=(u,type)=>u.kind==='organic'?organicNames[type]:ATT[type].name;
const technology=u=>u.kind==='organic'?'organic':$('tech').value==='native'?u.technology:$('tech').value;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};
const pulse=(p,a,b)=>p>=a&&p<b?Math.sin((p-a)/(b-a)*Math.PI):0;
function surface(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
function rect(c,x,y,w,h,color){c.fillStyle=color;c.fillRect(Math.round(x),Math.round(y),w,h)}
function line(c,x,y,x2,y2,color,width=1){c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.moveTo(x,y);c.lineTo(x2,y2);c.stroke()}
function poly(c,points,color){c.fillStyle=color;c.beginPath();points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fill()}
function plate(c,x,y,w,h,p){rect(c,x-1,y-1,w+2,h+2,p.dark);rect(c,x,y,w,h,p.mid);rect(c,x+1,y,w-2,1,p.steel);rect(c,x+1,y+2,1,Math.max(1,h-3),p.light);rect(c,x+w-2,y+1,1,Math.max(1,h-2),p.dark);rect(c,x+2,y+h-2,Math.max(1,w-4),1,p.dark);rect(c,x+w-3,y+1,1,1,p.steel)}
function weapon(side,type,lv){const key=[side,type,lv].join('/');if(weapons.has(key))return weapons.get(key);const c=surface(48,32),g=c.getContext('2d'),p=palettes[side];g.translate(8,16);
if(side==='wildlife'){
    if(type==='sword'||type==='ram'){poly(g,[[-4,-4],[3,-3],[21,-1],[25,2],[8,3],[1,7]],p.dark);poly(g,[[-3,-3],[4,-2],[21,0],[8,1],[1,5]],p.steel);line(g,2,-1,18,0,p.mid)}
    else {g.fillStyle=p.mid;g.beginPath();g.ellipse(3,0,8,5,0,0,Math.PI*2);g.fill();poly(g,[[6,-3],[14,-2],[18,0],[14,3],[6,4]],p.dark);g.fillStyle=p.light;g.beginPath();g.ellipse(4,-1,4,3,0,0,Math.PI*2);g.fill();for(let i=0;i<3;i++)line(g,-2+i*3,-4,-3+i*3,-6,p.steel)}
    weapons.set(key,c);return c;
}
plate(g,-4,-3,9,6,p);
if(type==='sword'){plate(g,1,-4,4,8,p);poly(g,[[4,-2],[22,-1],[27,0],[22,2],[4,2]],p.light);line(g,5,0,23,0,'#f3ffff')}
else if(type==='ram'){poly(g,[[0,-6],[15,-3],[24,0],[15,4],[0,7]],p.dark);poly(g,[[1,-4],[16,-1],[20,0],[1,4]],p.steel);line(g,2,0,16,0,p.light,2)}
else if(type==='special'){plate(g,0,-7,16,14,p);for(let y=-4;y<=4;y+=4){rect(g,10,y,6,2,p.dark);rect(g,13,y,2,1,p.light)}}
else if(type==='machinegun'){plate(g,2,-4,11,8,p);for(let y=-4;y<=4;y+=4){rect(g,10,y,14,2,p.dark);rect(g,12,y,9,1,p.steel)}rect(g,21,-5,3,12,p.mid)}
else {plate(g,2,-5,16,10,p);rect(g,12,-3,15,6,p.dark);rect(g,13,-2,12,1,p.steel);rect(g,24,-4,4,8,p.mid);rect(g,27,-2,1,4,p.light);rect(g,4,-2,6,4,p.light);if(type==='strongest'||type==='finisher'){rect(g,4,-8,18,2,p.steel);rect(g,4,7,18,2,p.steel)}}
if(lv>0){rect(g,1,-5,2,2,p.light);rect(g,5,-5,2,2,p.light)}weapons.set(key,c);return c}
function rig(u,lv){const tech=technology(u),key=u.key+'/'+lv+'/'+tech;if(rigs.has(key))return rigs.get(key);const c=surface(64,64),g=c.getContext('2d'),p=palettes[u.palette];g.imageSmoothingEnabled=false;g.translate(8,8);
if(u.side==='enemy'){g.save();g.translate(48,0);g.scale(-1,1);g.drawImage(images[DATA.units.indexOf(u)],0,0,48,48,0,0,48,48);g.restore()}else g.drawImage(images[DATA.units.indexOf(u)],0,0,48,48,0,0,48,48);
const s=u.sockets;
if(u.kind==='organic'){
    if(lv>=1){poly(g,[[s.shoulder[0]-4,s.shoulder[1]+2],[s.shoulder[0]-5,s.shoulder[1]-5],[s.shoulder[0]+2,s.shoulder[1]-2],[s.shoulder[0]+5,s.shoulder[1]+3]],p.steel)}
    if(lv>=2){for(let i=0;i<3;i++){const x=s.rear[0]+i*4,y=s.rear[1]-3;poly(g,[[x,y],[x-2,y-7-i%2*2],[x+3,y]],p.mid);line(g,x,y-1,x-1,y-5,p.light)}}
    if(lv>=3){g.fillStyle=p.light;g.beginPath();g.ellipse(s.core[0],s.core[1],4,3,0,0,Math.PI*2);g.fill();poly(g,[[s.rear[0],s.rear[1]],[s.rear[0]-8,s.rear[1]-9],[s.rear[0]-4,s.rear[1]+3]],p.mid)}
    rigs.set(key,c);return c;
}
if(lv>=1){plate(g,s.shoulder[0]-3,s.shoulder[1]-2,8,6,p);plate(g,s.weapon[0]-3,s.weapon[1]-3,6,6,p)}
if(lv>=2){plate(g,s.rear[0]-5,s.rear[1]-7,7,13,p);rect(g,s.rear[0]-6,s.rear[1]+5,5,3,p.dark);plate(g,s.core[0]-2,s.core[1]-2,6,5,p)}
if(lv>=3){poly(g,[[s.rear[0]-2,s.rear[1]-5],[s.rear[0]-9,s.rear[1]-14],[s.rear[0]-7,s.rear[1]-2]],p.mid);line(g,s.rear[0]-8,s.rear[1]-12,s.rear[0]-4,s.rear[1]-4,p.light);rect(g,s.rear[0]-3,s.rear[1]+9,3,5,p.mid);rect(g,s.rear[0]-4,s.rear[1]+13,6,2,p.steel)}
if(lv>=1&&tech==='prism'){const x=s.shoulder[0],y=s.shoulder[1];poly(g,[[x-4,y-3],[x,y-11],[x+5,y-4],[x+2,y+3]],'#5193a8');poly(g,[[x,y-11],[x+5,y-4],[x+2,y+1]],'#b2f6ff')}
if(lv>=1&&tech==='orbit'){g.strokeStyle='#daa55c';g.lineWidth=2;g.beginPath();g.ellipse(s.rear[0]-2,s.rear[1]-3,7,9,-.25,0,Math.PI*2);g.stroke();rect(g,s.rear[0]-4,s.rear[1]-5,4,4,'#ffe1a3')}
if(lv>=1&&tech==='verdant'){const x=s.core[0],y=s.core[1];line(g,x,y,x-6,y-6,'#96efad',2);line(g,x,y,x+5,y-4,'#96efad',2);line(g,x-6,y-6,x-8,y-3,'#96efad');poly(g,[[s.rear[0],s.rear[1]-2],[s.rear[0]-7,s.rear[1]-10],[s.rear[0]-6,s.rear[1]-1]],'#63ac8b')}
rigs.set(key,c);return c}
function state(t,mode,type){let act=mode,p;if(mode==='cycle'){const segment=3.2;act=ACTIONS[Math.floor(t/segment)%ACTIONS.length];p=(t%segment)/segment}else p=(t%ATT[type].duration)/ATT[type].duration;return {act,p}}
function drawUnit(c,u,x,y,scale,t,mode,type,lv,targetDistance=138,showSockets=false){const {act,p}=state(t,mode,type),pal=palettes[u.palette],facing=u.side==='ally'?1:-1;
let dx=0,dy=0,tilt=0,alpha=1;
if(act==='idle')dy=Math.round(Math.sin(t*3)*.6);
if(act==='move'){dx=Math.sin(t*2)*4;dy=Math.round(Math.sin(t*(u.family===5?3:10))*(u.family===5?2:1));tilt=u.family===4?0:Math.sin(t*10)*.025}
const attacking=act==='attack',charge=pulse(p,.04,.34),fire=p>=.34&&p<.67,impact=pulse(p,.56,.78);
if(attacking){dx=-charge*2-(fire&&['beam','machinegun','strongest','finisher'].includes(type)?Math.abs(Math.sin(p*70))*2:0);if(type==='ram'||type==='sword')dx+=smooth((p-.22)/.22)*(1-smooth((p-.65)/.30))*Math.max(0,targetDistance-(type==='ram'?40:62));tilt=type==='ram'?-pulse(p,.18,.82)*.12:0}
if(act==='hit'){dx=-pulse(p,.1,.7)*5;tilt=-pulse(p,.1,.7)*.15;alpha=p>.12&&p<.65&&Math.floor(p*20)%2===0?.35:1}
if(act==='death'){dy=smooth(p)*10;tilt=smooth(p)*.65;alpha=1-smooth((p-.5)/.5)}
if(act==='victory'){dy=-Math.abs(Math.sin(p*Math.PI*2))*3;tilt=Math.sin(p*Math.PI*2)*.04}
if(u.rig){dy=0;tilt=0;}
c.save();c.translate(x,y);c.scale(scale*facing,scale);c.translate(Math.round(dx),Math.round(dy)+44-u.bounds[3]);c.translate(24,44);c.rotate(tilt);c.translate(-24,-44);c.globalAlpha=alpha;c.imageSmoothingEnabled=false;
const s=u.sockets;
const fx=lv>0?({prism:'#b2f6ff',orbit:'#ffd38a',verdant:'#a1efad'}[technology(u)]||pal.light):pal.light;
if((act==='move'||(attacking&&type==='ram'))&&lv>=2&&u.kind!=='organic'){poly(c,[[s.rear[0]-6,s.rear[1]+6],[s.rear[0]-6,s.rear[1]+10],[s.rear[0]-12-(Math.floor(t*12)%3),s.rear[1]+8]],pal.light)}
let port=s.weapon;if(u.rig)port=drawArticulated(c,u,lv,act,act==='move'?(t*12%8)/8:act==='idle'?(t*4%4)/4:act==='victory'?(t*8%4)/4:p);else c.drawImage(rig(u,lv),-8,-8);
const moduleScale=.70+lv*.05;
let angle=type==='sword'?(attacking?-1.5+smooth((p-.22)/.32)*2.5: -.45):0;
let recoil=attacking&&fire?Math.round(Math.abs(Math.sin(p*75))*2):0;
let expand=u.kind!=='organic'&&attacking&&['strongest','finisher'].includes(type)?smooth((p-.08)/.22)*3:0;
c.save();c.translate(port[0],port[1]);c.rotate(angle);c.scale(moduleScale,moduleScale);c.drawImage(weapon(u.palette,type,lv),-8-recoil,-16);
if(expand){rect(c,6,-9-expand,18,2,pal.steel);rect(c,6,8+expand,18,2,pal.steel);line(c,5,-4,8,-8-expand,pal.mid);line(c,5,4,8,8+expand,pal.mid)}
if(type==='finisher'){c.drawImage(weapon(u.palette,'beam',lv),-12,-28-expand)}
c.restore();
if(attacking){const mx=port[0]+((u.kind==='organic'?18:type==='special'?17:28)-recoil)*moduleScale,my=port[1];const end=24+targetDistance-dx;
if(charge>0){const r=Math.max(1,Math.round(charge*3));rect(c,mx-r,my-r,r*2,r*2,fx);if(type==='finisher')rect(c,s.core[0]-2,s.core[1]-2,5,5,'#fff6d0')}
if(fire){
if(type==='beam'||type==='strongest'||type==='finisher'){const w=(type==='beam'?2:type==='strongest'?4:5)+(lv>=2?1:0);rect(c,mx,my-w/2,Math.max(1,end-mx),w,fx);rect(c,mx,my,Math.max(1,end-mx),1,'#fff');if(type==='finisher'){const ux=port[0]+(24-recoil)*moduleScale,uy=my+(-12-expand)*moduleScale;rect(c,ux,uy,Math.max(1,end-ux),2,fx);line(c,ux,uy,end,my,fx)}}
if(type==='machinegun'){for(let i=0;i<3;i++){const q=((p-.34)*8+i/3)%1;rect(c,mx+q*Math.max(8,end-mx),my+(i%2),u.kind==='organic'?2:4,u.kind==='organic'?2:1,u.kind==='organic'?fx:'#fff3be')}if(Math.floor(p*50)%2===0){if(u.kind==='organic')rect(c,mx,my-2,3,3,fx);else poly(c,[[mx,my-3],[mx+6,my],[mx,my+3]],'#ffe1a2')}}
if(type==='special'){for(let i=0;i<2;i++){const q=clamp((p-.34-i*.07)/.25,0,1);const bx=mx+(end-mx)*q,by=my-Math.sin(q*Math.PI)*(12+i*6);if(u.kind==='organic'){poly(c,[[bx-4,by],[bx,by-2],[bx+3,by],[bx,by+3]],fx);rect(c,bx-7,by,3,1,pal.mid)}else{rect(c,bx-5,by,6,2,pal.steel);rect(c,bx-8,by,3,1,fx)}}}
if(type==='sword'){const a=-1.5+smooth((p-.22)/.32)*2.5;for(let i=0;i<3;i++){const aa=a-i*.18;line(c,port[0]+Math.cos(aa)*17*moduleScale,port[1]+Math.sin(aa)*17*moduleScale,port[0]+Math.cos(aa)*31*moduleScale,port[1]+Math.sin(aa)*31*moduleScale,i?'#537d91':fx,2)}}
if(type==='ram'){line(c,4,34,-8,34,fx);line(c,7,39,-4,39,fx)}
}
if(impact>0){const size=Math.round(2+impact*5);line(c,end-size,my-size,end+size,my+size,fx,2);line(c,end-size,my+size,end+size,my-size,'#ffdf9b',2)}
}
if(showSockets){c.font='3px monospace';for(const [name,point]of Object.entries(s)){rect(c,point[0]-1,point[1]-1,2,2,'#feef4c');c.fillStyle='#fff7a4';c.fillText(name,point[0]+2,point[1]-2)}}
c.restore();return {act,p,fire:attacking&&fire,impact:attacking&&impact>0}}
function currentAttack(u){return $('attack').value==='primary'?u.primary:$('attack').value}
function stageEnvironment(c,w,h,t,kind){rect(c,0,0,w,h,'#0b1928');const ground=h-49;
const colors={city:['#132b3c','#1e3b4b','#8ca5ac'],desert:['#382c30','#685048','#b49a77'],snow:['#1b2d44','#3e586b','#c4d9df'],volcano:['#2a1824','#4f2933','#9c6053']};const [far,near,soil]=colors[kind]||colors.city;
rect(c,0,0,w,ground,kind==='desert'?'#27252c':kind==='volcano'?'#23151e':'#102334');
for(let i=-1;i<12;i++){const xx=i*110-(t*5%110);if(kind==='city'){rect(c,xx,ground-90-(i+12)%3*27,78,150,far);for(let j=0;j<4;j++)rect(c,xx+9+j*15,ground-63,4,9,near)}else poly(c,[[xx-40,ground],[xx+60,ground-75-(i+12)%3*22],[xx+160,ground]],far)}
for(let i=-1;i<9;i++){let xx=i*148-(t*12%148);if(kind==='city'){rect(c,xx,ground-46,50,46,near);rect(c,xx+6,ground-38,4,20,'#376174')}else poly(c,[[xx-20,ground],[xx+45,ground-34],[xx+110,ground]],near)}
rect(c,0,ground,w,h-ground,soil);rect(c,0,ground+2,w,2,near);for(let i=0;i<32;i++){const xx=(i*53-t*26)%(w+60);rect(c,xx,ground+12+i%3*9,15,1,near)}if(kind==='snow'){for(let i=0;i<16;i++)rect(c,(i*71+t*13)%w,(i*29+t*8)%ground,2,2,'#b3cbd8')}if(kind==='volcano'){for(let i=0;i<8;i++)rect(c,i*139-t*26%139,ground+11+i%3*8,28,2,'#e58348')}
}
function drawStage(t){const c=$('stage').getContext('2d'),u=DATA.units[selected],type=currentAttack(u);stageEnvironment(c,960,320,action==='move'||action==='cycle'?t:0,environment);
c.save();c.scale(3,3);const enemy=u.side==='enemy',x=enemy?223:45,tx=enemy?52:268;
const {act,p}=state(t,action,type),flash=act==='attack'&&p>=.56&&p<.78;
plate(c,tx-6,66,12,21,palettes[enemy?'ally':'enemy']);rect(c,tx-3,70,6,7,flash?'#fff5c4':'#374a5e');rect(c,tx-9,87,18,3,'#28394d');
const result=drawUnit(c,u,x,46,1,t,action,type,upgrade,Math.abs(tx-x)-24,$('sockets').checked);
c.fillStyle='#91b3ca';c.font='3px monospace';c.fillText('TARGET',tx-7,62);c.restore();
const ptext=result.act==='attack'?p<.34?'予備動作':p<.67?'攻撃': '復帰':LABELS[result.act];$('phase').textContent=LABELS[result.act]+' / '+ptext+' — '+attackName(u,type);
}
function updateDetails(){const u=DATA.units[selected],type=currentAttack(u),spec=ATT[type],bio=u.kind==='organic';$('name').textContent=u.name;$('tech').disabled=bio;$('spec').innerHTML=`<p><strong>${u.factionName}</strong> · ${bio?'原生生物':'機械'}</p><p>標準：<strong>${attackName(u,u.primary)}</strong><br>特殊 / 最強 / 必殺の追加アクション対応</p><p>選択：<strong>${attackName(u,type)}</strong><br>${bio?'器官を起点に予備動作 → 攻撃 → 復帰':phaseDescriptions[type]}<br>固有接続点：${u.sockets.weapon.join(', ')}<br>エフェクト上限：${spec.budget}部品</p>`;
const tech=DATA.technologyDefinitions[technology(u)]||DATA.technologyDefinitions.native;if(!bio){const info=document.createElement('p');info.textContent=`${tech.name} / 攻撃 ${Math.round((1+upgrade*.25)*tech.power*100)}% · 装甲 ${Math.round((1+upgrade*.3)*tech.armor*100)}% · 射程 ${Math.round(tech.range*100)}%（設計値）`;$('spec').append(info)}
const names=bio?['外殻成長','背棘・毒胞','発光器官・膜翼']:DATA.upgrades[upgrade].parts.map(part=>PARTS[part]);
$('parts').replaceChildren(...(bio?names.slice(0,upgrade):names).map(part=>{const s=document.createElement('span');s.className='chip';s.textContent=part;return s}));
const c=$('comparison').getContext('2d');c.clearRect(0,0,600,180);for(let lv=0;lv<4;lv++){const x=lv*150;rect(c,x+5,5,140,170,lv===upgrade?'#203e4b':'#101e2b');drawUnit(c,u,x+(u.side==='ally'?26:124),26,2,0,'idle',type,lv,50);c.fillStyle=lv===upgrade?'#8ef4f7':'#9aadc0';c.font='13px system-ui';c.fillText(bio?['原生体','外殻成長','器官進化','変異最終形'][lv]:DATA.upgrades[lv].name,x+14,155)}}

let galleryUnits=DATA.units;
function filterGallery(){galleryUnits=DATA.units.filter(u=>($('side').value==='all'||u.side===$('side').value)&&($('faction').value==='all'||u.faction===$('faction').value));$('gallery').height=Math.ceil(galleryUnits.length/8)*125;$('count').textContent=`/ ${galleryUnits.length}`}
function drawGallery(t){const canvas=$('gallery'),c=canvas.getContext('2d'),scale=canvas.width/canvas.clientWidth,scroller=$('scroller');let start=$('stress').checked?0:Math.max(0,Math.floor(scroller.scrollTop*scale/125)),end=$('stress').checked?Math.ceil(galleryUnits.length/8):Math.ceil((scroller.scrollTop+scroller.clientHeight)*scale/125)+1;let drawn=0;
for(let row=start;row<end;row++)for(let col=0;col<8;col++){let i=row*8+col;if(i>=galleryUnits.length)continue;const u=galleryUnits[i],x=col*150,y=row*125;c.save();c.beginPath();c.rect(x,y,150,125);c.clip();rect(c,x,y,150,125,u===DATA.units[selected]?'#1a3543':'#0b1723');rect(c,x+6,y+82,138,1,'#2f4352');const enemy=u.side==='enemy';drawUnit(c,u,x+(enemy?108:15),y+28,1.25,t,action,currentAttack(u),upgrade,54);c.fillStyle=palettes[u.palette].light;c.font='11px system-ui';c.fillText(u.name.slice(-17),x+8,y+16);c.fillStyle='#a0b6c8';c.font='10px system-ui';c.fillText(attackName(u,currentAttack(u))+' / Lv.'+upgrade,x+8,y+108);c.restore();drawn++}return drawn}
function wire(){DATA.units.forEach((u,i)=>{const o=document.createElement('option');o.value=i;o.textContent=u.name;$('unit').append(o)});
$('unit').onchange=()=>{selected=+$('unit').value;time=0;updateDetails()};$('attack').onchange=()=>{tour=false;$('tour').classList.remove('active');time=0;updateDetails()};$('upgrade').onchange=()=>{upgrade=+$('upgrade').value;updateDetails()};
$('actions').onclick=e=>{if(!e.target.dataset.action)return;action=e.target.dataset.action;time=0;document.querySelectorAll('[data-action]').forEach(b=>b.classList.toggle('active',b.dataset.action===action))};
$('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'再生':'一時停止'};$('step').onclick=()=>{paused=true;$('pause').textContent='再生';time+=1/30;render()};$('restart').onclick=()=>{time=0;render()};$('speed').oninput=()=>{$('speedLabel').textContent=(+$('speed').value).toFixed(2)+'×'};
$('tour').onclick=()=>{tour=!tour;$('tour').classList.toggle('active',tour);tourIndex=-1;time=0;if(tour){action='attack';document.querySelectorAll('[data-action]').forEach(b=>b.classList.toggle('active',b.dataset.action===action))}};
$('side').onchange=filterGallery;$('faction').onchange=filterGallery;$('tech').onchange=updateDetails;$('gallery').onclick=e=>{const bounds=$('gallery').getBoundingClientRect();let col=Math.floor((e.clientX-bounds.left)*1200/bounds.width/150),row=Math.floor((e.clientY-bounds.top)*$('gallery').height/bounds.height/125);const u=galleryUnits[row*8+col];if(u){selected=DATA.units.indexOf(u);$('unit').value=selected;time=0;updateDetails();$('stage').scrollIntoView({behavior:'smooth',block:'center'})}};
for(const [key,spec]of Object.entries(ATT)){const tr=document.createElement('tr');for(const v of [spec.name,spec.part,phaseDescriptions[key],spec.budget+'部品']){const td=document.createElement('td');td.textContent=v;tr.append(td)}$('attackTable').append(tr)}
for(const [key,name] of new Map(DATA.units.map(u=>[u.faction,u.factionName]))){const o=document.createElement('option');o.value=key;o.textContent=name;$('faction').append(o)}filterGallery();updateDetails();}
function render(){const begin=performance.now();if(tour){const idx=Math.floor(time/3.2)%7;if(idx!==tourIndex){tourIndex=idx;$('attack').value=Object.keys(ATT)[idx];updateDetails()}}drawStage(time);const n=drawGallery(time);if(typeof drawBaseStage==='function')drawBaseStage(time);lastCost=performance.now()-begin;frameCount++;if(frameCount%15===0)$('metrics').textContent=`描画 ${n} / ${galleryUnits.length}体 · CPU ${lastCost.toFixed(2)} ms/更新 · キャッシュ ${rigs.size}本体 + ${weapons.size}武器`}
function loop(now){const delta=Math.min((now-lastTime)/1000,.1);lastTime=now;if(!paused&&!document.hidden)time+=delta*+$('speed').value;if(now-lastDraw>=1000/30){if(!document.hidden)render();lastDraw=now}requestAnimationFrame(loop)}
window.CombatLab={data:DATA,state,drawUnit,get time(){return time},seek(t){time=t;render()},get selected(){return selected},select(i){selected=i;$('unit').value=i;updateDetails()},render,rigs,weapons};
Promise.all([...DATA.units,...DATA.fortresses].map(u=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=()=>reject(new Error(u.key+' image failed'));im.src=u.sheet}))).then(loaded=>{images=loaded.slice(0,DATA.units.length);fortressImages=loaded.slice(DATA.units.length);wire();setupBase();for(const u of DATA.units)for(let lv=0;lv<4;lv++)rig(u,lv);for(const side of Object.keys(palettes))for(const type of Object.keys(ATT))for(let lv=0;lv<4;lv++)weapon(side,type,lv);$('loading').textContent='500機体・2000改造構成の準備完了';requestAnimationFrame(loop)}).catch(e=>{$('loading').textContent='読み込みエラー: '+e.message;console.error(e)});
// Export the exact cached parts used by this viewer for a game-side atlas importer.
function trimmedEntry(image,key,x,y,pivot){const g=image.getContext('2d'),pixels=g.getImageData(0,0,image.width,image.height).data;let l=image.width,r=-1,t=image.height,b=-1;for(let yy=0;yy<image.height;yy++)for(let xx=0;xx<image.width;xx++)if(pixels[(yy*image.width+xx)*4+3]>=128){l=Math.min(l,xx);r=Math.max(r,xx);t=Math.min(t,yy);b=Math.max(b,yy)}if(r<0)throw new Error('Empty part '+key);return {key,x:x+l,y:y+t,width:r-l+1,height:b-t+1,pivot:[pivot[0]-l,pivot[1]-t]}}
window.CombatLab.exportParts=function(){
    const entries=[],canvas=surface(768,Math.ceil(weapons.size/16)*32),g=canvas.getContext('2d');let i=0;
    for(const [key,img]of weapons){const x=i%16*48,y=Math.floor(i/16)*32;g.drawImage(img,x,y);entries.push(trimmedEntry(img,key,x,y,[8,16]));i++}
    const baseParts=['hull','armor','turret','missile','main','hangar','shield','reactor','capacitor','singularity'];
    const bases=surface(1536,Math.ceil(DATA.fortresses.length*2*baseParts.length/8)*112),bg=bases.getContext('2d'),baseEntries=[];i=0;
    for(let type=0;type<DATA.fortresses.length;type++)for(const side of ['ally','enemy'])for(const part of baseParts){const x=i%8*192,y=Math.floor(i/8)*112;const image=basePart(side,part,type);bg.drawImage(image,x,y);baseEntries.push(trimmedEntry(image,DATA.fortresses[type].key+'/'+side+'/'+part,x,y,[16,16]));i++}
    return {weapons:{png:canvas.toDataURL(),entries},bases:{png:bases.toDataURL(),entries:baseEntries}};
};
