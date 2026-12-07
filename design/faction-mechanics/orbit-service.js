'use strict';

const orbitService = [
  {
    id:'orbit-gimbal',name:'ジンバル・テンダー',rank:'機体',mobility:'逆回転フライホイール',
    origin:'居住環のねじれを抑えた整備艇。逆回転する二枚のフライホイールで、機首を保ちながら横へ滑る。',
    colors:['#b6d8eb','#38536d','#f8c890'], service:'gyro',
    weapons:['軸受短射','横滑り反転','逆転慣性撃'],
  },
  {
    id:'orbit-sundial',name:'サンダイアル',rank:'機体',mobility:'展開帆・軌道滑走',
    origin:'漂流する通信鏡を回収する帆艇。桁の長さを左右で変え、帆に当たる力だけで進路を修正する。',
    colors:['#c8aee1','#4c4168','#baffde'], service:'sail',
    weapons:['帆桁片射','反照幕','四面帆放射'],
  },
  {
    id:'orbit-mooring',name:'ムアリング・ビー',rank:'機体',mobility:'係留脚・吸着移動',
    origin:'貨物船の船腹を渡って連結器を洗う保守機。片脚を吸着させ、胴を引き寄せて次の足場に付く。',
    colors:['#ace5cd','#385954','#ffcc89'], service:'magnet',
    weapons:['係留針','機首牽引','三点係留締め'],
  },
  {
    id:'orbit-tumbler',name:'タンブラー',rank:'機体',mobility:'胴体反転・多軸噴射',
    origin:'衝突で向きを失った貨物を立て直す作業機。対向噴射で胴を一回転させ、反対側の作業口で作業を続ける。',
    colors:['#dab69f','#564f61','#fff2b5'], service:'tumble',
    weapons:['端部交互射','胴返し突進','多軸反動波'],
  },
  {
    id:'orbit-docking',name:'ドッキング・クレスト',rank:'機体',mobility:'分離ポッド・再接続',
    origin:'故障した連絡艇を両側から導く誘導機。前部ポッドが先に分離して位置を合わせ、後部が別経路で合流する。',
    colors:['#a9c5fb','#343f66','#eefe9f'], service:'docking',
    weapons:['誘導双射','分離回避','再接続交差射'],
  },
  {
    id:'orbit-ballast',name:'バラスト・ホッパー',rank:'機体',mobility:'ばね脚・反動跳躍',
    origin:'居住環の内壁に姿勢制御用の重りを置く作業艇。発進時に二本のばね脚を交互に伸ばす。',
    colors:['#c7d792','#425440','#ffd6a7'], service:'spring',
    weapons:['置錘投射','空錘跳越','逆荷重大跳撃'],
  },
  {id:'orbit-telescout',name:'テレスカウト',rank:'機体',mobility:'伸縮塔・浮遊',
   origin:'船体の死角を調べる測距艇。胴を静止させ、二段のアームを伸ばして検査器だけを角へ送る。',
   colors:['#a7d5ce','#375470','#fcd9a7'],service:'tower',
   weapons:['測距端射','塔端引き戻し','二段照準・死角抜き']},
  {id:'orbit-bifurcator',name:'バイフォーク',rank:'機体',mobility:'双胴分岐・回頭',
   origin:'旋回場所の狭い貨物庫で荷を運ぶ双胴機。左右の胴を離し、片方を回してから再結合する。',
   colors:['#d1bbc9','#554565','#e8ffa5'],service:'fork',
   weapons:['分岐双射','双胴旋回避け','軸交換交差射']},
  {id:'orbit-spanner',name:'スパナ・ランタン',rank:'機体',mobility:'鉤腕・反動移送',
   origin:'中継灯の架台を保守する機体。二本の鉤腕で架台を押し、噴射を使わず次の足場へ移る。',
   colors:['#d7bf96','#53523f','#b9fbe7'],service:'hooks',
   weapons:['鉤口短射','両鉤締め','架台押し出し']},
  {id:'orbit-baffle',name:'バッフル・スキマー',rank:'機体',mobility:'可動整流板・横滑り',
   origin:'排気の乱れを測る点検艇。整流板を交互に倒し、高温の流れの外まで滑る。',
   colors:['#aabce5','#414f6a','#ffcf94'],service:'baffle',
   weapons:['整流板パルス','反流遮蔽','多板偏流射']},
];

function servicePanel(unit,x,y,w,h,angle=0) {
  const [edge,frame,light]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  plate([[-w/2,0],[-w*.33,-h/2],[w*.39,-h/2],[w/2,0],[w*.39,h/2],[-w*.33,h/2]],frame,edge);
  ctx.fillStyle=light;
  ctx.fillRect(-w*.22,-1.25,w*.32,2.5);
  ctx.restore();
}

function serviceLine(unit,points,width) {
  ctx.beginPath();
  points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
  ctx.strokeStyle=unit.colors[2];
  ctx.lineWidth=width;
  ctx.stroke();
}

function serviceGyro(unit,mode,t,p,c) {
  ctx.translate(mode===1?Math.sin(t*2.2)*65:mode===3?c*-58:0,Math.cos(t*2.8)*4);
  servicePanel(unit,0,0,85,21);
  for(const side of [-1,1]){
    const y=side*(23+c*9);
    ctx.beginPath();
    ctx.ellipse(-8,y,27,11,side*c*.52,0,Math.PI*2);
    ctx.strokeStyle=unit.colors[0];
    ctx.lineWidth=4;
    ctx.stroke();
    servicePanel(unit,-8,y,51,6,t*side*(mode===1?7:3));
    if(mode===3)serviceLine(unit,[[14,y],[44+c*45,y+side*15]],2.2);
  }
  if(mode===2&&p>.38)servicePanel(unit,45+p*145,0,16,5);
  if(mode===4&&p>.35)for(const side of [-1,1])serviceLine(unit,[[26,side*15],[175+p*30,0],[195+p*28,side*28]],4);
}

function serviceSail(unit,mode,t,p,c) {
  const yaw=Math.sin(t*(mode===1?4.2:1.9));
  ctx.translate(mode===1?Math.sin(t*2)*55:0,yaw*(mode===1?22:6));
  servicePanel(unit,0,0,62,16,yaw*.13);
  for(const [i,y] of [-42,-18,18,42].entries()){
    const span=29 + c*22 + yaw*(i-1.5)*6;
    plate([[0,0],[-28,y],[-28-span,y*.78],[-16,y*.28]],unit.colors[1],unit.colors[0]);
    serviceLine(unit,[[0,0],[-28,y],[-28-span,y*.78]],1.4);
    if(mode===4&&p>.34)serviceLine(unit,[[-29,y],[98+p*112,y*(1+p)]],2.8);
  }
  if(mode===2&&p>.38)servicePanel(unit,38+p*147,-18,17,6);
  if(mode===3)servicePanel(unit,49+c*26,0,9,39+c*64,yaw*.26);
}

function serviceMagnet(unit,mode,t,p,c) {
  const gait=t*(mode===1?6.2:2);
  ctx.translate(mode===1?Math.sin(t*2)*37:0,Math.sin(gait)*4);
  servicePanel(unit,0,0,74,36);
  for(const [i,x] of [-29,0,29].entries()){
    const stride=Math.cos(gait+i*2.2);
    const foot=[x+stride*(mode===1?20:7),54-Math.max(0,stride)*(mode===1?22:7)];
    serviceLine(unit,[[x*.78,9],[x-8,31],foot],6);
    servicePanel(unit,...foot,17,8);
    if(mode===4&&p>.35)serviceLine(unit,[foot,[111+i*29,25],[144+c*31,13]],2);
  }
  if(mode===2&&p>.35)servicePanel(unit,42+p*153,-3,23,4);
  if(mode===3)serviceLine(unit,[[34,0],[101,20],[175-c*64,14]],3);
}

function serviceTumble(unit,mode,t,p,c) {
  const roll=mode===1?t*3:mode===3?p*Math.PI*2:Math.sin(t*1.5)*.18;
  ctx.translate(mode===1?Math.sin(t*2)*49:mode===3?c*76:0,Math.sin(t*2.3)*5);
  ctx.save();
  ctx.rotate(roll);
  for(const side of [-1,1]){
    servicePanel(unit,side*31,0,43,23);
    servicePanel(unit,side*11,side*24,19,15,side*.4);
    if(mode===3 || mode===4)serviceLine(unit,[[side*22,side*25],[side*(22+c*41),side*(34+c*15)]],5);
  }
  servicePanel(unit,0,0,33,30);
  ctx.restore();
  if(mode===2&&p>.34)servicePanel(unit,46+p*163,Math.sin(p*17)*14,14,5);
  if(mode===4&&p>.35)for(const y of [-31,0,31])serviceLine(unit,[[29,y*.5],[95,y],[91+p*123,y]],3);
}

function serviceDocking(unit,mode,t,p,c) {
  const split=mode===1?(1+Math.sin(t*2.5))*.5:mode>=3?c:.12;
  ctx.translate(mode===1?Math.sin(t*2)*48:0,Math.sin(t*2.2)*4);
  const pods=[[-25-split*23,-split*35],[26+split*29,split*34]];
  for(const [i,[x,y]] of pods.entries()){
    servicePanel(unit,x,y,47,23,(i===0?-1:1)*split*.44);
    servicePanel(unit,x+(i===0?17:-17),y,10,13);
    if(mode===2&&p>.35)servicePanel(unit,x+p*154,y,14,5);
  }
  if(mode===3)serviceLine(unit,[pods[0],[-14,46*c],pods[1]],2);
  if(mode===4&&p>.35)for(const pod of pods)serviceLine(unit,[pod,[104,pod[1]*1.33],[174+p*28,0]],3);
}

function serviceSpring(unit,mode,t,p,c) {
  const step=Math.sin(t*(mode===1?5.4:2));
  const bound=mode===3||mode===4?c:0;
  ctx.translate(mode===1?Math.sin(t*2)*37:bound*(mode===4?53:71),-bound*50+step*3);
  servicePanel(unit,0,-5,79,23);
  for(const side of [-1,1]){
    const x=side*28, offset=step*side*(mode===1?16:6);
    for(let i=0;i<5;i++)serviceLine(unit,[[x+i*2,7+i*6],[x+14-i*3+offset*.2,10+i*6],[x+i*2+2,13+i*6]],3);
    servicePanel(unit,x+offset,44,25,10);
  }
  if(mode===2&&p>.38)servicePanel(unit,47+p*154,p*14,14,14,p*4);
  if(mode===3)serviceLine(unit,[[-40,43],[-57,64+bound*26],[-68,65]],2);
  if(mode===4&&p>.39)for(let i=0;i<3;i++)servicePanel(unit,56+p*111-i*19,31+i*12,15+i*4,11,p*2);
}

function serviceTower(unit,mode,t,p,c) {
  const drift=Math.sin(t*(mode===1?4:2));
  ctx.translate(mode===1?Math.sin(t*2)*54:0,drift*6);
  servicePanel(unit,-24,17,67,28);
  const joint=[-3, -18-c*25];
  const end=[37+c*35, joint[1]+drift*5];
  serviceLine(unit,[[-24,12],joint,end],5);
  servicePanel(unit,...joint,24,13,1.14);
  servicePanel(unit,...end,27,12,drift*.19);
  if(mode===2&&p>.35)servicePanel(unit,end[0]+p*126,end[1],14,6);
  if(mode===3)serviceLine(unit,[end,[96,end[1]],[159-c*49,21]],2.5);
  if(mode===4&&p>.35)for(const y of [-24,16])serviceLine(unit,[end,[100,end[1]],[132+p*74,y]],3);
}

function serviceFork(unit,mode,t,p,c) {
  const roll=Math.sin(t*(mode===1?4.4:2));
  ctx.translate(mode===1?Math.sin(t*2)*45:mode===3?-c*51:0,roll*6);
  const ends=[];
  for(const side of [-1,1]){
    const x=side*27+roll*8;
    const y=side*(23+c*(mode===3?27:13));
    servicePanel(unit,x,y,65,19,side*(roll*.29+c*.65));
    ends.push([x+26,y]);
    if(mode===2&&p>.36)servicePanel(unit,x+34+p*132,y,14,5);
    if(mode===4&&p>.35)serviceLine(unit,[[x+26,y],[108,-y],[154+p*52,0]],3);
  }
  if(mode===3)serviceLine(unit,[ends[0],[76+c*35,0],ends[1]],2);
}

function serviceHooks(unit,mode,t,p,c) {
  const swing=Math.sin(t*(mode===1?5.6:2));
  ctx.translate(mode===1?Math.sin(t*2)*48:mode===4?c*36:0,swing*4);
  servicePanel(unit,-13,0,65,33);
  for(const side of [-1,1]){
    const joint=[21+swing*9,side*29];
    const end=[56+c*34,side*(29-(mode===3?c*23:0))];
    serviceLine(unit,[[3,side*9],joint,end,[end[0]+10,end[1]-side*10]],5);
    servicePanel(unit,...joint,18,12,side*.37);
    if(mode===3)serviceLine(unit,[end,[154-c*53,4]],2);
    if(mode===4&&p>.35)serviceLine(unit,[end,[104+p*80,end[1]*1.7]],4);
  }
  if(mode===2&&p>.39)servicePanel(unit,60+p*120,0,17,5);
}

function serviceBaffle(unit,mode,t,p,c) {
  const sway=Math.sin(t*(mode===1?4.7:2.1));
  ctx.translate(mode===1?Math.sin(t*2)*58:0,sway*(mode===1?16:6));
  servicePanel(unit,0,0,89,23,.06*sway);
  for(const [i,x] of [-32,-11,11,32].entries()){
    const y=(i%2?1:-1)*(22+c*12);
    servicePanel(unit,x,y,29,8,sway*.32+(mode===3?c*1.06:c*.25));
    if(mode===4&&p>.36)serviceLine(unit,[[x,y],[88+i*10,y],[152+p*60,y*.62]],2.6);
  }
  if(mode===2&&p>.37)servicePanel(unit,51+p*140,3,16,5);
  if(mode===3)servicePanel(unit,63,0,11,27+c*51,sway*.15);
}

function drawOrbitService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3;
  const charge=mode>=2?Math.sin(Math.PI*p)**2:0;
  const render={gyro:serviceGyro,sail:serviceSail,magnet:serviceMagnet,tumble:serviceTumble,docking:serviceDocking,spring:serviceSpring,tower:serviceTower,fork:serviceFork,hooks:serviceHooks,baffle:serviceBaffle};
  render[unit.service](unit,mode,t,p,charge);
  ctx.restore();
}
