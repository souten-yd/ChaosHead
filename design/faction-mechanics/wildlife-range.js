'use strict';

const wildlifeRange=[
  {id:'wildlife-scree',name:'岩礫ヤモリ',rank:'原生種',mobility:'四肢吸着・壁登り',
   origin:'乾いた崖の石裏に住む四肢種。指を広げて壁面に吸着し、胴より先に尾を振って重心を移す。',
   colors:['#bcbd8e','#596452','#ffd8a2'], biome:'scree',weapons:['指爪払い','尾で引き倒す','崖返し']},
  {id:'wildlife-reed',name:'葦葉トビウオ',rank:'原生種',mobility:'跳水・膜ひれ滑空',
   origin:'湿地の葦の隙間を飛ぶ魚型種。尾で水面を打って飛び出し、広げた胸ひれで急旋回する。',
   colors:['#a5c8bb','#446054','#f5dfa7'], biome:'reed',weapons:['跳水弾','巻き波旋回','飛沫三連']},
  {id:'wildlife-mudhorn',name:'泥角ウシ',rank:'原生種',mobility:'趾広げ・湿地歩行',
   origin:'泥炭地を渡る四足種。幅広い趾で沈み込みを抑え、泥を角で掻き上げて視界を遮る。',
   colors:['#c3a58d','#665648','#ffd68f'], biome:'mud',weapons:['泥角突き','泥幕','四趾踏鳴らし']},
  {id:'wildlife-thermal-kite',name:'熱風トビ',rank:'原生種',mobility:'羽膜・上昇滑空',
   origin:'崩れた塔の上昇気流に乗る膜翼種。片翼を畳んで低く滑り、残った翼で体を立て直す。',
   colors:['#c3aac5','#554962','#e3f9b5'], biome:'kite',weapons:['翼膜はたき','巻翼急降下','気流叩き落とし']},
  {id:'wildlife-sandworm',name:'砂紐イモリ',rank:'原生種',mobility:'波状匍匐・潜砂',
   origin:'乾いた流砂に住む長胴種。背を左右にしならせ、前節を砂に潜らせて後節を引き寄せる。',
   colors:['#d6c196','#665c43','#f5d2b9'], biome:'sand',weapons:['顎先短打','潜砂引込み','砂柱せり上げ']},
  {id:'wildlife-shingle',name:'礫背ダンゴ',rank:'原生種',mobility:'甲殻転動・六脚',
   origin:'砂利浜で波を避ける甲殻種。危険を感じると脚を収納し、背の板で転がって潮だまりへ戻る。',
   colors:['#d4b798','#645344','#ffdcae'],biome:'shingle',weapons:['前脚打ち','殻の踏込み','礫巻き転撃']},
  {id:'wildlife-salt-hare',name:'塩原トビウサギ',rank:'原生種',mobility:'四肢跳躍・尾の制動',
   origin:'塩の地表を跳び越える小型種。後脚で蹴り出し、平たい尾を下げて着地時の姿勢を整える。',
   colors:['#c8c5a5','#636150','#fbe1af'],biome:'hare',weapons:['後脚払い','裂け目跳び','三段跳び蹴り']},
  {id:'wildlife-tidecup',name:'潮吸いヒル',rank:'原生種',mobility:'前後吸盤・伸縮移動',
   origin:'干潮の水路で岩を渡る軟体種。前の吸盤を付けて胴を縮め、後ろの吸盤を次の岩へ寄せる。',
   colors:['#a6c9b9','#405951','#f2d9a9'],biome:'sucker',weapons:['吸盤短打','吸着引き込み','全長絞り波']},
  {id:'wildlife-sail-polyp',name:'火口帆クラゲ',rank:'原生種',mobility:'浮嚢・触手操舵',
   origin:'火口の風に漂う群体。浮嚢の前後を絞って高度を変え、触手から放った胞子で進路上の獲物を追い込む。',
   colors:['#e3aeb4','#65506b','#f8e09a'],biome:'polyp',weapons:['胞子散布','浮嚢退避','熱胞子雲']},
  {id:'wildlife-ridge-mantis',name:'稜線カマキリ',rank:'原生種',mobility:'六脚・前肢ばね跳躍',
   origin:'尾根の岩肌で待ち伏せる節足種。後脚の腱で飛び出し、前脚の鎌を左右から閉じる。',
   colors:['#accc88','#455944','#f9be85'],biome:'mantis',weapons:['前鎌払い','腱跳び掛かり','交差鎌']},
  {id:'wildlife-bladder-ray',name:'硫泡エイ',rank:'原生種',mobility:'波打つ胸鰭・噴嚢加速',
   origin:'硫黄の浅瀬に棲む平たい魚。胸鰭を波打たせて底を這い、噴嚢を片側ずつ空にして進路を曲げる。',
   colors:['#a7bbdf','#404d6d','#e9eea2'],biome:'ray',weapons:['硫泡噴き','片鰭横滑り','扇状泡流']},
];

function rangeScree(unit,mode,t,p,c,battle=false) {
  const gait=t*(mode===1?6:2.1);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*47):mode===4?c*48:0,Math.sin(gait)*4);
  const reach=mode===2?c*24:0;
  for(const side of [-1,1])for(const x of [-32,22]){
    const step=Math.sin(gait+x*.05+side)*(mode===1?14:6);
    const foot=[x+step+(x>0?reach:0),side*(28+step*.28)];
    wildlifeStroke(unit,[x,side*5],[x-10,side*18],foot,4);
    for(const toe of [-1,0,1])wildlifeStroke(unit,foot,[foot[0]+toe*5,foot[1]+side*3],[foot[0]+toe*8,foot[1]+side*8],1.9);
  }
  wildlifeOval(unit,0,0,42,16,0);
  wildlifeOval(unit,39,-3,15,11,0);
  wildlifeStroke(unit,[-39,3],[-67,-18+c*31],[-86+c*27,19],6);
  if(mode===2&&p>.37&&!battle)wildlifePulse(unit,53+p*120,-4,10,2);
  if(mode===3)wildlifeStroke(unit,[-36,3],[21,51],[124-c*33,11],4);
  if(mode===4&&p>.36)wildlifePulse(unit,65+(p-.36)*143,19,12+c*29,3);
}

function rangeReed(unit,mode,t,p,c,battle=false) {
  const tail=Math.sin(t*(mode===1?5.1:2.1));
  const leap=mode===1?Math.max(0,tail):mode===3||battle&&mode===2?c:0;
  ctx.translate(mode===1&&!battle?Math.sin(t*2)*49:0,-leap*43+tail*6);
  wildlifeOval(unit,0,0,43,12,tail*.11);
  for(const side of [-1,1]){
    const tip=[-24+tail*13,side*(39+leap*11)];
    plate([[12,0],tip,[-35,side*11]],unit.colors[1],unit.colors[0]);
    wildlifeStroke(unit,[7,side*4],[-9,side*22],tip,2.5);
    if(mode===4&&p>.36)wildlifePulse(unit,57+(p-.36)*169,side*17,11+c*19,2.6);
  }
  wildlifeStroke(unit,[-38,0],[-57,tail*20],[-74,tail*27],6);
  if(mode===2&&p>.37&&!battle)wildlifePulse(unit,49+p*133,5,10,2);
  if(mode===3)wildlifePulse(unit,32+c*42,43,9+c*24,2.8);
}

function rangeMud(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?5.4:1.8));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*35):mode===2?c*35:0,stride*4);
  for(const [i,x] of [-46,-22,24,42].entries()){
    const s=stride*(i%2?1:-1)*(mode===1?17:6);
    wildlifeStroke(unit,[x,9],[x+s,26],[x+s*.7,49-Math.max(0,s)],9);
    wildlifeOval(unit,x+s*.7,48-Math.max(0,s),11,5,.05);
  }
  wildlifeOval(unit,-7,-5,50,27,-.05);
  wildlifeOval(unit,49,4,20,19,c*.16);
  wildlifeStroke(unit,[53,0],[67,-2],[73+c*21,-15],6);
  if(mode===3)for(let i=0;i<5;i++)wildlifeOval(unit,63+c*79+i*11,25-c*44+i*4,5+i,4,.22*i);
  if(mode===4&&p>.36)for(let i=0;i<4;i++)wildlifePulse(unit,49+(p-.36)*161-i*16,52,8+c*23,2.8);
}

function rangeKite(unit,mode,t,p,c,battle=false) {
  const flap=Math.sin(t*(mode===1?5.6:2.5));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*53):mode===3?c*52:0,flap*13+(mode===3?c*21:0));
  wildlifeOval(unit,5,0,31,14,-flap*.13);
  for(const side of [-1,1]){
    const fold=(mode===3||battle&&mode===2)&&side<0?c:0;
    const elbow=[-21+fold*18,side*(29+flap*9)];
    const tip=[-55+fold*43,side*(56+flap*8-fold*26)];
    plate([[4,0],elbow,tip,[-34,side*13]],unit.colors[1],unit.colors[0]);
    wildlifeStroke(unit,[4,0],elbow,tip,2.3);
    if(mode===4&&p>.38)wildlifePulse(unit,54+(p-.38)*163,side*21,13+c*22,3);
  }
  if(mode===2&&p>.36&&!battle)wildlifePulse(unit,43+p*148,9,10,2);
  if(mode===3)wildlifePulse(unit,58+c*21,30,11+c*19,2.6);
}

function rangeSand(unit,mode,t,p,c) {
  const pace=t*(mode===1?6:2.1);
  ctx.translate(mode===1?Math.sin(t*2)*43:0,Math.sin(pace)*2);
  for(let i=0;i<9;i++){
    const x=-69+i*16;
    const y=Math.sin(pace-i*.62)*(mode===1?17:8)+(mode===3?Math.max(0,i-4)*c*7:0);
    wildlifeOval(unit,x,y,18-i*.51,12-i*.29,.18*Math.cos(pace-i));
    if(mode===4&&p>.36+i*.035)wildlifePulse(unit,71+p*136-i*11,33,9+c*14,2);
  }
  if(mode===2&&p>.38)wildlifePulse(unit,65+p*120,-3,10,3);
  if(mode===3)wildlifeStroke(unit,[38,36],[93,41],[145-c*43,29],2.8);
}

function rangeShingle(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?6.2:2));
  const roll=mode>=3||battle&&mode===2?c:0;
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*46):roll*(mode===4?68:49),stride*3);
  ctx.save();
  ctx.rotate(roll*(mode===4?2.35:1.3));
  for(let i=0;i<6;i++){
    const x=(i-2.5)*(16-9*roll);
    wildlifeStroke(unit,[x,5],[x+stride*11,19],[x+stride*15,35-roll*22],4);
    wildlifeOval(unit,x,-9+Math.abs(i-2.5)*3,15,16+roll*8,i*.15-.36);
  }
  ctx.restore();
  if(mode===2&&p>.37&&!battle)wildlifePulse(unit,55+p*127,18,11,2.6);
  if(mode===3)wildlifePulse(unit,49,38,9+c*23,2.3);
  if(mode===4&&p>.36)for(let i=0;i<3;i++)wildlifePulse(unit,67+(p-.36)*147-i*17,28+i*8,11+c*13,2.6);
}

function rangeSaltHare(unit,mode,t,p,c,battle=false) {
  const jump=mode===1?Math.max(0,Math.sin(t*6.4)):mode===3||battle&&mode===2?c:0;
  const flex=Math.sin(t*2.7);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*44):mode===3?c*65:0,flex*4-jump*48);
  wildlifeOval(unit,-8,1,39,20,-jump*.31);
  wildlifeOval(unit,27,-15,15,13,-.27);
  wildlifeOval(unit,21,-30,6,12,-.43-flex*.16);
  wildlifeStroke(unit,[-40,9],[-58,18],[-72,14+jump*22],8);
  for(const side of [-1,1]) {
    const foot=[side*23+flex*6+c*14,45-jump*16];
    wildlifeStroke(unit,[side*15,10],[side*31,24],foot,6);
  }
  if(mode===2&&p>.38&&!battle)wildlifePulse(unit,43+p*121,22,12,2.5);
  if(mode===3)wildlifePulse(unit,59,47,8+jump*23,2.5);
  if(mode===4&&p>.36)for(let i=0;i<3;i++)wildlifePulse(unit,57+(p-.36)*165-i*15,22+i*10,12+c*16,2.8);
}

function rangeTidecup(unit,mode,t,p,c,battle=false) {
  const reach=Math.sin(t*(mode===1?5.7:2.1));
  ctx.translate(mode===1&&!battle?Math.sin(t*2)*40:0,Math.sin(t*2)*4);
  const front=[42+reach*11+c*43,-8+c*5];
  wildlifeStroke(unit,[-47,11],[-9,26-reach*12],front,14);
  wildlifeOval(unit,-48+reach*7,13,13,9,.19);
  wildlifeOval(unit,...front,14,10,-.31);
  if(mode===2&&p>.36&&!battle)wildlifePulse(unit,front[0]+p*128,2,11,2.5);
  if(mode===3)wildlifeStroke(unit,front,[104,28],[153-c*48,15],4);
  if(mode===4&&p>.35)for(const y of [-16,12,33])wildlifePulse(unit,58+(p-.35)*158,y,11+c*17,2.6);
}

function rangePolyp(unit,mode,t,p,c,battle=false) {
  const lift=Math.sin(t*(mode===1?3.8:1.7));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*48):mode===3?-c*55:0,-26+lift*12-c*13);
  for(let i=0;i<4;i++){
    const x=(i-1.5)*20;
    const drift=Math.sin(t*4+i);
    wildlifeStroke(unit,[x,4],[x+drift*11,26],[x+drift*(14+c*19),53+c*13],4);
    if(mode===4&&p>.36+i*.055)wildlifeOval(unit,58+p*120-i*16,18+i*12,9+c*11,6+c*7,drift);
  }
  wildlifeOval(unit,0,-9,43+c*10,22+lift*4-c*6,.17*lift);
  wildlifeOval(unit,37,-3,13,10,-.21);
  if(mode===2&&p>.37)for(const y of [-10,2,11]){
    wildlifeOval(unit,battle?43+p*17:49+p*(y+124),y,5,4,.3);
  }
  if(mode===3)wildlifePulse(unit,30+c*19,39,9+c*14,2);
}

function rangeMantis(unit,mode,t,p,c,battle=false) {
  const stride=t*(mode===1?6.5:2);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*44):mode===3?c*64:0,6-(mode===3?c*47:0));
  for(const [index,x] of [-43,-23,-3].entries()){
    const kick=Math.sin(stride+index*1.75)*(mode===1?15:6);
    for(const side of [-1,1])wildlifeStroke(unit,[x,side*6],[x-13+side*kick,side*21],[x-18,side*(32+kick*.4)],4);
  }
  wildlifeOval(unit,-23,0,35,13,-.18);
  wildlifeOval(unit,16,-6,22,9,-.25);
  for(const side of [-1,1]){
    const wrist=[34+c*17,side*(24-c*14)];
    const tip=[wrist[0]+19+c*9,wrist[1]-side*(7+c*12)];
    wildlifeStroke(unit,[22,-3],wrist,tip,5);
    if(mode===2&&p>.36&&!battle)wildlifePulse(unit,tip[0]+p*106,tip[1],8,2);
    if(mode===4&&p>.37)wildlifeStroke(unit,[77,side*36],[105+p*69,side*6],[131+p*62,-side*17],3);
  }
  if(mode===3)wildlifePulse(unit,54,29,9+c*16,2);
}

function rangeRay(unit,mode,t,p,c,battle=false) {
  const ripple=t*(mode===1?6:2.3);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*53):mode===3?-c*42:0,Math.sin(ripple)*5);
  for(const side of [-1,1]){
    const crest=side*(34+Math.sin(ripple+side)*9+(mode===3||battle&&mode===2?side*c*14:0));
    const tip=[-37+Math.cos(ripple+side)*13,crest];
    plate([[37,0],[14,crest*.64],tip,[-51,side*7]],unit.colors[1],unit.colors[0]);
    wildlifeStroke(unit,[16,side*5],[0,crest*.63],tip,2.8);
    if(mode===4&&p>.36)for(let i=1;i<=3;i++)wildlifePulse(unit,47+p*155-i*11,side*i*(6+p*12),9+i*2,2.4);
  }
  wildlifeOval(unit,-3,-1,41,13,.06);
  wildlifeStroke(unit,[-38,0],[-59,Math.sin(ripple)*12],[-78,Math.sin(ripple-.5)*18],4);
  if(mode===2&&p>.38&&!battle)wildlifePulse(unit,40+p*137,4,11,2.6);
  if(mode===3)wildlifePulse(unit,25+c*29,24,11+c*18,2.8);
}

function drawWildlifeRange(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3,c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={scree:rangeScree,reed:rangeReed,mud:rangeMud,kite:rangeKite,sand:rangeSand,shingle:rangeShingle,hare:rangeSaltHare,sucker:rangeTidecup,polyp:rangePolyp,mantis:rangeMantis,ray:rangeRay};
  render[unit.biome](unit,mode,t,p,c);
  ctx.restore();
}
