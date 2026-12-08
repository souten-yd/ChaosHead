const choirVaultRig = paintedKeyframeRig(choirVaultParts, {
  move: {thrust:0, parts:{
    upper_shell: [0.08, -1, 0.05],
    oar_top: [0.25, 0, 0.23],
    oar_bottom: [-0.21, 0, 0.71],
  }},
  attack: {thrust:4, parts:{
    upper_shell: [-0.12, 0, 0.36],
    oar_top: [-0.33, 0, 0.59],
    oar_bottom: [-0.13, 0, 0.48],
  }},
  special: {thrust:-5, parts:{
    upper_shell: [-0.22, -1, 0.49],
    oar_top: [0.27, 0, 0.35],
    oar_bottom: [-0.26, 0, 0.52],
  }},
  finisher: {thrust:11, parts:{
    upper_shell: [-0.25, 0, 0.58],
    oar_top: [-0.5, 0, 0.59],
    oar_bottom: [0.47, 1, 0.72],
  }},
}, 0.85);
