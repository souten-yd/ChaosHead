'use strict';

const ironForge=[
  {id:'iron-crank',name:'クランク・マーチ',rank:'機体',mobility:'偏心クランク・交互脚',
   origin:'鍛造所の搬送路を歩いた脚車。偏心軸で前後の脚を交互に持ち上げる。',
   colors:['#bdcd9e','#515747','#ffbe6d'],forge:'crank',weapons:['軸端短射', '偏心踏み込み', '全軸圧砕']},
  {id:'iron-ratchetjaw',name:'ラチェット・ジョー',rank:'機体',mobility:'逆止顎・履帯前進',
   origin:'大型鋼塊を一方向へ送る回収機。下顎で押さえ、上顎で端を切りそろえる。',
   colors:['#e6b29a','#5b4143','#e6ea9d'],forge:'ratchetjaw',weapons:['顎端短射', '逆止締め', '鋼塊切断']},
  {id:'iron-hopper',name:'ホッパー・パック',rank:'機体',mobility:'ばね脚・跳躍',
   origin:'廃材の山を越える試掘機。折畳み脚に荷重を蓄え、離すと短く跳ぶ。',
   colors:['#adc7d8','#3f4d5d','#ffd193'],forge:'hopper',weapons:['脚端短射', 'ばね跳び', '跳躍踏圧']},
  {id:'iron-ladle',name:'ラドル・ティッパー',rank:'中ボス',mobility:'熱槽・二段傾転',
   origin:'鋳型へ溶湯を送る傾転台。外枠を固定してから内槽だけを傾ける。',
   colors:['#d79a78','#674558','#ffd691'],forge:'ladle',weapons:['槽縁短射', '熱槽流し', '全槽放流']},
  {id:'iron-rollercouple',name:'ローラー・カプラー',rank:'中ボス',mobility:'双胴・関節転走',
   origin:'坑道で圧延機を移送する双胴車。前後の車体角をずらして狭い分岐へ入る。',
   colors:['#a9cbd0','#455863','#f0bc76'],forge:'rollercouple',weapons:['連結端射', '双胴横転撃', '二胴圧進']},
  {id:'iron-screwjack',name:'スクリュー・ジャック',rank:'中ボス',mobility:'四点支柱・ねじ昇降',
   origin:'沈下した鋳床を持ち上げる支持機。ねじ脚の進みを変えて台を傾ける。',
   colors:['#d4c1a0','#51495a','#ffae7b'],forge:'screwjack',weapons:['ねじ端射', '片側持上げ', '四点締め落とし']},
  {id:'iron-sinter',name:'シンター・コフナー',rank:'中ボス',mobility:'多孔装甲・吸気弁',
   origin:'粉末鉱石を焼結する移動炉。吸気板の開度を変えながら圧力を逃がす。',
   colors:['#cbb19f','#524451','#b8e5df'],forge:'sinter',weapons:['弁口走査', '吸気逆回し', '熱床一斉排気']},
  {id:'iron-shunt',name:'シャント・クレーン',rank:'中ボス',mobility:'二軸吊り腕・旋回台',
   origin:'分岐線で貨車の積荷を移す旋回機。左右の腕を反対に振って吊荷の揺れを打ち消す。',
   colors:['#a8c3a0','#43514b','#ffcb92'],forge:'shunt',weapons:['吊り端射', '交代巻上げ', '二軸振り抜き']},
  {id:'iron-scissor',name:'シザー・トレスル',rank:'中ボス',mobility:'交差桁・伸縮歩行',
   origin:'架設中の橋を支える昇降台。交差桁を伸ばし、押さえ爪から次の梁へ移る。',
   colors:['#bab0d8','#4a495e','#f7cd9d'],forge:'scissor',weapons:['梯端射', '交差桁押切り', '全伸展剪断']},
  {id:'iron-forgepress',name:'カテドラル・プレス',rank:'中ボス',mobility:'門型脚・双頭加圧',
   origin:'大型炉の隔壁を成形した門型機。二つの打頭を交互に落として車体の傾きを抑える。',
   colors:['#e0bb82','#655043','#bce3dc'],forge:'forgepress',weapons:['打頭端射', '片打頭突進', '二段成形圧']},
  {id:'iron-blastkeep',name:'ブラスト・キープ',rank:'大ボス',mobility:'多層開閉装甲・伸縮炉砲',
   origin:'廃鉱区の炉心を搬送した装甲塔。炉砲を伸ばす際はヒンジ装甲を一枚ずつ開き、両側の脚で反動を受ける。',
   colors:['#a9bad6','#3b4255','#ff966f'],forge:'blastkeep',weapons:['炉口順射', '装甲開放', '炉心装填・鋳流砲']},
];

const ironForgeShapes={
  crank(unit,gait,stroke){
    serviceIronBlock(unit,0,-13,64,22);
    for(const side of [-1,1]){
      const x=side*25;
      const knee=ironPiston(x,-4,gait*side*15,20,unit);
      ironPiston(...knee,gait*side*8,20-stroke*10,unit);
      serviceIronCog(unit,x,-7,10,gait*side);
    }
    return [36+stroke*21,-12];
  },
  ratchetjaw(unit,gait,stroke){
    ironTrack(-11,25,68,gait,unit);
    serviceIronBlock(unit,-12,0,49,24);
    for(const side of [-1,1]){
      const arm=ironPiston(2,side*9,43+stroke*24,side*(19-stroke*15),unit);
      serviceIronBlock(unit,...arm,22,9,side*(.37-stroke*.41));
    }
    return [56+stroke*24,0];
  },
  hopper(unit,gait,stroke){
    const lift=Math.max(0,gait)*21+stroke*14;
    serviceIronBlock(unit,0,-15-lift,52,20,.17*gait);
    for(const side of [-1,1]){
      const knee=ironPiston(side*18,-8-lift,side*(14+gait*6),28,unit);
      ironPiston(...knee,-side*9,22,unit);
    }
    return [34,14-lift];
  },
  ladle(unit,gait,stroke){
    ironTrack(0,29,73,gait,unit);
    serviceIronBlock(unit,0,14,48,16);
    ctx.save();
    ctx.translate(1,6);
    ctx.rotate(.12*gait+stroke*.84);
    plate([[-40,-32],[39,-32],[23,-4],[-25,-4]],unit.colors[1],unit.colors[0]);
    serviceIronBlock(unit,-2,-30,77,8);
    ctx.restore();
    return [38,-19+stroke*35];
  },
  rollercouple(unit,gait,stroke){
    ironPiston(-28,0,57,0,unit);
    for(const side of [-1,1]){
      ctx.save();
      ctx.translate(side*(36+stroke*18),side*gait*9);
      ctx.rotate(side*(gait*.26+stroke*.31));
      serviceIronBlock(unit,0,-9,51,30);
      serviceIronCog(unit,10,20,16,gait+stroke);
      ctx.restore();
    }
    return [59+stroke*19,6];
  },
  screwjack(unit,gait,stroke){
    for(const x of [-44,-15,15,44]){
      const travel=Math.sin(gait+x*.08)*6;
      const y=25+travel+stroke*17;
      ironPiston(x,-9,0,y,unit);
      serviceIronCog(unit,x,17+travel,7,gait+stroke);
    }
    serviceIronBlock(unit,0,-13-stroke*13,91,17,gait*.12);
    return [52,-18-stroke*17];
  },
  sinter(unit,gait,stroke){
    ironTrack(-8,26,76,gait,unit);
    serviceIronBlock(unit,-5,-5,79,41);
    for(let i=0;i<5;i++){
      const x=i*14-33;
      const open=.28+Math.sin(gait+i)*.2+stroke*.72;
      serviceIronBlock(unit,x,-15,9,26,open);
    }
    return [45,-7-stroke*11];
  },
  shunt(unit,gait,stroke){
    serviceIronCog(unit,-10,18,21,gait);
    for(const side of [-1,1]){
      const bend=side*gait*23-stroke*19;
      const beam=ironPiston(-13,9,side*34,-31+bend,unit);
      const tip=ironPiston(...beam,23+stroke*19,14-bend*.3,unit);
      serviceIronBlock(unit,...tip,12,20,side*gait*.2);
    }
    return [61+stroke*17,-8];
  },
  scissor(unit,gait,stroke){
    const height=36+gait*11+stroke*21;
    for(const side of [-1,1]){
      ironPiston(side*34,33,-side*62,-height,unit);
      serviceIronBlock(unit,side*36,36,19,10);
    }
    serviceIronBlock(unit,0,25-height,72,13);
    return [44,25-height];
  },
  forgepress(unit,gait,stroke){
    serviceIronBlock(unit,-2,-34,97,15);
    for(const side of [-1,1]){
      ironPiston(side*44,-25,gait*side*8,63,unit);
      const tip=ironPiston(side*16,-28,side*3,40+side*gait*9+stroke*19,unit);
      serviceIronBlock(unit,...tip,19,12);
    }
    return [39,18+stroke*13];
  },
  blastkeep(unit,gait,stroke){
    ironTrack(-15,31,101,gait,unit);
    serviceIronBlock(unit,-17,-2,87,60);
    for(let i=0;i<4;i++){
      const x=i*20-44;
      const open=Math.max(0,stroke-i*.13);
      serviceIronBlock(unit,x,-23-open*20,21,31,-open*1.22+gait*.06);
    }
    return ironPiston(5,-6,32+stroke*49,-5,unit);
  },
};

function ironForgePose(unit,mode,t,p,stroke,battle=false) {
  const gait=Math.sin(t*(mode===1?5.6:1.7));
  ctx.save();
  if(!battle&&mode===1)ctx.translate(Math.sin(t*2)*47,0);
  const [x,y]=ironForgeShapes[unit.forge](unit,gait,stroke);
  if(mode===2&&p>.37)ironFlash(x+(p-.37)*133,y,16,4,unit);
  if(mode===3&&p>.28)ironFlash(x+stroke*17,y+10,14+stroke*17,5,unit);
  if(mode===4&&p>.35)for(let i=0;i<3;i++)ironFlash(x+(p-.35)*114-i*9,y+(i-1)*8,22+stroke*16,5,unit);
  ctx.restore();
}

function drawIronForge(unit,mode,t) {
  const p=t%2.3/2.3;
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  ironForgePose(unit,mode,t,p,mode>=2?Math.sin(p*Math.PI)**2:0);
  ctx.restore();
}
