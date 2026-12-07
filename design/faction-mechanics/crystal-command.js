'use strict';

const crystalCommand=[
  {id:'crystal-ravelin',name:'ラヴリン',rank:'中ボス',mobility:'放射防壁・偏心転動',
   origin:'地震で街路が割れるたび、破断面へ向きを合わせた自律防壁。くさびを順に接地して壁ごと転がる。',
   colors:['#a3d7c9','#346166','#ffe3b2'], crystalWorks:'ravelin',
   weapons:['稜角排出','くさび防陣','放射壁崩し']},
  {id:'crystal-archive',name:'テセラ・アーカイブ',rank:'中ボス',mobility:'記録片分離・立方移動',
   origin:'震動から記録結晶を守る浮遊庫。外枠を四分割して積み直し、傷んだ記録から順に隔離する。',
   colors:['#cbb1e9','#5a436d','#ccfff5'], crystalWorks:'archive',
   weapons:['記録片照射','隔離分割','四片同時反響']},
  {id:'crystal-geode',name:'ジオード・ランプ',rank:'中ボス',mobility:'殻の開閉・短脚歩行',
   origin:'地下の育成床を寒気から守った晶洞炉。殻を閉じて移動し、定位置で割れ目を開いて内側の熱を放つ。',
   colors:['#dda879','#6a494a','#fff198'], crystalWorks:'geode',
   weapons:['裂口短射','殻縁挟撃','内晶熱流']},
  {id:'crystal-mantle',name:'マントル・レジャー',rank:'大ボス',mobility:'分節基礎・支点送り',
   origin:'都市の地下に並んで地盤のずれを記録していた六つの支柱。地表から離れた後も、支点を順に送って一つの構造として移動する。',
   colors:['#98b5ed','#3d4c7c','#ffd6a8'], crystalWorks:'mantle',
   weapons:['六支点順射','断層ずらし','地殻台帳・全柱転位']},
];

function ravelin(unit,mode,t,p,c) {
  const roll=mode===1?t*2.5:Math.sin(t*2)*.18;
  ctx.translate(mode===1?Math.sin(t*1.9)*52:0,Math.sin(roll*3)*5);
  ctx.save();
  ctx.rotate(roll);
  for(let i=0;i<3;i++){
    const a=i*tau/3;
    const r=mode===3?24+c*18:24;
    crystalShard(Math.cos(a)*r,Math.sin(a)*r,39+c*8,14,a,unit);
  }
  crystalShard(0,0,27,21,-.4,unit);
  ctx.restore();
  if(mode===2&&p>.39)crystalShard(56+p*137,-4,22,7,p*.3,unit);
  if(mode===3)crystalShard(58+c*24,2,16+c*23,14,-1.54,unit);
  if(mode===4&&p>.36)for (const y of [-32,0,32])crystalShard(60+(p-.36)*158,y*(p+.5),20,7,y*.014,unit);
}

function tessera(unit,mode,t,p,c) {
  const phase=t*(mode===1?3.5:1.6);
  ctx.translate(mode===1?Math.sin(t*2)*46:0,Math.sin(phase)*8);
  const shards=[];
  for(const [i,[sx,sy]] of [[-1,-1],[1,-1],[1,1],[-1,1]].entries()){
    const offset=(mode===1?Math.sin(phase+i)*12:0)+c*(mode===3?39:12);
    const x=sx*(24+offset);
    const y=sy*(21+offset*.51);
    shards.push([x,y]);
    crystalShard(x,y,30,10,sx*.54+sy*.23+(mode===3?c*sy*.9:0),unit);
    if(mode===2&&p>.37+i*.08)crystalRay([[x,y],[78+p*131-i*13,y]],unit.colors[2],2.1);
    if(mode===4&&p>.36)crystalRay([[x,y],[96+i*13,y*.8],[159+p*43,0]],unit.colors[2],2.6);
  }
  crystalShard(0,0,19,13,phase*.2,unit);
  if(mode===3)crystalRay([...shards,shards[0]],unit.colors[0],2.6);
}

function geode(unit,mode,t,p,c) {
  const step=Math.sin(t*(mode===1?5.3:2));
  const shell=mode>=2?c*18:0;
  ctx.translate(mode===1?Math.sin(t*2)*41:0,step*3);
  for(const side of [-1,1]){
    const foot=side*25+side*step*(mode===1?17:6);
    crystalShard(foot,23,22,8,1.57+side*.19,unit);
    crystalShard(foot,44,14,6,-.29,unit);
  }
  crystalShard(0,0,31,22,.11,unit);
  for(const side of [-1,1]){
    const angle=side*(.65+shell*.02);
    crystalShard(-11,side*(14+shell),51,19,angle,unit);
    if(mode===3)crystalRay([[33,side*24],[96+c*39,side*(43-28*c)]],unit.colors[2],2.2);
  }
  if(mode===2&&p>.34)crystalShard(48+(p-.34)*178,-3,15,7,.04,unit);
  if(mode===4&&p>.34)for(const y of [-12,0,12])crystalRay([[14,0],[80,y],[110+p*93,y*1.45]],unit.colors[2],3);
}

function mantle(unit,mode,t,p,c) {
  const step=t*(mode===1?5.8:1.9);
  const shifts=[];
  ctx.translate(mode===1?Math.sin(t*2)*33:0,Math.sin(step)*3);
  for(let i=0;i<6;i++){
    const x=i*23-68;
    const inclination=Math.sin(step+i*1.16)*(mode===1?.27:.11);
    const offset=mode===3 ? c*(i%2?17:-17) : 0;
    const baseY=51-(mode===1?11*Math.max(0,Math.sin(step+i)):0);
    crystalShard(x+offset,baseY,15,7,.14,unit);
    crystalShard(x+offset,baseY-11,44+i*.8,9,-1.57+inclination,unit);
    const head=[x+offset+inclination*15,baseY-45-(mode===4?c*i*7:0)];
    shifts.push(head);
    crystalShard(...head,19,8,-.41,unit);
    if(mode===2&&p>.36+i*.055)crystalShard(58+p*145-i*13,head[1],14,5,.04,unit);
    if(mode===4&&p>.33)crystalRay([head,[86+i*9,head[1]*.75],[152+p*66,2]],unit.colors[2],2);
  }
  crystalRay(shifts,unit.colors[0],4);
  if(mode===3)crystalRay([[49,43],[91,-18],[139+c*37,42]],unit.colors[2],3.1);
  if(mode===4&&p>.38)crystalShard(152+p*66,2,16+c*16,10,-Math.PI*.5,unit);
}

function drawCrystalCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3;
  const c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={ravelin,archive:tessera,geode,mantle};
  render[unit.crystalWorks](unit,mode,t,p,c);
  ctx.restore();
}
