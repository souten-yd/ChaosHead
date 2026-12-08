'use strict';

const siltBellowsImages = {};
const siltBellowsReady = loadSurveyLayers(siltBellowsParts, siltBellowsImages);

function drawSiltBellows(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const amplitude = mode === 'move' ? .13 : 0;
  const lunge = mode === 'attack' ? pulse : 0;
  const coil = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const image = siltBellowsImages.chassis;
  const [left, top] = siltBellowsParts.chassis.origin;
  const sections = 8;
  const widths = Array.from({length:sections}, (_, i) => {
    const wave = amplitude * Math.sin(seconds * 9 - i * .85);
    return 1 + wave + .15 * lunge - .24 * coil - .11 * hit + .08 * rise;
  });
  const width = image.width / sections;
  const total = widths.reduce((sum, value) => sum + value, 0) * width;
  const tall = 1 - .11 * lunge + .20 * coil - .25 * fall + .15 * rise;

  ctx.save();
  ctx.translate(x + scale * (15 * lunge - 18 * coil - 5 * hit), y + scale * 6 * fall);
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  let dx = left + (image.width - total) / 2;
  const dy = top + image.height * (1 - tall);
  for (let i = 0; i < sections; i++) {
    const next = dx + width * widths[i];
    ctx.drawImage(image, i * width, 0, width, image.height,
      dx, dy, next - dx, image.height * tall);
    dx = next;
  }
  ctx.restore();
}
