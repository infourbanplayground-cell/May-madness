import { chromium } from 'playwright';
import fs from 'fs';
import http from 'http';
import path from 'path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SC = '/tmp/claude-0/-home-user-May-madness/0e44f0ad-a683-5f0d-9de6-9459ae328963/scratchpad';
const PORTRAITS = process.env.PORTRAITS ?? (fs.existsSync(SC + '/portraits') ? SC + '/portraits' : '');
const SEASON = JSON.parse(fs.readFileSync(path.join(ROOT, 'heist-season.json'), 'utf8'));
const NAT = JSON.parse(fs.readFileSync(path.join(SC, 'roster', 'state-3011.json'), 'utf8')).state;
const PHOTOS = fs.readFileSync(path.join(SC, 'roster', 'photos-3011.json'), 'utf8');
const BID = fs.readFileSync(path.join(ROOT, 'heist-index.html.version'), 'utf8').trim();
const OUT = path.join(SC, 'heist-qa', 'wall'); fs.mkdirSync(OUT, { recursive: true });
const clone = o => JSON.parse(JSON.stringify(o));
const clear = m => { if (m) { delete m.winner; delete m.score; delete m.lossType; delete m.resultAt; } };

const base = clone(NAT);
base.sessions.forEach((s, i) => { s.date = SEASON.nights[i]; s.doublePoints = SEASON.doubleNights.includes(s.date); });
const ids = base.sessions.map(s => s.id);
// groups: night 7 tonight, half its group matches to play
const groups = clone(base); { const n = groups.sessions[6]; n.completed = false; n.bracket = {}; n.groupMatches.slice(12).forEach(clear); }
// TODAY=1 moves tonight onto today's Muscat date, so the early-bonus countdown and stamp render live (for screenshots)
if (process.env.TODAY) groups.sessions.forEach(x => { if (x.date >= '2026-12-16') x.date = '2026-12-31'; }), groups.sessions[6].date = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Muscat' }).format(new Date());
// ko: night 6 with the quarter-finals played and the semis and final still to come
const ko = clone(base); { const n = ko.sessions[5]; n.completed = false; (n.bracket.sf || []).forEach(clear); clear(n.bracket.final);
  if (n.bracket.final) { n.bracket.final.team1Id = null; n.bracket.final.team2Id = null; } }
const done = clone(base);
const soon = clone(base); { soon.sessions = soon.sessions.slice(0, 7); const n = clone(soon.sessions[6]); n.id = 'soon8'; n.date = SEASON.nights[7]; n.completed = false; n.groupMatches.forEach(clear); n.bracket = {}; soon.sessions.push(n); }
const STATES = { soon: [soon, 'soon8'], groups: [groups, ids[6]], ko: [ko, ids[5]], done: [done, ids[4]] };

let cur = groups; const saves = [];   // /save replaces cur, like the real API: the next /state is what was saved
const T = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json' };
const map = [['/assets/fonts/brand/', 'brand/fonts/'], ['/assets/fonts/heist/', 'brand/heist/fonts/'], ['/assets/art/', 'brand/heist/art/'],
             ['/assets/up-logo-tight.png', 'brand/heist/up-logo-tight.png'], ['/heist-logo.webp', 'brand/heist/heist-logo.webp'], ['/assets/heist-logo.webp', 'brand/heist/heist-logo.webp'], ['/assets/history.json', 'brand/national/history.json']];
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const json = o => { r.writeHead(200, { 'Content-Type': 'application/json' }); r.end(typeof o === 'string' ? o : JSON.stringify(o)); };
  if (u === '/' || u === '/index.html') { r.writeHead(200, { 'Content-Type': T['.html'] }); return r.end(fs.readFileSync(path.join(ROOT, 'heist-index.html'))); }
  if (u === '/version.txt') { r.writeHead(200); return r.end(BID + '\n'); }
  if (u === '/state') return json({ ok: true, state: cur, version: 1 });
  if (u === '/save') { let b = ''; q.on('data', c => b += c); q.on('end', () => { try { const j = JSON.parse(b); saves.push(j); if (j.state) cur = j.state; } catch (e) {} json({ ok: true, version: 2 }); }); return; }
  // the scorer PIN, as the real /login answers it (Fix a score asks for it again)
  if (u === '/login') { let b = ''; q.on('data', c => b += c); q.on('end', () => { let pin = ''; try { pin = JSON.parse(b).pin; } catch (e) {}
    json(pin === '2468' ? { ok: true, token: 'scorer.9999999999.sig', role: 'scorer' } : { ok: false }); }); return; }
  if (u === '/photos') return json(PHOTOS);
  if (u === '/session-photos') return json({ ok: true, photos: {} });
  // the owner's real portraits (PORTRAITS=<dir of <id>.jpg>, default <scratch>/portraits): the
  // crew panel and the takeover's portraits render nothing without them and would pass unseen
  if (u === '/api/roster') return json({ ok: true, players: PORTRAITS ? fs.readdirSync(PORTRAITS).filter(f => f.endsWith('.jpg')).map(f => ({ id: f.slice(0, -4), heist: '/players/' + f })) : [] });
  if (PORTRAITS && u.startsWith('/players/')) { const f = path.join(PORTRAITS, path.basename(u)); if (fs.existsSync(f)) { r.writeHead(200, { 'Content-Type': 'image/jpeg' }); return r.end(fs.readFileSync(f)); } }
  for (const [a, b] of map) if (u.startsWith(a)) {
    const f = path.join(ROOT, b + u.slice(a.length));
    if (fs.existsSync(f) && !fs.statSync(f).isDirectory()) { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'x' }); return r.end(fs.readFileSync(f)); }
  }
  r.writeHead(404); r.end();
}).listen(0);
const ORIGIN = `http://127.0.0.1:${srv.address().port}`;
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
const fails = []; const ok = (c, m) => { if (!c) { fails.push(m); console.log('  FAIL ' + m); } else if (process.env.V) console.log('  ok   ' + m); };

async function open(vp, sid, signedIn = true) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 1, hasTouch: true });
  if (signedIn) await ctx.addInitScript(() => { try { const exp = Math.floor(Date.now() / 1000) + 86400; localStorage.setItem('july-heat-admin', 'scorer'); localStorage.setItem('july-heat-token', `scorer.${exp}.sig`); } catch (e) {} });
  const pg = await ctx.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(e.message));
  await pg.route('**/unpkg.com/**', r => {
    const u = r.request().url();
    const f = /html-to-image/.test(u) ? 'h2i.js' : /babel/.test(u) ? 'babel.js' : /react-dom/.test(u) ? 'react-dom.js' : 'react.js';
    r.fulfill({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(path.join(SC, 'vendor', f), 'utf8') });
  });
  await pg.route('**/fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
  await pg.route('**/api.savemyplay.com/**', r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"clips":[]}' }));
  await pg.goto(`${ORIGIN}/?kiosk&s=${sid}`, { waitUntil: 'load' });
  await pg.waitForSelector('.mhw', { timeout: 40000 });
  await pg.evaluate(() => Promise.all(["900 40px Archivo", "800 40px Barlow", "700 40px 'Barlow Semi Condensed'"].map(f => document.fonts.load(f).catch(() => 0))));
  await pg.evaluate(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))));
  await pg.waitForTimeout(900);
  return { ctx, pg, errs };
}

// Muscat Heist — the kiosk's CHECK-IN, COURTS and FIND A MATCH (owner, 8 Dec 2026:
// "some people arrive late", "better who's on court UI, it's a while to find the
// right match"). Runs the BUILT app against a mock API that replaces /state on
// every /save, as the real one does.
//   python3 build-heist-app.py && node ops/check-heist-courts.mjs   (SHOTS=1)
const OUTC = path.join(SC, 'heist-qa', 'courts'); fs.mkdirSync(OUTC, { recursive: true });
const shot = async (pg, n) => { if (process.env.SHOTS) await pg.screenshot({ path: path.join(OUTC, n + '.png') }); };
const S = sid => cur.sessions.find(s => s.id === sid);
const tap = (pg, sel, txt) => (txt ? pg.locator(sel, { hasText: txt }) : pg.locator(sel)).first().click();
const wait = ms => new Promise(r => setTimeout(r, ms));
// the app saves on a short delay: poll the mock server until the save lands
const until = async (fn, ms = 8000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (fn()) return true; } catch (e) {} await wait(200); } return false; };
const offscreen = pg => pg.evaluate(() => [...document.querySelectorAll('.mhk-flow *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && e.offsetWidth)
  .filter(e => { const b = e.getBoundingClientRect(); return b.right > innerWidth + 1 || b.left < -1 || e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflow === 'hidden' && !/ellipsis/.test(getComputedStyle(e).textOverflow); })
  .map(e => e.textContent.trim().slice(0, 30)));

const sid = ids[6];
for (const vp of [{ width: 1080, height: 1920 }, { width: 1920, height: 1080 }]) {
  const tag = vp.width > vp.height ? 'tv' : 'portrait';
  // a fresh group stage: no results, nobody checked in
  cur = clone(groups); { const n = S(sid); n.groupMatches = []; delete n.checkIn; } saves.length = 0;
  let { ctx, pg, errs } = await open(vp, sid);
  const nPlayers = S(sid).teams.length * 2;

  await shot(pg, `${tag}-wall-idle`);
  // ── CHECK IN ──
  ok(await pg.locator('.mhk-fix[data-in]').count() === 1, `${tag}: no CHECK IN on the dock`);
  await tap(pg, '.mhk-fix[data-in]'); await pg.waitForTimeout(400);
  ok(await pg.locator('.mhk-ciface').count() === nPlayers, `${tag}: ${await pg.locator('.mhk-ciface').count()} faces for ${nPlayers} players`);
  ok(/0\s*of\s*\d+ here/i.test(await pg.locator('.mhk-count').innerText()), `${tag}: count does not start at 0`);
  // everybody in the first two teams of group A arrives (and so can be put on court)
  const t = S(sid).teams.filter(x => x.group === 'A');
  const arrive = [t[0].p1Id, t[0].p2Id, t[1].p1Id, t[1].p2Id];
  const face = pid => pg.locator(`.mhk-ciface[data-pid="${pid}"]`);
  let stamped = 0;
  for (const pid of arrive) { await face(pid).click(); await pg.waitForTimeout(150); stamped += await pg.locator('.mhk-stamp').count(); await pg.waitForTimeout(100); }
  await until(() => arrive.every(p => (S(sid).checkIn || {})[p]));
  const c = S(sid).checkIn || {};
  ok(arrive.every(p => c[p]), `${tag}: check-in did not reach /save (${Object.keys(c).length} stored)`);
  ok(/4\s*of/i.test(await pg.locator('.mhk-count').innerText()), `${tag}: count did not move to 4`);
  ok(stamped >= 3, `${tag}: no stamp after a check-in (${stamped} of 4)`);
  // the two teams that are all here sink to the bottom, marked done
  const doneIdx = await pg.locator('.mhk-ci').evaluateAll(els => els.map((e, i) => e.hasAttribute('data-done') ? i : -1).filter(i => i >= 0));
  const nCi = await pg.locator('.mhk-ci').count();
  ok(doneIdx.length === 2 && doneIdx[0] === nCi - 2, `${tag}: the pairs who are all here are not last (${doneIdx} of ${nCi})`);
  ok(!(await offscreen(pg)).length, `${tag} check-in: cut ${(await offscreen(pg)).join('; ')}`);
  await shot(pg, `${tag}-checkin`);
  // group filter
  await tap(pg, '.mhk-chip', 'Group B'); await pg.waitForTimeout(250);
  ok(await pg.locator('.mhk-ci').count() === S(sid).teams.filter(x => x.group === 'B').length, `${tag}: GROUP B filter shows other groups`);
  await tap(pg, '.mhk-chip', 'All'); await pg.waitForTimeout(250);
  // tap again: out (confirming if it asks), then back in KEEPS the first time
  const t0 = c[arrive[0]];
  await face(arrive[0]).click(); await pg.waitForTimeout(250);
  if (await pg.locator('.mhk-ask').count()) await tap(pg, '.mhk-ask .mhk-yes');
  await until(() => !(S(sid).checkIn || {})[arrive[0]]);
  ok(!(S(sid).checkIn || {})[arrive[0]], `${tag}: tapping again did not check out`);
  await pg.waitForTimeout(1200);
  await face(arrive[0]).click(); await until(() => (S(sid).checkIn || {})[arrive[0]]);
  ok(+(S(sid).checkIn || {})[arrive[0]] === +t0, `${tag}: checking back in did not keep the first time (${t0} -> ${(S(sid).checkIn || {})[arrive[0]]})`);
  // WE'RE BOTH HERE checks a whole pair in
  const tb = S(sid).teams.filter(x => x.group === 'B')[0];
  await tap(pg, '.mhk-chip', 'Group B'); await pg.waitForTimeout(250);
  await pg.locator('.mhk-both').first().click(); await until(() => (S(sid).checkIn || {})[tb.p1Id] && (S(sid).checkIn || {})[tb.p2Id]);
  ok((S(sid).checkIn || {})[tb.p1Id] && (S(sid).checkIn || {})[tb.p2Id], `${tag}: WE'RE BOTH HERE did not check in the pair`);
  // and take them out again, so the finder below still sees exactly one ready fixture
  for (const pid of [tb.p1Id, tb.p2Id]) { await face(pid).click(); await pg.waitForTimeout(250); if (await pg.locator('.mhk-ask').count()) await tap(pg, '.mhk-ask .mhk-yes'); }
  await until(() => !(S(sid).checkIn || {})[tb.p1Id] && !(S(sid).checkIn || {})[tb.p2Id]);
  await tap(pg, '.mhk-x'); await pg.waitForTimeout(300);

  // ── FIND A MATCH ──
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(500);
  ok(await pg.locator('.mhk-courtgrid > *').count() === 4, `${tag}: not four courts`);
  ok(await pg.locator('.mhk-free').count() === 4, `${tag}: courts not all FREE at the start`);
  const readyTxt = await pg.locator('.mhk-sec[data-ok]').innerText();
  ok(/ready to play\s*1/i.test(readyTxt), `${tag}: ready should be exactly the one fixture of the four who arrived (${readyTxt})`);
  ok(await pg.locator('.mhk-note', { hasText: 'Not here' }).count() > 0, `${tag}: WAITING does not say who is missing`);
  ok(!(await offscreen(pg)).length, `${tag} finder: cut ${(await offscreen(pg)).join('; ')}`);
  await shot(pg, `${tag}-finder`);
  // group filter
  await tap(pg, '.mhk-chip', 'Group B'); await pg.waitForTimeout(300);
  const tagsB = await pg.locator('.mhk-board .mhk-picks .mhw-ctag').allInnerTexts();
  ok(tagsB.length > 0 && tagsB.every(x => /Group B/i.test(x)), `${tag}: GROUP B filter shows ${tagsB.slice(0, 3).join(', ')}`);
  await tap(pg, '.mhk-chip', 'All'); await pg.waitForTimeout(300);

  // ── PUT ON COURT 2 ──
  const readyCard = pg.locator('.mhk-sec[data-ok] + .mhk-picks .mhk-pick').first();
  await readyCard.click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court', 'Put on court'); await pg.waitForTimeout(300);
  ok(await pg.locator('.mhk-cbtn').count() === 4, `${tag}: court picker does not offer four courts`);
  // the call-up is 3s on the kiosk now (16 Dec 2026): watch for it from before the tap
  await pg.evaluate(() => { window.__sawCall2 = false; new MutationObserver(() => { const e = document.querySelector('.mhw-call .mhw-fwhat'); if (e && /Court 2/.test(e.textContent)) window.__sawCall2 = true; }).observe(document.body, { childList: true, subtree: true }); });
  await tap(pg, '.mhk-cbtn', 'Court 2'); await until(() => (S(sid).groupMatches || []).some(x => +x.court === 2));
  const calledTo2 = await pg.evaluate(() => window.__sawCall2);
  let rec = (S(sid).groupMatches || []).find(x => !x.winner);
  ok(rec && +rec.court === 2 && rec.onCourtAt, `${tag}: the match was not stored on court 2 (${JSON.stringify(rec)})`);
  ok([rec && rec.team1Id, rec && rec.team2Id].sort().join() === [t[0].id, t[1].id].sort().join(), `${tag}: the wrong pairs went on court`);
  // the wall says which court
  ok(await pg.locator('.mhw-court .mhw-ctag', { hasText: 'Court 2' }).count() === 1, `${tag}: the wall's court card does not say Court 2`);
  await shot(pg, `${tag}-wall-court2`);
  ok(calledTo2, `${tag}: the call-up does not send them to Court 2`);
  // and a tap skips it straight away
  if (await pg.locator('.mhw-call').count()) { await pg.locator('.mhw-call').click({ force: true }); await pg.waitForTimeout(300); ok(!(await pg.locator('.mhw-call').count()), `${tag}: tapping the call-up did not skip it`); }
  // the finder: court 2 holds it, the others are free, nothing is ready now
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(500);
  ok(await pg.locator('.mhk-courtgrid .mhk-pick', { hasText: 'Court 2' }).count() === 1, `${tag}: Court 2 tile does not hold the match`);
  ok(await pg.locator('.mhk-free').count() === 3, `${tag}: three courts should be free`);
  ok(await pg.locator('.mhk-note', { hasText: /on Court 2/ }).count() > 0, `${tag}: a pair playing on court 2 is not named in WAITING`);
  await shot(pg, `${tag}-finder-court2`);
  // a busy court cannot be taken by another match
  await pg.locator('.mhk-sec[data-wait] + .mhk-picks .mhk-pick').first().click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court', 'Put on court'); await pg.waitForTimeout(300);
  ok(await pg.locator('.mhk-cbtn', { hasText: 'Court 2' }).isDisabled(), `${tag}: court 2 is offered while busy`);
  await tap(pg, '.mhk-x'); await pg.waitForTimeout(300);

  // ── MOVE COURT (16 Dec 2026): 2 -> 4, then a swap with a match on court 1 ──
  const m1 = () => (S(sid).groupMatches || []).find(x => !x.winner && [x.team1Id, x.team2Id].sort().join() === [t[0].id, t[1].id].sort().join());
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  await pg.locator('.mhk-courtgrid .mhk-pick', { hasText: 'Court 2' }).click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court', 'Move court'); await pg.waitForTimeout(300);
  ok(await pg.locator('.mhk-cbtn', { hasText: 'Court 2' }).isDisabled(), `${tag}: moving offers the court it is already on`);
  await tap(pg, '.mhk-cbtn', 'Court 4'); await until(() => m1() && +m1().court === 4);
  ok(m1() && +m1().court === 4, `${tag}: MOVE did not take the match to court 4 (${JSON.stringify(m1())})`);
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  await pg.locator('.mhk-sec[data-wait] + .mhk-picks .mhk-pick').first().click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court', 'Put on court'); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-cbtn', 'Court 1'); await until(() => (S(sid).groupMatches || []).some(x => !x.winner && +x.court === 1));
  const other = () => (S(sid).groupMatches || []).find(x => !x.winner && x !== m1() && x.id !== (m1() || {}).id);
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  await pg.locator('.mhk-courtgrid .mhk-pick', { hasText: 'Court 4' }).click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court', 'Move court'); await pg.waitForTimeout(300);
  ok(await pg.locator('.mhk-cbtn[data-swap]', { hasText: 'Court 1' }).count() === 1, `${tag}: a busy court is not offered as a SWAP when moving`);
  await tap(pg, '.mhk-cbtn', 'Court 1'); await until(() => m1() && +m1().court === 1);
  ok(m1() && +m1().court === 1 && other() && +other().court === 4, `${tag}: SWAP did not exchange courts 1 and 4 (${JSON.stringify([m1(), other()])})`);
  // put the board back as it was for what follows: the other match off, the first on court 2
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  await pg.locator('.mhk-courtgrid .mhk-pick', { hasText: 'Court 4' }).click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court[data-off]'); await until(() => (S(sid).groupMatches || []).length === 1);
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  await pg.locator('.mhk-courtgrid .mhk-pick', { hasText: 'Court 1' }).click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court', 'Move court'); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-cbtn', 'Court 2'); await until(() => m1() && +m1().court === 2);

  // ── OFF COURT, then back on and SCORED: the court frees itself ──
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  await pg.locator('.mhk-courtgrid .mhk-pick').first().click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court[data-off]'); await until(() => !(S(sid).groupMatches || []).length);
  ok(!(S(sid).groupMatches || []).length, `${tag}: OFF COURT left the record behind`);
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  await pg.locator('.mhk-sec[data-ok] + .mhk-picks .mhk-pick').first().click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court', 'Put on court'); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-cbtn', 'Court 1'); await until(() => (S(sid).groupMatches || []).some(x => +x.court === 1));
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  await pg.locator('.mhk-courtgrid .mhk-pick').first().click(); await pg.waitForTimeout(300);
  const sides = pg.locator('.mhk-side');
  await sides.nth(0).locator('.mhk-num', { hasText: /^6$/ }).click(); await sides.nth(1).locator('.mhk-num', { hasText: /^3$/ }).click();
  await tap(pg, '.mhk-yes'); await pg.waitForTimeout(300); await tap(pg, '.mhk-yes'); await until(() => (S(sid).groupMatches || []).some(x => x.winner));
  rec = (S(sid).groupMatches || [])[0];
  ok(rec && rec.winner && rec.score && rec.score.t1 === 6, `${tag}: the court match did not score (${JSON.stringify(rec)})`);
  await pg.waitForTimeout(12500);   // past the result takeover
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(400);
  ok(await pg.locator('.mhk-free').count() === 4, `${tag}: a scored match still holds its court`);
  ok(!errs.length, `${tag}: page errors ${errs.slice(0, 2).join(' | ')}`);
  await ctx.close();

  // ── WHO SHOULD PLAY NEXT: everyone here, one pair just off court ──
  cur = clone(groups); { const n = S(sid); n.groupMatches = []; n.checkIn = {};
    n.teams.forEach(t => { n.checkIn[t.p1Id] = Date.now() - 3600e3; n.checkIn[t.p2Id] = Date.now() - 3600e3; });
    const A = n.teams.filter(x => x.group === 'A'), B = n.teams.filter(x => x.group === 'B');
    n.groupMatches.push({ id: 'mjust', team1Id: A[0].id, team2Id: A[1].id, score: { t1: 6, t2: 2 }, winner: 'team1', lossType: 'competitive', resultAt: Date.now() - 60e3 });
    n.groupMatches.push({ id: 'mlong', team1Id: B[0].id, team2Id: B[1].id, score: { t1: 6, t2: 4 }, winner: 'team1', lossType: 'competitive', resultAt: Date.now() - 35 * 60e3 }); }
  saves.length = 0;
  ({ ctx, pg, errs } = await open(vp, sid));
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(500);
  const notes = await pg.locator('.mhk-sec[data-ok] + .mhk-picks .mhk-note').allInnerTexts();
  const nextNotes = notes.filter(x => /next up/i.test(x));
  ok(nextNotes.length === 4, `${tag}: ${nextNotes.length} suggestions for four free courts`);
  ok(await pg.locator('.mhk-putnow').count() === 4, `${tag}: not one PUT ON COURT button per free court`);
  ok(nextNotes.every(x => !/rested [012] min/i.test(x)), `${tag}: a pair just off court is suggested next (${nextNotes.join(' | ')})`);
  const firstJust = notes.findIndex(x => /rested [012] min/i.test(x));
  ok(firstJust > 3, `${tag}: the pair just off court sits at ${firstJust}, ahead of rested pairs`);
  ok(notes.slice(0, 4).every(x => /nobody on court/i.test(x)), `${tag}: suggestions do not spread across the groups (${notes.slice(0, 4).join(' | ')})`);
  const nextTags = await pg.locator('.mhk-rec[data-next] .mhw-ctag').allInnerTexts();
  ok(new Set(nextTags.map(x => x.trim().toUpperCase())).size === nextTags.length, `${tag}: two suggestions from one group (${nextTags.join(' | ')})`);
  await shot(pg, `${tag}-suggest`);
  await tap(pg, '.mhk-putnow'); await until(() => (S(sid).groupMatches || []).some(x => +x.court === 1 && !x.winner));
  ok((S(sid).groupMatches || []).some(x => +x.court === 1 && !x.winner), `${tag}: PUT ON COURT 1 from the suggestion did not store it`);
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(500);
  ok(await pg.locator('.mhk-putnow').count() === 3, `${tag}: after one went on, ${await pg.locator('.mhk-putnow').count()} suggestions for three free courts`);
  ok(!errs.length, `${tag}: page errors ${errs.slice(0, 2).join(' | ')}`);
  await ctx.close();

  // ── a KNOCKOUT tie goes on court too ──
  cur = clone(ko); saves.length = 0;
  ({ ctx, pg, errs } = await open(vp, ids[5]));
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(500);
  await tap(pg, '.mhk-chip', 'Knockout'); await pg.waitForTimeout(300);
  const kc = pg.locator('.mhk-board .mhk-pick').first();
  ok(await kc.count() === 1, `${tag}: no knockout tie offered`);
  await kc.click(); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-court', 'Put on court'); await pg.waitForTimeout(300);
  await tap(pg, '.mhk-cbtn', 'Court 3'); await until(() => { const B = S(ids[5]).bracket; return [...(B.sf || []), B.final].filter(Boolean).some(x => +x.court === 3); });
  const B = S(ids[5]).bracket; const onC = [...(B.sf || []), B.final].filter(Boolean).find(x => +x.court === 3);
  ok(onC && !onC.winner, `${tag}: the knockout tie was not stored on court 3`);
  ok(await pg.locator('.mhw-court .mhw-ctag', { hasText: 'Court 3' }).count() === 1, `${tag}: the wall's knockout card does not say Court 3`);
  await shot(pg, `${tag}-ko-court3`);
  ok(!errs.length, `${tag}: page errors ${errs.slice(0, 2).join(' | ')}`);
  await ctx.close();
}
await browser.close(); srv.close();
console.log(fails.length ? `courts: ${fails.length} FAILED` : 'courts: all clear');
process.exit(fails.length ? 1 : 0);
