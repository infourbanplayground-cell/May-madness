// Shoots the share sheet's story images off the BUILT app on the LIVE Heist
// state, so a pre-season card or the campaign poster can be looked at with the
// real roster, portraits and credits before deploying.
//   ssh urbanpadel 'curl -s localhost:3013/state'  > $SC/he-live.json
//   ssh urbanpadel 'curl -s localhost:3013/photos' > $SC/he-photos.json
//   ssh urbanpadel 'curl -s localhost:3012/api/roster' > $SC/heist-roster.json
//   ME=<player id> SHOTS=card,poster,contenders node ops/shoot-heist-share.mjs
// Writes <scratch>/share-<kind>.png; prints each card's text and any text CUT by
// its box (scrollWidth over clientWidth), and page errors. Portraits are served
// from <scratch>/portraits/<id>.jpg.
import { chromium } from 'playwright';
import fs from 'fs';
import http from 'http';
import path from 'path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SC = process.env.SC || '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const HTML = fs.readFileSync(path.join(ROOT, 'heist-index.html'));
const BID = fs.readFileSync(path.join(ROOT, 'heist-index.html.version'), 'utf8').trim();
const ST = fs.readFileSync(path.join(SC, 'he-live.json'));
const PH = fs.readFileSync(path.join(SC, 'he-photos.json'));
const RO = fs.readFileSync(path.join(SC, 'heist-roster.json'));
const map = [['/assets/fonts/brand/', 'brand/fonts/'], ['/assets/fonts/heist/', 'brand/heist/fonts/'], ['/assets/art/', 'brand/heist/art/'],
  ['/assets/up-logo-tight.png', 'brand/heist/up-logo-tight.png'], ['/assets/heist-logo.webp', 'brand/heist/heist-logo.webp'],
  ['/assets/history.json', 'brand/national/history.json']];
const T = { '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const j = b => { r.writeHead(200, { 'Content-Type': 'application/json' }); r.end(b); };
  if (u === '/' || u === '/index.html') { r.writeHead(200, { 'Content-Type': 'text/html' }); return r.end(HTML); }
  if (u === '/version.txt') { r.writeHead(200); return r.end(BID); }
  if (u === '/state') return j(ST);
  if (u === '/photos') return j(PH);
  if (u === '/api/roster') return j(RO);
  if (u === '/session-photos') return j('{"ok":true,"photos":{}}');
  if (u.startsWith('/players/')) {
    const f = path.join(SC, 'portraits', path.basename(u));
    if (fs.existsSync(f)) { r.writeHead(200, { 'Content-Type': 'image/jpeg' }); return r.end(fs.readFileSync(f)); }
  }
  for (const [a, b] of map) if (u.startsWith(a)) {
    const f = path.join(ROOT, b + u.slice(a.length));
    if (fs.existsSync(f) && !fs.statSync(f).isDirectory()) { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'x' }); return r.end(fs.readFileSync(f)); }
  }
  r.writeHead(404); r.end();
}).listen(0);
const O = `http://127.0.0.1:${srv.address().port}`;
const ME = process.env.ME || '';
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2,
  // UA=iphone takes the WebKit path (more passes, never trust the first) in this Chromium
  ...(process.env.UA === 'iphone' ? { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1' } : {}) });
await ctx.addInitScript(id => { try { localStorage.setItem('aa-me', id); localStorage.setItem('mh-once-loaded', 'never');
  localStorage.setItem('mh-howto-seen', '1'); localStorage.setItem('mh-who-asked', '1'); } catch (e) {} }, ME);
const pg = await ctx.newPage();
const errs = []; pg.on('pageerror', e => errs.push(e.message));
await pg.route('**/unpkg.com/**', r => {
  const u = r.request().url();
  const f = /html-to-image/.test(u) ? 'h2i.js' : /react-dom/.test(u) ? 'react-dom.js' : 'react.js';
  r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') });
});
await pg.route('**/api.savemyplay.com/**', r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"clips":[]}' }));
let bad = 0;
for (const k of (process.env.SHOTS || 'card').split(',')) {
  await pg.goto(O + '/#' + (k === 'card' ? `share/card/${ME}` : `share/${k}`), { waitUntil: 'load' });
  await pg.waitForTimeout(3500);
  const el = await pg.$('.mh-sharescale');
  if (el) await el.screenshot({ path: path.join(SC, `share-${k}${process.env.TAG || ''}.png`) });
  const t = await pg.evaluate(() => { const f = document.querySelector('.mh-sharescale'); return f ? f.innerText.replace(/\s+/g, ' ') : 'none'; });
  const cut = await pg.evaluate(() => [...document.querySelectorAll('.mh-sharescale *')]
    .filter(e => e.children.length === 0 && e.textContent.trim() && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible')
    .map(e => e.textContent.trim().slice(0, 30)));
  console.log(`${k}: ${t.slice(0, 320)}`);
  if (cut.length) { bad++; console.log('  CUT ' + cut.join(' | ')); }
  if (process.env.EXPORT) {      // drive the real Share button: the file people post must be exactly 1080x1920
    await pg.evaluate(() => { window.__mhLastExport = null; try { Object.defineProperty(navigator, 'canShare', { value: () => false }); } catch (e) {} });
    await pg.locator('.mh-momentfoot button').first().click();
    const d = await pg.waitForFunction(() => window.__mhLastExport, null, { timeout: 30000 }).then(() => pg.evaluate(async () => {
      const b = await createImageBitmap(window.__mhLastExport); return [b.width, b.height, window.__mhLastExport.size]; })).catch(() => null);
    const rd = await pg.waitForSelector('.mh-shareready-img', { timeout: 5000 }).then(() => pg.evaluate(() => {
      const i = document.querySelector('.mh-shareready-img'); return { w: i.naturalWidth, h: i.naturalHeight, drawn: window.__mhExportDrawn }; })).catch(() => null);
    console.log(`  export ${d ? d.join(' x ') : 'NOTHING'} · ready screen ${rd ? rd.w + 'x' + rd.h : 'MISSING'} · pictures drawn ${rd && rd.drawn}`);
    if (!rd || !rd.drawn || rd.w !== 1080) bad++;
    if (process.env.SHOTS_READY) await pg.screenshot({ path: path.join(SC, `share-${k}-ready.png`) });
    if (!d || d[0] !== 1080 || d[1] !== 1920) bad++;
  }
}
console.log('page errors: ' + (errs.length ? errs.join(' | ') : 'none'));
await browser.close(); srv.close();
process.exit(bad || errs.length ? 1 : 0);
