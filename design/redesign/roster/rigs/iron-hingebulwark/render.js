'use strict';

const hingeBulwarkImages = {};
const hingeBulwarkReady = Promise.all(Object.entries(hingeBulwarkParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  hingeBulwarkImages[name] = image;
}));

function drawHingeBulwark(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const tracks = mode === 'move' ? Math.sin(seconds * 13) : 0;
  const lower = mode === 'attack' ? pulse : 0;
  const brace = mode === 'special' ? pulse : 0;
  const slam = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const salute = mode === 'victory' ? pulse : 0;
  const shield = .04 * tracks + .21 * lower - .17 * brace + .40 * slam - .15 * hit + .20 * fall + .15 * salute;

  ctx.save();
  ctx.translate(x - scale * (6 * hit + 12 * slam), y + scale * (tracks + 6 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    treads: -.035 * tracks - .05 * slam,
    chassis: .04 * slam,
    linkage: shield * .60,
    shield,
  };
  for (const [name, part] of Object.entries(hingeBulwarkParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(hingeBulwarkImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
