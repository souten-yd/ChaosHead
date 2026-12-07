'use strict';

const hybridCommand=[
  {id:'hybrid-sternum',name:'スターナム',rank:'中ボス',mobility:'逆関節・胸板展開',
   origin:'隔離扉を持ち上げる作業機。左右の人工胸筋で板を引き寄せ、逆関節で床に荷重を逃がす。',
   colors:['#d5a59f','#654552','#fce3a4'], graftRig:'sternum',weapons:['胸板打ち','閉鎖胸盾','筋束反転撃']},
  {id:'hybrid-mantid',name:'マンティス・アーム',rank:'中ボス',mobility:'多脚・腱駆動鉤',
   origin:'研究区画から重い保管殻を回収する機体。四本の脚を固定し、人工腱を縮めて伸びた鉤を閉じる。',
   colors:['#a7c6ba','#44605b','#ffe2b6'], graftRig:'mantid',weapons:['前鉤短打','腱索引き寄せ','双鉤交差刈り']},
  {id:'hybrid-ventricle',name:'ヴェントリクル',rank:'中ボス',mobility:'三拍ポンプ・反動浮遊',
   origin:'長期療養区画へ保温液を循環させたポンプ機。三つの圧力嚢を時間差で絞って、逆側の排口へ流す。',
   colors:['#b3afdf','#464474','#c8f8e1'], graftRig:'pump',weapons:['脈圧短射','逆流退避','三拍切替波']},
  {id:'hybrid-ossuary',name:'オッサリウム・ウォード',rank:'大ボス',mobility:'分節脊柱・六脚',
   origin:'崩れた病棟を支える六脚型の移動施設。三節の背骨をうねらせ、下ろした脚へ順に荷重を移しながら進む。',
   colors:['#bba5b9','#57465c','#cafaac'], graftRig:'ward',weapons:['背弁順射','六脚固定・隔膜盾','連節肋圧崩し']},
  {id:'hybrid-tarsus',name:'ターサス・キャリア',rank:'中ボス',mobility:'六脚・可変腱索',
   origin:'培養槽を段差越しに運んだ荷役機。六脚で荷を支え、先端の腱索で前方の足場を引き寄せる。',
   colors:['#c7b6a7','#594c57','#d9ffbd'],graftRig:'tarsus',weapons:['前脚短打','腱索引き戻し','六脚反動突き']},
  {id:'hybrid-diaphragm',name:'ダイアフラム・ハルク',rank:'大ボス',mobility:'三連隔膜・反動浮上',
   origin:'沈んだ病棟を持ち上げた浮力装置。三枚の隔膜を時間差で収縮させ、中央の骨格を浮かせる。',
   colors:['#a7bccf','#3b4e64','#ffd5a6'],graftRig:'diaphragm',weapons:['隔膜順射','背膜圧力盾','三拍・全膜放圧']},
];

function bossSternum(unit,mode,t,p,c) {
  const step=Math.sin(t*(mode===1?5.5:2));
  ctx.translate(mode===1?Math.sin(t*2)*40:0,step*4);
  hybridSac(-9,-10,32,23,-.18,unit);
  for(const side of [-1,1]){
    const hip=[side*16,6];
    const knee=[side*(33-step*7),24];
    const foot=[side*(28+step*11),49-Math.max(0,step*side)*(mode===1?15:4)];
    hybridJoint(hip,knee,unit,10);
    hybridJoint(knee,foot,unit,9);
    hybridSac(...foot,12,6,0,unit);
    const x=31+c*(mode===3?13:25);
    const y=side*(26-(mode===3?c*16:0));
    hybridJoint([9,side*9],[x,y],unit,8);
    hybridSac(x,y,17,12,side*.46,unit);
    if(mode===4&&p>.37)hybridWave(x+24+(p-.37)*171,y,15+c*11,unit,3.2);
  }
  if(mode===2&&p>.39)hybridWave(57+p*133,5,14,unit,3);
  if(mode===3)hybridSac(56,0,10,22+c*14,0,unit);
}

function bossMantid(unit,mode,t,p,c) {
  const pace=t*(mode===1?5.8:2.3);
  ctx.translate(mode===1?Math.sin(t*2)*39:0,Math.sin(pace)*4);
  hybridSac(-13,0,41,17,-.08,unit);
  for(const [i,x] of [-42,-20,11,32].entries()){
    const gait=Math.sin(pace+i*Math.PI)*(mode===1?17:6);
    const knee=[x+gait,25];
    const foot=[x+gait*.77,44-Math.max(0,gait)*.6];
    hybridJoint([x*.86,5],knee,unit,6);
    hybridJoint(knee,foot,unit,5);
  }
  for(const side of [-1,1]){
    const open=side*(36-(mode===4?c*23:0));
    const elbow=[55+c*19,open];
    const tip=[89+c*17,side*(15-c*10)];
    hybridJoint([15,side*9],elbow,unit,9);
    hybridJoint(elbow,tip,unit,7);
    hybridSac(...tip,12,5,side*-.34,unit);
    if(mode===3)hybridJoint(tip,[170-c*64,side*11],unit,2.4);
    if(mode===4&&p>.36)hybridWave(tip[0]+23+(p-.36)*103,side*12,12+c*21,unit,3);
  }
  if(mode===2&&p>.38)hybridWave(93+p*104,3,12,unit,2.8);
}

function bossVentricle(unit,mode,t,p,c) {
  const beat=t*(mode===1?5:2.6);
  ctx.translate(mode===1?Math.sin(t*2)*49:mode===3?-c*54:0,Math.sin(beat)*(mode===1?16:6));
  for(let i=0;i<3;i++){
    const pulse=Math.sin(beat+i*tau/3);
    const x=i*24-29, y=(i-1)*17;
    hybridSac(x,y,25+pulse*5,16-pulse*3,0,unit);
    hybridJoint([x,y],[x-21,y+12],unit,6);
    if(mode===3)hybridWave(x-32-c*19,y,8+c*14,unit,2.3);
    if(mode===4&&p>.35+i*.06)hybridWave(66+(p-.35)*169-i*17,y,14+c*19,unit,3);
  }
  hybridSac(38,2,14,10,.17,unit);
  if(mode===2&&p>.36)hybridWave(53+p*147,5,9,unit);
}

function bossOssuary(unit,mode,t,p,c) {
  const pace=t*(mode===1?5.1:2);
  ctx.translate(mode===1?Math.sin(t*2)*34:0,Math.sin(pace)*4);
  for(let i=0;i<3;i++){
    const rhythm=Math.sin(pace-i*1.1);
    const x=(i-1)*(38+c*9), y=-12+rhythm*5;
    hybridSac(x,y,31,22+c*8,.11*rhythm,unit);
    for(const side of [-1,1]){
      const shift=side*rhythm*(mode===1?16:6);
      const knee=[x+side*13+shift,25+c*9];
      const foot=[x+side*21+shift,53-Math.max(0,shift)*.7];
      hybridJoint([x+side*9,y+13],knee,unit,8);
      hybridJoint(knee,foot,unit,7);
    }
    if(mode===2&&p>.37+i*.08)hybridWave(60+p*134-i*16,y,11,unit,2.7);
    if(mode===3)hybridSac(x,-23,19,18+c*18,0,unit);
    if(mode===4&&p>.36)hybridWave(68+(p-.36)*167-i*18,4-i*12,16+c*21+i*3,unit,3.2);
  }
}

function bossTarsus(unit,mode,t,p,c) {
  const stride=t*(mode===1?6:2.3);
  ctx.translate(mode===1?Math.sin(t*2)*41:mode===4?c*35:0,Math.sin(stride)*4);
  hybridSac(-11,-8,52,21,-.12,unit);
  for(let i=0;i<6;i++){
    const x=i*16-43;
    const step=Math.sin(stride+i*Math.PI)*(mode===1?17:5);
    const knee=[x+step,23], foot=[x+step*.6,48-Math.max(0,step)*.68];
    hybridJoint([x*.78,4],knee,unit,7);
    hybridJoint(knee,foot,unit,5);
  }
  const elbow=[40+c*18,-16], tip=[69+c*21,7];
  hybridJoint([11,-5],elbow,unit,9);
  hybridJoint(elbow,tip,unit,6);
  if(mode===2&&p>.37)hybridWave(tip[0]+(p-.37)*154,7,12,unit);
  if(mode===3)hybridJoint(tip,[174-c*56,25],unit,3.2);
  if(mode===4&&p>.35)for(let i=0;i<3;i++)hybridWave(68+(p-.35)*140-i*14,17+i*12,11+c*16,unit,3);
}

function bossDiaphragm(unit,mode,t,p,c) {
  const pulse=t*(mode===1?5.1:2.2);
  ctx.translate(mode===1?Math.sin(t*2)*39:0,Math.sin(pulse)*(mode===1?23:6));
  hybridJoint([-43,12],[47,12],unit,9);
  for(let i=0;i<3;i++){
    const beat=Math.sin(pulse-i*1.27), x=i*37-37;
    const y=-14+beat*6, width=23+c*8+beat*3;
    hybridSac(x,y,width,19-beat*4,.18*beat,unit);
    hybridJoint([x,y+9],[x+beat*9,33],unit,7);
    if(mode===2&&p>.35+i*.07)hybridWave(60+p*134-i*13,y,10,unit,2.5);
    if(mode===4&&p>.35+i*.067)hybridWave(75+(p-.35)*159-i*18,13-i*13,15+c*16,unit,3.1);
  }
  if(mode===3)hybridSac(64,0,10+c*4,21+c*16,-.14,unit);
}

function drawHybridCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3,c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={sternum:bossSternum,mantid:bossMantid,pump:bossVentricle,ward:bossOssuary,tarsus:bossTarsus,diaphragm:bossDiaphragm};
  render[unit.graftRig](unit,mode,t,p,c);
  ctx.restore();
}
