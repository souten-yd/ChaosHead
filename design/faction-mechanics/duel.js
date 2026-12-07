'use strict';

const Duel = {
  active:false,
  fighters:null,
  pending:[],
  time:0,
  over:false,

  moves(unit) {
    const [stride, normal, special, ultimate]=duelProfiles[unit.id];
    return [
      {label:'接近', shift:stride},
      {label:'後退', shift:-stride},
      {label:unit.weapons[0], range:normal[0], damage:normal[1], cost:0},
      {label:unit.weapons[1], range:special[0], damage:special[1], cost:1, effect:special[2], amount:special[3]},
      {label:unit.weapons[2], range:ultimate[0], damage:ultimate[1], cost:2},
    ];
  },

  start(left,right,now) {
    this.fighters=[left,right].map((unit,i)=>({
      unit, x:i?459:181, hp:100, energy:0, mode:0, since:now, hitUntil:0,
    }));
    this.pending=[];
    this.over=false;
    this.time=now;
    this.status('接近、後退、または攻撃を選んでください。');
    this.buttons();
  },

  status(message) {
    document.querySelector('#duel-status').textContent=message;
  },

  buttons() {
    const [player]=this.fighters;
    const busy=this.pending.length>0||this.over;
    document.querySelector('#duel-actions').replaceChildren(...this.moves(player.unit).map((move,i)=>{
      const button=document.createElement('button');
      button.textContent=move.cost ? `${move.label}（充填${move.cost}）` : move.label;
      if(move.range)button.title=`射程 ${move.range} ／ 威力 ${move.damage}`;
      button.disabled=busy||player.energy<(move.cost||0);
      button.onclick=()=>this.issue(i,performance.now());
      return button;
    }));
  },

  issue(index,now) {
    if(!this.fighters||this.over||this.pending.length)return;
    const [player,enemy]=this.fighters;
    const chosen=this.moves(player.unit)[index];
    if(!chosen||player.energy<(chosen.cost||0))return;
    const distance=enemy.x-player.x;
    const ai=this.moves(enemy.unit);
    const reply=[4,3,2].find(i=>enemy.energy>=ai[i].cost&&distance<=ai[i].range) ?? 0;
    [index,reply].forEach((moveId,side)=>{
      const fighter=this.fighters[side];
      const move=this.moves(fighter.unit)[moveId];
      fighter.since=now;
      fighter.mode=moveId<2?1:moveId;
      this.pending.push({side,move});
    });
    this.time=now;
    this.buttons();
    this.status(`${chosen.label} ／ ${ai[reply].label}`);
  },

  resolve(now) {
    const f=this.fighters;
    for(const {side,move} of this.pending) {
      const shift=move.shift ?? (move.effect==='advance'?move.amount:move.effect==='retreat'?-move.amount:0);
      if(!shift)continue;
      const from=f[side], to=f[1-side];
      const dir=side?-1:1;
      from.x=Math.max(76,Math.min(564,from.x+dir*shift));
      if((to.x-from.x)*dir<78)from.x=to.x-dir*78;
      if(move.shift)from.energy=Math.min(3,from.energy+1);
    }
    const distance=f[1].x-f[0].x;
    const guards=this.pending.map(({move})=>move.effect==='guard'?move.amount:0);
    const effects=[];
    const texts=[];
    for(const {side,move} of this.pending) {
      if(!move.damage)continue;
      const from=f[side], to=f[1-side];
      from.energy=move.cost?from.energy-move.cost:Math.min(3,from.energy+1);
      if(distance>move.range) {
        texts.push(`${move.label}は射程外`);
        continue;
      }
      const damage=Math.max(0,move.damage-guards[1-side]);
      to.hp=Math.max(0,to.hp-damage);
      if(damage)to.hitUntil=now+330;
      effects.push({side,effect:move.effect,amount:move.amount});
      texts.push(`${move.label} ${damage}ダメージ${guards[1-side]?'（防壁）':''}`);
    }
    for(const {side,effect,amount} of effects) {
      const to=f[1-side];
      if(effect==='push'||effect==='pull') {
        to.x=Math.max(76,Math.min(564,to.x+(side?-1:1)*(effect==='pull'?-amount:amount)));
      }
    }
    if(f[1].x-f[0].x<78) {
      const mid=Math.max(115,Math.min(525,(f[0].x+f[1].x)/2));
      f[0].x=mid-39;f[1].x=mid+39;
    }
    this.pending=[];
    this.over=f.some(fighter=>!fighter.hp);
    if(this.over)texts.push(f[0].hp?'勝利':f[1].hp?'敗北':'相打ち');
    this.status(texts.join(' ／ ')||'間合いが変わりました。');
    this.buttons();
  },

  draw(now) {
    if(!this.fighters)return;
    if(this.pending.length && now-this.time>=1050)this.resolve(now);
    const labels=['味方','相手'];
    for(const [i,f] of this.fighters.entries()) {
      const age=(now-f.since)/1000;
      const dir=i?-1:1;
      ctx.save();
      ctx.translate(f.x,176);
      ctx.scale(dir*.61,.61);
      const anchor=f.unit.body?265:f.unit.arms?278:233;
      ctx.translate(-anchor,-160);
      ctx.globalAlpha=!f.hp?.3:f.hitUntil>now&&Math.floor(now/65)%2?.42:1;
      renderMachine(f.unit,age>1.55?0:f.mode,age);
      ctx.restore();
      const x=i?357:18;
      ctx.fillStyle='#193440';
      ctx.fillRect(x,51,265,9);
      ctx.fillStyle=f.unit.colors[0];
      ctx.fillRect(x,51,265*f.hp/100,9);
      ctx.fillStyle='#e2edf3';
      ctx.font='14px system-ui';
      ctx.fillText(`${labels[i]} ${f.unit.name} · HP ${f.hp} · 充填 ${f.energy}/3`,x,43);
    }
    ctx.fillStyle='#b8c9d0';
    ctx.fillText(`距離 ${Math.round(this.fighters[1].x-this.fighters[0].x)}`,278,288);
  },
};

document.querySelector('#duel-toggle').onclick=()=>{
  const controls=document.querySelector('#duel-controls');
  Duel.active=controls.hidden;
  controls.hidden=!Duel.active;
  document.querySelector('#moves').hidden=Duel.active;
  document.querySelector('#duel-toggle').textContent=Duel.active?'モーション一覧に戻る':'模擬戦を開く';
  if(!Duel.active)return;
  const opponent=document.querySelector('#opponent');
  opponent.replaceChildren(...[...document.querySelector('#unit').children].map(group=>group.cloneNode(true)));
  opponent.selectedIndex=(select.selectedIndex+1)%units.length;
  Duel.start(units[select.selectedIndex],units[opponent.selectedIndex],performance.now());
};
document.querySelector('#duel-start').onclick=()=>{
  Duel.start(units[select.selectedIndex],units[document.querySelector('#opponent').selectedIndex],performance.now());
};
