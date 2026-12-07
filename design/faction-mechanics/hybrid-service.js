'use strict';

const hybridService=[
  {id:'hybrid-myomer',name:'マイオマー・ランナー',rank:'機体',mobility:'逆関節・人工筋走行',
   origin:'汚染区域の試料を運ぶ機体。ふくらはぎに沿う人工筋を伸ばして着地し、金属の逆関節で次の一歩を蹴り出す。',
   colors:['#dbab91','#5a4755','#fff0a9'], tissue:'run',weapons:['膝先打ち','腱反発踏込','連続逆関節蹴り']},
  {id:'hybrid-septum',name:'セプタム',rank:'機体',mobility:'収縮隔膜・匍匐',
   origin:'浸水した医療棟の狭い区画に入る補修機。三つの柔軟な隔膜を順に縮め、硬い側面を壁に沿わせる。',
   colors:['#b3b9e4','#4b4b6b','#bdfbe2'], tissue:'creep',weapons:['隔膜パルス','短節締め','三隔膜圧搾']},
  {id:'hybrid-alar',name:'アラー・ベクター',rank:'機体',mobility:'二対翼・羽ばたき飛行',
   origin:'崩壊した救護棟へ薬剤を届ける運搬機。前翼で向きを変え、後翼の付け根をずらして失速を防ぐ。',
   colors:['#d7aac8','#52465f','#ffedaa'], tissue:'wing',weapons:['翼軸短射','前翼反転','四翼放圧']},
  {id:'hybrid-capsule',name:'パルス・カプセル',rank:'機体',mobility:'関節車輪・脈動懸架',
   origin:'壊れた廊下を越える培養槽搬送機。左右の車輪と胴を結ぶ生体緩衝材が振動を吸い、槽を水平に保つ。',
   colors:['#c9cba4','#495b51','#ffd0a1'], tissue:'capsule',weapons:['側弁短射','脈動急停止','全弁開放波']},
  {id:'hybrid-spiracle',name:'スパイラクル・スレッド',rank:'機体',mobility:'分節・側面牽引',
   origin:'狭い通気ダクトで気密を検査する六節機。節を反対向きに曲げて壁に張り付き、二つ先の節を引き寄せる。',
   colors:['#94c5d3','#405862','#f8c4b6'], tissue:'thread',weapons:['気門連射','湾曲牽引','六節締上げ']},
  {id:'hybrid-cilia',name:'シリア・スケーター',rank:'機体',mobility:'繊毛列・側方滑走',
   origin:'浸水した培養槽の壁を清掃する機体。腹の繊毛を波のように倒し、胴を横滑りさせる。',
   colors:['#a2d4cb','#3c585b','#ffdbac'],tissue:'cilia',weapons:['繊毛パルス','横流れ退避','八列排流波']},
  {id:'hybrid-cartilage',name:'カーティリッジ・フレーム',rank:'機体',mobility:'軟骨枠・四脚',
   origin:'床に段差のある病棟で担架を支えた機体。軟骨に似た枠をたわませ、四本の脚へ荷重を配る。',
   colors:['#d9b5bc','#5e4855','#d9f7a7'],tissue:'brace',weapons:['枠端押し','軟骨防壁','荷重反発撃']},
  {id:'hybrid-ligament',name:'リガメント・ギャフ',rank:'機体',mobility:'二足・伸縮腱索',
   origin:'崩れた搬送路で荷を取る補助機。金属脚で踏ん張り、片腕の腱索で離れた荷を回収する。',
   colors:['#b8bedc','#454866','#ffe49a'],tissue:'gaff',weapons:['腕端短打','腱索引寄せ','反動二段打ち']},
];

function myomerRun(unit,mode,t,p,c) {
  const stride=Math.sin(t*(mode===1?6.3:2.1));
  ctx.translate(mode===1?Math.sin(t*2)*45:mode===3?c*61:0,stride*4);
  hybridSac(-7,-15,26,19,-.25,unit);
  for(const side of [-1,1]){
    const s=side*stride*(mode===1?19:6);
    const knee=[side*21-s,15-(mode===3?c*12:0)];
    const foot=[side*29+s,50-Math.max(0,s)*.66];
    hybridJoint([side*10,-4],knee,unit,9);
    hybridJoint(knee,foot,unit,7);
    hybridSac(...foot,13,5,-side*.13,unit);
  }
  if(mode===2&&p>.37)hybridWave(47+p*128,24,12,unit,3);
  if(mode===3)hybridJoint([26,5],[66+c*28,44],unit,5);
  if(mode===4&&p>.37)for(let i=0;i<3;i++)hybridWave(47+(p-.37)*177-i*13,30+i*8,11+c*17,unit,3);
}

function septumCreep(unit,mode,t,p,c) {
  const pulse=t*(mode===1?6:2);
  ctx.translate(mode===1?Math.sin(t*2)*41:0,Math.sin(pulse)*3);
  for(let i=0;i<3;i++){
    const stretch=Math.sin(pulse-i*1.23);
    const x=(i-1)*(27+c*(mode===3?-10:8))+stretch*7;
    hybridSac(x,8-stretch*5,21-stretch*5,15+stretch*4,0,unit);
    hybridJoint([x-14,21],[x+14,21],unit,6);
    if(mode===4&&p>.39)hybridWave(58+(p-.39)*173-i*16,13,13+i*5,unit,2.8);
  }
  if(mode===2&&p>.37)hybridWave(49+p*133,5,12,unit);
  if(mode===3)hybridJoint([34,6],[104-c*21,11],unit,5);
}

function alarWing(unit,mode,t,p,c) {
  const flap=Math.sin(t*(mode===1?6.1:2.4));
  ctx.translate(mode===1?Math.sin(t*2)*52:mode===3?-c*51:0,flap*(mode===1?20:6));
  for(const side of [-1,1])for(let wing=0;wing<2;wing++){
    const root=[12-wing*24,side*5];
    const pivot=[10-wing*30,side*(20+flap*6+wing*8)];
    const tip=[-35-wing*19+c*(mode===3?26:0),side*(40+flap*12-wing*6)];
    plate([root,pivot,tip],unit.colors[1],unit.colors[0]);
    hybridJoint(root,pivot,unit,4);
    hybridJoint(pivot,tip,unit,3);
    if(mode===4&&p>.35)hybridWave(44+(p-.35)*174-wing*13,side*(21+wing*9),8+c*17,unit,2.8);
  }
  hybridSac(1,0,38,12,flap*.08,unit);
  if(mode===2&&p>.36)hybridWave(47+p*141,1,9,unit);
  if(mode===3)hybridWave(82+c*28,-22,11+c*13,unit);
}

function capsuleRide(unit,mode,t,p,c) {
  const bounce=Math.sin(t*(mode===1?5.6:2));
  ctx.translate(mode===1?Math.sin(t*2)*49:0,bounce*4);
  hybridSac(-6,-6,48,23+c*3,.02,unit);
  for(const side of [-1,1]){
    const x=side*34, y=31+side*bounce*7+(mode===3?c*10:0);
    hybridJoint([x*.8,10],[x,y],unit,9);
    hybridSac(x,y,12,12,t*(mode===1?5:1.5),unit);
    hybridJoint([x-7,y],[x+7,y],unit,3.5);
  }
  if(mode===2&&p>.36)hybridWave(56+p*130,8,10,unit);
  if(mode===3)hybridWave(59+c*27,33,10+c*14,unit,3);
  if(mode===4&&p>.35)for(const dy of [-23,0,23])hybridWave(61+(p-.35)*171,dy,14+c*13,unit,3);
}

function spiracleThread(unit,mode,t,p,c) {
  const rate=t*(mode===1?5.4:2.1);
  ctx.translate(mode===1?Math.sin(t*2)*42:0,Math.sin(t*2)*3);
  const points=Array.from({length:6},(_,i)=>[
    -62+i*(22+(mode===3?c*8:0)),
    Math.sin(rate-i*.74)*(mode===1?22:9)+Math.sin(i*1.2)*c*15,
  ]);
  for(const [i,point] of points.entries()){
    if(i)hybridJoint(points[i-1],point,unit,6);
    hybridSac(...point,15,11,.14*i,unit);
    if(mode===2&&p>.36+i*.05)hybridWave(point[0]+39+p*111,point[1],7,unit);
    if(mode===4&&p>.36)hybridWave(112+p*95-i*11,point[1],12+c*15,unit,2.6);
  }
  if(mode===3)hybridJoint(points[5],[165-c*52,16],unit,4);
}

function ciliaSkate(unit,mode,t,p,c) {
  const flow=t*(mode===1?6.8:2.4);
  ctx.translate(mode===1?Math.sin(t*2)*52:mode===3?-c*51:0,Math.sin(flow)*(mode===1?9:4));
  hybridSac(-7,-4,54,17,Math.sin(flow)*.09,unit);
  for(let i=0;i<8;i++){
    const x=i*12-49;
    const bend=Math.sin(flow-i*.86)*(mode===1?14:6)+c*8;
    hybridJoint([x,7],[x+bend,27+Math.abs(bend)*.35],unit,3.8);
    if(mode===4&&p>.35+i*.025)hybridWave(55+p*141-i*11,24+i*4,9+c*16,unit,2.5);
  }
  if(mode===2&&p>.37)hybridWave(52+p*132,5,10,unit);
  if(mode===3)hybridWave(63+c*29,31,8+c*18,unit,2.7);
}

function cartilageFrame(unit,mode,t,p,c) {
  const pace=t*(mode===1?5.8:2);
  ctx.translate(mode===1?Math.sin(t*2)*40:0,Math.sin(pace)*4);
  const y=-13+c*(mode===3?12:-9);
  hybridSac(-6,y,47,17,.07,unit);
  for(const [i,x] of [-40,-14,17,41].entries()){
    const step=Math.sin(pace+i*Math.PI)*(mode===1?17:5);
    const knee=[x+step,21];
    hybridJoint([x*.73,y+8],knee,unit,7);
    hybridJoint(knee,[x+step*.8,46-Math.max(0,step)*.6],unit,6);
  }
  if(mode===2&&p>.36)hybridWave(56+p*139,8,11,unit);
  if(mode===3)hybridSac(57,4,13,19+c*19,.11,unit);
  if(mode===4&&p>.36)for(let i=0;i<3;i++)hybridWave(55+(p-.36)*149-i*12,i*15,12+c*13,unit,3);
}

function ligamentGaff(unit,mode,t,p,c) {
  const stride=Math.sin(t*(mode===1?5.7:2.1));
  ctx.translate(mode===1?Math.sin(t*2)*42:0,stride*4);
  hybridSac(-18,-11,34,22,-.2,unit);
  for(const side of [-1,1]){
    const knee=[side*20+side*stride*10,26];
    hybridJoint([side*10,4],knee,unit,8);
    hybridJoint(knee,[knee[0]+side*12,49],unit,7);
  }
  const elbow=[21+c*24,-17-stride*7], tip=[47+c*41,8-c*10];
  hybridJoint([-8,-8],elbow,unit,8);
  hybridJoint(elbow,tip,unit,6);
  if(mode===2&&p>.37)hybridWave(tip[0]+(p-.37)*154,8,11,unit);
  if(mode===3)hybridJoint(tip,[171-c*59,19],unit,3.4);
  if(mode===4&&p>.36)for(const dy of [-13,17])hybridWave(tip[0]+(p-.36)*120,dy,10+c*13,unit,3.1);
}

function drawHybridService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={run:myomerRun,creep:septumCreep,wing:alarWing,capsule:capsuleRide,thread:spiracleThread,cilia:ciliaSkate,brace:cartilageFrame,gaff:ligamentGaff};
  render[unit.tissue](unit,mode,t,p,c);
  ctx.restore();
}
