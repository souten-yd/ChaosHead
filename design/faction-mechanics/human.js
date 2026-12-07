'use strict';

const humanAlly=[
  {id:'ally-mule',name:'フェリーミュール',rank:'機体',mobility:'車輪・伸縮脚',
   origin:'崩れた道路を越えて医薬品を運ぶ機体。車輪を持ち上げ、伸縮脚を橋桁に掛けて段差を越える。',
   colors:['#c8d9db','#3f5b6b','#ffcc65'],platform:'mule',weapons:['誘導短射','橋脚スキップ','連結曳航']},
  {id:'ally-courier',name:'スカイクーリエ',rank:'中ボス',mobility:'傾転ローター・空中停止',
   origin:'襲撃を受けた街へ物資を運ぶ垂直離着陸機。左右の推進器を別々に倒し、低空で荷を降ろす。',
   colors:['#b9e2d9','#386067','#fff0b0'],platform:'courier',weapons:['双翼短射','傾転横跳び','救援路掃射']},
  {id:'ally-lifeline',name:'ライフライン',rank:'大ボス',mobility:'分割台車・架橋',
   origin:'避難車両を通す可動橋。前後の台車を離して隙間を越え、橋床を起こせば避難列の盾にもなる。',
   colors:['#dfcba9','#5e6d68','#9be1ff'],platform:'bridge',weapons:['橋端援護射','起立防壁','橋床転倒撃']},
];
const humanEnemy=[
  {id:'army-checkpoint',name:'ラインキーパー',rank:'機体',mobility:'二足・前面遮蔽',
   origin:'旧軍の検問を単独で維持した警備機。装甲板を閉じたまま短く前進し、射撃時だけ監視窓を開く。',
   colors:['#bdbbc4','#51434d','#ff896e'],platform:'shield',weapons:['監視窓射','盾面踏込','検問閉鎖']},
  {id:'army-shunt',name:'シャントランス',rank:'中ボス',mobility:'単軌条・砲架旋回',
   origin:'隔離区画の線路を往復する機動砲。車体を線路から動かさず、一段目の旋回台と二段目の砲架で追尾する。',
   colors:['#9db0c2','#3c4556','#ffaf8f'],platform:'rail',weapons:['短砲身射','連続偏向','軌条全線掃射']},
  {id:'army-lockdown',name:'ロックダウン',rank:'大ボス',mobility:'三脚・係留展開',
   origin:'封鎖線の全区画を遠隔で閉鎖する司令機。三脚の先端から係留杭を打ち、複数の遮断扉を展開する。',
   colors:['#c3a4ad','#4b3c48','#ffe48c'],platform:'tripod',weapons:['三方封鎖射','係留扉展開','全区画一斉閉鎖']},
];

function humanPanel(unit,x,y,w,h,angle=0) {
  const [edge,base,mark]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  plate([[-w/2,-h/2+4],[-w/2+8,-h/2],[w/2,-h/2],[w/2,h/2-4],[w/2-7,h/2],[-w/2,h/2]],base,edge);
  ctx.fillStyle=mark;
  ctx.fillRect(-w/2+8,-h/2+4,Math.min(18,w*.36),3);
  ctx.restore();
}

function humanRod(unit,x,y,tx,ty,width) {
  humanPanel(unit,(x+tx)/2,(y+ty)/2,Math.hypot(tx-x,ty-y)+4,width,Math.atan2(ty-y,tx-x));
}

function humanWheel(unit,x,y,t) {
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(t);
  const [edge,base,mark]=unit.colors;
  ctx.beginPath();
  ctx.arc(0,0,11,0,Math.PI*2);
  ctx.fillStyle=base;
  ctx.fill();
  ctx.strokeStyle=edge;
  ctx.stroke();
  ctx.fillStyle=mark;
  ctx.fillRect(-8,-1,16,2);
  ctx.restore();
}

let humanEffects=true;
function humanBurst(unit,x,y,length,rise) {
  if(!humanEffects)return;
  plate([[x,y],[x+10,y-rise],[x+length,y],[x+10,y+rise]],unit.colors[2],unit.colors[0]);
}

function drawMule(unit,mode,t,p,c) {
  const stride=Math.sin(t*(mode===1?6:2));
  ctx.translate(mode===1?Math.sin(t*2)*42:mode===3?c*58:0,mode===3?-c*30:stride*2);
  for(const side of [-1,1]){
    const x=side*35, y=31-(mode===1?Math.max(0,stride*side)*12:0)-c*(mode===3?11:0);
    humanRod(unit,x,5,x+stride*5,y,8);
    humanWheel(unit,x+stride*5,y,t*(mode===1?7:2));
  }
  humanPanel(unit,-6,-4,95,26);
  humanPanel(unit,-21,-25,38,21);
  humanPanel(unit,36,-13,38+c*21,10,-.12);
  if(mode===2&&p>.35)humanBurst(unit,58+p*128,-12,18,4);
  if(mode===3)humanRod(unit,20,17,81,32,4);
  if(mode===4) {
    humanRod(unit,50,-9,184-c*92,16,3);
    humanPanel(unit,184-c*92,16,25,17);
  }
}

function drawCourier(unit,mode,t,p,c) {
  const bob=Math.sin(t*(mode===1?4:2));
  ctx.translate(mode===1?Math.sin(t*2)*52:mode===3?c*65:0,bob*(mode===1?17:6)-c*(mode===3?25:0));
  for(const side of [-1,1]){
    const y=side*29;
    humanRod(unit,-16,0,-6,y,11);
    humanPanel(unit,-6,y,50,13,side*(mode===3?c*.95:bob*.15));
    if(mode===2&&p>.38)humanBurst(unit,60+p*104,y,15,3);
    if(mode===4&&p>.35)humanBurst(unit,62+p*103,y*(1.6-p),31,7);
  }
  humanPanel(unit,3,0,71,27);
  humanPanel(unit,28,0,24,17);
  if(mode===3)humanBurst(unit,-48-c*23,12,24,5);
}

function drawBridge(unit,mode,t,p,c) {
  const bend=Math.sin(t*3);
  const extension=mode===1?bend*13:c*(mode===3?30:9);
  ctx.translate(mode===1?Math.sin(t*2)*31:0,Math.sin(t*1.9)*2);
  for(const side of [-1,1]){
    const x=side*(50+extension);
    humanPanel(unit,x,18,49,19);
    for(const offset of [-13,13])humanWheel(unit,x+offset,28,t*(mode===1?6:1));
    humanRod(unit,x,9,x*.47,-8,6);
  }
  humanPanel(unit,0,-9,126+extension,16);
  for (const side of [-1,1]) {
    const rise=mode===3 ? c*side*.95 : mode===4 ? -c*side*.47 : 0;
    humanPanel(unit,side*(28+extension*.6),-19,62,13,rise);
  }
  if(mode===2&&p>.37)humanBurst(unit,71+p*121,-19,19,5);
  if(mode===3)humanPanel(unit,86,-16-c*22,14,28+c*28,c*.36);
  if(mode===4&&p>.42)for(let i=0;i<3;i++)humanBurst(unit,89+(p-.42)*143-i*14,13+i*11,22,7);
}

function drawShield(unit,mode,t,p,c,battle=false) {
  const march=Math.sin(t*(mode===1?7:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*48):mode===3?c*54:0,march*3);
  for(const side of [-1,1]){
    const ankle=side*19+side*march*(mode===1?18:5);
    humanRod(unit,side*14,14,ankle,48,13);
    humanPanel(unit,ankle+5,49,24,9);
  }
  humanPanel(unit,-9,0,55,37);
  const opening=mode===2?c*11:0;
  for (const side of [-1,1]) humanPanel(unit,26+c*(mode===3?18:3),side*(13+opening),24,23,side*c*(mode===4?-.63:.14));
  if(mode===2&&p>.37)humanBurst(unit,42+p*123,0,15,4);
  if(mode===3)humanPanel(unit,45+c*18,17,20,25,c*.27);
  if(mode===4&&p>.36)for (const side of [-1,1])humanRod(unit,35,side*14,118+p*42,side*(1-c)*32,3.5);
}

function drawRail(unit,mode,t,p,c,battle=false) {
  const sway=Math.sin(t*2.7);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*61):0,Math.sin(t*2)*2);
  humanPanel(unit,0,37,115,9);
  for(const x of [-38,-12,14,40])humanWheel(unit,x,26,t*(mode===1?8:1));
  humanPanel(unit,-6,12,101,20);
  const angle=mode===3?Math.sin(p*9)*.83:mode===4?-.29+c*.61:sway*.15;
  humanPanel(unit,-10,-7,43,24,angle*.44);
  humanRod(unit,0,-14,68*Math.cos(angle),-14+68*Math.sin(angle),11);
  if(mode===2&&p>.38)humanBurst(unit,62+p*135,-14+68*Math.sin(angle),21,5);
  if(mode===3&&p>.35)humanRod(unit,65,-14+68*Math.sin(angle),164,angle*94,3);
  if(mode===4&&p>.37)for(let i=0;i<3;i++)humanRod(unit,60,-14+68*Math.sin(angle),193+i*11,angle*95+(i-1)*17,4);
}

function drawTripod(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?5:1.8));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*39):0,stride*2);
  for(const [i,x] of [-54,0,54].entries()){
    const foot=x+stride*(i===1?-1:1)*(mode===1?17:5);
    const y=59-(mode===1 ? Math.max(0,stride*(i===1?-1:1))*12 : 0);
    humanRod(unit,x*.58,8,foot,42,13);
    humanPanel(unit,foot,y,30,13);
    if(mode>=3)humanRod(unit,foot,y,foot,y+6+12*c,5);
  }
  humanPanel(unit,0,-6,89,36);
  humanPanel(unit,-10,-31,46,16,c*.14);
  for(let i=-1;i<=1;i++)humanPanel(unit,40+(mode>=3?c*20:0),i*21,23,17);
  if(mode===2&&p>.35)for(let i=-1;i<=1;i++)humanBurst(unit,58+p*116-i*12,i*21,14,5);
  if(mode===3)for(let i=-1;i<=1;i++)humanPanel(unit,111+i*24,13,c*18+8,c*51+9,i*.13);
  if(mode===4&&p>.38)for(let i=-1;i<=1;i++){
    humanRod(unit,50,i*21,178+i*19,i*18,3);
    humanPanel(unit,178+i*19,i*18,9+12*c,22+c*28,i*.13);
  }
}

function drawHuman(unit,mode,t) {
  ctx.save();
  ctx.translate(233,151);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3;
  const charge=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={mule:drawMule,courier:drawCourier,bridge:drawBridge,shield:drawShield,rail:drawRail,tripod:drawTripod};
  render[unit.platform](unit,mode,t,p,charge);
  ctx.restore();
}
