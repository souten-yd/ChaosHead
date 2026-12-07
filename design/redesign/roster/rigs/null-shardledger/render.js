'use strict';

const shardLedgerImages = {};
const shardLedgerReady = Promise.all(Object.entries(shardLedgerParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  shardLedgerImages[name] = image;
}));

function drawShardLedger(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const drift = mode === 'move' ? Math.sin(seconds * 6) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const gather = mode === 'special' ? pulse : 0;
  const scatter = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const gap = 6 * drift + 11 * aim - 6 * gather + 25 * scatter + 10 * fall;

  ctx.save();
  ctx.translate(x - scale * (8 * hit + 18 * scatter), y + scale * (4 * drift + 7 * fall - 7 * rise));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= (1 - fall) * (1 - .65 * Math.max(0, scatter));
  const poses = {
    left_plate: [-gap, -.15 * drift - .18 * aim - .3 * scatter - .2 * fall],
    upper_plate: [gap * .85, .12 * drift + .23 * aim + .26 * scatter + .15 * fall],
    lower_plate: [gap, -.13 * drift - .14 * aim + .37 * scatter - .19 * hit],
    chassis: [0, .04 * drift + .12 * hit],
  };
  for (const [name, part] of Object.entries(shardLedgerParts)) {
    const [px, py] = part.pivot;
    const [offset, angle] = poses[name];
    ctx.save();
    ctx.translate(part.origin[0] + px + offset, part.origin[1] + py);
    ctx.rotate(angle);
    ctx.drawImage(shardLedgerImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
