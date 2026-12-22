import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire('C:/Users/Stefan/AppData/Roaming/npm/node_modules/@playwright/cli/package.json')('playwright-core');
const KEY = fs.readFileSync('C:/Users/Stefan/Documents/danube/site/novisad/index.html', 'utf8').match(/KEY = '([^']+)'/)[1];
const b = await chromium.launch({ channel: 'chrome', headless: true }), p = await b.newPage({ viewport: { width: 900, height: 600 } }), bad = [];
p.on('pageerror', (e) => bad.push(e.message)); p.on('console', (m) => m.type() === 'error' && bad.push(m.text().slice(0, 150)));
await p.goto('http://127.0.0.1:8765/danube/');
const r = await p.evaluate(async (KEY) => {
  const maplibregl = await import('/danube/lib/maplibre-gl.mjs');
  document.body.innerHTML = '<div id="map" style="position:fixed;inset:0"></div>';
  // the README snippet
  const style = await (await fetch('/novisad/styles/light.json')).json();
  style.sprite = new URL('/novisad/sprites/light', location.href).href;
  const map = new maplibregl.Map({
    container: 'map', style, center: [19.845, 45.255], zoom: 14,
    transformRequest: (url) => url.startsWith('https://api.maptiler.com/') ? { url: url + (url.includes('?') ? '&' : '?') + 'key=' + KEY } : { url },
  });
  await new Promise((ok, no) => { map.once('idle', ok); setTimeout(() => no('timeout'), 25000); });
  return { layers: map.getStyle().layers.length, rendered: map.queryRenderedFeatures().length };
}, KEY);
await p.screenshot({ path: 'work/snip.png' }); console.log(JSON.stringify(r), 'errors', bad); await b.close();
