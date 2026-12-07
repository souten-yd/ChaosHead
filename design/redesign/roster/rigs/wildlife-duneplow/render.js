'use strict';

const dunePlowImages = {};
const dunePlowReady = Promise.all(Object.entries(dunePlowParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  dunePlowImages[name] = image;
}));

function drawDunePlow(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 9) : 0;
  const dig = mode === 'attack' ? pulse : 0;
  const charge = mode === 'finisher' ? pulse : 0;
  const throwSand = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .64) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;

  ctx.save();
  ctx.translate(x + scale * (14 * throwSand - 7 * hit), y + scale * (2 * Math.abs(stride) + 4 * dig + 4 * charge - 8 * throwSand + 5 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    tail: -.17 * stride + .25 * dig + .29 * charge - .38 * throwSand + .17 * fall,
    hindclaws: -.16 * stride + .14 * dig + .18 * charge,
    foreclaws: .22 * stride - .24 * dig - .25 * charge + .27 * throwSand,
    chassis: 0,
    snout: .08 * stride + .21 * dig + .25 * charge - .48 * throwSand - .14 * hit - .18 * rise,
  };
  for (const [name, part] of Object.entries(dunePlowParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(dunePlowImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
