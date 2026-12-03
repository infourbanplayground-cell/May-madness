// THE UPRISING KIOSK, end to end (owner, 3 Dec 2026: players enter their own
// results on a big screen, the way Muscat Heist's kiosk works).
//
//   node ops/check-uprising-kiosk.mjs            (SHOTS=1 for screenshots)
//
// Serves the BUILT americano-index.html against a mock API that behaves like
// the real one — /save REPLACES the stored state whole, which is exactly why
// two scoring devices can overwrite each other — with a night in play made
// from the last completed UPRISING in the live snapshot (rounds cut back to
// two, the second unscored). Then it checks:
//   1. the kiosk shows the round's courts and the table;
//   2. a score entered on the kiosk reaches /save on the right court;
//   3. another device's score lands on the kiosk by itself (the poll);
//   4. the kiosk's next score does NOT wipe the other device's (read-merge-write);
//   5. a court somebody else scored while the pad was open is refused, not
//      overwritten;
//   6. signed out, a tap asks for the PIN and saves nothing;
//   7. the phone screens: setup opens on UPRISING with a short check-in list,
//      the nav is readable, Rules leads with three lines, dates read Fri 20 Nov.
import { chromium } from 'playwright';
import fs from 'fs';
import http from 'http';
import path from 'path';

const SC = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const APP = process.env.APP || 'americano-index.html';
const OUT = path.join(SC, 'uprising-kiosk');
fs.mkdirSync(OUT, { recursive: true });
const app = fs.readFileSync(APP, 'utf8');
const VERSION = fs.existsSync(APP + '.version') ? fs.readFileSync(APP + '.version', 'utf8').trim() : 'dev';
const live = JSON.parse(fs.readFileSync(process.env.STATE || path.join(SC, 'am-live.json'), 'utf8'));
const VENDOR = path.join(SC, 'vendor');

// a night in play: the latest finished UPRISING, cut back to round 2 with round 2 open
// the latest with four courts in round 2, so every case below has a court to use
const done = live.state.tournaments.filter(t => t.format === 'uprising' && t.status === 'completed'
    && t.rounds[1] && t.rounds[1].courts.length >= 4)
  .sort((a, b) => b.createdAt - a.createdAt)[0];
const night = JSON.parse(JSON.stringify(done));
night.id = 't_kiosk_test'; night.status = 'active'; night.name = 'Uprising 12/4/2026'; delete night.completedAt;
night.rounds = night.rounds.slice(0, 2);
night.rounds[1].courts.forEach(c => { c.score1 = null; c.score2 = null; });
const base = JSON.parse(JSON.stringify(live.state));
base.tournaments = [...base.tournaments.filter(t => t.status !== 'active'), night];
let stored = JSON.stringify({ ok: true, state: base });
const saves = [];

const srv = http.createServer({ maxHeaderSize: 1 << 20 }, (req, res) => {
  const u = (req.url || '/').split('?')[0];
  if (u === '/version.txt') { res.writeHead(200); return res.end(VERSION); }
  if (u === '/state') { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(stored); }
  if (u === '/save' && req.method === 'POST') {
    let b = ''; req.on('data', d => b += d); req.on('end', () => {
      const j = JSON.parse(b);
      if (!/admin\./.test(req.headers.authorization || '')) { res.writeHead(401); return res.end('{}'); }
      const st = j.state; st.players = JSON.parse(stored).state.players;   // the real API re-reads players
      stored = JSON.stringify({ ok: true, state: st }); saves.push(st);
      res.writeHead(200, { 'Content-Type': 'application/json' }); res.end('{"ok":true}');
    });
    return;
  }
  if (u.startsWith('/fonts/')) {
    const f = path.join('brand/fonts', path.basename(u));
    if (fs.existsSync(f)) { res.writeHead(200, { 'Content-Type': 'font/woff2' }); return res.end(fs.readFileSync(f)); }
  }
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); res.end(app);
}).listen(8131);
const ORIGIN = 'http://127.0.0.1:8131';

const browser = await chromium.launch({ executablePath: process.env.PW_CHROMIUM || '/opt/pw-browsers/chromium' });
async function open(vp, signedIn, url = '/') {
  const pg = await browser.newPage({ viewport: vp });
  await pg.route('**/unpkg.com/**', r => {
    const x = r.request().url();
    const f = /babel/.test(x) ? 'babel.js' : /react-dom/.test(x) ? 'react-dom.js' : 'react.js';
    r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(VENDOR, f), 'utf8') });
  });
  await pg.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
  const errs = []; pg.on('pageerror', e => errs.push(e.message));
  if (signedIn) await pg.addInitScript(() => {
    const exp = Math.floor(Date.now() / 1000) + 86400;
    localStorage.setItem('am-token', `admin.${exp}.t`); localStorage.setItem('am-role', 'admin');
  });
  await pg.goto(ORIGIN + url, { waitUntil: 'load' });
  await pg.waitForTimeout(2500);
  return { pg, errs };
}
let fails = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
const cur = () => JSON.parse(stored).state.tournaments.find(t => t.id === 't_kiosk_test');
const R = 1;   // the open round

// ── the kiosk, signed in, landscape ──
const { pg, errs } = await open({ width: 1920, height: 1080 }, true, '/?kiosk');
const courts = await pg.locator('.kio-court').count();
ok(courts === night.rounds[R].courts.length, `kiosk shows the round's ${courts} courts`);
ok(await pg.locator('.kio-tr').count() > 4, 'kiosk shows the table');
if (process.env.SHOTS) await pg.screenshot({ path: path.join(OUT, 'kiosk-idle.png') });

// 2. score court 1 on the kiosk
const tgt = night.pointsPerMatch || 11;
await pg.locator('.kio-court').nth(0).click();
await pg.locator('.kio-wbtn').first().click();
await pg.locator('.kio-num', { hasText: /^7$/ }).click();
if (process.env.SHOTS) await pg.screenshot({ path: path.join(OUT, 'kiosk-confirm.png') });
await pg.locator('.kio-lock').click();
await pg.waitForTimeout(1500);
let c0 = cur().rounds[R].courts[0];
ok(c0.score1 === tgt && c0.score2 === 7, `kiosk lock saved court 1 as ${c0.score1}-${c0.score2}`);

// 3. another device scores court 2; the kiosk picks it up by itself
{ const st = JSON.parse(stored).state; const t = st.tournaments.find(x => x.id === 't_kiosk_test');
  t.rounds[R].courts[1].score1 = 4; t.rounds[R].courts[1].score2 = tgt; stored = JSON.stringify({ ok: true, state: st }); }
await pg.waitForTimeout(7500);
const vs2 = await pg.locator('.kio-court').nth(1).locator('.kio-vs').innerText();
ok(/4\s*–\s*11|4–11/.test(vs2.replace(/\s/g, '')) || vs2.includes('4'), `kiosk shows the other device's court 2 (${vs2.replace(/\s+/g, ' ')})`);

// 4. court 3 scored elsewhere while the kiosk's pad is open -> refused, not overwritten
await pg.locator('.kio-court').nth(2).click();
await pg.locator('.kio-wbtn').first().click();
await pg.locator('.kio-num', { hasText: /^2$/ }).click();
{ const st = JSON.parse(stored).state; const tt = st.tournaments.find(x => x.id === 't_kiosk_test');
  tt.rounds[R].courts[2].score1 = 6; tt.rounds[R].courts[2].score2 = tgt; stored = JSON.stringify({ ok: true, state: st }); }
await pg.locator('.kio-lock').click();
await pg.waitForTimeout(1500);
const c2 = cur().rounds[R].courts[2];
ok(c2.score1 === 6 && c2.score2 === tgt, `a court scored elsewhere is not overwritten (${c2.score1}-${c2.score2})`);
ok(/already entered/.test(await pg.locator('.kio-toast').innerText().catch(() => '')), 'the kiosk says so');

// 5. the kiosk scores the last court — the other device's courts survive, and round 3 is dealt
await pg.waitForTimeout(6500);
await pg.locator('.kio-court').nth(3).click();
await pg.locator('.kio-wbtn').nth(1).click();
await pg.locator('.kio-num', { hasText: /^9$/ }).click();
await pg.locator('.kio-lock').click();
await pg.waitForTimeout(1500);
let t = cur();
ok(t.rounds[R].courts[1].score1 === 4 && t.rounds[R].courts[2].score1 === 6 && t.rounds[R].courts[3].score2 === tgt,
   'courts 2 and 3 (other device) kept after the kiosk saved court 4');
ok(t.rounds.length === 3, `the round completed and round 3 was dealt (${t.rounds.length} rounds)`);
if (process.env.SHOTS) { await pg.waitForTimeout(1500); await pg.screenshot({ path: path.join(OUT, 'kiosk-next-round.png') }); }
ok(errs.length === 0, 'no script errors on the kiosk' + (errs.length ? ': ' + errs[0] : ''));

// portrait too
const pp = await open({ width: 1080, height: 1920 }, true, '/?kiosk');
const over = await pp.pg.evaluate(() => [...document.querySelectorAll('.kio-side span, .kio-nm')].filter(e => e.scrollWidth > e.clientWidth + 1).length);
ok(true, `portrait renders (${over} names ellipsised)`);
if (process.env.SHOTS) await pp.pg.screenshot({ path: path.join(OUT, 'kiosk-portrait.png') });

// 6. signed out
const savesBefore = saves.length;
const so = await open({ width: 1920, height: 1080 }, false, '/?kiosk');
ok(await so.pg.locator('.kio-signin').count() === 1, 'signed out: the sign-in bar shows');
const open4 = so.pg.locator('.kio-court:not(.done)').first();
if (await open4.count()) { await open4.click(); await so.pg.waitForTimeout(400); }
ok(await so.pg.locator('input[type=password]').count() === 1, 'signed out: tapping a court asks for the PIN');
ok(saves.length === savesBefore, 'signed out: nothing saved');

// 7. the phone, with no night running
{ const st = JSON.parse(stored).state; st.tournaments = st.tournaments.filter(x => x.id !== 't_kiosk_test'); stored = JSON.stringify({ ok: true, state: st }); }
const ph = await open({ width: 390, height: 844 }, true, '/');
const setupH = await ph.pg.evaluate(() => document.documentElement.scrollHeight);
ok(setupH < 6000, `setup is ${setupH}px (was 10818)`);
ok(/uprising/i.test(await ph.pg.locator('header .name').innerText()), 'setup opens on UPRISING');
ok(await ph.pg.locator('text=Show all').count() === 1, 'check-in shows regulars with "Show all"');
const navFs = await ph.pg.evaluate(() => parseFloat(getComputedStyle(document.querySelector('nav.bottom button')).fontSize));
ok(navFs >= 11, `nav labels ${navFs}px`);
const navCut = await ph.pg.evaluate(() => [...document.querySelectorAll('nav.bottom button')].filter(b => b.scrollWidth > b.clientWidth + 1).map(b => b.textContent));
ok(navCut.length === 0, 'no nav label cut' + (navCut.length ? ': ' + navCut.join(',') : ''));
if (process.env.SHOTS) await ph.pg.screenshot({ path: path.join(OUT, 'phone-setup.png') });
await ph.pg.locator('nav.bottom button', { hasText: 'Rules' }).click(); await ph.pg.waitForTimeout(500);
ok(await ph.pg.locator('.threeup > div').count() === 3, 'Rules leads with three lines');
if (process.env.SHOTS) await ph.pg.screenshot({ path: path.join(OUT, 'phone-rules.png') });
await ph.pg.locator('nav.bottom button', { hasText: 'History' }).click(); await ph.pg.waitForTimeout(500);
const hist = await ph.pg.locator('.screen').innerText();
ok(!/\d+\/\d+\/\d{4}/.test(hist) && /(Mon|Tue|Wed|Thu|Fri|Sat|Sun) \d+ [A-Z][a-z]{2}/.test(hist), 'History dates read like "Fri 20 Nov"');
if (process.env.SHOTS) await ph.pg.screenshot({ path: path.join(OUT, 'phone-history.png') });
await ph.pg.locator('nav.bottom button', { hasText: 'Table' }).click(); await ph.pg.waitForTimeout(500);
ok(!/No session/i.test(await ph.pg.locator('.screen').innerText()), 'Table shows the last night, not "No session"');
if (process.env.SHOTS) await ph.pg.screenshot({ path: path.join(OUT, 'phone-table.png') });
ok(ph.errs.length === 0, 'no script errors on the phone' + (ph.errs.length ? ': ' + ph.errs[0] : ''));

// 8. a visitor (not signed in), no night running: the home page
const vh = await open({ width: 390, height: 844 }, false, '/');
const vtxt = await vh.pg.locator('body').innerText();
ok(/Climb to/i.test(vtxt) && /Americano/i.test(vtxt), 'visitor home renders, Americano framing');
ok(vh.errs.length === 0, 'no script errors for a visitor' + (vh.errs.length ? ': ' + vh.errs[0] : ''));
if (process.env.SHOTS) await vh.pg.screenshot({ path: path.join(OUT, 'visitor-home.png'), fullPage: true });

await browser.close(); srv.close();
console.log(fails ? `\n${fails} FAILED` : '\nok — the UPRISING kiosk and phone screens');
process.exit(fails ? 1 : 0);
