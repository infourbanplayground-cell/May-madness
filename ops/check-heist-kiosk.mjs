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
  const leaves = [...document.querySelectorAll('.mhw *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && e.offsetWidth && !e.closest('.mhw-tick') && !e.closest('.mhk-picks') && !e.closest('.mhk-board') && getComputedStyle(e).visibility !== 'hidden');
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

for (const vp of [{ width: 1920, height: 1080 }, { width: 1080, height: 1920 }]) {
  const tag = vp.width > vp.height ? 'tv' : 'portrait';
  // ── a group score, start to finish ──
  cur = clone(groups); saves.length = 0;
  const { ctx, pg, errs } = await open(vp, ids[6]);
  const a0 = await audit(pg);
  ok(!a0.bad.length, `${tag} idle: ${a0.bad.slice(0, 5).join('; ')}`);
  ok(await pg.locator('.mhk-go').count() === 1 && /enter a score/i.test(await pg.locator('.mhk-go').innerText()), `${tag}: no ENTER A SCORE on a signed-in kiosk`);
  await shot(pg, `${tag}-idle`);
  // the tabs hold a panel
  await tap(pg, '.mhk-tab', 'Rankings'); await pg.waitForTimeout(500);
  ok(/most wanted/i.test(await pg.locator('.mhw-panel .mhw-label').innerText()), `${tag}: RANKINGS did not hold the season table`);
  await shot(pg, `${tag}-rankings`);
  await tap(pg, '.mhk-go'); await pg.waitForTimeout(500);
  const open7 = cur.sessions[6].groupMatches.filter(m => !m.winner).length;
  const picks = await pg.locator('.mhk-pick').count();
  ok(picks === open7, `${tag}: ${picks} matches offered, ${open7} have no result`);
  const a1 = await audit(pg); ok(!a1.bad.filter(x => !/overlap/.test(x)).length, `${tag} pick: ${a1.bad.slice(0, 5).join('; ')}`);
  await shot(pg, `${tag}-pick`);
  await pg.locator('.mhk-pick').first().click(); await pg.waitForTimeout(400);
  ok(await pg.locator('.mhk-yes').isDisabled(), `${tag}: LOCK enabled before any score`);
  const sides = pg.locator('.mhk-side');
  await sides.nth(0).locator('.mhk-num', { hasText: /^6$/ }).click();
  await sides.nth(1).locator('.mhk-num', { hasText: /^6$/ }).click();
  ok(await pg.locator('.mhk-yes').isDisabled(), `${tag}: LOCK enabled on 6-6`);
  await sides.nth(1).locator('.mhk-num', { hasText: /^2$/ }).click();
  const a2 = await audit(pg); ok(!a2.bad.filter(x => !/overlap/.test(x)).length, `${tag} score: ${a2.bad.slice(0, 5).join('; ')}`);
  await shot(pg, `${tag}-score`);
  await tap(pg, '.mhk-yes'); await pg.waitForTimeout(400);
  await shot(pg, `${tag}-confirm`);
  ok(/6.?–.?2|6\s*–\s*2/.test((await pg.locator('.mhk-cscore').innerText()).replace(/\n/g, '')), `${tag}: confirm does not read 6–2`);
  const before = new Set(cur.sessions[6].groupMatches.filter(m => m.winner).map(m => m.id));
  await tap(pg, '.mhk-yes', /lock it/i);
  await pg.waitForTimeout(800);
  ok(await pg.locator('.mhw-flash').count() === 1, `${tag}: the result did not take the screen over`);
  await shot(pg, `${tag}-flash`);
  await pg.waitForTimeout(3800);   // the app saves 3s after the last change
  if (process.env.V) console.log('saves', saves.length, saves.map(b => Object.keys(b).join('+')).join(' | '), 'sync', await pg.evaluate(() => document.title));
  // the match that CHANGED: the kiosk lists group by group, so its first card is
  // not the first unplayed match in stored order
  const s1 = lastSession(ids[6]); const w1 = s1 && s1.groupMatches.find(m => m.winner && !before.has(m.id)); const m0 = w1 || {};
  ok(w1 && w1.winner === 'team1' && w1.score && w1.score.t1 === 6 && w1.score.t2 === 2, `${tag}: the save does not carry 6-2 to team1 (${JSON.stringify(w1 && { w: w1.winner, s: w1.score })})`);
  ok(await pg.locator('.mhk-undo').count() === 1, `${tag}: no undo after a group score`);
  await tap(pg, '.mhk-undo'); await pg.waitForTimeout(4200);
  const s2 = lastSession(ids[6]); const w2 = s2 && s2.groupMatches.find(m => m.id === m0.id);
  ok(w2 && !w2.winner && s2.groupMatches.filter(m => m.winner).length === before.size, `${tag}: undo did not take the result back`);
  ok(!errs.length, `${tag}: page error ${errs.join(' | ')}`);
  await ctx.close();

  // ── a knockout score: the semis, then the bracket's own effect draws the final ──
  cur = clone(ko); cur.sessions[5].bracket.final = null; saves.length = 0;   // the real app has no final until both semis are won
  const o2 = await open(vp, ids[5]);
  await tap(o2.pg, '.mhk-go'); await o2.pg.waitForTimeout(500);
  const kp = await o2.pg.locator('.mhk-pick').count();
  ok(kp === 2, `${tag} ko: ${kp} ties offered, wanted the 2 semi-finals`);
  for (let k = 0; k < 2; k++) {
    if (k) { await tap(o2.pg, '.mhk-go'); await o2.pg.waitForTimeout(500); }
    await o2.pg.locator('.mhk-pick').first().click(); await o2.pg.waitForTimeout(300);
    await o2.pg.locator('.mhk-side').nth(0).locator('.mhk-num', { hasText: /^6$/ }).click();
    await o2.pg.locator('.mhk-side').nth(1).locator('.mhk-num', { hasText: /^4$/ }).click();
    await tap(o2.pg, '.mhk-yes'); await o2.pg.waitForTimeout(300); await shot(o2.pg, `${tag}-ko-confirm-${k}`); await tap(o2.pg, '.mhk-yes', /lock it/i);
    await o2.pg.waitForTimeout(4500);
  }
  await o2.pg.waitForTimeout(4500);   // the bracket's own effect draws the final, then it saves
  const k1 = lastSession(ids[5]);
  if (process.env.V) console.log('ko saves', saves.length, JSON.stringify(k1 && k1.bracket.sf.map(m => [m.id, m.winner, m.score])), 'picks', kp, o2.errs.join('|'));
  ok(k1 && k1.bracket.sf.every(m => m.winner === 'team1'), `${tag} ko: semis not saved`);
  ok(k1 && k1.bracket.final && k1.bracket.final.team1Id && k1.bracket.final.team2Id, `${tag} ko: the final was not drawn from the semi winners (${JSON.stringify(k1 && k1.bracket.final)})`);
  ok(await o2.pg.locator('.mhk-undo').count() === 0, `${tag} ko: undo offered on a knockout result`);
  ok(!o2.errs.length, `${tag} ko: page error ${o2.errs.join(' | ')}`);
  await o2.ctx.close();

  // ── the CALL-UP: a match put on court from another device is announced ──
  cur = clone(groups); saves.length = 0;
  const o4 = await open(vp, ids[6]);
  await o4.pg.waitForTimeout(1500);
  {
    const n = cur.sessions[6];
    const T = n.teams.filter(t => t.group === n.teams[0].group);
    const played = p => n.groupMatches.some(m => (m.team1Id === p[0] && m.team2Id === p[1]) || (m.team1Id === p[1] && m.team2Id === p[0]));
    let pair = null;
    for (let i = 0; i < T.length && !pair; i++) for (let j = i + 1; j < T.length && !pair; j++) if (!played([T[i].id, T[j].id])) pair = [T[i].id, T[j].id];
    if (!pair) { const m = n.groupMatches.find(m => m.winner); pair = [m.team1Id, m.team2Id]; n.groupMatches = n.groupMatches.filter(x => x !== m); }
    cur = clone(cur); cur.sessions[6].groupMatches.push({ id: 'callme', team1Id: pair[0], team2Id: pair[1], onCourtAt: Date.now() });
  }
  await o4.pg.evaluate(() => dispatchEvent(new Event('mh-wall-poll'))); await o4.pg.waitForTimeout(1800);
  ok(await o4.pg.locator('.mhw-call').count() === 1, `${tag}: a match put on court was not called up`);
  ok(/next on court/i.test(await o4.pg.locator('.mhw-call').innerText().catch(() => '')), `${tag}: the call-up does not say NEXT ON COURT`);
  const a4 = await audit(o4.pg); ok(!a4.bad.filter(x => !/overlap/.test(x)).length, `${tag} call: ${a4.bad.slice(0, 5).join('; ')}`);
  await shot(o4.pg, `${tag}-callup`);
  await o4.pg.waitForTimeout(6800);
  ok(await o4.pg.locator('.mhw-call').count() === 0, `${tag}: the call-up did not give the wall back`);
  ok(!o4.errs.length, `${tag} call: page error ${o4.errs.join(' | ')}`);
  await o4.ctx.close();

  // ── FIX A SCORE: the PIN again, then any played group result ──
  cur = clone(groups); saves.length = 0;
  const o5 = await open(vp, ids[6]);
  const done0 = cur.sessions[6].groupMatches.filter(m => m.winner).length;
  ok(await o5.pg.locator('.mhk-fix:not([data-in])').count() === 1, `${tag}: no FIX A SCORE on a signed-in kiosk`);
  await tap(o5.pg, '.mhk-fix:not([data-in])'); await o5.pg.waitForTimeout(300);
  for (const d of '1111') await o5.pg.locator('.mhk-pinpad button', { hasText: new RegExp('^' + d + '$') }).click();
  await o5.pg.locator('.mhk-pinpad .mhk-yes').click(); await o5.pg.waitForTimeout(500);
  ok(/wrong pin/i.test(await o5.pg.locator('.mhk-pinerr').innerText()), `${tag}: a wrong PIN was not refused`);
  ok(await o5.pg.locator('.mhk-pick').count() === 0, `${tag}: a wrong PIN still opened the results`);
  for (const d of '2468') await o5.pg.locator('.mhk-pinpad button', { hasText: new RegExp('^' + d + '$') }).click();
  await shot(o5.pg, `${tag}-fixpin`);
  await o5.pg.locator('.mhk-pinpad .mhk-yes').click(); await o5.pg.waitForTimeout(600);
  const fp = await o5.pg.locator('.mhk-pick').count();
  ok(fp === done0 && fp > 0, `${tag}: ${fp} results offered to fix, the night has ${done0}`);
  const a5 = await audit(o5.pg); ok(!a5.bad.filter(x => !/overlap/.test(x)).length, `${tag} fix: ${a5.bad.slice(0, 5).join('; ')}`);
  await shot(o5.pg, `${tag}-fixpick`);
  await o5.pg.locator('.mhk-pick').first().click(); await o5.pg.waitForTimeout(300);
  const was = (await o5.pg.locator('.mhk-big').allInnerTexts()).map(x => x.trim());
  ok(was.every(x => /^\d$/.test(x)), `${tag}: the fix pad does not open on the score already there (${was})`);
  // flip it: whoever lost now wins 6-0
  const loser = +was[0] < +was[1] ? 0 : 1;
  await o5.pg.locator('.mhk-side').nth(loser).locator('.mhk-num', { hasText: /^6$/ }).click();
  await o5.pg.locator('.mhk-side').nth(1 - loser).locator('.mhk-num', { hasText: /^0$/ }).click();
  await tap(o5.pg, '.mhk-yes'); await o5.pg.waitForTimeout(300);
  ok(/replaces/i.test(await o5.pg.locator('.mhk-cnote').innerText()), `${tag}: the fix confirm does not say what it replaces`);
  await shot(o5.pg, `${tag}-fixconfirm`);
  await tap(o5.pg, '.mhk-yes', /correct it/i); await o5.pg.waitForTimeout(4200);
  const s5 = lastSession(ids[6]); const fx = s5 && s5.groupMatches.find(m => m.fixedAt);
  ok(fx && fx.winner === (loser === 0 ? 'team1' : 'team2') && fx.score && Math.max(fx.score.t1, fx.score.t2) === 6 && Math.min(fx.score.t1, fx.score.t2) === 0,
     `${tag}: the corrected score did not reach /save (${JSON.stringify(fx && { w: fx.winner, s: fx.score })})`);
  ok(s5 && s5.groupMatches.filter(m => m.winner).length === done0, `${tag}: a fix added or removed a result`);
  ok(await o5.pg.locator('.mhw-flash').count() === 0, `${tag}: a correction took the wall over as if it were a new result`);
  ok(!o5.errs.length, `${tag} fix: page error ${o5.errs.join(' | ')}`);
  // ── the tables: a team that changed place slides there and is lit once ──
  await tap(o5.pg, '.mhk-tab', 'Tables'); await o5.pg.waitForTimeout(1200);
  const fl = await o5.pg.evaluate(() => {
    const box = document.querySelector('.mhw-tables'); const row = box && box.querySelector('.mhw-grow[data-k]');
    if (!row || typeof MHW_ROWPOS !== 'object') return { err: 'no keyed rows or no MHW_ROWPOS' };
    const k = row.getAttribute('data-k'); MHW_ROWPOS[k] = 3;   // pretend it stood 4th before the result
    mhwFlipRows(box);
    const a = row.getAnimations().find(x => x.effect && x.effect.getKeyframes()[0].transform);
    return { moved: row.hasAttribute('data-moved'), from: a && a.effect.getKeyframes()[0].transform, k };
  });
  ok(fl.moved && /translateY\(\d/.test(fl.from || ''), `${tag}: the table row did not slide up from its old place (${JSON.stringify(fl)})`);
  ok(await o5.pg.evaluate(async () => { const r = document.querySelector('.mhw-grow[data-k]'); await Promise.all(r.getAnimations().map(a => a.finished.catch(() => 0)));
    return getComputedStyle(r).transform === 'none'; }), `${tag}: the row did not land`);
  await o5.ctx.close();

  // ── signed out: nobody can score, the bar opens the sign-in ──
  cur = clone(groups);
  const o3 = await open(vp, ids[6], false);
  ok(/sign-in/i.test(await o3.pg.locator('.mhk-go').innerText()), `${tag}: signed out, the bar still offers scoring`);
  await tap(o3.pg, '.mhk-go'); await o3.pg.waitForTimeout(500);
  ok(await o3.pg.locator('.mhk-flow').count() === 0, `${tag}: signed out, the score overlay opened`);
  ok(await o3.pg.locator('.mhk-fix').count() === 0, `${tag}: signed out, FIX A SCORE is offered`);
  await shot(o3.pg, `${tag}-signedout`);
  await o3.ctx.close();
}
await browser.close(); srv.close();
console.log(fails.length ? `\n${fails.length} FAILED` : '\nkiosk: all clear');
process.exit(fails.length ? 1 : 0);
