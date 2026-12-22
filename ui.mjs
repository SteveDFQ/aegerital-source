import { createRequire } from 'module';
const { chromium } = createRequire('C:/Users/Stefan/AppData/Roaming/npm/node_modules/@playwright/cli/package.json')('playwright-core');
const U = process.argv[2], O = 'C:/Users/Stefan/Documents/danube/aegerital/work/';
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const issues = [], ok = (c, t) => { console.log(c ? 'ok  ' : 'FAIL', t); if (!c) issues.push(t); };
const open = async (w, h, q = '') => { const p = await b.newPage({ viewport: { width: w, height: h } }); p.on('pageerror', (e) => issues.push('ERR ' + e.message)); p.on('console', (m) => m.type() === 'error' && issues.push('CON ' + m.text().slice(0, 200))); p.on('response', (r) => r.status() >= 400 && issues.push(r.status() + ' ' + r.url().split('?')[0])); await p.goto(U + q, { waitUntil: 'load' }); await p.waitForTimeout(3000); return p; };
const desk = async () => {
  const p = await open(1300, 850), cut = () => p.evaluate(() => document.body.style.getPropertyValue('--cut'));
  ok(await cut() === '50%', 'opens in compare mode');
  const kb = await p.locator('.knob').boundingBox(), kx = kb.x + kb.width / 2, ky = kb.y + kb.height / 2; await p.mouse.move(kx, ky); await p.mouse.down(); await p.mouse.move(kx + 250, ky, { steps: 5 }); await p.mouse.up(); ok(parseFloat(await cut()) > 65, 'divider drags to ' + await cut());
  const c0 = parseFloat(await cut()); await p.focus('#divider'); await p.keyboard.press('ArrowLeft'); ok(parseFloat(await cut()) < c0, 'divider moves with the keyboard');
  const h0 = await p.evaluate(() => location.hash); await p.mouse.move(500, 150); await p.mouse.down(); await p.mouse.move(420, 200, { steps: 6 }); await p.mouse.up(); await p.waitForTimeout(900); const h1 = await p.evaluate(() => location.hash); ok(h0 !== h1, 'dragging the photo moves the map too');
  await p.click('#show [data-v=photo]'); await p.waitForTimeout(400); ok(await p.isVisible('.maplibregl-ctrl-zoom-in') && await p.isVisible('.maplibregl-ctrl-attrib'), 'controls and sources stay in photo mode'); await p.screenshot({ path: O + 'u1.png' });
  await p.click('.maplibregl-ctrl-zoom-in'); await p.waitForTimeout(700); ok(await p.evaluate(() => location.hash) !== h1, 'zoom button works over the photo');
  await p.click('#show [data-v=map]'); await p.uncheck('#zone'); const off = (await p.url()).includes('zone=0'); await p.check('#zone'); ok(off && !(await p.url()).includes('zone='), 'strip switches off and on');
  await p.click('#dim [data-v="3d"]'); await p.waitForTimeout(3500); ok((await p.url()).includes('view=3d'), '3D on'); await p.click('#dim [data-v="2d"]'); await p.waitForTimeout(1500); ok(!(await p.url()).includes('view=3d'), '2D again');
  for (const t of ['Orchards', 'Along the stream', 'Forest edge', 'Village', 'Whole sheet']) { await p.click(`#spots button:text-is("${t}")`); await p.waitForTimeout(3300); if (t !== 'Whole sheet') await p.screenshot({ path: O + 'spot_' + t.split(' ')[0] + '.png' }); }
  ok(issues.length === 0, 'all five places open without errors'); await p.close();
};
const popup = async () => { const p = await open(1300, 850, '?show=map#18.2/47.12885/8.58055'); let hit = false; for (let y = 200; y < 700 && !hit; y += 45) for (let x = 420; x < 1200 && !hit; x += 45) { await p.mouse.click(x, y); hit = await p.locator('.maplibregl-popup').count() > 0; } ok(hit, 'click on a tree: ' + (hit ? (await p.innerText('.maplibregl-popup-content')).replace(/\n/g, ' ') : 'none')); await p.close(); };
const phone = async () => { const p = await open(390, 844); ok(await p.evaluate(() => document.documentElement.scrollWidth) <= 390, 'phone: no sideways scroll'); await p.screenshot({ path: O + 'phone.png' }); await p.close(); };
await Promise.all([desk(), popup(), phone()]);
console.log('ISSUES', [...new Set(issues)]); await b.close();
