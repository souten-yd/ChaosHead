'use strict';

const nullMachines = [
  {
    id: 'null-offset', name: 'オフセット', rank: '機体', mobility: '座標跳躍',
    origin: '認証網の死角を調べる無人端末。二枚の測距板で空間を挟み、接続先の座標へ機体を写す。',
    colors: ['#afebdf', '#223338', '#ff8974'], pattern: 'offset',
    weapons: ['短周期パルス', '残像転送', '座標差分切断'],
  },
  {
    id: 'null-sluice', name: 'スルース', rank: '中ボス', mobility: '隔壁式スライド',
    origin: '破損区画を閉じて居住棟への連鎖故障を防いだ門型端末。二枚の障壁と中央の端末が別々の座標へ滑る。',
    colors: ['#90a9e4', '#273653', '#caefff'], pattern: 'sluice',
    weapons: ['開口照射', '対向隔離', '断路面掃引'],
  },
  {
    id: 'null-address', name: 'アドレス・ゼロ', rank: '大ボス', mobility: '分割・空間再接続',
    origin: '認証網の管理塔だった四層の隔離フレーム。下層を残したまま上層を移送し、古い通路を閉じて別の通路を作る。',
    colors: ['#bdb5cb', '#302b3c', '#fbe19e'], pattern: 'address',
    weapons: ['区画順送り', '欠番回廊', '全域・経路再割当'],
  },
];

function nullLine(points, color, width=2) {
  ctx.beginPath();
  points.forEach(([x,y],i) => i ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
  ctx.strokeStyle=color;
  ctx.lineWidth=width;
  ctx.stroke();
}

function nullSlab(x,y,width,height,angle,unit) {
  const [edge,shell,status]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  const w=width/2,h=height/2;
  plate([[-w,-h+7],[-w+8,-h],[w,-h],[w,h-7],[w-8,h],[-w,h]],shell,edge);
  nullLine([[-w+4,h-4],[w-8,h-4],[w-4,h-8]],edge,1);
  ctx.fillStyle=status;
  for(let i=0;i<3;i++)ctx.fillRect(w-10-i*5,-h+4,2.5,2.5);
  ctx.restore();
}

function nullBracket(x,y,width,height,unit,alpha=1) {
  ctx.save();
  ctx.translate(x,y);
  ctx.globalAlpha*=alpha;
  for(const sign of [-1,1])nullLine([[sign*(width-10),-height],[sign*width,-height],[sign*width,height],[sign*(width-10),height]],unit.colors[0],1.5);
  ctx.restore();
}

function nullOffset(unit,mode,t,p,_pose,battle=false) {
  const node=Math.floor(t*2.7)%3;
  const jump=mode===1 ? (battle?[0,14,-11]:[0,45,88])[node] : mode===3 ? Math.floor(p*4)*25 : 0;
  const h=mode===1 ? [10,-23,7][node] : Math.sin(t*2)*6;
  const charge=mode>=2 ? Math.sin(p*Math.PI) : 0;
  if(jump) nullBracket(jump-29,h,26,20,unit,.32);
  ctx.translate(jump,h);
  nullSlab(0,0,42,19,0,unit);
  for(const side of [-1,1])nullSlab(-9,side*(20+14*charge),26,11,side*(.26+.3*charge),unit);
  if(mode===2 && p>.36) {
    const x=28+(p-.36)*240;
    nullLine([[x,-4],[x+14,-4],[x+14,4],[x,-4]],unit.colors[2]);
  } else if(mode===3) {
    nullBracket(-jump,-h,29,22,unit,.7);
    nullLine([[-jump,15],[-jump+15,15],[0,-14],[17,-14]],unit.colors[2]);
  } else if(mode===4 && p>.43) {
    const x=40+(p-.43)*205;
    nullBracket(x,0,21,33,unit);
    nullLine([[21,0],[x-11,0],[x+5,-32]],unit.colors[2],3);
  }
}

function nullSluice(unit,mode,t,p,_pose,battle=false) {
  const charge=mode>=2 ? Math.sin(p*Math.PI)**2 : 0;
  const travel=mode===1?(battle?0:Math.sin(t*2.4)*55) : 0;
  const gate=36+(mode===3 ? -charge*25 : charge*13);
  const skew=mode===1?(battle?0:Math.sin(t*4)*21) : Math.sin(t*2)*4;
  ctx.translate(travel,Math.sin(t*1.7)*3);
  for(const side of [-1,1]){
    nullSlab(side*skew,side*gate,76,14,side*charge*.17,unit);
    nullSlab(27+side*skew,side*(gate-8),14,18,side*.14,unit);
  }
  nullSlab(-8,0,44,17,0,unit);
  if(p<.34||mode<2)return;
  const beam=53+(p-.34)*195;
  if(mode===2)nullLine([[17,0],[beam,0]],unit.colors[2],4);
  if(mode===3) {
    for(const side of [-1,1])nullLine([[31,side*gate],[beam,side*gate],[beam,side*(1-charge)*29]],unit.colors[2],3);
  }
  if(mode===4) {
    nullBracket(beam,0,28,gate,unit);
    nullLine([[29,-gate],[beam,0],[29,gate]],unit.colors[2],4);
  }
}

function nullAddress(unit,mode,t,p,_pose,battle=false) {
  const charge=mode>=2 ? Math.sin(p*Math.PI) : 0;
  const swap=mode===1 ? 24*Math.floor((t*3)%4) : 0;
  for(let level=0;level<4;level++){
    const x=level*13-22+(level%2 ? swap : -swap*.48) + (mode===3 ? (level-1.5)*charge*32 : charge*3);
    const y=(level-1.5)*(28+charge*12)+Math.sin(t*2+level)*3;
    nullSlab(x,y,107-level*12,18,mode===4 ? (level-1.5)*charge*.21 : 0,unit);
    if(mode<2 || p<.39)continue;
    const offset=level*15;
    const target=156+(p-.39)*89-offset;
    if(mode===2 && p>.39+level*.075)nullLine([[x+44,y],[target,y]],unit.colors[2],2);
    if(mode===3)nullBracket(x+76,y,25,12,unit,.85);
    if(mode===4){
      nullLine([[x+29,y],[target-offset,0],[target+20,y*.45]],unit.colors[2],2.6);
      nullBracket(target,y*.68,16,12,unit);
    }
  }
}

function drawNullMachine(unit,mode,t) {
  ctx.save();
  ctx.translate(235,160);
  ctx.scale(1.55,1.55);
  const render={offset:nullOffset,sluice:nullSluice,address:nullAddress};
  render[unit.pattern](unit,mode,t,t%2.3/2.3);
  ctx.restore();
}
