'use strict';

const coalitionService=[
  {id:'ally-liftjack',name:'リフトジャック',rank:'機体',mobility:'四脚・昇降台',
   origin:'崩れた立体駐車場で避難路を持ち上げるジャッキ機。台を水平に保つため、四脚の長さを別々に変える。',
   colors:['#bdcec0','#455e54','#ffd680'], rescueRig:'jack',weapons:['台端短射','昇降台防壁','四脚押上げ']},
  {id:'ally-floatline',name:'フロートライン',rank:'機体',mobility:'浮き舟・傾転推進',
   origin:'冠水した街で救難艇を引く機体。二つの浮き舟の間で推進器を倒し、流される艇と並走する。',
   colors:['#abcbdc','#406071','#ffdc91'], rescueRig:'float',weapons:['船縁援護射','同軸曳航','両舷制動波']},
  {id:'ally-archprobe',name:'アーチプローブ',rank:'機体',mobility:'片軸転動・測距腕',
   origin:'崩落橋の向こうを探る測量機。アーチ輪を転がし、止まったら折り畳み腕を伸ばして橋桁の距離を読む。',
   colors:['#cec4db','#504f6b','#f9e49b'], rescueRig:'arch',weapons:['測距短射','アーチ跳越','橋桁探査列']},
  {id:'ally-kitfox',name:'キットフォックス',rank:'機体',mobility:'四輪・連結車体',
   origin:'工具と予備部品を運ぶ折れ曲がり式の小型車。前車と後車を別の角度へ向けて狭い通路を回る。',
   colors:['#dbbe97','#645644','#aff2df'], rescueRig:'kit',weapons:['工具台短射','車体折返し','連結脇抜け']},
  {id:'ally-cablekite',name:'ケーブルカイト',rank:'機体',mobility:'索支持・滑空',
   origin:'崩れた対岸へ通信線を張る翼機。巻き出した索を支えに機首を振り、風が落ちても高さを保つ。',
   colors:['#9aced0','#344f61','#f2d7aa'], rescueRig:'cable',weapons:['索端援護弾','張索引寄せ','対岸二線射']},
  {id:'ally-basket',name:'バスケット・ホイスト',rank:'機体',mobility:'浮揚艇・救難かご',
   origin:'水没した道の上から人を引き上げる救難艇。巻胴を回してかごを上げ、機首と逆に傾けて揺れを抑える。',
   colors:['#b0cacc','#3f5c68','#ffcd8d'],rescueRig:'basket',weapons:['艇首援護射','かご索引寄せ','巻胴交差射']},
  {id:'ally-rubble',name:'ラブル・ステップ',rank:'機体',mobility:'四脚・踏板交替',
   origin:'瓦礫を踏み崩さずに運ぶ短脚機。一枚ずつ広い踏板を置き、残り三本に荷重を預ける。',
   colors:['#c7cbb3','#4b6057','#ffd685'],rescueRig:'rubble',weapons:['踏板短打','踏板防御','四脚押し分け']},
  {id:'ally-sling',name:'スリング・ランナー',rank:'機体',mobility:'連節車・傾動吊り枠',
   origin:'不整地で担架を水平に保つ連節車。二つの車体を傾け、独立した吊り枠を逆向きに回す。',
   colors:['#c5bbd9','#484b66','#b8f4e3'],rescueRig:'sling',weapons:['車端短射','吊り枠すり抜け','両軸傾動撃']},
];

function coalitionJack(unit,mode,t,p,c) {
  const step=Math.sin(t*(mode===1?5.7:2));
  ctx.translate(mode===1?Math.sin(t*2)*41:0,step*3);
  for(const [i,x] of [-47,-19,19,47].entries()){
    const move=step*(i%2?1:-1)*(mode===1?14:5);
    const y=48-Math.max(0,move)*.68;
    humanRod(unit,x*.81,4,x+move,y,9);
    humanPanel(unit,x+move,y,23,8);
  }
  humanPanel(unit,-5,0,96,23);
  for(const x of [-26,26])humanRod(unit,x,-8,x,-29-c*21,7);
  humanPanel(unit,0,-31-c*21,84,13,mode===3?c*.6:0);
  if(mode===2&&p>.37)humanBurst(unit,49+p*144,-31,19,4);
  if(mode===3)humanPanel(unit,57,-22,13,30+c*44,c*.08);
  if(mode===4&&p>.36)for(let i=0;i<4;i++)humanBurst(unit,63+(p-.36)*158-i*17,16+i*9,22,6);
}

function coalitionFloat(unit,mode,t,p,c) {
  const roll=Math.sin(t*(mode===1?4.3:2));
  ctx.translate(mode===1?Math.sin(t*2)*52:mode===3?-c*44:0,roll*8);
  ctx.rotate(roll*.12);
  for(const side of [-1,1]){
    const y=side*26;
    humanPanel(unit,-6,y,90,16);
    humanRod(unit,-14,y,-14,0,9);
    humanPanel(unit,-46,y,26,11,side*(roll*.28+c*.31));
    if(mode===2&&p>.38)humanBurst(unit,55+p*124,y,15,3);
    if(mode===4&&p>.38)humanBurst(unit,62+(p-.38)*161,y*(1+c*.5),26,7);
  }
  humanPanel(unit,7,0,54,23);
  if(mode===3)humanRod(unit,38,2,153-c*54,24,3);
}

function coalitionArch(unit,mode,t,p,c) {
  ctx.translate(mode===1?Math.sin(t*2)*43:mode===3?c*61:0,Math.sin(t*2.5)*4-(mode===3?c*26:0));
  ctx.save();
  ctx.rotate(t*(mode===1?5:1.5));
  ctx.strokeStyle=unit.colors[0];
  ctx.lineWidth=5;
  ctx.beginPath();
  ctx.arc(0,0,38,0,tau);
  ctx.stroke();
  for(const x of [-28,28])humanPanel(unit,x,0,17,17);
  ctx.restore();
  humanPanel(unit,0,1,50,26);
  const tip=[49+c*27,-13-c*12];
  humanRod(unit,12,-10,...tip,7);
  if(mode===2&&p>.38)humanBurst(unit,tip[0]+p*128,tip[1],16,4);
  if(mode===3)humanPanel(unit,35,42,51,7,c*.21);
  if(mode===4&&p>.37)for(let i=0;i<3;i++)humanRod(unit,...tip,135+p*69,(i-1)*23,3.2);
}

function coalitionKit(unit,mode,t,p,c) {
  const steer=Math.sin(t*(mode===1?4.9:2));
  ctx.translate(mode===1?Math.sin(t*2)*46:mode===3?c*61:0,steer*4);
  for(const side of [-1,1]){
    ctx.save();
    ctx.translate(side*(31+c*7),side*steer*5);
    ctx.rotate(side*(steer*.19+(mode===3?c*.49:0)));
    humanPanel(unit,0,0,56,25);
    for(const x of [-11,14])humanWheel(unit,x,19,t*(mode===1?7:1.8));
    ctx.restore();
  }
  humanRod(unit,-25,1,27,2,7);
  if(mode===2&&p>.37)humanBurst(unit,62+p*136,-4,17,4);
  if(mode===3)humanBurst(unit,-53-c*19,20,21,3);
  if(mode===4&&p>.36)for(const y of [-21,11])humanBurst(unit,62+(p-.36)*164,y,27,7);
}

function coalitionCable(unit,mode,t,p,c) {
  const flap=Math.sin(t*(mode===1?5.5:2));
  ctx.translate(mode===1?Math.sin(t*2)*55:0,flap*(mode===1?19:6));
  for(const side of [-1,1]){
    const end=[-39,side*(42+flap*9)];
    humanRod(unit,-7,side*5,...end,8);
    humanPanel(unit,end[0],end[1],30,12,side*.42);
    if(mode===4&&p>.36)humanRod(unit,...end,151+p*56,side*14,3.2);
  }
  humanPanel(unit,7,0,73,19);
  if(mode===2&&p>.37)humanBurst(unit,49+p*149,-4,16,3);
  if(mode===3)humanRod(unit,34,0,172-c*66,39,3);
}

function coalitionBasket(unit,mode,t,p,c) {
  const swing=Math.sin(t*(mode===1?4.7:2.1));
  ctx.translate(mode===1?Math.sin(t*2)*48:0,swing*(mode===1?17:6));
  humanPanel(unit,-8,-17,93,21,swing*.11);
  humanWheel(unit,-20,-7,t*(mode===3?6:2));
  const x=6+swing*15+(mode===3?c*58:0),y=42-c*22;
  humanRod(unit,-20,-7,x,y,4);
  humanPanel(unit,x,y,37,15,-swing*.23);
  if(mode===2&&p>.36)humanBurst(unit,51+p*139,-17,16,5);
  if(mode===3)humanRod(unit,x,y,161-c*52,22,3);
  if(mode===4&&p>.36)for(const side of [-1,1])humanRod(unit,x,y,144+p*53,side*20,3.3);
}

function coalitionRubble(unit,mode,t,p,c) {
  const pace=t*(mode===1?6.2:2);
  ctx.translate(mode===1?Math.sin(t*2)*38:0,Math.sin(pace)*3);
  for(const [i,x] of [-46,-16,16,46].entries()){
    const gait=Math.sin(pace-i*tau/4);
    const y=45-Math.max(0,gait)*(mode===1?18:5);
    humanRod(unit,x*.72,7,x+gait*9,y,9);
    humanPanel(unit,x+gait*9,y,26,8,gait*.21);
  }
  humanPanel(unit,-4,0,90,28);
  if(mode===2&&p>.37)humanBurst(unit,54+p*131,39,16,4);
  if(mode===3)humanPanel(unit,54,21-c*18,32,12,-c*1.33);
  if(mode===4&&p>.35)for(let i=0;i<4;i++)humanBurst(unit,55+(p-.35)*154-i*12,24+i*7,19,5);
}

function coalitionSling(unit,mode,t,p,c) {
  const rock=Math.sin(t*(mode===1?5:2));
  ctx.translate(mode===1?Math.sin(t*2)*43:mode===3?c*49:0,rock*4);
  for(const side of [-1,1]){
    ctx.save();
    ctx.translate(side*(32+c*8),side*rock*7);
    ctx.rotate(side*(rock*.17+c*.31));
    humanPanel(unit,0,11,53,19);
    humanWheel(unit,side*11,25,t*(mode===1?6:2));
    ctx.restore();
    humanRod(unit,side*34,2,side*20,-21,5);
  }
  humanPanel(unit,0,-21,60,16,mode===3?-c*.51:rock*.04);
  if(mode===2&&p>.37)humanBurst(unit,62+p*128,8,18,4);
  if(mode===3)humanBurst(unit,-52-c*21,29,18,4);
  if(mode===4&&p>.36)for(const y of [-18,18])humanBurst(unit,61+(p-.36)*168,y,26,6);
}

function drawCoalitionService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3,c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={jack:coalitionJack,float:coalitionFloat,arch:coalitionArch,kit:coalitionKit,cable:coalitionCable,basket:coalitionBasket,rubble:coalitionRubble,sling:coalitionSling};
  render[unit.rescueRig](unit,mode,t,p,c);
  ctx.restore();
}
