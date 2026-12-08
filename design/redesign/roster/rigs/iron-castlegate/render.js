const castleGateRig = paintedKeyframeRig(castleGateParts, {
  move: {thrust:0, parts:{
    upper_claw: [0.1, 0, 0.15],
    lower_claw: [-0.12, 0, 0.41],
    crawler: [0.06, 0, 0],
  }},
  attack: {thrust:5, parts:{
    upper_claw: [0.47, 0, 0.45],
    lower_claw: [-0.38, 0, 0.61],
    crawler: [0.04, 0, 0.5],
  }},
  special: {thrust:-4, parts:{
    upper_claw: [-0.25, 0, 0.36],
    lower_claw: [0.31, 0, 0.41],
    crawler: [-0.05, 1, 0.4],
  }},
  finisher: {thrust:11, parts:{
    upper_claw: [0.6, 0, 0.59],
    lower_claw: [-0.56, 0, 0.73],
    crawler: [0.08, -1, 0.72],
  }},
}, 1.0);
