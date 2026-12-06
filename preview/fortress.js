const baseCache=new Map();let fortressImages=[],baseType=0;
const BASE_LABELS={move:'走行',artillery:'長距離榴弾砲',missile:'誘導弾',main:'戦略主砲',shield:'防御シールド',deploy:'機体発進',hit:'被弾',strongest:'最強装備・全砲門斉射',charged:'必殺・荷電粒子砲',blackhole:'必殺・ブラックホールキャノン'};
const BASE_LEVELS=['移動司令車','装甲・砲塔増設','迎撃・誘導弾増設','戦略主砲・格納庫増設','最終戦略改造'];
const BASE_ACTIONS=[['move','artillery','hit'],['move','artillery','hit'],['move','artillery','missile','shield','hit'],['move','artillery','missile','main','shield','deploy','hit'],['move','artillery','missile','main','shield','deploy','hit','strongest','charged','blackhole']];
function basePart(side,part,type=baseType){const key=type+'/'+side+'/'+part;if(baseCache.has(key))return baseCache.get(key);const c=surface(192,112),g=c.getContext('2d'),p={...palettes[side],light:side==='ally'?DATA.fortresses[type].accent:palettes.enemy.light},b=DATA.fortresses[type];
g.translate(16,16);
if(part==='hull'){g.imageSmoothingEnabled=false;g.drawImage(fortressImages[type],0,0);baseCache.set(key,c);return c}
const reference={turret:[94,34],main:[97,27],missile:[26,41],reactor:[12,47],shield:[18,24],hangar:[35,60],capacitor:[12,47],singularity:[97,27]};
if(reference[part]){const anchor=b.sockets[part]||b.sockets[part==='capacitor'?'reactor':'main'];g.translate(anchor[0],anchor[1]);g.scale(.7,.7);g.translate(-reference[part][0],-reference[part][1])}
if(part==='armor'){for(const [x,y] of b.sockets.armor)plate(g,x-4,y-3,9,6,p)}
if(part==='turret'){plate(g,80,25,30,12,p);rect(g,85,22,21,4,p.mid);rect(g,101,24,34,4,p.dark);rect(g,103,24,29,1,p.steel);rect(g,131,22,4,7,p.mid)}
if(part==='missile'){plate(g,18,24,17,18,p);for(let y=27;y<39;y+=4){rect(g,21,y,11,2,p.dark);rect(g,29,y,3,1,p.light)}plate(g,72,16,14,13,p);rect(g,76,19,6,3,p.light)}
if(part==='main'){plate(g,60,28,39,11,p);plate(g,87,15,25,14,p);rect(g,109,17,31,7,p.dark);rect(g,112,18,25,2,p.steel);rect(g,136,15,5,12,p.mid);rect(g,140,18,2,6,p.light)}
if(part==='hangar'){plate(g,22,40,25,21,p);rect(g,24,43,21,17,p.dark);for(let y=44;y<59;y+=4)rect(g,25,y,18,2,p.mid);rect(g,22,39,25,2,p.light)}
if(part==='shield'){line(g,18,24,18,12,p.steel,2);rect(g,14,9,9,4,p.mid);rect(g,17,9,3,2,p.light)}
if(part==='reactor'){plate(g,4,32,15,15,p);rect(g,7,36,8,6,p.light);for(let x=7;x<17;x+=3)rect(g,x,29,1,3,p.steel)}
if(part==='capacitor'){for(let i=0;i<3;i++){plate(g,2+i*5,22,4,13,p);rect(g,3+i*5,25,2,7,p.light)}}
if(part==='singularity'){g.strokeStyle=p.steel;g.lineWidth=3;g.beginPath();g.ellipse(130,20,7,12,0,0,Math.PI*2);g.stroke();rect(g,114,17,16,6,p.dark);rect(g,127,17,3,6,p.light)}
baseCache.set(key,c);return c}
function drawFortress(c,side,lv,x,y,scale,t,mode,p,type=baseType){const pal=palettes[side],b=DATA.fortresses[type],mobility=b.mobility,drive=mode==='move',fire=p>.30&&p<.68,recoil=fire?Math.round(Math.sin((p-.30)/.38*Math.PI)*3):0;
c.save();c.translate(x,y+(74-b.bounds[3])*scale+(drive?Math.sin(t*(mobility==='legs'?7:12))*scale*.35:0));c.scale(scale,scale);c.imageSmoothingEnabled=false;
if(mode==='hit'&&p>.2&&p<.6&&Math.floor(p*18)%2===0)c.globalAlpha=.5;
c.drawImage(basePart(side,'hull',type),-16,-16);if(drive){if(['tracks','wheels','train','pontoons'].includes(mobility)){for(let xx=25;xx<124;xx+=18)rect(c,xx+(Math.floor(t*10)%3),72,3,1,pal.steel)}else if(mobility==='legs'){for(let xx=25;xx<124;xx+=25){const step=Math.sin(t*8+xx)*2;line(c,xx,67,xx+step,74,pal.mid,2)}}else{line(c,20,76,45,76,pal.light);line(c,90,76,120,76,pal.light)}}
c.drawImage(basePart(side,'turret',type),-16-(mode==='artillery'?recoil:0),-16);
if(lv>=1)c.drawImage(basePart(side,'armor',type),-16,-16);
if(lv>=2){c.drawImage(basePart(side,'missile',type),-16,-16);c.drawImage(basePart(side,'shield',type),-16,-16);c.drawImage(basePart(side,'reactor',type),-16,-16)}
if(lv>=3){c.drawImage(basePart(side,'main',type),-16-(['main','charged','blackhole','strongest'].includes(mode)?recoil:0),-16);c.drawImage(basePart(side,'hangar',type),-16,-16)}
if(lv>=4){c.drawImage(basePart(side,'capacitor',type),-16,-16);c.drawImage(basePart(side,'singularity',type),-16,-16)}
if(['main','charged','blackhole','strongest'].includes(mode)){let expand=smooth((p-.06)/.22)*3;rect(c,b.sockets.main[0]+12,b.sockets.main[1]-10-expand,17,1,pal.steel);rect(c,b.sockets.main[0]+12,b.sockets.main[1]+1+expand,17,1,pal.steel)}
if(mode==='deploy'){const opening=smooth(p/.25);rect(c,b.sockets.hangar[0]-8,b.sockets.hangar[1]-12,15,12*opening,pal.dark);rect(c,b.sockets.hangar[0]-7,b.sockets.hangar[1],22,1,pal.steel)}
if(mode==='shield'){const r=18+Math.sin(p*Math.PI)*4;line(c,137,37-r,143,37,pal.light,2);line(c,143,37,137,37+r,pal.light,2);line(c,137,37-r,126,37-r-5,pal.light)}
if(drive){for(let i=0;i<3;i++)rect(c,5-i*6-(Math.floor(t*10)%3),73+i%2,4,1,pal.steel)}
c.restore()}
function drawBaseStage(t){if($('fortressFleet').open)drawFortressFleet(t);const canvas=$('baseStage'),c=canvas.getContext('2d'),side=$('baseSide').value,pal={...palettes[side],light:side==='ally'?DATA.fortresses[baseType].accent:palettes.enemy.light};let mode=$('baseAction').value;const duration=3.2,allowed=BASE_ACTIONS[baseLevel];if(mode==='cycle')mode=allowed[Math.floor(t/duration)%allowed.length];const p=(t%duration)/duration;stageEnvironment(c,1200,400,mode==='move'?t:0,environment);
// Distant target is deliberately smaller: projectiles travel to a separate depth plane.
c.save();c.translate(1008,281);c.scale(-.78,.78);drawFortress(c,side==='ally'?'enemy':'ally',2,0,0,1,0,'move',p);c.restore();
const bx=80,by=184,scale=2.25;drawFortress(c,side,baseLevel,bx,by,scale,t,mode,p);
const endX=962,endY=309,b=DATA.fortresses[baseType],bodyOffset=(74-b.bounds[3])*scale;
const origin=(part,offset)=>[bx+(b.sockets[part][0]+offset[0]*.7)*scale,by+bodyOffset+(b.sockets[part][1]+offset[1]*.7)*scale];
const gun=origin('turret',[40,-9]),main=origin('main',[44,-6]),missile=origin('missile',[6,-13]);
const kick=p>.30&&p<.68?Math.round(Math.sin((p-.30)/.38*Math.PI)*3)*scale:0;if(mode==='artillery')gun[0]-=kick;if(['main','charged','blackhole','strongest'].includes(mode))main[0]-=kick;
if(mode==='artillery'&&p>.28&&p<.79){const q=clamp((p-.28)/.48,0,1),sx=gun[0],sy=gun[1];let xx=sx+(endX-sx)*q,yy=sy+(endY-sy)*q-Math.sin(q*Math.PI)*160;rect(c,xx-5,yy-2,10,4,'#ffe9b9');line(c,xx-11,yy+2,xx-24,yy+8,pal.light,2)}
if(mode==='missile'){for(let i=0;i<3;i++){const q=clamp((p-.22-i*.07)/.45,0,1);if(q>0&&q<1){const sx=missile[0],sy=missile[1],xx=sx+(endX-sx)*q,yy=sy+(endY-sy)*q-Math.sin(q*Math.PI)*(130+i*19);rect(c,xx-8,yy,14,5,pal.steel);rect(c,xx-18,yy+1,10,2,pal.light)}}}
if(mode==='main'){const sx=main[0],sy=main[1];if(p>.08&&p<.33){const a=pulse(p,.08,.33)*10;rect(c,sx-a,sy-a,a*2,a*2,pal.light)}if(p>.33&&p<.67){line(c,sx,sy,endX,endY,pal.light,11);line(c,sx,sy,endX,endY,'#fff5de',3);line(c,sx,sy-12,endX,endY,pal.steel,2)}}
if(mode==='strongest'){
    if(p>.28&&p<.70){line(c,main[0],main[1],endX,endY,pal.light,6);for(let i=0;i<4;i++){const q=((p-.28)*4+i/4)%1;rect(c,gun[0]+(endX-gun[0])*q,gun[1]+(endY-gun[1])*q,9,2,'#ffe4a8')}for(let i=0;i<2;i++){const q=clamp((p-.28-i*.08)/.32,0,1);if(q<1){const xx=missile[0]+(endX-missile[0])*q,yy=missile[1]+(endY-missile[1])*q-Math.sin(q*Math.PI)*95;rect(c,xx-7,yy,12,4,pal.steel);rect(c,xx-14,yy+1,7,2,pal.light)}}}
}
if(mode==='charged'){
    const [sx,sy]=main,charge=pulse(p,.05,.36);
    if(charge){const r=charge*13;c.strokeStyle='#b6f4ff';c.lineWidth=2;c.beginPath();c.ellipse(sx,sy,r*.6,r,0,0,Math.PI*2);c.stroke();for(let i=0;i<4;i++){const a=i*Math.PI/2+t*2;line(c,sx+Math.cos(a)*r*2,sy+Math.sin(a)*r*2,sx,sy,'#92cdf7',1)}}
    if(p>.36&&p<.70){line(c,sx,sy,endX,endY,'#588bf6',17);line(c,sx,sy,endX,endY,'#99e9ff',9);line(c,sx,sy,endX,endY,'#fff',3);for(let i=0;i<4;i++){const q=(i/4+p*3)%1,xx=sx+(endX-sx)*q,yy=sy+(endY-sy)*q;line(c,xx-6,yy-6,xx+6,yy+6,'#d1fbff',2)}}
}
if(mode==='blackhole'){
    const [sx,sy]=main;
    if(p>.06&&p<.32){const r=pulse(p,.06,.32)*10;c.strokeStyle='#e7b2ff';c.lineWidth=3;c.beginPath();c.ellipse(sx,sy,r*.6,r,0,0,Math.PI*2);c.stroke();rect(c,sx-2,sy-2,4,4,'#fff1fb')}
    if(p>.32&&p<.94){const q=clamp((p-.32)/.30,0,1),xx=sx+(endX-sx)*q,yy=sy+(endY-sy)*q,r=q<1?8:8+pulse(p,.62,.94)*25;c.save();c.translate(xx,yy);c.strokeStyle='#e5a8ff';c.lineWidth=3;c.beginPath();c.ellipse(0,0,r*1.7,r*.5,-.3,0,Math.PI*2);c.stroke();c.fillStyle='#03040b';c.beginPath();c.arc(0,0,r,0,Math.PI*2);c.fill();c.strokeStyle='#a895e5';c.lineWidth=2;c.stroke();for(let i=0;i<6;i++){const a=i*Math.PI/3-t*3,rr=r+6;line(c,Math.cos(a)*rr,Math.sin(a)*rr,Math.cos(a+.4)*(rr+7),Math.sin(a+.4)*(rr+7),'#cfbaff',2)}c.restore()}
}
if(['artillery','missile','main','strongest','charged'].includes(mode)&&p>.73&&p<.95){const size=pulse(p,.73,.95)*22;for(let i=0;i<6;i++){const a=i*Math.PI/3;line(c,endX+Math.cos(a)*4,endY+Math.sin(a)*4,endX+Math.cos(a)*size,endY+Math.sin(a)*size,i%2?'#ffe9b9':pal.light,3)}}
if(mode==='deploy'){const u=DATA.units[side==='ally'?0:100];drawUnit(c,u,bx+80+smooth((p-.22)/.6)*330,260,1.6,t,'move',u.primary,1,60)}
c.fillStyle='#d4e4ef';c.font='14px system-ui';c.fillText(DATA.fortresses[baseType].name+' / '+BASE_LEVELS[baseLevel]+' / '+BASE_LABELS[mode],24,28);c.fillStyle='#94afbf';c.font='12px system-ui';c.fillText('遠距離標的',920,264);$('basePhase').textContent=BASE_LABELS[mode]+' / '+(p<.28?'準備':p<.73?'動作':'復帰');
const comp=$('baseCompare').getContext('2d');comp.clearRect(0,0,1500,160);for(let lv=0;lv<5;lv++){rect(comp,lv*300+3,4,294,150,lv===baseLevel?'#203b48':'#0a1825');drawFortress(comp,side,lv,lv*300+24,12,1.65,0,'move',0);comp.fillStyle=lv===baseLevel?pal.light:'#9eafc3';comp.font='12px system-ui';comp.fillText('0'+lv+' '+BASE_LEVELS[lv],lv*300+22,146)}}
function drawFortressFleet(t){const c=$('baseGallery').getContext('2d'),side=$('baseSide').value;for(let type=0;type<10;type++)for(let lv=0;lv<5;lv++){const x=lv*300,y=type*150;rect(c,x+2,y+2,296,146,type===baseType&&lv===baseLevel?'#203c48':'#0b1824');let mode=$('baseAction').value;if(mode==='cycle')mode=BASE_ACTIONS[lv][Math.floor(t/3.2)%BASE_ACTIONS[lv].length];if(!BASE_ACTIONS[lv].includes(mode))mode='move';drawFortress(c,side,lv,x+22,y+12,1.65,t,mode,(t%3.2)/3.2,type);c.fillStyle=DATA.fortresses[type].accent;c.font='11px system-ui';c.fillText(DATA.fortresses[type].name+' / 0'+lv,x+12,y+141)}}
function setupBase(){DATA.fortresses.forEach((b,i)=>{const o=document.createElement('option');o.value=i;o.textContent=b.name;$('baseType').append(o)});$('baseType').onchange=()=>{baseType=+$('baseType').value;time=0};function refresh(){baseLevel=+$('baseLevel').value;for(const o of $('baseAction').options)o.disabled=o.value!=='cycle'&&!BASE_ACTIONS[baseLevel].includes(o.value);if($('baseAction').selectedOptions[0].disabled)$('baseAction').value='cycle';time=0}
$('environment').onchange=()=>{environment=$('environment').value};$('baseLevel').onchange=refresh;$('baseAction').onchange=()=>{time=0};$('baseSide').onchange=()=>{time=0};$('baseGallery').onclick=e=>{const r=$('baseGallery').getBoundingClientRect(),type=Math.floor((e.clientY-r.top)*1500/r.height/150),lv=Math.floor((e.clientX-r.left)*1500/r.width/300);if(type<10&&lv<5){baseType=type;$('baseType').value=type;$('baseLevel').value=lv;refresh();$('baseStage').scrollIntoView({behavior:'smooth',block:'center'})}};refresh()}
