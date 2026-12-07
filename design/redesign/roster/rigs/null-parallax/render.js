'use strict';

const parallaxImages = {};
const parallaxReady = Promise.all(Object.entries(parallaxParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  parallaxImages[name] = image;
}));

function drawParallax(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const drift = mode === 'move' ? Math.sin(seconds * 6) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const relay = mode === 'special' ? pulse : 0;
  const warp = mode === 'finisher' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (13 * warp - 5 * hit), y + scale * (4 * drift - 6 * relay + 8 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= (1 - fall) * (1 - .65 * warp);
  const angles = {
    rear_vane: -.16 * drift + .22 * relay - .36 * warp,
    front_vane: .14 * drift - .25 * relay + .33 * warp,
    chassis: 0,
    aerial: .12 * drift + .27 * aim - .35 * relay + .19 * hit + .22 * fall + (mode === 'victory' ? .15 * pulse : 0),
  };
  for (const [name, part] of Object.entries(parallaxParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(parallaxImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
