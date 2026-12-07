'use strict';

const ribbonrayImages = {};
const ribbonrayReady = Promise.all(Object.entries(ribbonrayParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  ribbonrayImages[name] = image;
}));

function drawRibbonray(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const roll = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const dive = mode === 'attack' ? pulse : 0;
  const vortex = mode === 'finisher' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const wake = vortex * Math.sin(2 * Math.PI * phase);
  const salute = mode === 'victory' ? pulse : 0;

  ctx.save();
  ctx.translate(x + scale * (15 * dive - 6 * hit), y + scale * (4 * roll - 6 * vortex + 7 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    upper_fin: .16 * roll - .24 * dive + .28 * wake - .16 * fall - .15 * salute,
    lower_fin: .14 * roll + .26 * dive - .32 * wake + .24 * fall + .16 * salute,
    tail: -.18 * roll - .27 * dive + .34 * wake + .18 * hit,
    chassis: 0,
  };
  for (const [name, part] of Object.entries(ribbonrayParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(ribbonrayImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
