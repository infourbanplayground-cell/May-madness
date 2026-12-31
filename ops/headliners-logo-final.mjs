// HEADLINERS lockup: the owner's lettering beside the club's own logo, its artwork untouched (only its one ink changes). node ops/headliners-logo-final.mjs
import { chromium } from 'playwright'; import fs from 'node:fs';
const D = 'brand/headliners', O = `${D}/logo-options`, M = JSON.parse(fs.readFileSync(`${D}/mark.json`)), up = 'data:image/png;base64,' + fs.readFileSync('brand/national/up-logo-national.png').toString('base64');
const K = '#0B0B0C', C = '#FFF1DC', Q = '#FF4A14', W = '#F3EEE6', AR = 324 / 505, H = 1420, w = H * AR;
const mark = (x, y, h, c) => `<g transform="translate(${x} ${y})"><foreignObject width="${h * AR}" height="${h}"><div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;background:${c};-webkit-mask:url(${up}) center/contain no-repeat"></div></foreignObject></g>`;
const word = (x, y, c) => `<g transform="translate(${x} ${y})" fill="${c}">${M.letters.map(l => `<path d="${l.d}"/>`).join('')}</g>`;
const side = (a, c) => `<svg viewBox="0 0 ${w + 210 + M.w} ${H}" style="display:block;width:100%">${mark(0, 0, H, a)}<rect x="${w + 100}" y="60" width="16" height="${H - 120}" fill="${a}" opacity=".9"/>${word(w + 190, (H - 1000) / 2, c)}</svg>`;
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), p = await b.newPage({ viewport: { width: 1500, height: 900 } });
const cell = (h, n, bg) => `<div style="background:${bg};display:grid;place-items:center"><div style="width:${n}px">${h}</div></div>`;
await p.setContent(`<style>*{margin:0}</style><div style="display:grid;grid-template-columns:900px 600px;height:900px">${cell(side(K, K), 760, Q)}<div style="display:grid;grid-template-rows:1fr 1fr">${cell(side(C, Q), 470, K)}<div style="background:${W};display:flex;align-items:center;justify-content:space-evenly"><div style="width:320px">${side(K, Q)}</div><div style="width:120px">${side(K, Q)}</div></div></div></div>`);
await p.waitForTimeout(300); await p.screenshot({ path: `${O}/final-sheet.png` }); await b.close();
