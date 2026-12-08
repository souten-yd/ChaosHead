'use strict';

const seamSerpentImages = {};
const seamSerpentReady = loadSurveyLayers(seamSerpentParts, seamSerpentImages);

function drawSeamSerpent(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const wave=mode==='move'?Math.sin(seconds*9):0;
  const trail=mode==='move'?Math.sin(seconds*9-.9):0;
  const lunge=mode==='attack'?pulse:0;
  const lash=mode==='finisher'?pulse*Math.sin(2*Math.PI*phase):0;
  drawSurveyLayers(ctx, seamSerpentParts, seamSerpentImages,
    x+scale*(15*lunge-22*lash-6*hit), y+scale*(3*wave-6*lunge+7*fall), scale, 1-fall, {
      tail: [.32*trail-.34*lunge+.52*lash+.14*fall-.23*rise],
      midsection: [.17*wave-.16*lunge+.24*lash],
      head: [-.14*wave+.23*lunge-.34*lash-.18*hit],
      chassis: [0],
    });
}
