'use strict';

const telltaleImages = {};
const telltaleReady = Promise.all(Object.entries(telltaleParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  if (image.width !== part.size[0] || image.height !== part.size[1]) throw Error('Invalid part: ' + name);
  telltaleImages[name] = image;
}));

function drawTelltale(ctx, x, y, scale, mode, time) {
  const pulse = Math.sin(time * 4);
  const phase = time % 2.4 / 2.4;
  const action = Math.sin(phase * Math.PI) ** 2;
  const drop = {rest:0, move:15, attack:15*(1-action), hit:13*action, death:26*phase, victory:4*action}[mode];
  const tilt = {rest:0, move:0, attack:-.08*action, hit:-.18*action, death:.55*phase, victory:.075*pulse}[mode];

  ctx.save();
  ctx.translate(x + (mode === 'hit' ? -action * 6 * scale : 0), y + (mode === "move" ? pulse * 4 * scale : 0));
  ctx.scale(scale, scale);
  if (mode === 'death') ctx.globalAlpha *= 1-phase;
  const {origin:railOrigin} = telltaleParts.rail;
  ctx.drawImage(telltaleImages.rail, railOrigin[0], railOrigin[1] + drop);
  const {origin, pivot} = telltaleParts.lens;
  ctx.save();
  ctx.translate(origin[0]+pivot[0], origin[1]+pivot[1]+drop);
  ctx.rotate(tilt);
  ctx.drawImage(telltaleImages.lens, -pivot[0], -pivot[1]);
  ctx.restore();
  ctx.drawImage(telltaleImages.chassis, ...telltaleParts.chassis.origin);
  ctx.restore();
}
