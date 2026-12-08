const graftRakerRig = paintedKeyframeRig(graftRakerParts, {
  move: {thrust:0, parts:{
    root_tail: [0.12, 1, 0.2],
    hind_root: [0.21, -4, 0.5],
    rake: [0.2, 1, 0],
  }},
  attack: {thrust:8, parts:{
    root_tail: [0.08, 0, 0.4],
    hind_root: [0.1, 1, 0.36],
    rake: [0.5, -2, 0.64],
  }},
  special: {thrust:-6, parts:{
    root_tail: [-0.3, 0, 0.42],
    hind_root: [-0.1, 0, 0.5],
    rake: [-0.3, -5, 0.5],
  }},
  finisher: {thrust:11, parts:{
    root_tail: [0.14, 1, 0.61],
    hind_root: [0.2, -1, 0.61],
    rake: [0.65, 2, 0.77],
  }},
}, 1.3);
