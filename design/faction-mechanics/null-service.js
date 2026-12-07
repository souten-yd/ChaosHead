'use strict';

const nullService=[
  {id:'null-indexer', name:'インデクサー', rank:'機体', mobility:'索引点・間欠移動',
   origin:'旧認証網の索引を照合する端末。欠けた座標を避け、有効な索引点だけを踏んで前へ進む。',
   colors:['#a9d5d2','#324747','#ffd495'], route:'index', weapons:['索引短射','欠番を飛ばす','照合線断ち']},
  {id:'null-patch', name:'パッチ・ケージ', rank:'機体', mobility:'補修板・直交移動',
   origin:'分断された経路を仮接続する補修機。四枚の板が縦横に滑り、機体の中心を次の経路へ渡す。',
   colors:['#c3b4db','#494166','#d1ffeb'], route:'patch', weapons:['パッチ短射','仮経路再配置','四面封緘']},
  {id:'null-shutter', name:'シャッター・キー', rank:'機体', mobility:'回転枠・短距離転動',
   origin:'区画を閉じる回転栓。外枠だけを先に転がし、中央の認証器は常に同じ向きを保つ。',
   colors:['#aebed5','#394764','#ffc6a3'], route:'shutter', weapons:['窓口一点射','回転枠転撃','遮断輪開放']},
  {id:'null-echo', name:'エコー・クライアント', rank:'機体', mobility:'二重像・交互同期',
   origin:'途切れた端末を追跡する対の中継機。一方だけが先に座標を更新し、もう一方が追いついて通信を確かめる。',
   colors:['#ddadbe','#504051','#c8fde0'], route:'echo', weapons:['同期双射','一時遅延','二重経路折返し']},
  {id:'null-cursor', name:'カーソル・フォーク', rank:'機体', mobility:'レールと伸縮叉',
   origin:'誤接続を物理的に切り離す叉状端末。後部レールを固定し、二本の腕を別々に伸ばして区画を選ぶ。',
   colors:['#b6cba1','#3d5047','#fbead4'], route:'fork', weapons:['叉先短射','端子引き抜き','全区画切分け']},
  {id:'null-fold',name:'フォールド・レジスター',rank:'機体',mobility:'三枚の折り畳み板',
   origin:'曲がった配線路を通る記録端末。板を順に折って角を抜け、開き直して三つの座標を重ねる。',
   colors:['#c4b6df','#48415e','#ffe5ac'],route:'fold',weapons:['板端短射','折板防壁','三板座標重ね']},
  {id:'null-waymark',name:'ウェイマーク',rank:'機体',mobility:'地標・間欠跳躍',
   origin:'孤立した区画に道標を残す端末。機体より先に二つの標識を送り、返答が来た座標へ跳ぶ。',
   colors:['#a9c7bb','#394e50','#f8cfac'],route:'marker',weapons:['地標パルス','前標跳び','三標分断線']},
  {id:'null-capstan',name:'キャプスタン・キー',rank:'機体',mobility:'伸縮軸・固定端',
   origin:'切替器の奥に残った認証子を回収する端末。後端を固定し、前端だけを伸ばして対象を抜き取る。',
   colors:['#aebfe0','#424e68','#f7d982'],route:'capstan',weapons:['軸端短射','認証子引き戻し','全長切断']},
  {id:'null-gimbal',name:'ジンバル・サンプラー',rank:'機体',mobility:'偏心ジンバル・横滑り',
   origin:'傾いた中継塔で信号の方向を測った端末。外側の枠を傾けるたびに側面の浮揚器が進行方向を切り替える。',
   colors:['#9eb4e7','#303e5c','#f2b39c'],route:'gimbal',weapons:['測定窓短射','逆傾斜滑走','偏心周回射']},
  {id:'null-ratchet',name:'ラチェット・リーダー',rank:'機体',mobility:'片爪保持・尺取り歩行',
   origin:'垂直な記録棚を読む索引端末。前爪が棚に掛かってから後爪を放し、伸びた胴を引き寄せる。',
   colors:['#dfb590','#51404d','#aef5d5'],route:'ratchet',weapons:['読取針射','棚越え突進','逆爪連撃']},
  {id:'null-prune',name:'プルーン・メンダー',rank:'機体',mobility:'三段剪断枝・側転',
   origin:'重なって固まった導波路を切り分ける補修機。三段の剪断枝を順に開き、閉じた枝へ荷重を渡して側転する。',
   colors:['#c6df9a','#3d4c4f','#f5c5e7'],route:'prune',weapons:['剪枝片射','枝先巻き込み','三段切除']},
];

function serviceNullIndex(unit,mode,t,p,c,battle=false) {
  const step=Math.floor(t*(mode===1?4:1.4))%4;
  const x=mode===1?(battle?0:[-57,-18,21,63][step]):mode===3?Math.floor(p*3)*32:0;
  const y=[-5,9,1,-12][step];
  ctx.translate(x,y);
  nullSlab(0,0,57,18,.03,unit);
  for(let i=0;i<3;i++)nullSlab(-22+i*21,-19+c*(i-1)*10,14,11,0,unit);
  if(mode===1||mode===3)nullBracket(-x-22,-y,31,19,unit,.55);
  if(mode===2&&p>.37)nullLine([[41+p*132,-3],[57+p*132,-3]],unit.colors[2],3);
  if(mode===3)nullLine([[-x-24,15],[-x,15],[1,-11],[20,-11]],unit.colors[2]);
  if(mode===4&&p>.35)for(let i=0;i<3;i++){
    const cut=75+(p-.35)*158-i*14;
    nullLine([[cut,-35+i*13],[cut-13,33-i*8]],unit.colors[2],2.8);
  }
}

function serviceNullPatch(unit,mode,t,p,c,battle=false) {
  const pulse=Math.sin(t*(mode===1?5:2.3));
  ctx.translate(mode===1?(battle?0:Math.sin(t*1.9)*49):0,pulse*5);
  nullSlab(0,0,36,22,0,unit);
  for(let i=0;i<4;i++){
    const side=i%2?1:-1;
    const shift=pulse*(mode===1?17:5);
    const horizontal=i<2;
    const x=horizontal?side*(26+c*26):shift;
    const y=horizontal?-shift:side*(24+c*28);
    nullSlab(x,y,31,12,horizontal?Math.PI*.5:0,unit);
    if(mode===4&&p>.36)nullLine([[x,y],[101+i*10,y],[162+p*39,y*.4]],unit.colors[2],2.1);
  }
  if(mode===2&&p>.36)nullLine([[35+p*153,0],[50+p*153,0]],unit.colors[2],3.2);
  if(mode===3)nullBracket(65+c*15,0,18+c*18,21+c*14,unit);
}

function serviceNullShutter(unit,mode,t,p,c,battle=false) {
  const spin=t*(mode===1?4.8:mode===3?-6:1.8);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2.4)*51):mode===3?c*63:0,Math.sin(t*2)*4);
  ctx.save();
  ctx.rotate(spin);
  for(const side of [-1,1]){
    nullSlab(0,side*(28+c*9),58,10,0,unit);
    nullSlab(side*(28+c*9),0,11,53,0,unit);
  }
  ctx.restore();
  nullSlab(0,0,34,19,0,unit);
  if(mode===2&&p>.37)nullLine([[46+p*137,0],[67+p*137,0]],unit.colors[2],3);
  if(mode===3)nullLine([[-35,39],[23+c*38,39],[52+c*43,20]],unit.colors[2],2.2);
  if(mode===4&&p>.35){
    nullBracket(96+(p-.35)*126,0,27+c*9,33+c*8,unit);
    nullLine([[22,0],[100+(p-.35)*134,0]],unit.colors[2],4);
  }
}

function serviceNullEcho(unit,mode,t,p,c,battle=false) {
  const step=Math.floor(t*(mode===1?4.7:1.6));
  const offsets=[[-42+step%3*13,-21],[16+Math.max(0,step-1)%3*13,20]];
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*42):0,Math.sin(t*2)*3);
  for(const [i,[base,y]] of offsets.entries()){
    const x=base+(i===0?1:-1)*(mode===3?c*55:0);
    ctx.globalAlpha=i?.83:1;
    nullSlab(x,y,56,17,i*.05,unit);
    ctx.globalAlpha=1;
    if(mode===2&&p>.36)nullLine([[x+34+p*104,y],[x+52+p*104,y]],unit.colors[2],3);
    if(mode===3)nullLine([[x,y],[x+25,y],[77+c*31,y*.3]],unit.colors[2],1.8);
    if(mode===4&&p>.35)nullLine([[x+15,y],[96+17*i,-y],[153+p*57,0]],unit.colors[2],3.1);
  }
}

function serviceNullFork(unit,mode,t,p,c,battle=false) {
  const shift=Math.sin(t*(mode===1?5.2:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*48):0,shift*4);
  nullSlab(-28,0,43,27,0,unit);
  for(const side of [-1,1]) {
    const x=23+(mode===3?side*c*33:shift*8*side)+c*16;
    const y=side*(17+c*8);
    nullLine([[-21,side*7],[x-12,y],[x,y]],unit.colors[0],3);
    nullSlab(x,y,35+c*14,10,side*.09,unit);
    if(mode===2&&p>.38)nullLine([[x+32+p*112,y],[x+49+p*112,y]],unit.colors[2],2.1);
    if(mode===3)nullLine([[x,y],[101-c*21,y],[112-c*18,0]],unit.colors[2],2.4);
    if(mode===4&&p>.36)nullLine([[x,y],[103,y],[154+p*55,side*40]],unit.colors[2],3.5);
  }
}

function serviceNullFold(unit,mode,t,p,c,battle=false) {
  const wave=Math.sin(t*(mode===1?5:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*50):0,wave*5);
  let x=-48,y=0;
  for(let i=0;i<3;i++){
    const angle=(i-1)*(wave*.42+c*(mode===3?1.1:.38));
    const end=[x+36*Math.cos(angle),y+36*Math.sin(angle)];
    nullSlab((x+end[0])/2,(y+end[1])/2,36,17,angle,unit);
    if(mode===4&&p>.35)nullLine([end,[93+i*11,25-i*25],[155+p*51,0]],unit.colors[2],3);
    [x,y]=end;
  }
  if(mode===2&&p>.38)nullLine([[x+18+p*129,y],[x+33+p*129,y]],unit.colors[2],2.8);
  if(mode===3)nullBracket(x+26,y,15,22+c*18,unit);
}

function serviceNullMarker(unit,mode,t,p,c,battle=false) {
  const tick=Math.floor(t*(mode===1?4.2:1.8))%3;
  const jump=mode===1?(tick-1)*(battle?10:42):mode===3?Math.floor(p*3)*27:0;
  const y=[-9,10,2][tick];
  ctx.translate(jump,y);
  nullSlab(0,0,55,20,0,unit);
  for(const side of [-1,1]) {
    const mark=side*(37+c*31);
    nullBracket(mark,side*24,11,14,unit,.8);
    if(mode===4&&p>.36)nullLine([[mark,side*24],[104,side*42],[153+p*54,side*14]],unit.colors[2],2.8);
  }
  if(mode===2&&p>.37)nullLine([[49+p*132,0],[64+p*132,0]],unit.colors[2],2.8);
  if(mode===3)nullBracket(-jump-27,-y,23,24,unit,.65);
}

function serviceNullCapstan(unit,mode,t,p,c,battle=false) {
  const stroke=Math.sin(t*(mode===1?4.8:2.1));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*43):0,stroke*4);
  nullSlab(-38,0,35,34,.04,unit);
  for(const side of [-1,1]) {
    const x=17+stroke*9+c*43;
    const y=side*(13+c*6);
    nullLine([[-31,side*7],[x,y]],unit.colors[0],4);
    nullSlab(x,y,25,10,side*.22,unit);
    if(mode===4&&p>.36)nullLine([[x,y],[86,side*28],[151+p*56,0]],unit.colors[2],3);
  }
  if(mode===2&&p>.36)nullLine([[49+p*139,0],[63+p*139,0]],unit.colors[2],2.5);
  if(mode===3)nullLine([[54,4],[143-c*48,6]],unit.colors[2],3.4);
}

function serviceNullGimbal(unit,mode,t,p,c,battle=false) {
  const pitch=Math.sin(t*(mode===1?5:1.8));
  ctx.translate(mode===1?(battle?0:pitch*45):mode===3?-c*53:0,-14+pitch*5);
  ctx.save();
  ctx.rotate(pitch*.39+c*.67);
  for(const side of [-1,1]){
    nullSlab(0,side*27,50,9,0,unit);
    nullSlab(side*26,0,10,43,0,unit);
    if(mode===4&&p>.37)nullLine([[26,side*27],[83+p*65,side*43],[123+p*62,side*9]],unit.colors[2],2.8);
  }
  ctx.restore();
  nullSlab(0,0,25,17,-pitch*.24,unit);
  if(mode===2&&p>.38)nullLine([[28+p*123,-2],[46+p*123,-2]],unit.colors[2],2.5);
  if(mode===3)nullLine([[-36,27],[15,28],[54+c*51,12]],unit.colors[2],2);
}

function serviceNullRatchet(unit,mode,t,p,c,battle=false) {
  const gait=(1+Math.sin(t*(mode===1?6:2)))/2;
  const stretch=(mode===1?gait*23:gait*5)+c*(mode===3?27:8);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*45):mode===3?c*58:0,12);
  nullSlab(0,-10,55+stretch,18,0,unit);
  for(const side of [-1,1]){
    const x=side*(25+stretch);
    const y=25-(side===1?gait:1-gait)*(mode===1?20:7);
    nullLine([[side*14,-9],[x,y-16],[x+12,y]],unit.colors[0],4);
    nullSlab(x+11,y,19,11,side*(gait-.5)*.8,unit);
    if(mode===4&&p>.37)nullLine([[x+12,y],[96+p*63,y-26],[118+p*61,y+2]],unit.colors[2],3);
  }
  if(mode===2&&p>.37)nullLine([[37+p*127,-10],[53+p*127,-10]],unit.colors[2],2.6);
  if(mode===3)nullLine([[28+stretch,15],[71+c*35,22]],unit.colors[2],4);
}

function serviceNullPrune(unit,mode,t,p,c,battle=false) {
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*42):0,7);
  const spin=t*(mode===1?3.9:.56);
  nullBracket(0,0,13,12,unit);
  for(let i=0;i<3;i++){
    ctx.save();
    ctx.rotate(spin+i*tau/3);
    nullSlab(15,0,28,12,0,unit);
    ctx.translate(28,0);
    ctx.rotate(Math.sin(t*4-i)*.28+c*(mode===3?1.9:.48));
    nullSlab(13,0,26,8,.08,unit);
    ctx.restore();
    if(mode===4&&p>.34+i*.095){
      const x=79+p*98-i*17;
      nullLine([[x,36],[x+14,0],[x+6,-43]],unit.colors[2],3);
    }
  }
  if(mode===2&&p>.38)nullLine([[37+p*127,0],[53+p*127,-4]],unit.colors[2],2.5);
  if(mode===3)nullBracket(92-c*33,0,15,25+c*13,unit);
}

function drawNullService(unit,mode,t){
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3, c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={index:serviceNullIndex,patch:serviceNullPatch,shutter:serviceNullShutter,echo:serviceNullEcho,fork:serviceNullFork,fold:serviceNullFold,marker:serviceNullMarker,capstan:serviceNullCapstan,gimbal:serviceNullGimbal,ratchet:serviceNullRatchet,prune:serviceNullPrune};
  render[unit.route](unit,mode,t,p,c);
  ctx.restore();
}
