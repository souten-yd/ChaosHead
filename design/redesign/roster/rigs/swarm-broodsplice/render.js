const broodSpliceRig = paintedKeyframeRig(broodSpliceParts, {
  move: {thrust:0, parts:{
    tail: [-0.13, 2, 0.31],
    wing: [0.2, 0, 0.06],
    claw: [0.09, -4, 0.62],
  }},
  attack: {thrust:7, parts:{
    tail: [0.14, 0, 0.5],
    wing: [0.14, 0, 0.42],
    claw: [0.34, -2, 0.67],
  }},
  special: {thrust:-6, parts:{
    tail: [-0.22, 1, 0.37],
    wing: [-0.27, 0, 0.35],
    claw: [-0.36, 1, 0.44],
  }},
  finisher: {thrust:13, parts:{
    tail: [0.25, -1, 0.62],
    wing: [0.29, 0, 0.66],
    claw: [0.56, -3, 0.79],
  }},
}, 1.15);
