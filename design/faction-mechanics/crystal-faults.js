'use strict';

const crystalFaults=[
  {id:'crystal-isocline',name:'アイソクライン',rank:'機体',mobility:'斜層滑走・板晶折り',
   origin:'斜めに沈む地層から記録片を抜く採晶機。三層を同じ向きへ畳んで亀裂に沿う。',
   colors:['#bedbd0','#384c55','#fac0e4'],fault:'isocline',weapons:['斜層短射', '三層折り', '同軸偏向']},
  {id:'crystal-bipyramid',name:'双錐スレー',rank:'機体',mobility:'双錐分離・磁気滑走',
   origin:'結晶片を挟んで運ぶ浮遊台。前後の錐体を逆回転させて斜面を渡る。',
   colors:['#e2b1e5','#53466c','#c4f3e2'],fault:'bipyramid',weapons:['錐端散射', '逆転浮滑', '双錐反射']},
  {id:'crystal-lamella',name:'ラメラ・ヴェール',rank:'中ボス',mobility:'扇状六板・交互開閉',
   origin:'結晶粉が降る坑路を塞いだ可動幕。六枚の結晶板を扇状に開き、風向きに合わせて閉じる。',
   colors:['#d5c48e','#56516e','#a7e9ed'],fault:'lamella',weapons:['板縁斉射', '扇晶防壁', '全葉散光']},
  {id:'crystal-twinhinge',name:'ツインヒンジ',rank:'機体',mobility:'双肘伸縮・壁面歩行',
   origin:'狭い壁間に生える記録晶を読む採録機。片方の肘を留めて反対側を折り返す。',
   colors:['#9ecbaf','#40575d','#ffd09c'],fault:'twinhinge',weapons:['肘晶払い', '逆肘引き', '両肘挟撃']},
  {id:'crystal-cleavage',name:'クリーヴェージ・スパイン',rank:'中ボス',mobility:'三節背骨・分割反り',
   origin:'地圧の変化を読む節晶機。破断を避けるため背骨を三分し、節ごとに力を逃がす。',
   colors:['#bbaff1','#49456e','#f5d4a4'],fault:'cleavage',weapons:['背節走査', '分節反転', '三節震光']},
  {id:'crystal-facetweave',name:'ファセット・ウィーヴ',rank:'中ボス',mobility:'五面格子・横ずれ',
   origin:'地層に残った屈折信号を復元する格子機。各面を平行にずらし、見失った信号を集め直す。',
   colors:['#a3cfe9','#36465c','#ffb9c4'],fault:'facetweave',weapons:['面端短射', '五面組替え', '格子集光']},
  {id:'crystal-outrigger',name:'ラテラル・スパー',rank:'中ボス',mobility:'片脚支持・長桁転回',
   origin:'空洞を横断する架橋晶機。中央脚を残し、外側の梁だけを伸ばして次の縁へ届かせる。',
   colors:['#e4bd91','#615463','#c7efd4'],fault:'outrigger',weapons:['長桁端射', '片脚転回', '全桁振り抜き']},
  {id:'crystal-mosaicroot',name:'モザイク・ルート',rank:'中ボス',mobility:'四根伸展・歩幅切替',
   origin:'結晶都市の柱脚を補修する四脚機。根元の節を順に外し、狭い場所では歩幅を縮める。',
   colors:['#d1a7d8','#513c59','#dbe9a3'],fault:'mosaicroot',weapons:['根端短射', '根節引掛け', '四根圧締']},
  {id:'crystal-petalwheel',name:'ペタル・リム',rank:'中ボス',mobility:'八花弁・輪転',
   origin:'共鳴室で波形を刻んだ記録輪。回る外縁を接地させ、花弁を一枚ずつ立てて反動を制御する。',
   colors:['#a7b9eb','#444763','#ffc4ab'],fault:'petalwheel',weapons:['外縁順射', '花弁踏込み', '全輪増幅']},
  {id:'crystal-caustic',name:'コースティック・クラウン',rank:'大ボス',mobility:'七面環・段階開核',
   origin:'途絶えた観測網を再開するための移動中枢。七面の反射殻を順に開き、中心核を短時間だけ露出する。',
   colors:['#d8c3f3','#42395d','#a7f3d9'],fault:'caustic',weapons:['殻面順射', '七面開核', '焦面・共鳴収束']},
];

const crystalFaultShapes={
  isocline(unit,wave,open){
    for(let i=-1;i<=1;i++){
      crystalShard(i*14+wave*8,-i*18,33,10,-.32+open*(i+1)*.23,unit);
    }
    return [44,-6];
  },
  bipyramid(unit,wave,open){
    const gap=23+open*22;
    for(const side of [-1,1]){
      crystalShard(side*gap,side*wave*14,26,15,side*(wave*.63+open*.53),unit);
    }
    return [gap+22,wave*14];
  },
  lamella(unit,wave,open){
    for(let i=0;i<6;i++){
      const a=(i-2.5)*(.35+open*.17)+wave*.31;
      crystalShard(Math.cos(a)*28,Math.sin(a)*34,29,7,a,unit);
    }
    return [53,0];
  },
  twinhinge(unit,wave,open){
    crystalShard(-13,0,19,13,0,unit);
    for(const side of [-1,1]){
      const elbow=[10+side*wave*14,side*(32-open*7)];
      const tip=[39+open*22,side*(22+wave*7)];
      crystalRay([[-10,0],elbow,tip],unit.colors[0],4);
      crystalShard(...elbow,14,8,-side*wave,unit);
      crystalShard(...tip,17,7,side*(open-.26),unit);
    }
    return [50+open*21,0];
  },
  cleavage(unit,wave,open){
    const ridge=[];
    for(let i=-1;i<=1;i++){
      const x=i*(28+open*11),y=wave*i*18-open*8;
      crystalShard(x,y,21,15,-wave*i*.45-open*.19,unit);
      ridge.push([x,y]);
    }
    crystalRay(ridge,unit.colors[0],3);
    return [49+open*12,wave*18];
  },
  facetweave(unit,wave,open){
    const corners=[];
    for(let i=0;i<5;i++){
      const a=i*tau/5;
      const x=Math.cos(a)*34+wave*(i-2)*8,y=Math.sin(a)*(23+open*16);
      crystalShard(x,y,19,10,a+open*.61,unit);
      corners.push([x,y]);
    }
    crystalRay([...corners,corners[0]],unit.colors[0],2.6);
    return [51,wave*9];
  },
  outrigger(unit,wave,open){
    crystalShard(-23,0,25,14,0,unit);
    const joint=[18,wave*16],tip=[49+open*24,wave*24-open*16];
    crystalRay([[-20,0],joint,tip],unit.colors[0],6);
    crystalShard(...tip,19,9,wave*.4-open*.23,unit);
    crystalShard(-25,23,23,9,Math.PI*.6+wave*.26,unit);
    return tip;
  },
  mosaicroot(unit,wave,open){
    crystalShard(-7,-8,34,18,wave*.15,unit);
    for(let i=0;i<4;i++){
      const x=(i-1.5)*24;
      const lift=Math.sin(wave*3+i)*11;
      const foot=[x+lift+open*(i-1)*9,35-lift];
      crystalRay([[x*.54,0],[x-7,17],foot],unit.colors[0],4);
      crystalShard(...foot,12,6,lift*.04,unit);
    }
    return [36+open*13,-7];
  },
  petalwheel(unit,wave,open){
    for(let i=0;i<8;i++){
      const a=i*tau/8+wave;
      const r=22+i%2*open*13;
      crystalShard(Math.cos(a)*r,Math.sin(a)*r,20,8,a+open*.47,unit);
    }
    crystalShard(0,0,13,11,-wave,unit);
    return [36+open*13,0];
  },
  caustic(unit,wave,open){
    crystalShard(0,0,24,20,wave*.22,unit);
    const facet=[];
    for(let i=0;i<7;i++){
      const a=i*tau/7+wave*.52;
      const flare=Math.max(0,open*35-i*3);
      const x=Math.cos(a)*(39+flare),y=Math.sin(a)*(32+flare*.64);
      crystalShard(x,y,27,10,a+open*.81,unit);
      facet.push([x,y]);
    }
    crystalRay([...facet,facet[0]],unit.colors[0],2.4);
    return [56+open*17,1];
  },
};

function crystalFaultPose(unit,mode,t,p,open,battle=false) {
  const wave=Math.sin(t*(mode===1?5.4:1.6));
  ctx.save();
  if(!battle&&mode===1)ctx.translate(Math.sin(t*2)*47,0);
  const [x,y]=crystalFaultShapes[unit.fault](unit,wave,open);
  if(crystalEffects&&p>.34){
    const end=x+(p-.34)*160;
    if(mode===2)crystalRay([[end-10,y],[end+7,y]],unit.colors[2],2.5);
    if(mode===3)crystalRay([[x,y],[end,27],[end+18,15]],unit.colors[0],2.8);
    if(mode===4)for(const side of [-1,1]){
      crystalRay([[x,y],[end+9,side*(19+open*25)],[end+43,0]],unit.colors[2],3.1);
    }
  }
  ctx.restore();
}

function drawCrystalFault(unit,mode,t) {
  const p=t%2.3/2.3;
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  crystalFaultPose(unit,mode,t,p,mode>=2?Math.sin(p*Math.PI)**2:0);
  ctx.restore();
}
