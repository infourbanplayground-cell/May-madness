// The kiosk must never lose a check-in, whatever the server is doing.
//   node ops/check-heist-tap-race.mjs [page.html]      about a minute
//   SCORES=1  the same for scores: five group results locked in five phases
// A slow server (state 1.3s, save 2.6s) that saves and merges as the real one
// does (ops/heist-merge-states.js, the API's own merge.js; OLDMERGE=<file> for
// another). A player taps in every 4.3s, so taps land in every phase of the
// kiosk's own pulls and saves; one check-in also arrives from another device.
// Every one of them must be on the server at the end, and the kiosk must go
// quiet: no saves when nobody has touched it. STATE=<state json> of a night
// dated today. Written after Amjad's check-in vanished on EP.07.
import { chromium } from 'playwright';
import { createRequire } from 'module';
import fs from 'fs'; import http from 'http'; import path from 'path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SC = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const PAGE = process.argv[2] || path.join(ROOT, 'heist-index.html');
const { mergeStates } = createRequire(import.meta.url)(process.env.OLDMERGE || path.join(ROOT, 'ops/heist-merge-states.js'));
const BID = (/__BUILD__?\s*=\s*"([^"]+)"/.exec(fs.readFileSync(PAGE, 'utf8')) || [])[1] || fs.readFileSync(PAGE.replace(/\.html$/, '') + (fs.existsSync(PAGE + '.version') ? '.html.version' : '.version'), 'utf8').trim();
let raw = JSON.parse(fs.readFileSync(process.env.STATE || SC + '/club/live.json', 'utf8')); let DB = raw.state || raw, VER = 100;
// only a SCHEDULED date is a night to the app, so the browser's clock is moved to EP.08 at 17:30 Muscat
const m = '2026-12-28', SHIFT = Date.parse(m + 'T17:30:00+04:00') - Date.now();
DB.sessions.forEach(s => { if (/EP.07/.test(s.name)) { s.date = m; s.checkIn = process.env.SCORES ? Object.fromEntries(s.teams.flatMap(t => [t.p1Id, t.p2Id]).map(i => [i, Date.now() + SHIFT - 6e6])) : {}; s.checkInWas = {}; s.bracket = { qf: [], sf: [], final: null }; delete s.checkInFixed; s.groupMatches = []; s.completed = false; delete s.autoCompletedAt; delete s.autoClosed; } else if (s.date === m) s.date = '2027-06-01'; });
const night = () => DB.sessions.find(s => s.date === m);
const maps = [['/assets/fonts/brand/', 'brand/fonts/'], ['/assets/fonts/heist/', 'brand/heist/fonts/'], ['/assets/art/', 'brand/heist/art/'], ['/assets/', 'brand/heist/']];
let saves = 0;
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const json = o => { r.writeHead(200, { 'Content-Type': 'application/json' }); r.end(JSON.stringify(o)); };
  if (u === '/') { r.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); return r.end(fs.readFileSync(PAGE)); }
  if (u === '/version.txt') { r.writeHead(200); return r.end(BID + '\n'); }
  if (u === '/state') { const snap = JSON.parse(JSON.stringify({ ok: true, state: DB, version: VER })); return setTimeout(() => json(snap), 1300); }
  if (u === '/photos' || u === '/session-photos') return json({ ok: true, photos: {} });
  if (u === '/save') { let b = ''; q.on('data', c => b += c); q.on('end', () => { saves++; const o = JSON.parse(b);
    setTimeout(() => { const mg = o.baseVersion < VER; DB = mg ? mergeStates(DB, o.state) : o.state; VER++;
      const out = JSON.parse(JSON.stringify({ ok: true, version: VER, merged: mg, state: mg ? DB : undefined })); setTimeout(() => json(out), 1300); }, 1300); }); return; }
  for (const [a, b] of maps) if (u.startsWith(a)) { const f = path.join(ROOT, b + u.slice(a.length)); if (fs.existsSync(f) && fs.statSync(f).isFile()) { r.writeHead(200); return r.end(fs.readFileSync(f)); } }
  r.writeHead(404); r.end();
}).listen(0);
const O = `http://127.0.0.1:${srv.address().port}`;
const br = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const ctx = await br.newContext({ viewport: { width: 1080, height: 1744 } });
await ctx.addInitScript(d => { const R = Date; window.Date = class extends R { constructor(...a) { a.length ? super(...a) : super(R.now() + d); } static now() { return R.now() + d; } }; }, SHIFT);
await ctx.addInitScript(() => { const e = Math.floor(Date.now() / 1000) + 86400; localStorage.setItem('july-heat-admin', 'admin'); localStorage.setItem('july-heat-token', `admin.${e}.s`); });
const pg = await ctx.newPage(); const errs = []; pg.on('pageerror', e => errs.push(e.message));
await pg.route(u => !u.href.startsWith(O), r => { const u = r.request().url(); if (!/unpkg/.test(u)) return r.fulfill({ status: 200, body: '' });
  r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', /html-to-image/.test(u) ? 'h2i.js' : /react-dom/.test(u) ? 'react-dom.js' : 'react.js'), 'utf8') }); });
await pg.goto(O + '/?kiosk&lite=1'); await pg.waitForSelector('.mhk-fix[data-in]', { timeout: 40000 });
if (process.env.SCORES) {
  // everybody is here; replaces check-heist-refresh-race.mjs, whose screens are gone
  const N = 5; let n = 0; const won = () => night().groupMatches.filter(m => m.winner).length;
  for (; n < N; n++) {
    await pg.click('.mhk-go'); await pg.locator('.mhk-pick').first().click();
    const sd = pg.locator('.mhk-side'); await sd.nth(0).locator('.mhk-num', { hasText: /^6$/ }).click(); await sd.nth(1).locator('.mhk-num', { hasText: /^2$/ }).click();
    await pg.locator('.mhk-yes').first().click(); await pg.locator('.mhk-yes', { hasText: /lock it/i }).click();
    await pg.waitForTimeout(3100 + n * 900); await pg.mouse.click(540, 700); await pg.waitForTimeout(400);
    if (await pg.locator('.mhk-pick, .mhk-side').count()) { await pg.keyboard.press('Escape'); await pg.waitForTimeout(200); }
  }
  await pg.waitForTimeout(12000); const k = won();
  console.log(`${path.basename(PAGE)}: ${k} of ${N} scores on the server, errors ${errs.length} -> ${k === N && !errs.length ? 'ok' : 'FAIL'}`);
  await br.close(); srv.close(); process.exit(k === N && !errs.length ? 0 : 1);
}
await pg.click('.mhk-fix[data-in]'); await pg.waitForSelector('.mhk-ciface');
const ids = night().teams.flatMap(t => [t.p1Id, t.p2Id]), taps = ids.slice(0, 10), other = ids[20];
for (const [i, id] of taps.entries()) {
  await pg.locator(`.mhk-ciface[data-pid="${id}"]`).click();
  if (i === 4) { night().checkIn = { ...night().checkIn, [other]: Date.now() }; VER++; }
  await pg.waitForTimeout(4300);
}
await pg.waitForTimeout(9000);
const s0 = saves; await pg.waitForTimeout(13000); const idle = saves - s0;
const lost = [...taps, other].filter(i => !(night().checkIn || {})[i]);
const shown = await pg.evaluate(() => document.querySelectorAll('.mhk-ciface[data-in]').length);
const bad = lost.length || idle || errs.length || shown !== taps.length + 1;
console.log(`${path.basename(PAGE)}: ${taps.length + 1 - lost.length} of ${taps.length + 1} check-ins on the server, ${shown} on the screen, ${idle} saves while untouched, errors ${errs.length} ${errs.slice(0, 2)} -> ${bad ? 'FAIL' : 'ok'}`);
await br.close(); srv.close(); process.exit(bad ? 1 : 0);
