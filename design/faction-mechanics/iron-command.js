'use strict';

const ironCommand=[
  {id:'iron-truss',name:'トラス・ジャック',rank:'中ボス',mobility:'伸縮ブーム・支持脚',
   origin:'架橋用の鋼桁を谷の向こうへ送る機体。左右の支持脚で荷重を受け、ブームを三段伸ばして荷を置く。',
   colors:['#d0c49f','#565144','#f4ac62'], mill:'truss',weapons:['ブーム短射','鋼桁引き戻し','三段押出し']},
  {id:'iron-shear',name:'シアー・ツイン',rank:'中ボス',mobility:'双腕・分割履帯',
   origin:'工場の廃車台を一端ずつ切断する解体機。二本の腕が上下から入り、履帯を別方向に回して切断面に沿う。',
   colors:['#cbb5bc','#55414e','#f5d288'], mill:'shear',weapons:['上刃振り下ろし','双刃はさみ','逆刃解体']},
  {id:'iron-bogie',name:'ボギー・ハンマー',rank:'中ボス',mobility:'六輪・旋回打撃',
   origin:'鋳造所の鍛造槌を載せた台車。三組の車輪が別々に傾き、反動を受ける前に先頭の輪を地面へ沈める。',
   colors:['#9fbbb8','#3d5555','#fcd9ac'], mill:'hammer',weapons:['槌面払い','前輪沈み込み','反動三連打']},
  {id:'iron-converter',name:'コンバーター・マスト',rank:'大ボス',mobility:'固定脚・傾動炉',
   origin:'溶鋼を鋳型へ送る傾動炉を転用した移動要塞。四脚を固定してから炉の荷重を軸受に移し、大きな開口を前へ倒す。',
   colors:['#aab4d4','#3e4561','#ff8871'], mill:'converter',weapons:['炉口順射','四脚固定防壁','傾動炉・全量放出']},
  {id:'iron-gantry',name:'ガントリー・シフト',rank:'中ボス',mobility:'門型台車・横行吊り腕',
   origin:'鋳型の上をまたぐ門型クレーン。左右の台車を別々に送り、中央の吊り腕を横へ移して荷の揺れを抑える。',
   colors:['#bfc8b2','#4b594f','#ffd283'],mill:'gantry',weapons:['吊り腕短射','横行吊り戻し','門桁・落とし打ち']},
  {id:'iron-rollingmill',name:'ローリングミル・フォート',rank:'大ボス',mobility:'三連圧延台・荷重送り',
   origin:'板材を延ばす三連の圧延設備。前台を留めて中台を詰め、後台を引き寄せて移動する。',
   colors:['#9db9cb','#424d65','#ffc48e'],mill:'rollingmill',weapons:['圧延口順射','逆転巻き込み','三連圧延・押出し波']},
  {id:'iron-indexer',name:'ファーネス・インデクサー',rank:'中ボス',mobility:'旋回整備台・二列独立履帯',
   origin:'炉の部品を交換する整備台。左右の履帯で位置を合わせ、回転台に載せた工具を選んで前に出す。',
   colors:['#c0b39e','#564a43','#ffdc99'],mill:'indexer',weapons:['工具口短射','回転台踏込み','三工具順打ち']},
  {id:'iron-straddle',name:'ストラドル・キャリア',rank:'大ボス',mobility:'四輪式門脚・昇降桁',
   origin:'重量物をまたいで持ち上げる搬送設備。四隅の車輪を個別に向け、昇降桁だけを下げて荷の高さに合わせる。',
   colors:['#a8bdc8','#415060','#ffc280'],mill:'straddle',weapons:['門脚順射','昇降桁防壁','重量桁・四点落とし']},
];

function commandTruss(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?4.7:1.8));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*42):0,stride*3);
  ironTrack(-12,27,107,t*(mode===1?58:9),unit);
  serviceIronBlock(unit,-19,6,82,26);
  for(const side of [-1,1]){
    const x=side*(38+c*14);
    ironPiston(side*26,5,x-side*26,38,unit);
    serviceIronBlock(unit,x,45,26,8);
  }
  const lift=mode===3?-c*16:stride*5;
  let tip=[-10,-10];
  for(let i=0;i<3;i++){
    const extension=25+(mode>=2?c*(mode===4?15:6):0);
    tip=ironPiston(...tip,extension,-8+lift*.36,unit);
  }
  if(mode===2&&p>.37)ironFlash(tip[0]+(p-.37)*134,tip[1],19,4,unit);
  if(mode===3){
    const x=148-c*52;
    ironPiston(...tip,x-tip[0],25-tip[1],unit);
    serviceIronBlock(unit,x,28,21,14);
  }
  if(mode===4&&p>.36)for(let i=0;i<3;i++)ironFlash(tip[0]+(p-.36)*113-i*13,tip[1]+i*8,18+i*6,5,unit);
}

function commandShear(unit,mode,t,p,c,battle=false) {
  const sway=Math.sin(t*(mode===1?4.4:2));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*45):0,sway*3);
  ironTrack(-29,27,58,t*(mode===1?47:6),unit);
  ironTrack(31,28,57,t*(mode===1?32:4),unit);
  serviceIronBlock(unit,-13,7,82,28);
  for(const side of [-1,1]) {
    const close=mode===2?(side<0?c*28:0):mode>=3?c*(mode===4?37:24):0;
    const joint=ironPiston(6,side*14,30+c*13,side*(38-close),unit);
    const tip=ironPiston(...joint,34+c*20,side*(-16-close*.33),unit);
    serviceIronBlock(unit,...tip,34,9,side*(-.46+c*.19));
    if(mode===4&&p>.38)ironFlash(tip[0]+16+(p-.38)*112,tip[1],23,7,unit);
  }
  if(mode===3)serviceIronBlock(unit,118-c*22,10,18,18,c*.3);
  if(mode===2&&p>.41)ironFlash(96+(p-.41)*132,13,16,5,unit);
}

function commandBogie(unit,mode,t,p,c,battle=false) {
  const step=Math.sin(t*(mode===1?6:2.2));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*54):mode===3?c*44:0,step*4);
  serviceIronBlock(unit,0,9,112,24,step*.08);
  for(const [i,x] of [-36,0,36].entries()) {
    const load=(mode===3&&i===2?c*13:0)+step*(i-1)*5;
    ironPiston(x,12,5*step,22+load,unit);
    serviceIronCog(unit,x+5*step,34+load,12,t*(mode===1?6:1.8));
    ctx.globalAlpha=.58;
    serviceIronCog(unit,x-8+5*step,30+load,10,t*(mode===1?6:1.8));
    ctx.globalAlpha=1;
  }
  const joint=ironPiston(-9,-3,32,-28+c*(mode===4?37:25),unit);
  const tip=ironPiston(...joint,44+c*19,18+c*(mode===4?19:5),unit);
  serviceIronBlock(unit,...tip,39,16,-.39+c*.65);
  if(mode===2&&p>.37)ironFlash(tip[0]+19+p*94,tip[1],23,5,unit);
  if(mode===3)ironFlash(50+27*c,48,15,3,unit);
  if(mode===4&&p>.37)for(let i=0;i<3;i++)ironFlash(91+(p-.37)*139-i*19,35+i*11,26,6,unit);
}

function commandConverter(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?4.7:1.6));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*34):0,stride*3);
  for(const [i,x] of [-54,-19,18,53].entries()){
    const drive=stride*(i%2?1:-1);
    const y=47+(mode>=3?c*11:mode===1?-Math.max(0,drive)*16:0);
    const knee=ironPiston(x*.69,5,x*.31+drive*12,23,unit);
    ironPiston(...knee,drive*13,y-knee[1],unit);
    serviceIronBlock(unit,knee[0]+drive*13,y,28+c*6,9);
  }
  serviceIronBlock(unit,-15,1,97,21);
  ctx.save();
  ctx.translate(6,-19);
  ctx.rotate((mode===4?c*.81:mode===3?-c*.25:0)+stride*.09);
  serviceIronBlock(unit,-9,-13,87,29);
  serviceIronCog(unit,-18,-2,19,-stride*.23-c);
  serviceIronBlock(unit,27,-13,38,16);
  if(mode===4&&p>.38)ironFlash(41,-13,92+(p-.38)*120,10+c*11,unit);
  ctx.restore();
  if(mode===2&&p>.38)for(let i=0;i<3;i++)ironFlash(61+p*143-i*17,-12+i*13,15,4,unit);
  if(mode===3)for(const y of [-26,9,39])serviceIronBlock(unit,74+c*16,y,10,30,c*.17);
}

function commandGantry(unit,mode,t,p,c,battle=false) {
  const traverse=Math.sin(t*(mode===1?4.8:2.1));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*39):0,traverse*3);
  for(const side of [-1,1]){
    const foot=side*46+side*traverse*(mode===1?12:4);
    ironTrack(foot,38,40,t*(mode===1?49:7)+side,unit);
    ironPiston(foot,25,-side*9,-57,unit);
  }
  serviceIronBlock(unit,0,-32,110,13);
  const x=traverse*19+c*29, y=mode===4?c*55-19:5-c*14;
  ironPiston(x,-31,0,y+31,unit);
  serviceIronBlock(unit,x,y,25,18,.1*traverse);
  if(mode===2&&p>.37)ironFlash(x+24+p*136,y,19,4,unit);
  if(mode===3)ironPiston(x,y,155-c*56-x,24-y,unit);
  if(mode===4&&p>.36)for(let i=0;i<3;i++)ironFlash(65+(p-.36)*154-i*12,31+i*9,24,6,unit);
}

function commandRollingMill(unit,mode,t,p,c,battle=false) {
  const feed=t*(mode===1?5:2);
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*34):0,Math.sin(feed)*4);
  for(let i=0;i<3;i++){
    const offset=Math.sin(feed-i*1.62)*(mode===1?15:5);
    const x=(i-1)*(49+c*12)+offset, y=Math.sin(feed-i)*4;
    ironTrack(x,y+28,44,t*(mode===1?47:7)+i,unit);
    serviceIronBlock(unit,x,y+10,47,19);
    serviceIronCog(unit,x-6,y-12,14,t*(mode===3?-5:2));
    serviceIronCog(unit,x+11,y+3+c*9,10,-t*(mode===3?-5:2));
    if(i<2)ironPiston(x+18,y+11,19+c*9,3,unit);
    if(mode===2&&p>.36+i*.07)ironFlash(64+p*138-i*12,y-13+i*15,18,4,unit);
    if(mode===4&&p>.35)ironFlash(70+(p-.35)*162-i*14,-12+i*18,26+c*14,6,unit);
  }
  if(mode===3)ironPiston(65,12,95-c*57,11,unit);
}

function commandIndexer(unit,mode,t,p,c,battle=false) {
  const swing=Math.sin(t*(mode===1?4.8:2));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*46):mode===3?c*51:0,swing*4);
  ironTrack(-30,29,51,t*(mode===1?46:7),unit);
  ironTrack(29,29,49,t*(mode===1?35:6),unit);
  serviceIronBlock(unit,-7,8,103,24);
  const turn=t*(mode===1?4:2.3)+c*.67;
  serviceIronCog(unit,-4,-14,24,turn);
  for(let i=0;i<3;i++){
    const a=turn+i*tau/3;
    const tip=ironPiston(-4,-14,Math.cos(a)*(39+c*16),Math.sin(a)*(24+c*8),unit);
    if(mode===4&&p>.35+i*.065)ironFlash(66+p*140-i*13,tip[1],23,6,unit);
  }
  if(mode===2&&p>.37)ironFlash(58+p*133,-14,16,4,unit);
  if(mode===3)ironFlash(-48-c*24,31,19,4,unit);
}

function commandStraddle(unit,mode,t,p,c,battle=false) {
  const pace=t*(mode===1?5.1:1.9);
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*35):0,Math.sin(pace)*4);
  for(const [i,x] of [-53,-27,26,53].entries()){
    const turn=Math.sin(pace+i*Math.PI*.5);
    const y=37+turn*(mode===1?9:4);
    const foot=x+turn*(mode===1?11:4);
    ironPiston(x*.77,-25,foot-x*.77,y+25,unit);
    serviceIronCog(unit,foot,y,13,t*(mode===1?6:2)+i);
    if(mode===2&&p>.35+i*.065)ironFlash(63+p*128-i*11,y-4,16,4,unit);
    if(mode===4&&p>.35+i*.05)ironFlash(68+(p-.35)*156-i*15,y,25,6,unit);
  }
  serviceIronBlock(unit,0,-32,116,17);
  const barY=-20+c*(mode===4?60:mode===3?24:7);
  for(const x of [-30,30])ironPiston(x,-27,0,barY+27,unit);
  serviceIronBlock(unit,0,barY,81+c*12,14,mode===3?c*.4:0);
  if(mode===3)serviceIronBlock(unit,60,5,12,33+c*40);
}

function drawIronCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,152);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={truss:commandTruss,shear:commandShear,hammer:commandBogie,converter:commandConverter,gantry:commandGantry,rollingmill:commandRollingMill,indexer:commandIndexer,straddle:commandStraddle};
  render[unit.mill](unit,mode,t,p,c);
  ctx.restore();
}
