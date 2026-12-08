'use strict';
const $=id=>document.getElementById(id);
const ATT=DATA.attacks;
const ACTIONS=['idle','move','attack','hit','death','victory'];
const LABELS={idle:'待機',move:'移動',attack:'攻撃',hit:'被弾',death:'撃破',victory:'勝利',defeat:'敗北'};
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
function weapon(side,type,lv){const key=[side,type,lv].join('/');if(weapons.has(key))return weapons.get(key);const c=surface(48,32),g=c.getContext('2d'),p=palettes[side];
const art=DATA.weaponArt&&DATA.weaponArt[key];
if(art){const [w,h,px,py,b64]=art,bin=atob(b64),im=g.createImageData(w,h);for(let i=0;i<bin.length;i++)im.data[i]=bin.charCodeAt(i);g.putImageData(im,8-px,16-py);weapons.set(key,c);return c}
g.translate(8,16);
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
let jointForcedPhase=null,jointSmooth=true,worldProjectiles=false;
const fxNoise=i=>{const v=Math.sin(i*12.9898)*43758.5453;return v-Math.floor(v)};
function glowLine(c,x,y,x2,y2,color,width){c.lineCap='butt';c.globalAlpha*=.35;line(c,x,y,x2,y2,color,width+3);c.globalAlpha/=.35;line(c,x,y,x2,y2,color,width);line(c,x,y,x2,y2,'#fff',Math.max(1,width/3))}
function ring(c,x,y,r,color,width=1){c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.arc(x,y,Math.max(.5,r),0,Math.PI*2);c.stroke()}
function disc(c,x,y,r,color){c.fillStyle=color;c.beginPath();c.arc(x,y,Math.max(.5,r),0,Math.PI*2);c.fill()}
function star(c,x,y,r,color){poly(c,[[x-r,y],[x-r*.25,y-r*.25],[x,y-r],[x+r*.25,y-r*.25],[x+r*1.4,y],[x+r*.25,y+r*.25],[x,y+r],[x-r*.25,y+r*.25]],color)}
function zigzag(c,x,y,x2,y2,color,width,seed,amp=3){const n=Math.max(2,Math.round(Math.hypot(x2-x,y2-y)/9));c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.moveTo(x,y);for(let i=1;i<n;i++)c.lineTo(x+(x2-x)*i/n,y+(y2-y)*i/n+(fxNoise(seed+i)-.5)*2*amp);c.lineTo(x2,y2);c.stroke()}
function sparks(c,x,y,q,count,reach,color,seed){for(let i=0;i<count;i++){const a=fxNoise(seed+i)*Math.PI*2,r=reach*(.35+.65*fxNoise(seed+i+9));line(c,x+Math.cos(a)*r*q*.5,y+Math.sin(a)*r*q*.5,x+Math.cos(a)*r*q,y+Math.sin(a)*r*q,i%2?color:'#fff')}}
function blast(c,x,y,q,size,color,seed){/* flash -> fireball -> ring and smoke; q 0..1 */
 if(q<=0||q>=1)return;const a=c.globalAlpha;if(q<.25){disc(c,x,y,size*(.4+q*2.4),'#fff');}else{c.globalAlpha=a*(1-q);disc(c,x,y,size*(.9+q*.5),color);c.globalAlpha=a*(1-q)*.8;disc(c,x-size*.2,y-size*(.2+q),size*.55,'#2a2f3a')}
 c.globalAlpha=a*(1-q);ring(c,x,y,size*(.8+q*1.6),'#fff');sparks(c,x,y,q,5,size*2.2,color,seed);c.globalAlpha=a}
function drawUnit(c,u,x,y,scale,t,mode,type,lv,targetDistance=138,showSockets=false){const {act,p}=state(t,mode,type),pal=palettes[u.palette],facing=u.side==='ally'?1:-1,R=u.rig,bio=u.kind==='organic';
let dx=0,dy=0,tilt=0,alpha=1;
const attacking=act==='attack',charge=pulse(p,.04,.34),fire=p>=.34&&p<.67,fq=clamp((p-.34)/.33,0,1),iq=clamp((p-.56)/.26,0,1),impact=pulse(p,.56,.78),melee=type==='ram'||type==='sword';
if(!R){if(act==='idle')dy=Math.round(Math.sin(t*3)*.6);if(act==='move'){dy=Math.round(Math.sin(t*10));tilt=Math.sin(t*10)*.025}if(act==='hit')tilt=-pulse(p,.1,.7)*.15;if(act==='death'){dy=smooth(p)*10;tilt=smooth(p)*.65}}
if(attacking&&melee)dx+=smooth((p-.22)/.22)*(1-smooth((p-.65)/.30))*Math.max(0,targetDistance-(type==='ram'?40:62));
if(act==='hit'){dx-=pulse(p,.1,.7)*2;alpha=p>.12&&p<.6&&Math.floor(p*20)%2===0?.55:1}
if(act==='death')alpha=1-smooth((p-.74)/.26);
const ground=R?R.ground:u.bounds[3],lift=44-ground-(R?jointAltitude(u):0),box=R?R.box:u.bounds,mid=(box[0]+box[2])/2,wide=box[2]-box[0]+1;
c.save();c.translate(x,y);c.scale(scale*facing,scale);c.imageSmoothingEnabled=false;
/* contact shadow on the ground line: airborne units read as flying */
c.globalAlpha=.34*alpha;c.fillStyle='#02060b';c.beginPath();c.ellipse(mid+dx,45.5,wide*(lift<0?.36:.46),lift<0?1.5:2,0,0,Math.PI*2);c.fill();
c.translate(Math.round(dx),Math.round(dy)+lift);c.translate(24,44);c.rotate(tilt);c.translate(-24,-44);c.globalAlpha=alpha;
const s=u.sockets,tick=Math.floor(t*12);
const fx=lv>0?({prism:'#b2f6ff',orbit:'#ffd38a',verdant:'#a1efad'}[technology(u)]||pal.light):pal.light;
if(!bio&&(act==='move'||(attacking&&type==='ram'&&p>.18&&p<.7))){
 if(lv>=2||R&&(R.kind==='fly'||R.kind==='hover'))poly(c,[[s.rear[0]-6,s.rear[1]+6],[s.rear[0]-6,s.rear[1]+10],[s.rear[0]-12-(tick%3)*2,s.rear[1]+8]],fx);
 if(R&&R.kind==='tracks')for(let i=0;i<3;i++){const q=((t*3+i/3)%1);c.globalAlpha=alpha*(1-q)*.5;rect(c,box[0]-2-q*9,44-lift-2-q*5-i%2,2+i%2,2,'#8d8f86')}c.globalAlpha=alpha}
let port=s.weapon,aim=0;
if(R){const phase=jointForcedPhase===null?(act==='move'?(t*12%8)/8:act==='idle'?(t*4%4)/4:act==='victory'?(t*8%4)/4:p):jointForcedPhase;port=drawArticulated(c,u,lv,act,phase,jointSmooth);aim=port[2]}else c.drawImage(rig(u,lv),-8,-8);
const moduleScale=DATA.weaponArt?.6:.70+lv*.05,imageScale=DATA.weaponArt?1:moduleScale;
let angle=aim+(type==='sword'?(attacking?-1.5+smooth((p-.22)/.32)*2.5:-.45):0);
let recoil=attacking&&fire?Math.round(Math.abs(Math.sin(p*75))*2)+(fq<.2?2:0):0;
let expand=!bio&&attacking&&['strongest','finisher'].includes(type)?smooth((p-.08)/.22)*3:0;
c.save();c.translate(port[0],port[1]);c.rotate(angle);c.scale(imageScale,imageScale);c.drawImage(weapon(u.palette,type,lv),-8-recoil,-16);
if(expand){rect(c,6,-9-expand,18,2,pal.steel);rect(c,6,8+expand,18,2,pal.steel);line(c,5,-4,8,-8-expand,pal.mid);line(c,5,4,8,8+expand,pal.mid)}
if(type==='finisher'){c.drawImage(weapon(u.palette,'beam',lv),-12,-28-expand)}
if(attacking&&type==='sword'&&charge>0&&!bio){const g=4+charge*20;rect(c,g,-1,3,2,'#fff')}
c.restore();
const cy=44-lift-14;                                   /* torso height of a grounded target, in this frame */
if(attacking){const reach=((bio?18:type==='special'?17:28)-recoil)*moduleScale,mx=port[0]+Math.cos(aim)*reach,my=port[1]+Math.sin(aim)*reach,end=24+targetDistance-dx,ey=melee?my:cy,len=Math.max(1,end-mx),at=q=>[mx+len*q,my+(ey-my)*q];
if(charge>0){const r=Math.max(1,Math.round(charge*3));
 if(type==='machinegun'){if(tick%2)rect(c,mx-1,my-1,2,2,bio?fx:'#fff3be')}
 else if(type==='ram'){for(let i=0;i<3;i++)rect(c,box[0]-3-i*4-charge*4,44-lift-2-i,3,1,bio?'#8d8f86':fx)}
 else if(type!=='sword'){for(let i=0;i<4;i++){const a=i*Math.PI/2+p*9,d=9*(1-charge)+2;rect(c,mx+Math.cos(a)*d,my+Math.sin(a)*d,1,1,fx)}rect(c,mx-r,my-r,r*2,r*2,fx);rect(c,mx-r/2,my-r/2,r,r,'#fff')}
 if(type==='strongest'&&!bio)zigzag(c,port[0],port[1]-3,mx,my-3,'#fff',1,tick,2);
 if(type==='finisher'){rect(c,s.core[0]-2,s.core[1]-2,5,5,'#fff6d0');if(tick%2)line(c,s.core[0],s.core[1],port[0],port[1],fx)}}
if(fire){
 if(type==='beam'){const w=2+(lv>=2?1:0)+(tick%2);if(bio){zigzag(c,mx,my,end,ey,fx,2,tick,4);zigzag(c,mx,my,end,ey,'#fff',1,tick+40,2)}else glowLine(c,mx,my,end,ey,fx,w);star(c,mx,my,3+tick%2,'#fff')}
 if(type==='strongest'){if(bio){for(let i=0;i<4;i++){const q=(fq+i/4)%1,[bx,by]=at(q);c.globalAlpha=alpha*(1-q);c.strokeStyle=fx;c.lineWidth=2;c.beginPath();c.arc(bx-6,by,6+q*10,-.9,.9);c.stroke()}c.globalAlpha=alpha}
  else{c.globalAlpha=alpha*(1-fq*.7);glowLine(c,mx,my,end+40,ey,fx,(5+(lv>=2?1:0))*(1-fq*.6));c.globalAlpha=alpha;for(let i=1;i<5;i++){const [bx,by]=at(i/5);c.globalAlpha=alpha*(1-fq);c.strokeStyle='#fff';c.lineWidth=1;c.beginPath();c.ellipse(bx,by,1+fq*3,3+fq*7,0,0,Math.PI*2);c.stroke()}c.globalAlpha=alpha;if(fq<.3)star(c,mx,my,7,'#fff')}}
 if(type==='finisher'){const w=5+(lv>=2?1:0),ux=port[0]+(24-recoil)*moduleScale,uy=port[1]+(-12-expand)*moduleScale;if(bio){for(let k=0;k<2;k++){c.strokeStyle=k?'#fff':fx;c.lineWidth=k?1:4;c.beginPath();for(let i=0;i<=12;i++){const [bx,by]=at(i/12);c.lineTo(bx,by+Math.sin(i*1.3+t*30)*3*(1-i/12))}c.stroke()}}
  else{glowLine(c,mx,my,end,ey,fx,w);glowLine(c,ux,uy,end,ey,fx,2);for(let i=0;i<8;i++){const [bx,by]=at((i+(t*6%1))/8);rect(c,bx,by+Math.sin(i*1.7+t*40)*4,2,1,'#fff')}}star(c,mx,my,5+tick%2*2,'#fff')}
 if(type==='machinegun'){for(let i=0;i<3;i++){const q=((p-.34)*8+i/3)%1,[bx,by]=at(q);if(bio)disc(c,bx,by+Math.sin(q*9+i)*2,1.5,fx);else{line(c,bx,by,bx+5,by+(ey-my)*5/len,'#fff3be');rect(c,bx-3,by,3,1,fx)}}
  if(tick%2===0){if(bio)rect(c,mx,my-2,3,3,fx);else star(c,mx+1,my,3,'#ffe1a2')}
  if(!bio)for(let i=0;i<2;i++){const q=(fq*3+i*.5)%1;rect(c,port[0]-2-q*7,port[1]-3-Math.sin(q*Math.PI)*7+q*6,2,1,'#d9b668')}}
 if(type==='special'){if(fq<.25&&!bio)star(c,mx,my,4,'#ffe1a2');for(let i=0;i<3;i++){const q=(fq*2+i/3)%1;c.globalAlpha=alpha*(1-q)*.6;disc(c,mx-4-q*8,my-2-q*6-i,1.5+q*2,'#9aa0a6')}c.globalAlpha=alpha;
  if(!worldProjectiles)for(let i=0;i<2;i++){const q=clamp((p-.34-i*.07)/.25,0,1);if(q<=0||q>=1)continue;const bx=mx+len*q,by=my+(ey-my)*q-Math.sin(q*Math.PI)*(12+i*6);if(bio){poly(c,[[bx-4,by],[bx,by-2],[bx+3,by],[bx,by+3]],fx);rect(c,bx-7,by,3,1,pal.mid)}else{rect(c,bx-5,by,6,2,pal.steel);rect(c,bx+1,by,1,2,'#fff');rect(c,bx-8,by,3,1,'#ffb35c');for(let k=1;k<4;k++){c.globalAlpha=alpha*(.5-k*.12);disc(c,bx-8-k*4,by+k,1.5,'#9aa0a6')}c.globalAlpha=alpha}}}
 if(type==='sword'){const a0=-1.5+smooth((p-.22)/.32)*2.5,px=port[0],py=port[1],r0=15*moduleScale,r1=33*moduleScale;
  for(let i=0;i<(bio?3:1);i++){const off=i*4;c.globalAlpha=alpha*(1-fq)*.9;c.fillStyle=fx;c.beginPath();c.arc(px+off,py,r1-off,a0-1.1,a0+.15);c.arc(px+off+3,py+1,r0,a0+.15,a0-1.1,true);c.closePath();c.fill()}c.globalAlpha=alpha;line(c,px+Math.cos(a0)*r0,py+Math.sin(a0)*r0,px+Math.cos(a0)*r1,py+Math.sin(a0)*r1,'#fff',1)}
 if(type==='ram'){for(let i=0;i<4;i++){const yy=box[1]+4+i*((box[3]-box[1])/4);line(c,box[0]-2,yy,box[0]-10-fxNoise(i+tick)*8,yy,i%2?fx:'#fff')}}
}
if(iq>0&&iq<1&&!(type==='special'&&worldProjectiles)){const big=type==='finisher'?9:type==='strongest'?7:type==='special'?7:type==='ram'?5:4;
 if(type==='sword'){c.globalAlpha=alpha*(1-iq);for(let i=0;i<(bio?3:2);i++)line(c,end-7+i*3,ey-7,end+3+i*3,ey+7,i?fx:'#fff',2);c.globalAlpha=alpha;sparks(c,end,ey,iq,5,10,fx,7)}
 else if(type==='machinegun'){for(let i=0;i<3;i++){const q=(iq*3+i/3)%1;sparks(c,end+(fxNoise(i+tick)-.5)*8,ey+(fxNoise(i+tick+3)-.5)*10,q,3,5,bio?fx:'#ffe1a2',i)}}
 else{blast(c,end,ey,iq,big,bio?fx:type==='beam'?fx:'#ffb35c',3);if(type==='strongest'||type==='finisher'){c.globalAlpha=alpha*(1-iq);rect(c,end-1,ey-16-iq*10,2,32+iq*20,'#fff');c.globalAlpha=alpha;ring(c,end,ey,big*(1.5+iq*2.5),fx)}if(type==='ram')for(let i=0;i<4;i++){const q=iq;rect(c,end+(fxNoise(i)-.3)*14*q,ey-Math.sin(q*Math.PI)*(6+i*3)+q*8,2,2,pal.steel)}}}
if(p>=.67&&p<.95&&!melee&&!bio){const q=(p-.67)/.28;for(let i=0;i<2;i++){c.globalAlpha=alpha*(1-q)*.5;disc(c,mx+i*2,my-3-q*7-i*2,1.5+q*1.5,'#aeb4ba')}c.globalAlpha=alpha}
}
if(act==='death'){const cx=mid,cyb=(box[1]+box[3])/2+(R?(p*(R.drop+jointAltitude(u))):0);
 for(let i=0;i<3;i++){const q=clamp((p-.04-i*.14)/.36,0,1),bx=cx+(fxNoise(i+u.id)-.5)*wide*.7,by=cyb+(fxNoise(i+u.id+5)-.5)*10;c.globalAlpha=1;if(bio){if(q>0&&q<1){c.globalAlpha=1-q;for(let k=0;k<5;k++){const a=fxNoise(k+i*7)*Math.PI*2,r=q*(6+k*2);disc(c,bx+Math.cos(a)*r,by+Math.sin(a)*r+q*q*8,1.5,k%2?fx:pal.mid)}}}else blast(c,bx,by,q,5+i,'#ffb35c',i*5+u.id)}
 if(!bio)for(let i=0;i<5;i++){const q=clamp((p-.1)/.6,0,1),a=-Math.PI*(.15+.7*fxNoise(i+u.id*3)),v=18+fxNoise(i+2)*16;c.globalAlpha=q<1?1:0;rect(c,cx+Math.cos(a)*v*q,cyb+Math.sin(a)*v*q+q*q*26,2,2,i%2?pal.steel:pal.mid)}
 if(!bio)for(let i=0;i<3;i++){const q=(p*1.6+i/3)%1;c.globalAlpha=(1-q)*.5*clamp(p*3,0,1)*alpha;disc(c,cx+(i-1)*4,cyb-q*16,2+q*3,'#2a2f3a')}c.globalAlpha=alpha}
if(act==='defeat'&&!bio&&tick%7<2){sparks(c,mid+(fxNoise(tick)-.5)*8,(box[1]+box[3])/2,.6,3,5,fx,tick)}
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
/* gated: the animation loop skips canvases that are off screen (window.LabVisible, a Set of ids kept by an IntersectionObserver in battle-lab.js). seek()/render() draw everything. */
function render(gated){const begin=performance.now(),on=id=>!gated||!window.LabVisible||window.LabVisible.has(id);if(tour){const idx=Math.floor(time/3.2)%7;if(idx!==tourIndex){tourIndex=idx;$('attack').value=Object.keys(ATT)[idx];updateDetails()}}if(on('stage'))drawStage(time);const n=on('gallery')?drawGallery(time):0;if(typeof drawBaseStage==='function'&&(on('baseStage')||on('baseCompare')||on('baseGallery')))drawBaseStage(time);lastCost=performance.now()-begin;frameCount++;if(frameCount%15===0)$('metrics').textContent=`描画 ${n} / ${galleryUnits.length}体 · CPU ${lastCost.toFixed(2)} ms/更新 · キャッシュ ${rigs.size}本体 + ${weapons.size}武器`}
function loop(now){const delta=Math.min((now-lastTime)/1000,.1);lastTime=now;if(!paused&&!document.hidden)time+=delta*+$('speed').value;if(now-lastDraw>=1000/30){if(!document.hidden)render(true);lastDraw=now}requestAnimationFrame(loop)}
window.CombatLab={data:DATA,state,drawUnit,get time(){return time},seek(t){time=t;render()},get selected(){return selected},select(i){selected=i;$('unit').value=i;updateDetails()},render,rigs,weapons};
Promise.all([...DATA.units,...DATA.fortresses].map(u=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=()=>reject(new Error(u.key+' image failed'));im.src=u.sheet}))).then(loaded=>{images=loaded.slice(0,DATA.units.length);fortressImages=loaded.slice(DATA.units.length);wire();setupBase();for(const u of DATA.units)for(let lv=0;lv<4;lv++)rig(u,lv);for(const side of Object.keys(palettes))for(const type of Object.keys(ATT))for(let lv=0;lv<4;lv++)weapon(side,type,lv);$('loading').textContent=DATA.units.length+'機体・'+(DATA.units.length*4)+'改造構成の準備完了';requestAnimationFrame(loop);window.CombatLabReady=true;window.dispatchEvent(new Event('combatlab-ready'))}).catch(e=>{$('loading').textContent='読み込みエラー: '+e.message;console.error(e)});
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
