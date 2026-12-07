'use strict';

const spineCourierImages = {};
const spineCourierReady = Promise.all(Object.entries(spineCourierParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  spineCourierImages[name] = image;
}));

function drawSpineCourier(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const pace = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const brace = mode === 'attack' || mode === 'special' ? pulse : 0;
  const spring = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const collapse = mode === 'death' ? phase : 0;
  const unload = mode === 'victory' ? pulse : 0;

  ctx.save();
  ctx.translate(x + scale * (-15 * spring - 5 * hit), y + scale * (2 * Math.abs(pace) + 5 * brace + 7 * collapse + 3 * unload));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - collapse;
  const angles = {
    tail: -.16 * pace + .14 * brace + .34 * spring,
    rear_legs: -.16 * pace + .16 * brace + .3 * spring + .13 * collapse,
    front_legs: .19 * pace - .21 * brace - .28 * spring - .14 * collapse,
    chassis: 0,
    cargo: .06 * pace - .17 * brace + .14 * spring + .22 * unload,
  };
  for (const [name, part] of Object.entries(spineCourierParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(spineCourierImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
