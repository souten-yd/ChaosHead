'use strict';

const swarm = [
  {
    id:'swarm-stitch', name:'ステッチ', rank:'機体', mobility:'三機編隊・狭所飛行',
    origin:'崩れた通気坑を糸状の回線でつないだ補修機。三機が前後に並び、最後尾から順に上昇して障害物を越える。',
    colors:['#aede82','#3c5845','#fff4ad'], formation:'chain', nodes:3, size:11,
    weapons:['継ぎ目短射','交差縫い','貫通縫合'],
  },
  {
    id:'swarm-lantern', name:'キャリア・ランタン', rank:'機体', mobility:'着地と浮遊の交替',
    origin:'集落の誘導灯を運ぶ四機。着地した一機が基準点になり、残りが次の安全地点を探る。',
    colors:['#83cfdf','#305265','#ffc978'], formation:'relay', nodes:4, size:10,
    weapons:['走査杭','四点網','灯列掃射'],
  },
  {
    id:'swarm-sieve', name:'シーヴ・ゲート', rank:'中ボス', mobility:'多列滑空',
    origin:'砂塵の中から救難信号を拾う八機一組の観測隊。列ごとに速度を変え、崩落が来た方向に厚い面を作る。',
    colors:['#d5c9f2','#544668','#f5da85'], formation:'gate', nodes:8, size:9,
    weapons:['八点リレー','濾過壁','格子圧縮'],
  },
  {
    id:'swarm-palisade', name:'パリセード', rank:'中ボス', mobility:'六機・地表包囲',
    origin:'救助区画に立入境界を示す散開機。交互に着地して路面を測り、囲みを一面ずつ開き直す。',
    colors:['#f1a78b','#533f50','#ffe7a2'], formation:'fence', nodes:6, size:12,
    weapons:['柵際斉射','片開き襲撃','封鎖交点'],
  },
  {
    id:'swarm-meridian', name:'メリディアン', rank:'大ボス', mobility:'二重編隊・同期転回',
    origin:'分散都市の気象観測網を再編した二つの飛行冠。内側が計測を受け持ち、外側が襲来方向に展開する。中心に母艦は存在しない。',
    colors:['#bdcee9','#253951','#8ef7cd'], formation:'crowns', nodes:14, size:8,
    weapons:['外冠連射','双冠すり抜け','子午線・双冠干渉'],
  },
];

function swarmPosition(unit, i, mode, t, wave) {
  const active = mode === 1;
  const a = i * Math.PI * 2 / unit.nodes;
  const pulse = Math.sin(t * (active ? 6 : 2.3) - i*.9);
  switch(unit.formation) {
    case 'chain':
      return [(1-i)*40 + wave*i*12, pulse*(active?29:9) + wave*(i-1)*27, pulse*.45];
    case 'relay': {
      const grounded = Math.floor(t*2)%4 === i;
      return [Math.cos(a)*56 + (grounded?0:pulse*13), grounded ? 45 : Math.sin(a)*34-12 + wave*i*5, a*.28];
    }
    case 'gate':
      return [(i%4-1.5)*(28+wave*12) + (i<4 ? -1:1)*pulse*(active?14:4), (i<4 ? -1:1)*(36-wave*24) + pulse*7, (i<4 ? -1:1)*wave*.52];
    case 'fence':
      return [Math.cos(a)*73 + (i===0 ? wave*58 : 0), Math.sin(a)*37 + pulse*(active?21:4), a + wave*.37];
    case 'crowns': {
      const inner=i<7;
      const turn=(i%7)*Math.PI*2/7+(inner ? -t:t)*(active ? 1.35:.58);
      const radius=(inner?34:71)+wave*(inner?8:-9);
      return [Math.cos(turn)*radius + (inner? -1:1)*wave*35,Math.sin(turn)*radius*.76,turn];
    }
  }
}

function swarmPod(unit,x,y,angle,pulse) {
  const [edge,shell,light]=unit.colors;
  const s=unit.size;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  plate([[-s,-s*.48],[-s*.1,-s*.73],[s,s*.05],[-s*.1,s*.73],[-s,s*.48]],shell,edge);
  for (const sign of [-1,1]) {
    ctx.save();
    ctx.translate(-s*.25,sign*s*.25);
    ctx.rotate(sign * pulse*.52);
    plate([[-s*.5,0],[s*.24,0],[0,sign*s*.94],[-s*.48,sign*s*.59]],edge,shell);
    ctx.restore();
  }
  ctx.fillStyle=light;
  ctx.fillRect(0,-1.4,s*.45,2.8);
  ctx.restore();
}

function swarmCircuit(points,color,width) {
  ctx.beginPath();
  points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
  ctx.strokeStyle=color;
  ctx.lineWidth=width;
  ctx.stroke();
}

function drawSwarm(unit,mode,t) {
  const cycle=t%2.3/2.3;
  const transform=mode>=3?Math.sin(cycle*Math.PI)**2:0;
  const [edge,,light]=unit.colors;
  const points=Array.from({length:unit.nodes},(_,i)=>swarmPosition(unit,i,mode,t,transform));
  ctx.save();
  ctx.translate(222+(mode===1?Math.sin(t*2)*54:0),155);
  ctx.scale(1.6,1.6);
  if(mode===3 || mode===4) {
    ctx.globalAlpha=.3+.48*transform;
    if(unit.formation==='crowns'){
      for(const offset of [0,7])swarmCircuit([...points.slice(offset,offset+7),points[offset]],edge,1.8);
    }else{
      swarmCircuit(unit.formation==='chain'?points:[...points,points[0]],edge,2);
    }
    ctx.globalAlpha=1;
  }
  for (const [i,[x,y,angle]] of points.entries()) swarmPod(unit,x,y,angle,Math.sin(t*6-i));
  if(mode>=2 && cycle>.35 && cycle<.95) {
    const flight=(cycle-.35)/.6;
    if(mode===2) {
      for(const [i,[x,y]] of points.entries()){
        const shot=Math.max(0,flight*2-i*.11);
        if(shot>0 && shot<1)swarmCircuit([[x+shot*151,y],[x+shot*151+10,y]],light,2.2);
      }
    } else if(mode===3) {
      const boundary=118+flight*64;
      for(const [i,p] of points.entries()) {
        const y=(i-(points.length-1)/2)*8;
        swarmCircuit([p,[boundary,y],[boundary+12,y+9]],light,1.3);
      }
    } else {
      const targetX=163+flight*54;
      for(const [i,p] of points.entries()) {
        const aim=unit.formation==='gate'?(i-3.5)*4:unit.formation==='crowns'?(i<7?-1:1)*18:0;
        swarmCircuit([p,[targetX-18,aim*2],[targetX,aim]],light,2);
      }
      ctx.beginPath();
      ctx.ellipse(targetX,0,7+flight*18,4+flight*25,0,0,Math.PI*2);
      ctx.strokeStyle=light;
      ctx.stroke();
    }
  }
  ctx.restore();
}
