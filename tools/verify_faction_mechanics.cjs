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
    await page.selectOption('#unit','orbit-keel');
    await page.locator('#duel-toggle').click();
    await page.selectOption('#opponent','abyss-siphon');
    await page.locator('#duel-start').click();
    const actions=page.locator('#duel-actions button');
    assert(await actions.nth(4).isDisabled(), 'ultimate requires charge');
    for(const attack of [0,2,4,2,2,2,2]) {
      if(await actions.nth(attack).isDisabled())break;
      await actions.nth(attack).click();
      await page.evaluate(()=>window.renderFrame(Duel.time+1100));
    }
    const result=await page.evaluate(()=>Duel.fighters.map(({hp,energy})=>({hp,energy})));
    assert(result.every(({hp})=>hp<100), 'both fighters take damage');
    assert(result.some(({hp})=>hp===0), 'duel ends with a knockout');
    await page.locator('#duel-start').click();
    assert(await page.evaluate(()=>Duel.fighters.every(({hp,energy})=>hp===100&&energy===0)));
    const interactions=await page.evaluate(()=>{
      const ids=units.map(unit=>unit.id);
      const profiles=Object.keys(duelProfiles);
      const allProfiles=ids.length===profiles.length && ids.every(id=>profiles.includes(id));
      function exchange(left,right,leftIndex,rightIndex,distance) {
        Duel.start(units.find(u=>u.id===left),units.find(u=>u.id===right),0);
        const [a,b]=Duel.fighters;
        b.x=a.x+distance;
        a.energy=b.energy=3;
        Duel.pending=[
          {side:0,move:Duel.moves(a.unit)[leftIndex]},
          {side:1,move:Duel.moves(b.unit)[rightIndex]},
        ];
        Duel.resolve(1100);
        return {distance:b.x-a.x,leftHp:a.hp,rightHp:b.hp};
      }
      return {
        allProfiles,
        guard:exchange('ally-lifeline','army-shunt',3,2,170),
        pull:exchange('iron-reclaimer','army-shunt',3,2,235),
        step:exchange('hybrid-tendon','army-shunt',3,2,215),
        miss:exchange('wildlife-flintback','army-shunt',2,2,260),
      };
    });
    assert(interactions.allProfiles, 'every machine has a dedicated combat profile');
    assert.equal(interactions.guard.leftHp,100);
    assert.equal(interactions.pull.distance,161);
    assert.equal(interactions.step.distance,145);
    assert.equal(interactions.step.rightHp,75);
    assert.equal(interactions.miss.rightHp,100);
    await page.locator('#duel-toggle').click();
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
