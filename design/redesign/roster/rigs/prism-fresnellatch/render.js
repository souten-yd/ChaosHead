'use strict';

const fresnelLatchImages = {};
const fresnelLatchReady = loadSurveyLayers(fresnelLatchParts, fresnelLatchImages);

function drawFresnelLatch(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const drift = mode === 'move' ? Math.sin(seconds * 6) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const focus = mode === 'special' ? pulse : 0;
  const pulseOut = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  drawSurveyLayers(ctx, fresnelLatchParts, fresnelLatchImages,
    x - scale * (13 * pulseOut + 7 * hit), y + scale * (4 * drift + 7 * fall - 6 * rise), scale, 1 - fall, {
      top_petal: [.15 * drift - .24 * aim + .25 * focus + .39 * pulseOut + .15 * fall],
      rear_petal: [-.13 * drift + .16 * aim - .29 * focus - .28 * pulseOut - .17 * hit],
      lower_petal: [.12 * drift + .20 * aim - .27 * focus - .42 * pulseOut - .16 * fall],
      chassis: [0],
    });
}
