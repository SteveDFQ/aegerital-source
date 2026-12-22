import { createRequire } from 'module';
const { chromium } = createRequire('C:/Users/Stefan/AppData/Roaming/npm/node_modules/@playwright/cli/package.json')('playwright-core');
const b = await chromium.launch({ channel: 'chrome', headless: true }), O = 'C:/Users/Stefan/Documents/danube/site/img/';
const p = await b.newPage({ viewport: { width: 1300, height: 820 }, deviceScaleFactor: 1.5 });
await p.goto('http://127.0.0.1:8765/aegerital/'); await p.waitForFunction(() => document.querySelector('#result dl'), null, { timeout: 30000 }); await p.waitForTimeout(6000);
await p.screenshot({ path: O + 'ae_tool.jpg', type: 'jpeg', quality: 84 });
await p.evaluate(() => { window.print = () => { window.__printed = true; }; }); await p.locator('#pdf').click(); await p.waitForFunction(() => window.__printed, null, { timeout: 30000 });
await p.emulateMedia({ media: 'print' }); await p.locator('#print').screenshot({ path: 'work/print_raw.png' }); console.log('shots done'); await b.close();
