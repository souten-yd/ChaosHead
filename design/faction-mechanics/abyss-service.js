'use strict';

const abyssService=[
  {id:'abyss-ray',name:'スクラップ・レイ',rank:'機体',mobility:'折り畳み鰭・滑空',
   origin:'水没船の底で破片を回収する運搬機。左右のひれをたたんで狭い隙間へ滑り込む。',
   colors:['#9bd9c1','#365954','#e7ffac'],depthRig:'ray',weapons:['縁鰭パルス','片鰭回避','折鰭・反転水圧']},
  {id:'abyss-plummet',name:'プラメット',rank:'機体',mobility:'浮力室・垂直昇降',
   origin:'水中の縦穴を測る吊錘艇。浮力室をくぼませて沈み、外周の弁から排水して浮上する。',
   colors:['#bdd7eb','#3d516a','#ffd996'],depthRig:'plummet',weapons:['測深短射','急沈制動','浮力室逆噴射']},
  {id:'abyss-tether',name:'サルベージ・テザー',rank:'機体',mobility:'伸縮索・牽引',
   origin:'泥に沈んだ機器を引き出す回収機。片側の索を岩に掛けて胴体を引き寄せ、もう片方で荷を取る。',
   colors:['#dda58d','#51434d','#abf4e9'],depthRig:'tether',weapons:['索端打ち','交差牽引','二索同時引き']},
  {id:'abyss-urchin',name:'フォーム・アーチン',rank:'機体',mobility:'球殻・反動回転',
   origin:'熱水域の弁を修理する球状機。外殻の噴射口を順番に開け、回転しながら障害物をかわす。',
   colors:['#c7b8e6','#514972','#ffd5ae'],depthRig:'sphere',weapons:['外殻短射','逆回転噴射','環状泡槌']},
  {id:'abyss-loop',name:'ゼリー・ループ',rank:'機体',mobility:'中空胴・収縮推進',
   origin:'海底の配管にまたがる点検機。輪状の胴を収縮させて水を送り、固定具を閉じて流れに耐える。',
   colors:['#81b5df','#2d4869','#f2e6ff'],depthRig:'loop',weapons:['内輪パルス','留具締結','輪圧放出']},
  {id:'abyss-silt',name:'シルト・スクーター',rank:'機体',mobility:'腹膜・泥上滑走',
   origin:'泥に埋もれた計器を探す機体。腹の膜を交互に持ち上げ、海底をかき乱さずに進む。',
   colors:['#caceac','#4d5b57','#ffe1a7'],depthRig:'silt',weapons:['沈泥短射','腹膜折り返し','泥面せん断波']},
  {id:'abyss-valve',name:'クロス・ヴァルブ',rank:'機体',mobility:'四弁・直交噴射',
   origin:'流れが交差する分岐管の点検機。向かい合う弁を一対ずつ開き、向きを保ったまま直角に移動する。',
   colors:['#b3bce8','#414d69','#ffc99c'],depthRig:'valve',weapons:['差圧短射','直交弁開放','四弁圧差噴流']},
  {id:'abyss-brine',name:'ブライン・スクリュー',rank:'機体',mobility:'同軸二重ねじ・潜航',
   origin:'塩分の濃い水層を横切る採水機。二重ねじを逆回転させ、層の境界で胴が振られるのを防ぐ。',
   colors:['#d3afbe','#543f59','#d7fff0'],depthRig:'brine',weapons:['採水管パルス','逆ねじ後退','二重螺旋水撃']},
];

function depthHull(unit,x,y,rx,ry,angle) {
  const [edge,shell,light]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  ctx.beginPath();
  ctx.ellipse(0,0,rx,ry,0,0,tau);
  ctx.fillStyle=shell;
  ctx.fill();
  ctx.strokeStyle=edge;
  ctx.lineWidth=2;
  ctx.stroke();
  ctx.beginPath();
  ctx.ellipse(rx*.14,-ry*.11,rx*.65,ry*.59,0,-2.8,-.39);
  ctx.strokeStyle=light;
  ctx.stroke();
  ctx.restore();
}

function depthFin(unit,join,tip,bend) {
  const [edge,shell,light]=unit.colors;
  ctx.beginPath();
  ctx.moveTo(...join);
  ctx.quadraticCurveTo(tip[0]+12,join[1]+bend,tip[0],tip[1]);
  ctx.quadraticCurveTo(join[0]-21,tip[1]*.46,join[0],join[1]);
  ctx.fillStyle=shell;
  ctx.fill();
  ctx.strokeStyle=edge;
  ctx.lineWidth=2;
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(...join);
  ctx.lineTo(...tip);
  ctx.strokeStyle=light;
  ctx.lineWidth=1;
  ctx.stroke();
}

let abyssEffects=true;
function depthJet(unit,x,y,r,arc=1) {
  if(!abyssEffects&&x>65)return;
  ctx.beginPath();
  ctx.ellipse(x,y,r*.56,r,0,-arc,arc);
  ctx.strokeStyle=unit.colors[2];
  ctx.lineWidth=2.3;
  ctx.stroke();
}

function depthRay(unit,mode,t,p,c,battle=false) {
  const wave=Math.sin(t*(mode===1?5:2.2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*51):0,wave*(mode===1?19:6));
  for(const side of [-1,1]){
    const fold=mode===3?(side===1?c:0):mode===4?c*.76:0;
    depthFin(unit,[6,side*4],[-57+fold*30,side*(43+wave*8)],side*(15-fold*9));
  }
  depthHull(unit,4,0,38,12+c*3,wave*.07);
  if(mode===2&&p>.36)depthJet(unit,49+p*149,-10,9,.7);
  if(mode===3)depthJet(unit,-13+c*81,31,8+c*24,.48);
  if(mode===4&&p>.38)for(let i=0;i<4;i++)depthJet(unit,42+(p-.38)*166-i*19,0,12+i*9+c*7);
}

function depthPlummet(unit,mode,t,p,c,battle=false) {
  const bob=Math.sin(t*(mode===1?3.4:2.1));
  ctx.translate(mode===1?(battle?0:28*Math.sin(t*2)):0,bob*(mode===1?35:7)+(mode===3?42*c:0)-(mode===4?19*c:0));
  depthHull(unit,0,-7,21+5*c,41-11*c,bob*.09);
  for(const side of [-1,1]){
    depthFin(unit,[side*8,13],[side*(31+c*11),35],side*12);
    depthHull(unit,side*17,30,8,12,.11*side);
    if(mode===4&&p>.34)depthJet(unit,99+(p-.34)*91,side*(21+c*8),10+c*22);
  }
  if(mode===2&&p>.38)depthJet(unit,53+p*144,10,12);
  if(mode===3)depthJet(unit,-11,-39-c*19,8+c*14,Math.PI);
}

function depthTether(unit,mode,t,p,c,battle=false) {
  const flow=Math.sin(t*(mode===1?5:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*45):0,flow*6);
  depthHull(unit,-11,0,35,18,flow*.12);
  for(const side of [-1,1]){
    const tip=[54+flow*13+(mode>=3?c*91:0),side*(27+flow*5)];
    ctx.beginPath();
    ctx.moveTo(8,side*9);
    ctx.bezierCurveTo(32,side*9,tip[0]-27,tip[1]-side*22,tip[0],tip[1]);
    ctx.strokeStyle=unit.colors[0];
    ctx.lineWidth=4;
    ctx.stroke();
    depthHull(unit,...tip,10,5,side*.26);
    if(mode===4&&p>.35)depthJet(unit,tip[0]+27,side*16,13+c*22,2.45);
  }
  if(mode===2&&p>.37)depthJet(unit,72+p*123,6,11);
}

function depthSphere(unit,mode,t,p,c,battle=false) {
  const speed=mode===1?4:mode===3?-6:1.55;
  ctx.translate(mode===1?(battle?0:47*Math.sin(t*2)):mode===3?-c*61:0,8*Math.sin(t*2.2));
  ctx.save();
  ctx.rotate(t*speed);
  depthHull(unit,0,0,29+c*8,27,0);
  for(let i=0;i<7;i++){
    const a=i*tau/7;
    const x=Math.cos(a)*(35+c*5),y=Math.sin(a)*(32+c*4);
    depthHull(unit,x,y,11,5,a);
    if(mode===3||mode===4)depthJet(unit,x+Math.cos(a)*c*35,y+Math.sin(a)*c*35,5+c*13,Math.PI);
  }
  ctx.restore();
  if(mode===2&&p>.38)depthJet(unit,48+p*139,3,10,2.1);
  if(mode===4&&p>.33)for(let i=0;i<4;i++)depthJet(unit,69+(p-.33)*171-i*14,0,17+i*7,2.2);
}

function depthLoop(unit,mode,t,p,c,battle=false) {
  const kick=(1+Math.sin(t*(mode===1?5:2)))/2;
  ctx.translate(mode===1?(battle?0:47*Math.sin(t*2)):0,Math.sin(t*2.4)*7);
  ctx.save();
  ctx.scale(1-.25*kick+c*.3,1+.13*kick-c*.1);
  ctx.beginPath();
  ctx.ellipse(0,0,45,29,0,0,tau);
  ctx.strokeStyle=unit.colors[1];
  ctx.lineWidth=16;
  ctx.stroke();
  ctx.strokeStyle=unit.colors[0];
  ctx.lineWidth=2;
  ctx.stroke();
  for(const side of [-1,1]){
    const offset=mode===3?17*c:0;
    depthHull(unit,39,side*(23-offset),19,8,-side*(.36+c*.18));
  }
  ctx.restore();
  if(mode===2&&p>.38)depthJet(unit,44+p*144,0,10);
  if(mode===3)depthJet(unit,62+c*12,0,22-c*12,2.4);
  if(mode===4&&p>.34)for(let i=0;i<3;i++)depthJet(unit,56+(p-.34)*174-i*19,0,19+c*13+i*7,1.65);
}

function depthSilt(unit,mode,t,p,c,battle=false) {
  const step=t*(mode===1?5.6:2.2);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*45):mode===3?-c*37:0,Math.sin(step)*4);
  depthHull(unit,-6,0,52,14,.07);
  for(const [i,x] of [-39,-11,17,42].entries()) {
    const lift=Math.sin(step+i*1.5)*(mode===1?13:4);
    depthFin(unit,[x,6],[x-13+c*15,33+lift],17+lift);
  }
  if(mode===2&&p>.36)depthJet(unit,53+p*147,14,10);
  if(mode===3)depthJet(unit,47+c*29,33,9+c*25,2.1);
  if(mode===4&&p>.36)for(let i=0;i<4;i++)depthJet(unit,52+(p-.36)*162-i*16,36-i*3,12+c*19);
}

function depthValve(unit,mode,t,p,c,battle=false) {
  const phase=t*(mode===1?4.6:1.9);
  ctx.translate(mode===1?(battle?0:Math.cos(t*2)*50):0,Math.sin(phase)*(mode===1?24:6));
  depthHull(unit,0,0,26,25,.36);
  for(let i=0;i<4;i++) {
    const a=i*tau/4;
    const open=1+Math.max(0,Math.sin(phase+i*Math.PI*.5))*9+c*(mode===3&&i%2?19:6);
    const x=Math.cos(a)*(29+open),y=Math.sin(a)*(29+open);
    depthHull(unit,x,y,16,8,a);
    if(mode===4&&p>.35)depthJet(unit,x+74+(p-.35)*126,y,11+c*16,1.5);
    if(mode===3&&i%2)depthJet(unit,x+18,y,7+c*14,2.1);
  }
  if(mode===2&&p>.38)depthJet(unit,52+p*145,0,10);
}

function depthBrine(unit,mode,t,p,c,battle=false) {
  const spin=t*(mode===1?7:mode===3?-7:2.6);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*52):mode===3?-c*57:0,Math.sin(t*2)*6);
  depthHull(unit,0,0,57,13,.04);
  for(const side of [-1,1])for(let i=0;i<5;i++) {
    const x=i*21-43,y=side*(19+Math.sin(spin*side+i)*11);
    depthFin(unit,[x,side*6],[x-13-c*10,y],side*13);
    if(mode===4&&p>.35)depthJet(unit,89+(p-.35)*129-i*15,y,9+c*15);
  }
  if(mode===2&&p>.37)depthJet(unit,57+p*139,0,10,1.6);
  if(mode===3)depthJet(unit,-58-c*27,5,9+c*19,Math.PI);
}

function drawAbyssService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3;
  const c=mode>=2?Math.sin(Math.PI*p)**2:0;
  const render={ray:depthRay,plummet:depthPlummet,tether:depthTether,sphere:depthSphere,loop:depthLoop,silt:depthSilt,valve:depthValve,brine:depthBrine};
  render[unit.depthRig](unit,mode,t,p,c);
  ctx.restore();
}
