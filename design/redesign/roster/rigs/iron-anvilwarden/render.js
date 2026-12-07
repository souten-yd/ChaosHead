'use strict';

const anvilwardenImages = {};
const anvilwardenReady = Promise.all(Object.entries(anvilwardenParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  anvilwardenImages[name] = image;
}));

function drawAnvilwarden(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const roll = mode === 'move' ? Math.sin(seconds * 9) : 0;
  const strike = mode === 'attack' || mode === 'special';
  const doubleStrike = mode === 'finisher';
  const recoil = mode === 'hit' ? pulse : 0;
  const collapse = mode === 'death' ? phase : 0;
  const brace = mode === 'victory' ? pulse : 0;
  const nearImpact = (strike || doubleStrike) ? Math.max(0, 1 - Math.abs(phase - .53) * 10) : 0;
  const farImpact = doubleStrike ? Math.max(0, 1 - Math.abs(phase - .73) * 10) : nearImpact * .45;

  ctx.save();
  ctx.translate(x - scale * (7 * recoil + 4 * nearImpact), y + scale * (roll + 5 * collapse));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - collapse;
  const angles = {
    chassis: -.035 * recoil,
    near_ram: -.28 * (strike || doubleStrike ? pulse : 0) + .21 * nearImpact + .14 * collapse,
    far_ram: -.22 * (doubleStrike ? pulse : 0) + .22 * farImpact - .11 * collapse,
    shield: .055 * roll - .13 * (strike || doubleStrike ? pulse : 0) + .18 * brace,
  };
  for (const [name, part] of Object.entries(anvilwardenParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(anvilwardenImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
