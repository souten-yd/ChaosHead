'use strict';

const crystal = [
  {
    id: 'crystal-palimpsest', name: 'パリンプセスト', rank: '機体', mobility: '結晶脚・交互歩行',
    origin: '鉱床のひび割れを封じて巡回する保線機。脚先の結晶を伸ばして固定し、割れ目をまたいで次の足場へ移る。',
    colors: ['#80e5d9', '#295d6a', '#f0ffcc'], form: 'walker',
    weapons: ['稜線片射', '断面杭', '連晶踏破'],
  },
  {
    id: 'crystal-moirage', name: 'モアラージュ', rank: '中ボス', mobility: '分離式浮遊',
    origin: '結晶都市の観測器が姿勢制御を分担する群機へ発展。核と三枚の反射板が離れて移動し、別々の断面から標的を照らす。',
    colors: ['#d4acff', '#54466c', '#f8dfff'], form: 'mirrors',
    weapons: ['屈折射', '観測面転置', '三面多重像'],
  },
  {
    id: 'crystal-stratum', name: 'ストラタム', rank: '大ボス', mobility: '層状組替・支柱式',
    origin: '地層の荷重を分散する旧結晶都市の基礎。自重を支柱へ預け、装甲層が水平に滑って別の砲口を露出する。',
    colors: ['#e6b968', '#775840', '#fff0b2'], form: 'strata',
    weapons: ['層間弾', '褶曲閉鎖', '基盤露出・柱列崩落'],
  },
];

function crystalShard(x, y, length, width, angle, unit) {
  const [edge, mineral, glare] = unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  plate([[length,0],[length*.26,-width],[-length*.55,-width*.62],[-length*.67,width*.46],[0,width]],mineral,edge);
  plate([[length,0],[length*.26,-width],[-length*.45,0],[0,width*.26]],edge,glare);
  ctx.restore();
}

let crystalEffects=true;
function crystalRay(points, color, width=2) {
  if(!crystalEffects&&points.some(([x])=>x>116))return;
  ctx.beginPath();
  points.forEach(([x,y],i)=>i ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.stroke();
}

function crystalWalker(unit, mode, cycle, t, battle=false) {
  const glare = unit.colors[2];
  const step = t * (mode === 1 ? 5 : 1.4);
  const brace = mode >= 2 ? Math.sin(cycle * Math.PI) : 0;
  ctx.translate(mode === 1 ? (battle?0:Math.sin(t*2)*48) : 0, Math.sin(step)*3);
  for (const [i, hip] of [-40,-13,14,41].entries()) {
    const stride = Math.sin(step + i * Math.PI);
    const x = hip + stride * 20 * (mode === 1 ? 1 : .23);
    const plant = mode === 1 ? Math.max(0,stride)*15 : 0;
    const y = 61 - plant + brace * 10;
    const angle = Math.atan2(y-13,x-hip);
    crystalShard(hip,13,Math.hypot(x-hip,y-13)*.81,7,angle,unit);
    crystalShard(x,y,15 + brace*12,6,mode === 3 ? -.23 : .18,unit);
  }
  crystalShard(-12,0,56,22,-.08,unit);
  crystalShard(31,-8,28,12,-.31,unit);
  if (mode < 2 || cycle < .36) return;
  const p = (cycle - .36) / .64;
  if (mode === 2) {
    crystalShard(68+p*162,-15-p*7,15,4,-.08,unit);
  } else if (mode === 3) {
    const rise = Math.sin(p*Math.PI);
    crystalShard(103,63,5+rise*55,11,-1.5,unit);
  } else {
    for (let i=0;i<6;i++) {
      const rise = Math.sin(Math.PI*Math.max(0,Math.min(1,p*2-i*.17)));
      if (rise > 0) crystalShard(69+i*24,64,10+rise*37,6,-1.18,unit);
    }
    crystalRay([[13,69],[80,69],[100+p*120,61]],glare);
  }
}

function crystalMirrors(unit, mode, cycle, t, battle=false) {
  const moving = mode === 1;
  const charge = mode >= 2 ? Math.sin(cycle*Math.PI) : 0;
  const teleport = mode === 3 ? 64*Math.floor(cycle*3)/2 : 0;
  ctx.translate(teleport + (moving ? (battle?0:45*Math.sin(t*2.6)) : 0), Math.sin(t*2)*11);
  const nodes = [[-52,-37],[43,-46],[37,46]].map(([x,y],i) => {
    const spread = 1 + charge*.4 + (moving ? Math.sin(t*3+i)*.29 : 0);
    return [x*spread,y*spread];
  });
  crystalShard(0,0,27,22,-.4+t*.45,unit);
  for (const [i,[x,y]] of nodes.entries()) crystalShard(x,y,25,10,t*.73+i+charge,unit);
  if (!crystalEffects || mode < 2 || cycle < .32) return;
  const p = (cycle - .32) / .68;
  if (mode === 2) crystalRay([[0,0],nodes[1],[104+p*95,-9]],unit.colors[2]);
  if (mode === 3) {
    const alpha=ctx.globalAlpha;
    ctx.globalAlpha*=.7*(1-p);
    crystalRay([[-teleport,0],nodes[0],nodes[2],[-teleport,0]],unit.colors[0],4);
    ctx.globalAlpha=alpha;
  }
  if (mode === 4) {
    for (const [i,node] of nodes.entries()) {
      crystalRay([[0,0],node,[154+p*75, (i-1)*15]],unit.colors[2],2.5);
      crystalShard(154+p*75,(i-1)*15,12,5,t+i,unit);
    }
  }
}

function crystalStrata(unit, mode, cycle, t, battle=false) {
  const step = t*3.3;
  const charge = mode >= 2 ? Math.sin(cycle*Math.PI) : 0;
  ctx.translate(mode === 1 ? (battle?0:30*Math.sin(t*2)) : 0, 3);
  for (const [i,x] of [-49,-17,17,49].entries()) {
    const y = mode === 1 ? 58 - Math.max(0,Math.sin(step+i*1.6))*18 : 62;
    const s = mode === 1 ? 13*Math.cos(step+i*1.6) : 0;
    crystalShard(x,22,36+s*.2,11,1.57+s*.025,unit);
    crystalShard(x+s,y,16,7,.12,unit);
  }
  crystalShard(10,-1,50,21,-.03,unit);
  for (const i of [-1,0,1]) {
    const slide = mode === 1 ? Math.sin(step+i) * 12 : i * charge * (mode === 4 ? 41 : 19) + Math.sin(t * 1.8 + i) * 2.2;
    crystalShard(-12+slide,i*19,61,10,i*-.12,unit);
  }
  if (mode < 2 || cycle < .33) return;
  const p = (cycle - .33)/.67;
  if (mode === 2) {
    for (const i of [-1,0,1]) crystalShard(63+p*145-i*16,i*18,12,5,0,unit);
  } else if (mode === 3) {
    for (const side of [-1,1]) crystalShard(119+18*p,side*(62-48*p),32,11,-side*1.08,unit);
  } else {
    crystalRay([[24,0],[208,0]],unit.colors[2],3);
    for (let i=0;i<5;i++) {
      const height = Math.sin(Math.PI*Math.max(0,Math.min(1,p*2-i*.15)))*64;
      if (height > 0) {
        const length = 10 + height;
        crystalShard(78+i*31,66-length*.67,length,10,-1.52,unit);
      }
    }
  }
}

function drawCrystal(unit, mode, t) {
  ctx.save();
  ctx.translate(244,156);
  ctx.scale(1.45,1.45);
  const cycle = t % 2.3 / 2.3;
  const render = { walker: crystalWalker, mirrors: crystalMirrors, strata: crystalStrata };
  render[unit.form](unit,mode,cycle,t);
  ctx.restore();
}
