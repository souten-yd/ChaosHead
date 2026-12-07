'use strict';

const wildlife = [
  {
    id:'wildlife-flintback', name:'火打ち背', rank:'原生種', mobility:'六脚・甲殻巻き',
    origin:'古い溶岩洞で育つ節足類。腹を地面に付けず狭い岩棚を進み、追い詰められると甲殻を閉じて転がる。',
    colors:['#dfac7b','#654438','#ffdfb7'], anatomy:'shell',
    weapons:['前肢払い','甲殻巻き','岩棚転落撃'],
  },
  {
    id:'wildlife-driftbell', name:'漂鐘クラゲ', rank:'中ボス', mobility:'気嚢浮遊・噴気',
    origin:'温かい裂け目の上昇気流をたどる原生種。五本の触腕で気流を測り、気嚢を縮めて風向きに逆らう。',
    colors:['#b2d5f2','#495775','#c6ffe2'], anatomy:'bell',
    weapons:['触腕刺し','気嚢反跳','風穴一斉排気'],
  },
  {
    id:'wildlife-landwhale', name:'渡り背の陸鯨', rank:'大ボス', mobility:'胸ひれ歩行・体節駆動',
    origin:'氷原が後退した跡を季節ごとに移動する大型種。胸ひれで上半身を持ち上げ、腹の節を送って柔らかい地盤を渡る。',
    colors:['#a2bd9e','#475950','#f0cf96'], anatomy:'whale',
    weapons:['胸ひれ打ち','尾節の横薙ぎ','腹節奔流'],
  },
];

function wildlifeStroke(unit,start,bend,end,width) {
  ctx.lineCap='round';
  ctx.lineWidth=width;
  ctx.strokeStyle=unit.colors[0];
  ctx.beginPath();
  ctx.moveTo(...start);
  ctx.quadraticCurveTo(...bend,...end);
  ctx.stroke();
}

function wildlifeOval(unit,x,y,w,h,rotation) {
  ctx.beginPath();
  ctx.ellipse(x,y,w,h,rotation,0,Math.PI*2);
  ctx.fillStyle=unit.colors[1];
  ctx.strokeStyle=unit.colors[0];
  ctx.lineWidth=2;
  ctx.fill();
  ctx.stroke();
}

function wildlifePulse(unit,x,y,r,width) {
  ctx.beginPath();
  ctx.ellipse(x,y,r*.72,r,0,-1,1);
  ctx.strokeStyle=unit.colors[2];
  ctx.lineWidth=width;
  ctx.stroke();
}

function flintback(unit,mode,t,phase,charge,battle=false) {
  const curl=mode===3 || mode===4 ? Math.sin(phase*Math.PI)**2 : 0;
  const gait=t*(mode===1?7:1.9);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*50):curl*(mode===4?92:31),-curl*16+Math.sin(gait)*2);
  ctx.rotate(curl*(mode===4?2.5:1));
  for(let i=0;i<6;i++){
    const x=i*14-35;
    const step=Math.sin(gait+i*Math.PI)*(mode===1?17:5);
    wildlifeStroke(unit,[x,0],[x+step*1.5,19],[x+step,42-13*curl-Math.max(0,step)*.3],5);
  }
  for(let i=0;i<5;i++){
    const x=(i-2)*(20-11*curl);
    wildlifeOval(unit,x,-8+Math.abs(i-2)*4,19,19+(2-Math.abs(i-2))*3,.17*(i-2));
  }
  wildlifeOval(unit,45-16*curl,1,16,11,.18);
  const swipe=mode===2?Math.sin(phase*Math.PI):0;
  wildlifeStroke(unit,[42,10],[58+swipe*24,3],[60+swipe*31,19-swipe*28],6);
  if(mode===4&&phase>.37)for(let i=0;i<3;i++)wildlifePulse(unit,58+i*13,i*13,7+(phase-.37)*25,2);
}

function driftbell(unit,mode,t,phase) {
  const breath=(1+Math.sin(t*3))/2;
  const squeeze=mode>=2?Math.sin(phase*Math.PI)**2:0;
  const shift=mode===3?Math.sin(phase*Math.PI)*72:0;
  ctx.translate((mode===1?Math.sin(t*2)*47:0)-shift,Math.sin(t*2.2)*(mode===1?27:9)+shift*.22);
  const [edge,shell]=unit.colors;
  ctx.beginPath();
  ctx.moveTo(-42,9);
  ctx.bezierCurveTo(-39,-70+34*squeeze,42,-70+34*squeeze,42,9);
  ctx.quadraticCurveTo(1,28+breath*8,-42,9);
  ctx.fillStyle=shell;
  ctx.strokeStyle=edge;
  ctx.lineWidth=2;
  ctx.fill();
  ctx.stroke();
  for(let i=0;i<5;i++){
    const x=(i-2)*16;
    const wave=Math.sin(t*3-i*.8)*13;
    const thrust=mode===2 && i===4 ? squeeze*54 : 0;
    wildlifeStroke(unit,[x,12],[x+wave,37],[x-wave+thrust,64+squeeze*7-thrust*.53],3.7);
    if(mode===4&&phase>.38)wildlifePulse(unit,x+68+(phase-.38)*129,11+(i-2)*14,6+(phase-.38)*32,2.2);
  }
  if(mode===3)wildlifePulse(unit,32+shift,21,5+squeeze*34,2.8);
}

function landwhale(unit,mode,t,phase) {
  const wave=Math.sin(t*(mode===1?5.2:1.8));
  const charge=mode>=2?Math.sin(phase*Math.PI):0;
  ctx.translate(mode===1?Math.sin(t*2)*37:mode===4?charge*37:0,wave*4-charge*4);
  const spine=[[-79,5],[-53,-4],[-24,-8],[10,-7],[43,0]];
  for (const [i,[x,y]] of spine.entries()){
    const twist=(i<2&&mode===3 ? -charge*32 : 0) + Math.sin(t*2+i)*5;
    wildlifeOval(unit,x,y+twist,29,17+i*2,-.17+i*.064);
  }
  const blow=mode===2 ? 42*charge : 0;
  wildlifeStroke(unit,[29,13],[31+wave*17,40],[42+wave*29+blow,56-blow*.35],13);
  wildlifeStroke(unit,[-31,13],[-48-wave*14,34],[-29-wave*14,48],10);
  wildlifeOval(unit,64,4,23,20,.16);
  ctx.fillStyle=unit.colors[2];
  ctx.fillRect(71,-4,5,3);
  if(mode===3)wildlifeStroke(unit,[-76,8],[-114,-15],[-118-charge*17,-4-charge*42],10);
  if(mode===4&&phase>.35) for(let i=0;i<5;i++){
    const travel=(phase-.35)*171-i*19;
    if(travel>0)wildlifePulse(unit,77+travel,51-i*2,9+travel*.18,3);
  }
}

function drawWildlife(unit,mode,t) {
  ctx.save();
  ctx.translate(231,154);
  ctx.scale(1.55,1.55);
  const render={shell:flintback,bell:driftbell,whale:landwhale};
  render[unit.anatomy](unit,mode,t,t%2.3/2.3);
  ctx.restore();
}
