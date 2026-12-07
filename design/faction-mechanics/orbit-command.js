'use strict';

const orbitCommand=[
  {id:'orbit-quarantine',name:'クアランティン',rank:'中ボス',mobility:'双環・姿勢反転',
   origin:'軌道港の検疫門。外環を傾けて進路を選び、内環だけで検査対象を捕捉する。',
   colors:['#b4e7ee','#354d61','#ffe883'], station:'gate',weapons:['環内短射','検疫閉鎖','二軸隔離']},
  {id:'orbit-winch',name:'ドラグライン',rank:'中ボス',mobility:'独立巻胴・横行',
   origin:'漂流貨物を二本の索で曳く船。左右の巻き上げ量を変え、船体に当てずに貨物を回す。',
   colors:['#fac8a2','#504956','#adf4de'], station:'winch',weapons:['張力針','交差曳航','巻胴総引き']},
  {id:'orbit-thermal',name:'ラジエント・キール',rank:'中ボス',mobility:'放熱翼・噴射制動',
   origin:'居住環の昼夜境界で温度差を逃がした冷却艇。放熱翼を折ると急加速ができるが、先に溜めた熱を吐き出す。',
   colors:['#e6acaa','#573c5b','#fff3b6'], station:'radiator',weapons:['熱交換短射','翼閉塞ブレーキ','熱容量放出']},
  {id:'orbit-eclipse',name:'エクリプス・リレー',rank:'大ボス',mobility:'分割鏡面・三軸転回',
   origin:'夜側の居住区へ日照を渡した大型鏡艦。船体を分け、三枚の鏡を別々に転回させて光路を組み直す。',
   colors:['#c5c8fb','#394260','#c9fceb'], station:'eclipse',weapons:['縁鏡順射','影面遷移','三鏡・日照再配分']},
  {id:'orbit-drydock',name:'ドライドック・グランド',rank:'大ボス',mobility:'四係留腕・胴体送り',
   origin:'居住環から外せる移動船渠。前の二腕を掛け直して胴体を送り、停泊時は四腕を使って荷重を受ける。',
   colors:['#b5cec4','#3c5260','#ffda93'],station:'drydock',
   weapons:['係留口順射','四腕固定','船渠開口・十字射']},
  {id:'orbit-turntable',name:'ターンテーブル・ポート',rank:'中ボス',mobility:'旋回荷台・三支点',
   origin:'軌道港で貨物を別の桟橋へ渡す移動台。三つの支点の間で上部だけを旋回させる。',
   colors:['#c9badd','#504968','#cbffe0'],station:'turntable',
   weapons:['台端短射','荷台巻き戻し','三支点掃射']},
  {id:'orbit-counterweight',name:'カウンターウェイト・アーク',rank:'大ボス',mobility:'回転梁・対向錘',
   origin:'居住環へ資材を渡す回転架台。伸縮梁の両端で錘を逆方向に送り、架台の回転を急に止めずに貨物を降ろす。',
   colors:['#a5bddc','#3d4b65','#ffdf9f'],station:'counterweight',weapons:['梁端交互射','偏荷重引戻し','対向錘・弧状掃射']},
  {id:'orbit-vectorbank',name:'ベクトル・バンク',rank:'中ボス',mobility:'三基独立推進・急制動',
   origin:'大型コンテナの進路を調整する港湾艇。三基の推進器を別々に回し、船体を横向きに保ったまま制動する。',
   colors:['#bed3c1','#425753','#fbc797'],station:'vectorbank',weapons:['推進口短射','逆推力退避','三軸偏向射']},
];

function orbitRim(unit,x,y,r1,r2,angle,turn) {
  const [edge,base,light]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  ctx.beginPath();
  ctx.ellipse(0,0,r1,r2,0,.24,Math.PI*2-.24);
  ctx.strokeStyle=base;
  ctx.lineWidth=10;
  ctx.stroke();
  ctx.strokeStyle=edge;
  ctx.lineWidth=2.5;
  ctx.stroke();
  for(let i=0;i<4;i++){
    const a=turn+i*Math.PI/2;
    const px=Math.cos(a)*r1, py=Math.sin(a)*r2;
    servicePanel(unit,px,py,16,9,a+Math.PI/2);
    ctx.fillStyle=light;
    ctx.fillRect(px-2,py-2,4,4);
  }
  ctx.restore();
}

function commandGate(unit,mode,t,p,c) {
  const tilt=Math.sin(t*(mode===1?4:2));
  ctx.translate(mode===1?Math.sin(t*2)*60:0,tilt*9);
  orbitRim(unit,-14,0,62,34,tilt*.44+c*.42,t*2);
  orbitRim(unit,11+c*16,0,33,23-c*10,-tilt*.58-c*.31,-t*3);
  servicePanel(unit,16,0,43,15);
  if(mode===2&&p>.36)servicePanel(unit,59+p*137,0,19,5);
  if(mode===3)for(const side of [-1,1]){
    serviceLine(unit,[[29,side*27],[102+c*51,side*(28-c*20)],[153,0]],2.7);
  }
  if(mode===4&&p>.32) {
    orbitRim(unit,104+p*111,0,17+c*18,33-c*11,p*2.1,t*2);
    serviceLine(unit,[[17,0],[104+p*111,0]],3.3);
  }
}

function commandWinch(unit,mode,t,p,c) {
  const oscillate=Math.sin(t*(mode===1?5:2.3));
  ctx.translate(mode===1?Math.sin(t*1.8)*48:0,oscillate*4);
  servicePanel(unit,-22,0,68,49);
  for(const side of [-1,1]){
    const y=side*28;
    const offset=side*oscillate*(mode===1?15:5);
    orbitRim(unit,offset,y,15,11,0,side*t*4);
    servicePanel(unit,20+offset,y,24,12);
    if(mode>=3) {
      const hook=[163-c*(mode===4?71:39),side*(mode===4?18:39)];
      serviceLine(unit,[[12+offset,y],[104,side*(mode===4?42:11)],hook],2.5);
      servicePanel(unit,...hook,17,12,side*.42);
    }
  }
  if(mode===2&&p>.37)servicePanel(unit,55+p*147,7,23,4);
}

function commandRadiator(unit,mode,t,p,c) {
  const swing=Math.sin(t*(mode===1?3.2:1.6));
  ctx.translate(mode===1?Math.sin(t*2.2)*57:mode===3?-c*58:0,swing*7);
  servicePanel(unit,0,0,94,21,-.03);
  for(const side of [-1,1]){
    const half=side*(27+12*swing-(mode===3?c*23:0));
    servicePanel(unit,-15,half,62,16,side*(.22+(mode===3?c*.38:0)));
    servicePanel(unit,-39,half+side*11,42,12,side*.24);
    for(let i=0;i<4;i++)serviceLine(unit,[[-38+i*10,half-3],[-42+i*10,half+7]],1);
    if(mode===3)serviceLine(unit,[[-51,half],[-81-c*23,half+side*13]],3.1);
    if(mode===4&&p>.38)serviceLine(unit,[[26,half],[91,half+side*c*19],[132+p*82,side*c*40]],3.9);
  }
  if(mode===2&&p>.39)servicePanel(unit,49+p*154,-4,17,7);
}

function commandEclipse(unit,mode,t,p,c) {
  const slow=Math.sin(t*(mode===1?3:1.6));
  const separation=mode===1?slow*24:mode>=3?c*50:0;
  ctx.translate(mode===1?Math.sin(t*1.8)*47:0,slow*6);
  servicePanel(unit,-23,0,79,37);
  const mirrors=[[-44-separation*.5,-42],[-10,-4],[34+separation,41]];
  for(const [i,[x,y]] of mirrors.entries()){
    const tilt=(i-1)*.35+slow*.24+c*(i-1)*.6;
    servicePanel(unit,x,y,63-i*6,16,tilt);
    servicePanel(unit,x-17,y+7,25,7,tilt);
    if(mode===2&&p>.37+i*.07)servicePanel(unit,x+45+p*143,y,16,4);
    if(mode===3)serviceLine(unit,[[x,y],[x-31-c*36,y+11]],2);
    if(mode===4&&p>.33)serviceLine(unit,[[x,y],[97+i*13,y*.72],[172+p*44,0]],3);
  }
  if(mode===4&&p>.33)orbitRim(unit,172+p*44,0,12+23*c,4+12*c,.32,p*4);
}

function commandDrydock(unit,mode,t,p,c) {
  const pace=t*(mode===1?5.1:2);
  ctx.translate(mode===1?Math.sin(t*2)*42:0,Math.sin(pace)*4);
  for(const side of [-1,1]){
    const opening=24+(mode===4?c*26:0);
    servicePanel(unit,-10,side*opening,105,18,side*c*.12);
    for(const [i,x] of [-42,37].entries()){
      const step=Math.sin(pace+(i+(side>0?1:0))*Math.PI);
      const foot=[x+step*(mode===1?16:5),side*(49+c*12)];
      serviceLine(unit,[[x,side*opening],[x-8,side*37],foot],6);
      servicePanel(unit,...foot,19,11,side*.21);
      if(mode===4&&p>.36)serviceLine(unit,[foot,[93+i*22,side*29],[149+p*56,0]],3.1);
    }
    if(mode===2&&p>.4+side*.05)servicePanel(unit,54+p*129,side*opening,17,6);
  }
  servicePanel(unit,-25,0,55,20);
  if(mode===3)servicePanel(unit,70,0,12,43+c*51);
}

function commandTurntable(unit,mode,t,p,c) {
  const turn=t*(mode===1?4.6:2.2);
  ctx.translate(mode===1?Math.sin(t*2)*44:0,Math.sin(turn)*5);
  for(let i=0;i<3;i++){
    const x=(i-1)*33,y=37+Math.sin(turn+i*tau/3)*6;
    serviceLine(unit,[[x*.7,1],[x-6,19],[x,y]],5);
    servicePanel(unit,x,y,23,9);
    if(mode===4&&p>.36)serviceLine(unit,[[x,y],[105+i*13,14-i*18],[151+p*52,i*16-16]],2.7);
  }
  orbitRim(unit,-6,0,39,23,.22,turn);
  servicePanel(unit,12,0,74,16,Math.sin(turn)*.42-c*.68);
  if(mode===2&&p>.37)servicePanel(unit,58+p*127,-6,15,5);
  if(mode===3)serviceLine(unit,[[36,0],[112,28],[155-c*54,12]],3);
}

function commandCounterweight(unit,mode,t,p,c) {
  const spin=t*(mode===1?3.4:1.7);
  const turn=mode===1?spin:Math.sin(spin)*.38+c*.72;
  ctx.translate(mode===1?Math.sin(t*2)*39:0,Math.sin(spin)*5);
  servicePanel(unit,0,0,65,24);
  for(const side of [-1,1]){
    const length=52+side*Math.sin(spin)*12+c*(mode===4?24:10);
    const x=side*Math.cos(turn)*length,y=side*Math.sin(turn)*length;
    serviceLine(unit,[[0,0],[x*.55,y*.55+side*9],[x,y]],6);
    servicePanel(unit,x,y,35,19,turn+side*.28);
    if(mode===2&&p>.39+side*.05)servicePanel(unit,x+40+p*129,y,16,6);
    if(mode===3)serviceLine(unit,[[x,y],[115,side*33],[163-c*58,0]],2.7);
    if(mode===4&&p>.35)serviceLine(unit,[[x,y],[112,side*(40+c*18)],[159+p*54,side*16]],3.7);
  }
}

function commandVectorbank(unit,mode,t,p,c) {
  const yaw=Math.sin(t*(mode===1?4.8:2.1));
  ctx.translate(mode===1?Math.sin(t*2)*52:mode===3?-c*57:0,yaw*8);
  servicePanel(unit,-12,0,85,29,yaw*.1);
  for(let i=0;i<3;i++){
    const y=(i-1)*(26+c*9),x=24+Math.sin(t*3+i)*8;
    const angle=(i-1)*(.2+c*.81)+yaw*.19;
    serviceLine(unit,[[-6,y*.42],[x,y]],5);
    servicePanel(unit,x,y,34,12,angle);
    const tip=[x+17*Math.cos(angle),y+17*Math.sin(angle)];
    if(mode===2&&p>.35+i*.065)servicePanel(unit,tip[0]+p*134,tip[1],15,5);
    if(mode===3)serviceLine(unit,[tip,[81+c*32,y*1.35]],2.7);
    if(mode===4&&p>.35)serviceLine(unit,[tip,[110+i*9,y*1.6],[153+p*57,(i-1)*20]],3.1);
  }
}

function drawOrbitCommand(unit,mode,t) {
  ctx.save();
  ctx.translate(233,154);
  ctx.scale(1.55,1.55);
  const p=t%2.3/2.3;
  const c=mode>=2?Math.sin(Math.PI*p)**2:0;
  const render={gate:commandGate,winch:commandWinch,radiator:commandRadiator,eclipse:commandEclipse,drydock:commandDrydock,turntable:commandTurntable,counterweight:commandCounterweight,vectorbank:commandVectorbank};
  render[unit.station](unit,mode,t,p,c);
  ctx.restore();
}
