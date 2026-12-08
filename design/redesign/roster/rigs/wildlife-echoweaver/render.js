'use strict';

const echoWeaverImages = {};
const echoWeaverReady = loadSurveyLayers(echoWeaverParts, echoWeaverImages);

function drawEchoWeaver(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const glide = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const lag = mode === 'move' ? Math.sin(seconds * 7 - .9) : 0;
  const lunge = mode === 'attack' ? pulse : 0;
  const call = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  drawSurveyLayers(ctx, echoWeaverParts, echoWeaverImages,
    x + scale * (13 * lunge - 16 * call - 6 * hit), y + scale * (4 * glide - 5 * lunge + 7 * fall - 6 * rise), scale, 1 - fall, {
      upper_tail: [.22 * glide - .21 * lunge + .48 * call + .14 * fall],
      lower_tail: [.23 * lag - .17 * lunge + .35 * call - .17 * fall],
      ears: [.12 * glide -.24 * lunge + .32 * call -.20 * hit -.17 * rise],
      fins: [.13 * lag + .15 * lunge - .28 * call],
      chassis: [0],
    });
}
