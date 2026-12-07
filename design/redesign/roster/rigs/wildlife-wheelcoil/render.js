'use strict';

const wheelCoilImages = {};
const wheelCoilReady = Promise.all(Object.entries(wheelCoilParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  wheelCoilImages[name] = image;
}));

function drawWheelCoil(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const roll = mode === 'move' ? seconds * Math.PI * 3 : 0;
  const uncoil = mode === 'attack' ? pulse : mode === 'victory' ? .55 * pulse : 0;
  const release = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .65) * 5) : 0;
  const charge = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const angle = roll - .26 * uncoil + .88 * release - .38 * charge - .25 * hit + .95 * fall;

  ctx.save();
  ctx.translate(x + scale * (13 * release - 8 * hit), y + scale * (8 * fall - 4 * release));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  ctx.translate(128, 80);
  ctx.rotate(angle);
  ctx.translate(-128, -80);
  const angles = {
    tip: .18 * uncoil + .22 * charge - .13 * release,
    chassis: 0,
    head: -.28 * uncoil + .20 * charge - .24 * release,
  };
  for (const [name, part] of Object.entries(wheelCoilParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(wheelCoilImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
