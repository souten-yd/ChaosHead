'use strict';

const marshStiltImages = {};
const marshStiltReady = loadSurveyLayers(marshStiltParts, marshStiltImages);

function drawMarshStilt(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const step = mode === 'move' ? Math.sin(seconds * 10) : 0;
  const brace = mode === 'attack' || mode === 'finisher' ? pulse : 0;
  const stab = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .63) * 5) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  drawSurveyLayers(ctx, marshStiltParts, marshStiltImages,
    x + scale * (12 * stab - 5 * hit),
    y + scale * (2 * step + 8 * brace - 6 * stab + 6 * fall - 5 * rise), scale, 1 - fall, {
      left_legs: [-.16 * step + .19 * brace + .23 * stab + .15 * fall],
      middle_legs: [.14 * step -.15 * brace - .19 * stab],
      right_legs: [-.12 * step - .18 * brace - .31 * stab - .13 * fall],
      chassis: [0],
      feelers: [.10 * step + .26 * brace + .30 * stab - .17 * hit - .17 * rise],
    });
}
