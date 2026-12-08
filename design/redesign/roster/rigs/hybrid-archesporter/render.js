'use strict';

const archesPorterImages = {};
const archesPorterReady = loadSurveyLayers(archesPorterParts, archesPorterImages);

function drawArchesPorter(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const stride = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const rear = mode === 'attack' ? pulse : 0;
  const stomp = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .61) * 5) : 0;
  drawSurveyLayers(ctx, archesPorterParts, archesPorterImages,
    x + scale * (13 * rear + 10 * stomp - 6 * hit), y + scale * (2 * stride - 8 * rear + 6 * stomp + 6 * fall), scale, 1 - fall, {
      arch: [.07 * stride -.21 * rear + .25 * stomp + .16 * fall -.18 * rise],
      rear_legs: [-.19 * stride + .17 * rear -.21 * stomp],
      front_legs: [.25 * stride -.34 * rear + .28 * stomp],
      chassis: [0],
    });
}
