const marrowSailRig = paintedKeyframeRig(marrowSailParts, {
  move: {thrust:0, parts:{
    armored_tail: [0.15, 0, 0.1],
    sail: [0.05, 0, 0.43],
    jaw: [-0.1, 0, 0.73],
    foreleg: [0.19, -4, 0.48],
  }},
  attack: {thrust:7, parts:{
    armored_tail: [-0.11, 0, 0.55],
    sail: [-0.08, -1, 0.45],
    jaw: [0.29, 0, 0.55],
    foreleg: [-0.13, 2, 0.5],
  }},
  special: {thrust:-4, parts:{
    armored_tail: [-0.24, 0, 0.41],
    sail: [-0.2, -2, 0.43],
    jaw: [-0.22, -1, 0.52],
    foreleg: [0.17, 0, 0.51],
  }},
  finisher: {thrust:13, parts:{
    armored_tail: [0.31, 0, 0.69],
    sail: [0.27, 1, 0.77],
    jaw: [0.35, 1, 0.7],
    foreleg: [-0.21, -1, 0.58],
  }},
}, 0.8);
