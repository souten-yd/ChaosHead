'use strict';

const duneKeelImages = {};
const duneKeelReady = Promise.all(Object.entries(duneKeelParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  duneKeelImages[name] = image;
}));

function drawDuneKeel(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const paddle = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const ram = mode === 'attack' ? pulse : 0;
  const crouch = mode === 'finisher' ? pulse : 0;
  const breach = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .60) * 5) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;

  ctx.save();
  ctx.translate(x + scale * (13 * ram + 20 * breach - 8 * hit), y + scale * (2 * paddle + 6 * crouch - 15 * breach + 6 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    front_paddle: .18 * paddle - .19 * ram + .20 * crouch - .25 * breach,
    rear_paddle: -.26 * paddle + .17 * ram - .24 * crouch + .31 * breach,
    chassis: 0,
    head: .11 * ram + .18 * crouch - .36 * breach - .17 * hit - .17 * rise,
    keel: .03 * paddle + .09 * crouch - .13 * breach + .13 * fall - .09 * rise,
  };
  for (const [name, part] of Object.entries(duneKeelParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(duneKeelImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
