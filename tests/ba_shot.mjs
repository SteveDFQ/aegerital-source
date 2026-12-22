import { createRequire } from 'module';
const { chromium } = createRequire('C:/Users/Stefan/AppData/Roaming/npm/node_modules/@playwright/cli/package.json')('playwright-core');
const b = await chromium.launch({ channel: 'chrome', headless: true }); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
await p.goto('http://127.0.0.1:8765/'); await p.evaluate(() => document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; })); await p.waitForTimeout(2000);
await p.locator('.ba').screenshot({ path: 'work/ba_sec.png' }); await p.locator('.gcard').first().screenshot({ path: 'work/g1.png' }); await b.close();
