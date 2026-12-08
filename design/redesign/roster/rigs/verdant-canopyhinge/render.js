'use strict';

const canopyHingeImages = {};
const canopyHingeReady = loadSurveyLayers(canopyHingeParts, canopyHingeImages);

function drawCanopyHinge(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const step = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const brace = mode === 'attack' ? pulse : 0;
  const close = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .56) * 5) : 0;
  const windup = mode === 'finisher' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const lift = mode === 'victory' ? pulse : 0;

  drawSurveyLayers(ctx, canopyHingeParts, canopyHingeImages,
    x + scale * (12 * close - 5 * hit),
    y + scale * (3 * step + 4 * brace + 6 * fall - 5 * lift), scale, 1 - fall, {
      rear_roots: [-.20 * step + .16 * brace + .18 * close],
      front_roots: [.23 * step - .19 * brace - .25 * close],
      chassis: [0],
      low_claw: [-.15 * step + .26 * brace + .33 * windup - .58 * close + .14 * fall],
      high_claw: [.15 * step - .34 * brace - .39 * windup + .65 * close - .15 * hit - .20 * lift],
    });
}
