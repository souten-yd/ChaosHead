'use strict';

const prismService=[
  {id:'prism-sextant',name:'セクスタント',rank:'機体',mobility:'測距脚・二点固定',
   origin:'地表の基準点を読み直す測距機。片脚を残して胴を回し、もう一方の脚を次の基準点に置く。',
   colors:['#a4c9ec','#3d5572','#ffd59d'], lightWork:'sextant',weapons:['測距パルス','二点拘束線','角距離収束']},
  {id:'prism-periscope',name:'ペリスコープ',rank:'機体',mobility:'伸縮鏡筒・低床走行',
   origin:'遮蔽物越しの救難信号を探す低床機。連結した鏡筒を階段状に伸ばし、車輪は壁の陰に置く。',
   colors:['#a9d5ce','#375d5e','#fae0a6'], lightWork:'scope',weapons:['筒端短射','折れ線測光','高低切替照射']},
  {id:'prism-lamella',name:'ラメラ・グライド',rank:'機体',mobility:'羽根板・光圧滑走',
   origin:'採光設備の列を点検する滑走機。重なった羽根板を一枚ずつ傾け、姿勢を崩さず進路を変える。',
   colors:['#cfb1e6','#564569','#cdfaf3'], lightWork:'lamella',weapons:['羽根端射','羽根列遮光','五枚光条']},
  {id:'prism-stereo',name:'ステレオ・トレース',rank:'機体',mobility:'双眼連結・側方移動',
   origin:'崩落現場の奥行きを測る二つの飛行端末。連結棒の長さを変え、同時に異なる角度から測る。',
   colors:['#b7c1f3','#414969','#ffd9bb'], lightWork:'stereo',weapons:['双眼短射','基線引き直し','左右像重畳']},
  {id:'prism-diffuser',name:'ディフューザー',rank:'機体',mobility:'展開傘・緩降下',
   origin:'急な日照の変化から搬送中の作物を守る降下機。四枚の拡散板を開き、下降と照明範囲を同時に調節する。',
   colors:['#d7be97','#595174','#c3fae6'], lightWork:'diffuser',weapons:['拡散板短射','傘面防光','四面散光']},
  {id:'prism-scanline',name:'スキャンライン',rank:'機体',mobility:'光学そり・横滑り',
   origin:'氷の割れ目を探す走査機。側面の走査バーを伸ばし、そりを斜めに滑らせながら広い帯を読む。',
   colors:['#97bfdb','#365464','#ffea96'], lightWork:'scan',weapons:['走査端パルス','走査帯引き戻し','全面ラスタ掃射']},
  {id:'prism-trombone',name:'トロンボーン・レンズ',rank:'機体',mobility:'伸縮鏡筒・軸方向滑走',
   origin:'長い坑道で空気の揺らぎを測る調査機。外筒を姿勢の基準にし、内筒を滑らせて焦点を追う。',
   colors:['#b5d6ec','#3d536d','#ffde9f'],lightWork:'trombone',weapons:['内筒短射','伸長踏込み','遠近焦点切替']},
  {id:'prism-pentamirror',name:'ペンタミラー',rank:'機体',mobility:'五面回転・浮遊',
   origin:'円形の観測室を点検する浮遊機。五枚の鏡を順に回し、光が戻った方向へ移動する。',
   colors:['#c5b4e2','#514367','#c6f6da'],lightWork:'pentamirror',weapons:['面別順射','回転遮光','五面反射列']},
  {id:'prism-cantilever',name:'カンチレバー・アイ',rank:'機体',mobility:'二支点歩行・片持ち光学腕',
   origin:'張り出した床の下を測る点検機。脚を交互に固定し、片持ち腕の先を低い測定点へ送る。',
   colors:['#afd0b9','#486255','#f9deab'],lightWork:'lever',weapons:['腕端短射','反射点引き戻し','二軸屈折射']},
];

function serviceSextant(unit,mode,t,p,c) {
  const step=Math.sin(t*(mode===1?5.9:2));
  ctx.translate(mode===1?Math.sin(t*2)*46:0,step*3);
  for(const side of [-1,1]){
    const x=side*35+side*step*(mode===1?17:6);
    prismRay([[side*12,6],[side*27,24],[x,48]],unit.colors[0],6);
    prismLens(x,48,7,unit);
  }
  prismLens(0,0,22,unit);
  const end=prismTube(0,0,51,step*.21-c*.38,unit);
  if(mode===2&&p>.37)prismRay([end,[75+p*119,end[1]]],unit.colors[2],2.8);
  if(mode===3)prismRay([[-34,48],[88+c*33,18],[34,48]],unit.colors[2],2.2);
  if(mode===4&&p>.35)for(const side of [-1,1])prismRay([[side*26,38],end,[151+p*52,0]],unit.colors[2],3.4);
}

function serviceScope(unit,mode,t,p,c) {
  const bob=Math.sin(t*(mode===1?5.5:2));
  ctx.translate(mode===1?Math.sin(t*2)*56:0,bob*4);
  plate([[-60,13],[-47,-5],[33,-6],[54,13],[39,26],[-47,26]],unit.colors[1],unit.colors[0]);
  for(const x of [-40,0,36])prismLens(x,28,10,unit);
  const base=[-11,-9];
  const elbow=prismTube(...base,28+c*21,-1.29+bob*.26,unit);
  const end=prismTube(...elbow,37+c*18,.12+bob*.19-c*.45,unit);
  if(mode===2&&p>.36)prismRay([end,[81+p*123,end[1]]],unit.colors[2],2.7);
  if(mode===3)prismRay([end,[87,end[1]],[87,12],[132+c*28,12]],unit.colors[2],2.3);
  if(mode===4&&p>.36)for(const y of [-45,-17,11])prismRay([end,[101,y],[144+p*58,y]],unit.colors[2],2.9);
}

function serviceLamella(unit,mode,t,p,c) {
  const wave=Math.sin(t*(mode===1?4.5:2.2));
  ctx.translate(mode===1?Math.sin(t*2)*49:0,wave*(mode===1?19:6));
  prismLens(-14,0,21,unit);
  for(let i=0;i<5;i++){
    const y=(i-2)*16;
    const a=wave*.15+(i-2)*(.1+c*(mode===3?.29:.12));
    const end=prismTube(-15,y,46+i*3,a,unit);
    if(mode===2&&p>.35+i*.05)prismRay([end,[72+p*135-i*8,end[1]]],unit.colors[2],2.2);
    if(mode===3)prismRay([end,[82+c*23,(i-2)*(17-c*7)]],unit.colors[0],2.5);
    if(mode===4&&p>.36)prismRay([end,[118,end[1]*1.22],[154+p*54,y]],unit.colors[2],2.8);
  }
}

function serviceStereo(unit,mode,t,p,c) {
  const wave=Math.sin(t*(mode===1?4.2:2));
  ctx.translate(mode===1?Math.sin(t*2)*51:mode===3?-c*52:0,wave*7);
  const nodes=[[-36-wave*8,-22-c*10],[34+wave*8,22+c*10]];
  prismRay(nodes,unit.colors[0],4);
  for(const [i,position] of nodes.entries()){
    prismLens(...position,19,unit);
    const end=prismTube(...position,30,Math.sin(t*2+i)*.27,unit);
    if(mode===2&&p>.38)prismRay([end,[88+p*113,end[1]]],unit.colors[2],2.6);
    if(mode===3)prismRay([end,[76+c*34,end[1]*.8]],unit.colors[0],2);
    if(mode===4&&p>.36)prismRay([end,[112,nodes[1-i][1]],[163+p*53,0]],unit.colors[2],3.3);
  }
}

function serviceDiffuser(unit,mode,t,p,c) {
  const drop=Math.sin(t*(mode===1?3.8:1.7));
  ctx.translate(mode===1?Math.sin(t*2)*43:0,drop*(mode===1?27:7));
  const [edge,frame,light]=unit.colors;
  prismLens(0,18,18,unit);
  for(let i=0;i<4;i++){
    const a=-2.8+i*.71+drop*.13;
    const r=44+(mode===3?c*29:c*10);
    const wing=[Math.cos(a)*r,Math.sin(a)*r-10];
    plate([[0,6],wing,[wing[0]+15,wing[1]+5],[9,-7]],frame,edge);
    if(mode===4&&p>.35)prismRay([wing,[86,i*16-29],[154+p*62,i*24-36]],light,2.3);
  }
  if(mode===2&&p>.37)prismRay([[13,18],[74+p*123,18]],light,3);
  if(mode===3)prismRay([[-55,-13],[0,-55-c*19],[64,-13]],light,3.5);
}

function serviceScan(unit,mode,t,p,c) {
  const slip=Math.sin(t*(mode===1?4.9:2));
  ctx.translate(mode===1?Math.sin(t*2)*52:0,slip*(mode===1?16:5));
  ctx.rotate(slip*.13);
  plate([[-58,-17],[-25,-30],[26,-24],[55,-4],[51,13],[-27,24]],unit.colors[1],unit.colors[0]);
  prismLens(8,-2,17,unit);
  const x=31+slip*18+c*19;
  const end=prismTube(x,15,40,slip*.4+c*.25,unit);
  if(mode===2&&p>.38)prismRay([end,[98+p*107,end[1]]],unit.colors[2],2.6);
  if(mode===3)prismRay([end,[141-c*37,-38],[141-c*37,34]],unit.colors[2],2.3);
  if(mode===4&&p>.35)for(let i=0;i<5;i++){
    const target=67+i*30;
    prismRay([end,[target,-37],[target+9,36]],unit.colors[2],2.2);
  }
}

function serviceTrombone(unit,mode,t,p,c) {
  const drift=Math.sin(t*(mode===1?4.7:2));
  ctx.translate(mode===1?Math.sin(t*2)*47:mode===3?c*47:0,drift*5);
  prismLens(-23,0,22,unit);
  const pivot=prismTube(-23,0,44+drift*5,.06*drift,unit);
  const tip=prismTube(...pivot,22+c*43,-c*.24,unit);
  if(mode===2&&p>.36)prismRay([tip,[tip[0]+p*135,tip[1]]],unit.colors[2],3);
  if(mode===3)prismRay([[-48,29],[23,29],[tip[0]+22,13]],unit.colors[0],2);
  if(mode===4&&p>.35)for(const y of [-26,19])prismRay([tip,[115,y],[150+p*62,y*.43]],unit.colors[2],3);
}

function servicePentamirror(unit,mode,t,p,c) {
  const spin=t*(mode===1?3.8:2);
  ctx.translate(mode===1?Math.sin(t*2)*51:0,Math.sin(spin)*8);
  prismLens(0,0,25,unit);
  for(let i=0;i<5;i++){
    const a=spin+i*tau/5;
    const x=Math.cos(a)*(31+c*12),y=Math.sin(a)*(24+c*10);
    const tip=prismTube(x,y,21,a+c*(mode===3?1.4:.31),unit);
    if(mode===2&&p>.35+i*.06)prismRay([tip,[89+p*116,tip[1]]],unit.colors[2],2.3);
    if(mode===4&&p>.35)prismRay([tip,[104+i*11,y*.6],[148+p*61,0]],unit.colors[2],2.5);
  }
  if(mode===3)prismRay([[54,-29],[66+c*13,0],[54,29]],unit.colors[0],4);
}

function serviceCantilever(unit,mode,t,p,c) {
  const step=Math.sin(t*(mode===1?5.7:2));
  ctx.translate(mode===1?Math.sin(t*2)*38:0,step*4);
  prismLens(-24,1,19,unit);
  for(const side of [-1,1]){
    const x=side*(28+step*(mode===1?12:5));
    prismRay([[side*11,7],[x,25],[x+7,48]],unit.colors[0],6);
    prismLens(x+7,48,6,unit);
  }
  const elbow=prismTube(-16,-11,37+c*12,-.53+step*.19,unit);
  const tip=prismTube(...elbow,39+c*14,.58+c*.27,unit);
  if(mode===2&&p>.37)prismRay([tip,[94+p*119,tip[1]]],unit.colors[2],2.4);
  if(mode===3)prismRay([tip,[147-c*52,32]],unit.colors[0],3);
  if(mode===4&&p>.35)prismRay([elbow,tip,[120,44],[153+p*56,11]],unit.colors[2],3.5);
}

function drawPrismService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={sextant:serviceSextant,scope:serviceScope,lamella:serviceLamella,stereo:serviceStereo,diffuser:serviceDiffuser,scan:serviceScan,trombone:serviceTrombone,pentamirror:servicePentamirror,lever:serviceCantilever};
  render[unit.lightWork](unit,mode,t,p,c);
  ctx.restore();
}
