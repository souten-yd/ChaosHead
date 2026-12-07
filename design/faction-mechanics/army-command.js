'use strict';

const armyCommand=[
  {id:'army-bulkhead',name:'バルクヘッド',rank:'中ボス',mobility:'四脚・遮断扉',
   origin:'地下連絡路を閉じる移動隔壁。四脚を開いて伏せ、左右の扉を中央へ引き込む。',
   colors:['#b5becf','#414a60','#ffd190'], blockade:'doors',weapons:['扉間短射','遮断扉閉鎖','四脚・区画圧縮']},
  {id:'army-echelon',name:'エシュロン・コンボイ',rank:'中ボス',mobility:'三連履帯・斜行',
   origin:'監視線に沿って車列の間隔を保つ護送機。三車体が別々に旋回し、射撃時に斜めの列を作る。',
   colors:['#bea5a8','#55424b','#bce8e4'], blockade:'column',weapons:['先頭車短射','後車牽引','三列斜交射']},
  {id:'army-anchor',name:'アンカー・ハウンド',rank:'中ボス',mobility:'多脚・独立係留',
   origin:'旧軍の浮桟橋を係留した六脚機。中脚を支点にして前脚を送り、二本の索で反動を分ける。',
   colors:['#b8bba4','#525947','#ffb98f'], blockade:'anchors',weapons:['係留口短射','双索引き戻し','六脚締め返し']},
  {id:'army-citadel',name:'パリメーター・シタデル',rank:'大ボス',mobility:'装甲環・分割移動',
   origin:'物資倉庫を囲う八枚の可動壁をまとめた司令機。壁の一部を開き、内側の指揮車だけを次の区画へ送る。',
   colors:['#c6b8d9','#493e60','#ffd87e'], blockade:'citadel',weapons:['装甲環順射','環壁閉止','全周封鎖・隔壁一斉射']},
  {id:'army-pincer',name:'ピンサー・コルドン',rank:'中ボス',mobility:'四脚・対向盾',
   origin:'二つの車路を一つへ絞る検問機。四脚で立ち位置を変え、左右の盾を斜めに寄せて進路を閉じる。',
   colors:['#bfb0bf','#544454','#ffd896'],blockade:'pincer',weapons:['盾間短射','対向盾閉鎖','両翼挟撃']},
  {id:'army-redoubt',name:'レダウト・カラム',rank:'大ボス',mobility:'伸縮砲座・分割履帯',
   origin:'封鎖線を移設する移動砲台。前後の履帯を交互に固定し、車体から三つの砲座を順に押し出す。',
   colors:['#abbdd4','#3f4b5f','#ffba94'],blockade:'redoubt',weapons:['三座順射','砲座引込防壁','封鎖線・三段掃射']},
];

function blockadeDoors(unit,mode,t,p,c,battle=false) {
  const step=Math.sin(t*(mode===1?5.4:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*43):0,step*4+(mode===3?c*10:0));
  for(const [i,x] of [-42,-16,16,42].entries()){
    const gait=step*(i%2?1:-1);
    const foot=[x+gait*(mode===1?16:6),47-Math.max(0,gait)*(mode===1?13:3)];
    humanRod(unit,x*.8,7,...foot,11);
    humanPanel(unit,...foot,24,9);
  }
  humanPanel(unit,-12,1,77,32);
  for(const side of [-1,1]){
    const y=side*(mode===3?29-c*22:24+c*12);
    humanRod(unit,15,side*8,50,y,7);
    humanPanel(unit,51,y,19,36,side*(.27+c*.48));
    if(mode===4&&p>.38)humanRod(unit,51,y,155+p*53,side*(27-c*15),4);
  }
  if(mode===2&&p>.37)humanBurst(unit,62+p*129,0,18,4);
}

function blockadeColumn(unit,mode,t,p,c,battle=false) {
  const turn=Math.sin(t*(mode===1?4.7:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*42):0,turn*4);
  for(let i=-1;i<=1;i++){
    const x=i*52,y=i*(turn*13+c*(mode===4?23:10));
    ctx.save();
    ctx.translate(x,y);
    ctx.rotate(i*turn*.18+c*i*.34);
    ironTrack(0,16,45,t*(mode===1?36:6)+i,unit);
    humanPanel(unit,0,0,44,25);
    ctx.restore();
    if(mode===2&&p>.42+i*.06)humanBurst(unit,x+24+p*135,y,16,4);
    if(mode===4&&p>.36)humanRod(unit,x,y,147+p*56,i*29,3.5);
  }
  if(mode===3)humanRod(unit,58,7,175-c*65,27,4);
}

function blockadeAnchors(unit,mode,t,p,c,battle=false) {
  const walk=t*(mode===1?5.8:2.2);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*43):0,Math.sin(walk)*4);
  for(let i=0;i<6;i++){
    const x=i*16-40;
    const stride=Math.sin(walk+i*Math.PI)*(mode===1?15:5);
    humanRod(unit,x,9,x+stride,48-Math.max(0,stride)*.7,7.5);
    humanPanel(unit,x+stride,47-Math.max(0,stride)*.7,17,7);
  }
  humanPanel(unit,-9,0,93,29);
  for(const side of [-1,1]){
    const port=[41,side*15];
    humanPanel(unit,...port,23,12,c*.2*side);
    if(mode===3)humanRod(unit,...port,164-c*56,side*23,3.5);
    if(mode===4&&p>.35)humanRod(unit,...port,163+p*41,side*(27-c*18),4);
  }
  if(mode===2&&p>.37)humanBurst(unit,54+p*136,3,18,4);
}

function blockadeCitadel(unit,mode,t,p,c,battle=false) {
  const roll=t*(mode===1?2.5:1.3);
  ctx.translate(mode===1?(battle?0:Math.sin(t*1.8)*39):0,Math.sin(roll)*5);
  for(let i=0;i<8;i++){
    const a=i*tau/8+roll*.35;
    const r=54+(mode===3?-c*22:mode===4?c*17:0);
    const x=Math.cos(a)*r,y=Math.sin(a)*r*.77;
    humanPanel(unit,x,y,34,14,a+Math.PI*.5);
    if(mode===2&&p>.35+i*.032)humanBurst(unit,x+21+p*113,y,15,4);
    if(mode===4&&p>.37)humanRod(unit,x,y,153+p*52,i%2?24:-24,3.4);
  }
  humanPanel(unit,mode===1?Math.sin(roll)*13:0,0,63,30);
  if(mode===3)humanPanel(unit,76,0,13,35+c*47,c*.16);
}

function blockadePincer(unit,mode,t,p,c,battle=false) {
  const gait=t*(mode===1?5.9:2.1);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*41):0,Math.sin(gait)*4);
  for(const [i,x] of [-40,-15,15,40].entries()){
    const step=Math.sin(gait+i*Math.PI)*(mode===1?16:5);
    const foot=[x+step,46-Math.max(0,step)*.58];
    humanRod(unit,x*.72,7,...foot,10);
    humanPanel(unit,...foot,23,8);
  }
  humanPanel(unit,-10,0,81,31);
  for(const side of [-1,1]){
    const y=side*(28-(mode===3?c*22:-c*9));
    const x=51+(mode===4?c*28:0);
    humanRod(unit,15,side*10,x,y,8);
    humanPanel(unit,x,y,31,14,side*(.58+c*.63));
    if(mode===4&&p>.35)humanRod(unit,x,y,152+p*54,side*(13-c*8),3.6);
  }
  if(mode===2&&p>.37)humanBurst(unit,57+p*133,0,17,4);
  if(mode===3)humanPanel(unit,68,0,12,24+c*43);
}

function blockadeRedoubt(unit,mode,t,p,c,battle=false) {
  const drive=t*(mode===1?5.1:1.9);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*33):0,Math.sin(drive)*4);
  for(const side of [-1,1]){
    const x=side*38+Math.sin(drive+side*Math.PI*.5)*(mode===1?14:4);
    ironTrack(x,29,55,t*(mode===1?45:6)+side,unit);
    humanPanel(unit,x,13,59,25);
  }
  humanPanel(unit,-14,-8,92,26);
  for(let i=0;i<3;i++){
    const y=(i-1)*22;
    const extension=mode===4?Math.max(0,Math.sin(p*Math.PI-i*.41))*34:mode===3?-c*14:0;
    const x=41+extension;
    humanRod(unit,2,y,x,y,8);
    humanPanel(unit,x,y,31,14);
    if(mode===2&&p>.35+i*.07)humanBurst(unit,x+16+p*128,y,17,5);
    if(mode===4&&p>.35+i*.06)humanRod(unit,x+14,y,155+p*56,y*1.45,3.8);
  }
  if(mode===3)humanPanel(unit,65,0,13,43+c*46,.16*c);
}

function drawArmyCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3,c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={doors:blockadeDoors,column:blockadeColumn,anchors:blockadeAnchors,citadel:blockadeCitadel,pincer:blockadePincer,redoubt:blockadeRedoubt};
  render[unit.blockade](unit,mode,t,p,c);
  ctx.restore();
}
