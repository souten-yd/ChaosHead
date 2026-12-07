'use strict';

const nullCommand = [
  {id:'null-router', name:'ルーター・ノッチ', rank:'中ボス', mobility:'中継板・縦横スライド',
   origin:'複数の認証経路を束ねる中継局。道が途切れると中継板を一枚ずつ抜き、縦横を入れ替えて迂回路を敷く。',
   colors:['#afc6e7','#394c66','#ffdfa0'], command:'router', weapons:['分岐順射','経路折畳み','全線迂回照射']},
  {id:'null-checksum', name:'チェックサム・スティルト', rank:'中ボス', mobility:'三脚・区画跳躍',
   origin:'旧中央の照合試験に使われた歩行端末。三つの脚先がそれぞれ有効な床を探し、試験に通った点へ順に移る。',
   colors:['#b9d7b8','#3b594e','#facba9'], command:'stilt', weapons:['照合脚端射','空欄飛越','三点更新撃']},
  {id:'null-cipher', name:'サイファー・フロート', rank:'中ボス', mobility:'分割枠・軸交換',
   origin:'暗号区画の旧型案内機。二つの枠の中心軸を組み替え、片方が進む間ももう片方が区画の向きを記録する。',
   colors:['#d5b4e5','#594675','#c9fff4'], command:'cipher', weapons:['中軸双射','交換回避','交差鍵断ち']},
  {id:'null-rootvault', name:'ルート・ヴォールト', rank:'大ボス', mobility:'多層遮断枠・段階転位',
   origin:'居住環の認証原本を保管した移動隔離庫。原本の周囲に六つの遮断枠を再配置し、必要な通路だけを独立させる。',
   colors:['#b4b4cd','#403c55','#f8d989'], command:'vault', weapons:['枠別順送','鍵室移送','六枠・全経路切断']},
  {id:'null-switchframe',name:'スイッチフレーム',rank:'中ボス',mobility:'関節枠・交互開閉',
   origin:'障害が起きた通路の代替口を作る保守端末。左右の枠を交互に開き、片側を閉じている間にもう片側を前へ送る。',
   colors:['#a9c7c6','#405958','#ffe1a0'],command:'switchframe',weapons:['開口端射','片枠防壁','交互開口射']},
  {id:'null-keychain',name:'キー・カスケード',rank:'大ボス',mobility:'五連認証枠・順次転位',
   origin:'旧中央の照合鍵を離れた五区画で保管する移動庫。一枠ずつ移送し、残る四枠が経路を保持する。',
   colors:['#c4b7db','#4b415e','#f9d29c'],command:'keychain',weapons:['鍵枠順射','接続点退避','五枠・連鎖切断']},
  {id:'null-parity',name:'パリティ・シーソー',rank:'中ボス',mobility:'反転梁・交互接地',
   origin:'崩れた記録路で断片を照合する機体。中央軸を支えに片側ずつ着地し、反対側の探針を障害物の向こうへ送る。',
   colors:['#dda4a8','#493951','#c9f3ba'],command:'parity',weapons:['端点照射','先端跳び込み','反転鋏']},
  {id:'null-quarantine',name:'クォランティン・ドーム',rank:'大ボス',mobility:'可動隔離半殻・間欠転位',
   origin:'通信網に残る汚染記録を閉じ込める移動隔離庫。庫内を外へさらさないよう、半殻を交互に回して接続口だけを移す。',
   colors:['#9aa8dd','#2d304b','#f7ae75'],command:'quarantine',weapons:['弁口順射','半殻遮蔽','隔離区画・閉環照射']},
];

function nullCommandRouter(unit,mode,t,p,c,battle=false) {
  const sway=Math.sin(t*(mode===1?4.7:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*49):0,sway*5);
  nullSlab(-20,0,43,34,.03,unit);
  for(let i=0;i<4;i++) {
    const y=(i-1.5)*20;
    const x=18+sway*(i%2?1:-1)*(mode===1?23:7) + (mode===3?c*i*9:0);
    const angle=mode===3?c*Math.PI*.46*(i%2?1:-1):c*.13;
    nullSlab(x,y,50,11,angle,unit);
    if(mode===2&&p>.34+i*.08)nullLine([[x+25,y],[84+p*130-i*12,y]],unit.colors[2],2.4);
    if(mode===3)nullLine([[x,y],[x+c*22,y+c*14],[73+c*12,y]],unit.colors[0],1.8);
    if(mode===4&&p>.36){
      const turn=83+i*13;
      nullLine([[x+25,y],[turn,y],[turn,y*.43],[148+p*58,y*.43]],unit.colors[2],2.8);
    }
  }
}

function nullCommandStilt(unit,mode,t,p,c,battle=false) {
  const phase=t*(mode===1?5:1.8);
  const x=mode===1?(Math.floor(t*2.6)%3-1)*(battle?7:37):mode===3?Math.floor(p*3)*28:0;
  ctx.translate(x,Math.sin(phase)*4-(mode===3?c*26:0));
  nullSlab(-12,-15,57,25,0,unit);
  for(const [i,hip] of [-38,0,36].entries()) {
    const step=Math.sin(phase+i*tau/3);
    const foot=[hip+step*(mode===1?19:6),44-Math.max(0,step)*(mode===1?19:5)];
    nullLine([[hip*.4,-12],[hip+step*9,17],foot],unit.colors[0],4);
    nullSlab(...foot,18,8,step*.2,unit);
    if(mode===2&&p>.39)nullLine([[foot[0]+9,foot[1]],[62+p*133,foot[1]]],unit.colors[2],2.1);
    if(mode===4&&p>.36)nullBracket(91+i*35,foot[1]-c*18,14+c*5,13+c*10,unit);
  }
  if(mode===3)nullBracket(-x,-2,33,31,unit,.6);
}

function nullCommandCipher(unit,mode,t,p,c,battle=false) {
  const roll=t*(mode===1?3.5:1.8);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*42):mode===3?-c*49:0,Math.sin(t*2)*6);
  const centers=[[-29-c*26,-21],[30+c*25,21]];
  for(const [i,[x,y]] of centers.entries()){
    const side=i?1:-1;
    ctx.save();
    ctx.translate(x,y);
    ctx.rotate(side*(roll+c*(mode===3?2.2:.5)));
    nullBracket(0,0,25,19,unit);
    nullSlab(0,0,27,12,side*.15,unit);
    ctx.restore();
    if(mode===2&&p>.37)nullLine([[x+23,y],[81+p*127,y]],unit.colors[2],2.6);
    if(mode===3)nullLine([[x,y],[0,-y],[77+c*22,y*.39]],unit.colors[0],2.4);
    if(mode===4&&p>.35)nullLine([[x,y],[112,-y],[156+p*58,0]],unit.colors[2],3.2);
  }
}

function nullCommandVault(unit,mode,t,p,c,battle=false) {
  const pulse=Math.sin(t*(mode===1?3.7:1.8));
  const hop=mode===1?(Math.floor(t*2.5)%4-1.5)*(battle?8:23):0;
  ctx.translate(hop,pulse*6);
  nullSlab(-11,0,68,30,0,unit);
  for(let i=0;i<6;i++){
    const row=i<3?-1:1;
    const x=(i%3-1)*(36+c*11)+(mode===3?c*row*32:0);
    const y=row*(34+c*21)+Math.sin(t*2+i)*4;
    nullSlab(x,y,30,15,row*c*.32,unit);
    nullBracket(x,y,19,13,unit,.75);
    if(mode===2&&p>.35+i*.045)nullLine([[x+15,y],[80+p*123-i*13,y]],unit.colors[2],2.4);
    if(mode===3)nullLine([[x,y],[89+i*9,row*28],[95+i*10,row*39]],unit.colors[0],1.9);
    if(mode===4&&p>.37) {
      const cut=147+(p-.37)*105+i*5;
      nullLine([[x,y],[96+i*6,y*.8],[cut,row*21]],unit.colors[2],2.5);
      nullBracket(cut,row*21,11,16+c*9,unit);
    }
  }
}

function nullCommandSwitchframe(unit,mode,t,p,c,battle=false) {
  const cycle=t*(mode===1?4.2:2.1);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*44):0,Math.sin(cycle)*4);
  nullSlab(-18,0,53,27,.08,unit);
  for(const side of [-1,1]){
    const turn=Math.sin(cycle+side*Math.PI*.5);
    const x=19+turn*(mode===1?21:7)+c*21;
    const y=side*(28+c*(mode===3?-13:8));
    nullLine([[-11,side*7],[x-18,y], [x,y]],unit.colors[0],4);
    nullSlab(x,y,39,12,side*(turn*.37+c*.39),unit);
    nullBracket(x,y,22,13,unit);
    if(mode===2&&p>.41+side*.05)nullLine([[x+14,y],[81+p*123,y]],unit.colors[2],2.6);
    if(mode===4&&p>.35)nullLine([[x,y],[98+c*18,y*.42],[144+p*54,-y*.6]],unit.colors[2],3.1);
  }
  if(mode===3)nullSlab(69,0,12,26+c*39,.09,unit);
}

function nullCommandKeychain(unit,mode,t,p,c,battle=false) {
  const pulse=t*(mode===1?3.8:1.7);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*37):mode===3?-c*47:0,Math.sin(pulse)*6);
  const active=Math.floor(pulse)%5;
  const knots=[];
  for(let i=0;i<5;i++){
    const side=i%2?1:-1;
    const hop=mode===1&&i===active?23:0;
    const x=i*27-55+hop+c*(mode===3?side*21:i*7);
    const y=side*(29+c*12)+Math.sin(pulse+i)*6;
    nullSlab(x,y,29,15,side*c*.35,unit);
    nullBracket(x,y,18,13,unit);
    knots.push([x,y]);
    if(mode===2&&p>.35+i*.048)nullLine([[x+14,y],[85+p*127-i*12,y]],unit.colors[2],2.5);
    if(mode===4&&p>.35+i*.05)nullLine([[x,y],[107+i*7,side*31],[147+p*64,0]],unit.colors[2],3);
  }
  nullLine(knots,unit.colors[0],2);
  if(mode===3)nullBracket(79+c*42,0,20,34,unit);
}

function nullCommandParity(unit,mode,t,p,c,battle=false) {
  const swing=Math.sin(t*(mode===1?6:2))*(mode===1?.53:.16);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*43):mode===3?c*56:0,8);
  nullSlab(0,29,25,39,.1,unit);
  nullBracket(0,0,15,13,unit);
  for(const side of [-1,1]){
    ctx.save();
    ctx.rotate(swing+side*c*(mode===4?.68:-.24));
    nullSlab(side*28,0,56,11,0,unit);
    ctx.translate(side*57,0);
    ctx.rotate(side*(swing*.8+c*.76));
    nullSlab(0,11,13,29,0,unit);
    if(mode===2&&p>.4)nullLine([[5,12],[66+p*38,12]],unit.colors[2],2.5);
    if(mode===3)nullBracket(0,29,10,9,unit);
    ctx.restore();
  }
  if(mode===4&&p>.42){
    for(const side of [-1,1])nullLine([[54,side*32],[110+p*70,side*(1-p)*38],[125+p*70,0]],unit.colors[2],3);
  }
}

function nullCommandQuarantine(unit,mode,t,p,c,battle=false) {
  const transit=mode===1?(Math.floor(t*2.8)%4-1.5)*(battle?8:26):0;
  ctx.translate(transit,Math.sin(t*2)*5);
  nullBracket(0,0,21,24,unit);
  for(const side of [-1,1]){
    ctx.save();
    ctx.translate(side*(21+c*(mode===3?-16:14)),0);
    ctx.rotate(side*(Math.sin(t*(mode===1?4.7:1.7)+side)*.45+c*.64));
    for(let i=-1;i<=1;i++){
      const x=side*(36-Math.abs(i)*13), y=i*(28+c*10);
      nullSlab(x,y,34,13,side*i*.8,unit);
      if(mode===2&&p>.48+i*.08)nullLine([[x,y],[x+64+p*44,y]],unit.colors[2],2.2);
    }
    ctx.restore();
  }
  if(mode===3)nullBracket(40+c*32,0,21,41,unit);
  if(mode===4&&p>.39){
    for(const side of [-1,1])nullLine([[15,side*31],[91,side*47],[145+p*55,side*28],[159+p*55,0]],unit.colors[2],3.1);
    nullBracket(159+p*55,0,12,13,unit);
  }
}

function drawNullCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={router:nullCommandRouter,stilt:nullCommandStilt,cipher:nullCommandCipher,vault:nullCommandVault,switchframe:nullCommandSwitchframe,keychain:nullCommandKeychain,parity:nullCommandParity,quarantine:nullCommandQuarantine};
  render[unit.command](unit,mode,t,p,c);
  ctx.restore();
}
