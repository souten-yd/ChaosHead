const censerNeedleRig = paintedKeyframeRig(censerNeedleParts, {
  move: {thrust:0, parts:{
    wing: [0.28, 0, 0],
    abdomen: [0.12, 0, 0.12],
    needle: [0.09, 2, 0.49],
  }},
  attack: {thrust:10, parts:{
    wing: [-0.1, -1, 0.55],
    abdomen: [0.11, 0, 0.42],
    needle: [-0.29, 0, 0.59],
  }},
  special: {thrust:-5, parts:{
    wing: [-0.16, 0, 0.37],
    abdomen: [0.25, 0, 0.52],
    needle: [0.23, -3, 0.7],
  }},
  finisher: {thrust:16, parts:{
    wing: [0.35, 0, 0.62],
    abdomen: [-0.2, -3, 0.66],
    needle: [-0.48, 0, 0.72],
  }},
}, 2.8);
