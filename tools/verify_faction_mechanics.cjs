const assert = require('node:assert/strict');
const { resolve } = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function verify() {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.addInitScript(() => {
      window.requestAnimationFrame = callback => {
        window.renderFrame = callback;
        return 1;
      };
    });
    const lab = resolve(__dirname, '../design/faction-mechanics/index.html');
    await page.goto(pathToFileURL(lab).href);
    const options = await page.locator('#unit option').evaluateAll(nodes => nodes.map(node => node.value));
    assert(options.length > 0);
    assert.equal(new Set(options).size, options.length);

    const sequences = new Map();
    for (const id of options) {
      await page.selectOption('#unit', id);
      const buttons = await page.locator('#moves button').all();
      assert.equal(buttons.length, 5, id);
      for (const button of buttons) {
        await button.click();
        const label = id + ' ' + await button.textContent();
        const frames = await page.evaluate(() => {
          const canvas = document.querySelector('canvas');
          return [260, 890, 1210, 1700].map(time => {
            window.renderFrame(started + time);
            return canvas.toDataURL();
          });
        });
        assert(new Set(frames).size > 1, `${label} uses a static image`);
        const sequence = frames.join();
        assert(!sequences.has(sequence), `${label} repeats ${sequences.get(sequence)}`);
        sequences.set(sequence, label);
      }
    }
    assert.deepEqual(errors, []);
    console.log(`${options.length} machines, ${sequences.size} distinct animated mode sequences`);
  } finally {
    await browser.close();
  }
}

verify().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
