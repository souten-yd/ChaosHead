'use strict';

const nullFrontier=[
  {id:'null-dovetail',name:'ダブテール・カッター',rank:'機体',mobility:'逆向き二叉・交差滑走',
   origin:'閉鎖区画から無傷の記録棚を抜く保守機。噛み合う二本のレールを交互に送り、棚だけを引き抜く。',
   colors:['#9dc8be','#334653','#ffc3aa'],frontier:'dovetail',weapons:['叉先短射','逆叉引き抜き','交差剪断']},
  {id:'null-keystone',name:'キーストーン・ランナー',rank:'機体',mobility:'楔輪・重心歩行',
   origin:'アーチの要石を交換した移動端末。五枚の楔をずらして重心を前に送り、狭い桁を渡る。',
   colors:['#dcc38d','#484052','#c0f3d8'],frontier:'keystone',weapons:['楔端射','重心踏込み','楔輪反転']},
  {id:'null-louver',name:'ルーバー・プロキシ',rank:'中ボス',mobility:'五連遮蔽板・波状展開',
   origin:'記録庫に届く放射線を弁別する防護機。連動板の角度を波のように変え、通過を許す帯域を選別する。',
   colors:['#c2b2e5','#53465d','#fbd197'],frontier:'louver',weapons:['透過帯走査','帯域遮蔽','五連透過圧']},
  {id:'null-platen',name:'プラテン・カート',rank:'機体',mobility:'架台走行・垂直圧板',
   origin:'圧着で認証痕を転写した運搬台。階段に入ると車台から圧板を下げ、次の床を押して胴を持ち上げる。',
   colors:['#ecad9a','#524248','#bdeadd'],frontier:'platen',weapons:['刻印短射','圧板押し出し','全面圧着']},
  {id:'null-ferrule',name:'フェルール・オルガン',rank:'中ボス',mobility:'束管・蛇腹伸縮',
   origin:'流体回路の継手を保管する端末。長短の管を順にたぐり寄せて折れた配管を支える。',
   colors:['#a7c6ed','#384867','#f1bbdf'],frontier:'ferrule',weapons:['継手順射','束管逆送','多管同時閉塞']},
  {id:'null-pantograph',name:'パンタグラフ・ノード',rank:'中ボス',mobility:'菱形伸縮・脚端交替',
   origin:'吹き抜けの信号を拾う菱形機。片方の脚端を固定してから関節を開き、次の壁へ体を伸ばす。',
   colors:['#b8d990','#47544b','#fecda9'],frontier:'pantograph',weapons:['脚端短射','菱形伸展','対角切断']},
  {id:'null-escapement',name:'エスケープメント',rank:'中ボス',mobility:'間欠歯列・振り子駆動',
   origin:'同期回線が失われても時刻を保持した旧式端末。振り子の一往復で一歯ずつ係止を解く。',
   colors:['#e3b8d0','#5b4567','#f5e6a1'],frontier:'escapement',weapons:['歯端射','振り子突撃','周期解除撃']},
  {id:'null-citadel',name:'サイレント・シタデル',rank:'大ボス',mobility:'五環隔離殻・順次開環',
   origin:'全区画が沈黙したときに記録を搬出する隔離塔。五つの殻を順に開いて列を組み直す。',
   colors:['#a9b9f1','#33344f','#f6bd91'],frontier:'citadel',weapons:['環口連射','五環遮断','静寂領域・全層閉鎖']},
];

function nullFrontierDovetail(unit,gait,bend) {
  const ports=[];
  for(const side of [-1,1]){
    const shift=side*gait*14+bend*25;
    nullSlab(shift,side*15,65,12,side*(bend-.18),unit);
    nullSlab(shift+27,side*(16-bend*12),21,9,-side*bend,unit);
    ports.push([shift+37,side*11]);
  }
  return ports;
}

function nullFrontierKeystone(unit,gait,bend) {
  const ports=[];
  for(let i=0;i<5;i++){
    const a=i*tau/5+gait+bend*.8;
    const r=24+bend*13;
    const x=Math.cos(a)*r,y=Math.sin(a)*r;
    nullSlab(x,y,27,12,a+Math.PI*.5,unit);
    ports.push([x,y]);
  }
  return ports;
}

function nullFrontierLouver(unit,gait,bend) {
  const ports=[];
  for(let i=-2;i<=2;i++){
    const tilt=Math.sin(gait*3+i*.8)*.38+bend*(.55+i*.14);
    const x=i*18+bend*13,y=i*i*5-10;
    nullSlab(x,y,11,58-i*i*4,tilt,unit);
    ports.push([x+14,y]);
  }
  return ports;
}

function nullFrontierPlaten(unit,gait,bend) {
  const height=17+gait*6+bend*21;
  nullSlab(-13,20,65,15,.09,unit);
  for(const x of [-32,19])nullLine([[x,20],[x+gait*9,-height]],unit.colors[0],4);
  nullSlab(gait*9,-height,71,15,bend*.19,unit);
  return [[31+gait*9,-height],[23,20]];
}

function nullFrontierFerrule(unit,gait,bend) {
  const ports=[];
  for(let i=0;i<6;i++){
    const y=(i-2.5)*11;
    const x=13+Math.sin(gait*3+i)*13+bend*(i*4+8);
    nullSlab(x-17,y,43+i*3,7,0,unit);
    nullSlab(x+8,y,10,9,0,unit);
    ports.push([x+12,y]);
  }
  return ports;
}

function nullFrontierPantograph(unit,gait,bend) {
  const width=39+gait*10+bend*19,height=30-gait*9-bend*9;
  nullLine([[-width,0],[0,-height],[width,0],[0,height],[-width,0]],unit.colors[0],5);
  nullLine([[-width,0],[width,0]],unit.colors[1],8);
  for(const side of [-1,1])nullSlab(side*width,0,19,12,side*gait*.48,unit);
  return [[width,0],[0,-height],[0,height]];
}

function nullFrontierEscapement(unit,gait,bend) {
  const ports=[];
  const angle=gait*.64+bend*.8;
  nullLine([[0,-30],[18*Math.sin(angle),-7],[38*Math.sin(angle),23]],unit.colors[0],5);
  nullSlab(38*Math.sin(angle),23,31,20,angle,unit);
  for(let i=-2;i<=2;i++){
    const x=i*15+gait*9,y=-21+Math.abs(i)*6;
    nullSlab(x,y,12,16,-gait*.3,unit);
    ports.push([x,y]);
  }
  return ports;
}

function nullFrontierCitadel(unit,gait,bend) {
  const ports=[];
  for(let i=0;i<5;i++){
    const open=Math.sin(gait*2-i*.8)*.37+bend*(i*.17+.2);
    const x=(i-2)*21,y=Math.sin(gait+i)*6;
    ctx.save();
    ctx.translate(x,y);
    ctx.rotate(open);
    nullBracket(0,0,26-i*2,30-i,unit);
    nullSlab(0,0,12,45-i*3,0,unit);
    ctx.restore();
    ports.push([x,y]);
  }
  return ports;
}

const nullFrontierForms={
  dovetail:nullFrontierDovetail,keystone:nullFrontierKeystone,louver:nullFrontierLouver,
  platen:nullFrontierPlaten,ferrule:nullFrontierFerrule,pantograph:nullFrontierPantograph,
  escapement:nullFrontierEscapement,citadel:nullFrontierCitadel,
};

function nullFrontierPose(unit,mode,t,p,c,battle=false,_attack,showEffects=true) {
  const gait=Math.sin(t*(mode===1?5.6:1.6));
  ctx.save();
  if(!battle&&mode===1)ctx.translate(Math.sin(t*2)*47,0);
  const ports=nullFrontierForms[unit.frontier](unit,gait,c);
  if(showEffects&&mode>=2&&p>.32){
    for(const [i,[x,y]] of ports.entries()){
      const travel=160*(p-.32)-i*6;
      if(travel<0)continue;
      const end=x+travel+24;
      if(mode===2)nullLine([[end-11,y],[end,y]],unit.colors[2],2);
      if(mode===3)nullLine([[x,y],[end,y+Math.sign(y)*15],[end+10,y*.5]],unit.colors[0],2.2);
      if(mode===4)nullLine([[x,y],[end+22,y*1.3],[end+49,0]],unit.colors[2],2.7);
    }
  }
  ctx.restore();
}

function drawNullFrontier(unit,mode,t) {
  const p=t%2.3/2.3;
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  nullFrontierPose(unit,mode,t,p,mode>=2?Math.sin(p*Math.PI)**2:0);
  ctx.restore();
}
