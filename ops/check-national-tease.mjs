// The Muscat Heist tease on National's final night (national_heist_tease.py):
// the wall's NEXT UP slide and the home card, run on the BUILT National app
// against the live National state.
//
//   ssh urbanpadel 'curl -s localhost:3011/state'  > $SC/na-live.json
//   ssh urbanpadel 'curl -s localhost:3011/photos' > $SC/na-photos.json
//   node ops/check-national-tease.mjs            (SHOTS=1 writes $SC/tease-*.png)
//
// Checks: the slide renders at 1080x1920, 2160x3840 and a 1920x1080 TV; the
// page does not scroll; no text is clipped by its box; no two text runs
// overlap; the figures are the season file's; the rotation reaches the slide
// on a night in play and LEADS with it once the night is completed; the home
// card is there, links to the Heist site in a new tab, and is a 44px target.
// The Heist pictures are served from brand/heist (Chromium here cannot reach
// the live site through the proxy).
import { chromium } from 'playwright';
import fs from 'fs';
import http from 'http';
import path from 'path';

const SC = process.env.SC || '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const H = JSON.parse(fs.readFileSync('heist-season.json', 'utf8'));
const POOL = H.voucher * 2 * H.sessions + H.seasonPrizes.reduce((a, b) => a + b, 0);
const app = fs.readFileSync('national-index.html', 'utf8');
const VERSION = fs.readFileSync('national-index.html.version', 'utf8').trim();
const live = JSON.parse(fs.readFileSync(path.join(SC, 'na-live.json'), 'utf8'));
const photos = fs.readFileSync(path.join(SC, 'na-photos.json'), 'utf8');
const FONTCSS = fs.readFileSync('brand/fonts/fonts.css', 'utf8').replace(/url\(\.\//g, 'url(/fonts/');

// a night IN PLAY, for the rotation: the latest completed night re-opened
const inPlay = JSON.parse(JSON.stringify(live));
const last = inPlay.state.sessions[inPlay.state.sessions.length - 1];
last.completed = false;

const srv = http.createServer({ maxHeaderSize: 1 << 20 }, (req, res) => {
  const u = (req.url || '/').split('?')[0];
  if (u === '/version.txt') { res.writeHead(200); return res.end(VERSION); }
  if (u.startsWith('/fonts/')) {
    const f = path.join('brand/fonts', path.basename(u));
    if (fs.existsSync(f)) { res.writeHead(200, { 'Content-Type': 'font/woff2' }); return res.end(fs.readFileSync(f)); }
  }
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); res.end(app);
}).listen(0);
const O = `http://127.0.0.1:${srv.address().port}`;

const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
let fails = 0;
const say = (ok, m) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${m}`); if (!ok) fails++; };

async function page(vp, state) {
  const p = await b.newPage({ viewport: vp });
  await p.route('**/unpkg.com/**', r => {
    const url = r.request().url();
    const f = /babel/.test(url) ? 'babel.js' : /react-dom/.test(url) ? 'react-dom.js' : 'react.js';
    r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') });
  });
  await p.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: FONTCSS }));
  await p.route('**/heist.urbanpadel.om/**', r => {
    const u = new URL(r.request().url()).pathname;
    const f = u.startsWith('/assets/art/') ? path.join('brand/heist/art', path.basename(u))
      : u === '/assets/heist-logo.webp' ? 'brand/heist/heist-logo.webp' : null;
    if (f && fs.existsSync(f)) return r.fulfill({ status: 200, contentType: 'image/webp', body: fs.readFileSync(f) });
    r.fulfill({ status: 404, body: '' });
  });
  await p.route('**/state', r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(state) }));
  await p.route('**/photos', r => r.fulfill({ status: 200, contentType: 'application/json', body: photos }));
  await p.route('**/session-photos*', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true,"photos":{}}' }));
  await p.route('**/api.savemyplay.com/**', r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"clips":[]}' }));
  p.errs = []; p.on('pageerror', e => p.errs.push(String(e)));
  return p;
}

const measure = (sel) => {
  const root = document.querySelector(sel);
  if (!root) return null;
  const leaves = [...root.querySelectorAll('*')].filter(e => !e.children.length && (e.textContent || '').trim());
  const clipped = leaves.filter(e => e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0).map(e => e.textContent.trim().slice(0, 30));
  const boxes = leaves.map(e => [e.getBoundingClientRect(), e.textContent.trim().slice(0, 24)]);
  const overlap = [];
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, t1] = boxes[i], [c, t2] = boxes[j];
    const ox = Math.min(a.right, c.right) - Math.max(a.left, c.left), oy = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
    if (ox > 2 && oy > 2) overlap.push(`${t1} / ${t2}`);
  }
  const rb = root.getBoundingClientRect();
  const out = [...root.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.bottom > rb.bottom + 1 || r.right > rb.right + 1 || r.left < rb.left - 1); })
    .map(e => (e.textContent || e.tagName).trim().slice(0, 24));
  const imgs = [...root.querySelectorAll('img')].map(i => [i.alt || 'art', i.complete && i.naturalWidth > 0]);
  return { text: root.innerText.replace(/\s+/g, ' '), clipped, overlap, out, imgs,
    scroll: [document.documentElement.scrollWidth - innerWidth, document.documentElement.scrollHeight - innerHeight] };
};

// ── the slide, held, at three sizes ─────────────────────────────────────────
for (const vp of [{ width: 1080, height: 1920 }, { width: 2160, height: 3840 }, { width: 1920, height: 1080 }]) {
  const p = await page(vp, live);
  await p.goto(`${O}/?tv=heist`, { waitUntil: 'load' }); await p.waitForTimeout(4500);
  const r = await p.evaluate(measure, '[data-heist]');
  const tag = `${vp.width}x${vp.height}`;
  if (!r) { say(false, `${tag}: no Heist slide`); await p.close(); continue; }
  say(!p.errs.length, `${tag}: page errors ${p.errs.join(' | ') || 'none'}`);
  say(r.scroll[0] <= 1 && r.scroll[1] <= 1, `${tag}: page does not scroll (${r.scroll.join('x')})`);
  say(!r.clipped.length, `${tag}: nothing clipped ${r.clipped.join(', ')}`);
  say(!r.overlap.length, `${tag}: no overlaps ${r.overlap.slice(0, 4).join(', ')}`);
  say(!r.out.length, `${tag}: nothing leaves the slide ${r.out.slice(0, 4).join(', ')}`);
  say(r.imgs.every(x => x[1]), `${tag}: pictures drawn ${r.imgs.map(x => x[0] + (x[1] ? '' : ' MISSING')).join(', ')}`);
  for (const want of ['NEXT UP', 'NINE NIGHTS', 'WED 2 DEC', 'WED 30 DEC', `${POOL} OMR`, 'SCAN TO SIGN UP', H.host, H.time])
    say(r.text.toUpperCase().includes(want.toUpperCase()), `${tag}: says "${want}"`);
  if (process.env.SHOTS) await p.screenshot({ path: path.join(SC, `tease-wall-${tag}.png`) });
  await p.close();
}

// ── the rotation: a night in play reaches it; a completed night leads with it ──
{
  const p = await page({ width: 1080, height: 1920 }, inPlay);
  await p.clock.install();
  await p.goto(`${O}/?tv=1`, { waitUntil: 'load' }); await p.clock.runFor(4000); await p.waitForTimeout(800);
  const seen = [];
  for (let i = 0; i < 4; i++) {
    seen.push(await p.evaluate(() => document.querySelector('[data-heist]') ? 'heist'
      : /GROUP TABLES/.test(document.querySelector('.wall')?.innerText || '') ? 'groups' : 'teams'));
    await p.clock.runFor(22000); await p.waitForTimeout(300);
  }
  say(seen.join(',') === 'groups,teams,heist,groups', `night in play rotates ${seen.join(' -> ')}`);
  await p.close();
  const q = await page({ width: 1080, height: 1920 }, live);
  await q.goto(`${O}/?tv=1`, { waitUntil: 'load' }); await q.waitForTimeout(4500);
  say(await q.evaluate(() => !!document.querySelector('[data-heist]')), 'completed night opens on the Heist slide');
  await q.close();
}

// ── the home card ───────────────────────────────────────────────────────────
for (const vp of [{ width: 360, height: 640 }, { width: 390, height: 844 }]) {
  const p = await page(vp, live);
  await p.addInitScript(() => { try { localStorage.setItem('na-motion-seen', '1'); } catch (e) {} });
  await p.goto(`${O}/`, { waitUntil: 'load' }); await p.waitForTimeout(4500);
  const r = await p.evaluate(() => {
    const a = document.querySelector('[data-heist-tease]');
    if (!a) return null;
    a.scrollIntoView({ block: 'center' });
    const box = a.getBoundingClientRect(), btn = [...a.querySelectorAll('span')].pop().getBoundingClientRect();
    const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
    return { href: a.href, target: a.target, h: Math.round(box.height), w: Math.round(box.width), btnH: Math.round(btn.height),
      onTop: !!(hit && a.contains(hit)), inView: box.left >= 0 && box.right <= innerWidth };
  });
  const m = await p.evaluate(measure, '[data-heist-tease]');
  const tag = `home ${vp.width}x${vp.height}`;
  if (!r) { say(false, `${tag}: no card`); await p.close(); continue; }
  say(!p.errs.length, `${tag}: page errors ${p.errs.join(' | ') || 'none'}`);
  say(r.href.startsWith('https://' + H.host) && r.target === '_blank', `${tag}: links ${r.href} in a new tab`);
  say(r.btnH >= 44 && r.onTop && r.inView, `${tag}: tappable (${r.w}x${r.h}, button ${r.btnH}px)`);
  say(!m.clipped.length && !m.overlap.length, `${tag}: no clipping or overlap ${[...m.clipped, ...m.overlap].join(', ')}`);
  say(m.imgs.every(x => x[1]), `${tag}: pictures drawn`);
  if (process.env.SHOTS) { await p.evaluate(() => document.querySelector('[data-heist-tease]').scrollIntoView({ block: 'center' }));
    await p.waitForTimeout(300); await p.screenshot({ path: path.join(SC, `tease-home-${vp.width}.png`) }); }
  await p.close();
}

await b.close(); srv.close();
console.log(fails ? `\n${fails} FAILED` : '\ntease: all clear');
process.exit(fails ? 1 : 0);
