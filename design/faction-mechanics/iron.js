'use strict';

const iron = [
  {
    id: 'iron-gauge', name: 'ゲージランナー', rank: '機体', mobility: '左右独立履帯',
    origin: '鋳造市の狭軌坑道を巡回していた測量車。片側の履帯だけを逆転し、採掘面に車体を横付けできる。',
    colors: ['#bdc9ad','#38483d','#ffb750'],
    machine: 'crawler', weapons: ['測線連射', '片履帯ピボット', '坑口打抜き'],
  },
  {
    id: 'iron-reclaimer', name: 'リクレイマー', rank: '中ボス', mobility: '四脚・油圧伸縮',
    origin: '瓦礫をまたいで鉄骨を引き上げる回収機。四脚の高さを別々に調節し、右の破砕顎と左の引き寄せ腕を使い分ける。',
    colors: ['#cea88d','#564046','#ffdf6f'],
    machine: 'crane', weapons: ['破砕顎', '引き寄せ索', '両腕・解体締め'],
  },
  {
    id: 'iron-foundry', name: 'フォージ・カテナ', rank: '大ボス', mobility: '連結台車・固定支柱',
    origin: '炉床を載せた三連の鋳造台車。大きく曲がるときは連結器が開き、射撃前には支柱を地面へ降ろして反動を受ける。',
    colors: ['#98afb7','#384a58','#ff886a'],
    machine: 'train', weapons: ['炉頂三連砲', '台車横断', '炉心開放・鋳流砲'],
  },
];

function ironTrack(x,y,length,phase,unit) {
  const [edge,frame,heat] = unit.colors;
  ctx.save();
  ctx.translate(x,y);
  const half=length/2;
  plate([[-half,-5],[-half+7,-12],[half-7,-12],[half,-5],[half,5],[half-7,12],[-half+7,12],[-half,5]],frame,edge);
  ctx.fillStyle=edge;
  for (let i=0;i<length-14;i+=8) {
    const offset=(i+phase)%(length-14);
    ctx.fillRect(-half+7+offset,7,4,3);
  }
  for (const i of [-1,0,1]) {
    ctx.beginPath();
    ctx.arc(i*length*.23,0,6,0,Math.PI*2);
    ctx.strokeStyle=edge;
    ctx.stroke();
    ctx.fillStyle=heat;
    ctx.fillRect(i*length*.23-2,-2,4,4);
    ctx.fillStyle=edge;
  }
  ctx.restore();
}

function ironPiston(x,y,dx,dy,unit) {
  const [edge,frame,heat] = unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(Math.atan2(dy,dx));
  const length=Math.hypot(dx,dy);
  plate([[0,-5],[length,-3],[length,3],[0,5]],edge,frame);
  plate([[0,-7],[length*.55,-7],[length*.55,7],[0,7]],frame,edge);
  ctx.fillStyle=heat;
  ctx.fillRect(1,-3,6,6);
  ctx.restore();
  return [x+dx,y+dy];
}

let ironEffects=true;
function ironFlash(x,y,length,width,unit) {
  if(!ironEffects)return;
  const [,frame,heat]=unit.colors;
  plate([[x,y],[x+15,y-width],[x+length,y],[x+15,y+width]],heat,frame);
}

function drawCrawler(unit,mode,t,cycle,_pose,battle=false) {
  const [edge,frame,heat]=unit.colors;
  const moving=mode===1;
  const pivot=mode===3 ? Math.sin(Math.PI*cycle) : 0;
  const p=Math.max(0,(cycle-.39)/.61);
  const kick=mode===4 ? Math.max(0,1-p*7)*(cycle>.39 ? 13 : 0) : 0;
  ctx.translate(moving ? (battle?0:Math.sin(t*2.5)*51) : pivot*17,0);
  ctx.rotate(pivot*1.25);
  ironTrack(-6,-16,96,t*35*(moving||pivot ? 1 : .1),unit);
  ironTrack(-4,16,96,t*35*(moving ? 1 : .1)+(pivot ? (1-cycle)*54 : 0),unit);
  plate([[-53,-12],[-37,-21],[25,-17],[46,-8],[46,8],[25,17],[-37,21],[-53,12]],frame,edge);
  plate([[-21,-9],[14,-9],[22,-4],[22,4],[14,9],[-21,9]],edge,frame);
  ctx.fillStyle=heat;
  ctx.fillRect(-42,-8,14,3);
  ctx.fillRect(-42,5,14,3);
  ironPiston(13-kick,-5,39+(mode===4 ? 10 : 0),0,unit);
  if (p>0 && mode===2) for(let i=0;i<3;i++) {
    const x=59+(p*186-i*22);
    if(x>59)ironFlash(x,-5+(i-1)*4,8,2,unit);
  }
  if (p>0 && mode===4) ironFlash(62+p*136,-5,29,7,unit);
}

function drawReclaimer(unit,mode,t,cycle,_pose,battle=false) {
  const [edge,frame,heat]=unit.colors;
  const gait=t*(mode===1 ? 5.4 : 1.4);
  const strike=mode>=2 ? Math.sin(cycle*Math.PI) : 0;
  ctx.translate(mode===1 ? (battle?0:Math.sin(t*2)*39) : 0,Math.sin(gait)*3);
  for(const [i,x] of [-39,-23,18,38].entries()){
    const lift=Math.max(0,Math.sin(gait+i*Math.PI));
    const footY=44-(mode===1 ? lift*21 : lift*3);
    const knee=ironPiston(x,9,i<2 ? -14 : 14,11-lift*8,unit);
    const foot=ironPiston(...knee, i<2 ? 8 : -4,footY-knee[1],unit);
    plate([[foot[0]-8,footY],[foot[0]+13,footY],[foot[0]+13,footY+5],[foot[0]-8,footY+5]],frame,edge);
  }
  plate([[-47,-19],[17,-28],[38,-16],[37,16],[15,22],[-47,17]],frame,edge);
  const boom=ironPiston(17,-17,29+strike*8,-26+strike*9,unit);
  const claw=ironPiston(...boom,35+strike*25,19+strike*12,unit);
  const grip=mode===2||mode===4 ? 14-11*strike : 14;
  for(const side of [-1,1]) plate([
    [claw[0]-3,claw[1]],[claw[0]+8,claw[1]+side*grip],
    [claw[0]+23,claw[1]+side*grip*.4],[claw[0]+14,claw[1]+side*3],
  ],frame,heat);
  const winch=ironPiston(6,14,43+strike*16,13-strike*10,unit);
  if ((mode===3||mode===4) && cycle>.28) {
    const targetX=199-(cycle-.28)*125;
    ctx.strokeStyle=heat;
    ctx.lineWidth=2;
    ctx.beginPath();
    ctx.moveTo(...winch);
    ctx.lineTo(targetX,7);
    if(mode===4)ctx.lineTo(...claw);
    ctx.stroke();
    ctx.fillStyle=edge;
    ctx.fillRect(targetX-5,2,10,10);
  }
}

function drawFoundry(unit,mode,t,cycle,_pose,battle=false) {
  const [edge,frame,heat]=unit.colors;
  const moving=mode===1||mode===3;
  const cross = mode===3 ? Math.sin(cycle*Math.PI)**2 : 0;
  ctx.translate(mode===3 ? cross*84 : moving ? (battle?0:Math.sin(t*2.3)*28) : 0,Math.sin(t*1.8)*2);
  const open=mode===4 ? Math.sin(cycle*Math.PI)**2 : 0;
  for(let i=-1;i<=1;i++){
    const x=i*63, y=moving ? (battle?0:Math.sin(t*3+i)*14) : 0;
    ctx.save();
    ctx.translate(x,y);
    if(moving)ctx.rotate(Math.sin(t*3+i)*.17);
    if (cross>.25) {
      for (let spark=0;spark<3;spark++) {
        const shift=(cycle*160+spark*11)%34;
        ironFlash(-50-shift,18+spark*3,10,1,unit);
      }
    }
    ironTrack(0,20,56,t*(moving?62:4),unit);
    plate([[-29,-17],[26,-17],[32,1],[26,13],[-29,13]],frame,edge);
    if(i<1)ironPiston(24,2,18,0,unit);
    if(mode>=2 && mode!==3)ironPiston(-17,13,-8,11+Math.sin(cycle*Math.PI)*12,unit);
    plate([[-19,-18-open*27],[16,-18-open*27],[22,-8],[8,-6],[-19,-8]],frame,edge);
    ctx.fillStyle=heat;
    const vents=Math.round(2+open*5);
    for(let row=0;row<vents;row++)ctx.fillRect(-15,-13-row*4,24,1.4);
    if (mode===2 && cycle>.46+i*.09) ironFlash(31+(cycle-.46-i*.09)*114,-2+9*i,19,4,unit);
    if (i===1 && mode===4 && cycle>.46 && cycle<.9) {
      ironFlash(22,-3,77+cycle*59,13*open,unit);
      ironFlash(29,-3,81+cycle*48,5*open,unit);
    }
    ctx.restore();
  }
}

function drawIron(unit,mode,t) {
  ctx.save();
  ctx.translate(232,158);
  ctx.scale(1.58,1.58);
  const render={crawler:drawCrawler,crane:drawReclaimer,train:drawFoundry};
  render[unit.machine](unit,mode,t,t%2.3/2.3);
  ctx.restore();
}
