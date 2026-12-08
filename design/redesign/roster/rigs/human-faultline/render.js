const faultlineRig = paintedKeyframeRig(faultlineParts, {
  move: {thrust:0, parts:{
    rear_leg: [0.17, -2, 0],
    piledriver: [0.06, 1, 0.45],
  }},
  attack: {thrust:-4, parts:{
    rear_leg: [-0.08, 0, 0.25],
    piledriver: [-0.27, -3, 0.44],
  }},
  special: {thrust:-7, parts:{
    rear_leg: [-0.17, 3, 0.3],
    piledriver: [-0.44, -4, 0.5],
  }},
  finisher: {thrust:10, parts:{
    rear_leg: [0.18, 1, 0.55],
    piledriver: [0.31, 2, 0.7],
  }},
}, 0.7);
