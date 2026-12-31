// HEADLINERS in the owner's chosen lettering (the sound bars), flat, with the club in it: node ops/headliners-logo-bars.mjs
import { chromium } from 'playwright'; import fs from 'node:fs'; import { execFileSync } from 'node:child_process';
const D = 'brand/headliners', O = `${D}/logo-options`, M = JSON.parse(fs.readFileSync(`${D}/mark.json`));
const P = JSON.parse(execFileSync('python3.13', ['-c', "import sys,json;sys.path.insert(0,'ops');import up_mark_trace as u;print(json.dumps(u.parts()))"]).toString());
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), p = await b.newPage({ viewport: { width: 1500, height: 1720 } });
await p.setContent(`<style>@font-face{font-family:A;src:url(data:font/woff2;base64,${fs.readFileSync(`${D}/fonts/Anton-latin.woff2`).toString('base64')})}*{margin:0}</style><svg id=s></svg>`); await p.evaluate(() => document.fonts.load('40px A'));
const R = await p.evaluate(({ M, P }) => {
  const s = document.getElementById('s'), bb = h => { s.innerHTML = h; const r = s.firstElementChild.getBBox(); return [r.x, r.y, r.width, r.height]; };
  const poly = ps => ps.map(q => 'M' + q.map(([x, y]) => `${(x * 1000).toFixed(1)} ${(-y * 1000).toFixed(1)}`).join('L') + 'Z').join(''), part = k => P.filter(q => q[0] === k).map(q => poly(q[1])).join('');
  const rim = part('rim'), dots = part('dot'), RB = bb(`<path d="${rim}"/>`), BB = bb(`<path d="${part('ball')}"/>`), LI = '#CDF32A';
  const ball = (x, y, r, seam) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${seam === '#F3EEE6' ? '#A9D60B' : LI}"/><g transform="translate(${x} ${y}) rotate(-28) scale(${r})" fill="none" stroke="${seam}" stroke-width=".15" stroke-linecap="round"><path d="M-.62 -.7C-.1 -.3 -.1 .3 -.62 .7M.62 -.7C.1 -.3 .1 .3 .62 .7"/></g>`;
  const line = (w, y, size, c) => { s.innerHTML = `<text font-family="A" font-size="${size}">URBAN PLAYGROUND</text>`; const n = s.firstElementChild.getComputedTextLength(), ls = (w - n) / 15; return `<text x="27" y="${y}" font-family="A" font-size="${size}" letter-spacing="${ls}" fill="${c}">URBAN PLAYGROUND</text>`; };
  const make = (kind, ink, acc, bg) => {
    const sh = kind === 'racket' ? 214 : 0, W = M.w + sh; let h = '';
    M.letters.forEach((l, i) => { if (i === 5 && sh) return; h += `<path transform="translate(${i > 5 ? sh : 0} 0)" d="${l.d}" fill="${ink}"/>`; });
    if (kind === 'ball') h += ball(1731.5, 366, 74, bg);
    else { const cx = 1780, H = 560, k = H / RB[3], top = -40, g = (x, y) => [cx + (x - RB[0] - RB[2] / 2) * k, top + (y - RB[1]) * k];
      h += `<g transform="translate(${cx} ${top}) scale(${k}) translate(${-(RB[0] + RB[2] / 2)} ${-RB[1]})"><path fill-rule="evenodd" d="${rim}" fill="${ink}"/><path d="${dots}" fill="${acc}"/></g><path d="M${cx - 66} ${top + H + 22}H${cx + 66}L${cx + 58} 1000H${cx - 58}Z" fill="${acc}"/>`;
      const [x, y] = g(BB[0] + BB[2] / 2, BB[1] + BB[3] / 2); h += ball(x, y, BB[2] / 2 * k * 1.05, bg); }
    h += line(W - 54, 1262, 208, acc);
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -60 ${W + 20} 1340" style="display:block;width:100%">${h}</svg>`; };
  const K = '#0B0B0C', C = '#FFF1DC', Q = '#FF4A14', W = '#F3EEE6', o = {};
  for (const k of ['ball', 'racket']) o[k] = { orange: make(k, K, k === 'racket' ? C : K, Q), black: make(k, C, Q, K), white: make(k, K, Q, W) };
  return o;
}, { M, P });
const cell = (svg, w, bg) => `<div style="background:${bg};display:grid;place-items:center"><div style="width:${w}px">${svg}</div></div>`;
const row = (n, r) => `<div style="position:relative;display:grid;grid-template-columns:900px 600px;height:860px">${cell(r.orange, 740, '#FF4A14')}<div style="display:grid;grid-template-rows:1fr 1fr">${cell(r.black, 430, '#0B0B0C')}<div style="background:#F3EEE6;display:flex;align-items:center;justify-content:space-evenly"><div style="width:300px">${r.white}</div><div style="width:100px">${r.white}</div></div></div><b style="position:absolute;left:30px;top:16px;font:70px A;color:#0B0B0C">${n}</b></div>`;
await p.evaluate(h => { document.body.innerHTML = h; }, row('A', R.ball) + row('B', R.racket)); await p.screenshot({ path: `${O}/bars-sheet.png` });
await p.setViewportSize({ width: 2400, height: 1400 });
for (const [k, r] of Object.entries(R)) for (const [c, svg] of Object.entries(r)) { await p.evaluate(h => { document.body.innerHTML = h; }, `<div id=x style="width:2400px">${svg}</div>`); await p.locator('#x').screenshot({ path: `${O}/bars-${k}-for-${c}.png`, omitBackground: true }); }
await b.close();
