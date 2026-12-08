'use strict';

const siltPistonImages = {};
const siltPistonReady = loadSurveyLayers(siltPistonParts, siltPistonImages);

function drawSiltPiston(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const step = mode === 'move' ? Math.sin(seconds * 9) : 0;
  const compress = mode === 'attack' ? pulse : 0;
  const release = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .57) * 5) : 0;
  drawSurveyLayers(ctx, siltPistonParts, siltPistonImages,
    x + scale * (20 * release - 6 * hit), y + scale * (2 * step + 5 * compress - 14 * release + 6 * fall - 4 * rise), scale, 1 - fall, {
      rear_foot: [-.20 * step + .22 * compress -.38 * release],
      front_foot: [.17 * step -.23 * compress + .24 * release],
      piston: [.13 * step + .28 * compress -.41 * release -.15 * hit, 3 * compress],
      chassis: [0],
    });
}
