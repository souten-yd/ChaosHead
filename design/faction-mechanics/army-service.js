'use strict';

const armyService=[
  {id:'army-bollard',name:'ボラード',rank:'機体',mobility:'短脚・遮蔽柱',
   origin:'旧軍検問で車線を分けた小型機。短脚で移動し、停止すると遮蔽柱を伸ばして通路を狭める。',
   colors:['#c5b3b3','#524650','#ffc49c'], patrolRig:'bollard',weapons:['柱間短射','遮蔽柱固定','車線閉鎖撃']},
  {id:'army-arcwheel',name:'アークホイール',rank:'機体',mobility:'弧形車輪・横移動',
   origin:'隔離線に沿って巡回する弧形輪の警備機。外輪を倒して車体を滑らせ、遮蔽窓を進行方向へ向ける。',
   colors:['#a6b3cb','#444a61','#fac3a5'], patrolRig:'arcwheel',weapons:['遮蔽窓短射','偏芯急転','弧輪突撃']},
  {id:'army-fencepost',name:'フェンスポスト',rank:'機体',mobility:'四輪・折畳み柵',
   origin:'仮設検問を据える車両。折り畳んだ柵を側面から展開し、展開中は前後の車輪を固定する。',
   colors:['#b9b0a1','#62544e','#f8d580'], patrolRig:'fence',weapons:['柵端短射','側柵防壁','折柵挟撃']},
  {id:'army-overwatch',name:'オーバーウォッチ',rank:'機体',mobility:'偏向浮上・旋回監視',
   origin:'地表へ降りずに検問線を読む浮上端末。二基の偏向翼を回して、その場から斜め後ろへ退く。',
   colors:['#a6ccc9','#3d5866','#ffa98d'], patrolRig:'watch',weapons:['監視線短射','斜後退射','三角監視掃射']},
  {id:'army-coupler',name:'コンボイ・カプラー',rank:'機体',mobility:'二連履帯・旋回連結器',
   origin:'護送隊の間に入る連結車。後車を固定点にして前車だけを横へ振り、隊列の切れ目を押さえる。',
   colors:['#bcb2d6','#504660','#ffd78a'], patrolRig:'coupler',weapons:['連結車短射','護送索引き','二車体突き回し']},
  {id:'army-visor',name:'バイザー・ライン',rank:'機体',mobility:'遮蔽面開閉・短脚',
   origin:'通路の監視窓を移設する端末。上下の遮蔽面を畳んで通過し、停止と同時に窓を切り替える。',
   colors:['#c8b3ba','#534451','#ffd793'],patrolRig:'visor',weapons:['窓間短射','二面閉鎖','遮蔽脇交差射']},
  {id:'army-buttress',name:'デッドボルト',rank:'機体',mobility:'三点支柱・短距離踏込',
   origin:'傾いた検問架台を固定する機体。三本の支柱で荷重を受け、一点を外して次の位置へ踏み込む。',
   colors:['#b6c1a8','#485448','#ffbd93'],patrolRig:'bolt',weapons:['支柱側短射','支点送り','三点固定反動撃']},
  {id:'army-traverse',name:'トラバース・アイ',rank:'機体',mobility:'回転架台・側方浮上',
   origin:'封鎖区画を見回る浮上端末。胴を横に流したまま架台を回し、見失った車線を探し直す。',
   colors:['#acbfda','#424c69','#ffe3a4'],patrolRig:'traverse',weapons:['架台短射','逆回転退避','連続走査射']},
];

function armyBollard(unit,mode,t,p,c,battle=false) {
  const gait=Math.sin(t*(mode===1?6.2:2.1));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*44):0,gait*4);
  for(const side of [-1,1]){
    const x=side*(24+gait*13);
    humanRod(unit,side*16,9,x,45,10);
    humanPanel(unit,x,45,27,9);
  }
  humanPanel(unit,0,0,70,31);
  for(const x of [-24,23]){
    const y=-15-c*(mode===3?36:15);
    humanRod(unit,x,-7,x,y,12);
    humanPanel(unit,x,y,17,12);
  }
  if(mode===2&&p>.37)humanBurst(unit,45+p*140,-5,19,4);
  if(mode===3)humanPanel(unit,52,-11,15,25+c*46);
  if(mode===4&&p>.35)for(let i=0;i<3;i++)humanBurst(unit,55+(p-.35)*164-i*13,i*17-18,25,6);
}

function armyArcwheel(unit,mode,t,p,c,battle=false) {
  const lean=Math.sin(t*(mode===1?5.2:1.9));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*49):mode===3?c*62:0,lean*5);
  ctx.rotate(lean*.09+(mode===3?c*.47:0));
  ctx.save();
  ctx.rotate(t*(mode===1?5.9:2.2));
  ctx.strokeStyle=unit.colors[0];
  ctx.lineWidth=7;
  ctx.beginPath();
  ctx.arc(0,0,38,-.64,4.8);
  ctx.stroke();
  for(const y of [-26,26])humanPanel(unit,9,y,22,12);
  ctx.restore();
  humanPanel(unit,2,1,58,28);
  humanPanel(unit,25,-2,14,11+c*6);
  if(mode===2&&p>.39)humanBurst(unit,44+p*143,-3,17,4);
  if(mode===3)humanBurst(unit,-47-c*24,29,19,5);
  if(mode===4&&p>.36)humanBurst(unit,58+(p-.36)*175,4,35,9);
}

function armyFence(unit,mode,t,p,c,battle=false) {
  const turn=Math.sin(t*(mode===1?4.6:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*43):0,turn*4);
  for(const [i,x] of [-43,-15,16,42].entries())humanWheel(unit,x,28,t*(mode===1?6.3:1.7)+i);
  humanPanel(unit,-5,6,102,29);
  for(const side of [-1,1]){
    const y=side*(19+c*17);
    humanRod(unit,12,side*5,46,y,7);
    humanPanel(unit,48,y,50,11,side*(.43+c*.77));
    if(mode===4&&p>.36)humanRod(unit,58,y,120+p*65,side*(29-c*18),4);
  }
  if(mode===2&&p>.38)humanBurst(unit,52+p*125,-5,18,5);
  if(mode===3)humanPanel(unit,76,0,11,41+c*38,c*.1);
}

function armyWatch(unit,mode,t,p,c,battle=false) {
  const yaw=Math.sin(t*(mode===1?4.6:2.1));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*51):mode===3?-c*57:0,yaw*(mode===1?23:7));
  humanPanel(unit,0,0,72,26,yaw*.11);
  for(const side of [-1,1]){
    const tip=[-18+c*8,side*(35+yaw*8)];
    humanRod(unit,-11,side*5,...tip,8);
    humanPanel(unit,...tip,35,13,side*(.26+c*.78));
    if(mode===3)humanBurst(unit,tip[0]-30-c*18,tip[1],15,5);
  }
  if(mode===2&&p>.38)humanBurst(unit,44+p*148,2,21,4);
  if(mode===4&&p>.36)for(const y of [-25,0,25])humanRod(unit,36,0,135+p*74,y,3.1);
}

function armyCoupler(unit,mode,t,p,c,battle=false) {
  const slip=Math.sin(t*(mode===1?5:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*42):mode===4?c*32:0,slip*5);
  for(const side of [-1,1]){
    ctx.save();
    ctx.translate(side*(39+c*12),side*slip*8);
    ctx.rotate(side*(slip*.18+(mode===4?c*.51:0)));
    ironTrack(0,12,55,t*(mode===1?41:7),unit);
    humanPanel(unit,0,-1,58,23);
    ctx.restore();
  }
  humanRod(unit,-25,0,27,slip*8,7);
  if(mode===2&&p>.36)humanBurst(unit,69+p*126,-6,17,4);
  if(mode===3)humanRod(unit,67,5,178-c*60,26,3);
  if(mode===4&&p>.36)for(let i=0;i<3;i++)humanBurst(unit,70+(p-.36)*150-i*13,i*11-4,24,6);
}

function armyVisor(unit,mode,t,p,c,battle=false) {
  const stride=Math.sin(t*(mode===1?6:2.1));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*43):0,stride*4);
  for(const side of [-1,1]){
    const x=side*24+stride*side*(mode===1?16:5);
    humanRod(unit,side*16,12,x,45,9);
    humanPanel(unit,x+4,47,26,8);
    const y=side*(24+(mode===3?-c*16:c*12));
    humanPanel(unit,51,y,24,26,side*(.25+c*.52));
    if(mode===4&&p>.35)humanRod(unit,51,y,154+p*55,side*9,3.4);
  }
  humanPanel(unit,-9,0,79,35);
  if(mode===2&&p>.37)humanBurst(unit,59+p*133,0,18,4);
  if(mode===3)humanPanel(unit,67,0,12,22+c*39);
}

function armyBolt(unit,mode,t,p,c,battle=false) {
  const step=t*(mode===1?5.7:2.1);
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*40):mode===3?c*61:0,Math.sin(step)*4);
  humanPanel(unit,-9,-7,85,29);
  for(const [i,x] of [-40,0,40].entries()){
    const stride=Math.sin(step+i*tau/3);
    const foot=[x+stride*(mode===1?17:6),46+c*5-Math.max(0,stride)*(mode===1?13:3)];
    humanRod(unit,x*.67,3,...foot,11);
    humanPanel(unit,...foot,23,9);
    if(mode===4&&p>.36)humanBurst(unit,69+(p-.36)*147-i*13,25+i*9,22,5);
  }
  if(mode===2&&p>.38)humanBurst(unit,46+p*140,-8,18,4);
  if(mode===3)humanBurst(unit,-47-c*25,42,19,4);
}

function armyTraverse(unit,mode,t,p,c,battle=false) {
  const sway=Math.sin(t*(mode===1?4.4:2));
  ctx.translate(mode===1?(battle?0:Math.sin(t*2)*53):mode===3?-c*55:0,sway*(mode===1?18:6));
  humanPanel(unit,-8,0,87,28,sway*.13);
  const angle=mode===3?-c*1.21:sway*.36+c*.19;
  const tip=[17+51*Math.cos(angle),51*Math.sin(angle)];
  humanRod(unit,17,0,...tip,11);
  humanPanel(unit,...tip,17,13,angle);
  if(mode===2&&p>.37)humanBurst(unit,tip[0]+p*128,tip[1],18,4);
  if(mode===3)humanBurst(unit,-52-c*24,14,22,5);
  if(mode===4&&p>.35)for(let i=0;i<3;i++)humanRod(unit,...tip,153+p*54,(i-1)*29+sway*11,3);
}

function drawArmyService(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3,c=mode>=2?Math.sin(p*Math.PI)**2:0;
  const render={bollard:armyBollard,arcwheel:armyArcwheel,fence:armyFence,watch:armyWatch,coupler:armyCoupler,visor:armyVisor,bolt:armyBolt,traverse:armyTraverse};
  render[unit.patrolRig](unit,mode,t,p,c);
  ctx.restore();
}
