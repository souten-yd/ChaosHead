'use strict';

const spanStalkerImages = {};
const spanStalkerReady = loadSurveyLayers(spanStalkerParts, spanStalkerImages);

function drawSpanStalker(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const stride=mode==='move'?Math.sin(seconds*8):0;
  const brace=mode==='attack'?pulse:0;
  const strike=mode==='finisher'?Math.max(0,1-Math.abs(phase-.58)*5):0;
  drawSurveyLayers(ctx, spanStalkerParts, spanStalkerImages,
    x+scale*(15*strike-7*hit), y+scale*(3*stride+5*brace-7*strike+7*fall-4*rise), scale, 1-fall, {
      rear_leg: [-.22*stride+.23*brace+.15*fall+.25*strike],
      front_leg: [.27*stride-.21*brace-.37*strike-.17*fall],
      neck: [.08*stride+.20*brace+.42*strike-.16*hit-.19*rise],
      chassis: [0],
    });
}
