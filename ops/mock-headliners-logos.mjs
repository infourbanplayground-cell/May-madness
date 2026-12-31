// HEADLINERS: three logo proposals, drawn as vectors from the season's own lettering and the club's traced racket.
//   python3.13 ops/up_mark_trace.py is read through a json; node ops/mock-headliners-logos.mjs
import { chromium } from 'playwright'; import fs from 'node:fs'; import { execFileSync } from 'node:child_process';
const D = 'brand/headliners', O = `${D}/logo-options`, M = JSON.parse(fs.readFileSync(`${D}/mark.json`));
const P = JSON.parse(execFileSync('python3.13', ['-c', "import sys,json;sys.path.insert(0,'ops');import up_mark_trace as u;print(json.dumps(u.parts()))"]).toString());
const b64 = f => fs.readFileSync(`${D}/fonts/${f}`).toString('base64');
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const p = await b.newPage({ viewport: { width: 1600, height: 1600 } }); p.on('pageerror', e => { throw e; });
await p.setContent(`<style>@font-face{font-family:A;src:url(data:font/woff2;base64,${b64('Anton-latin.woff2')})}*{margin:0}</style><svg id=s xmlns="http://www.w3.org/2000/svg"></svg>`);
await p.evaluate(() => document.fonts.load('40px A'));
const out = await p.evaluate(({ M, P }) => {
  const s = document.getElementById('s'), INK = '#0B0B0C', CR = '#FFF1DC', OR = '#FF4A14', LI = '#C9F01F';
  const bb = h => { s.innerHTML = h; const r = s.firstElementChild.getBBox(); return [r.x, r.y, r.width, r.height]; };
  const L = M.letters.map(l => ({ d: l.d, b: bb(`<path d="${l.d}"/>`) }));
  const poly = ps => ps.map(q => 'M' + q.map(([x, y]) => `${(x * 1000).toFixed(1)} ${(-y * 1000).toFixed(1)}`).join('L') + 'Z').join('');
  const part = k => P.filter(q => q[0] === k).map(q => poly(q[1])).join('');
  const rim = part('rim'), dots = part('dot'), RB = bb(`<path d="${rim}"/>`);
  const racket = (cx, cy, h, a, c) => { const k = h / RB[3]; return `<g transform="translate(${cx} ${cy}) rotate(${a}) scale(${k}) translate(${-(RB[0] + RB[2] / 2)} ${-(RB[1] + RB[3] / 2)})"><path fill-rule="evenodd" d="${rim}" fill="${c[0]}"/><path d="${dots}" fill="${c[1]}"/></g>`; };
  const BB = bb(`<path d="${part('ball')}"/>`), notch = (cx, cy, h) => { const k = h / RB[3]; return ball(cx + (BB[0] + BB[2] / 2 - RB[0] - RB[2] / 2) * k, cy + (BB[1] + BB[3] / 2 - RB[1] - RB[3] / 2) * k, BB[2] / 2 * k); };
  const ball = (x, y, r, o = 0) => (o ? `<circle cx="${x}" cy="${y}" r="${r + o}" fill="${INK}"/>` : '') + `<circle cx="${x}" cy="${y}" r="${r}" fill="${LI}"/><g transform="translate(${x} ${y}) rotate(-28) scale(${r})" fill="none" stroke="${CR}" stroke-width=".13" stroke-linecap="round"><path d="M-.62 -.7C-.1 -.3 -.1 .3 -.62 .7M.62 -.7C.1 -.3 .1 .3 .62 .7"/></g>`;
  const text = (t, w, x, y, fill, extra = '') => { // set to an exact width by tracking, never by stretching
    const size = +(/size=(\d+)/.exec(extra) || [0, 60])[1]; s.innerHTML = `<text font-family="A" font-size="${size}">${t}</text>`;
    const n = s.firstElementChild.getComputedTextLength(), ls = (w - n) / (t.length - 1); return `<text x="${x}" y="${y}" font-family="A" font-size="${size}" letter-spacing="${ls}" fill="${fill}">${t}</text>`; };
  const W = M.w, H = M.h, u = W / 1000, all = L.map(l => `<path d="${l.d}"/>`).join('');
  const block = ([x, y, w, h]) => `<rect x="${x + 45}" y="${y + 45}" width="${w - 90}" height="${h - 60}"/>`, blocks = L.map(l => block(l.b)).join('');
  const hull = pts => { pts = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const c = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), half = q => { const h = []; for (const t of q) { while (h.length > 1 && c(h[h.length - 2], h[h.length - 1], t) <= 0) h.pop(); h.push(t); } h.pop(); return h; }; return half(pts).concat(half(pts.reverse())); };
  const face = poly([hull(P.find(q => q[0] === 'rim')[1].flat())]);
  const res = {};
  { // 1 THE BOUNCE: the padel ball has just landed on the short I
    const I = L[5].b, r = I[2] * .66, bx = I[0] + I[2] / 2 - 4 * u, by = I[1] - r - 8 * u, T = text('URBAN PLAYGROUND', W - 60 * u, 30 * u, H + 113 * u, INK, `size=${Math.round(88 * u)}`);
    const plate = `<rect x="0" y="${H + 26 * u}" width="${W}" height="${104 * u}" rx="${8 * u}"/>`, shape = all + blocks + plate + `<rect x="${10 * u}" y="${H - 30 * u}" width="${W - 20 * u}" height="${80 * u}"/>`;
    res.bounce = { vb: [-40 * u, -40 * u, W + 110 * u, H + 230 * u], h: `<g transform="translate(${16 * u} ${20 * u})" fill="${OR}" stroke="${OR}" stroke-width="${46 * u}" stroke-linejoin="round">${shape}</g><g fill="${INK}" stroke="${INK}" stroke-width="${46 * u}" stroke-linejoin="round">${shape}</g><g fill="${CR}">${all}</g><g fill="${OR}">${plate}</g>${T}${ball(bx, by, r, 15 * u)}` };
  }
  { // 2 THE RECORD: the letters stand on a centre line like a sound wave, across a record whose label is the racket
    const R = 430, cx = 500, cy = 500, k = 960 / W, mid = L.map(l => { const [x, y, w, h] = l.b; return `<path transform="translate(${cx - 480} ${cy}) scale(${k}) translate(0 ${-(y + h / 2)})" d="${l.d}"/>`; }).join('');
    const g = [412, 400, 286, 274, 262, 250].map(q => `<circle cx="500" cy="500" r="${q}" fill="none" stroke="#fff" stroke-opacity=".13" stroke-width="2"/>`).join('');
    const arc = (t, id, d, size, ls) =>  `<path id="${id}" d="${d}" fill="none"/><text font-family="A" font-size="${size}" fill="${OR}" letter-spacing="${ls}"><textPath href="#${id}" startOffset="50%" text-anchor="middle">${t}</textPath></text>`;
    res.record = { vb: [-20, 40, 1040, 920], h: `<circle cx="500" cy="500" r="${R + 16}" fill="${OR}"/><circle cx="500" cy="500" r="${R}" fill="${INK}"/>${g}${arc('URBAN PLAYGROUND', 'a1', 'M180 500A320 320 0 0 1 820 500', 74, 8)}${arc('VOLUME 11', 'a2', 'M116 500A384 384 0 0 0 884 500', 52, 9)}
      <g fill="${INK}" stroke="${INK}" stroke-width="${40 / k}" stroke-linejoin="round">${mid}${L.map(l => { const [x, y, w, h] = l.b; return `<g transform="translate(${cx - 480} ${cy}) scale(${k}) translate(0 ${-(y + h / 2)})">${block(l.b)}</g>`; }).join('')}</g><g fill="${CR}">${mid}</g>${racket(500, 738, 116, 0, [CR, OR])}${notch(500, 738, 116)}` };
  }
  { // 3 THE MIC: the club's racket is the microphone; HEAD over LINERS, its cable underlines them
    const row = (a, z, w, x, y) => { const x0 = L[a].b[0], x1 = L[z].b[0] + L[z].b[2], k = w / (x1 - x0); return { k, h: H * k, s: `<g transform="translate(${x} ${y}) scale(${k}) translate(${-x0} 0)">${L.slice(a, z + 1).map(l => { const [, yy, , h] = l.b, t = H * .985 / h; return `<path transform="translate(0 ${H}) scale(1 ${t}) translate(0 ${-H})" d="${l.d}"/>`; }).join('')}</g>`, bl: `<rect x="${x + 14}" y="${y + 14}" width="${w - 28}" height="${H * k - 14}"/>` }; };
    const w = 640, A = row(0, 3, w, 300, 0), B = row(4, 9, w, 300, A.h + 18), h2 = A.h + 18 + B.h, letters = A.s + B.s, mh = 400, mx = 128, body = `M${mx - 46} ${mh - 22}L${mx + 46} ${mh - 22}L${mx + 27} ${h2 - 6}Q${mx} ${h2 + 10} ${mx - 27} ${h2 - 6}Z`;
    const cable = `M${mx} ${h2 - 4}C${mx} ${h2 + 70} ${mx + 40} ${h2 + 84} ${mx + 84} ${h2 + 84}S${mx + 128} ${h2 + 84} ${mx + 142} ${h2 + 84}`;
    const sil = `<g transform="translate(${mx} ${mh / 2}) scale(${mh / RB[3]}) translate(${-(RB[0] + RB[2] / 2)} ${-(RB[1] + RB[3] / 2)})"><path d="${face}" stroke-width="${52 * RB[3] / mh}"/></g><path d="${body}"/>`;
    const q = 52, back = `<g stroke-width="${q / A.k}">${A.s}</g><g stroke-width="${q / B.k}">${B.s}</g>`;
    res.mic = { vb: [-85, -50, 1075, h2 + 220], h: `<g fill="${INK}" stroke="${INK}" stroke-width="52" stroke-linejoin="round">${back}${A.bl}${B.bl}<rect x="310" y="${A.h - 20}" width="620" height="60"/><rect x="300" y="${h2 - 10}" width="${w}" height="128"/>${sil}<path d="${cable}" fill="none" stroke-width="66" stroke-linecap="round"/></g><path d="${body}" fill="${OR}"/><rect x="${mx - 58}" y="${mh - 34}" width="116" height="30" rx="8" fill="${CR}"/><path d="M${mx - 13} ${mh + 70}h26v64h-26z" fill="${INK}"/>${racket(mx, mh / 2, mh, 0, [CR, OR])}${notch(mx, mh / 2, mh)}<path d="${cable}" fill="none" stroke="${OR}" stroke-width="15" stroke-linecap="round"/><g fill="${CR}">${A.s}</g><g fill="${OR}">${B.s}</g>${text('URBAN PLAYGROUND', w, 300, h2 + 118, CR, 'size=70')}`, foot: h2 };
  }
  return res;
}, { M, P });
const svg = (o, w, z = w * o.vb[3] / o.vb[2]) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${o.vb.join(' ')}" style="display:block;width:${w}px">${o.h}</svg>`;
const names = { bounce: '1', record: '2', mic: '3' };
await p.setViewportSize({ width: 1500, height: 2100 });
await p.evaluate(({ rows }) => { document.body.innerHTML = rows; }, { rows: Object.entries(out).map(([k, o]) => `<div style="display:grid;grid-template-columns:900px 600px;height:700px;position:relative"><div style="background:#17130F;display:grid;place-items:center">${svg(o, k === 'bounce' ? 780 : k === 'record' ? 700 : 500)}</div><div style="display:grid;grid-template-rows:350px 350px"><div style="background:#FF4A14;display:grid;place-items:center">${svg(o, k === 'bounce' ? 460 : k === 'record' ? 350 : 240)}</div><div style="background:#F3EEE6;display:flex;align-items:center;justify-content:space-evenly">${svg(o, 230)}${svg(o, 90)}</div></div><b style="position:absolute;left:28px;top:14px;font:64px A;color:#8a7f72">${names[k]}</b></div>`).join('') });
await p.screenshot({ path: `${O}/sheet.png` });
// each option alone, as a transparent picture
await p.setViewportSize({ width: 1600, height: 1600 });
for (const [k, o] of Object.entries(out)) { await p.evaluate(h => { document.body.innerHTML = h; }, `<div id=x style="display:inline-block">${svg(o, 1500)}</div>`); await p.locator('#x').screenshot({ path: `${O}/${names[k]}-${k}.png`, omitBackground: true }); fs.writeFileSync(`${O}/${names[k]}-${k}.svg`, svg(o, 1500)); }
await b.close();
