'use strict';

const ironService = [
  {id:'iron-rack',name:'ラック・クライマー',rank:'機体',mobility:'歯条昇降',
   origin:'溶鉱炉の外壁を上る保守機。中央の歯車を歯条へ噛ませ、左右の固定顎を交互に開く。',
   colors:['#adbc9b','#3b4d44','#ffc66d'], works:'rack',weapons:['歯条短射','顎固定','登攀歯輪撃']},
  {id:'iron-cutter',name:'ボア・カッター',rank:'機体',mobility:'掘削腕・旋回履帯',
   origin:'崩れた坑口を開ける低床掘削機。旋回腕を畳んで通過し、先端の刃を展開して岩を抉る。',
   colors:['#cfa182','#583c40','#fff0b6'], works:'cutter',weapons:['刃先突き','支点旋回','掘削面破断']},
  {id:'iron-castor',name:'カスト・バランサー',rank:'機体',mobility:'独立三輪・荷重移動',
   origin:'鋳物を窯から運ぶ三輪台車。荷重を低い側へ逃がすため、中央の輪だけを前後に滑らせる。',
   colors:['#a4b2cf','#38405c','#ffd28d'], works:'balance',weapons:['台車短射','偏荷重急旋回','鋳塊転動']},
  {id:'iron-keelrail',name:'ケールレール',rank:'機体',mobility:'磁気軌条・浮上',
   origin:'工場で溶湯を揺らさず運ぶ磁力台車。二段の磁気靴が交互に荷重を受け、軌条の継ぎ目を跳び越す。',
   colors:['#9ac7ba','#39595b','#ffc9a7'], works:'maglev',weapons:['磁靴短射','軌条反転','両端加速波']},
  {id:'iron-punch',name:'パンチ・プレス',rank:'機体',mobility:'二脚・垂直プレス',
   origin:'外れた装甲板のかしめ直しを担当した携帯プレス。両脚で荷重を受け、落下する打撃頭を腕で案内する。',
   colors:['#c7b399','#4f4442','#f7db87'], works:'press',weapons:['押し頭打ち','落下締め','全行程プレス']},
  {id:'iron-riveter',name:'リベット・ハンド',rank:'機体',mobility:'歩行台・交互打頭',
   origin:'製缶所で継ぎ目をかしめる台車。二本の打頭を交互に引き、片脚を踏ん張らせて反動を受ける。',
   colors:['#c9ae96','#594447','#ffe191'],works:'rivet',weapons:['単頭打ち','反動踏込み','双頭連打']},
  {id:'iron-slag',name:'スラグ・スキップ',rank:'機体',mobility:'双輪・傾転容器',
   origin:'炉床を空ける鉱滓運搬機。双輪の間で容器を傾け、進行方向と反対側へ荷を落とす。',
   colors:['#bdbe9b','#474f46','#ffb977'],works:'slag',weapons:['容器端射','逆傾転退避','鉱滓一斉投下']},
  {id:'iron-tension',name:'テンション・レール',rank:'機体',mobility:'片側履帯・張力アーム',
   origin:'搬送ベルトを張り直す片履帯機。側面の支柱を固定し、二段の張力アームを引いて間隔を調整する。',
   colors:['#a9c5cf','#3f525f','#f4d598'],works:'tension',weapons:['張力針','引戻し腕','二段締切り']},
];

function serviceIronBlock(unit,x,y,w,h,angle=0) {
  const [edge,frame,mark]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  plate([[-w/2,-h/2+3],[-w/2+6,-h/2],[w/2,-h/2],[w/2,h/2-3],[w/2-6,h/2],[-w/2,h/2]],frame,edge);
  ctx.fillStyle=mark;
  ctx.fillRect(-w/2+6,-1.5,Math.min(w*.32,19),3);
  ctx.restore();
}

function serviceIronCog(unit,x,y,r,turn) {
  const [edge,frame,mark]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(turn);
  const teeth=Array.from({length:32},(_,i)=>{
    const a=i*tau/32, d=i%4<2?r:r*.82;
    return [Math.cos(a)*d,Math.sin(a)*d];
  });
  plate(teeth,frame,edge);
  ctx.fillStyle=mark;
  ctx.fillRect(-r*.5,-2,r,4);
  ctx.restore();
}

function ironRack(unit,mode,t,p,c,battle=false) {
  const phase=t*(mode===1?5:2), sway=Math.sin(phase);
  ctx.translate(mode===1 ? (battle?0:31*Math.sin(t*2)):0,sway*(mode===1?34:6));
  serviceIronBlock(unit,-28,0,15,118);
  for(let i=-4;i<=4;i++)serviceIronBlock(unit,-18,i*12,9,7);
  serviceIronCog(unit,0,sway*12,21,phase);
  for(const side of [-1,1]) {
    const close=mode===3?c*9:0;
    ironPiston(6,side*20,25,-side*(6+close),unit);
    serviceIronBlock(unit,38,side*(19-close),16,12,side*.2);
  }
  if(mode===2&&p>.37)ironFlash(45+p*148,0,16,4,unit);
  if(mode===3)serviceIronBlock(unit,73,0,13,25+c*50);
  if(mode===4&&p>.36)for(let i=0;i<4;i++)serviceIronCog(unit,51+(p-.36)*177-i*19,i*9-15,9+i*3,phase*2);
}

function ironCutter(unit,mode,t,p,c,battle=false) {
  const swing=Math.sin(t*(mode===1?4.2:2));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*47):mode===3?c*53:0,swing*3);
  ironTrack(0,24,99,t*(mode===1?48:9),unit);
  serviceIronBlock(unit,-17,4,75,24);
  const joint=ironPiston(-4,1,31+c*21,-22+swing*(mode===3?17:7),unit);
  const tip=ironPiston(...joint,31+c*23,17,unit);
  serviceIronCog(unit,...tip,17+c*4,t*(mode>=2?12:3.6));
  if(mode===2&&p>.37)ironFlash(tip[0]+21,tip[1],24+c*34,5,unit);
  if(mode===3)serviceIronBlock(unit,-23,37,50,8,c*.31);
  if(mode===4&&p>.37)for(let i=0;i<4;i++)ironFlash(tip[0]+19+i*11,tip[1]+i*9,13+c*24,4,unit);
}

function ironBalance(unit,mode,t,p,c,battle=false) {
  const tilt=Math.sin(t*(mode===1?4:1.9));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*43):mode===3?c*46:0,tilt*3);
  ctx.rotate(tilt*.12+(mode===3?c*.39:0));
  for(const [i,x] of [-42,0,38].entries()) {
    const shift=i===1?tilt*19+c*8:0;
    serviceIronCog(unit,x+shift,25,11+i*2,t*(mode===1?6:2));
    ironPiston(x,6,shift,17,unit);
  }
  serviceIronBlock(unit,0,3,100,16);
  serviceIronBlock(unit,-11,-12,52,20);
  if(mode===2&&p>.37)ironFlash(54+p*144,-3,19,4,unit);
  if(mode===3)ironFlash(-63-c*18,23,17,3,unit);
  if(mode===4&&p>.39)serviceIronBlock(unit,61+(p-.39)*195,25,30,24,t*2.7);
}

function ironMaglev(unit,mode,t,p,c,battle=false) {
  const hover=Math.sin(t*(mode===1?5:2.3));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*63):mode===3?-c*65:0,hover*9);
  serviceIronBlock(unit,0,-8,116,29);
  serviceIronBlock(unit,-15,-29,45,11);
  for(const side of [-1,1]) {
    const x=side*35+hover*5;
    ironPiston(x,1,side*c*9,24,unit);
    serviceIronBlock(unit,x+side*c*9,25,39,10,side*hover*.12);
    if(mode===3)ironFlash(x-36-c*25,31,12,4,unit);
  }
  if(mode===2&&p>.36)ironFlash(64+p*141,25,19,5,unit);
  if(mode===4&&p>.38)for(const side of [-1,1])ironFlash(75+(p-.38)*144,side*(12+c*16),26+c*21,6,unit);
}

function ironPress(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?5.5:2));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*35):0,stride*3);
  for(const side of [-1,1]) {
    const x=side*36+side*stride*(mode===1?13:4);
    ironPiston(side*25,10,x-side*25,36,unit);
    serviceIronBlock(unit,x,49,29,11);
  }
  serviceIronBlock(unit,-15,0,72,29);
  serviceIronBlock(unit,17,-33,54,16);
  const headY=-21+c*(mode===4?62:mode===3?45:26);
  ironPiston(40,-31,0,headY+31,unit);
  serviceIronBlock(unit,40,headY,24+(mode===4?14*c:0),16);
  if(mode===2&&p>.39)ironFlash(57+p*98,headY,20,5,unit);
  if(mode===3)serviceIronBlock(unit,65,26+c*12,25,10);
  if(mode===4&&p>.4)for(let i=0;i<4;i++)ironFlash(54+(p-.4)*169-i*13,46-i*8,22,5,unit);
}

function ironRiveter(unit,mode,t,p,c,battle=false) {
  const walk=Math.sin(t*(mode===1?5.9:2));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*43):mode===3?c*52:0,walk*3);
  serviceIronBlock(unit,-21,0,72,31);
  for(const side of [-1,1]) {
    const x=side*31+side*walk*(mode===1?12:4);
    ironPiston(side*19,12,x-side*19,32,unit);
    serviceIronBlock(unit,x,45,24,8);
    const stroke=mode===4?c*(18+8*Math.sin(p*29+side)):side>0?c*17:0;
    const tip=ironPiston(14,side*18,39+stroke,side*3,unit);
    serviceIronBlock(unit,...tip,12,17);
    if(mode===4&&p>.36)ironFlash(tip[0]+(p-.36)*120,tip[1],20,5,unit);
  }
  if(mode===2&&p>.38)ironFlash(66+p*128,19,16,4,unit);
  if(mode===3)ironFlash(-46-c*25,42,17,4,unit);
}

function ironSlag(unit,mode,t,p,c,battle=false) {
  const tilt=Math.sin(t*(mode===1?4.7:2.1));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*48):mode===3?-c*46:0,tilt*4);
  for(const x of [-42,37])serviceIronCog(unit,x,29,14,t*(mode===1?5.6:1.6));
  serviceIronBlock(unit,-4,11,109,16);
  ctx.save();
  ctx.translate(-1,-12);
  ctx.rotate(tilt*.12+c*(mode===4?.7:mode===3?-.51:.2));
  plate([[-39,-14],[39,-14],[33,13],[-25,16]],unit.colors[1],unit.colors[0]);
  serviceIronBlock(unit,0,-12,52,6);
  ctx.restore();
  if(mode===2&&p>.38)ironFlash(49+p*145,-13,17,4,unit);
  if(mode===3)ironFlash(-64-c*28,18,20,4,unit);
  if(mode===4&&p>.34)for(let i=0;i<4;i++){
    const travel=p-.34;
    serviceIronBlock(unit,51+travel*(111+i*23),-23+i*11+travel*travel*72,13+i,10,p*4+i);
  }
}

function ironTension(unit,mode,t,p,c,battle=false) {
  const sway=Math.sin(t*(mode===1?5:2));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*43):0,sway*4);
  ironTrack(-17,26,84,t*(mode===1?44:6),unit);
  serviceIronBlock(unit,-17,4,74,24);
  ironPiston(-25,11,-18,27+c*9,unit);
  const elbow=ironPiston(6,0,31+c*18,-27+sway*7,unit);
  const end=ironPiston(...elbow,29+c*21,19,unit);
  serviceIronCog(unit,...end,11,t*(mode>=2?5:2.1));
  if(mode===2&&p>.37)ironFlash(end[0]+(p-.37)*156,end[1],18,4,unit);
  if(mode===3)ironPiston(...end,106-c*52,30-end[1],unit);
  if(mode===4&&p>.35)for(const y of [-13,13])ironFlash(end[0]+(p-.35)*120,end[1]+y,25,6,unit);
}

function drawIronService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={rack:ironRack,cutter:ironCutter,balance:ironBalance,maglev:ironMaglev,press:ironPress,rivet:ironRiveter,slag:ironSlag,tension:ironTension};
  render[unit.works](unit,mode,t,p,c);
  ctx.restore();
}
