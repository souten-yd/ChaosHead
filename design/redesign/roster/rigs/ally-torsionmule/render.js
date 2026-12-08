'use strict';

const torsionMuleImages = {};
const torsionMuleReady = loadSurveyLayers(torsionMuleParts, torsionMuleImages);

function drawTorsionMule(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const walk = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const brace = mode === 'special' ? pulse : 0;
  const thrust = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .60) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  drawSurveyLayers(ctx, torsionMuleParts, torsionMuleImages,
    x + scale * (12 * thrust - 5 * hit), y + scale * (2 * walk + 5 * brace + 6 * fall), scale, 1 - fall, {
      rear_leg: [-.18 * walk + .21 * brace + .20 * thrust],
      front_leg: [.21 * walk - .22 * brace - .24 * thrust],
      chassis: [0],
      arm: [.06 * walk + .19 * aim + .28 * brace - .27 * thrust + .16 * fall - .17 * rise],
      tool: [.10 * walk + .25 * aim + .36 * brace - .34 * thrust - .16 * hit - .21 * rise, 5 * brace],
    });
}
