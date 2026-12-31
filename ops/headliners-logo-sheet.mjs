// the logo on its grounds and at size: node ops/headliners-logo-sheet.mjs [svg] [out]
import { chromium } from 'playwright'; import fs from 'node:fs';
const f = process.argv[2] || 'brand/headliners/logo-options/4-headliner.svg', out = process.argv[3] || f.replace('.svg', '-sheet.png'), s = fs.readFileSync(f, 'utf8');
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), p = await b.newPage({ viewport: { width: 1500, height: 1500 } });
const at = (w, bg, css = '') => `<div style="background:${bg};display:grid;place-items:center;${css}"><div style="width:${w}px">${s}</div></div>`;
await p.setContent(`<style>*{margin:0}svg{display:block;width:100%}</style><div style="display:grid;grid-template:860px 640px / 1fr 1fr">${at(1300, '#1B1512', 'grid-column:1/3')}${at(640, '#FF4A14')}<div style="display:grid;grid-template-rows:1fr 1fr">${at(420, '#F3EEE6')}<div style="background:#2B5C8A;display:flex;align-items:center;justify-content:space-evenly"><div style="width:230px">${s}</div><div style="width:96px">${s}</div></div></div></div>`);
await p.screenshot({ path: out });
await p.setContent(`<style>*{margin:0}svg{display:block;width:2400px}</style><div id=x style="width:2400px">${s}</div>`); await p.setViewportSize({ width: 2400, height: 1600 });
await p.locator('#x').screenshot({ path: f.replace('.svg', '.png'), omitBackground: true }); await b.close();
