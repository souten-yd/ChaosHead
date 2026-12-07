'use strict';

const clampThicketImages = {};
const clampThicketReady = Promise.all(Object.entries(clampThicketParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  clampThicketImages[name] = image;
}));

function drawClampThicket(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const open = mode === 'attack' || mode === 'special' ? pulse : 0;
  const clamp = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;

  ctx.save();
  ctx.translate(x - scale * (16 * clamp + 6 * hit), y + scale * (2 * Math.abs(stride) + 4 * open + 6 * fall - 5 * rise));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    hindlegs: -.17 * stride + .16 * open + .17 * clamp + .13 * fall,
    foreleg: .19 * stride - .21 * open - .24 * clamp - .14 * fall,
    chassis: 0,
    skirt: .09 * stride + .16 * open + .25 * clamp - .12 * hit,
    crown: .06 * stride - .28 * open - .37 * clamp + .15 * fall - .14 * rise,
  };
  for (const [name, part] of Object.entries(clampThicketParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(clampThicketImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
