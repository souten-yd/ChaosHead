'use strict';

const liftMasonImages = {};
const liftMasonReady = loadSurveyLayers(liftMasonParts, liftMasonImages);

function drawLiftMason(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const stride = mode === 'move' ? Math.sin(seconds * 9) : 0;
  const sweep = mode === 'attack' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const clamp = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .62) * 5) : 0;
  drawSurveyLayers(ctx, liftMasonParts, liftMasonImages,
    x + scale * (13 * clamp - 6 * hit), y + scale * (2 * stride + 6 * fall - 4 * rise), scale, 1 - fall, {
      lift: [.10 * stride - .12 * sweep + .29 * clamp - .14 * hit - .17 * rise],
      rear_legs: [-.21 * stride + .24 * clamp + .12 * fall],
      front_legs: [.25 * stride - .30 * clamp - .13 * fall],
      claw: [.12 * stride + .49 * sweep + .58 * clamp],
      chassis: [0],
    });
}
