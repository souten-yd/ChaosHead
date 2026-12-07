'use strict';

const stoneshovelImages = {};
const stoneshovelReady = Promise.all(Object.entries(stoneshovelParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  stoneshovelImages[name] = image;
}));

function drawStoneshovel(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const step = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const shove = mode === 'attack' ? pulse : 0;
  const dig = mode === 'finisher' ? pulse : 0;
  const scoop = dig * Math.sin(2 * Math.PI * phase);
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (12 * shove - 6 * hit), y + scale * (Math.abs(step) * 2 + 3 * dig + 5 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    rear_feet: -.14 * step + .19 * shove + .18 * dig,
    front_feet: .17 * step - .16 * shove - .24 * dig,
    chassis: 0,
    jaw: .14 * shove + .29 * scoop - .12 * hit,
    shell: .035 * step + .08 * shove + .18 * scoop + .09 * fall - (mode === 'victory' ? .12 * pulse : 0),
  };
  for (const [name, part] of Object.entries(stoneshovelParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(stoneshovelImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
