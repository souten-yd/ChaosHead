const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {crc32} = require('node:zlib');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '..');
const read = file => fs.readFileSync(path.join(root, file));
const lab = 'design/faction-mechanics';
const bundle = read(lab + '/faction-parts.generated.js').toString();
const catalog = JSON.parse(read('runtime/catalog.json'));
const atlasManifest = JSON.parse(read(lab + '/cores3/manifest.json'));
const idPairs = {
  'abyss-vent': 'enemy-abyss-00',
  'abyss-siphon': 'enemy-abyss-01',
  'abyss-bathy': 'enemy-abyss-18',
  'swarm-stitch': 'enemy-swarm-01',
  'swarm-lantern': 'enemy-swarm-20',
};
const parts = JSON.parse(bundle.split('const factionPartSources = ')[1].trim().slice(0, -1));

function verifyAssets() {
  assert.deepEqual(Object.keys(parts), Object.keys(idPairs));
  const digest = createHash('sha256');
  for (const file of ['faction-parts.generated.js', 'faction-art.js', 'abyss-art.js', 'soft-body.js', 'swarm.js']) digest.update(read(lab + '/' + file));
  const expectedSourceHash = digest.digest('hex');
  for (const [id, key] of Object.entries(idPairs)) {
    for (const [role, uri] of Object.entries(parts[id])) {
      const [family, name] = id.split('-');
      const source = read(lab + '/art/' + family + '/' + name + '-' + role + '.png');
      assert.equal(uri, 'data:image/png;base64,' + source.toString('base64'));
    }
    const unit = catalog.units.find(unit => unit.key === key);
    const record = atlasManifest.records.find(record => record.id === unit.runtimeKey);
    assert.equal(record.path, key + '.rgb');
    assert.equal(record.artSourceSha256, expectedSourceHash, key + ' atlas is stale');
    assert.deepEqual([record.width, record.height, record.frames], [72, 56, 35]);
    const raw = read(lab + '/cores3/' + record.path);
    assert.equal(raw.length, 282240);
    assert.equal(createHash('sha256').update(raw).digest('hex'), record.sha256);
    assert.equal(crc32(raw), record.crc32);
    if (id.startsWith('swarm-')) {
      for (let frame = 0; frame < record.frames; frame++) {
        for (let y = 0; y < record.height; y++) {
          const xs = y === 0 || y === record.height - 1 ? Array.from({length: record.width}, (_, x) => x) : [0, record.width - 1];
          for (const x of xs) {
            const offset = ((frame * record.height + y) * record.width + x) * 2;
            assert.equal(raw.readUInt16LE(offset), 0xf81f, key + ' touches the edge in pose ' + frame);
          }
        }
      }
    }
    const header = read('runtime/FactionArt.h').toString();
    assert.ok(header.includes('{' + unit.runtimeKey + ',"/ChaosHead/story/variants/' + record.path + '",' + record.crc32 + 'u}'));
  }
  for (const file of ['game/index.html', 'preview/index.html']) {
    assert.ok(read(file).toString().includes(bundle), file + ' has stale faction parts');
  }
}

async function verifyBrowser(browser) {
  const page = await browser.newPage();
  const url = pathToFileURL(path.join(root, 'game/index.html')).href;
  await page.goto(url);
  const selection = await page.evaluate(async keys => {
    await drawFactionRig.ready;
    return {missing: drawFactionRig.missingArt(), present: keys.map(key => drawFactionRig.hasAuthoredArt(key))};
  }, Object.values(idPairs));
  assert.deepEqual(selection, {missing: [], present: Object.values(idPairs).map(() => true)});
  await page.close();

  for (const id of ['abyss-vent', 'swarm-stitch']) {
    const failed = await browser.newPage();
    await failed.addInitScript(uri => {
      const decode = Image.prototype.decode;
      Image.prototype.decode = function() {
        return this.src === uri ? Promise.reject(new Error('Injected decode failure')) : decode.call(this);
      };
    }, parts[id].hull);
    await failed.goto(url);
    const rendered = await failed.evaluate(async key => {
      await drawFactionRig.ready;
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      return {
        missing: drawFactionRig.missingArt(),
        drew: drawFactionRig(ctx, {key}, {state:0, side:1}, 80, 80, 0, 1.25, 0),
        visible: ctx.getImageData(0, 0, 160, 100).data.some((value, index) => index % 4 === 3 && value > 0),
      };
    }, idPairs[id]);
    assert.deepEqual(rendered, {missing: [id], drew: true, visible: true});
    await failed.close();
  }
}

(async () => {
  verifyAssets();
  const browser = await chromium.launch();
  try { await verifyBrowser(browser); }
  finally { await browser.close(); }
  console.log('Faction part sources, IDs, RGB565 sizes/CRC, offline embedding and decode fallback verified');
})().catch(error => {console.error(error);process.exitCode = 1;});
