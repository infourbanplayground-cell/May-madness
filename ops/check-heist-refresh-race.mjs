// Muscat Heist — the BUILT app (heist-index.html) against real data.
//   python3 build-heist-app.py && node ops/check-heist-app.mjs
//   ONLY=mid|launch   one scenario      SHOTS=1   screenshots in <scratch>/heist-qa/app/
//
// Two scenarios, because the app has two lives:
//   mid     National's real state with its seven played nights moved onto the
//           Heist dates — real teams, real scores, real brackets, through the
//           inherited engine. The phone belongs to the leader.
//   launch  1 Dec: the carried roster and no nights at all. Every screen must
//           draw something sensible with nobody on a point.
// On every screen: no page error, something drawn, no sideways scroll, the
// faces drawn. Then the facts: Most Wanted's order IS calcPlayerStats', the
// ME bar adds up to the player's total, card stats are 0-99 or a dash. Then
// the one write the Heist screens make — a score through Live Scoring — is
// driven end to end and the /save body is read back.
import { chromium } from 'playwright';
import fs from 'fs';
import http from 'http';
import path from 'path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SHOTS = !!process.env.SHOTS;
const SC = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const SEASON = JSON.parse(fs.readFileSync(path.join(ROOT, 'heist-season.json'), 'utf8'));
const NAT = JSON.parse(fs.readFileSync(path.join(SC, 'roster', 'state-3011.json'), 'utf8')).state;
const PHOTOS = fs.readFileSync(path.join(SC, 'roster', 'photos-3011.json'), 'utf8');
const BID = fs.readFileSync(path.join(ROOT, 'heist-index.html.version'), 'utf8').trim();
const OUT = path.join(SC, 'heist-qa', 'app'); fs.mkdirSync(OUT, { recursive: true });

const clone = o => JSON.parse(JSON.stringify(o));
const mid = clone(NAT);
mid.sessions.forEach((s, i) => { s.date = SEASON.nights[i]; s.doublePoints = SEASON.doubleNights.includes(s.date); });
// night 7 is TONIGHT: half its group matches still to play, no knockout yet
const n7 = mid.sessions[6];
n7.completed = false; n7.bracket = {};
n7.groupMatches.slice(12).forEach(m => { delete m.winner; delete m.score; delete m.lossType; delete m.resultAt; });
const launch = { ...clone(NAT), sessions: [] };
const LIVE = JSON.parse(fs.readFileSync('/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad/he-now7.json','utf8')); const SCEN = { mid, launch, live: LIVE.state || LIVE }; let VER = 500; let stateHits = 0;

const T = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json' };
let scenario = 'mid'; const saves = [];
const PORTRAITS = process.env.PORTRAITS || '';
const map = [['/assets/fonts/brand/', 'brand/fonts/'], ['/assets/fonts/heist/', 'brand/heist/fonts/'], ['/assets/art/', 'brand/heist/art/'],
             ['/assets/up-logo-tight.png', 'brand/heist/up-logo-tight.png'], ['/assets/heist-logo.png', 'brand/heist/heist-logo.png'], ['/assets/heist-logo.webp', 'brand/heist/heist-logo.webp'], ['/assets/history.json', 'brand/national/history.json']];
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const json = o => { r.writeHead(200, { 'Content-Type': 'application/json' }); r.end(typeof o === 'string' ? o : JSON.stringify(o)); };
  if (u === '/' || u === '/index.html') { r.writeHead(200, { 'Content-Type': T['.html'] }); return r.end(fs.readFileSync(path.join(ROOT, 'heist-index.html'))); }
  if (u === '/version.txt') { r.writeHead(200); return r.end(BID + '\n'); }
  if (u === '/state') { stateHits++; const snap = JSON.stringify({ ok: true, state: SCEN[scenario], version: VER }); return setTimeout(() => json(snap), 3000); }
  if (u === '/photos') return json(PHOTOS);
  if (u === '/session-photos') return json({ ok: true, photos: {} });
  // PORTRAITS=<dir of <id>.jpg>: serve real Heist portraits, as the photos API does
  if (u === '/api/roster') return json({ ok: true, players: PORTRAITS ? fs.readdirSync(PORTRAITS).filter(f => f.endsWith('.jpg')).map(f => ({ id: f.slice(0, -4), heist: '/players/' + f })) : [] });
  if (PORTRAITS && u.startsWith('/players/')) { const f = path.join(PORTRAITS, path.basename(u)); if (fs.existsSync(f)) { r.writeHead(200, { 'Content-Type': 'image/jpeg' }); return r.end(fs.readFileSync(f)); } }
  if (u === '/save') { let b = ''; q.on('data', c => b += c); q.on('end', () => { { const o = JSON.parse(b); saves.push(o); if (scenario === 'live') { SCEN.live = o.state || o; VER++; } } json({ ok: true, version: 2 }); }); return; }
  for (const [a, b] of map) if (u.startsWith(a)) {
    const f = path.join(ROOT, b + u.slice(a.length));
    if (fs.existsSync(f) && !fs.statSync(f).isDirectory()) { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'x' }); return r.end(fs.readFileSync(f)); }
  }
  r.writeHead(404); r.end();
}).listen(0);
const ORIGIN = `http://127.0.0.1:${srv.address().port}`;
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const fails = []; const ok = (c, m) => { if (!c) { fails.push(m); console.log('  FAIL ' + m); } else if (process.env.V) console.log('  ok   ' + m); };

async function page(scen, me, admin) {
  scenario = scen;
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  await ctx.addInitScript(([me, admin]) => {
    try {
      localStorage.setItem('mh-once-loaded', 'never');
      if (me) localStorage.setItem('aa-me', me);
      if (admin) {
        const exp = Math.floor(Date.now() / 1000) + 86400;
        localStorage.setItem('july-heat-admin', 'admin'); localStorage.setItem('july-heat-token', `admin.${exp}.sig`);
      }
    } catch (e) {}
  }, [me, admin]);
  const pg = await ctx.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(e.message));
  await pg.route('**/unpkg.com/**', r => {
    const u = r.request().url();
    const f = /html-to-image/.test(u) ? 'h2i.js' : /babel/.test(u) ? 'babel.js' : /react-dom/.test(u) ? 'react-dom.js' : 'react.js';
    r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') });
  });
  await pg.route('**/cdn.tailwindcss.com/**', r => r.fulfill({ status: 200, contentType: 'application/javascript', body: '' }));
  await pg.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
  // SaveMyPlay is unreachable from here: two clips on night 5 (19:00 and 19:20
  // Muscat) and one yesterday evening, which is what puts a strip on Home
  await pg.route('**/api.savemyplay.com/**', r => {
    const night5 = (JSON.parse(fs.readFileSync(path.join(ROOT, 'heist-season.json'))).nights)[4];
    const at = (iso, h, m) => Math.floor(Date.UTC(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10), h - 4, m) / 1000);
    const y = new Date(Date.now() - 86400e3), yIso = y.getFullYear() + '-' + String(y.getMonth() + 1).padStart(2, '0') + '-' + String(y.getDate()).padStart(2, '0');
    const clip = (id, t) => ({ id, start_time: t, video: ORIGIN + '/clip.mp4', thumb: ORIGIN + '/assets/art/art-ep01-lounge-480.webp', court: { name: 'Court ' + (id % 3 + 1) }, rel_url: '/h/' + id });
    r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' },
      body: JSON.stringify({ clips: [clip(1, at(night5, 19, 0)), clip(2, at(night5, 19, 20)), clip(3, at(yIso, 20, 5))] }) });
  });
  await pg.goto(ORIGIN + '/#home', { waitUntil: 'load' });
  await pg.waitForSelector('.mh-page, .mh-slides, .mh-loading', { timeout: 40000 });
  await pg.evaluate(() => Promise.all(["900 40px Archivo", "600 40px Barlow", "700 40px 'Barlow Semi Condensed'", "40px 'Kaushan Script'"].map(f => document.fonts.load(f).catch(() => 0))));
  return { ctx, pg, errs };
}
const look = async (pg, hash) => {
  await pg.evaluate(h => { location.hash = h; }, hash);
  await pg.waitForTimeout(450);
  return pg.evaluate(() => ({
    drawn: !!document.querySelector('.mh-page, .mh-slides, .mh-loading') && document.body.innerText.trim().length > 20,
    sideways: document.documentElement.scrollWidth - innerWidth,
    // Vol.9's ground and its furniture must not show through on any Heist screen:
    // the inherited skin painted html.aa-boot oxblood and hung the khanjar tile on
    // body::before, and both outranked a plain html/body rule
    vol9: (() => { const bad = new Set(); for (let x = 1; x < innerWidth; x += 26) for (let y = 1; y < innerHeight; y += 26)
      for (const e of document.elementsFromPoint(x, y)) { const c = getComputedStyle(e).backgroundColor;
        if (/107, 15, 23|82, 11, 18/.test(c)) bad.add(e.tagName + '.' + String(e.className).slice(0, 18) + (e.tagName === 'HTML' ? ' [' + e.className + '|' + (e.getAttribute('style') || '') + '|' + c + ']' : '')); }
      if (getComputedStyle(document.body, '::before').display !== 'none' && getComputedStyle(document.body, '::before').backgroundImage !== 'none') bad.add('body::before tile');
      return [...bad]; })(),
    hash: location.hash,
  }));
};

scenario = 'live';
const decided = st => st.sessions.find(x => x.date === '2026-12-02').groupMatches.filter(m => m.winner).length;
const before = decided(SCEN.live);
const ctx = await browser.newContext({ viewport: { width: 1080, height: 1744 } });
await ctx.addInitScript(() => { const exp = Math.floor(Date.now()/1000)+86400; localStorage.setItem('july-heat-admin','admin'); localStorage.setItem('july-heat-token', `admin.${exp}.sig`); });
const pg = await ctx.newPage(); const errs = []; pg.on('pageerror', e => errs.push(e.message));
await pg.route('**/unpkg.com/**', r => { const u = r.request().url(); const f = /html-to-image/.test(u) ? 'h2i.js' : /babel/.test(u) ? 'babel.js' : /react-dom/.test(u) ? 'react-dom.js' : 'react.js'; r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') }); });
await pg.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
await pg.route('**/api.savemyplay.com/**', r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"clips":[]}' }));
await pg.goto(ORIGIN + '/?kiosk&lite=0', { waitUntil: 'load' });
await pg.waitForSelector('.mhk-go', { timeout: 60000 }); await pg.waitForTimeout(12000);
let okN = 0;
for (let round = 0; round < 3; round++) {
  // wait for a refresh to START, then lock a score while it is in flight
  const h0 = stateHits; while (stateHits === h0) await pg.waitForTimeout(100);
  await pg.click('.mhk-go'); await pg.waitForTimeout(200);
  await pg.locator('.mhk-pick').filter({ hasNotText: /on court/i }).first().click();
  const sides = pg.locator('.mhk-side'); await sides.nth(0).locator('.mhk-num', { hasText: /^6$/ }).click(); await sides.nth(1).locator('.mhk-num', { hasText: /^2$/ }).click();
  await pg.locator('.mhk-yes').first().click(); await pg.locator('.mhk-yes', { hasText: /lock it/i }).click();
  await pg.waitForTimeout(25000);   // through two more pulls and saves
  const n = decided(SCEN.live); console.log(`round ${round + 1}: server now holds ${n} results (expected ${before + round + 1})`); if (n === before + round + 1) okN++;
}
console.log(okN === 3 ? 'RACE FIXED: every score survived' : 'SCORES LOST', '| errors', errs);
await browser.close(); srv.close();
