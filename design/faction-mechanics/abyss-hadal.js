'use strict';

const abyssHadal=[
  {id:'abyss-keel',name:'ハダル・キール',rank:'中ボス',mobility:'左右浮力翼・横傾斜',
   origin:'海底谷の横風を測った観測艇。浮力翼を交互に沈めて急な水流を受け流す。',
   colors:['#a9cddd','#344b61','#d9f5ac'],hadal:'keel',weapons:['翼端射', '片翼潜り', '両翼水槌']},
  {id:'abyss-blister',name:'ブリスター・ローバー',rank:'機体',mobility:'球嚢・四節吸着',
   origin:'高圧管に沿う補修機。球嚢の荷重を前へ移しながら四つの足場を順に離す。',
   colors:['#dbabba','#563e57','#b8f3da'],hadal:'blister',weapons:['嚢口短射', '四節保持', '嚢圧一斉放出']},
  {id:'abyss-auger',name:'オーガ・スリンク',rank:'機体',mobility:'多環回転・らせん遊泳',
   origin:'柔らかい堆積物を割らずに進む採泥機。回転環を順に傾けて渦を後ろへ送る。',
   colors:['#a7d5c2','#385653','#ffcca7'],hadal:'auger',weapons:['環端射', '逆流潜り', '全環渦柱']},
  {id:'abyss-tubeworm',name:'チューブ・リーチ',rank:'機体',mobility:'殻節伸縮・腹脚',
   origin:'海底の裂け目から試料を取る管状機。外殻を留めたまま腹脚と前節を交互に送り出す。',
   colors:['#d5c39a','#5e4c51','#c7e7f1'],hadal:'tubeworm',weapons:['採口払い', '節延ばし', '長節引抜き']},
  {id:'abyss-ballast',name:'バラスト・クロス',rank:'中ボス',mobility:'双嚢振り子・側転',
   origin:'沈船調査用の運搬機。二つの浮力嚢を逆向きに振って吊荷を水平に保つ。',
   colors:['#b6addd','#45516d','#ffce9e'],hadal:'ballast',weapons:['浮嚢端射', '双嚢転撃', '荷重落とし']},
  {id:'abyss-clamshell',name:'クラムシェル・バンク',rank:'中ボス',mobility:'二枚殻・段階閉鎖',
   origin:'熱鉱床から脆い鉱石をすくった殻機。上下の殻をずらし、流れに逆らわず収集口を閉じる。',
   colors:['#e0b6a6','#684854','#c2edcf'],hadal:'clamshell',weapons:['殻端短射', '二殻保持', '完全閉殻圧']},
  {id:'abyss-membranefan',name:'メンブレン・ファン',rank:'中ボス',mobility:'六膜収縮・旋回遊泳',
   origin:'海底通信塔の濾過膜を交換する機体。六枚の膜を順にたわませて狭い隙間で旋回する。',
   colors:['#94d3db','#345360','#fbd0c4'],hadal:'membranefan',weapons:['膜端圧射', '膜折り旋回', '六膜旋流']},
  {id:'abyss-ventricle',name:'ベントリクル・ドラム',rank:'中ボス',mobility:'二室交互拍動・浮遊',
   origin:'熱水の流量を一定に保った二室ポンプ。前室を絞る間に後室を開いて流れを止めない。',
   colors:['#c2b6eb','#51446d','#f9d9a4'],hadal:'ventricle',weapons:['弁間短射', '交互逆送', '双室脈圧']},
  {id:'abyss-limbnet',name:'リムネット',rank:'中ボス',mobility:'四腕たわみ・吸盤歩行',
   origin:'海底施設の支柱を外側から渡る作業機。腕を二本ずつ組み替えて残りの吸盤で荷重を支える。',
   colors:['#adcea2','#45584d','#ffbca7'],hadal:'limbnet',weapons:['吸盤打ち', '対腕拘束', '四腕締め']},
  {id:'abyss-pumpingheel',name:'ポンプヒール',rank:'中ボス',mobility:'後脚加圧・前脚滑走',
   origin:'泥に沈んだ台車を移した救助機。後脚の袋に圧を溜めてから前方へ滑り込む。',
   colors:['#d7a9cf','#594262','#d8edaa'],hadal:'pumpingheel',weapons:['圧口短射', '踵噴進', '全圧体当たり']},
  {id:'abyss-hadalheart',name:'ハダル・ハート',rank:'大ボス',mobility:'多重圧力袋・求心拍動',
   origin:'海底都市へ循環水を送った移動中枢。六つの圧力袋が外から内へ順に収縮し、中心の弁に流れを集める。',
   colors:['#8abddf','#353f64','#ffd0b2'],hadal:'hadalheart',weapons:['分室順射', '外嚢偏圧', '心室・深層圧壊']},
];

const abyssHadalShapes={
  keel(unit,flow,pressure){
    const bank=flow*.72+pressure*.56;
    for(const side of [-1,1]){
      depthFin(unit,[-9,side*4],[-37+side*flow*14,side*(31+pressure*16)],side*bank*21);
    }
    depthHull(unit,7,0,35,13,bank*.3);
    return [41,0];
  },
  blister(unit,flow,pressure){
    for(let i=0;i<4;i++){
      const x=(i-1.5)*22;
      const lift=Math.sin(flow*3+i)*9;
      depthTendon(unit,[x,-5],[x+lift,16],[x+lift*1.3,37-pressure*12],5);
      depthHull(unit,x+lift*1.3,37-pressure*12,11,4,.1);
    }
    depthHull(unit,flow*13,-9,29+pressure*8,24-pressure*6,.12*flow);
    return [42,2];
  },
  auger(unit,flow,pressure){
    for(let i=0;i<7;i++){
      const x=(i-3)*(15+pressure*4),a=i*.8+flow*1.45;
      depthHull(unit,x,Math.sin(a)*14,10+Math.abs(Math.cos(a))*9,10,a*.68);
    }
    return [64+pressure*12,0];
  },
  tubeworm(unit,flow,pressure){
    for(let i=0;i<5;i++){
      const x=(i-2)*20+pressure*i*10,y=flow*(i-2)*7;
      depthHull(unit,x,y,19,16-i*.9,flow*.15);
      depthTendon(unit,[x,y+4],[x-7,19],[x+flow*10,32],4);
    }
    return [61+pressure*40,flow*14];
  },
  ballast(unit,flow,pressure){
    depthHull(unit,0,0,25,19,-flow*.12);
    for(const side of [-1,1]){
      const x=side*(36+pressure*17),y=side*flow*24+pressure*10;
      depthTendon(unit,[side*14,2],[x*.82,18], [x,y],7);
      depthHull(unit,x,y,22,18,-side*.33+flow*.17);
    }
    return [57+pressure*17,flow*24];
  },
  clamshell(unit,flow,pressure){
    for(const side of [-1,1]){
      ctx.save();
      ctx.translate(-28,0);
      ctx.rotate(side*(.28+flow*.19+pressure*.78));
      depthHull(unit,32,side*13,40,14,side*.11);
      ctx.restore();
    }
    depthHull(unit,-28,0,15,17,.12);
    return [51,0];
  },
  membranefan(unit,flow,pressure){
    for(let i=0;i<6;i++){
      const a=i*tau/6+flow*.86;
      depthFin(unit,[4,0],[Math.cos(a)*(40+pressure*13),Math.sin(a)*(29+pressure*14)],Math.sin(a)*19);
    }
    depthHull(unit,0,0,22,15,flow*.32);
    return [53+pressure*13,0];
  },
  ventricle(unit,flow,pressure){
    for(const side of [-1,1]){
      const x=side*(25+pressure*11),beat=(1+flow*side)/2;
      depthHull(unit,x,side*10,19+beat*12+pressure*6,25-beat*9,-side*.3);
    }
    depthTendon(unit,[-16,9],[8,flow*17],[39,-10],6);
    return [56,-10];
  },
  limbnet(unit,flow,pressure){
    depthHull(unit,1,-9,35,18,flow*.18);
    for(const [i,x] of [-34,-15,17,35].entries()){
      const turn=Math.sin(flow*3+i),tip=[x+turn*12+pressure*19,39-turn*11];
      depthTendon(unit,[x,-7],[x+13+turn*11,13],tip,6);
      depthHull(unit,...tip,10,4,turn*.26);
    }
    return [51+pressure*19,10];
  },
  pumpingheel(unit,flow,pressure){
    depthHull(unit,-15,5,29+pressure*11,23-pressure*5,-.25);
    depthHull(unit,19,-7,30,15,flow*.13);
    for(const side of [-1,1]){
      depthTendon(unit,[-18,-side*8],[-7,side*29],[31+pressure*28,side*(28+flow*8)],5);
    }
    return [49+pressure*15,-8];
  },
  hadalheart(unit,flow,pressure){
    const valves=[];
    for(let i=0;i<6;i++){
      const a=i*tau/6;
      const pulse=Math.sin(flow*2-i*.85),draw=Math.max(0,pressure*22-i*2);
      const x=Math.cos(a)*(48-draw+pulse*6),y=Math.sin(a)*(38-draw*.7);
      depthTendon(unit,[0,0],[x*.64,y*.46],[x,y],7);
      depthHull(unit,x,y,19+pulse*4,14+pulse*3,a);
      valves.push([x,y]);
    }
    depthHull(unit,0,0,26+pressure*10,22-pressure*5,flow*.2);
    return valves[0];
  },
};

function abyssHadalPose(unit,mode,t,p,pressure,battle=false) {
  const flow=Math.sin(t*(mode===1?5.1:1.8));
  ctx.save();
  if(!battle&&mode===1)ctx.translate(Math.sin(t*2)*46,0);
  const [x,y]=abyssHadalShapes[unit.hadal](unit,flow,pressure);
  if(abyssEffects&&p>.34){
    const advance=(p-.34)*152;
    if(mode===2)depthJet(unit,x+advance,y,8+pressure*7);
    if(mode===3)depthTendon(unit,[x,y],[x+55,25+pressure*14],[x+107-advance,14],3);
    if(mode===4)for(let i=0;i<3;i++){
      depthJet(unit,x+advance-i*11,y+(i-1)*14,14+pressure*18,1.18);
    }
  }
  ctx.restore();
}

function drawAbyssHadal(unit,mode,t) {
  const p=t%2.3/2.3;
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  abyssHadalPose(unit,mode,t,p,mode>=2?Math.sin(p*Math.PI)**2:0);
  ctx.restore();
}
