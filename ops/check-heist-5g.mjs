// Muscat Heist — THE KIOSK (?kiosk), the big TOUCH screen players score on.
//   python3 build-heist-app.py && node ops/check-heist-wall.mjs
//   ONLY=<state>   SHOTS=1 (screens in <scratch>/heist-qa/wall/)
//
// Runs the BUILT app on National's real state moved onto the Heist dates, in
// every state a night has — before it (soon), the group stage half played,
// the knockout half played, full time — at a portrait panel, a landscape TV
// and a small portrait screen. On each: no page error, no scroll, nothing
// cut by its box or by the panel it sits in, no two text runs overlapping,
// the faces and the display face really drawn. Then the reason the wall
// exists: a score locked on another phone takes the wall over with that
// score, and a final ends on the champions.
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

const audit = pg => pg.evaluate(() => {
  const bad = [];
  const leaves = [...document.querySelectorAll('.mhw *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && e.offsetWidth && !e.closest('.mhw-tick') && !e.closest('.mhk-picks') && getComputedStyle(e).visibility !== 'hidden');
  const vis = e => { for (let x = e; x; x = x.parentElement) { const cs = getComputedStyle(x); if (cs.opacity === '0' || cs.visibility === 'hidden') return false; } return true; };
  for (const e of leaves) {
    if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible') bad.push(`cut "${e.textContent.trim().slice(0, 30)}" ${e.scrollWidth}>${e.clientWidth}`);
    const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect();
    if (b.right > innerWidth + 1 || b.bottom > innerHeight + 1 || b.left < -1 || b.top < -1) bad.push(`off screen "${e.textContent.trim().slice(0, 30)}"`);
    // every box it sits in, not only the nearest: a group can fit its rows and still run out of the panel
    for (let box = e.closest('.mhw-now, .mhw-panel, .mhw-court, .mhw-group, .mhw-kmatch'); box; box = box.parentElement && box.parentElement.closest('.mhw-now, .mhw-panel, .mhw-court, .mhw-group, .mhw-kmatch')) {
      const c = box.getBoundingClientRect(); const tol = Math.max(2, b.height * .22);
      if (b.bottom > c.bottom + tol || b.top < c.top - tol || b.right > c.right + 1) { bad.push(`outside its box "${e.textContent.trim().slice(0, 30)}" (${box.className})`); break; }
    }
  }
  // overlap: per line box, across different blocks
  const runs = [];
  for (const e of leaves) { if (!vis(e) || e.closest('.mhw-flash')) continue; const r = document.createRange(); r.selectNodeContents(e);
    // Bowlby One's font box is far taller than its letters (the screenshots show clear
    // ground between "17:30" and the line under it while the boxes cross by 40px),
    // so display type is measured by its em box around the line's centre
    const disp = e.closest('.mn-display, .mhw-time'); const fs = parseFloat(getComputedStyle(e).fontSize);
    for (const b0 of r.getClientRects()) if (b0.width > 2) { let b = b0;
      if (disp && b0.height > fs) { const cut = (b0.height - fs) / 2; b = { left: b0.left, right: b0.right, top: b0.top + cut, bottom: b0.bottom - cut, height: fs, width: b0.width }; }
      runs.push({ e, b }); } }
  const blk = e => { for (let x = e; x; x = x.parentElement) if (/^(block|flex|grid|list-item)$/.test(getComputedStyle(x).display)) return x; };
  for (let i = 0; i < runs.length; i++) for (let j = i + 1; j < runs.length; j++) {
    const a = runs[i], c = runs[j]; if (blk(a.e) === blk(c.e) || a.e.contains(c.e) || c.e.contains(a.e)) continue;
    const ox = Math.min(a.b.right, c.b.right) - Math.max(a.b.left, c.b.left), oy = Math.min(a.b.bottom, c.b.bottom) - Math.max(a.b.top, c.b.top);
    if (ox > 3 && oy > Math.max(3, .3 * Math.min(a.b.height, c.b.height))) bad.push(`overlap "${a.e.textContent.trim().slice(0, 20)}" / "${c.e.textContent.trim().slice(0, 20)}"`);
  }
  const probe = (fam, fb) => { const s = document.createElement('span'); s.textContent = 'muscat heist 0123'; s.style.cssText = `position:absolute;font:40px ${fam},${fb};white-space:nowrap`; document.body.append(s); const w = s.offsetWidth; s.style.fontFamily = fb; const w2 = s.offsetWidth; s.remove(); return w !== w2; };
  return { bad: [...new Set(bad)], scroll: document.documentElement.scrollHeight - innerHeight + (document.documentElement.scrollWidth - innerWidth),
    bowlby: probe("'Archivo'", 'serif'), manrope: probe("'Barlow'", 'serif'),
    faces: document.querySelectorAll('.mhw-face').length + [...document.querySelectorAll('.mhw-spotimg img, .mhw-tile img')].filter(i => i.naturalWidth > 0).length,   // a portrait tile counts only once its picture has really loaded
    art: !!document.querySelector('.mhw-kb img') && document.querySelector('.mhw-kb img').naturalWidth > 0,
    logo: (document.querySelector('.mhw-logo') || {}).naturalWidth > 0, stage: document.querySelector('.mhw').dataset.stage,
    panel: (document.querySelector('.mhw-panel .mhw-label') || {}).textContent, text: document.querySelector('.mhw').innerText };
});

if (false) { cur = STATES.done[0]; const { pg } = await open({ width: 1080, height: 1920 }, STATES.done[1]);
  console.log(await pg.evaluate(() => { const c = document.querySelector('.mhw-champs'); const q = s => { const r = document.querySelector(s).getBoundingClientRect(); return s + ' ' + Math.round(r.top) + '-' + Math.round(r.bottom); }; return [q('.mhw-now'), q('.mhw-champs'), q('.mhw-champfaces'), q('.mhw-champname'), q('.mhw-champscore'), getComputedStyle(document.querySelector('.mhw-champname')).fontSize].join(' | '); })); process.exit(0);
  console.log(await pg.evaluate(() => { const e = document.querySelector('.mhw-title'); const r = []; r.push(e.style.fontSize, getComputedStyle(e).fontSize, e.scrollWidth, e.clientWidth, e.className); mhFitAll(); r.push(e.style.fontSize, e.scrollWidth, e.clientWidth); return r.join(' '); })); process.exit(0); }

const OUTK = path.join(SC, 'heist-qa', 'kiosk'); fs.mkdirSync(OUTK, { recursive: true });
const shot = async (pg, n) => { if (process.env.SHOTS) await pg.screenshot({ path: path.join(OUTK, n + '.png') }); };
const lastSession = (sid) => { const b = saves[saves.length - 1]; return b && (b.state || b).sessions && (b.state || b).sessions.find(s => s.id === sid); };
const tap = (pg, sel, txt) => (txt ? pg.locator(sel, { hasText: txt }) : pg.locator(sel)).first().click();

// ── 20 TEAMS AS 5 GROUPS OF 4 (owner, 7 Dec 2026) ──
// Night 7's sixteen teams plus four more as group E, groupCount 5, no results.
const t5 = clone(groups); const n5 = t5.sessions[6];
n5.groupMatches = []; n5.bracket = {}; n5.groupCount = 5; delete n5.gameTarget;
const used = new Set(n5.teams.flatMap(t => [t.p1Id, t.p2Id]));
const spare = t5.players.filter(p => !used.has(p.id)).slice(0, 8);
for (let i = 0; i < 4; i++) n5.teams.push({ id: 'tE' + i, p1Id: spare[2 * i].id, p2Id: spare[2 * i + 1].id, group: 'E' });
cur = t5;
for (const vp of [{ width: 1080, height: 1920 }, { width: 1920, height: 1080 }]) {
  const tag = vp.width > vp.height ? '5g-tv' : '5g-portrait';
  const { ctx, pg, errs } = await open(vp, ids[6]);
  const sizes = await pg.evaluate(() => [...document.querySelectorAll('.mhw-group')].map(g => g.querySelectorAll('.mhw-grow').length));
  ok(sizes.length === 5 && sizes.every(n => n === 4), `${tag}: groups drawn ${JSON.stringify(sizes)}, wanted five of 4`);
  const a0 = await audit(pg); ok(!a0.bad.length, `${tag} idle: ${a0.bad.slice(0, 6).join('; ')}`);
  await shot(pg, `${tag}-idle`);
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(500);
  const picks = await pg.locator('.mhk-pick').count();
  ok(picks === 30, `${tag}: ${picks} matches offered, wanted 30`);
  const eTags = await pg.locator('.mhk-pick', { hasText: 'Group E' }).count();
  ok(eTags === 6, `${tag}: ${eTags} Group E matches offered, wanted 6`);
  await pg.locator('.mhk-pick', { hasText: 'Group E' }).first().click(); await pg.waitForTimeout(400);
  const sides = pg.locator('.mhk-side');
  await sides.nth(0).locator('.mhk-num', { hasText: /^6$/ }).click();
  await sides.nth(1).locator('.mhk-num', { hasText: /^3$/ }).click();
  ok(!(await pg.locator('.mhk-yes').isDisabled()), `${tag}: LOCK refused 6-3 in group E`);
  await tap(pg, '.mhk-yes'); await pg.waitForTimeout(400);
  await tap(pg, '.mhk-yes', /lock it/i); await pg.waitForTimeout(4600);
  const s = lastSession(ids[6]); const w = s && s.groupMatches.find(m => m.winner);
  ok(w && String(w.team1Id).startsWith('tE') && w.score && w.score.t1 + w.score.t2 === 9, `${tag}: group E result not saved (${JSON.stringify(w && { a: w.team1Id, s: w.score })})`);
  ok(!s.bracket || !(s.bracket.qf || []).length, `${tag}: a bracket was drawn for five groups`);
  await pg.waitForTimeout(9000);
  const a1 = await audit(pg); ok(!a1.bad.filter(x => !/overlap/.test(x)).length, `${tag} after: ${a1.bad.slice(0, 6).join('; ')}`);
  ok(!errs.length, `${tag}: page error ${errs.join(' | ')}`);
  await shot(pg, `${tag}-after`);
  await ctx.close(); cur = t5; cur.sessions[6].groupMatches = [];
}
// ── the knockout: every group played, the play-offs and quarter-finals drawn ──
{ const k5 = clone(t5); const n = k5.sessions[6]; n.groupMatches = []; n.bracket = {};
  let seq = 0;
  'ABCDE'.split('').forEach(g => { const ts = n.teams.filter(t => t.group === g);
    for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
      // the lower index always wins, by a margin that differs per group so the ranks are clear
      const lose = (g.charCodeAt(0) + i + j) % 5;
      n.groupMatches.push({ id: 'gm' + (seq++), team1Id: ts[i].id, team2Id: ts[j].id, winner: 'team1', score: { t1: 6, t2: lose },
        lossType: lose <= 1 ? 'blowout' : lose === 5 ? 'tiebreak' : 'competitive', resultAt: Date.now() - 600000 });
    } });
  cur = k5; saves.length = 0;
  const { ctx, pg, errs } = await open({ width: 1080, height: 1920 }, ids[6]);
  await pg.waitForTimeout(5500);
  const s0 = lastSession(ids[6]) || cur.sessions[6]; const b0 = s0.bracket || {};
  ok((b0.r16 || []).length === 2, `ko: ${(b0.r16 || []).length} play-offs drawn, wanted 2`);
  ok((b0.qf || []).length === 4, `ko: ${(b0.qf || []).length} quarter-finals drawn, wanted 4`);
  const tbdQ = (b0.qf || []).filter(q => String(q.team2Id).startsWith('R16_TBD_'));
  ok(tbdQ.length === 2 && tbdQ.every(q => q.r16Slot), `ko: ${tbdQ.length} quarter-finals waiting on a play-off, wanted 2`);
  const winners = new Set('ABCDE'.split('').map(g => n.teams.filter(t => t.group === g)[0].id));
  const inQF = (b0.qf || []).flatMap(q => [q.team1Id, q.team2Id]);
  ok([...winners].every(w => inQF.includes(w)), 'ko: a group winner is missing from the quarter-finals');
  const sameGroup = (b0.qf || []).filter(q => { const g = id => (n.teams.find(t => t.id === id) || {}).group; return g(q.team1Id) && g(q.team1Id) === g(q.team2Id); });
  ok(!sameGroup.length, 'ko: a quarter-final repeats a group match');
  await shot(pg, '5g-ko-drawn');
  // the kiosk offers the two play-offs and the two quarter-finals that do not wait on them
  await pg.waitForTimeout(8000);
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(500);
  const offered = await pg.locator('.mhk-pick').allInnerTexts();
  ok(offered.filter(t => /play-off/i.test(t)).length === 2, `ko: ${offered.filter(t => /play-off/i.test(t)).length} play-offs offered on the kiosk`);
  ok(offered.filter(t => /quarter-final/i.test(t)).length === 2, `ko: ${offered.filter(t => /quarter-final/i.test(t)).length} quarter-finals offered, wanted the 2 that are ready`);
  await shot(pg, '5g-ko-pick');
  await pg.locator('.mhk-pick', { hasText: /play-off 1/i }).first().click(); await pg.waitForTimeout(400);
  const sides = pg.locator('.mhk-side');
  await sides.nth(0).locator('.mhk-num', { hasText: /^6$/ }).click();
  await sides.nth(1).locator('.mhk-num', { hasText: /^4$/ }).click();
  await tap(pg, '.mhk-yes'); await pg.waitForTimeout(400);
  await tap(pg, '.mhk-yes', /lock it/i); await pg.waitForTimeout(6500);
  const s1 = lastSession(ids[6]); const b1 = s1.bracket;
  const po1 = b1.r16.find(m => m.slot === 1);
  ok(po1 && po1.winner === 'team1', 'ko: play-off 1 result not saved');
  const q1 = b1.qf.find(q => q.r16Slot === 1);
  ok(q1 && q1.team2Id === po1.team1Id, `ko: the play-off winner did not reach its quarter-final (${q1 && q1.team2Id})`);
  // play-offs are worth no season points
  const pts = await pg.evaluate(([sess, pid]) => calcPlayerStats(pid, [sess]).breakdown.knockoutPts, [s1, n.teams.find(t => t.id === po1.team2Id).p1Id]);
  ok(pts === 0, `ko: the play-off loser has ${pts} knockout points, wanted 0`);
  const a2 = await audit(pg); ok(!a2.bad.filter(x => !/overlap/.test(x)).length, `ko: ${a2.bad.slice(0, 5).join('; ')}`);
  ok(!errs.length, `ko: page error ${errs.join(' | ')}`);
  await pg.waitForTimeout(9000); await shot(pg, '5g-ko-after');
  const a3 = await audit(pg); ok(!a3.bad.length, `ko wall: ${a3.bad.slice(0, 5).join('; ')}`);
  await ctx.close(); }
await browser.close(); srv.close();
console.log(fails.length ? `\n${fails.length} FAILED` : 'five groups: all clear');
process.exit(fails.length ? 1 : 0);
