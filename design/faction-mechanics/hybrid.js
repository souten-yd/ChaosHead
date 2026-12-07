'use strict';

const hybrid = [
  {
    id:'hybrid-tendon',name:'テンドン',rank:'機体',mobility:'弾性跳躍',
    origin:'医療区画の断層を越える搬送機。人工腱を圧縮して跳び、着地時には機械の踵で反動を逃がす。',
    colors:['#e0a088','#513d55','#ffe2a6'], symbiosis:'hopper',
    weapons:['踵返し','屈腱跳襲','弾性核破裂'],
  },
  {
    id:'hybrid-plume',name:'プルーム',rank:'機体',mobility:'膜翼滑空',
    origin:'熱気を逃がす塔の外壁を点検した滑空機。胸の圧力嚢と翼の骨組みで下降速度を変える。',
    colors:['#a7b3dc','#3a415b','#b0f6da'], symbiosis:'glider',
    weapons:['圧嚢短射','反転滑空','双膜放圧'],
  },
  {
    id:'hybrid-clamp',name:'ラチェット・クロウ',rank:'中ボス',mobility:'多関節・拘束',
    origin:'巨大な患者用搬送殻を固定する集中治療機。胴体の柔らかい節で距離を稼ぎ、前端の二重鉤を閉じる。',
    colors:['#e1c188','#584536','#ffd5c2'], symbiosis:'grapple',
    weapons:['外鉤打ち','体節牽引','二重鉤・断層締め'],
  },
  {
    id:'hybrid-graft',name:'グラフト・シタデル',rank:'大ボス',mobility:'四脚・胸郭展開',
    origin:'治療施設ごと移動するために造られた培養装甲艦。金属脚で荷重を受け、左右の胸郭を開いて内部の圧力を制御する。',
    colors:['#c49eae','#523f48','#b9edb8'], symbiosis:'thorax',
    weapons:['肋環パルス','胸郭挟撃','拍動炉・広域放圧'],
  },
];

function hybridJoint(from,to,unit,width=7) {
  const [edge,shell,light]=unit.colors;
  const [x,y]=from, [tx,ty]=to;
  const length=Math.hypot(tx-x,ty-y);
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(Math.atan2(ty-y,tx-x));
  plate([[0,-width],[length,-width*.5],[length,width*.5],[0,width]],shell,edge);
  ctx.fillStyle=light;
  ctx.fillRect(3,-1.2,length*.62,2.4);
  ctx.restore();
}

function hybridSac(x,y,w,h,angle,unit) {
  const [edge,shell,light]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  ctx.fillStyle=shell;
  ctx.strokeStyle=edge;
  ctx.lineWidth=2;
  ctx.beginPath();
  ctx.ellipse(0,0,w,h,0,0,Math.PI*2);
  ctx.fill();
  ctx.stroke();
  ctx.strokeStyle=light;
  ctx.beginPath();
  ctx.ellipse(-3,-1,w*.73,h*.56,0,3.1,5.5);
  ctx.stroke();
  ctx.restore();
}

function hybridWave(x,y,r,unit,width=2){
  ctx.beginPath();
  ctx.ellipse(x,y,r*.65,r,0,-1.03,1.03);
  ctx.strokeStyle=unit.colors[2];
  ctx.lineWidth=width;
  ctx.stroke();
}

function hybridHopper(unit,mode,t,p) {
  const moving=mode===1;
  const flex=Math.sin(Math.PI*p)**2;
  const jump=mode===3 ? flex : moving ? Math.max(0,Math.sin(t*5.5)) : 0;
  ctx.translate((moving?Math.sin(t*2.6)*54:0)+(mode===3?jump*70:0),-jump*56);
  const stride=Math.cos(t*(moving?5.5:2));
  for(const side of [-1,1]) {
    const knee=[side*(32-jump*9),28-jump*18];
    const heel=[side*(20+stride*8),49-jump*13];
    hybridJoint([side*13,4],knee,unit,9);
    hybridJoint(knee,heel,unit,6);
    hybridJoint(heel,[heel[0]+16,heel[1]+1],unit,4);
  }
  hybridSac(-4,-7,34,16, -.13,unit);
  hybridSac(25,-10,14,11,.21,unit);
  if(mode===2&&p>.39) hybridWave(42+(p-.39)*138,46,12,unit);
  if(mode===3&&jump>.18)hybridWave(18,57+38*jump,10+jump*12,unit);
  if(mode===4&&p>.4)for(let i=0;i<3;i++)hybridWave(11+i*39,21-i*4,8+(p-.4)*67,unit,3.5);
}

function hybridGlider(unit,mode,t,p) {
  const lift=Math.sin(t*(mode===1?4.7:2.1));
  const charge=mode>=2?Math.sin(Math.PI*p):0;
  ctx.translate(mode===1?Math.sin(t*2)*61:0,lift*(mode===1?28:7));
  ctx.rotate(mode===3 ? charge*1.7 : lift*.16);
  const [edge,shell,light]=unit.colors;
  for(const side of [-1,1]){
    const elbow=[-24,side*(28+lift*6)];
    const tip=[-62+13*charge,side*(53+lift*9)];
    plate([[4,0],elbow,tip,[-48,side*13]],shell,edge);
    hybridJoint([0,0],elbow,unit,4);
    hybridJoint(elbow,tip,unit,3);
    if(mode===4&&p>.39)hybridWave(60+(p-.39)*132,side*38,12+(p-.39)*41,unit,3);
  }
  hybridSac(1,0,34,15+charge*5,0,unit);
  if(mode===2&&p>.34)hybridSac(39+(p-.34)*145,0,8,5,0,unit);
  if(mode===3) {
    ctx.strokeStyle=light;
    ctx.beginPath();
    ctx.ellipse(-23,0,43+charge*16,34+charge*15,0,2.2,4.9);
    ctx.stroke();
  }
}

function hybridGrapple(unit,mode,t,p) {
  const moving=mode===1;
  const curl=mode>=2?Math.sin(Math.PI*p):0;
  ctx.translate(moving?Math.sin(t*2)*41:0,0);
  const spine=[[-62,26],[-35,18],[-7,5],[24+(mode===3?curl*36:0),-8]];
  for(const [i,[x,y]] of spine.entries()) {
    const bend=Math.sin(t*(moving?6:2)+i)*8;
    hybridSac(x,y+bend,22,12,-.22,unit);
    if(i<spine.length-1) hybridJoint([x,y+bend],[x+6,y+18+bend],unit,4);
  }
  const [hx,hy]=spine[3];
  for(const side of [-1,1]) {
    const reach=mode===2 ? curl*(side>0?28:6) : curl*21;
    const pinch=mode===4 ? curl*18 : 0;
    const elbow=[hx+32+reach,hy+side*(31-pinch)];
    const tip=[hx+63+reach,hy+side*(13-pinch*.6)];
    hybridJoint([hx,hy+side*8],elbow,unit,9);
    hybridJoint(elbow,tip,unit,6);
    if(mode===3&&p>.32)hybridJoint(tip,[174-curl*24,6],unit,2);
    if(mode===4&&p>.42)hybridWave(tip[0]+25,0,10+curl*25,unit,3);
  }
}

function hybridThorax(unit,mode,t,p) {
  const moving=mode===1;
  const heartbeat=(Math.cos(t*5.3)+1)*.5;
  const charge=mode>=2 ? Math.sin(Math.PI*p)**2 : heartbeat*.16;
  ctx.translate(moving?Math.sin(t*2)*37:0,heartbeat*4);
  for(const [i,x] of [-63,-22,26,58].entries()) {
    const stride=Math.sin(t*(moving?4.4:2.3)+i*Math.PI);
    const knee=[x+stride*13,29];
    const foot=[x+stride*21,61-(moving?Math.max(0,stride)*15:0)];
    hybridJoint([x*.65,8],knee,unit,11);
    hybridJoint(knee,foot,unit,8);
    hybridJoint(foot,[foot[0]+16,foot[1]+1],unit,5);
  }
  hybridSac(0,0,64,29,0,unit);
  hybridSac(21,-3,17+charge*12,10+charge*6,0,unit);
  for(const side of [-1,1])for(let i=0;i<4;i++){
    const x=i*21-39;
    hybridJoint([x,side*4],[x+9,side*(28+charge*(12+i*3))],unit,5);
  }
  if(mode===2 && p>.39)for(let i=0;i<3;i++) hybridWave(71+(p-.39)*147-i*13,(i-1)*19,9,unit);
  if(mode===3)for(const side of [-1,1]){
    hybridJoint([43,side*22],[94+charge*44,side*(26-24*charge)],unit,7);
  }
  if(mode===4 && p>.38)for(let i=0;i<4;i++){
    hybridWave(72+(p-.38)*161-i*17,0,16+charge*(18+i*7),unit,4);
  }
}

function drawHybrid(unit,mode,t) {
  ctx.save();
  ctx.translate(238,156);
  ctx.scale(1.56,1.56);
  const render={hopper:hybridHopper,glider:hybridGlider,grapple:hybridGrapple,thorax:hybridThorax};
  render[unit.symbiosis](unit,mode,t,t%2.3/2.3);
  ctx.restore();
}
