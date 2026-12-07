'use strict';

const verdantCommand=[
  {id:'verdant-palisade',name:'ルート・パリセード',rank:'中ボス',mobility:'根杭・交互固定',
   origin:'流水で崩れる斜面を支える根杭機。左右どちらかを打ち込んだまま、反対側を傾斜の先へ送る。',
   colors:['#bec78e','#50546b','#ffe3ac'], grove:'palisade',weapons:['根杭短射','交互根盾','杭列隆起']},
  {id:'verdant-calyx',name:'カリクス・セントリー',rank:'中ボス',mobility:'花殻・蹴り出し',
   origin:'霜から温室を守る花殻の警備機。五枚の殻で胴を覆い、下側だけを開いて地面を蹴る。',
   colors:['#e2aabe','#604958','#dbfbb1'], grove:'calyx',weapons:['殻縁弾','花殻閉止','五殻連開']},
  {id:'verdant-graftwing',name:'グラフトウィング',rank:'中ボス',mobility:'接ぎ枝翼・短距離滑空',
   origin:'高木の枝へ苗を継ぎ足す滑空機。三段の枝をずらして風を受け、一方の翼を縮めて幹を回り込む。',
   colors:['#a6d4c2','#385a58','#ffce99'], grove:'graftwing',weapons:['枝端双射','片枝巻き込み','接ぎ枝曲射']},
  {id:'verdant-avenue',name:'アヴェニュー・グローヴ',rank:'大ボス',mobility:'三樹列・連結歩行',
   origin:'嵐のたびに集落を囲んだ可動防風林。三つの樹体が別々に根を運び、連結枝を編み直して隙間を塞ぐ。',
   colors:['#b2bdde','#424e65','#e5ffa8'], grove:'avenue',weapons:['枝列順射','編み枝防風壁','三樹連結・根冠包囲']},
];

function commandPalisade(unit,mode,t,p,c) {
  const step=t*(mode===1?5.4:1.6);
  ctx.translate(mode===1?Math.sin(t*2)*40:0,Math.sin(step)*4);
  verdantLeaf(-48,-1,91,20,-.05,unit);
  for(const [i,x] of [-45,-17,16,43].entries()){
    const gait=Math.sin(step+i*Math.PI);
    const foot=[x+gait*(mode===1?20:6),52-Math.max(0,gait)*(mode===1?15:4)];
    verdantStem([x*.76,7],[x+gait*8,25],foot,unit,8);
    verdantLeaf(...foot,19+c*6,7,.31,unit);
    if(mode===3)verdantLeaf(x+8,8,24+c*30,13,-1.32,unit);
  }
  if(mode===2&&p>.36)verdantLeaf(46+p*149,31,16,5,-.11,unit);
  if(mode===4&&p>.35)for(let i=0;i<5;i++){
    const advance=Math.max(0,Math.min(1,(p-.35)*2.1-i*.15));
    if(advance>0)verdantLeaf(65+i*26,55,9+Math.sin(advance*Math.PI)*40,11,-1.47,unit);
  }
}

function commandCalyx(unit,mode,t,p,c) {
  const rise=Math.sin(t*(mode===1?5.1:2));
  ctx.translate(mode===1?Math.sin(t*2)*42:0,rise*(mode===1?15:5));
  const shell=mode===3?1-c*.6:1+c*.27;
  for(let i=0;i<5;i++){
    const angle=i*tau/5+t*.4;
    verdantLeaf(Math.cos(angle)*8,Math.sin(angle)*8,47*shell,18,angle+.31,unit);
    if(mode===4&&p>.36+i*.048)verdantLeaf(49+p*142-i*19,Math.sin(angle)*39,13,6,angle,unit);
  }
  verdantLeaf(-12,0,29,17,0,unit);
  if(mode===2&&p>.37)verdantLeaf(52+p*136,-8,15,6,-.23,unit);
  if(mode===3)verdantStem([-26,21],[17,51],[51+c*24,28],unit,3);
}

function commandGraftwing(unit,mode,t,p,c) {
  const flap=Math.sin(t*(mode===1?4.8:2.1));
  ctx.translate(mode===1?Math.sin(t*2)*53:mode===3?-c*47:0,flap*(mode===1?20:6));
  ctx.rotate(flap*.09+(mode===3?c*.46:0));
  verdantLeaf(-33,0,69,16,0,unit);
  for(const side of [-1,1]) {
    const curl=mode===3&&side===1?c:0;
    const tip=[-64+curl*44,side*(48+flap*9-curl*25)];
    verdantStem([12,side*5],[-21,side*25],tip,unit,6);
    for(let i=0;i<3;i++)verdantLeaf(-13-i*17,side*(12+i*9-curl*9),29+i*4,10,side*(2.2+flap*.12),unit);
    if(mode===2&&p>.38)verdantLeaf(43+p*141,side*28,13,6,.18*side,unit);
    if(mode===3)verdantStem(tip,[-9,side*46],[42+c*46,side*21],unit,2.9);
    if(mode===4&&p>.34)verdantStem(tip,[88,side*63],[103+p*88,0],unit,4);
  }
}

function commandAvenue(unit,mode,t,p,c) {
  const pace=t*(mode===1?4.3:1.8);
  ctx.translate(mode===1?Math.sin(t*1.8)*37:0,Math.sin(pace)*4);
  const crowns=[];
  for(let i=-1;i<=1;i++){
    const swing=Math.sin(pace+i*tau/3);
    const x=i*(44+c*13), crown=[x+swing*8,-26-(i===0?13:0)];
    crowns.push(crown);
    for(const side of [-1,1]){
      const foot=[x+side*15+swing*(mode===1?12:4),55-Math.max(0,swing*side)*(mode===1?16:4)];
      verdantStem([x,8],[foot[0],29],foot,unit,6);
    }
    verdantStem([x,21],[x+14,-14],crown,unit,8);
    verdantLeaf(...crown,32+c*13,15,i*.69-.53,unit);
    verdantLeaf(...crown,27+c*11,13,i*.6-2.4,unit);
    if(mode===2&&p>.42+i*.07)verdantLeaf(66+p*108-i*13,crown[1],14,5,-.2,unit);
    if(mode===4&&p>.35)verdantStem(crown,[105,i*43],[144+p*56,i*16],unit,3.5);
  }
  for(let i=1;i<crowns.length;i++){
    const [x,y]=crowns[i];
    verdantStem(crowns[i-1],[x-16,y+18+c*22],crowns[i],unit,4);
  }
  if(mode===3)for(let i=0;i<4;i++)verdantLeaf(70+i*13,27+c*13,25+c*22,10,-1.27+i*.14,unit);
  if(mode===4&&p>.37)verdantLeaf(170+p*31,5,25+c*14,15,-1.45,unit);
}

function drawVerdantCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={palisade:commandPalisade,calyx:commandCalyx,graftwing:commandGraftwing,avenue:commandAvenue};
  render[unit.grove](unit,mode,t,p,c);
  ctx.restore();
}
