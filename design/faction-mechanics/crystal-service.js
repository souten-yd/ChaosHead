'use strict';

const crystalService=[
  {id:'crystal-cleaver',name:'カットライン',rank:'機体',mobility:'二脚・刃先伸縮',
   origin:'結晶鉱床の継ぎ目を切り出す作業機。刃先の結晶を伸ばして岩肌に噛ませ、後脚を引き上げる。',
   colors:['#aed5bd','#3b685d','#fcf4bb'], lattice:'blade',weapons:['刃先短射','断面跳び','脈理連断']},
  {id:'crystal-rosette',name:'ロゼッタ',rank:'機体',mobility:'放射殻・転動',
   origin:'崩れた晶洞を転がって通る探査機。外周の六枚の結晶が順に荷重を受け、途中で回転軸を変える。',
   colors:['#d3abd4','#644669','#ffe3a3'], lattice:'rosette',weapons:['稜角弾','軸替え転撃','花晶放散']},
  {id:'crystal-catenary',name:'カテナリー',rank:'機体',mobility:'浮遊節・分節追従',
   origin:'反響を測る標柱の列が、地盤の崩落から自律避難するために動き出した。先頭の進路を後続が時間差でなぞる。',
   colors:['#92b8cf','#365367','#dcffe9'], lattice:'train',weapons:['節先導弾','分節交差','連晶反響']},
  {id:'crystal-louver',name:'ルーバー',rank:'機体',mobility:'横歩き・板晶旋回',
   origin:'晶洞へ入る外光を制御する仕切り機。五枚の板晶をよろい戸のように倒し、片側の光だけを通す。',
   colors:['#d3be8a','#61533c','#c8fada'], lattice:'shutters',weapons:['透過短射','遮光板','五面透過掃射']},
  {id:'crystal-arch',name:'アークスパー',rank:'機体',mobility:'弓状張力・跳躍',
   origin:'割れ目に向かい合う支点を打つ調査機。湾曲した結晶梁に力をため、しなりを戻して対岸へ着地する。',
   colors:['#a4c4f2','#46516d','#ffdeb4'], lattice:'arch',weapons:['支点片射','梁反動跳び','両端解放']},
  {id:'crystal-spindle',name:'スピンドル',rank:'機体',mobility:'自転浮遊・可動稜',
   origin:'狭い縦穴の鉱物分布を測る浮遊機。中心軸と三段の稜を違う速度で回し、光を断続的に反射させる。',
   colors:['#c2e6a8','#466452','#ffd1c7'], lattice:'spindle',weapons:['紡錘片射','逆相逃避','三段螺旋照射']},
  {id:'crystal-keystone',name:'キーストーン',rank:'機体',mobility:'三脚・くさび固定',
   origin:'結晶橋の接合部を直す三脚機。中央のくさびを入れて荷重を受け、外脚から順に次の支点へ移す。',
   colors:['#d8b7a0','#68594f','#fff2be'],lattice:'keystone',weapons:['くさび片射','三点踏ん張り','橋脚順打ち']},
  {id:'crystal-sill',name:'シル・グライダー',rank:'機体',mobility:'板晶二枚・横滑り',
   origin:'晶洞の戸枠を運んだ浮遊機。上下の板晶を互い違いに滑らせ、狭い通路で姿勢を変える。',
   colors:['#aac9e8','#3c5874','#f4d5a8'],lattice:'sill',weapons:['板縁双射','戸枠すり抜け','二面斜交射']},
  {id:'crystal-gaugefork',name:'ゲージフォーク',rank:'機体',mobility:'測定叉・連節歩行',
   origin:'橋桁の微振動を測る保線機。前方の二本の叉を開き、後方の脚を曲げながら異なる高さの桁を読む。',
   colors:['#a9d6b5','#466052','#ffd2bb'],lattice:'gaugefork',weapons:['叉端打ち','二叉引き寄せ','測線多重反響']},
];

function serviceCrystalBlade(unit,mode,t,p,c,battle=false) {
  const swing=Math.sin(t*(mode===1?6:2));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*43):mode===3?c*62:0,swing*3-(mode===3?c*26:0));
  for(const side of [-1,1]) {
    const step=swing*side*(mode===1?16:5);
    crystalShard(side*24,11,27+c*10,9,1.57+step*.036,unit);
    crystalShard(side*24-step*.55,43-step*.18,17,6,-.13,unit);
  }
  crystalShard(-13,-4,45,19,-.22,unit);
  crystalShard(21,-14,36+c*39,7,-.26-c*.09,unit);
  if(crystalEffects&&mode===2&&p>.39)crystalShard(52+p*150,-17,18,4,-.08,unit);
  if(mode===3)crystalRay([[24,38],[35+c*59,48]],unit.colors[2]);
  if(crystalEffects&&mode===4&&p>.35)for(let i=0;i<4;i++)crystalShard(59+(p-.35)*185-i*17,-15+i*12,14,5,-.28,unit);
}

function serviceCrystalRosette(unit,mode,t,p,c,battle=false) {
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*55):mode===3?c*67:0,Math.sin(t*2.2)*4);
  ctx.save();
  ctx.rotate(t*(mode===1?4:mode===3?-5:1.14));
  crystalShard(0,0,26,25,.12,unit);
  for(let i=0;i<6;i++){
    const angle=i*tau/6;
    const extent=mode===4?19*c:0;
    crystalShard(Math.cos(angle)*(24+extent),Math.sin(angle)*(24+extent),19,10,angle,unit);
  }
  ctx.restore();
  if(crystalEffects&&mode===2&&p>.37)crystalShard(45+p*149,-5,15,6,t,unit);
  if(mode===3)crystalRay([[-35,37],[22,38],[44+c*56,43]],unit.colors[2],2.8);
  if(crystalEffects&&mode===4&&p>.35)for(let i=0;i<6;i++)crystalShard(68+(p-.35)*169,(i-2.5)*(9+p*9),13,5,p*3+i,unit);
}

function serviceCrystalTrain(unit,mode,t,p,c,battle=false) {
  const wave=t*(mode===1?5.1:2);
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*48):0,0);
  const points=[];
  for(let i=0;i<5;i++){
    const x=48-i*(23+11*c);
    const y=Math.sin(wave-i*.7)*(mode===1?23:8)+(mode===3?(i%2?1:-1)*c*25:0);
    points.push([x,y]);
    crystalShard(x,y,18-i,10-i*.9,Math.cos(wave-i*.7)*.38,unit);
    if(crystalEffects&&mode===4&&p>.36)crystalRay([[x,y],[112+i*7,Math.sin(i)*29],[149+p*63,0]],unit.colors[2],1.9);
  }
  if(crystalEffects&&mode===2&&p>.38)crystalShard(61+p*136,5,16,5,.08,unit);
  if(mode===3)crystalRay([...points,[48,0]],unit.colors[2],2);
}

function serviceCrystalShutters(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?6:1.8));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*44):0,stride*4);
  crystalShard(0,10,61,16,.07,unit);
  for(const i of [-2,-1,0,1,2]){
    const x=i*19;
    crystalShard(x,20,20,6,1.57+stride*(mode===1?.7:.16),unit);
    const face=-1.57 + stride*.15 + (mode===3 ? c*i*.38 : c*.36);
    crystalShard(x,-7,35,5+c*4,face,unit);
    if(crystalEffects&&mode===4&&p>.34)crystalRay([[x,-18],[86+i*8,-35+i*15],[172+p*42,i*14]],unit.colors[2],2.3);
  }
  if(crystalEffects&&mode===2&&p>.38)crystalRay([[22,-16],[65+p*143,-16]],unit.colors[2],2.3);
  if(mode===3)crystalShard(68,-7,15,13+c*23,-1.62,unit);
}

function serviceCrystalArch(unit,mode,t,p,c,battle=false) {
  const hop=mode===1?Math.max(0,Math.sin(t*5.6)):mode===3?c:0;
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*41):mode===3?c*61:0,-hop*39+Math.sin(t*2)*3);
  const ends=[[-45,34-hop*11],[47,34-hop*11]];
  for(const [i,[x,y]] of ends.entries()){
    const side=i?1:-1;
    crystalShard(x,y,19,8,side*.2,unit);
    crystalShard(x*.66,5,34,7,side*-2.18-c*.24,unit);
    if(crystalEffects&&mode===4&&p>.38)crystalRay([[x,y],[84,side*44],[132+p*65,0]],unit.colors[2],3.1);
  }
  crystalShard(2,-25-hop*13,40,9,.09,unit);
  crystalRay([ends[0],[0,-33-hop*24],ends[1]],unit.colors[0],4);
  if(crystalEffects&&mode===2&&p>.37)crystalShard(47+p*148,24,14,5,-.17,unit);
  if(mode===3)crystalRay([ends[0],[-64-c*20,55],[-18,53]],unit.colors[2],2);
}

function serviceCrystalSpindle(unit,mode,t,p,c,battle=false) {
  const turn=t*(mode===1?5.4:mode===3?-6:2.5);
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*61):mode===3?-c*56:0,Math.sin(t*2.2)*8);
  crystalShard(0,3,51,17,-1.48,unit);
  for(const [i,y] of [-28,-4,20].entries()){
    const a=turn*(1+i*.23)+i;
    const x=Math.cos(a)*(35+c*13);
    crystalShard(x,y,18,7,a,unit);
    if(crystalEffects&&mode===4&&p>.34)crystalRay([[x,y],[69+i*17,y+Math.sin(a)*18],[170+p*37,(i-1)*19]],unit.colors[2],2.7);
  }
  if(crystalEffects&&mode===2&&p>.37)crystalShard(46+p*139,-4,12,6,t*4,unit);
  if(mode===3)crystalRay([[-16,8],[52+c*23,-31],[112,8]],unit.colors[2],2.3);
}

function serviceCrystalKeystone(unit,mode,t,p,c,battle=false) {
  const beat=t*(mode===1?5.6:2.1);
  ctx.translate(mode===1 ? (battle?0:43*Math.sin(t*2)):0,Math.sin(beat)*4);
  for(const [i,x] of [-38,0,38].entries()){
    const step=Math.sin(beat+i*tau/3);
    const length=30+step*(mode===1?10:3)+c*9;
    crystalShard(x,14,length,9,1.57+step*.22,unit);
    crystalShard(x-step*7,48,15,6,step*.16,unit);
  }
  crystalShard(-13,-6,49,20,-.13,unit);
  if(crystalEffects&&mode===2&&p>.38)crystalShard(49+p*151,8,16,5,.12,unit);
  if(mode===3)crystalShard(58,24,23+c*27,10,-1.41,unit);
  if(crystalEffects&&mode===4&&p>.34)for(let i=0;i<4;i++){
    const rise=Math.max(0,Math.sin((p-.34)*Math.PI-i*.44));
    if(rise>0)crystalShard(68+i*36,46-rise*14,11+rise*27,7,-1.47,unit);
  }
}

function serviceCrystalSill(unit,mode,t,p,c,battle=false) {
  const slide=Math.sin(t*(mode===1?4.3:1.9));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*54):mode===3?-c*52:0,slide*7);
  crystalShard(0,0,26,17,.12,unit);
  for(const side of [-1,1]){
    const shift=side*(slide*(mode===1?24:7)+c*23);
    const y=side*(24+c*9);
    crystalShard(shift,y,54,9,side*(.12+c*.23),unit);
    if(crystalEffects&&mode===2&&p>.37)crystalShard(57+p*143,y,13,5,0,unit);
    if(mode===3)crystalRay([[shift,y],[74+c*32,side*33]],unit.colors[0],2);
    if(crystalEffects&&mode===4&&p>.34)crystalRay([[shift+41,y],[104,-y],[151+p*60,y*.45]],unit.colors[2],3);
  }
}

function serviceCrystalGaugefork(unit,mode,t,p,c,battle=false) {
  const gait=Math.sin(t*(mode===1?6:2.1));
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*41):0,gait*4);
  crystalShard(-15,3,46,18,.21,unit);
  for(const side of [-1,1]){
    crystalShard(-27+side*11,14,31,7,1.6+side*gait*.43,unit);
    const tip=[46+c*20,side*(24+(mode===3?-c*17:c*14))];
    crystalRay([[9,side*7],[28,tip[1]],tip],unit.colors[0],4);
    crystalShard(...tip,24,8,-side*.29,unit);
    if(crystalEffects&&mode===2&&p>.37)crystalShard(tip[0]+p*130,tip[1],14,5,0,unit);
    if(mode===3)crystalRay([tip,[149-c*62,0]],unit.colors[2],2);
    if(crystalEffects&&mode===4&&p>.34)crystalRay([tip,[107,side*34],[145+p*55,0]],unit.colors[2],3);
  }
}

function drawCrystalService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3;
  const c=mode>=2?Math.sin(Math.PI*p)**2:0;
  const render={blade:serviceCrystalBlade,rosette:serviceCrystalRosette,train:serviceCrystalTrain,shutters:serviceCrystalShutters,arch:serviceCrystalArch,spindle:serviceCrystalSpindle,keystone:serviceCrystalKeystone,sill:serviceCrystalSill,gaugefork:serviceCrystalGaugefork};
  render[unit.lattice](unit,mode,t,p,c);
  ctx.restore();
}
