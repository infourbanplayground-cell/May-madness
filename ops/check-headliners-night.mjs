// HEADLINERS: ONE WHOLE NIGHT, played on the vertical kiosk by tapping what players tap.
//   SC=<scratch> [NIGHT=1] [SHOTS=1] node ops/check-headliners-night.mjs
// Starts from the LIVE January state (<scratch>/hl/headliners.json) with 16 pairs signed up, the clock at 5:40 PM on the
// night: check everybody in (soundcheck), put matches on the suggested courts, score all 24, both knockout rounds and the
// final, then the server's own auto-complete closes it. The mock API replaces /state on every /save, as the real one does.
import { chromium } from 'playwright';
import fs from 'fs'; import http from 'http'; import path from 'path'; import { execFile } from 'child_process';
const SC = process.env.SC, ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'), NI = +(process.env.NIGHT || 1);
const J = f => JSON.parse(fs.readFileSync(path.join(SC, 'hl', f), 'utf8')), SN = JSON.parse(fs.readFileSync(path.join(ROOT, 'headliners-season.json'))), GN = SN.genres[NI - 1];
const LOOK = JSON.parse(fs.readFileSync(path.join(ROOT, `brand/headliners/looks/n${NI}/look.json`))), TOUR = JSON.stringify([{ n: NI, genre: GN.genre, album: GN.album, look: 'x', ...LOOK }]);
let cur = J('headliners.json').state, ver = 1; const he = J('heist.json').state.sessions.at(-1), night = cur.sessions.find(s => s.date === SN.nights[NI - 1]), sid = night.id;
night.teams = he.teams.map((t, i) => ({ id: 't' + i, p1Id: t.p1Id, p2Id: t.p2Id, group: 'ABCD'[i % 4] }));
const N = () => cur.sessions.find(s => s.id === sid), fails = [], bad = m => { fails.push(m); console.log('  FAIL ' + m); };
const T = { '.js': 'application/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json' };
const DIRS = [['/assets/fonts/brand/', 'brand/fonts/'], ['/assets/fonts/headliners/', 'brand/headliners/fonts/'], ['/assets/art/', 'brand/headliners/art/'], ['/assets/up-logo-tight.png', 'brand/heist/up-logo-tight.png'], ['/assets/', 'brand/headliners/'], ['/prints/', 'brand/headliners/prints/'], ['/looks/', 'brand/headliners/looks/']];
const APP = fs.readFileSync(path.join(ROOT, 'headliners-index.html'));
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), send = (t, b) => { r.writeHead(200, { 'Content-Type': t }); r.end(b); }, json = o => send('application/json', JSON.stringify(o)), body = f => { let b = ''; q.on('data', c => b += c); q.on('end', () => f(JSON.parse(b || '{}'))); };
  if (u === '/') return send('text/html; charset=utf-8', APP); if (u === '/tour.js') return send('application/javascript', `window.HL_TOUR=${TOUR};`);
  if (u === '/version.txt') return send('text/plain', fs.readFileSync(path.join(ROOT, 'headliners-index.html.version')));
  if (u === '/state') return json({ ok: true, state: cur, version: ver }); if (u === '/login') return body(j => json(j.pin === '2468' ? { ok: true, token: 'scorer.9999999999.sig', role: 'scorer' } : { ok: false }));
  if (u === '/save') return body(j => { if (j.state) { cur = j.state; ver++; } json({ ok: true, version: ver }); });
  if (u === '/photos') return json(J('photos.json')); if (u === '/session-photos') return json({ ok: true, photos: {} }); if (u === '/api/roster') return json(JSON.parse(JSON.stringify(J('roster.json')).replaceAll('/players/', '/studio/'))); if (u === '/api/loot' || u === '/api/lineup') return json({ ok: true, art: {} });
  if (/^\/(players|studio)\//.test(u)) { const f = path.join(SC, 'portraits', path.basename(u)); if (fs.existsSync(f)) return send('image/jpeg', fs.readFileSync(f)); }
  for (const [a, b] of DIRS) if (u.startsWith(a)) { const f = path.join(ROOT, b + u.slice(a.length)); if (fs.existsSync(f) && fs.statSync(f).isFile()) return send(T[path.extname(f)] || 'x', fs.readFileSync(f)); }
  r.writeHead(404); r.end();
}).listen(0);
const O = `http://127.0.0.1:${srv.address().port}`, b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }), OUT = path.join(SC, 'hl', 'night-n' + NI + (process.env.SEED || '')); fs.mkdirSync(OUT, { recursive: true });
const errs = [];
async function open(w, h, url, at) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, hasTouch: true }); await ctx.clock.install({ time: new Date(at) });
  await ctx.addInitScript(() => { localStorage.setItem('july-heat-admin', 'scorer'); localStorage.setItem('july-heat-token', 'scorer.9999999999.sig'); for (const k of ['mh-howto-seen', 'mh-who-asked']) localStorage.setItem(k, '1'); });
  const p = await ctx.newPage(); p.on('pageerror', e => errs.push(e.message));
  await p.route('**/unpkg.com/**', r => { const u = r.request().url(); r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', /html-to-image/.test(u) ? 'h2i.js' : /react-dom/.test(u) ? 'react-dom.js' : 'react.js')) }); });
  await p.route('**/fonts.googleapis.com/**', r => r.fulfill({ contentType: 'text/css', body: '' })); await p.route('**/api.savemyplay.com/**', r => r.fulfill({ contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"clips":[]}' }));
  await p.goto(O + url, { waitUntil: 'load' }); return p;
}
const shot = async (p, n) => { if (process.env.SHOTS) await p.screenshot({ path: path.join(OUT, n + '.png') }); };
// the app saves 3 s after the last tap: move its clock on instead of waiting
const until = async (f, what, ms = 9000) => { if (!process.env.SLOW) { await k.waitForTimeout(60); await k.clock.fastForward(3100); } const t = Date.now(); while (Date.now() - t < ms) { try { if (f()) return true; } catch (e) {} await new Promise(r => setTimeout(r, 60)); } bad(what); return false; };
const k = await open(1080, 1920, `/?kiosk&lite=${process.env.SHOTS ? 0 : 1}&s=${sid}`, `${SN.nights[NI - 1]}T13:40:00Z`);
await k.waitForSelector('.mhk-go', { timeout: 30000 }); await k.waitForTimeout(1500); await shot(k, '1-before');
// nothing may be cut or off the glass in the players' flow
const cut = async tag => { for (const x of await k.evaluate(() => [...document.querySelectorAll('.mhk-flow *, .mhk-dock *')].filter(e => e.offsetWidth && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).filter(e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.right > innerWidth + 1 || r.left < -1 || (e.scrollWidth > e.clientWidth + 2 && c.overflowX !== 'visible'); }).map(e => e.textContent.trim().slice(0, 30)))) bad(`${tag}: cut "${x}"`); };
// tapped inside the page (Playwright's own click waits for every animation to settle: 8 s a match here); what is tapped must really be on top
const press = l => l.evaluate(e => { e.scrollIntoView({ block: 'center' }); const r = e.getBoundingClientRect(), x = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (!e.contains(x) && !(x && x.contains(e))) return (x && x.className) || 'nothing'; e.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); e.click(); return ''; }, null, { timeout: 6000 }).then(c => { if (c) bad(`something lies over what the player taps: ${c}`); });
const tap = (s, t) => press(k.locator(s, t ? { hasText: t } : {}).first());
// ── soundcheck ──
await tap('.mhk-fix[data-in]'); await k.waitForTimeout(300); await cut('check-in'); await shot(k, '2-soundcheck');
for (let i = 0; i < 16; i++) { await tap('.mhk-both'); await k.waitForTimeout(130); }
await until(() => Object.keys(N().checkIn || {}).length === 32, 'not all 32 checked in'); await shot(k, '3-all-in'); await tap('.mhk-x');
// ── play: every free court takes the kiosk's own suggestion, then the first court is scored ──
let seed = +(process.env.SEED || 7); const rnd = n => (seed = (seed * 16807) % 2147483647) % n;
const doneN = () => (N().groupMatches || []).filter(m => m.winner).length + ['qf', 'sf'].flatMap(r => (N().bracket || {})[r] || []).concat((N().bracket || {}).final || []).filter(m => m.winner).length;
const clear = async () => { for (let i = 0; i < 9; i++) { await k.clock.fastForward(i ? 4000 : 16000); await k.waitForTimeout(140); if (!await k.locator('.mhw-flash, .mhw-call').count()) return; } bad('a takeover never left the screen'); };
const seen = new Set(), order = []; let flash = 0;
let t0 = Date.now();
while (doneN() < 31 && fails.length < 4) {
  if (process.env.V) console.log('  played', doneN(), Date.now() - t0, 'ms'); t0 = Date.now();
  const was = doneN(), stage = was < 24 ? 'group' : was < 28 ? 'qf' : was < 30 ? 'sf' : 'final';
  if (!await k.locator('.mhk-board').count()) await tap('.mhk-go'); await k.waitForTimeout(160);
  while (await k.locator('.mhk-putnow').count()) { const c = () => (N().groupMatches || []).concat(...['qf', 'sf'].map(r => (N().bracket || {})[r] || []), (N().bracket || {}).final || []).filter(m => m.court && !m.winner).length, n = c(); await tap('.mhk-putnow'); if (!await until(() => c() > n, `${stage}: a suggested match did not go on court`)) { await k.screenshot({ path: path.join(OUT, 'fail.png') }); console.log(JSON.stringify((N().groupMatches || []).map(m => [m.team1Id, m.team2Id, m.court, !!m.winner]))); console.log(await k.evaluate(() => JSON.stringify([JSON.parse(localStorage.getItem('headliners-state-v1')).sessions[0].groupMatches.map(m => [m.team1Id, m.team2Id, m.court, !!m.winner]), document.body.innerText.slice(0, 300)]))); break; } await clear(); if (!await k.locator('.mhk-board').count()) await tap('.mhk-go'); await k.waitForTimeout(120); }
  if (!seen.has(stage)) { await cut('courts ' + stage); await shot(k, `4-courts-${stage}`); }
  const tile = k.locator('.mhk-courtgrid .mhk-pick'); await press(await tile.count() ? tile.first() : k.locator('.mhk-board .mhk-pick').first()); await k.waitForTimeout(140);
  const L = rnd(6), W = stage === 'final' ? 9 : 6, l = stage === 'final' ? 5 + rnd(3) : L, side = rnd(2), S = k.locator('.mhk-side');
  await press(S.nth(side).locator('.mhk-num', { hasText: new RegExp(`^${W}$`) })); await press(S.nth(1 - side).locator('.mhk-num', { hasText: new RegExp(`^${l}$`) }));
  if (!seen.has(stage)) { await cut('pad ' + stage); await shot(k, `5-pad-${stage}`); }
  try { await tap('.mhk-yes'); await k.waitForTimeout(120); await tap('.mhk-yes'); } catch (e) { await k.screenshot({ path: path.join(OUT, 'fail.png') }); bad(`${stage}: match ${was + 1} ${W}-${l} side ${side}: no Lock button: ` + await k.evaluate(() => document.body.innerText.slice(-500).replace(/\n+/g, ' | '))); break; }
  if (!await until(() => doneN() === was + 1, `${stage}: result ${was + 1} did not reach the server`)) break;
  if (await k.locator('.mhw-flash').count()) flash++; if (!seen.has(stage)) { await k.waitForTimeout(900); await shot(k, `6-result-${stage}`); } seen.add(stage); await clear();
  if (was === 23) await until(() => ((N().bracket || {}).qf || []).length === 4, 'four quarter-finals were not drawn after the last group match');
  if (stage !== 'group' && ((N().bracket || {}).qf || []).every(m => m.winner)) await until(() => ((N().bracket || {}).sf || []).filter(m => m.team1Id && m.team2Id).length === 2, 'the semi-finals were not drawn').then(ok => ok || console.log(JSON.stringify(N().bracket)));
  if (was === 29) await until(() => { const f = (N().bracket || {}).final; return f && f.team1Id && f.team2Id; }, 'the final was not drawn');
}
if (!flash) bad('no result ever took the screen over');
if (await k.locator('.mhk-board').count()) await tap('.mhk-x').catch(() => 0); await clear(); await k.waitForTimeout(1500); await shot(k, '7-champions');
for (const x of await k.evaluate(() => { const B = document.querySelector('.mhw-now').getBoundingClientRect(); return [...document.querySelectorAll('.mhw-champs *')].filter(e => !e.children.length && e.textContent.trim()).concat(...document.querySelectorAll('.mhw-champscore')).filter(e => { const r = e.getBoundingClientRect(); return r.top < B.top + 4 || r.bottom > B.bottom - 4; }).map(e => e.textContent); })) bad(`the champions panel cuts "${x}"`);
// ── the server closes the night by itself ──
await new Promise(r => execFile('node', [path.join(ROOT, 'ops/heist-autocomplete.js')], { env: { ...process.env, PORT: srv.address().port, SCORER_PIN: '2468', NOW: '1' } }, (e, o) => { console.log('  ' + (o || e).toString().trim().slice(25)); r(); }));
if (!N().completed) bad('the night did not close itself');
// ── what a player sees afterwards ──
const ch = N().bracket.final, team = N().teams.find(t => t.id === ch[ch.winner + 'Id']), nm = id => cur.players.find(p => p.id === id).name;
const p = await open(390, 844, `/#session/${NI}`, `${SN.nights[NI - 1]}T19:00:00Z`); await p.waitForTimeout(2500); await shot(p, '8-phone-night');
const txt = (await p.evaluate(() => document.body.innerText)).toLowerCase(); for (const id of [team.p1Id, team.p2Id]) if (!txt.includes(nm(id).toLowerCase().split(' ')[0])) bad(`the night's page does not name the champion ${nm(id)}`);
const pts = await p.evaluate(id => { return fetch('/state').then(r => r.json()).then(j => { const st = j.state; return st.players.map(x => [x.name, calcPlayerStats(x.id, st.sessions).totalPts]).filter(x => x[1]).sort((a, b) => b[1] - a[1]); }); });
await p.evaluate(() => { location.hash = 'wanted'; }); await p.waitForTimeout(1500); await shot(p, '9-phone-charts'); console.log(`  champions ${nm(team.p1Id)} & ${nm(team.p2Id)} · ${pts.length} players on points · top ${pts.slice(0, 3).map(x => x.join(' ')).join(', ')}`);
if (pts.length !== 32) bad(`${pts.length} of 32 players have points (everybody was at soundcheck)`);
if (errs.length) bad('page errors: ' + [...new Set(errs)].slice(0, 3).join(' | '));
await b.close(); srv.close(); console.log(fails.length ? `practice night: ${fails.length} FAILED` : 'practice night: 31 matches played, all clear'); process.exit(fails.length ? 1 : 0);
