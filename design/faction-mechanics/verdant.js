'use strict';

const verdant = [
  {
    id:'verdant-samara', name:'サマラ', rank:'機体', mobility:'種翼滑空',
    origin:'崩れた林冠へ苗を運ぶ小型配送機。種子翼を左右で開き分け、風を受けて斜面に沿う。',
    colors:['#bcd68a','#3b573e','#f9d987'], architecture:'glider',
    weapons:['種殻弾','横風切替','散布弧'],
  },
  {
    id:'verdant-stolon', name:'ストロン', rank:'機体', mobility:'匍匐・伸縮',
    origin:'斜面に保水線を張る施工機。後部を固定したまま前節を伸ばし、次の足場を取ってから後部を引き寄せる。',
    colors:['#8ac4a8','#36564c','#f1bc97'], architecture:'crawler',
    weapons:['節間射','匍匐索','連節突入'],
  },
  {
    id:'verdant-buttress', name:'バットレス', rank:'中ボス', mobility:'板根・交互歩行',
    origin:'腐植層の下で家屋を支えた基礎機。四枚の板根が別々に開き、残る支点に荷重を移す。',
    colors:['#d4ab7b','#554737','#e2f79c'], architecture:'roots',
    weapons:['根端打ち','板根挟撃','地脈持ち上げ'],
  },
  {
    id:'verdant-crown', name:'カノピー・アーカ', rank:'大ボス', mobility:'歩行樹冠・展葉',
    origin:'失われた森の種子を保管する移動温室。枝の関節を縮めて移動し、冠を三段に展開して広域へ散布する。',
    colors:['#9eafde','#3c475b','#dff59c'], architecture:'canopy',
    weapons:['落種連射','枝冠の振り払い','三層開花・種子嵐'],
  },
];

function verdantLeaf(x,y,length,width,angle,unit) {
  const [edge,shell,light]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  ctx.beginPath();
  ctx.moveTo(0,0);
  ctx.quadraticCurveTo(length*.36,-width,length,0);
  ctx.quadraticCurveTo(length*.55,width,0,0);
  ctx.fillStyle=shell;
  ctx.strokeStyle=edge;
  ctx.lineWidth=1.7;
  ctx.fill();
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(2,0);
  ctx.quadraticCurveTo(length*.55,width*.12,length-3,0);
  ctx.strokeStyle=light;
  ctx.stroke();
  ctx.restore();
}

function verdantStem(start,bend,end,unit,width=5) {
  ctx.beginPath();
  ctx.moveTo(...start);
  ctx.quadraticCurveTo(...bend,...end);
  ctx.lineWidth=width;
  ctx.strokeStyle=unit.colors[0];
  ctx.stroke();
}

function drawSamara(unit,mode,t,phase) {
  const lift=mode===1 ? Math.sin(t*4)*27 : Math.sin(t*2.3)*7;
  const spread=mode>=2 ? Math.sin(phase*Math.PI) : 0;
  ctx.translate(mode===1 ? Math.sin(t*2)*52 : 0,lift);
  ctx.rotate(lift*.011);
  verdantLeaf(-29,0,61,20,0,unit);
  for(const side of [-1,1]){
    const swing=Math.sin(t*3+side)*.15;
    verdantLeaf(-5,side*4,mode===1?77:66,27,side*(1.98-spread*.74)+swing,unit);
  }
  if(mode===2 && phase>.35)verdantLeaf(34+phase*146,-4,13,6,t*7,unit);
  if(mode===3)verdantStem([-44,18],[-4,50*spread],[98,11-spread*50],unit,2);
  if(mode===4 && phase>.34)for(let i=0;i<7;i++){
    const flight=phase-.34;
    verdantLeaf(38+flight*(134+i*14),(i-3)*flight*35,10,5,t*5+i,unit);
  }
}

function drawStolon(unit,mode,t,phase) {
  const stride=mode===1 ? t*6 : t*2;
  const elapse=(1-Math.cos(stride))*.5;
  const dash=mode===4 ? Math.sin(phase*Math.PI)**3 : 0;
  const anchors=[[-66+elapse*28,31],[-29-elapse*11,-9],[12+elapse*30,9],[49+elapse*31+dash*47,-12]];
  ctx.translate(mode===1 ? Math.sin(t*2)*31 : dash*30,0);
  for(const [i,[x,y]] of anchors.entries()){
    if(i)verdantStem(anchors[i-1],[x-17,y+24],[x,y],unit,7);
    verdantLeaf(x-16,y,39,15,-.29+Math.sin(stride+i)*.14,unit);
  }
  if(mode===2 && phase>.38)verdantLeaf(75+phase*105,-8,13,6,.2,unit);
  if(mode===3){
    const target=74+Math.sin(phase*Math.PI)*112;
    verdantStem(anchors[3],[target-43,45],[target,32],unit,3);
    verdantLeaf(target,32,18,6,-.68,unit);
  }
  if(mode===4 && phase>.39)verdantStem(anchors[3],[134,-18],[167,6],unit,9*dash+1);
}

function drawButtress(unit,mode,t,phase) {
  const step=t*(mode===1 ? 5.5 : 1.5);
  const brace=mode>=2 ? Math.sin(phase*Math.PI) : 0;
  ctx.translate(mode===1 ? Math.sin(t*2)*40 : 0,Math.sin(step)*3);
  for(let i=0;i<4;i++){
    const x=(i-1.5)*28;
    const shift=Math.cos(step+i*Math.PI)*(mode===1?18:3);
    const foot=[x+shift+(i-1.5)*brace*9,56-(mode===1?Math.max(0,shift)*.65:0)];
    verdantStem([x*.53,9],[x,18+brace*13],foot,unit,10);
    verdantLeaf(...foot,25,13,i<2?2.85:.25,unit);
  }
  for(const a of [-2.6,-1.7,-.8])verdantLeaf(0,7,58,26,a+brace*.32,unit);
  if(mode===2 && phase>.4)verdantLeaf(36+phase*126,37,18,6,-.12,unit);
  if(mode===3)for(const side of [-1,1]){
    verdantStem([side*34,22],[109,side*48],[147,side*(35-30*brace)+10],unit,7);
  }
  if(mode===4 && phase>.34)for(let i=0;i<5;i++){
    const height=Math.max(0,Math.sin((phase-.34)*Math.PI-i*.2));
    if(height)verdantLeaf(68+i*29,57,12+height*46,11,-1.45,unit);
  }
}

function drawCanopy(unit,mode,t,phase) {
  const step=Math.sin(t*(mode===1?5.3:1.8));
  const bloom=mode>=2 ? Math.sin(phase*Math.PI)**2 : 0;
  ctx.translate(mode===1?Math.sin(t*1.8)*37:0,step*4);
  for(const [i,x] of [-40,-18,18,42].entries()){
    const foot=[x+step*(i%2?11:-11),61-(mode===1?Math.max(0,step*(i%2?1:-1))*14:0)];
    verdantStem([x*.38,10],[x*1.22,34],foot,unit,8);
  }
  verdantLeaf(-14,25,76,26,-1.36,unit);
  for(let i=0;i<3;i++){
    const y=-12-i*19;
    const reach=31+i*7+bloom*(14-i*2);
    for(const side of [-1,1]){
      const tip=[reach*side,y-7+step*(i+1)];
      verdantStem([0,y+11],[tip[0]*.42,y-10],tip,unit,4);
      verdantLeaf(...tip,29+bloom*12,17,side>0?-.22:3.38,unit);
    }
  }
  if (mode===2 && phase>.36) for(let i=0;i<3;i++){
    verdantLeaf(44+(phase-.36)*184-i*22,-20+i*18,10,7,.65,unit);
  }
  if (mode===3) {
    const tip=[65+bloom*105,-29+bloom*58];
    verdantStem([-12,-19],[54,-68],tip,unit,6);
    verdantLeaf(...tip,30,12,.3,unit);
  }
  if (mode===4 && phase>.28) for(let i=0;i<9;i++){
    const distance=phase-.28;
    verdantLeaf(39+distance*(129+i*17),-53+(i%3)*19+distance*distance*(64+i*12),12,7,t*4+i,unit);
  }
}

function drawVerdant(unit,mode,t) {
  ctx.save();
  ctx.translate(232,155);
  ctx.scale(1.55,1.55);
  const render={glider:drawSamara,crawler:drawStolon,roots:drawButtress,canopy:drawCanopy};
  render[unit.architecture](unit,mode,t,t%2.3/2.3);
  ctx.restore();
}
