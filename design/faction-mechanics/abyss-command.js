'use strict';

const abyssCommand = [
  {id:'abyss-limpet',name:'アビス・リンペット',rank:'中ボス',mobility:'吸着脚・支点移動',
   origin:'海底の観測杭を打つ機体。吸盤を一つずつ剥がし、残りで岩盤をつかんで反動を受ける。',
   colors:['#d6b5a1','#554457','#cff8d7'], pressureRig:'limpet',weapons:['杭口射','三点吸着','岩盤衝撃列']},
  {id:'abyss-bellows',name:'ベローズ・ジェット',rank:'中ボス',mobility:'蛇腹筒・間欠噴射',
   origin:'海底の泥を排出していたポンプ機。三つの蛇腹筒を別々に押し縮め、水を送りながら胴体をひねる。',
   colors:['#8bd7da','#35576b','#f9dc9a'], pressureRig:'bellows',weapons:['絞筒射','反送パルス','三連水槌']},
  {id:'abyss-crawler',name:'トレンチ・ランサー',rank:'中ボス',mobility:'海底歩行・伸縮槍',
   origin:'深海溝の両側に測線を引く測量機。傾斜に合わせて前脚と後脚の高さを変え、槍状の測定子を伸ばす。',
   colors:['#afbedf','#3e4364','#ffe3b5'], pressureRig:'crawler',weapons:['測線槍','跳底突入','深度杭連撃']},
  {id:'abyss-thermocline',name:'サーモクライン',rank:'大ボス',mobility:'浮力槽分離・緩降下',
   origin:'温度差を利用して深海都市へ送水した移動艦。四つの浮力槽を切り離して降下し、異なる深さから水圧を集める。',
   colors:['#c5a8d4','#4d3e5e','#d4ff9f'], pressureRig:'stratified',weapons:['槽位順射','四槽分離','温躍層・圧差崩壊']},
  {id:'abyss-capstan',name:'ハダル・キャプスタン',rank:'中ボス',mobility:'吸着脚・双巻胴',
   origin:'深海の観測索を巻き上げる台車。前脚を底へ固定し、左右の巻胴で別々の荷重を引き受ける。',
   colors:['#adccc9','#385861','#ffd1a2'],pressureRig:'capstan',weapons:['索端短射','二索巻戻し','海底二点締め']},
  {id:'abyss-lock',name:'バロクライン・ロック',rank:'大ボス',mobility:'多段圧力槽・昇降',
   origin:'深海都市へ向かう昇降路の圧力を段階的に替えた機体。三段の槽を順にずらし、水圧を逃がして浮上する。',
   colors:['#b9b5e1','#48446b','#dcf8b1'],pressureRig:'lock',weapons:['槽側順射','圧力隔壁','三段・圧差解放']},
  {id:'abyss-seastilt',name:'シースティルト',rank:'中ボス',mobility:'三支点・海底歩行',
   origin:'海底の傾斜に配管を据える三脚機。前脚を置いてから残る二脚を引き、急な斜面で胴を水平に保つ。',
   colors:['#bdc6a8','#43605b','#ffdcad'],pressureRig:'seastilt',weapons:['支脚端射','踏み替え突き','三点底打ち']},
  {id:'abyss-peristaltic',name:'ペリスタルティック・ドレッド',rank:'大ボス',mobility:'環節収縮・反動浮上',
   origin:'浸水した都市区画から排水する移動管。五つの環節を尾から順に縮め、先端から噴き出す水の反動で浮く。',
   colors:['#aebfe2','#3d4969','#f4d6a0'],pressureRig:'peristaltic',weapons:['環口順射','排水反動退避','五環うねり・深海奔流']},
];

function depthTendon(unit,from,via,to,width) {
  ctx.beginPath();
  ctx.moveTo(...from);
  ctx.quadraticCurveTo(...via,...to);
  ctx.lineWidth=width;
  ctx.strokeStyle=unit.colors[0];
  ctx.stroke();
}

function commandLimpet(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?5.8:2.1));
  const sit=mode===3 ? c*12 : 0;
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*41) : 0,stride*3+sit);
  for(const [i,x] of [-43,0,43].entries()){
    const foot=[x+(i===1?-1:1)*stride*(mode===1?17:7),49-sit*.7];
    depthTendon(unit,[x*.55,-2],[x+stride*8,17],foot,5);
    depthHull(unit,...foot,16+c*4,5,0);
  }
  depthHull(unit,0,2,61,26-c*4,-.04+stride*.05);
  depthHull(unit,37,-12,22,9,-.19);
  if(mode===2&&p>.36)depthJet(unit,65+(p-.36)*199,-8,12,1.7);
  if(mode===3){
    for(const x of [-44,0,44])depthJet(unit,x,48,14+c*16,Math.PI);
  }
  if(mode===4&&p>.35)for(let i=0;i<5;i++){
    const travel=(p-.35)*165-i*17;
    if(travel>0)depthJet(unit,57+travel,44,15+i*4,1.4);
  }
}

function commandBellows(unit,mode,t,p,c,battle=false) {
  const beat=t*(mode===1?5.7:2.3);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*47):mode===3?-c*39:0,Math.sin(beat)*8);
  ctx.rotate(mode===3?c*.64:Math.sin(t*2)*.13);
  const [edge,shell,light]=unit.colors;
  for(let i=-1;i<=1;i++){
    const y=i*22;
    const ribs=6;
    const stretch=4+Math.sin(beat+i)*2+c*(mode===4?5:1);
    for(let rib=0;rib<ribs;rib++){
      const x=(rib-2)*stretch*1.45;
      depthHull(unit,x,y,10,10-rib*.7,0);
    }
    depthHull(unit,38+stretch*2,y,14,7,.08*i);
    if(mode===4&&p>.37)depthJet(unit,83+(p-.37)*173-i*10,y,12+c*18,1.5);
    if(mode===3)depthJet(unit,-52-c*21,y,6+c*12,Math.PI);
  }
  plate([[-30,-34],[-48,0],[-30,34],[-21,25],[-32,0],[-21,-25]],shell,edge);
  ctx.fillStyle=light;
  ctx.fillRect(-43,-3,12,6);
  if(mode===2&&p>.34)depthJet(unit,58+(p-.34)*174,0,11);
}

function commandCrawler(unit,mode,t,p,c,battle=false) {
  const step=t*(mode===1?6:2.5);
  const lunge=mode===3?c:0;
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*46):lunge*56,Math.sin(step)*3-lunge*15);
  for(const [i,x] of [-51,-27,18,43].entries()){
    const wave=Math.sin(step+i*Math.PI);
    const knee=[x+wave*8,22];
    const foot=[x+wave*(mode===1?18:6),49-Math.max(0,wave)*(mode===1?14:2)];
    depthTendon(unit,[x*.77,0],knee,foot,6);
    depthHull(unit,...foot,10,4,.1);
  }
  depthHull(unit,-15,-5,51,17,Math.sin(step)*.11);
  depthHull(unit,33,-6,24,13,0);
  const tip=59+(mode>=2?c*61:0);
  depthTendon(unit,[37,-8],[57,-2],[tip,-12],5);
  depthHull(unit,tip,-12,13,4,-.24);
  if(mode===2&&p>.38)depthJet(unit,tip+(p-.38)*118,-12,9);
  if(mode===3)depthJet(unit,-63-c*21,18,10+c*12,1.5);
  if(mode===4&&p>.33)for(let i=0;i<4;i++)depthJet(unit,tip+(p-.33)*88-i*9,-13+i*15,12+c*14);
}

function commandStratified(unit,mode,t,p,c,battle=false) {
  const bob=Math.sin(t*(mode===1?3.3:1.8));
  const spread=mode===1?(.5+bob*.5):mode>=3?c:0;
  ctx.translate(mode===1?(battle?0:Math.sin(t*1.7)*38):0,bob*(mode===1?19:6)+spread*17);
  depthHull(unit,-19,0,58,24,-bob*.09);
  for(let i=0;i<4;i++){
    const sign=i<2?-1:1;
    const x=(i%2?19:-39)+(i%2?1:-1)*spread*34;
    const y=sign*(33+spread*21);
    if(mode!==3||c<.45)depthTendon(unit,[x*.48,0],[x-11,y*.5],[x,y],3);
    depthHull(unit,x,y,29,10+c*4,sign*.22+bob*.13);
    if(mode===2&&p>.33+i*.07)depthJet(unit,72+(p-.33)*187-i*14,y,11);
    if(mode===3)depthJet(unit,x+34,y,7+spread*14,2.5);
    if(mode===4&&p>.34){
      depthTendon(unit,[x,y],[101,sign*35],[147+(p-.34)*97,0],4);
    }
  }
  if(mode===4&&p>.34)depthJet(unit,147+(p-.34)*97,0,15+28*c,Math.PI);
}

function commandCapstan(unit,mode,t,p,c,battle=false) {
  const stride=t*(mode===1?5.5:2);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*39):0,Math.sin(stride)*4);
  for(const [i,x] of [-42,-13,17,42].entries()){
    const move=Math.sin(stride+i*Math.PI)*(mode===1?17:6);
    const end=[x+move,49-Math.max(0,move)*.52];
    depthTendon(unit,[x*.7,9],[x+move*.4,27],end,6);
    depthHull(unit,...end,13,5,.06);
  }
  depthHull(unit,-11,5,55,22,-.1);
  for(const side of [-1,1]){
    const port=[22,side*21];
    depthHull(unit,...port,14,10,side*t*(mode>=3?5:2));
    if(mode===3)depthTendon(unit,port,[95,side*39],[159-c*63,side*11],3);
    if(mode===4&&p>.35){
      depthTendon(unit,port,[91,side*32],[148+(p-.35)*89,side*21],4);
      depthJet(unit,148+(p-.35)*89,side*21,12+c*14);
    }
  }
  if(mode===2&&p>.37)depthJet(unit,54+p*139,5,10);
}

function commandPressureLock(unit,mode,t,p,c,battle=false) {
  const lift=Math.sin(t*(mode===1?3.9:1.9));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*33):0,lift*(mode===1?26:6));
  depthHull(unit,-34,0,22,58,.06);
  for(let i=0;i<3;i++){
    const y=(i-1)*36, shift=Math.sin(t*3-i)*6+c*(mode===4?i*17:8);
    depthTendon(unit,[-35,y],[-10,y-10],[15+shift,y],7);
    depthHull(unit,18+shift,y,47-i*5,13+i*2,-lift*.09);
    if(mode===2&&p>.35+i*.085)depthJet(unit,68+p*128-i*12,y,11);
    if(mode===3)depthHull(unit,76+c*15,y,9,15+c*12,0);
    if(mode===4&&p>.35+i*.065)depthJet(unit,79+(p-.35)*150-i*14,y,13+c*17,1.9);
  }
}

function commandSeaStilt(unit,mode,t,p,c,battle=false) {
  const pace=t*(mode===1?5.6:2.1);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*42):mode===3?c*56:0,Math.sin(pace)*4);
  depthHull(unit,-13,-4,53,23,-.09);
  for(let i=0;i<3;i++){
    const x=i*40-40;
    const step=Math.sin(pace+i*tau/3);
    const tip=[x+step*(mode===1?18:6),49-Math.max(0,step)*(mode===1?16:4)];
    depthTendon(unit,[x*.62,4],[x+step*9,24],tip,6);
    depthHull(unit,...tip,15,5,step*.12);
    if(mode===4&&p>.35+i*.06)depthJet(unit,68+(p-.35)*165-i*15,44-i*11,12+c*16,1.45);
  }
  if(mode===2&&p>.37)depthJet(unit,59+p*141,-3,10);
  if(mode===3)depthTendon(unit,[32,11],[76,38],[94+c*39,49],6.3);
}

function commandPeristaltic(unit,mode,t,p,c,battle=false) {
  const wave=t*(mode===1?5.6:2.4);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*36):mode===3?-c*57:0,Math.sin(wave)*(mode===1?21:6));
  let joint=[-75,0];
  for(let i=0;i<5;i++){
    const beat=Math.sin(wave-i*.97);
    const x=joint[0]+24+beat*7+c*9, y=beat*12;
    depthTendon(unit,joint,[(joint[0]+x)*.5,y+14],[x,y],11);
    depthHull(unit,x,y,15+c*5,19-beat*4,beat*.21);
    joint=[x,y];
    if(mode===2&&p>.35+i*.06)depthJet(unit,72+p*124-i*11,y,10);
    if(mode===4&&p>.34+i*.05)depthJet(unit,88+(p-.34)*156-i*18,y,13+c*19,1.7);
  }
  if(mode===3)depthJet(unit,-79-c*19,0,11+c*24,Math.PI);
}

function drawAbyssCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3;
  const c=mode>=2?Math.sin(Math.PI*p)**2:0;
  const render={limpet:commandLimpet,bellows:commandBellows,crawler:commandCrawler,stratified:commandStratified,capstan:commandCapstan,lock:commandPressureLock,seastilt:commandSeaStilt,peristaltic:commandPeristaltic};
  render[unit.pressureRig](unit,mode,t,p,c);
  ctx.restore();
}
