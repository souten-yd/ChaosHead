'use strict';

const forkSentinelImages = {};
const forkSentinelReady = Promise.all(Object.entries(forkSentinelParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  forkSentinelImages[name] = image;
}));

function drawForkSentinel(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const glide = mode === 'move' ? Math.sin(seconds * 6) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const focus = mode === 'special' ? pulse : 0;
  const discharge = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const lift = mode === 'victory' ? pulse : 0;
  const coreHeight = -5 * glide + 4 * aim - 9 * focus - 11 * discharge + 10 * fall - 8 * lift;

  ctx.save();
  ctx.translate(x - 5 * hit * scale, y);
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    chassis: .045 * glide - .09 * hit + .2 * fall,
    left_fork: -.16 * glide + .22 * aim - .26 * focus + .43 * discharge,
    right_fork: .16 * glide + .15 * aim + .24 * focus - .38 * discharge,
    core: .04 * glide + .10 * discharge + .13 * hit,
  };
  for (const [name, part] of Object.entries(forkSentinelParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py + (name === 'chassis' ? 0 : coreHeight));
    ctx.rotate(angles[name]);
    ctx.drawImage(forkSentinelImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
