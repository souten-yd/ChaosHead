'use strict';

const prismCommand=[
  {id:'prism-interferometer',name:'インターフェロメーター',rank:'中ボス',mobility:'二腕差動・同相移動',
   origin:'地中の空洞を光の干渉で探る測定機。二本の鏡腕が別の距離を取り、合流した光の位相から異常を読む。',
   colors:['#9ec8e9','#3e5370','#ffe4ab'], optArray:'interference',weapons:['二腕差動射','位相反転','干渉縞圧縮']},
  {id:'prism-mirrorwalk',name:'ミラー・コリドー',rank:'中ボス',mobility:'三脚・鏡列移設',
   origin:'曲がった街路へ光を送る可動回廊。奥の鏡を先に畳み、手前から一枚ずつ据え直す。',
   colors:['#c8a9e3','#574469','#d6fff0'], optArray:'corridor',weapons:['三鏡順送','反射壁組立','回廊三折射']},
  {id:'prism-polaris',name:'ポラリス・ペタル',rank:'中ボス',mobility:'偏光桁・浮遊',
   origin:'強い反射を受ける鉱区の境界を検査する偏光機。三枚の偏光桁を別々に回し、不必要な光を遮る。',
   colors:['#afd8be','#365951','#ffdfb4'], optArray:'polar',weapons:['偏光短射','偏光遮蔽','三偏光交差']},
  {id:'prism-caustic',name:'コースティック・アレイ',rank:'大ボス',mobility:'六鏡浮遊・分離架台',
   origin:'遠く離れた山腹を日照で暖める浮遊架台。六基の鏡を分離して焦点距離を確保し、照射線を一斉に曲げる。',
   colors:['#b9c4ee','#424a70','#ffd891'], optArray:'caustic',weapons:['六基浮鏡射','焦点退避','曲面合成・焦線奔流']},
  {id:'prism-periscope-arch',name:'ペリスコープ・アーチ',rank:'中ボス',mobility:'屈曲光学腕・交互歩行',
   origin:'峡谷へ観測光を送る移動鏡台。腕を折り畳んで移動し、脚を据えると谷の向こうへ反射光を返す。',
   colors:['#aacdda','#455473','#ffd4a7'],optArray:'arch',weapons:['腕鏡短射','折り鏡遮蔽','両腕折返し']},
  {id:'prism-focal-ring',name:'フォーカル・コロナ',rank:'大ボス',mobility:'三群鏡・分離浮遊',
   origin:'日照の乏しい谷へ光を集めた分割観測台。三群の集光鏡を離し、角度を合わせ直して一点へ光を集める。',
   colors:['#ccbfea','#4d4669','#eaf49e'],optArray:'corona',weapons:['三鏡順射','焦点分離退避','三群・焦点合流']},
];

function prismCommandInterference(unit,mode,t,p,c) {
  const wave=Math.sin(t*(mode===1?4.2:2.2));
  ctx.translate(mode===1?Math.sin(t*2)*54:0,wave*(mode===1?16:5));
  prismLens(-11,0,24,unit);
  const ends=[];
  for(const side of [-1,1]){
    const a=side*(.65+c*.31)+wave*.14;
    const elbow=prismTube(-17,side*6,34,a+Math.PI,unit);
    ends.push(prismTube(...elbow,42+side*wave*11,-side*.14+c*.16,unit));
  }
  for(const [i,end] of ends.entries()){
    if(mode===2&&p>.37)prismRay([end,[69+p*131,end[1]]],unit.colors[2],2.4);
    if(mode===3)prismRay([end,[83+c*35,(i?1:-1)*(31+c*8)]],unit.colors[0],2.8);
    if(mode===4&&p>.35)for(const shift of [0,9])prismRay([end,[103,i?31+shift:-31-shift],[147+p*71,0]],unit.colors[2],2.6);
  }
}

function prismCommandCorridor(unit,mode,t,p,c) {
  const gait=t*(mode===1?5.4:2);
  ctx.translate(mode===1?Math.sin(t*2)*41:0,Math.sin(gait)*4);
  plate([[-55,-23],[32,-27],[58,-8],[41,17],[-43,22]],unit.colors[1],unit.colors[0]);
  const mirrors=[];
  for(const [i,x] of [-37,0,38].entries()){
    const stride=Math.sin(gait+i*tau/3);
    const foot=x+stride*(mode===1?18:6);
    prismRay([[x,13],[foot,31],[foot+10,52]],unit.colors[0],6);
    prismLens(foot+10,52,6,unit);
    const end=prismTube(x,-15,26+c*i*9,-1.12+(mode===3?c*.9:stride*.22),unit);
    mirrors.push(end);
    if(mode===2&&p>.38+i*.07)prismRay([end,[82+p*121-i*12,end[1]]],unit.colors[2],2.4);
  }
  if(mode===3)prismRay([...mirrors,[95+c*31,-4]],unit.colors[0],3.4);
  if(mode===4&&p>.35)prismRay([...mirrors,[116,19],[150+p*57,0]],unit.colors[2],4.4);
}

function prismCommandPolar(unit,mode,t,p,c) {
  const spin=t*(mode===1?3.3:1.9);
  ctx.translate(mode===1?Math.sin(t*2)*48:0,Math.sin(spin)*9);
  prismLens(0,0,33,unit);
  for(let i=0;i<3;i++){
    const a=i*tau/3+spin*(1+i*.21);
    const x=Math.cos(a)*(29+c*13), y=Math.sin(a)*(21+c*10);
    const end=prismTube(x,y,34,a+(mode===3?c*1.1:.17),unit);
    if(mode===2&&p>.36)prismRay([end,[82+p*117,end[1]]],unit.colors[2],2.3);
    if(mode===3)prismRay([[x,y],end,[78+c*34,(i-1)*23]],unit.colors[0],3);
    if(mode===4&&p>.36)prismRay([end,[120,(i-1)*39],[162+p*51,0]],unit.colors[2],3.1);
  }
}

function prismCommandCaustic(unit,mode,t,p,c) {
  const wave=Math.sin(t*(mode===1?4.1:2));
  ctx.translate(mode===1?Math.sin(t*2)*44:mode===3?-c*49:0,wave*7);
  prismLens(-18,0,36,unit);
  for(let i=0;i<6;i++){
    const a=i*tau/6+wave*.31;
    const reach=42+c*(mode===3?32:17);
    const x=Math.cos(a)*reach, y=Math.sin(a)*reach*.77;
    const end=prismTube(x,y,26,Math.sin(t*2+i)*.27+(i-2.5)*.12,unit);
    if(mode===2&&p>.36+i*.045)prismRay([end,[91+p*112-i*11,end[1]]],unit.colors[2],2.4);
    if(mode===3)prismRay([[x,y],[-16,c*12],[76+c*48,Math.sin(a)*25]],unit.colors[0],2.1);
    if(mode===4&&p>.35)prismRay([end,[106+i*6,y*.57],[158+p*53,0]],unit.colors[2],2.8);
  }
  if(mode===4&&p>.35)prismLens(158+p*53,0,7+c*15,unit);
}

function prismCommandArch(unit,mode,t,p,c) {
  const gait=t*(mode===1?5.8:2);
  ctx.translate(mode===1?Math.sin(t*2)*46:0,Math.sin(gait)*4);
  prismLens(-15,-1,24,unit);
  for(const side of [-1,1]){
    const step=Math.sin(gait+side*Math.PI*.5);
    const foot=[side*35+step*(mode===1?15:5),46-Math.max(0,step)*8];
    prismRay([[side*17,8],[foot[0]-6,25],foot],unit.colors[0],6);
    const elbow=prismTube(-10,side*12,33,side*(.73+c*.22)+step*.16,unit);
    const tip=prismTube(...elbow,27+c*15,side*(mode===3?c*1.2:-.39),unit);
    if(mode===2&&p>.37)prismRay([tip,[85+p*126,tip[1]]],unit.colors[2],2.6);
    if(mode===3)prismRay([tip,[76+c*15,side*18],[83+c*14,0]],unit.colors[0],3.3);
    if(mode===4&&p>.36)prismRay([tip,[105,-side*33],[151+p*57,side*10]],unit.colors[2],3.4);
  }
}

function prismCommandCorona(unit,mode,t,p,c) {
  const turn=t*(mode===1?2.8:1.4);
  ctx.translate(mode===1?Math.sin(t*2)*42:mode===3?-c*46:0,Math.sin(turn)*9);
  prismLens(-14,0,26,unit);
  for(let i=0;i<3;i++){
    const a=turn+i*tau/3;
    const radius=45+c*(mode===3?27:17);
    const x=Math.cos(a)*radius,y=Math.sin(a)*radius*.74;
    prismLens(x,y,15,unit);
    const tip=prismTube(x,y,27,Math.sin(a)*.42,unit);
    if(mode===2&&p>.34+i*.085)prismRay([tip,[87+p*125,tip[1]]],unit.colors[2],2.5);
    if(mode===3)prismRay([[x,y],[71+c*28,(i-1)*25]],unit.colors[0],2.2);
    if(mode===4&&p>.34+i*.06)prismRay([tip,[107+i*9,(i-1)*35],[151+p*59,0]],unit.colors[2],3.2);
  }
  if(mode===4&&p>.49)prismLens(151+p*59,0,8+c*13,unit);
}

function drawPrismCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={interference:prismCommandInterference,corridor:prismCommandCorridor,polar:prismCommandPolar,caustic:prismCommandCaustic,arch:prismCommandArch,corona:prismCommandCorona};
  render[unit.optArray](unit,mode,t,p,c);
  ctx.restore();
}
