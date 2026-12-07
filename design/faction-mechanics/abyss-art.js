'use strict';

// PNGs use a root-to-tip texture axis. The soft-body spine supplies the
// positions and widths so movement and effect sockets share the same pose.
const abyssArt = new Map();
const abyssArtReady = Promise.all(Object.entries(abyssPartSources).map(async ([id, sources]) => {
  try {
    const entries = await Promise.all(Object.entries(sources).map(async ([role, source]) => {
      const image = new Image();
      image.src = source;
      await image.decode();
      return [role, image];
    }));
    abyssArt.set(id, Object.fromEntries(entries));
  } catch (error) {
    console.error('Faction art decode failed: ' + id, error);
  }
}));

function drawAbyssRibbon(ctx, image, spine) {
  ctx.save();
  ctx.beginPath();
  for (const [i, node] of spine.entries()) {
    if (i === 0) ctx.moveTo(...node.left);
    else ctx.lineTo(...node.left);
  }
  for (let i = spine.length - 1; i >= 0; i--) ctx.lineTo(...spine[i].right);
  ctx.closePath();
  ctx.clip();
  const slice = image.width / (spine.length - 1);
  const base = ctx.getTransform();
  for (let i = 0; i < spine.length - 1; i++) {
    const from = spine[i], to = spine[i + 1];
    const dx = to.x - from.x, dy = to.y - from.y;
    const length = Math.hypot(dx, dy);
    // Bleed under the clip at each seam to cover the edge of the next slice.
    const width = Math.max(from.width, to.width) * 1.16;
    ctx.setTransform(base);
    ctx.translate(from.x, from.y);
    ctx.rotate(Math.atan2(dy, dx));
    ctx.drawImage(image, slice * i, 0, slice, image.height, -.65, -width, length + 1.3, width * 2);
  }
  ctx.restore();
}

function drawAbyssHull(ctx, image, unit, width, height) {
  ctx.save();
  if (unit.arms === 2) ctx.rotate(Math.PI / 2);
  const horizontal = unit.arms === 2 ? height : width;
  const vertical = unit.arms === 2 ? width : height;
  ctx.drawImage(image, -horizontal, -vertical, horizontal * 2, vertical * 2);
  ctx.restore();
}
