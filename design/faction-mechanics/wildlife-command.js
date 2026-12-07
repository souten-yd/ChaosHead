'use strict';

const wildlifeCommand=[
  {id:'wildlife-cragcrab',name:'岩棚ガニ',rank:'中ボス',mobility:'八脚・横歩き',
   origin:'干満で露出する岩棚を渡る大型甲殻種。後脚で岩を挟み、前脚が浮いても甲羅を水平に保つ。',
   colors:['#d0ab91','#684b48','#ffe3b5'], megafauna:'crab',weapons:['鋏の横払い','殻を伏せる','両鋏すくい上げ']},
  {id:'wildlife-tidemaw',name:'潮口エイ',rank:'中ボス',mobility:'水膜遊泳・反転',
   origin:'海峡の潮が反転する境目を回遊する種。胸びれの角度で回頭し、口の下を通る流れを一気に押し返す。',
   colors:['#9cc9d3','#385365','#d7f9ad'], megafauna:'ray',weapons:['潮膜短打','逆潮返し','胸びれ潮圧']},
  {id:'wildlife-ridge',name:'稜甲ムカデ',rank:'中ボス',mobility:'多脚・尾巻き',
   origin:'岩の割れ目を埋めるほど長い節足種。前節と後節で同じ足場を挟み、胴を巻いて障害物の上へ登る。',
   colors:['#c3b584','#60513e','#f9dca7'], megafauna:'ridge',weapons:['大顎払い','尾巻き拘束','連節打ち']},
  {id:'wildlife-longjaw',name:'地鳴りの大竜',rank:'大ボス',mobility:'長胴・四肢と腹節',
   origin:'雨季の岩盤を移動する長胴種。前肢で体を固定してから腹節を送り、尾が地面を打つと振動が前方へ抜ける。',
   colors:['#b7b2cc','#4f485b','#ffe2a6'], megafauna:'dragon',weapons:['大顎衝突','尾の反向薙ぎ','腹節送り・地響き']},
  {id:'wildlife-saltback',name:'塩棚オオトカゲ',rank:'中ボス',mobility:'四肢・尾の支点移動',
   origin:'風で削れた塩棚に住む大型種。尾を裂け目へ差し込み、前肢を伸ばして隣の棚へ渡る。',
   colors:['#c7b790','#60564b','#f6ce9c'],megafauna:'saltback',weapons:['爪先払い','尾掛け引き','塩棚崩し']},
  {id:'wildlife-cloudmanta',name:'雲間の大マンタ',rank:'大ボス',mobility:'二重膜翼・反転滑空',
   origin:'温かい上昇気流が集まる盆地を巡る巨体。内翼を折って降下し、外翼を広げて気流の縁から浮き直す。',
   colors:['#aabdda','#43506c','#d5f8c1'],megafauna:'cloudmanta',weapons:['膜翼順打ち','裏風反転','二重膜・谷風返し']},
  {id:'wildlife-bell-snail',name:'鐘殻マイマイ',rank:'中ボス',mobility:'吸着腹足・振り子殻',
   origin:'柱状岩の下面を渡る巨貝。腹足で岩に吸い付き、重い殻を振って体を次の岩へ運ぶ。',
   colors:['#d0a77a','#604859','#e6f2b6'],megafauna:'bell',weapons:['触角鞭','吸着引き寄せ','鐘殻振り下ろし']},
  {id:'wildlife-gorge-colony',name:'峡谷を渡る樹冠群体',rank:'大ボス',mobility:'六本の根脚・枝冠の荷重移動',
   origin:'谷の両岸へ根を張る菌類の群体。根脚を順に抜いて進み、枝冠が揺れるのと逆向きに次の根を下ろす。',
   colors:['#b4c58a','#45545a','#ffd0c0'],megafauna:'colony',weapons:['根端打ち','根堤展開','樹冠落とし・六根破砕']},
];

function wildBossCrab(unit,mode,t,p,c,battle=false) {
  const gait=t*(mode===1?6.6:2);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*52):0,Math.sin(gait)*3+c*(mode===3?11:0));
  for(const side of [-1,1])for(let i=0;i<4;i++){
    const x=-42+i*22;
    const step=Math.sin(gait+i*1.1+side)*(mode===1?17:5);
    wildlifeStroke(unit,[x,side*11],[x+step-11,side*30],[x+step,side*(42-c*7)],4.6);
  }
  wildlifeOval(unit,-9,0,52,29,0);
  for(const side of [-1,1]){
    const elbow=[42+c*10,side*29], tip=[76+c*21,side*(21-c*13)];
    wildlifeStroke(unit,[23,side*13],elbow,tip,6);
    wildlifeOval(unit,...tip,16,8,side*.23);
    if(mode===4&&p>.36)wildlifePulse(unit,tip[0]+37+(p-.36)*102,side*17,10+c*19,3);
  }
  if(mode===2&&!battle&&p>.36)wildlifePulse(unit,81+p*110,3,13,2.6);
  if(mode===3)wildlifeOval(unit,40,0,24,22+c*9,0);
}

function wildBossRay(unit,mode,t,p,c) {
  const wave=Math.sin(t*(mode===1?4.7:2.4));
  ctx.translate(mode===1?Math.sin(t*2)*51:mode===3?-c*53:0,wave*(mode===1?19:7));
  ctx.rotate(wave*.13+(mode===3?c*.39:0));
  for(const side of [-1,1]){
    const tip=[-43+c*15,side*(53+wave*12)];
    plate([[6,0],[32,side*20],tip,[-49,side*13]],unit.colors[1],unit.colors[0]);
    wildlifeStroke(unit,[12,side*4],[-9,side*27],tip,2.8);
    if(mode===4&&p>.36)wildlifePulse(unit,53+(p-.36)*177,side*28,14+c*28,3.4);
  }
  wildlifeOval(unit,0,0,44,14,0);
  wildlifeStroke(unit,[-37,0],[-67,wave*13],[-83,wave*24],5);
  if(mode===2&&p>.37)wildlifePulse(unit,45+p*154,0,11,2.5);
  if(mode===3)wildlifePulse(unit,56+c*39,-12,13+c*21,3);
}

function wildBossRidge(unit,mode,t,p,c) {
  const phase=t*(mode===1?7.1:2.3);
  ctx.translate(mode===1?Math.sin(t*2)*39:0,Math.sin(phase)*3);
  const chain=[];
  for(let i=0;i<8;i++){
    const tail=1-i/7;
    const x=-67+i*18+(mode===3?c*tail*67:0);
    const y=Math.sin(phase-i*.71)*(mode===1?17:7)+(mode===3?c*tail*tail*47:0);
    chain.push([x,y]);
    for(const side of [-1,1]) wildlifeStroke(unit,[x,y],[x-6,y+side*12],[x+6,y+side*(18+3*Math.sin(phase+i))],3);
    wildlifeOval(unit,x,y,17,10+i*.65,Math.sin(phase-i)*.2);
    if(mode===4&&p>.36+i*.034)wildlifePulse(unit,61+p*146-i*11,y,10+c*14,2.5);
  }
  if(mode===2&&p>.38)wildlifePulse(unit,73+p*113,0,15,2.5);
  if(mode===3)wildlifeStroke(unit,chain[0],[106,31],[145-c*54,1],5);
}

function wildBossDragon(unit,mode,t,p,c,battle=false) {
  const run=t*(mode===1?5.4:1.9);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*33):0,Math.sin(run)*5);
  for(let i=0;i<7;i++){
    const x=-98+i*24, y=Math.sin(run-i*.68)*(mode===1?19:8)+(mode===3?(6-i)*c*5:0);
    wildlifeOval(unit,x,y,28,17+i*1.2,-.13+Math.sin(run-i)*.2);
    if(i===2||i===5)for(const side of [-1,1]){
      const lift=Math.sin(run+side*i)*(mode===1?15:5);
      wildlifeStroke(unit,[x,y+side*7],[x+lift,side*29],[x+lift+side*8,side*43],8);
    }
    if(mode===4&&p>.36+i*.037)wildlifePulse(unit,65+p*154-i*13,8+(i-3)*6,13+c*20,3);
  }
  wildlifeOval(unit,65+c*(battle?39:14),3,23,16,.06);
  if(mode===2&&!battle&&p>.38)wildlifePulse(unit,80+p*121,6,16,3);
  if(mode===3)wildlifeStroke(unit,[-88,3],[-33,c*73],[72+c*32,26],7);
}

function wildBossSaltback(unit,mode,t,p,c) {
  const gait=t*(mode===1?6.1:2);
  ctx.translate(mode===1?Math.sin(t*2)*42:0,Math.sin(gait)*4);
  for(const [i,x] of [-39,-18,24,43].entries()){
    const stride=Math.sin(gait+i*Math.PI)*(mode===1?19:6);
    wildlifeStroke(unit,[x,1],[x+stride-8,25],[x+stride,49-Math.max(0,stride)*.52],7);
  }
  wildlifeOval(unit,-6,0,53,20,.07);
  wildlifeOval(unit,49,-4,19,13,-.16);
  wildlifeStroke(unit,[-52,8],[-81,15+c*29],[-102+c*28,11],9);
  if(mode===2&&p>.37)wildlifePulse(unit,64+p*138,6,10,2.6);
  if(mode===3)wildlifeStroke(unit,[-65,11],[-7,59],[151-c*56,28],5);
  if(mode===4&&p>.36)for(let i=0;i<4;i++)wildlifeOval(unit,62+(p-.36)*171-i*14,40-i*7,7+i,6,p*3+i);
}

function wildBossCloudmanta(unit,mode,t,p,c,battle=false) {
  const flap=Math.sin(t*(mode===1?4.6:2.1));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*43):mode===3?-c*52:0,flap*(mode===1?22:6)+(mode===3?c*14:0));
  ctx.rotate(flap*.09+(mode===3?c*.49:0));
  for(const side of [-1,1]){
    const root=[12,side*5];
    const elbow=[-14,side*(36+flap*8-c*12)];
    const tip=[-66+c*16,side*(58+flap*7)];
    plate([root,elbow,tip,[-52,side*13]],unit.colors[1],unit.colors[0]);
    wildlifeStroke(unit,root,elbow,tip,3.4);
    wildlifeStroke(unit,[-22,side*8],[-42,side*31],[-57,side*(43+flap*5)],2.2);
    if(mode===2&&!battle&&p>.4+side*.06)wildlifePulse(unit,54+p*143,side*26,10,2.5);
    if(mode===4&&p>.37)wildlifePulse(unit,60+(p-.37)*167,side*22,15+c*24,3.4);
  }
  wildlifeOval(unit,2,0,50,16,.02);
  if(mode===3)wildlifePulse(unit,51+c*28,23,11+c*20,2.7);
}

function wildBossBell(unit,mode,t,p,c) {
  const swing=Math.sin(t*(mode===1?4.8:1.8));
  ctx.translate(mode===1?Math.sin(t*2)*38:0,swing*4);
  const foot=43+swing*12+c*(mode===3?42:9);
  wildlifeStroke(unit,[-60,26],[-4,31+swing*8],[foot,22],16);
  wildlifeOval(unit,foot,20,16,11,-.2);
  ctx.save();
  ctx.translate(-18,0);
  ctx.rotate(swing*(mode===1?.55:.18)+c*(mode===4?1.4:.12));
  wildlifeOval(unit,-11,-23,33,35,.35);
  wildlifeOval(unit,-11,-27,18,19,.2);
  wildlifeOval(unit,-9,-27,8,10,.2);
  ctx.restore();
  for(const side of [-1,1]){
    const tip=[foot+23+c*14,-5+side*11];
    wildlifeStroke(unit,[foot,17],[foot+5,-1],tip,3);
    if(mode===2&&p>.37)wildlifeStroke(unit,tip,[96+p*60,side*18],[111+p*74,side*8],2.7);
  }
  if(mode===3)wildlifeStroke(unit,[foot,22],[106,32],[156-c*37,31],5);
  if(mode===4&&p>.44)for(let i=0;i<3;i++)wildlifePulse(unit,51+p*141-i*17,40,9+c*20,3);
}

function wildBossColony(unit,mode,t,p,c,battle=false) {
  const stride=t*(mode===1?4.6:1.5);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*40):0,8);
  for(let i=0;i<6;i++){
    const x=(i-2.5)*19;
    const lift=Math.max(0,Math.sin(stride-i*.95));
    const foot=[x+lift*19+c*(mode===3||battle&&mode===2?i*12:0),46-lift*(mode===1?24:8)];
    wildlifeStroke(unit,[x*.55,-12],[x-9,20],foot,7);
    if(mode===2&&!battle&&p>.36+i*.045)wildlifePulse(unit,foot[0]+58+p*96,foot[1],10,2.4);
  }
  wildlifeOval(unit,-6,-13,32,19,.04);
  const fall=mode===4?Math.max(0,p-.46)*2:0;
  for(let i=0;i<4;i++){
    const fan=(i-1.5)*24;
    const tip=[fan+Math.sin(stride+i)*8+fall*91,-52+Math.abs(fan)*.26+fall*66];
    wildlifeStroke(unit,[0,-14],[fan*.6,-30],tip,5);
    wildlifeOval(unit,...tip,15,11,fan*.01);
    if(mode===4&&p>.53)wildlifePulse(unit,tip[0]+67+p*73,39,10+fall*18,3);
  }
  if(mode===3)wildlifeStroke(unit,[38,39],[77+c*22,21],[122+c*19,40],5);
}

function drawWildlifeCommand(unit,mode,t){
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3,c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={crab:wildBossCrab,ray:wildBossRay,ridge:wildBossRidge,dragon:wildBossDragon,saltback:wildBossSaltback,cloudmanta:wildBossCloudmanta,bell:wildBossBell,colony:wildBossColony};
  render[unit.megafauna](unit,mode,t,p,c);
  ctx.restore();
}
