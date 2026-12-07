'use strict';

const wheelBailiffImages = {};
const wheelBailiffReady = Promise.all(Object.entries(wheelBailiffParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  wheelBailiffImages[name] = image;
}));

function drawWheelBailiff(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const travel = mode === 'move' ? seconds : 0;
  const burst = mode === 'attack' ? pulse * Math.sin(phase * 12 * Math.PI) : 0;
  const brace = mode === 'special' || mode === 'finisher' ? pulse : 0;
  const grab = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .57) * 5) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (10 * grab - 6 * hit), y + scale * (2 * Math.sin(travel * 8) + 5 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;

  function part(name, angle, parentAngle = 0) {
    ctx.save();
    if (parentAngle) {
      const arm = wheelBailiffParts.upper_arm;
      const [ax, ay] = arm.origin.map((v, i) => v + arm.pivot[i]);
      ctx.translate(ax, ay);
      ctx.rotate(parentAngle);
      ctx.translate(-ax, -ay);
    }
    const {origin, pivot} = wheelBailiffParts[name];
    ctx.translate(origin[0] + pivot[0], origin[1] + pivot[1]);
    ctx.rotate(angle);
    ctx.drawImage(wheelBailiffImages[name], -pivot[0], -pivot[1]);
    ctx.restore();
  }

  const arm = -.36 * grab - .13 * brace + .08 * burst + .19 * fall;
  part('wheel', .30 * Math.sin(travel * 9) - .13 * hit + .22 * fall);
  part('chassis', 0);
  part('support', .24 * brace - .10 * Math.sin(travel * 8) + .18 * fall);
  part('upper_arm', arm);
  part('claw', -.21 * grab + .12 * burst - (mode === 'victory' ? .20 * pulse : 0), arm);
  ctx.restore();
}
