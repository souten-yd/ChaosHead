'use strict';

const factionArt = new Map();
const factionArtReady = Promise.all(Object.entries(factionPartSources).map(async ([id, sources]) => {
  try {
    const entries = await Promise.all(Object.entries(sources).map(async ([role, source]) => {
      const image = new Image();
      image.src = source;
      await image.decode();
      return [role, image];
    }));
    factionArt.set(id, Object.fromEntries(entries));
  } catch (error) {
    console.error('Faction art decode failed: ' + id, error);
  }
}));
