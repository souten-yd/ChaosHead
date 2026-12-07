'use strict';

const rootGripImages = {};
const rootGripReady = loadSurveyLayers(rootGripParts, rootGripImages);

function drawRootGrip(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const sweep = mode === 'attack' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const lock = mode === 'special' ? pulse : 0;
  const snap = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .58) * 5) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  drawSurveyLayers(ctx, rootGripParts, rootGripImages,
    x + scale * (9 * snap - 6 * hit), y + scale * (4 * stride + 6 * fall - 5 * rise), scale, 1 - fall, {
      brace: [.13 * stride + .20 * lock - .19 * snap],
      lower_root: [-.20 * stride - .25 * lock - .42 * snap + .14 * fall],
      chassis: [0],
      upper_root: [.19 * stride + .50 * sweep + .23 * lock + .38 * snap - .18 * hit - .12 * rise],
    });
}
