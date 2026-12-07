'use strict';

const verdantService=[
  {id:'verdant-tendril',name:'テンドリル・ライン',rank:'機体',mobility:'伸縮蔓・懸垂',
   origin:'崖際へ給水管を渡す施工機。片方の蔓で体を吊り、空いた蔓を次の梁へ伸ばす。',
   colors:['#aed58c','#3b5946','#fff09f'], nursery:'tendril',weapons:['蔓端払い','懸垂牽引','双蔓束ね']},
  {id:'verdant-bract',name:'ブラクト・シェル',rank:'機体',mobility:'葉殻・転動',
   origin:'酸性雨から苗を守って運ぶ機体。四枚の葉殻を閉じて転がり、荷を下ろすときだけ開く。',
   colors:['#a4c6b9','#3b5560','#ffbd8d'], nursery:'bract',weapons:['葉縁射','葉殻防御','回転散葉']},
  {id:'verdant-pod',name:'ポッド・バウンサー',rank:'機体',mobility:'莢ばね・跳躍',
   origin:'河原に苗床を並べる運搬機。莢の継ぎ目をしならせ、河床に足を取られる前に弾み上がる。',
   colors:['#d9b582','#574938','#daffa5'], nursery:'pod',weapons:['莢口散弾','莢ばね突進','五莢飛散']},
  {id:'verdant-cistern',name:'シスターン・リーフ',rank:'機体',mobility:'浮葉・流体推進',
   origin:'冠水した苗床に水を分配する浮体。重なった葉の間に水を集め、前後の弁を切り替えて進む。',
   colors:['#91bda7','#3b584a','#f4c1d7'], nursery:'cistern',weapons:['弁口短射','水面反転','水路一斉排流']},
  {id:'verdant-pruner',name:'エスパリエ',rank:'機体',mobility:'四脚・剪定腕',
   origin:'絡み合った支柱を残しつつ枝を整える剪定機。四脚の歩幅をずらし、左右の剪定腕を別の高さに通す。',
   colors:['#aab5e2','#444865','#efffb3'], nursery:'pruner',weapons:['枝刃払い','剪定挟み','支柱外し']},
  {id:'verdant-spore',name:'スポア・リフター',rank:'機体',mobility:'散布傘・上昇気流',
   origin:'尾根の風を利用する散布機。傘を絞って降り、上昇気流を拾ったら六枚の葉を開いて浮き直す。',
   colors:['#cfacd4','#543f58','#d9fbad'], nursery:'spore',weapons:['傘下短射','急降下絞り','六葉胞子雨']},
  {id:'verdant-rhizome',name:'ライゾーム・リレー',rank:'機体',mobility:'根節送り・地表匍匐',
   origin:'棚田の水路をつなぐ施工機。後端を固定したまま根節を前へ送り、先から荷重を受け直す。',
   colors:['#b9d392','#455a49','#f5d4a0'],nursery:'rhizome',weapons:['節端弾','伸根牽引','四節連突']},
  {id:'verdant-lily',name:'リリー・ポンツーン',rank:'機体',mobility:'浮葉三枚・水面旋回',
   origin:'増水した苗床を見回る浮体。三枚の葉を水面に広げ、一枚だけ立てて向きを変える。',
   colors:['#a1cbbf','#365454','#fbe3ad'],nursery:'lily',weapons:['浮葉短射','立葉水盾','三葉水散し']},
  {id:'verdant-awn',name:'オーン・スプリンガー',rank:'機体',mobility:'弾性芒・反動跳躍',
   origin:'固い地面へ播種する整地機。ねじれた芒を押し縮め、戻る力で車体を前へ送る。',
   colors:['#d6ac80','#584a4f','#edffad'],nursery:'awn',weapons:['芒先突き','反発跳越','交互芒連打']},
];

function serviceTendril(unit,mode,t,p,c) {
  const swing=Math.sin(t*(mode===1?4.2:1.9));
  ctx.translate(mode===1?Math.sin(t*2)*52:0,swing*(mode===1?22:6));
  for(const side of [-1,1]){
    const tip=[side*54+14*swing+(mode>=3?c*52:0),-45+side*(swing*15+c*11)];
    verdantStem([side*11,1],[side*18,-38],tip,unit,6);
    verdantLeaf(...tip,18,8,side*.37,unit);
    if(mode===3)verdantStem(tip,[89,side*33],[145-c*45,9],unit,2.4);
    if(mode===4&&p>.35)verdantStem(tip,[119,side*32],[145+p*54,-5],unit,4);
  }
  verdantLeaf(-18,0,46,20,-.09,unit);
  if(mode===2&&p>.35)verdantLeaf(37+p*149,-8,15,6,.18,unit);
}

function serviceBract(unit,mode,t,p,c) {
  ctx.translate(mode===1?Math.sin(t*2)*49:0,Math.sin(t*4)*4);
  ctx.save();
  ctx.rotate(t*(mode===1?4.5:1.4));
  for(let i=0;i<4;i++){
    const a=i*tau/4;
    const offset=mode===3?8-c*8:mode===4?c*22:5;
    verdantLeaf(Math.cos(a)*offset,Math.sin(a)*offset,44,20,a+.39,unit);
  }
  ctx.restore();
  if(mode===2&&p>.38)verdantLeaf(54+p*122,-5,14,6,t*3,unit);
  if(mode===3)verdantStem([-47,20],[-20,62],[49,31],unit,3);
  if(mode===4&&p>.37)for(let i=0;i<4;i++)verdantLeaf(50+(p-.37)*166-i*9,(i-1.5)*15,13,7,t*4+i,unit);
}

function servicePod(unit,mode,t,p,c) {
  const hop=mode===1?Math.max(0,Math.sin(t*6)):mode===3?c:0;
  ctx.translate(mode===1?Math.sin(t*1.9)*44:mode===3?c*66:0,-hop*45+Math.sin(t*2)*4);
  verdantLeaf(-42,1,82,22-hop*6,0,unit);
  for(const side of [-1,1]){
    verdantStem([side*17,5],[side*(32+hop*9),18],[side*24,40-hop*14],unit,5);
    verdantLeaf(side*24,40-hop*14,22,9,side*.24,unit);
  }
  if(mode===2&&p>.35)verdantLeaf(44+p*140,5,17,7,-.14,unit);
  if(mode===3)verdantStem([-32,44],[-55,68],[-71-c*24,57],unit,3);
  if(mode===4&&p>.36)for(let i=0;i<5;i++)verdantLeaf(42+(p-.36)*(144+i*12),(i-2)*11,14,7,t*4+i,unit);
}

function serviceCistern(unit,mode,t,p,c) {
  const wave=Math.sin(t*(mode===1?4.5:2.1));
  ctx.translate(mode===1?Math.sin(t*2)*57:mode===3?-c*38:0,wave*8);
  ctx.rotate(wave*.12+(mode===3?c*.45:0));
  for(const side of [-1,1]){
    verdantLeaf(-41,side*13,86,23+c*5,side*.12,unit);
    verdantStem([-38,side*14],[-52,side*31],[-62-wave*12,side*18],unit,2.2);
  }
  verdantLeaf(-16,-2,35,12,0,unit);
  if(mode===2&&p>.37)verdantLeaf(49+p*130,4,15,6,.1,unit);
  if(mode===3)verdantStem([-25,5],[12,-27],[81+c*32,-18],unit,3);
  if(mode===4&&p>.36)for(const y of [-24,0,24])verdantStem([40,y*.64],[87,y*1.5],[129+p*66,y],unit,4);
}

function servicePruner(unit,mode,t,p,c) {
  const step=t*(mode===1?5.5:1.7);
  ctx.translate(mode===1?Math.sin(t*2)*39:0,Math.sin(step)*3);
  verdantLeaf(-45,1,83,21,0,unit);
  for(const [i,x] of [-38,-11,11,35].entries()){
    const stride=Math.sin(step+i*Math.PI)*(mode===1?17:6);
    verdantStem([x*.81,8],[x+stride,22],[x+stride*.72,42-Math.max(0,stride)*.5],unit,5);
  }
  for(const side of [-1,1]){
    const reach=mode>=2?c*37:0;
    const tip=[63+reach,side*(31-c*10)];
    verdantStem([24,side*7],[40+reach,side*19],tip,unit,6);
    verdantLeaf(...tip,23,9,-side*.66,unit);
    if(mode===3)verdantStem(tip,[114,side*34],[145-c*24,3],unit,2);
    if(mode===4&&p>.38)verdantStem(tip,[119,side*45],[157+p*45,side*15],unit,3.9);
  }
  if(mode===2&&p>.36)verdantLeaf(83+p*113,4,12,7,-.24,unit);
}

function serviceSpore(unit,mode,t,p,c) {
  const breath=Math.sin(t*(mode===1?4.9:2.2));
  ctx.translate(mode===1?Math.sin(t*2)*45:0,breath*(mode===1?24:8)+(mode===3?c*38:0));
  const spread=mode===3?1-c*.68:1+c*.29;
  for(let i=0;i<6;i++){
    const a=-2.95+i*.55;
    verdantLeaf(0,-12,54*spread+7*breath,13,a,unit);
  }
  verdantStem([0,-12],[8,15],[4,35],unit,6);
  verdantLeaf(-10,34,26,12,.13,unit);
  if(mode===2&&p>.34)verdantLeaf(29+p*142,31,18,5,0,unit);
  if(mode===3)verdantStem([10,32],[46,59],[76+c*38,65],unit,2.9);
  if(mode===4&&p>.32)for(let i=0;i<7;i++)verdantLeaf(39+(p-.32)*(108+i*17),-22+i*11+(p-.32)**2*46,12,6,p*5+i,unit);
}

function serviceRhizome(unit,mode,t,p,c) {
  const pace=t*(mode===1?5.8:2.1);
  ctx.translate(mode===1?Math.sin(t*2)*39:0,Math.sin(pace)*4);
  let previous=[-70,29];
  for(let i=0;i<4;i++){
    const stride=Math.sin(pace-i*.97)*(mode===1?14:5);
    const end=[-57+i*(27+c*10)+stride,14+Math.cos(pace-i)*8];
    verdantStem(previous,[end[0]-14,38],end,unit,6);
    verdantLeaf(...end,27,12,-.22+stride*.018,unit);
    previous=end;
    if(mode===4&&p>.35+i*.065)verdantLeaf(59+p*141-i*13,i*10,13,6,.12,unit);
  }
  if(mode===2&&p>.37)verdantLeaf(55+p*143,4,14,5,-.1,unit);
  if(mode===3)verdantStem(previous,[111,33],[169-c*61,19],unit,4);
}

function serviceLily(unit,mode,t,p,c) {
  const bob=Math.sin(t*(mode===1?4.3:2));
  ctx.translate(mode===1?Math.sin(t*2)*49:0,bob*8);
  for(let i=0;i<3;i++){
    const tilt=(i-1)*.54+bob*.17-(mode===3&&i===2?c*1.32:0);
    const start=[-28+i*9,(i-1)*14];
    verdantLeaf(...start,66+c*9,20,tilt,unit);
    if(mode===4&&p>.35)verdantStem([19,start[1]],[83+i*9,start[1]*2],[142+p*65,(i-1)*36],unit,3);
  }
  if(mode===2&&p>.38)verdantLeaf(56+p*132,6,14,6,.07,unit);
  if(mode===3)verdantLeaf(62,19,26+c*22,18,-1.49,unit);
}

function serviceAwn(unit,mode,t,p,c) {
  const bounce=mode===1?Math.max(0,Math.sin(t*5.6)):mode===3?c:0;
  ctx.translate(mode===1?Math.sin(t*2)*45:mode===3?c*59:0,-bounce*42+Math.sin(t*2)*3);
  verdantLeaf(-39,0,79,20,-.13,unit);
  for(const side of [-1,1]){
    const base=[side*22,10];
    const tip=[side*(34+c*14),49-bounce*17];
    verdantStem(base,[side*8,35],tip,unit,5);
    verdantLeaf(...tip,18,7,side*.32,unit);
    if(mode===4&&p>.35)verdantStem(tip,[102,side*29],[142+p*61,side*12],unit,3.8);
  }
  if(mode===2&&p>.36)verdantLeaf(48+p*136,4,16,6,-.16,unit);
  if(mode===3)verdantStem([-39,37],[-60,64],[-79,61],unit,2.8);
}

function drawVerdantService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={tendril:serviceTendril,bract:serviceBract,pod:servicePod,cistern:serviceCistern,pruner:servicePruner,spore:serviceSpore,rhizome:serviceRhizome,lily:serviceLily,awn:serviceAwn};
  render[unit.nursery](unit,mode,t,p,c);
  ctx.restore();
}
