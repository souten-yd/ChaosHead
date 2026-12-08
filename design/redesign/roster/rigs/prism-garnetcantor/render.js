const garnetCantorRig = paintedKeyframeRig(garnetCantorParts, {
  move: {thrust:0, parts:{
    upper_petal: [0.07, 1, 0.18],
    lower_petal: [-0.09, 0, 0.42],
  }},
  attack: {thrust:-4, parts:{
    upper_petal: [0.18, -1, 0.53],
    lower_petal: [-0.16, 0, 0.5],
  }},
  special: {thrust:-6, parts:{
    upper_petal: [0.26, 1, 0.3],
    lower_petal: [-0.38, 1, 0.48],
  }},
  finisher: {thrust:8, parts:{
    upper_petal: [-0.31, -2, 0.71],
    lower_petal: [0.26, 1, 0.77],
  }},
}, 1.45);
