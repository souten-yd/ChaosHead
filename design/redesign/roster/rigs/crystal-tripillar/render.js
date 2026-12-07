'use strict';

const triPillarImages = {};
const triPillarReady = Promise.all(Object.entries(triPillarParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  triPillarImages[name] = image;
}));

function drawTriPillar(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const charge = mode === 'special' || mode === 'finisher' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const flash = peak => mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - peak) * 5) : 0;
  const kick = flash(.65);

  ctx.save();
  ctx.translate(x - scale * (8 * kick + 6 * hit), y + scale * (2 * Math.abs(stride) + 3 * charge + 7 * fall - 3 * rise));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    rear_crystal: -.05 * stride + .12 * aim + .13 * charge + .25 * flash(.31) + .17 * fall,
    front_crystal: .07 * stride + .18 * aim + .10 * charge + .28 * flash(.47) - .16 * fall,
    tall: .04 * stride + .24 * aim + .15 * charge + .31 * kick - .17 * hit - .10 * rise,
    rear_legs: -.15 * stride + .17 * charge + .19 * kick,
    front_legs: .18 * stride - .16 * charge - .11 * kick,
    chassis: 0,
  };
  for (const [name, part] of Object.entries(triPillarParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(triPillarImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
