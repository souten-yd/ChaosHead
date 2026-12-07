'use strict';

const plumbTriadImages = {};
const plumbTriadReady = loadSurveyLayers(plumbTriadParts, plumbTriadImages);

function drawPlumbTriad(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const step = mode === 'move' ? Math.sin(seconds * 9) : 0;
  const measure = mode === 'attack' ? pulse : 0;
  const spike = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .55) * 5) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const lift = mode === 'victory' ? pulse : 0;
  drawSurveyLayers(ctx, plumbTriadParts, plumbTriadImages,
    x - 5 * hit * scale, y + scale * (2 * step + 6 * fall), scale, 1 - fall, {
      left_leg: [-.22 * step + .20 * spike + .14 * fall],
      right_leg: [.19 * step - .24 * spike - .17 * fall],
      probe: [.14 * step - .17 * measure, 5 * measure + 8 * spike],
      chassis: [0],
      lens: [.09 * step + .18 * measure + .40 * spike - .12 * hit, -6 * measure - 9 * lift],
    });
}
