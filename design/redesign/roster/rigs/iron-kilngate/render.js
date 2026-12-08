'use strict';

const kilnGateImages = {};
const kilnGateReady = loadSurveyLayers(kilnGateParts, kilnGateImages);

function drawKilnGate(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const gait = mode === 'move' ? Math.sin(seconds * 9) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const salute = mode === 'victory' ? pulse : 0;
  const charge = mode === 'attack' ? pulse : 0;
  const brace = mode === 'special' ? pulse : 0;
  const slam = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * (phase - .5)) : 0;

  drawSurveyLayers(ctx, kilnGateParts, kilnGateImages,
    x + scale * (15 * charge + 14 * Math.max(0, slam) - 7 * hit),
    y + scale * (3 * brace + 9 * fall - 2 * Math.abs(gait)), scale, 1 - fall, {
      rear_leg: [.19 * gait + .14 * brace + .13 * fall, -4 * Math.max(0, gait)],
      middle_leg: [-.20 * gait - .11 * brace, -5 * Math.max(0, -gait)],
      front_leg: [.17 * gait - .17 * charge - .18 * brace - .21 * fall, -4 * Math.max(0, gait)],
      chassis: [0],
      hammer: [-.05 * gait - .18 * charge - .42 * brace + .93 * slam + .24 * fall - .22 * salute],
    });
}
