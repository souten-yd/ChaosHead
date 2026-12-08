'use strict';

const coilWispImages = {};
const coilWispReady = loadSurveyLayers(coilWispParts, coilWispImages);

function drawCoilWisp(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const drift = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const slash = mode === 'attack' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const coil = mode === 'finisher' ? pulse : 0;
  const snap = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .62) * 6) : 0;
  drawSurveyLayers(ctx, coilWispParts, coilWispImages,
    x + scale * (14 * snap - 8 * hit), y + scale * (4 * drift + 7 * fall - 6 * rise), scale, 1 - fall, {
      shell: [-.08 * drift - .20 * coil + .27 * snap + .12 * fall],
      tendrils: [.19 * drift + .37 * slash - .29 * coil + .50 * snap - .18 * hit],
      fins: [-.19 * drift + .23 * coil - .25 * snap],
      chassis: [0],
    });
}
