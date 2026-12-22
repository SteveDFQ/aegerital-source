import { createRequire } from 'module';
const { chromium } = createRequire('C:/Users/Stefan/AppData/Roaming/npm/node_modules/@playwright/cli/package.json')('playwright-core');
const b = await chromium.launch({ channel: 'chrome', headless: true }), bad = [];
const shot = async (w, out) => { const p = await b.newPage({ viewport: { width: w, height: 900 } }); p.on('response', (r) => r.status() >= 400 && bad.push(r.url())); await p.goto('http://127.0.0.1:8765/', { waitUntil: 'load' }); await p.evaluate(() => document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; })); await p.waitForTimeout(1500); console.log(w, 'width', await p.evaluate(() => document.documentElement.scrollWidth), 'broken images', await p.evaluate(() => [...document.images].filter((i) => !i.naturalWidth).length)); await p.locator('#aegerital').screenshot({ path: 'work/' + out }); await p.close(); };
await Promise.all([shot(1200, 'pg.png'), shot(390, 'pgm.png')]); console.log('bad', bad); await b.close();
