// HEADLINERS: the club's own logo, its racket dots playing as sound bars. node ops/headliners-logo-dots.mjs [film]
import { chromium } from 'playwright'; import fs from 'node:fs'; import { execFileSync } from 'node:child_process';
const D = 'brand/headliners', O = `${D}/logo-options`, M = JSON.parse(fs.readFileSync(`${D}/mark.json`));
const P = JSON.parse(execFileSync('python3.13', ['-c', "import sys,json;sys.path.insert(0,'ops');import up_mark_trace as u;print(json.dumps(u.parts()))"]).toString());
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), p = await b.newPage({ viewport: { width: 1500, height: 1720 } });
await p.setContent(`<style>@font-face{font-family:A;src:url(data:font/woff2;base64,${fs.readFileSync(`${D}/fonts/Anton-latin.woff2`).toString('base64')})}*{margin:0}</style><svg id=s></svg>`); await p.evaluate(() => document.fonts.load('40px A'));
await p.evaluate(({ M, P }) => {
  const s = document.getElementById('s'), bb = h => { s.innerHTML = h; const r = s.firstElementChild.getBBox(); return [r.x, r.y, r.width, r.height]; };
  const pt = q => q.map(([x, y]) => [x * 1000, -y * 1000]), poly = ps => ps.map(q => 'M' + pt(q).map(v => v.map(n => n.toFixed(1)).join(' ')).join('L') + 'Z').join(''), part = k => P.filter(q => q[0] === k).map(q => poly(q[1])).join('');
  const rim = part('rim'), RB = bb(`<path d="${rim}"/>`), BB = bb(`<path d="${part('ball')}"/>`), LI = '#CDF32A', rp = P.filter(q => q[0] === 'rim').flatMap(q => q[1]).flatMap(pt);
  const own = P.filter(q => q[0] === 'dot').map(q => { const v = pt(q[1][0]), X = v.map(a => a[0]), Y = v.map(a => a[1]); return [(Math.min(...X) + Math.max(...X)) / 2, (Math.min(...Y) + Math.max(...Y)) / 2, (Math.max(...X) - Math.min(...X)) / 2]; });
  const uniq = (v, t) => v.sort((a, b) => a - b).reduce((r, x) => (r.length && x - r[r.length - 1][0] < t ? r[r.length - 1].push(x) : r.push([x]), r), []).map(g => g.reduce((a, c) => a + c) / g.length);
  const R = own.reduce((a, d) => a + d[2], 0) / own.length, xs = uniq(own.map(d => d[0]), R), ys = uniq(own.map(d => d[1]), R), pit = (ys[ys.length - 1] - ys[0]) / (ys.length - 1);
  const grid = xs.map(x => { const c = []; for (let k = 3; k >= -9; k--) { const y = ys[0] + k * pit; if (y < RB[1] || y > RB[1] + RB[3]) continue; if (Math.min(...rp.map(q => Math.hypot(q[0] - x, q[1] - y))) > R * 1.28 && Math.hypot(x - BB[0] - BB[2] / 2, y - BB[1] - BB[3] / 2) > R + BB[2] / 2 + 8) c.push(y); } return c.sort((a, b) => b - a); }); // from the bottom up
  window.INFO = { own: own.length, cols: grid.map(c => c.length), xs, R, pit };
  const ball = seam => { const x = BB[0] + BB[2] / 2, y = BB[1] + BB[3] / 2, r = BB[2] / 2 * 1.06; return `<circle cx="${x}" cy="${y}" r="${r}" fill="${seam === '#F3EEE6' ? '#A9D60B' : LI}"/><g transform="translate(${x} ${y}) rotate(-28) scale(${r})" fill="none" stroke="${seam}" stroke-width=".15" stroke-linecap="round"><path d="M-.62 -.7C-.1 -.3 -.1 .3 -.62 .7M.62 -.7C.1 -.3 .1 .3 .62 .7"/></g>`; };
  // lv: how much of each column is lit, 0..1. The unlit dots stay as a faint grille.
  const racket = (lv, ink, acc, bg, peak) => `<path fill-rule="evenodd" d="${rim}" fill="${ink}"/>` + grid.map((c, i) => { const n = lv ? Math.max(1, Math.round(lv[i] * 5)) : 0; return c.map((y, j) => { const on = lv ? j < n : own.some(d => Math.hypot(d[0] - xs[i], d[1] - y) < R); return `<circle cx="${xs[i]}" cy="${y}" r="${R}" fill="${on ? acc : ink}" ${on ? '' : 'opacity=".11"'}/>`; }).join(''); }).join('') + ball(bg);
  const word = c => M.letters.map(l => `<path d="${l.d}" fill="${c}"/>`).join('');
  const club = (w, y, size, c, x = 27) => { s.innerHTML = `<text font-family="A" font-size="${size}">URBAN PLAYGROUND</text>`; const ls = (w - s.firstElementChild.getComputedTextLength()) / 15; return `<text x="${x}" y="${y}" font-family="A" font-size="${size}" letter-spacing="${ls}" fill="${c}">URBAN PLAYGROUND</text>`; };
  window.LOGO = (kind, lv, ink, acc, bg, peak) => { document.body.appendChild(s);
    if (kind === 'side') { const H = 1290, k = H / RB[3], w = RB[2] * k, dx = w + 130;
      return `<svg viewBox="-20 -45 ${dx + M.w + 30} 1330" style="display:block;width:100%"><g transform="translate(0 -25) scale(${k}) translate(${-RB[0]} ${-RB[1]})">${racket(lv, ink, acc, bg, peak)}</g><g transform="translate(${dx} 0)">${word(ink)}${club(M.w - 54, 1262, 208, acc)}</g></svg>`; }
    const letters = P.filter(q => /^urban|word/.test(q[0])).map(q => poly(q[1])).join(''), A = bb(`<path d="${letters}${rim}"/>`), k = 2650 / A[3], cx = M.w / 2;
    return `<svg viewBox="-20 -40 ${M.w + 40} ${2650 + 260 + 1080}" style="display:block;width:100%"><g transform="translate(${cx} 0) scale(${k}) translate(${-(A[0] + A[2] / 2)} ${-A[1]})"><path fill-rule="evenodd" d="${letters}" fill="${ink}"/>${racket(lv, ink, acc, bg, peak)}</g><g transform="translate(0 ${2650 + 230})">${word(acc)}</g></svg>`; };
}, { M, P });
console.log(JSON.stringify(await p.evaluate(() => INFO)));
const K = '#0B0B0C', C = '#FFF1DC', Q = '#FF4A14', W = '#F3EEE6', LI = '#CDF32A', LV = [.4, 1, .6, .8];
const L = (k, g, lv = LV) => p.evaluate(a => LOGO(...a), [k, lv, ...(g === Q ? [K, C, Q, LI] : g === K ? [C, Q, K, LI] : [K, Q, W, '#A9D60B'])]);
const cell = (svg, w, bg) => `<div style="background:${bg};display:grid;place-items:center"><div style="width:${w}px">${svg}</div></div>`;
let html = ''; for (const [n, k, w1, w2, w3, w4] of [['C', 'side', 790, 480, 330, 120], ['D', 'stack', 520, 270, 240, 84]]) { const o = await L(k, Q), d = await L(k, K), w = await L(k, W);
  html += `<div style="position:relative;display:grid;grid-template-columns:900px 600px;height:860px">${cell(d, w1, K)}<div style="display:grid;grid-template-rows:1fr 1fr">${cell(o, w2, Q)}<div style="background:${W};display:flex;align-items:center;justify-content:space-evenly"><div style="width:${w3}px">${w}</div><div style="width:${w4}px">${w}</div></div></div><b style="position:absolute;left:30px;top:16px;font:70px A;color:${C}">${n}</b></div>`; }
await p.evaluate(h => { document.body.innerHTML = h; }, html); await p.screenshot({ path: `${O}/dots-sheet.png` });
if (process.argv[2]) { // 6 s, 30 fps: the dots play, then settle on the club's own twelve
  const dir = process.argv[2]; fs.mkdirSync(dir, { recursive: true }); await p.setViewportSize({ width: 1080, height: 1080 });
  const song = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3])) : null;
  for (let f = 0; f < 180; f++) { const lv = song[f] || null; const k = f < 90 ? 'stack' : 'side'; const h = cell(await L(k, K, lv), k === 'stack' ? 640 : 960, K).replace('display:grid', 'width:1080px;height:1080px;display:grid'); await p.evaluate(x => { document.body.innerHTML = x; }, h); await p.screenshot({ path: `${dir}/${String(f).padStart(4, '0')}.png` }); } }
await b.close();
