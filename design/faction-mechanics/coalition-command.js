'use strict';

const coalitionCommand=[
  {id:'ally-breakwater',name:'ブレイクウォーター',rank:'中ボス',mobility:'独立輪・防壁展開',
   origin:'堤防が壊れた地区で水をそらす緊急車。底部の車輪を開いて踏ん張り、二枚の壁を水の向きに合わせる。',
   colors:['#adcbdd','#425f73','#ffd186'], rescueBoss:'barrier',weapons:['壁間援護射','二枚防壁','堤防押し出し']},
  {id:'ally-span',name:'スパン・ランナー',rank:'中ボス',mobility:'伸縮橋脚・三段架橋',
   origin:'入り江に孤立した集落を結ぶ架橋機。先端の橋脚を伸ばして接地し、その支点まで車体を送る。',
   colors:['#c9d3ba','#505f55','#ffc889'], rescueBoss:'span',weapons:['橋端援護射','橋脚先行','三段跳ね橋']},
  {id:'ally-pulley',name:'ハーバー・プーリー',rank:'中ボス',mobility:'巻胴・旋回曳航',
   origin:'救護艇を波の外へ曳く港湾作業機。上部の巻胴を回して手前の艇を固定しながら、別の索で沖側を引く。',
   colors:['#d9bcaa','#5e555d','#b8f0cf'], rescueBoss:'pulley',weapons:['曳航線短射','二索引き戻し','巻胴交差締め']},
  {id:'ally-airbridge',name:'エアブリッジ・アーク',rank:'大ボス',mobility:'四基傾転・搬送台分離',
   origin:'道路の落ちた地区へ搬送台を降ろす輸送機。前後で二基ずつ推進角を変え、台を水平に保ったまま空中で荷を渡す。',
   colors:['#abbce5','#454d70','#ffdfaa'], rescueBoss:'airbridge',weapons:['四基援護射','分離台防壁','空路展開・全翼掃射']},
  {id:'ally-quayside',name:'キーサイド・レスキュー',rank:'中ボス',mobility:'交互接地・双吊り腕',
   origin:'崩れた岸壁で救難艇を引き上げる車両。支持脚を下ろし、二本の吊り腕を別々に伸ばして艇の傾きを直す。',
   colors:['#bfcebe','#495e57','#ffdb8e'],rescueBoss:'quay',weapons:['吊り腕援護射','救難索引き寄せ','双腕救出反動撃']},
  {id:'ally-harbor',name:'ハーバー・アセンブラー',rank:'大ボス',mobility:'三連浮台・桟橋展開',
   origin:'港を失った集落に桟橋を運ぶ救難艦。三枚の浮台を開き、連結桁の角度を変えて波を受け流す。',
   colors:['#afc4da','#405d72','#ffcf92'],rescueBoss:'harbor',weapons:['浮台順射','防波桟橋','三連展開・水路掃射']},
];

function coalitionBarrier(unit,mode,t,p,c) {
  const sway=Math.sin(t*(mode===1?4.4:1.9));
  ctx.translate(mode===1?Math.sin(t*2)*43:0,sway*4);
  humanPanel(unit,-14,0,95,33);
  for(const side of [-1,1]){
    const x=side*(34+c*13);
    humanRod(unit,side*27,10,x,29,9);
    humanWheel(unit,x,35,t*(mode===1?5.7:1.8));
    const wall=53+(mode>=3?c*18:0);
    humanPanel(unit,wall,side*(20+c*12),21,32,side*(.22+c*.44));
    if(mode===4&&p>.36)humanBurst(unit,wall+(p-.36)*146,side*24,26,7);
  }
  if(mode===2&&p>.37)humanBurst(unit,62+p*137,0,19,4);
  if(mode===3)humanPanel(unit,77,0,12,35+c*48,c*.13);
}

function coalitionSpan(unit,mode,t,p,c) {
  const walk=Math.sin(t*(mode===1?5.5:2));
  const extend=mode>=3?c*43:walk*8;
  ctx.translate(mode===1?Math.sin(t*2)*42:mode===3?c*41:0,walk*4);
  humanPanel(unit,-29,9,66,30);
  for(const x of [-50,-12])humanWheel(unit,x,31,t*(mode===1?6.6:1.7));
  let end=[-34,-6];
  for(let i=0;i<3;i++){
    const next=[end[0]+30+extend/3,end[1]-Math.max(0,i-1)*c*16];
    humanRod(unit,...end,...next,11);
    end=next;
  }
  humanRod(unit,...end,end[0]+18,40,8);
  humanPanel(unit,end[0]+18,44,25,9);
  if(mode===2&&p>.37)humanBurst(unit,end[0]+(p-.37)*153,end[1],19,4);
  if(mode===3)humanPanel(unit,end[0]+23,39,26,10,c*.28);
  if(mode===4&&p>.36)for(let i=0;i<3;i++)humanBurst(unit,end[0]+(p-.36)*132-i*15,-26+i*12,24,6);
}

function coalitionPulley(unit,mode,t,p,c) {
  const bob=Math.sin(t*(mode===1?4.3:1.8));
  ctx.translate(mode===1?Math.sin(t*2)*49:0,bob*6);
  humanPanel(unit,-17,10,96,25);
  for(const side of [-1,1]){
    const lift=side*26;
    ctx.save();
    ctx.translate(-15,lift);
    ctx.rotate(t*side*(mode>=3?4.6:2));
    for(const x of [-12,12])humanWheel(unit,x,0,t);
    ctx.restore();
    humanRod(unit,-15,lift,34,lift*.78,7);
    if(mode>=3)humanRod(unit,36,lift*.78,164-c*59,mode===3?lift*.31:-lift*.9,3);
    if(mode===4&&p>.37)humanPanel(unit,164-c*59,-lift*.9,19,13,side*.26);
  }
  if(mode===2&&p>.38)humanBurst(unit,49+p*137,2,22,4);
}

function coalitionAirbridge(unit,mode,t,p,c) {
  const wave=Math.sin(t*(mode===1?4.2:2.1));
  ctx.translate(mode===1?Math.sin(t*2)*43:0,wave*(mode===1?17:6));
  humanPanel(unit,-13,0,107,33);
  for(let i=0;i<4;i++){
    const x=(i%2?1:-1)*41;
    const y=(i<2?-1:1)*(31+c*13);
    humanRod(unit,x,0,x,y,8);
    humanPanel(unit,x,y,38,13,(i<2?-1:1)*(wave*.21+c*.38));
    if(mode===2&&p>.35+i*.045)humanBurst(unit,x+31+p*126,y,16,4);
    if(mode===4&&p>.34)humanRod(unit,x,y,158+p*49,y*.73,3.4);
  }
  const podY=21+(mode===3?c*41:0);
  humanRod(unit,-10,4,-10,podY,6);
  humanPanel(unit,-10,podY,76,19,mode===3?c*.51:0);
  if(mode===3)humanPanel(unit,86,11,13,32+c*46,c*.12);
}

function coalitionQuay(unit,mode,t,p,c) {
  const stride=Math.sin(t*(mode===1?5.4:2));
  ctx.translate(mode===1?Math.sin(t*2)*41:0,stride*4);
  humanPanel(unit,-17,3,91,27);
  for(const side of [-1,1]){
    const x=side*(36+c*12);
    humanRod(unit,side*20,10,x,40+side*stride*7,8);
    humanPanel(unit,x,40+side*stride*7,24,8);
    const elbow=[23+c*11,side*(25+stride*4)];
    const tip=[61+c*29,side*19];
    humanRod(unit,3,side*8,...elbow,8);
    humanRod(unit,...elbow,...tip,6);
    if(mode===2&&p>.4+side*.06)humanBurst(unit,tip[0]+p*128,tip[1],16,4);
    if(mode===3)humanRod(unit,...tip,161-c*57,side*16,3.2);
    if(mode===4&&p>.36)humanBurst(unit,tip[0]+(p-.36)*145,tip[1],26,7);
  }
}

function coalitionHarbor(unit,mode,t,p,c) {
  const swell=Math.sin(t*(mode===1?4.6:2));
  ctx.translate(mode===1?Math.sin(t*2)*37:0,swell*6);
  const points=[];
  for(let i=0;i<3;i++){
    const x=(i-1)*(54+c*14);
    const y=Math.sin(t*3-i)*6+(i-1)*c*(mode===3?19:9);
    points.push([x,y]);
    humanPanel(unit,x,y,56,26,(i-1)*(swell*.18+c*.24));
    humanPanel(unit,x,y+16,42,9);
    if(mode===2&&p>.35+i*.07)humanBurst(unit,x+33+p*128,y,16,5);
    if(mode===4&&p>.35+i*.06)humanRod(unit,x,y,149+p*53,(i-1)*28,3.7);
  }
  for(let i=1;i<points.length;i++)humanRod(unit,...points[i-1],...points[i],5);
  if(mode===3)humanPanel(unit,76+c*15,0,13,38+c*43,.24*c);
}

function drawCoalitionCommand(unit,mode,t){
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3,c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={barrier:coalitionBarrier,span:coalitionSpan,pulley:coalitionPulley,airbridge:coalitionAirbridge,quay:coalitionQuay,harbor:coalitionHarbor};
  render[unit.rescueBoss](unit,mode,t,p,c);
  ctx.restore();
}
