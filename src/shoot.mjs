// Screenshot every .panel in profile.html, light and dark, into ../assets/<id>-light.png / -dark.png
import { chromium } from '/home/aditya/projects/eleven-fifty-nine/node_modules/playwright/index.mjs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const out = path.join(here, '..', 'assets');
const b = await chromium.launch({
  executablePath: '/home/aditya/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell',
});
const p = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2, reducedMotion: 'reduce' });
await p.goto('file://' + path.join(here, 'profile.html'));
await p.evaluate(() => document.fonts.ready);
await p.waitForTimeout(600);
// every project card the same height, so two side by side line up in the README
await p.evaluate(() => {
  const cs = [...document.querySelectorAll('.cardbox .icard')];
  const h = Math.max(...cs.map(c => c.getBoundingClientRect().height));
  cs.forEach(c => { c.style.minHeight = h + 'px'; c.style.boxSizing = 'border-box'; c.style.display = 'flex'; c.style.flexDirection = 'column'; });
  document.querySelectorAll('.cardbox .iact').forEach(a => { a.style.marginTop = 'auto'; });
});
const ids = await p.$$eval('.panel', els => els.map(e => e.id));
for (const theme of ['light', 'dark']) {
  await p.evaluate(t => document.querySelector('.sk').setAttribute('data-theme', t), theme);
  await p.waitForTimeout(300);
  for (const id of ids) {
    await p.locator('div.panel#' + id).screenshot({ path: path.join(out, `${id}-${theme}.png`) });
  }
}
await b.close();
console.log('shot', ids.length * 2, 'pictures');
